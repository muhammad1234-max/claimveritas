"""Downloading, storing and reading documents. No test uses the network."""

import io

import pytest

httpx = pytest.importorskip("httpx")

from app.domains.karachi_property.legal_corpus import (  # noqa: E402
    acquisition,
    discovery,
    extraction,
    sources,
)
from app.domains.karachi_property.legal_corpus.schemas import Source  # noqa: E402

BASE = "https://pakistancode.gov.pk/pdffiles/"
PDF = b"%PDF-1.4 one"


def source(name="a"):
    return Source(
        id=name,
        instrument_id=name,
        url=f"{BASE}{name}.pdf",
        publisher="Test",
        authority_class="OFFICIAL_LEGISLATION_PORTAL",
    )


@pytest.fixture
def web(monkeypatch):
    """Answer requests from a dictionary of file name to a list of (status, body)."""
    answers, asked = {}, []

    def reply(request):
        name = request.url.path.rsplit("/", 1)[-1]
        asked.append(request)
        queue = answers[name]
        status, body = queue.pop(0) if len(queue) > 1 else queue[0]
        return httpx.Response(status, content=body, headers={"etag": '"v1"'})

    real = httpx.Client
    monkeypatch.setattr(
        acquisition.httpx,
        "Client",
        lambda **k: real(transport=httpx.MockTransport(reply), follow_redirects=True),
    )
    monkeypatch.setattr(acquisition.time, "sleep", lambda seconds: None)
    return answers, asked


@pytest.mark.parametrize(
    "url",
    [
        "http://pakistancode.gov.pk/a.pdf",
        "https://example.com/a.pdf",
        "https://user:pass@pakistancode.gov.pk/a.pdf",
        "https://pakistancode.gov.pk:8443/a.pdf",
        "https://pakistancode.gov.pk.evil.example/a.pdf",
        "file:///etc/passwd",
    ],
)
def test_other_addresses_are_refused(url):
    with pytest.raises(sources.CorpusError):
        sources.check_url(url)


def test_an_interrupted_run_only_fetches_what_is_missing(web, tmp_path):
    answers, asked = web
    answers |= {"a.pdf": [(200, PDF)], "b.pdf": [(200, b"%PDF-1.4 two")]}
    manifest = {}

    def save(entry):
        manifest[entry["id"]] = entry

    acquisition.acquire([source("a")], tmp_path, manifest, save)
    acquisition.acquire([source("a"), source("b")], tmp_path, manifest, save)
    assert [r.url.path[-5:] for r in asked] == ["a.pdf", "b.pdf"]
    stored = acquisition.stored_path(tmp_path, manifest["a"])
    assert acquisition.sha256(stored.read_bytes()) == manifest["a"]["sha256"]


def test_refusals_are_recorded_and_not_repeated(web, tmp_path):
    answers, asked = web
    answers["a.pdf"] = [(403, b"no")]
    manifest = {}
    for _ in range(2):
        acquisition.acquire([source()], tmp_path, manifest, lambda e: manifest.update({e["id"]: e}))
    assert manifest["a"]["error"] == "HTTP 403"
    assert len(asked) == 1


def test_a_busy_server_is_tried_again(web, tmp_path):
    answers, asked = web
    answers["a.pdf"] = [(503, b""), (200, PDF)]
    manifest = {}
    acquisition.acquire([source()], tmp_path, manifest, lambda e: manifest.update({e["id"]: e}))
    assert manifest["a"]["outcome"] == "ACQUIRED"
    assert len(asked) == 2


def test_a_new_version_is_kept_apart_until_a_person_approves_it(web, tmp_path):
    answers, _ = web
    names = ("a", "b", "c")
    answers |= {f"{n}.pdf": [(200, PDF + n.encode())] for n in names}
    manifest = {}
    acquisition.acquire(
        [source(n) for n in names], tmp_path, manifest, lambda e: manifest.update({e["id"]: e})
    )
    before = {k: dict(v) for k, v in manifest.items()}
    answers["b.pdf"], answers["c.pdf"] = [(200, b"%PDF-1.4 changed")], [(404, b"")]
    report = acquisition.check_updates([source(n) for n in names], tmp_path, manifest)
    assert report["unchanged"] == ["a"]
    assert [c["id"] for c in report["changed"]] == ["b"]
    assert [c["id"] for c in report["broken"]] == ["c"]
    assert manifest == before
    assert acquisition.stored_path(tmp_path, before["b"]).read_bytes() == PDF + b"b"
    assert list((tmp_path / "candidates" / "documents").glob("b.*"))


def test_error_pages_and_unknown_files_are_not_stored():
    for raw in (b"<!DOCTYPE html><p>PDF file not found</p>", b"", b"\x00\x01"):
        with pytest.raises(sources.CorpusError):
            acquisition.file_kind(raw)
    word = b'<html xmlns:o="urn:schemas-microsoft-com:office:office">'
    assert acquisition.file_kind(word) == "html"


def test_identical_files_are_grouped():
    rows = {n: {"id": n, "sha256": h} for n, h in (("a", "1"), ("b", "2"), ("c", "1"))}
    assert acquisition.duplicates(rows) == {"1": ["a", "c"]}


def test_discovery_reports_only_property_titles_that_are_not_registered():
    pytest.importorskip("bs4")
    html = b"""<table>
    <tr><td>SINDH LAND REVENUE (AMENDMENT) ACT, 2026</td>
    <td><a href="x/PUB-1.pdf">View</a></td></tr>
    <tr><td>SINDH RENTED PREMISES LAW</td>
    <td><a href="Law.aspx?PubID=PUB-2&Lang=EN">View</a></td></tr>
    <tr><td>A UNIVERSITY OF LAND ACT</td><td><a href="x/PUB-3.pdf">View</a></td></tr>
    <tr><td>MOTOR VEHICLES ACT</td><td><a href="x/PUB-4.pdf">View</a></td></tr></table>"""
    client = httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(200, content=html))
    )
    report = discovery.discover([f"{BASE}PUB-2.pdf"], client=client)
    assert [r["title"][:18] for r in report["not_in_registry"]] == ["SINDH LAND REVENUE"]
    assert report["not_in_registry"][0]["new"] is True


# Reading files. Each document format that the corpus holds has one difficult example.


def text_pdf(*lines):
    """Write a small valid PDF with a real text layer."""
    pages = []
    for page in lines:
        shown = b" ".join(
            b"BT /F1 11 Tf 50 %d Td (%s) Tj ET" % (780 - 16 * n, line.encode("latin-1"))
            for n, line in enumerate(page)
        )
        pages.append(shown)
    count = len(pages)
    kids = b" ".join(b"%d 0 R" % (4 + 2 * n) for n in range(count))
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [%s] /Count %d >>" % (kids, count),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    for n, shown in enumerate(pages):
        objects.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents %d 0 R "
            b"/Resources << /Font << /F1 3 0 R >> >> >>" % (5 + 2 * n)
        )
        objects.append(b"<< /Length %d >>\nstream\n%s\nendstream" % (len(shown), shown))
    out, places = io.BytesIO(b"%PDF-1.4\n"), []
    out.seek(0, 2)
    for n, body in enumerate(objects, 1):
        places.append(out.tell())
        out.write(b"%d 0 obj\n%s\nendobj\n" % (n, body))
    start = out.tell()
    out.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1))
    out.writelines(b"%010d 00000 n \n" % p for p in places)
    out.write(
        b"trailer << /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % (len(objects) + 1, start)
    )
    return out.getvalue()


LINE = "3. Fair rent. (1) The rent shall not rise by more than 10% in a year."


def test_a_text_pdf_keeps_its_words_and_an_empty_page_is_kept_as_blank(tmp_path):
    pytest.importorskip("pypdfium2")
    path = tmp_path / "a.pdf"
    path.write_bytes(text_pdf([LINE, "Provided that nothing here applies to new buildings."], []))
    pages = extraction.read_document(path, "pdf")
    assert [p["method"] for p in pages] == ["native", "blank"]
    assert pages[0]["text"].startswith(LINE)
    assert [p["page"] for p in pages] == [1, 2]


def test_a_scanned_pdf_is_sent_to_ocr_and_not_reported_as_empty_text(tmp_path):
    pytest.importorskip("pypdfium2")
    image = pytest.importorskip("PIL.Image")
    path = tmp_path / "scan.pdf"
    image.new("RGB", (1240, 1754), "white").save(path, resolution=150)
    assert [p["method"] for p in extraction.read_document(path, "pdf")] == ["needs_ocr"]
    assert extraction.render(path, "pdf", 1, dpi=72).size in {(595, 842), (596, 842)}


def test_a_damaged_pdf_raises_and_does_not_give_an_empty_law(tmp_path):
    pdfium = pytest.importorskip("pypdfium2")
    path = tmp_path / "bad.pdf"
    path.write_bytes(b"%PDF-1.4 cut off")
    with pytest.raises(pdfium.PdfiumError):
        extraction.read_document(path, "pdf")


def test_word_files_keep_tables_in_reading_order(tmp_path):
    docx = pytest.importorskip("docx")
    document = docx.Document()
    document.add_paragraph("1. Rates.")
    table = document.add_table(rows=2, cols=2)
    for cell, text in zip(table._cells, ("Area", "Rate", "Clifton", "3%"), strict=True):
        cell.text = text
    document.add_paragraph("2. End.")
    document.save(tmp_path / "a.docx")
    page = extraction.read_document(tmp_path / "a.docx", "docx")[0]
    assert page["text"] == "1. Rates.\nArea | Rate\nClifton | 3%\n2. End."
    assert page["paged"] is False


def test_word_pages_saved_as_html_lose_the_markup_and_keep_the_quotes(tmp_path):
    pytest.importorskip("bs4")
    path = tmp_path / "a.html"
    path.write_bytes(
        b"<html><head><style>p{}</style></head><p>1. The \x93tenant\x94\n won.</p><p> </p></html>"
    )
    assert extraction.read_document(path, "html")[0]["text"] == "1. The \u201ctenant\u201d won."


def test_ocr_boxes_are_put_in_reading_order():
    def box(text, x, y):
        return {"text": text, "x0": x, "x1": x + 50, "y0": y, "y1": y + 20}

    boxes = [box("rent", 200, 12), box("2.", 10, 60), box("1.", 10, 10), box("Fair", 100, 8)]
    rows = extraction.group_lines(boxes)
    assert [[b["text"] for b in row] for row in rows] == [["1.", "Fair", "rent"], ["2."]]


def test_words_and_numbers_that_can_change_the_law_are_listed():
    found = extraction.sensitive_fields("No tenant shall pay more than 10% unless Act XVII of 1979")
    assert found == ["shall", "10%", "unless", "XVII", "1979"]

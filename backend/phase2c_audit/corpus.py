"""Direct lookup of stored provisions by their identifier. There is no way to search by meaning."""

import csv
import io

from . import files, integrity

FIELDS = ("key", "id", "parent_key", "instrument", "document", "copy_rank", "kind", "number",
          "heading", "pdf_page", "text_status", "indexable", "candidate", "chunks", "embedded",
          "text")  # fmt: skip
PROVISIONS = """
SELECT p.citation_key, p.id, q.citation_key, d.instrument_id, d.document_id, d.copy_rank, p.kind,
 p.number, p.heading, p.pdf_page, p.text_status, p.indexable, p.candidate,
 coalesce(c.n,0), coalesce(c.e,0), p.raw_text
FROM corpus_provisions p
JOIN corpus_index_runs r ON r.active
JOIN corpus_dataset_documents d ON d.revision=p.revision AND d.dataset=r.dataset
LEFT JOIN corpus_provisions q ON q.revision=p.revision AND q.id=p.parent_id
LEFT JOIN (SELECT c.revision, c.unit_id, count(*) n, count(e.input_sha256) e
 FROM corpus_chunks c LEFT JOIN corpus_embeddings e ON e.input_sha256=c.input_sha256
 GROUP BY 1,2) c ON c.revision=p.revision AND c.unit_id=p.id
ORDER BY d.document_id, p.ordinal"""
INSTRUMENTS = """
SELECT i.id, i.title, i.year, i.number, i.type, i.role, i.territory, i.applicability, i.amends,
 i.version_status, i.ai_use, i.note FROM corpus_instruments i
JOIN corpus_index_runs r ON r.active AND r.dataset=i.dataset ORDER BY i.id"""
AMENDMENTS = "SELECT row_to_json(a) FROM corpus_amendments a"
URLS = """SELECT d.instrument_id, o.url FROM corpus_dataset_documents d
JOIN corpus_index_runs r ON r.active AND r.dataset=d.dataset
JOIN corpus_documents o ON o.revision=d.revision"""


def table(statement: str) -> list[list[str]]:
    process = integrity.psql(f"COPY ({statement}) TO STDOUT WITH (FORMAT csv)")
    data, _ = process.communicate()
    if process.returncode:
        raise RuntimeError("The corpus could not be read")
    csv.field_size_limit(1 << 30)
    return list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))


def export() -> None:
    """One read-only copy in the audit folder, so that later steps need no database."""
    rows = [dict(zip(FIELDS, r, strict=True)) for r in table(PROVISIONS)]
    for r in rows:
        for name in ("indexable", "candidate"):
            r[name] = r[name] == "t"
        for name in ("copy_rank", "pdf_page", "chunks", "embedded"):
            r[name] = int(r[name])
    files.write_lines("corpus/provisions.jsonl", rows)
    names = ("id", "title", "year", "number", "type", "role", "territory", "applicability",
             "amends", "version_status", "ai_use", "note")  # fmt: skip
    laws = {r[0]: dict(zip(names, r, strict=True)) for r in table(INSTRUMENTS)}
    for law, url in table(URLS):
        laws[law].setdefault("urls", []).append(url)
    files.write_json("corpus/instruments.json", laws)


class Corpus:
    def __init__(self):
        self.laws = files.load(files.AUDIT / "corpus/instruments.json")
        self.rows = files.lines(files.AUDIT / "corpus/provisions.jsonl")
        self.by_key: dict[str, list[dict]] = {}
        for r in self.rows:
            self.by_key.setdefault(r["key"], []).append(r)

    def best(self, key: str) -> dict | None:
        """Two files of one law share their keys. The usable copy counts."""
        found = self.by_key.get(key)
        return max(found, key=lambda r: (r["candidate"], r["indexable"])) if found else None

    def inside(self, key: str) -> list[dict]:
        return [r for r in self.rows if r["key"] == key or r["key"].startswith(key + ".")]

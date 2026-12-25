"""Build and check the Karachi property law corpus.

Run with the backend's Python. Only `acquire`, `discover` and `check-updates` use the network.
"""

import argparse
import hashlib
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.domains.karachi_property.legal_corpus import (  # noqa: E402
    acquisition,
    amendments,
    citations,
    coverage,
    discovery,
    extraction,
    parsing,
    provenance,
    references,
    sources,
    tables,
    validation,
)
from app.domains.karachi_property.legal_corpus.schemas import TextStatus  # noqa: E402

MANIFEST = sources.DATA / "acquisition_manifest.json"
VERSION = "2026.12.25-1"
# 179 scanned pages. The consolidated Income Tax Ordinance already carries this Act's changes.
SKIP_OCR = ["finance-act-2026"]


def acquire(args):
    _, documents = sources.load_registry()
    manifest = acquisition.load_manifest(MANIFEST)

    def save(entry):
        manifest[entry["id"]] = entry
        rows = [manifest[key] for key in sorted(manifest)]
        sources.write_json(MANIFEST, {"schema_version": 1, "documents": rows})
        print(entry["outcome"], entry.get("bytes", ""), entry["id"], entry.get("error", ""))

    legacy_root = ROOT / "research" / "karachi-feasibility"
    legacy = sources.read_json(legacy_root / "document_manifest.json", [])
    acquisition.seed(documents.values(), sources.RAW, manifest, legacy, legacy_root, save)
    acquisition.acquire(
        documents.values(), sources.RAW, manifest, save, retry=args.retry, seconds=args.seconds
    )
    held = sum(1 for entry in manifest.values() if entry.get("file"))
    print(f"{held} of {len(documents)} documents are stored")


def discover(args):
    """List property titles on official index pages that the registry does not hold."""
    _, documents = sources.load_registry()
    folder = sources.RAW / "discovery"
    earlier = sorted(folder.glob("*.json"))
    previous = sources.read_json(earlier[-1]) if earlier else None
    report = discovery.discover([d.url for d in documents.values()], previous)
    path = folder / f"{report['checked_at'].replace(':', '')}.json"
    sources.write_json(path, report)
    for name, row in report["indexes"].items():
        print(f"{name:22} {row['links']:5} links {row['error'] or ''}")
    rows = report["not_in_registry"]
    print(len(rows), "titles to look at,", sum(r["new"] for r in rows), "new. Report:", path)


def _read(job):
    name, kind = job
    return extraction.read_document(sources.RAW / "documents" / name, kind)


def _ocr(job):
    """Read some pages of one document. Each result is saved, so a stopped run can go on."""
    name, kind, pages = job
    folder = sources.RAW / "ocr" / Path(name).stem
    engine = extraction.ocr_engine()
    for number in pages:
        image = extraction.render(sources.RAW / "documents" / name, kind, number)
        sources.write_json(folder / f"{number:04}.json", extraction.ocr_page(engine, image))
    return name, len(pages)


def extract(args):
    """Read text layers first, then OCR only the pages that need it."""
    manifest = acquisition.load_manifest(MANIFEST)
    entries = {e["file"]: e for e in manifest.values() if e.get("file")}
    layers = sources.RAW / "text_layer"
    missing = [
        (name, e["kind"])
        for name, e in sorted(entries.items())
        if not (layers / f"{Path(name).stem}.json").exists()
    ]
    errors = {}
    with ProcessPoolExecutor(args.workers if len(missing) > 1 else 1) as pool:
        running = {pool.submit(_read, job): job[0] for job in missing}
        for done in as_completed(running):
            name = running[done]
            try:
                pages = done.result()
            except Exception as error:  # A damaged file must not stop the others.
                pages, errors[name] = [], f"{type(error).__name__}: {error}"[:200]
            sources.write_json(layers / f"{Path(name).stem}.json", pages)

    stored = {name: sources.read_json(layers / f"{Path(name).stem}.json") for name in entries}
    counts = Counter()
    for pages in stored.values():
        for page in pages:
            if page["method"] == "native":
                counts.update({w.lower() for w in extraction.WORD.findall(page["text"])})
    vocabulary = {word for word, count in counts.items() if count >= 5}

    jobs, totals = [], Counter()
    for name, pages in sorted(stored.items()):
        wanted = []
        for page in pages:
            share = extraction.known_word_share(page["text"], vocabulary)
            page["known_words"] = round(share, 3) if share is not None else None
            poor = share is not None and share < 0.8 and page["method"] != "blank"
            if page["method"] == "needs_ocr" or poor:
                page["reread"] = True
                result = sources.RAW / "ocr" / Path(name).stem / f"{page['page']:04}.json"
                if not result.exists() and entries[name]["id"] not in args.skip:
                    wanted.append(page["page"])
            totals["poor " + page["method"] if poor else page["method"]] += 1
        jobs += [
            (name, entries[name]["kind"], wanted[n : n + 12]) for n in range(0, len(wanted), 12)
        ]
    print(dict(totals), "pages waiting for OCR:", sum(len(job[2]) for job in jobs))
    for name, error in sorted(errors.items()):
        print("UNREADABLE", name, error)
    if not args.no_ocr:
        jobs.sort(key=lambda job: (len(stored[job[0]]), job[0], job[2]))
        with ProcessPoolExecutor(args.ocr_workers) as pool:
            for done in as_completed([pool.submit(_ocr, job) for job in jobs]):
                print("ocr", *done.result(), flush=True)

    for name, pages in stored.items():
        for page in pages:
            page.setdefault("reread", False)
            if page.pop("reread"):
                result = sources.RAW / "ocr" / Path(name).stem / f"{page['page']:04}.json"
                if not result.exists():
                    page["printed_page"] = extraction.printed_page(page["text"])
                    if page["method"] == "needs_ocr":
                        page["method"] = "unread"
                    continue
                found = sources.read_json(result)
                # Keep the scanner's own layer if the new reading is no better.
                share = extraction.known_word_share(found["text"], vocabulary)
                if page["method"] == "needs_ocr" or (share or 0) > (page["known_words"] or 0):
                    page |= {
                        "text": found["text"],
                        "method": "ocr",
                        "known_words": round(share, 3) if share is not None else None,
                        "confidence": found["confidence"],
                        "low_confidence": len(found["low_confidence"]),
                    }
            page["printed_page"] = extraction.printed_page(page["text"])
        entry = entries[name]
        value = {"sha256": entry["sha256"], "file": name, "pages": pages}
        sources.write_json(sources.RAW / "text" / f"{entry['id']}.json", value)


def _parse(job):
    instrument, document_id, sha, pages = job
    provisions, report = parsing.parse_document(instrument, document_id, sha, pages)
    # A page that software could not read well needs a person, whatever the structure says.
    weak = {
        p["page"]
        for p in pages
        if p["method"] in {"ocr", "embedded_ocr"}
        and ((p.get("confidence") or 1) < 0.95 or (p.get("known_words") or 1) < 0.75)
    }
    unread = {p["page"] for p in pages if p["method"] == "unread"}
    fixed = []
    for item in provisions:
        span = set(range(item.pdf_page, item.end_page + 1))
        status = item.text_status
        if span & weak:
            status = TextStatus.REQUIRES_REVIEW
        if span <= unread:
            status = TextStatus.UNREADABLE
        fixed.append(item.model_copy(update={"text_status": status}))
    return provenance.pack(document_id, instrument.id, sha, report, fixed)


def parse(args):
    """Split every stored text into provisions and write the public index (no full text)."""
    corpus = provenance.Corpus()
    jobs = [
        (
            corpus.instruments[s.instrument_id],
            s.id,
            corpus.manifest[s.id]["sha256"],
            corpus.pages(s.id),
        )
        for s in corpus.sources.values()
        if (sources.RAW / "text" / f"{s.id}.json").exists() and corpus.pages(s.id)
    ]
    folder = sources.DATA / "provisions"
    with ProcessPoolExecutor(args.workers) as pool:
        for value in pool.map(_parse, jobs, chunksize=4):
            sources.write_json_lines_object(folder / f"{value['document_id']}.json", value)
    wanted = {job[1] for job in jobs}
    for path in folder.glob("*.json"):
        if path.stem not in wanted:
            path.unlink()
    print(len(jobs), "documents parsed")
    if "limitation-1908" in wanted:
        limits(corpus)


def limits(corpus):
    """Read the Limitation Act's three-column schedule by position and store each time limit."""
    entry = corpus.manifest["limitation-1908"]
    path = sources.RAW / "documents" / entry["file"]
    rows = tables.read_rows(path, 14, len(corpus.pages("limitation-1908")))
    known = {p.id for p in provenance.Corpus().by_document["limitation-1908"]}
    notes = {"154": "The official copy prints 'Thirty years'. This looks like a misprint."}
    found = []
    for row in tables.periods(rows):
        name = f"limitation-1908:first-schedule.{row['article']}"
        found.append(
            row
            | {
                "provision_id": name if name in known else None,
                "source_sha256": entry["sha256"],
                "warning": notes.get(row["article"]),
            }
        )
    folder = sources.DATA / "tables"
    sources.write_json_rows(folder / "limitation_periods.json", "periods", found)
    print(len(found), "time limits,", sum(r["period"] is None for r in found), "unclear")


def link(args):
    """Extract references and amendments, then say which amendments each copy mentions."""
    corpus = provenance.Corpus()
    titles = references.TitleIndex(corpus.instruments)
    everything = [p for rows in corpus.by_document.values() for p in rows]
    # A clean copy is a better target than a scan of the same law.
    everything.sort(key=lambda p: p.document_id.endswith("--gazette"))
    sections = references.section_lookup(everything)
    heads = {}
    for source in corpus.sources.values():
        if source.id in corpus.by_document:
            head = amendments.header(corpus.text(source.id))
            year = corpus.instruments[source.instrument_id].year
            if head["number"] and year and abs(int(head["number"][-4:]) - year) > 3:
                head["number"] = None  # A number that belongs to another law on the page.
            heads.setdefault(source.instrument_id, head)
    by_number = {}
    for item in corpus.instruments.values():
        number = item.number or heads.get(item.id, {}).get("number")
        if item.role == "AMENDING" and number:
            by_number.setdefault((item.amends, number), item.id)
    edges, changes, notes = [], [], []
    for document_id, provisions in corpus.by_document.items():
        instrument = corpus.instruments[corpus.sources[document_id].instrument_id]
        text = corpus.text(document_id)
        mine = []
        if instrument.role in {"PRINCIPAL", "SUBORDINATE"}:
            mine = amendments.from_footnotes(instrument, document_id, provisions, text, by_number)
            notes += mine
        found = references.extract_edges(
            instrument,
            document_id,
            text,
            provisions,
            titles,
            sections,
            [(row["start"], row["end"]) for row in mine],
        )
        edges += [edge.model_dump(mode="json") for edge in found]
        if instrument.role == "AMENDING" and instrument.amends:
            changes += amendments.from_amending_law(instrument, provisions, text, sections)

    records = []
    for item in corpus.instruments.values():
        copies = [s.id for s in corpus.sources.values() if s.instrument_id == item.id]
        held = [c for c in copies if c in corpus.by_document]
        known = []
        for other in corpus.instruments.values():
            if other.amends != item.id:
                continue
            number = other.number or heads.get(other.id, {}).get("number")
            known.append(
                {
                    "instrument_id": other.id,
                    "number": number,
                    "text_held": any(
                        s.instrument_id == other.id and s.id in corpus.by_document
                        for s in corpus.sources.values()
                    ),
                    "mentioned_in_copy": {
                        c: amendments.reflected(corpus.text(c), number) if number else None
                        for c in held
                    },
                }
            )
        records.append(
            {
                "id": item.id,
                "registered_number": item.number,
                **(
                    heads.get(item.id)
                    or {"number": None, "printed_date": None, "commencement_words": None}
                ),
                "current_applicability": amendments.applicability(item, known).value,
                "documents": copies,
                "documents_held": held,
                "amending_instruments": sorted(known, key=lambda k: k["instrument_id"]),
            }
        )
    data = sources.DATA
    sources.write_json_rows(data / "references" / "cross_references.json", "edges", edges)
    sources.write_json_rows(data / "amendments" / "operations.json", "operations", changes)
    sources.write_json_rows(data / "amendments" / "footnotes.json", "footnotes", notes)
    sources.write_json_rows(
        data / "instruments" / "instrument_records.json", "instruments", records
    )
    missing = references.missing_instruments([references.Edge(**e) for e in edges])
    sources.write_json(data / "references" / "named_but_not_held.json", {"instruments": missing})
    print(len(edges), "references", dict(Counter(e["resolution"] for e in edges)))
    print(len(changes), "amending operations,", len(notes), "amendment footnotes")


def validate(args):
    """Check structure, then make and verify one citation for each provision that can be quoted."""
    corpus = provenance.Corpus()
    result = validation.check(corpus)
    failed, usage, status, made = [], Counter(), Counter(), 0
    for item in corpus.provisions.values():
        quality = citations.text_status(corpus, item)
        status[quality.value] += 1
        usage[validation.ai_use(corpus, item, quality).value] += 1
        words = corpus.original(item.id).split()
        if quality == TextStatus.UNREADABLE or len(" ".join(words)) < 3:
            continue
        citation = citations.cite(corpus, item.id, " ".join(words[:25]))
        made += 1
        # File bytes were hashed once above, so they are not hashed again for every citation.
        if not citations.verify(corpus, citation, check_file=False)["valid"]:
            failed.append(item.id)
    result |= {
        "citations_checked": made,
        "citations_failed": failed,
        "text_status": dict(sorted(status.items())),
        "ai_use": dict(sorted(usage.items())),
        "duplicate_files": acquisition.duplicates(corpus.manifest),
    }
    labels = sources.read_json(sources.DATA / "validation" / "ocr_labels.json", {"passages": []})
    accuracy = validation.ocr_accuracy(corpus, labels["passages"])
    sources.write_json(sources.DATA / "validation" / "ocr_accuracy.json", {"passages": accuracy})
    sources.write_json(sources.DATA / "validation" / "validation_report.json", result)
    # Full records for the provisions that the question bank and the page audit rely on.
    wanted = set(corpus.verified)
    bank = sources.read_json(sources.DATA / "coverage" / "question_bank.json", {"questions": []})
    for question in bank["questions"]:
        wanted.update(question["candidate_provisions"])
    records = []
    for name in sorted(wanted & corpus.provisions.keys()):
        citation = citations.cite(corpus, name, " ".join(corpus.original(name).split()[:25]))
        shown = citations.format_citation(corpus, citation)
        records.append(
            citation.model_dump(mode="json")
            | {k: shown[k] for k in ("label", "url", "version_status", "applicability")}
            | {"checks_passed": citations.verify(corpus, citation, check_file=False)["valid"]}
        )
    sources.write_json_rows(
        sources.DATA / "validation" / "citation_records.json", "citations", records
    )
    print({k: v for k, v in result.items() if k not in {"problems", "duplicate_files"}})
    for problem in result["problems"][:20]:
        print("PROBLEM", problem)
    return 1 if result["problems"] or failed else 0


def cover(args):
    corpus = provenance.Corpus()
    edges = sources.read_json(sources.DATA / "references" / "cross_references.json")
    edges = sources.rows_of(edges)
    folder = sources.DATA / "coverage"
    sources.write_json(folder / "coverage_report.json", coverage.report(corpus, edges))
    sources.write_json(folder / "jurisdiction_matrix.json", coverage.jurisdiction_matrix(corpus))
    checks = sources.DATA / "validation"
    sources.write_json_rows(
        checks / "extraction_quality.json", "documents", coverage.extraction_quality(corpus)
    )
    sources.write_json_rows(checks / "freshness.json", "documents", coverage.freshness(corpus))
    files = sorted(p for p in sources.DATA.rglob("*.json*") if p.name != "dataset_manifest.json")
    listed = {
        p.relative_to(sources.DATA).as_posix(): hashlib.sha256(
            p.read_bytes().replace(b"\r\n", b"\n")
        ).hexdigest()
        for p in files
    }
    digest = hashlib.sha256("".join(f"{k}{v}" for k, v in listed.items()).encode()).hexdigest()
    sources.write_json(
        sources.DATA / "dataset_manifest.json",
        {
            "dataset": "karachi-legal-corpus",
            "version": args.version,
            "sha256": digest,
            "files": listed,
        },
    )
    print("dataset", args.version, digest[:16])


def stats(args):
    total = sources.read_json(sources.DATA / "coverage" / "coverage_report.json")["total"]
    for name, value in total.items():
        print(f"{name:26} {value}")


def build(args):
    """Rebuild everything from the stored files. No network is used."""
    extract(args)
    parse(args)
    link(args)
    code = validate(args)
    cover(args)
    return code


def check_updates(args):
    _, documents = sources.load_registry()
    wanted = [d for d in documents.values() if not args.only or d.id in args.only]
    manifest = acquisition.load_manifest(MANIFEST)
    report = acquisition.check_updates(wanted, sources.RAW, manifest, seconds=args.seconds)
    corpus = provenance.Corpus()
    for change in report["changed"]:
        change["affected_provisions"] = [p.id for p in corpus.by_document.get(change["id"], [])]
    path = sources.RAW / "update_checks" / f"{report['checked_at'].replace(':', '')}.json"
    sources.write_json(path, report)
    print({k: len(v) for k, v in report.items() if isinstance(v, list)}, "report:", path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    command = commands.add_parser("acquire")
    command.add_argument("--retry", action="store_true", help="try failed documents again")
    command.add_argument("--seconds", type=int, help="stop starting new downloads after this")
    command.set_defaults(run=acquire)
    commands.add_parser("discover").set_defaults(run=discover)
    command = commands.add_parser("extract")
    command.add_argument("--workers", type=int, default=6)
    command.add_argument("--ocr-workers", type=int, default=2)
    command.add_argument("--skip", nargs="*", default=SKIP_OCR, help="document ids to leave unread")
    command.add_argument("--no-ocr", action="store_true", help="only read text layers")
    command.set_defaults(run=extract)
    for name, run in (
        ("parse", parse),
        ("references", link),
        ("validate", validate),
        ("coverage", cover),
        ("stats", stats),
        ("build", build),
    ):
        command = commands.add_parser(name)
        command.add_argument("--workers", type=int, default=4)
        command.add_argument("--version", default=VERSION)
        command.set_defaults(run=run, no_ocr=False, ocr_workers=2, skip=SKIP_OCR)
    command = commands.add_parser("check-updates")
    command.add_argument("--only", nargs="*", help="document ids to check")
    command.add_argument("--seconds", type=int, help="stop starting new downloads after this")
    command.set_defaults(run=check_updates)
    args = parser.parse_args()
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())

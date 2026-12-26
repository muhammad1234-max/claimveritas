"""Map the references of the private key to the corpus and lock the result, before any search.

    phase2c_map_references.py           report what would be written, as counts
    phase2c_map_references.py --lock    write and seal. Refused once the official run has started

It reads the key and the identity data of the corpus. It never loads the search.
"""

import argparse
import csv
import json
import os
import random
import sys
from collections import Counter
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "backend"))

from phase2c import corpus_mapping as mapping  # noqa: E402
from phase2c import integrity  # noqa: E402
from phase2c.integrity import IntegrityError  # noqa: E402
from phase2c.schemas import CONFIDENT, CONTROL_ACTIONS, Mapping, Role  # noqa: E402
from phase2c.workspace import (  # noqa: E402
    WORKSPACE,
    current_run,
    read_only_engine,
    snapshot_of,
    use_snapshot,
)

KEY = WORKSPACE / "private" / "ClaimVeritas_Phase2C_Key_150.jsonl"
OPEN = {Mapping.AMBIGUOUS_MATCH, Mapping.UNRESOLVED, Mapping.PARTIAL_MATCH,
        Mapping.REFERENCE_REQUIRES_REVIEW}  # fmt: skip


def load(engine) -> tuple[mapping.Corpus, dict[str, list[str]]]:
    """Identity data only: titles, numbers, headings and flags. Not the words of the law."""
    from sqlalchemy import text

    with engine.connect() as connection:
        dataset = connection.scalar(text("SELECT dataset FROM corpus_index_runs WHERE active"))
        urls: dict[str, list[str]] = {}
        for law, url in connection.execute(
            text("SELECT d.instrument_id, o.url FROM corpus_dataset_documents d "
                 "JOIN corpus_documents o ON o.revision=d.revision WHERE d.dataset=:d"),
            {"d": dataset},
        ):  # fmt: skip
            urls.setdefault(law, []).append(url)
        laws = [
            mapping.Law(r.id, r.title, r.year, r.number, r.type, r.role, r.territory,
                        r.applicability, tuple(urls.get(r.id, ())), r.amends)
            for r in connection.execute(
                text("SELECT * FROM corpus_instruments WHERE dataset=:d ORDER BY id"),
                {"d": dataset},
            )
        ]  # fmt: skip
        rows = connection.execute(
            text("SELECT p.id, p.parent_id, p.citation_key, p.kind, p.number, p.heading, "
                 "p.candidate, p.text_status, d.instrument_id, d.document_id "
                 "FROM corpus_provisions p "
                 "JOIN corpus_dataset_documents d ON d.revision=p.revision AND d.dataset=:d "
                 "ORDER BY d.document_id, p.ordinal"),
            {"d": dataset},
        ).all()  # fmt: skip
    key_of = {r.id: r.citation_key for r in rows}
    provisions, line = [], []
    for r in rows:
        unit = r.kind not in {"SUBSECTION", "CLAUSE"}
        provisions.append(mapping.Provision(
            r.citation_key, r.instrument_id, r.kind, r.number, r.heading,
            key_of.get(r.parent_id), unit, r.candidate, r.text_status != "UNREADABLE",
        ))  # fmt: skip
        if unit:
            line.append((r.document_id, r.citation_key))
    beside: dict[str, set[str]] = {}
    for n, (document, key) in enumerate(line):
        near = line[max(0, n - 2) : n + 3]
        beside.setdefault(key, set()).update(k for d, k in near if d == document and k != key)
    return mapping.Corpus(laws, provisions), {k: sorted(v) for k, v in beside.items()}


def solve(corpus: mapping.Corpus, item: mapping.Reference) -> list[mapping.Resolved]:
    if item.nature == "OFFICE":
        return [mapping.Resolved(Mapping.NON_STATUTORY_SOURCE, role=Role.ADMINISTRATIVE)]
    if item.nature == "GAZETTE":
        return [mapping.Resolved(Mapping.REFERENCE_REQUIRES_REVIEW, note="NOTICE_WITHOUT_A_TITLE")]
    if item.nature == "COURT":
        laws = corpus.find_judgment(" ".join(item.parts))
        note = "JUDGMENT_HELD" if len(laws) == 1 else "JUDGMENT_NOT_IDENTIFIED"
        return [mapping.Resolved(Mapping.NON_STATUTORY_SOURCE, laws if len(laws) == 1 else [],
                                 "CASE_NUMBER", role=Role.JUDICIAL, note=note)]  # fmt: skip
    laws, basis = corpus.find_law(item.title, item.url)
    if not laws and corpus.other_change(item.title):
        return [mapping.Resolved(Mapping.REFERENCE_REQUIRES_REVIEW,
                                 note="A_CHANGE_OF_THIS_YEAR_IS_HELD")]  # fmt: skip
    regulations = "regulation" in item.title.casefold()
    found = mapping.locate(item, regulations)
    return [mapping.resolve(corpus, laws, basis, c) for c in found or [None]]


def label(row: dict, corpus, beside) -> dict:
    solved = [(item, r) for item in mapping.references(row) for r in solve(corpus, item)]
    # Only the law itself counts here. Offices, court papers and changing laws are kept apart.
    law = [(i, r) for i, r in solved if i.nature == "LAW"]
    groups = mapping.required_groups([r for _, r in law])
    usable = [g for g in groups if g["retrievable"]]
    missing = [r for _, r in law if r.status == Mapping.MISSING_IN_CORPUS]
    unreadable = [r for _, r in law if r.status == Mapping.UNREADABLE_SOURCE]
    blocked = [g for g in groups if not g["retrievable"]]
    unsure = [r for _, r in solved if r.status in OPEN]
    action, control = row["expected_action"], row["expected_action"] in CONTROL_ACTIONS
    c = bool(usable) and not control
    why = None
    if not c:
        why = ("CONTROL" if control else "NO_REFERENCE" if not solved
               else "CITED_LAW_MISSING" if missing and not groups
               else "NOT_ALLOWED_AS_RESULT" if blocked or unreadable
               else "UNSURE_MAPPING" if unsure
               else "NO_CORE_PROVISION_CITED")  # fmt: skip
    return {
        "id": row["id"], "language": row["language"], "topic": row["topic"],
        "expected_action": action, "lane": row["lane"], "jurisdiction": row["jurisdiction"],
        "references": [
            {
                "title": i.title, "locator": list(i.parts), "lead": i.lead, "nature": i.nature,
                "basis_in_key": i.basis, "status": r.status.value, "law_basis": r.law_basis,
                "laws": r.laws, "cite": None if r.cite is None else
                {"kind": r.cite.kind, "number": r.cite.number, "clauses": list(r.cite.clauses),
                 "order": r.cite.order},
                "exact_keys": r.exact_keys, "accepted": r.accepted, "retrievable": r.retrievable,
                "role": r.role.value if r.role else None, "note": r.note,
                "confidence": "IDENTITY" if r.status in CONFIDENT else "NOT_CONFIDENT",
            }
            for i, r in solved
        ],
        "groups": usable, "blocked_groups": blocked,
        "neighbours": sorted({n for g in usable for a in g["accepted_ids"]
                              for n in beside.get(a, [])
                              if not any(mapping.covers(x, n) for h in usable
                                         for x in h["accepted_ids"])}),
        "missing": len(missing), "unresolved": len(unsure),
        "not_retrievable": len(blocked) + len(unreadable),
        "needs_review": bool(unsure or missing) or len(groups) > 1,
        "outside_c_because": why,
        "populations": {
            "A": True, "B": action == "ANSWER_WITH_LIMITS", "C": c,
            "D": c and not blocked and bool(law) and all(r.status in CONFIDENT for _, r in law),
            "E": action == "CLARIFY_FIRST", "F": action == "VERIFY_CURRENT_SOURCE", "G": control,
            "H": bool(unsure), "I": bool(missing), "end_to_end": bool(law) and not control,
        },
    }  # fmt: skip


def report(rows: list[dict]) -> dict:
    every = [r for x in rows for r in x["references"]]
    law = [r for r in every if r["nature"] == "LAW"]
    held = [r for r in law if r["laws"]]

    def named(test):
        return dict(Counter(r["title"] for r in every if test(r)).most_common())

    return {
        "warning": "Mapping confidence means identity of law and number, and not legal correctness",
        "references": len(every),
        "references_to_law": len(law),
        "status": dict(Counter(r["status"] for r in every).most_common()),
        "status_of_law": dict(Counter(r["status"] for r in law).most_common()),
        "notes": dict(Counter(r["note"] for r in every if r["note"]).most_common()),
        "roles": dict(Counter(r["role"] for r in every if r["role"]).most_common()),
        "how_the_law_was_found": dict(Counter(r["law_basis"] for r in law)),
        "laws_missing": named(lambda r: r["note"] == "LAW_NOT_HELD"),
        "provisions_missing_in_held_laws": dict(Counter(
            r["title"] for r in held if r["status"] == "MISSING_IN_CORPUS")),
        "amending_laws_missing": named(
            lambda r: r["note"] == "LAW_NOT_HELD" and "amend" in r["title"].casefold()),
        "judgments_not_identified": sum(r["note"] == "JUDGMENT_NOT_IDENTIFIED" for r in every),
        "judgments_held": sum(r["note"] == "JUDGMENT_HELD" for r in every),
        "administrative_references": named(lambda r: r["nature"] == "OFFICE"),
        "populations": {k: sum(x["populations"][k] for x in rows) for k in rows[0]["populations"]},
        "outside_c_because": dict(Counter(x["outside_c_because"] for x in rows
                                          if x["outside_c_because"])),
        "questions_for_review": sum(x["needs_review"] for x in rows),
        "required_groups_per_question": dict(sorted(Counter(
            len(x["groups"]) for x in rows if x["populations"]["C"]).items())),
    }  # fmt: skip


def table(path: Path, rows: list[dict]) -> None:
    fields = ["id", "title", "locator", "lead", "status", "note", "laws", "accepted", "role"]
    with path.open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fields, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: "; ".join(map(str, v)) if isinstance(v, list) else v
                             for k, v in r.items()})  # fmt: skip


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lock", action="store_true")
    parser.add_argument(
        "--open-titles",
        action="store_true",
        help="list titles and locators that did not map, without question ids",
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=0,
        help="show this many mapped references, without question ids",
    )
    args = parser.parse_args()
    if not os.environ.get("LOCAL_DATABASE_URL"):
        raise SystemExit("Set LOCAL_DATABASE_URL to the local corpus database first.")
    run = current_run()
    private = WORKSPACE / "private" / run.name
    if (run / "predictions.jsonl").exists() or (private / "mapping_manifest.json").exists():
        raise IntegrityError("The mapping is locked")
    checked = integrity.read_json(run / "dataset_validation.json")
    integrity.check_file(KEY, checked["files"]["key"]["sha256"])
    snapshot = snapshot_of(integrity.read_json(run / "freeze_manifest.json"))
    use_snapshot(snapshot)
    corpus, beside = load(read_only_engine(snapshot))
    rows = [label(r, corpus, beside) for r in integrity.read_lines(KEY)]
    found = report(rows)
    print(json.dumps(found, indent=1, ensure_ascii=False))
    if args.open_titles:
        for (title, locator, status, note), n in sorted(Counter(
            (r["title"], " • ".join(r["locator"]), r["status"], r["note"])
            for x in rows for r in x["references"]
            if r["nature"] == "LAW" and r["status"] not in CONFIDENT
        ).items()):  # fmt: skip
            print(f"{n} {status} {note} | {title} | {locator}")
    if args.sample:
        chosen = random.Random(5).sample([r for x in rows for r in x["references"]
                                          if r["accepted"]], args.sample)  # fmt: skip
        for r in chosen:
            print(r["title"], "|", " • ".join(r["locator"]), "->", r["exact_keys"], r["role"])
    if not args.lock:
        return 0
    every = [{"id": x["id"], **r} for x in rows for r in x["references"]]
    private.mkdir(parents=True, exist_ok=True)
    integrity.write_lines(private / "mapped_reference_key.jsonl", rows, seal=True)
    integrity.write_json(private / "reference_mapping_report.json", found, seal=True)
    table(private / "unresolved_references.csv",
          [r for r in every if r["status"] in {s.value for s in OPEN}])  # fmt: skip
    table(private / "corpus_coverage_gaps.csv",
          [r for r in every if r["status"] in {"MISSING_IN_CORPUS", "UNREADABLE_SOURCE"}
           or r["note"] == "JUDGMENT_NOT_IDENTIFIED"
           or (r["accepted"] and not r["retrievable"])])  # fmt: skip
    review = {x["id"] for x in rows if x["needs_review"]}
    table(private / "adjudication_required.csv", [r for r in every if r["id"] in review])
    names = ("mapped_reference_key.jsonl", "reference_mapping_report.json",
             "unresolved_references.csv", "corpus_coverage_gaps.csv",
             "adjudication_required.csv")  # fmt: skip
    for name in names:
        integrity.read_only(private / name)
    integrity.write_json(private / "mapping_manifest.json", {
        "locked_at": integrity.now(),
        "files": {n: integrity.sha256_file(private / n) for n in names},
        "key_sha256": checked["files"]["key"]["sha256"],
        "protocol_sha256": integrity.read_json(run / "protocol_seal.json")["sha256"],
        "mapper_sha256": integrity.sha256_file(REPOSITORY / "backend/phase2c/corpus_mapping.py"),
        "official_outcomes_existed": False,
    }, seal=True)  # fmt: skip
    print("Locked")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())

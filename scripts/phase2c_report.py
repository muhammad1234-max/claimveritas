"""Write the private report, the integrity record and the checksums. It never loads the search.

phase2c_report.py             private files in the results folder
phase2c_report.py --checksums hash every private file, at the very end
"""

import argparse
import json
import os
import sys
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "backend"))

from phase2c import integrity, scoring  # noqa: E402
from phase2c.workspace import (  # noqa: E402
    WORKSPACE,
    current_run,
    read_only_engine,
    snapshot_of,
    use_snapshot,
)

KEY = WORKSPACE / "private" / "ClaimVeritas_Phase2C_Key_150.jsonl"
NAMES = {
    "A": "A. All questions", "B": "B. Can be answered with limits",
    "C": "C. Has a cited provision that the search can return (main measure)",
    "D": "D. As C, with every reference mapped", "E": "E. Should ask first",
    "F": "F. Should check the current source", "G": "G. Should decline or refer",
    "H": "H. Has an uncertain mapping", "I": "I. Cites law that is not held",
    "end_to_end": "End to end. Cites law and is no control",
}  # fmt: skip


def words_of(engine, keys: list[str]) -> dict[str, dict]:
    """Heading and first words of the provisions on the page, from the local database."""
    from sqlalchemy import text

    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT citation_key, heading, left(raw_text, 260) AS words "
                 "FROM corpus_provisions WHERE citation_key = ANY(:k)"), {"k": keys},
        ).all()  # fmt: skip
    return {r.citation_key: {"heading": r.heading or "", "text": r.words or ""} for r in rows}


def page(run: Path) -> None:
    def read(name):
        return integrity.read_json(run / f"{name}.json")

    freeze = read("freeze_manifest")
    key = {r["id"]: r for r in integrity.read_lines(KEY)}
    labels = {r["id"]: r for r in integrity.read_lines(run / "mapped_reference_key.jsonl")}
    rows = integrity.read_lines(run / "per_question_results.jsonl")
    snapshot = snapshot_of(freeze)
    use_snapshot(snapshot)
    known = words_of(
        read_only_engine(snapshot), sorted({k for r in rows for k in r["top_results"]})
    )
    for r in rows:
        source, label = key[r["id"]], labels[r["id"]]
        accepted = [a for g in label["groups"] for a in g["accepted_ids"]]
        r.update(
            question=source["question"], criteria=source["answer_criteria"],
            check=source["check_or_ask"],
            references=[{k: x[k] for k in ("title", "locator", "status", "accepted")}
                        for x in label["references"]],
            results=[{"key": k, "hit": any(scoring.covers(a, k) for a in accepted),
                      **known.get(k, {"heading": "", "text": ""})} for k in r["top_results"]],
        )  # fmt: skip
    manifest = read("prediction_manifest")
    data = {
        "run": run.name, "commit": freeze["head"], "finished": manifest["last_finished_at"],
        "configuration": manifest["ticket"]["configuration_id"], "names": NAMES,
        "aggregate": read("aggregate_metrics"), "languages": read("language_metrics"),
        "domains": read("domain_metrics"), "safety": read("safety_metrics"),
        "failures": read("failure_summary"), "intervals": read("confidence_intervals"),
        "mapping": read("reference_mapping_report"), "rows": rows,
    }  # fmt: skip
    template = (REPOSITORY / "backend/phase2c/report_page.html").read_text(encoding="utf-8")
    body = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    (run / "private_report.html").write_text(template.replace("__DATA__", body), encoding="utf-8")


def record(run: Path) -> None:
    def read(name):
        return integrity.read_json(run / f"{name}.json")

    manifest, overlap, checked = (
        read("prediction_manifest"), read("overlap_analysis"), read("dataset_validation"),
    )  # fmt: skip
    mapping, freeze = read("mapping_manifest"), read("freeze_manifest")
    checks = integrity.read_lines(run / "freeze_checks.jsonl")
    start = manifest["first_finished_at"]
    integrity.write_json(run / "benchmark_integrity_report.json", {
        "benchmark_status": "PROVISIONAL_SILVER_STANDARD",
        "search_committed_at": "2026-12-26T05:23+05:00",
        "benchmark_received_at": "2026-12-26T12:37+05:00",
        "order": {
            "freeze": freeze["created_at"],
            "protocol": read("protocol_seal").get("sealed_at"),
            "mapping_locked": mapping["locked_at"], "first_outcome": start,
            "sealed": manifest["sealed_at"],
            "mapping_before_run": mapping["locked_at"] < start,
        },
        "exposure": [
            "The questions file, with topic and draft issue, was displayed in the context of the "
            "assistant that built the evaluation, before the protocol was written",
            "It was also displayed in the context of the assistant that coordinates the project",
            "The answer key was not displayed to either before the outcomes were sealed. Its law "
            "names and locators were read without question ids to build the mapping",
            "Both files were uploaded to the private project chat, so they are not only on the "
            "local disk",
        ],
        "effect_on_search": "None possible. The search was committed before the files arrived and "
                            "ran from a hashed copy",
        "runner": {
            "fields_available": ["id", "question"],
            "private_folder_closed": all(
                r["private_folder_closed_by_access_rights"] and r["private_files_refused_by_guard"]
                for r in manifest["runs"]),
            "refused_attempts_during_run": sum(r["refused_during_run"] for r in manifest["runs"]),
            "outcomes": manifest["outcomes"], "failed": manifest["failed"],
            "interruptions": manifest["interruptions"],
        },
        "freeze_checks": checks,
        "overlap": {"exact": len(overlap["exact"]), "near_pairs": len(overlap["near"]),
                    "flagged_questions": len(overlap["flagged"]),
                    "repeated_inside": len(overlap["repeated_inside_the_benchmark"])},
        "validation_problems": checked["problems"],
        "lawyer_reviewed": 0,
        "consumed": "These 150 questions are used now. A later measure on them is not fresh",
    })  # fmt: skip


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checksums", action="store_true")
    args = parser.parse_args()
    run = current_run()
    if args.checksums:
        files = {
            p.relative_to(run).as_posix(): integrity.sha256_file(p)
            for p in sorted(run.rglob("*"))
            if p.is_file() and p.name != "artifact_checksums.json"
        }
        integrity.write_json(run / "artifact_checksums.json", files)
        print(f"{len(files)} files")
        return 0
    if not os.environ.get("LOCAL_DATABASE_URL"):
        raise SystemExit("Set LOCAL_DATABASE_URL to the local corpus database first.")
    record(run)
    page(run)
    print("Written")
    return 0


if __name__ == "__main__":
    sys.exit(main())

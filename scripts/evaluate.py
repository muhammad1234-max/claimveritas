"""G8 offline evaluation only: validate, freeze human annotations, or run real tools/mock model."""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
import time
from contextlib import contextmanager
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import Settings  # noqa: E402
from app.evaluation.annotations import (  # noqa: E402
    ROLES,
    disagreements,
    freeze_reviewed,
    template,
    validate_form,
    validate_frozen,
)
from app.evaluation.benchmark import digest, validate  # noqa: E402
from app.evaluation.metrics import summarize, tool_outcomes  # noqa: E402
from app.evaluation.planning import plan  # noqa: E402
from app.evaluation.records import normalize  # noqa: E402
from app.workflow.mock import OfflineWorkflowModel  # noqa: E402
from app.workflow.offline import corpus_dependencies  # noqa: E402
from app.workflow.runner import run_isolated  # noqa: E402
from app.workflow.schemas import Limits  # noqa: E402


@contextmanager
def dependencies(url):
    with corpus_dependencies(ROOT, url) as tools:
        yield OfflineWorkflowModel("insufficient"), tools


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=["validate", "freeze", "offline", "annotations", "compare", "plan", "score"],
    )
    parser.add_argument("--dataset", type=Path, default=ROOT / "evaluation/candidates.json")
    parser.add_argument("--annotations", type=Path, nargs=3)
    parser.add_argument("--records", type=Path, help="Index of existing saved runs, never dispatch")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/g8-offline")
    args = parser.parse_args()
    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    sections = {
        s["id"]: s
        for s in json.loads((ROOT / "data/parsed/sections.json").read_text(encoding="utf-8"))
    }
    validate(dataset, sections)
    from app.ingestion.snapshot import load_snapshot

    snapshot = load_snapshot(ROOT / "data")
    if dataset["source_sha256"] != snapshot["manifest"]["raw_sha256"]:
        raise ValueError("Benchmark source pin mismatch")
    if args.command == "validate":
        if dataset["status"] == "frozen":
            validate_frozen(dataset, snapshot)
            print(
                "20 source-bound reference cases valid; protocol=" + dataset["annotation_protocol"]
            )
        else:
            print("20 source-bound candidates valid; human labels remain pending.")
        return
    if args.command == "annotations":
        args.output.mkdir(parents=True, exist_ok=False)
        from app.ingestion.storage import source_records

        for role in ROLES:
            with (args.output / f"{role}.json").open("x", encoding="utf-8") as handle:
                json.dump(template(dataset, role), handle, indent=2)
        with (args.output / "audited-references.json").open("x", encoding="utf-8") as handle:
            json.dump(
                [r for r in source_records(snapshot)["section_references"] if r["verified"]],
                handle,
                indent=2,
            )
        print("Blank independent-review package created; no human judgments supplied.")
        return
    if args.command == "plan":
        with args.output.open("x", encoding="utf-8") as handle:
            json.dump(plan(dataset), handle, indent=2)
        print("Offline cost/readiness plan written; permission_to_dispatch=false.")
        return
    if args.command == "compare":
        if not args.annotations:
            parser.error("Provide both reviewers and the pending adjudication form")
        first, second, _ = [json.loads(p.read_text(encoding="utf-8")) for p in args.annotations]
        for form, role in zip((first, second), ROLES[:2], strict=True):
            validate_form(dataset, form, role, snapshot)
        if first["annotator"].strip().casefold() == second["annotator"].strip().casefold():
            raise ValueError("Two independent named reviewers required")
        with args.output.open("x", encoding="utf-8") as handle:
            json.dump(
                dict(
                    dataset_sha256=digest(dataset),
                    differences=disagreements(first, second),
                    original_reviews=[first, second],
                    adjudication_pending=True,
                ),
                handle,
                indent=2,
            )
        return
    if args.command == "freeze":
        if not args.annotations:
            parser.error("Three completed independent/adjudication forms required")
        result = freeze_reviewed(
            dataset,
            *(json.loads(p.read_text(encoding="utf-8")) for p in args.annotations),
            snapshot,
        )
        # Exclusive creation prevents silently overwriting a frozen benchmark.
        with args.output.open("x", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2)
        return
    if dataset["status"] == "frozen":
        validate_frozen(dataset, snapshot)
    if args.command == "score":
        validate_frozen(dataset, snapshot)
        if args.records is None:
            parser.error("Provide a read-only saved-run index")
        from app.verification.service import QuoteVerifier
        from sqlalchemy import create_engine
        from sqlalchemy.engine import make_url

        index = json.loads(args.records.read_text(encoding="utf-8"))
        ids = [r["id"] for r in index]
        cases = {c["id"]: c for c in dataset["cases"]}
        if len(set(ids)) != len(ids) or set(ids) - set(cases):
            raise ValueError("Duplicate/unknown saved benchmark result")
        url = make_url(Settings(_env_file=ROOT / ".env").database_url.get_secret_value())
        if url.host not in {"localhost", "127.0.0.1", "::1"}:
            raise ValueError("Read-only scoring requires the local pinned source database")
        db = create_engine(url, connect_args={"connect_timeout": 5}, hide_parameters=True)
        records = []
        try:
            with db.connect() as connection:
                from sqlalchemy import text

                connection.execute(text("SET TRANSACTION READ ONLY"))
                connection.execute(text("SET LOCAL statement_timeout='5s'"))
                verifier = QuoteVerifier(connection, snapshot)
                for entry in index:
                    saved = json.loads(Path(entry["path"]).read_text(encoding="utf-8-sig"))
                    payload = saved.get("result", saved)
                    if (
                        payload["assessment_mode"] != "hosted"
                        or payload["run_id"] != entry["run_id"]
                    ):
                        raise ValueError("Final scoring requires identified hosted runs, not mocks")

                    def quote_check(e):
                        proof = dict(e["source_provenance"], quote=e["quote"])
                        return verifier.serialize(proof).get("verified") is True

                    records.append(
                        normalize(
                            cases[entry["id"]],
                            payload,
                            snapshot,
                            quote_check,
                            ledger=saved.get("receipt", {}).get("ledger", saved.get("ledger")),
                            retrieval_probe=entry.get("retrieval_probe"),
                        )
                    )
        finally:
            db.dispose()
        summary = summarize(
            dataset["cases"],
            records,
            labelled=True,
            input_usd_per_million=2,
            output_usd_per_million=10,
        )
        summary.update(
            annotation_protocol=dataset["annotation_protocol"],
            reference_provenance=dataset.get(
                "reference_provenance", "independently_human_generated_v2"
            ),
            independently_human_generated=dataset.get("independently_human_generated", True),
            human_validated=dataset.get(
                "human_validated", dataset["annotation_protocol"] != "dual-model-ai-exploratory-v1"
            ),
            primary_metric_label="verdict_agreement_with_ai_annotated_reference"
            if dataset["annotation_protocol"] == "dual-model-ai-exploratory-v1"
            else "verdict_accuracy_against_validated_references",
            reference_limitations=dataset.get("limitations", []),
            source_sha256=dataset["source_sha256"],
            document_id=dataset["document_id"],
            model="openai:gpt-6.1-sol",
            input_usd_per_million=2,
            output_usd_per_million=10,
            pricing_basis="recorded_standard_uncached_estimate_reconfirm_before_execution",
            commit=subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
            ).strip(),
            evaluator_file_hashes={
                str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (ROOT / "backend/app/evaluation").glob("*.py")
            },
            prompt_code_sha256=hashlib.sha256(
                (ROOT / "backend/app/workflow/nodes.py").read_bytes()
            ).hexdigest(),
            records_sha256=digest(records),
        )
        args.output.mkdir(parents=True, exist_ok=False)
        for name, value in (
            ("cases", records),
            (
                "summary",
                dict(
                    summary,
                    benchmark_sha256=dataset["benchmark_sha256"],
                    mode="read_only_hosted_scoring",
                ),
            ),
        ):
            (args.output / f"{name}.json").write_text(json.dumps(value, indent=2), encoding="utf-8")
        with (args.output / "cases.csv").open("x", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=[
                    "id",
                    "status",
                    "verdict",
                    "failure_reasons",
                    "provider_failure",
                    "budget_stop",
                    "latency_seconds",
                ],
            )
            writer.writeheader()
            writer.writerows({k: r.get(k) for k in writer.fieldnames} for r in records)
        (args.output / "summary.md").write_text(
            "# Read-only hosted evaluation\n\nNo provider calls made by scorer.\n\n```json\n"
            + json.dumps(summary, indent=2)
            + "\n```\n",
            encoding="utf-8",
        )
        return
    settings = Settings(_env_file=ROOT / ".env")
    if settings.live_llm_enabled:
        raise ValueError("Offline evaluation refuses enabled live calls")
    args.output.mkdir(parents=True, exist_ok=False)
    records = []
    for case in dataset["cases"]:
        started = time.perf_counter()
        row = dict(id=case["id"], status="failed")
        try:
            run = run_isolated(
                case["claim"], partial(dependencies, settings.database_url.get_secret_value())
            )
            (args.output / (case["id"] + ".json")).write_text(json.dumps(run, indent=2))
            results = run["atomic_results"]
            if len(results) != 1:
                raise ValueError("Single-claim benchmark requires one atomic result")
            result = results[0]
            checks = []
            for e in result["evidence"]:
                c = e["citation"]
                checks.append(
                    c["verified"] is True
                    and c["corpus_sha256"] == dataset["source_sha256"]
                    and c["quote"]
                    == sections[c["canonical_section_id"]]["raw_text"][c["start"] : c["end"]]
                )
            events = run["trace"]
            row.update(
                status=run["status"],
                verdict=result["machine_verdict"],
                needs_review=result["needs_review"],
                quote_checks=checks,
                tool_checks=tool_outcomes(events),
                initial_top5=[h["section_id"] for h in result["attempts"][0]["initial"]][:5]
                if result["attempts"]
                else [],
                provider_usage=None,
                usage=run["usage"],
            )
        except Exception:
            row["error"] = "case_execution_or_validation_failure"
        row["latency_seconds"] = time.perf_counter() - started
        records.append(row)
        print(case["id"], row["status"], flush=True)
    if dataset["status"] == "frozen":
        if dataset["benchmark_sha256"] != digest(
            {k: v for k, v in dataset.items() if k != "benchmark_sha256"}
        ):
            raise ValueError("Frozen benchmark hash mismatch")
    summary = summarize(dataset["cases"], records, labelled=dataset["status"] == "frozen")
    summary.update(
        mode="offline-mock-engineering-only",
        dataset_sha256=digest(dataset),
        source_sha256=dataset["source_sha256"],
        commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        model="offline-scripted-mock",
        scenario="insufficient",
        prompt_sha256=digest((ROOT / "backend/app/workflow/nodes.py").read_text()),
        settings=Limits().model_dump(),
        embedding_model=json.loads((ROOT / "data/embedding_model.json").read_text()),
        evaluator_sha256=digest(Path(__file__).read_text(encoding="utf-8")),
        working_tree_dirty=bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True)
        ),
        gold_status=dataset.get("reference_provenance", "human-adjudicated")
        if dataset["status"] == "frozen"
        else "pending-human-annotation",
    )
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2))
    (args.output / "cases.json").write_text(json.dumps(records, indent=2))
    with (args.output / "cases.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["id", "status", "verdict", "latency_seconds"])
        writer.writeheader()
        writer.writerows({k: r.get(k) for k in writer.fieldnames} for r in records)
    (args.output / "summary.md").write_text(
        "# Offline engineering run\n\nMock judgments; see gold_status. "
        "No real-model accuracy claim.\n\n"
        + "```json\n"
        + json.dumps(summary, indent=2)
        + "\n```\n"
    )


if __name__ == "__main__":
    main()

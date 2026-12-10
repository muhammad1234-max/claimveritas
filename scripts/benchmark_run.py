"""Prepare or execute small owner-authorized batches through the normal local API."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import Settings  # noqa: E402
from app.core.groq_diagnostic_trial import _write_exclusive  # noqa: E402
from app.core.openai_session import SessionStore  # noqa: E402
from app.evaluation.runner import LocalAPI, execute_batch, prepare_batch  # noqa: E402
from app.workflow.offline import corpus_dependencies  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "execute-approved"])
    parser.add_argument("--dataset", required=True, type=Path)
    parser.add_argument("--ids", nargs="+")
    parser.add_argument("--session")
    parser.add_argument("--benchmark-cohort-id")
    parser.add_argument(
        "--case-failure-policy",
        choices=["continue_contained_decomposition_only_v1", "continue_accounted_case_failures_v1"],
    )
    parser.add_argument("--max-micro-usd", type=int, default=1000000)
    parser.add_argument("--max-run-micro-usd", type=int, default=300000)
    parser.add_argument("--max-requests", type=int, default=78)
    parser.add_argument("--max-tokens", type=int, default=200000)
    parser.add_argument("--max-run-tokens", type=int, default=100000)
    args = parser.parse_args()
    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    if args.command == "prepare":
        p = prepare_batch(
            ROOT,
            dataset,
            args.ids,
            max_micro_usd=args.max_micro_usd,
            max_run_micro_usd=args.max_run_micro_usd,
            max_requests=args.max_requests,
            max_tokens=args.max_tokens,
            max_run_tokens=args.max_run_tokens,
            benchmark_cohort_id=args.benchmark_cohort_id,
            case_failure_policy=args.case_failure_policy,
        )
        store = SessionStore(ROOT, p.session_id)
        print(
            json.dumps(
                dict(
                    session_id=p.session_id,
                    manifest_sha256=store.manifest_digest,
                    permission_to_dispatch=False,
                )
            )
        )
        return
    store = SessionStore(ROOT, args.session)
    with corpus_dependencies(ROOT, Settings().database_url.get_secret_value()) as tools:

        def probe(claim):
            found = tools.retrieve(claim)
            return dict(
                query=claim,
                source_sha256=store.policy.source_sha256,
                initial_top5=[r["section_id"] for r in found["results"]],
            )

        def quote(evidence):
            return (
                tools.serialize(dict(evidence["source_provenance"], quote=evidence["quote"])).get(
                    "verified"
                )
                is True
            )

        index = execute_batch(ROOT, dataset, store, LocalAPI(), probe, quote)
    output = store.directory / "records-index.json"
    # Immutable, reproducible indices: rerunning can read back; it never re-POSTs.
    if not output.exists():
        _write_exclusive(output, index)
    print(
        json.dumps(dict(records_index=str(output), cases=len(index), accounting=store.accounting()))
    )
    # Saving a failed case is not successful completion of the scheduled batch.
    # Contained failures may finish the batch; a session safety stop must be nonzero.
    batch = json.loads((store.directory / "benchmark.json").read_text(encoding="utf-8"))
    if (store.directory / "stopped.json").exists() or len(index) != len(batch["cases"]):
        raise SystemExit(2)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print(
            '{"status":"blocked_or_stopped","error":"inspect_preserved_session_and_case_records"}'
        )
        raise SystemExit(2) from None

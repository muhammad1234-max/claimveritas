"""Scoped CLI trial. Default is preflight. Live execution needs a separately approved grant."""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.groq_trial_admission import AccountProof, live_blockers, load_manifest, make_manifest  # noqa: E402
from app.core.groq_workflow_guard import read_record  # noqa: E402
from app.workflow.groq_cli import prepare_live, prepare_offline, read_trial, run_trial  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--prepare-live", action="store_true")
    actions.add_argument("--execute-approved", action="store_true")
    actions.add_argument("--run-offline", action="store_true")
    actions.add_argument("--read", action="store_true")
    parser.add_argument("--allocation", default="art11-cli-v1")
    parser.add_argument(
        "--quota-file", type=Path, default=ROOT / "docs/groq-cli-quota.example.json"
    )
    args = parser.parse_args()
    try:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.allocation):
            raise ValueError()
        base = ROOT / "artifacts/groq-cli"
        if args.run_offline:
            directory = base / "offline" / args.allocation
            prepare_offline(ROOT, directory)
            report = run_trial(ROOT, directory)
        elif args.read or args.execute_approved:
            directory = base / args.allocation
            # Offline reads are explicitly separated; live flag cannot turn an offline grant live.
            if not directory.exists():
                directory = base / "offline" / args.allocation
            manifest = load_manifest(directory)
            if args.execute_approved and manifest["mode"] != "hosted_https":
                raise ValueError()
            report = read_trial(ROOT, directory) if args.read else run_trial(ROOT, directory)
        else:
            proof = AccountProof.model_validate(read_record(args.quota_file))
            if args.prepare_live:
                report = prepare_live(ROOT, base / args.allocation, proof)
            else:
                manifest = make_manifest(ROOT, proof, mode="hosted_https")
                report = {
                    "status": "blocked",
                    "blockers": live_blockers(ROOT, manifest)
                    + ["separate_execution_approval_required"],
                    "hosted_requests": 0,
                }
        print(json.dumps(report, indent=2, allow_nan=False))
        if report.get("status") == "blocked":
            raise SystemExit(2)
    except KeyboardInterrupt:
        print(
            '{"status":"interrupted","action":"use_read_only_recovery;never_redispatch_consumed_allocation"}'
        )
        raise SystemExit(130) from None
    except Exception:
        print(
            '{"status":"blocked","error":"scoped_trial_failure_or_consumed_allocation","hosted_requests":"unknown_if_interrupted;inspect_ledger"}'
        )
        raise SystemExit(2) from None

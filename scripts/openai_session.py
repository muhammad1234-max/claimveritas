"""Prepare/inspect local session policy; no provider request or application enablement."""

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.groq_diagnostic_trial import _write_exclusive  # noqa: E402
from app.core.openai_session import OwnerApproval, SessionStore, make_policy, prepare  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "inspect", "record-owner-approval"])
    parser.add_argument("--session")
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--account-evidence", type=Path)
    parser.add_argument("--owner-authorized", action="store_true")
    parser.add_argument("--max-runs", type=int, default=1)
    parser.add_argument("--max-requests", type=int, default=26)
    parser.add_argument("--max-micro-usd", type=int, default=200000)
    parser.add_argument("--max-run-micro-usd", type=int, default=200000)
    parser.add_argument("--max-tokens", type=int, default=100000)
    parser.add_argument("--max-run-tokens", type=int, default=100000)
    args = parser.parse_args()
    if args.command == "prepare":
        policy = make_policy(
            ROOT,
            mode="hosted",
            max_runs=args.max_runs,
            max_requests=args.max_requests,
            max_run_requests=min(26, args.max_requests),
            max_micro_usd=args.max_micro_usd,
            max_run_micro_usd=args.max_run_micro_usd,
            max_tokens=args.max_tokens,
            max_run_tokens=args.max_run_tokens,
        )
        prepare(ROOT, policy)
        store = SessionStore(ROOT, policy.session_id)
        print(
            json.dumps(
                dict(
                    session_id=policy.session_id,
                    manifest_sha256=store.manifest_digest,
                    permission_to_dispatch=False,
                    policy=policy.model_dump(),
                ),
                indent=2,
            )
        )
        return
    store = SessionStore(ROOT, args.session)
    if args.command == "record-owner-approval":
        if (
            not args.owner_authorized
            or args.manifest_sha256 != store.manifest_digest
            or args.account_evidence is None
        ):
            raise ValueError("Separate owner authorization for this exact digest required")
        # This command must only be invoked after the owner's explicit approval.
        raw = json.loads(args.account_evidence.read_text(encoding="utf-8"))
        approval = OwnerApproval.model_validate(
            dict(
                raw,
                manifest_sha256=store.manifest_digest,
                approved_at=time.time(),
                expires_at=time.time() + 7200,
            )
        )
        _write_exclusive(store.directory / "owner-approval.json", approval.model_dump())
    blockers = []
    try:
        store.verify()
    except Exception:
        blockers = ["fresh_digest_bound_owner_credit_quota_model_pricing_approval_required"]
    print(
        json.dumps(
            dict(
                session_id=store.session_id,
                manifest_sha256=store.manifest_digest,
                accounting=store.accounting(),
                blockers=blockers,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print('{"status":"blocked","error":"session_preflight_failed"}')
        raise SystemExit(2) from None

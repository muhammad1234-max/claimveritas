"""Second diagnostic trial: explicit allocation and execution, dry-run by default."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.groq_diagnostic_trial import allocate, execute_once, prepare  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--allocate-approved", action="store_true")
    group.add_argument("--execute-approved", action="store_true")
    args = parser.parse_args()
    try:
        if args.allocate_approved:
            result = allocate(ROOT)
        elif args.execute_approved:
            result = execute_once(ROOT)
        else:
            result = prepare(ROOT)
        print(json.dumps(result, indent=2, allow_nan=False))
    except Exception:
        # No traceback can expose private config/provider text. Never auto-retry.
        print('{"status":"blocked","error":"trial_guard_or_preflight_failure"}')
        raise SystemExit(1) from None

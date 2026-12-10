"""Third trial, dry-run by default. Execution requires separate explicit owner approval."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.groq_third_trial import allocate, execute_once, prepare  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--allocate-approved-preparation", action="store_true")
    group.add_argument("--execute-approved", action="store_true")
    args = parser.parse_args()
    try:
        if args.execute_approved:
            result = execute_once(ROOT)
        else:
            result = allocate(ROOT) if args.allocate_approved_preparation else prepare(ROOT)
        print(json.dumps(result, indent=2, allow_nan=False))
    except Exception:
        print('{"status":"blocked","error":"third_trial_preflight_or_allocation_failure"}')
        raise SystemExit(1) from None

"""Dry-run by default. --execute-approved is reserved for separate explicit approval."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.groq_trial import execute_once, prepare  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-approved", action="store_true")
    args = parser.parse_args()
    try:
        result = execute_once(ROOT) if args.execute_approved else prepare(ROOT)
    except Exception:
        print("Trial blocked or failed. Check local configuration/reservation; no automatic retry.")
        return 1
    print(json.dumps(result, indent=2))
    return 0 if not args.execute_approved or result["status"] == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())

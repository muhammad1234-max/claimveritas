"""Prepare/read only by default. Execution needs a separate exact-manifest owner grant."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.openai_diagnostic import (  # noqa: E402
    DIRECTORY,
    digest,
    execute_approved,
    local_blockers,
    prepare,
    read_record,
    verify,
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group()
    actions.add_argument("--prepare", action="store_true")
    actions.add_argument("--execute-approved", action="store_true")
    args = parser.parse_args()
    directory = ROOT / DIRECTORY
    try:
        if args.execute_approved:
            report = execute_approved(ROOT, directory)
        else:
            manifest = prepare(ROOT, directory) if args.prepare else verify(ROOT, directory)
            report = {
                "manifest": manifest,
                "manifest_sha256": digest(manifest),
                "local_blockers": local_blockers(ROOT),
                "authorization_record": read_record(directory / "authorization-required.json"),
                "consumed": (directory / "authorization-consumed.json").exists(),
                "result": read_record(directory / "result.json")
                if (directory / "result.json").exists()
                else None,
            }
        print(json.dumps(report, indent=2))
    except Exception:
        print('{"status":"blocked","error":"diagnostic_preflight_or_consumed_allocation"}')
        raise SystemExit(2) from None

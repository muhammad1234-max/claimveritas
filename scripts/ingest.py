"""G1 filesystem snapshot builder/checker, deliberately independent of DB/LLMs."""

import argparse
import json
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
build = import_module("app.ingestion.snapshot").build


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Validate pinned bytes; do not write.")
    cli.add_argument(
        "--fetch-missing", action="store_true", help="Opt-in official source download."
    )
    args = cli.parse_args()
    try:
        print(
            json.dumps(
                build(ROOT / "data", check=args.check, fetch_missing=args.fetch_missing), indent=2
            )
        )
    except (ValueError, OSError) as error:
        cli.exit(1, f"Snapshot validation failed: {error}\n")

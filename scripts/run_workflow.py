"""G5 offline workflow runner. A JSON scenario supplies every scripted model output."""

import argparse
import json
import sys
from functools import partial
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend" if (ROOT / "backend").is_dir() else ROOT))
offline = import_module("app.workflow.offline")
runner = import_module("app.workflow.runner")
Limits = import_module("app.workflow.schemas").Limits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", type=Path, help="JSON fixture with input_text and responses")
    parser.add_argument("--timeout", type=float, default=90.0)
    args = parser.parse_args()
    if args.scenario.stat().st_size > 200000:
        raise ValueError("Scenario exceeds the fixture size limit.")
    scenario = offline.Scenario.model_validate_json(args.scenario.read_text(encoding="utf-8"))
    result = runner.run_isolated(
        scenario.input_text,
        partial(offline.local_dependencies, ROOT, scenario),
        limits=Limits(timeout_seconds=args.timeout),
    )
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["status"] == "completed" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError):
        sys.exit("Invalid scenario, input or local workflow setup.")

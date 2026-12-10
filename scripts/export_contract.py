"""Export deterministic OpenAPI without starting servers, DB or model clients."""

import argparse
import json
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

app = import_module("app.main").app

parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
args = parser.parse_args()
target = ROOT / "contracts" / "openapi.json"
content = json.dumps(app.openapi(), indent=2, ensure_ascii=False) + "\n"
if args.check:
    if not target.exists() or target.read_text(encoding="utf-8") != content:
        raise SystemExit(
            "OpenAPI drift: run scripts/export_contract.py and regenerate frontend types."
        )
    print("OpenAPI matches the backend contract.")
else:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8", newline="\n")
    print("Exported contracts/openapi.json")

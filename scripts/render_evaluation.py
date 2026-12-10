"""Export real saved scorer output to HTML/SVG. No provider, inference or database writes."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.evaluation.annotations import validate_frozen  # noqa: E402
from app.evaluation.reporting import figures  # noqa: E402
from app.ingestion.snapshot import load_snapshot  # noqa: E402

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset", type=Path, required=True)
    p.add_argument("--scores", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    dataset = json.loads(args.dataset.read_text(encoding="utf-8"))
    validate_frozen(dataset, load_snapshot(ROOT / "data"))
    summary = json.loads((args.scores / "summary.json").read_text(encoding="utf-8"))
    records = json.loads((args.scores / "cases.json").read_text(encoding="utf-8"))
    exported = figures(dataset, summary, records)
    args.output.mkdir(parents=True, exist_ok=False)
    for name, content in exported.items():
        (args.output / name).write_text(content, encoding="utf-8")
    print(json.dumps(dict(files=list(exported), provider_calls=0)))

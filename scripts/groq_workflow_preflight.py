"""Offline-only preflight; no authorization consumption or live execution option."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.groq_workflow_guard import FreeQuota, read_record  # noqa: E402
from app.workflow.groq_quota_preflight import assess_preflight, probe_context, project_plan  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quota-file", type=Path, required=True)
    args = parser.parse_args()
    try:
        quota = FreeQuota.model_validate(read_record(args.quota_file))
        report = assess_preflight(project_plan(ROOT, quota), probe_context(ROOT))
        print(json.dumps(report, indent=2, allow_nan=False))
        raise SystemExit(2 if report["blockers"] else 0)
    except Exception:
        print('{"status":"blocked","error":"offline_preflight_failure","hosted_requests":0}')
        raise SystemExit(2) from None

"""Offline-only paired optimization check; cannot authorize or dispatch live requests."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.groq_workflow_guard import FreeQuota, read_record  # noqa: E402
from app.workflow.groq_optimization_preflight import paired_probe  # noqa: E402

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quota-file", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = paired_probe(ROOT, FreeQuota.model_validate(read_record(args.quota_file)))
        print(json.dumps(result, indent=2, allow_nan=False))
        raise SystemExit(2)
    except Exception:
        print(
            '{"status":"blocked","error":"offline_optimization_preflight_failure","hosted_requests":0}'
        )
        raise SystemExit(2) from None

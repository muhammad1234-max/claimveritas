"""Explicit public tokenizer-data download; never invoked by inference or tests."""

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    pin = json.loads((ROOT / "data/groq_tokenizer.json").read_text())
    target = ROOT / ".cache/groq" / pin["cache_file"]
    try:
        if (
            pin["url"] != "https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken"
            or pin["cache_file"] != "o200k_base.tiktoken"
            or pin["sha256"] != "446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d"
        ):
            raise ValueError("Unexpected vocabulary source")
        if target.exists():
            raw = target.read_bytes()
        else:
            with urllib.request.urlopen(pin["url"], timeout=30) as response:
                raw = response.read(8000001)
        if len(raw) > 8000000 or hashlib.sha256(raw).hexdigest() != pin["sha256"]:
            raise ValueError("Vocabulary digest mismatch")
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            # Reuse the existing exclusive/fsynced writer's durability semantics for bytes.
            import os

            with target.open("xb") as handle:
                handle.write(raw)
                handle.flush()
                os.fsync(handle.fileno())
        print(json.dumps({"status": "verified", "bytes": len(raw), "sha256": pin["sha256"]}))
    except Exception:
        print('{"status":"blocked","error":"tokenizer_preparation_failed"}')
        sys.exit(1)

"""Paths, readers and one writer that can only write into the audit folder."""

import csv
import hashlib
import json
import os
from pathlib import Path

WORKSPACE = Path(os.environ.get("PHASE2C_WORKSPACE", r"C:\ClaimVeritas-Evaluation"))
RUN = "phase2c-20261226-01"
AUDIT_ID = os.environ.get("PHASE2C_AUDIT_ID", "phase2c1-20261226-01")
AUDIT = WORKSPACE / "audit-2c1" / AUDIT_ID
RESULTS, PRIVATE = WORKSPACE / "results" / RUN, WORKSPACE / "private"
SNAPSHOT = WORKSPACE / "frozen" / "4c8e19b15177"
KEY = PRIVATE / "ClaimVeritas_Phase2C_Key_150.jsonl"
BLIND = WORKSPACE / "blind" / "Karachi_Blind_150.jsonl"
MAPPED = PRIVATE / RUN / "mapped_reference_key.jsonl"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def load(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def lines(path: Path) -> list[dict]:
    text = Path(path).read_bytes().decode("utf-8")
    return [json.loads(x) for x in text.split("\n") if x.strip()]


def _inside(name: str) -> Path:
    path = (AUDIT / name).resolve()
    if AUDIT.resolve() not in path.parents:
        raise PermissionError("The audit writes only into its own folder")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def write_text(name: str, text: str) -> Path:
    path = _inside(name)
    path.write_bytes(text.encode("utf-8"))
    return path


def write_json(name: str, value) -> Path:
    return write_text(name, json.dumps(value, indent=1, ensure_ascii=False) + "\n")


def write_lines(name: str, rows) -> Path:
    return write_text(name, "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def write_csv(name: str, rows: list[dict], fields: list[str] | None = None) -> Path:
    path = _inside(name)
    fields = fields or list(dict.fromkeys(k for r in rows for k in r))
    with path.open("w", encoding="utf-8-sig", newline="") as out:
        writer = csv.DictWriter(out, fields, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False)
                             if isinstance(v, (list, dict, tuple)) else v
                             for k, v in r.items()})  # fmt: skip
    return path

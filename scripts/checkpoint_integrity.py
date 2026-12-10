"""Read-only inventory; compare preserved files and pre-existing PostgreSQL rows."""

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import Settings  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402

FROZEN = (
    "documents",
    "sections",
    "section_references",
    "reference_diagnostics",
    "embedding_profiles",
    "section_embeddings",
    "embedding_chunks",
)
HISTORY = ("runs", "atomic_results", "evidence_spans", "review_decisions")


def inventory():
    files = {}
    for directory in ("data", "artifacts", "evaluation", "docs/presentation-assets"):
        for path in (ROOT / directory).rglob("*"):
            name = path.relative_to(ROOT).as_posix()
            if (
                path.is_file()
                and "__pycache__" not in name
                and not name.endswith(".pyc")
                and not name.startswith("artifacts/final-mvp")
            ):
                files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    engine = create_engine(
        Settings(_env_file=ROOT / ".env").database_url.get_secret_value(),
        hide_parameters=True,
        connect_args={"connect_timeout": 5},
    )
    rows = {}
    with engine.connect() as conn:
        for table in (*FROZEN, *HISTORY):
            query = (
                "SELECT encode(sha256(convert_to(row_to_json(t)::text,'UTF8')),'hex') "
                f"FROM {table} t"
            )
            rows[table] = sorted(conn.execute(text(query)).scalars())
        rows["migration"] = conn.execute(
            text("SELECT version_num FROM alembic_version")
        ).scalar_one()
    engine.dispose()
    return dict(files=files, rows=rows)


def compare(before, after):
    for name, expected in before["files"].items():
        if after["files"].get(name) != expected:
            raise ValueError(f"Protected file changed: {name}")
    for name, expected in before["rows"].items():
        actual = after["rows"][name]
        if name in FROZEN or name == "migration":
            if actual != expected:
                raise ValueError(f"Frozen database changed: {name}")
        elif not set(expected).issubset(actual):
            raise ValueError(f"Historical database rows changed: {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["capture", "check"])
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    value = inventory()
    if args.action == "capture":
        with args.path.open("x", encoding="utf-8") as handle:
            json.dump(value, handle, indent=2)
    else:
        compare(json.loads(args.path.read_text(encoding="utf-8")), value)
    print(
        json.dumps(
            dict(
                action=args.action,
                preserved=True,
                rows={k: len(v) if isinstance(v, list) else v for k, v in value["rows"].items()},
            )
        )
    )

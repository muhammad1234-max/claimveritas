"""Where the private files live, and how a stage loads the frozen search."""

import os
import sys
from pathlib import Path

from .integrity import IntegrityError

WORKSPACE = Path(os.environ.get("PHASE2C_WORKSPACE", r"C:\ClaimVeritas-Evaluation"))
MODELS = (
    ".cache/models/multilingual-e5-small-614241f622f5",
    ".cache/models/mmarco-minilm-l12-1427fd652930",
)
PRIVATE_CACHES = ("data/raw/legal_corpus/vectors", "data/raw/legal_corpus/lexical")
SEARCH_FILES = [
    "backend/app/**/*.py", "backend/pyproject.toml", "backend/uv.lock", "scripts/legal_index.py",
    "scripts/retrieval_*.py", "data/karachi/**/*.json", ".cache/models/**/*",
    "data/raw/legal_corpus/vectors/*.npz", "data/raw/legal_corpus/lexical/*.npz",
]  # fmt: skip


def current_run() -> Path:
    marker = WORKSPACE / "results" / "current_run.txt"
    if not marker.exists():
        raise IntegrityError("Freeze the search first")
    return WORKSPACE / "results" / marker.read_text(encoding="utf-8").strip()


def snapshot_of(manifest: dict) -> Path:
    path = Path(manifest["snapshot"])
    if not (path / "backend" / "app").is_dir():
        raise IntegrityError("The snapshot of the search is missing")
    return path


def use_snapshot(snapshot: Path) -> None:
    """Import `app` from the snapshot. Anything loaded from elsewhere stops the stage."""
    if "app" in sys.modules:
        raise IntegrityError("The search was loaded before the snapshot was chosen")
    sys.path.insert(0, str(snapshot / "backend"))
    import app

    if Path(app.__path__[0]).resolve() != (snapshot / "backend" / "app").resolve():
        raise IntegrityError("The search was not loaded from the snapshot")


def read_only_engine(snapshot: Path):
    """The local corpus database, in sessions that cannot write. No other address is accepted."""
    from sqlalchemy import event, text

    from app.core.database import database_engine, database_target

    os.environ["CLAIMVERITAS_ENV"] = "local"
    if not os.environ.get("LOCAL_DATABASE_URL"):
        raise IntegrityError("LOCAL_DATABASE_URL is not set in this process")
    target = database_target()
    if (
        target.hosted
        or target.url.host != "127.0.0.1"
        or target.url.database != ("claimveritas_karachi")
    ):
        raise IntegrityError("This is not the local corpus database")
    engine = database_engine(target)

    @event.listens_for(engine, "connect")
    def protect(connection, _):
        before = connection.autocommit
        connection.autocommit = True
        connection.execute("SET default_transaction_read_only = on")
        connection.autocommit = before

    with engine.connect() as connection:
        if connection.scalar(text("SHOW transaction_read_only")) != "on":
            raise IntegrityError("The database session is not read-only")
    return engine

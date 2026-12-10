"""G2 corpus storage commands. No hosted API, hybrid retrieval or graph traversal."""

import argparse
import json
import os
import sys
import time
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend" if (ROOT / "backend").is_dir() else ROOT))
embedding = import_module("app.ingestion.embeddings")
storage = import_module("app.ingestion.storage")
snapshot_module = import_module("app.ingestion.snapshot")
Settings = import_module("app.core.config").Settings
sqlalchemy = import_module("sqlalchemy")


def engine():
    return sqlalchemy.create_engine(
        Settings(_env_file=ROOT / ".env").database_url.get_secret_value(),
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
    )


def state(connection, snapshot, pin):
    return storage.verify_database(connection, snapshot, pin)


def import_corpus(db, snapshot, pin, cache, *, recompute=False):
    doc = snapshot["manifest"]["document_version"]
    with db.connect() as connection:
        exists = connection.execute(
            sqlalchemy.text("SELECT EXISTS(SELECT 1 FROM documents WHERE id=:doc)"), {"doc": doc}
        ).scalar_one()
        if exists:
            for table, rows in storage.source_records(snapshot).items():
                storage.assert_exact(connection, table, rows, doc)
            count = connection.execute(
                sqlalchemy.text(
                    "SELECT count(*) FROM section_embeddings WHERE section_id IN "
                    "(SELECT id FROM sections WHERE document_id=:doc)"
                ),
                {"doc": doc},
            ).scalar_one()
            if count:
                verified = state(connection, snapshot, pin)
                if not recompute:
                    return {
                        "inserted": dict.fromkeys(storage.TABLE_KEYS, 0),
                        "state": verified,
                        "encoder_loaded": False,
                    }
    encoder = embedding.FastEmbedCPU(cache, pin)

    def progress(done, total):
        if done % 64 == 0 or done == total:
            print(json.dumps({"embedding_progress": {"done": done, "total": total}}), flush=True)

    bundle = embedding.prepare_embeddings(snapshot["sections"], encoder, progress)
    result = storage.import_snapshot(db, snapshot, pin, bundle)
    return dict(result, encoder_loaded=True)


def diagnose(db, snapshot, pin, cache):
    """Standalone storage sanity queries only; no fusion/ranking service or graph."""
    encoder = embedding.FastEmbedCPU(cache, pin)
    query = "technical documentation prepared before placing an AI system on the market"
    vector = embedding.vector_literal(encoder.query_vector(query))
    doc = snapshot["manifest"]["document_version"]
    with db.connect() as connection:
        state(connection, snapshot, pin)
        lexical = (
            connection.execute(
                sqlalchemy.text("""
            SELECT canonical_label FROM sections
            WHERE document_id=:doc AND search_vector @@ phraseto_tsquery('english',:query)
            ORDER BY ts_rank_cd(search_vector,phraseto_tsquery('english',:query)) DESC,id LIMIT 5
        """),
                {"doc": doc, "query": "quality management system"},
            )
            .scalars()
            .all()
        )
        dense = (
            connection.execute(
                sqlalchemy.text("""
            SELECT s.canonical_label FROM section_embeddings e JOIN sections s ON s.id=e.section_id
            WHERE s.document_id=:doc AND e.profile_id=:profile
            ORDER BY e.embedding <=> CAST(:vector AS vector(384)),s.id LIMIT 5
        """),
                {"doc": doc, "profile": embedding.profile_id(pin), "vector": vector},
            )
            .scalars()
            .all()
        )
        dimensions = (
            connection.execute(
                sqlalchemy.text("""
            SELECT DISTINCT vector_dims(e.embedding) FROM section_embeddings e JOIN sections s
            ON s.id=e.section_id WHERE s.document_id=:doc
        """),
                {"doc": doc},
            )
            .scalars()
            .all()
        )
    if not lexical or not dense or dimensions != [384]:
        raise ValueError("Standalone storage diagnostic returned invalid results.")
    return {
        "lexical_phrase": "quality management system",
        "lexical_section_ids": lexical,
        "semantic_query": query,
        "semantic_section_ids": dense,
        "dimensions": dimensions,
        "note": "Independent storage probes only; not hybrid retrieval or benchmark metrics.",
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "command", choices=["prepare-model", "ingest", "check", "inspect", "diagnose", "reindex"]
    )
    cli.add_argument(
        "--cache-dir",
        type=Path,
        default=Path(os.environ.get("FASTEMBED_CACHE_PATH", ROOT / ".cache/fastembed")),
    )
    cli.add_argument(
        "--recompute",
        action="store_true",
        help="Recompute/compare vectors; never replace existing records.",
    )
    args = cli.parse_args()
    pin = embedding.load_pin(ROOT / "data/embedding_model.json")
    if args.command == "prepare-model":
        print(json.dumps(embedding.prepare_cache(args.cache_dir, pin), indent=2))
        return
    snapshot = snapshot_module.load_snapshot(ROOT / "data")
    db = engine()
    started = time.monotonic()
    try:
        if args.command == "ingest":
            result = import_corpus(db, snapshot, pin, args.cache_dir, recompute=args.recompute)
        elif args.command == "diagnose":
            result = diagnose(db, snapshot, pin, args.cache_dir)
        elif args.command == "reindex":
            with db.begin() as connection:
                state(connection, snapshot, pin)
                connection.execute(sqlalchemy.text("REINDEX INDEX ix_sections_search"))
                result = state(connection, snapshot, pin)
        elif args.command == "inspect":
            with db.connect() as connection:
                result = {
                    table: connection.execute(
                        sqlalchemy.text(f"SELECT count(*) FROM {table}")
                    ).scalar_one()
                    for table in storage.TABLE_KEYS
                }
                result["note"] = (
                    "Global inventories; check validates only the selected immutable document."
                )
        else:
            with db.connect() as connection:
                result = state(connection, snapshot, pin)
        print(
            json.dumps(
                {"result": result, "duration_seconds": round(time.monotonic() - started, 3)},
                indent=2,
            )
        )
    finally:
        db.dispose()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlalchemy.exc.SQLAlchemyError) as error:
        # Never print a connection URL/SQL parameters from a driver exception.
        print(
            f"G2 operation failed ({type(error).__name__}); "
            "check model cache, snapshot and database configuration.",
            file=sys.stderr,
        )
        raise SystemExit(1) from None

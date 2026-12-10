"""G3 read-only CLI. Returns source candidates, not verified quotations or verdicts."""

import argparse
import json
import sys
import time
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend" if (ROOT / "backend").is_dir() else ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
corpus_db = import_module("corpus_db")
CorpusRepository = import_module("app.retrieval.repository").CorpusRepository
RetrievalService = import_module("app.retrieval.service").RetrievalService


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--mode", choices=["lexical", "semantic", "hybrid"], default="hybrid")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--minimum", type=float, default=0.35)
    parser.add_argument("--no-follow", action="store_true")
    parser.add_argument("--seed", action="append", help="Explicit traversal seed label or full ID")
    args = parser.parse_args()
    started = time.perf_counter()
    snapshot = corpus_db.snapshot_module.load_snapshot(ROOT / "data")
    pin = corpus_db.embedding.load_pin(ROOT / "data/embedding_model.json")
    encoder = None
    if args.mode != "lexical" or not args.no_follow or args.seed:
        encoder = corpus_db.embedding.FastEmbedCPU(ROOT / ".cache/fastembed", pin)
    db = corpus_db.engine()
    try:
        with db.connect().execution_options(isolation_level="REPEATABLE READ") as connection:
            with connection.begin():
                connection.execute(corpus_db.sqlalchemy.text("SET TRANSACTION READ ONLY"))
                connection.execute(corpus_db.sqlalchemy.text("SET LOCAL statement_timeout='5s'"))
                repository = CorpusRepository(connection, snapshot, pin)
                service = RetrievalService(repository, encoder)
                if args.seed:
                    seeds = [
                        s if s in repository.sections else repository.document_id + ":" + s
                        for s in args.seed
                    ]
                    result = {
                        "source": repository.source,
                        "seed_mode": "explicit",
                        "query": args.query,
                        "references": service.follow_references(
                            args.query, seeds, minimum=args.minimum
                        ),
                    }
                else:
                    result = service.search(
                        args.query,
                        mode=args.mode,
                        limit=args.limit,
                        follow=not args.no_follow,
                        minimum=args.minimum,
                    )
                result["total_duration_seconds"] = time.perf_counter() - started
                print(json.dumps(result, ensure_ascii=True, indent=2))
    finally:
        db.dispose()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, corpus_db.sqlalchemy.exc.SQLAlchemyError) as error:
        print(
            f"Retrieval failed ({type(error).__name__}); check query, cache and corpus readiness.",
            file=sys.stderr,
        )
        raise SystemExit(1) from None

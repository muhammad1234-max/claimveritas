"""Store the legal corpus in the local database and build its search index.

Run with the backend's Python. Only `prepare-model` uses the network. Every other step can be
stopped and started again. `CLAIMVERITAS_ENV` and `LOCAL_DATABASE_URL` choose the database, and a
hosted one is refused.
"""

import argparse
import json
import platform
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.database import (  # noqa: E402
    DatabaseConfigError,
    database_engine,
    database_target,
)
from app.domains.karachi_property.legal_corpus.sources import CorpusError  # noqa: E402
from app.domains.karachi_property.retrieval import models, store  # noqa: E402
from app.domains.karachi_property.retrieval.chunking import ChunkConfig  # noqa: E402
from app.domains.karachi_property.retrieval.corpus import RetrievalCorpus  # noqa: E402
from sqlalchemy import text  # noqa: E402

RUNS = ROOT / "data" / "raw" / "legal_corpus" / "index_runs"


def local_engine():
    """The corpus text is private, so it is only ever stored in a local database."""
    target = database_target()
    if target.hosted:
        raise DatabaseConfigError("The legal corpus is not stored in hosted databases.")
    print("Using", target)
    return database_engine(target)


def memory() -> dict:
    import psutil

    info = psutil.Process().memory_info()
    return {
        "process_mb": round(info.rss / 1e6),
        "process_peak_mb": round(getattr(info, "peak_wset", info.rss) / 1e6),
        "free_mb": round(psutil.virtual_memory().available / 1e6),
    }


def report(name: str, value: dict) -> dict:
    """Print the result and keep a machine-readable copy beside the private corpus files."""
    value = {
        "command": name,
        "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "python": platform.python_version(),
        "memory": memory(),
        **value,
    }
    RUNS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S")
    path = RUNS / f"{stamp}-{name}.json"
    path.write_text(json.dumps(value, indent=1, default=str), encoding="utf-8")
    print(json.dumps(value, indent=1, default=str)[:4000])
    return value


def config(args) -> ChunkConfig:
    return ChunkConfig(max_tokens=args.tokens, strategy=args.strategy, context=not args.no_context)


def embedder(args):
    return models.LocalEmbedder(models.spec(args.model), threads=args.threads, device=args.device)


def prepare_model(args):
    for name in args.model_names or [args.model]:
        models.prepare(models.spec(name))


def import_(args):
    report("import", store.import_corpus(local_engine(), RetrievalCorpus()))


def _chunk(args, engine, corpus, model):
    tokens = next(f.sha256 for f in model.spec.files if f.local == "tokenizer.json")
    return store.chunk_corpus(engine, corpus, config(args), model.count, tokens)


def build(args):
    """Import, chunk, embed, index and check. Then switch to the new index."""
    engine, corpus, model = local_engine(), RetrievalCorpus(), embedder(args)
    summary = {"import": store.import_corpus(engine, corpus)}
    print(summary["import"])
    summary["chunks"] = _chunk(args, engine, corpus, model)
    print({k: v for k, v in summary["chunks"].items() if k != "failures"})
    corpus = None  # The texts are in the database now. Free the memory for the model.
    chunking, profile = summary["chunks"]["chunking"], None
    if not args.lexical_only:
        summary["embedding"] = store.embed_chunks(
            engine, model, chunking, batch=args.batch, seconds=args.seconds
        )
        profile = summary["embedding"]["profile"]
        if summary["embedding"]["vectors_waiting"]:
            print("Not finished. Run the same command again to go on. The old index stays active.")
            report("build", summary)
            return 1
        summary["hnsw"] = store.build_hnsw(engine, profile)
    summary["activation"] = store.activate(engine, chunking, profile, summary)
    report("build", summary)
    return 0 if summary["activation"]["active"] else 1


def validate(args):
    engine = local_engine()
    with engine.connect() as connection:
        run = store.active_run(connection)
        problems = store.check_index(connection, run["dataset"], run["chunking"], run["profile"])
    print(json.dumps(problems, indent=1))
    return 1 if any(problems.values()) else 0


def stats(args):
    engine = local_engine()
    started = time.monotonic()
    with engine.connect() as connection:
        run = store.active_run(connection)
        found = store.statistics(connection, run["dataset"], run["chunking"], run["profile"])
        server = connection.execute(text("SHOW server_version")).scalar()
    report(
        "stats",
        {"run": run, "postgresql": server, **found, "seconds": time.monotonic() - started},
    )


def prune(args):
    print(store.prune(local_engine()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for name, run in (
        ("prepare-model", prepare_model),
        ("import", import_),
        ("build", build),
        ("validate", validate),
        ("stats", stats),
        ("prune", prune),
    ):
        command = commands.add_parser(name, help=run.__doc__)
        command.add_argument("--model", default=models.DEFAULT_EMBEDDER, choices=models.SPECS)
        command.add_argument("--tokens", type=int, default=256)
        command.add_argument("--strategy", choices=("packed", "leaf"), default="packed")
        command.add_argument("--no-context", action="store_true", help="embed without the prefix")
        command.add_argument("--threads", type=int, default=4)
        command.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
        command.add_argument("--batch", type=int, default=16)
        command.add_argument("--seconds", type=float, help="stop after this time and keep the rest")
        command.add_argument("--lexical-only", action="store_true", help="index without a model")
        if name == "prepare-model":
            command.add_argument("model_names", nargs="*", choices=[[], *models.SPECS])
        command.set_defaults(run=run)
    args = parser.parse_args()
    try:
        return args.run(args)
    except (CorpusError, DatabaseConfigError) as error:
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

"""Measure the search against labelled questions and compare settings.

    retrieval_evaluation.py benchmark                    experiments A to F, development questions
    retrieval_evaluation.py compare                      one setting changed at a time
    retrieval_evaluation.py leakage                      questions close to held-out ones
    retrieval_evaluation.py benchmark --split held_out   once, with the frozen settings

The held-out questions are read only by the last command. It refuses to run before the settings
are frozen, and it refuses to run a second time.
"""

import argparse
import json
import platform
import subprocess
import sys
import time
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from app.core.database import DatabaseConfigError  # noqa: E402
from app.domains.karachi_property.legal_corpus.sources import (  # noqa: E402
    CorpusError,
    read_json,
    write_json,
)
from app.domains.karachi_property.retrieval import evaluation  # noqa: E402
from app.domains.karachi_property.retrieval.evidence import PackageBuilder  # noqa: E402
from app.domains.karachi_property.retrieval.search import (  # noqa: E402
    RetrievalConfig,
    open_retriever,
    with_changes,
)
from legal_index import local_engine, memory  # noqa: E402
from sqlalchemy import text  # noqa: E402

DATA = ROOT / "data" / "karachi" / "retrieval"
BANK = ROOT / "data" / "karachi" / "legal_corpus" / "coverage" / "question_bank.json"
FROZEN = DATA / "frozen_configuration.json"
RESULTS = DATA / "results"

EXPERIMENTS = {
    "A": ("Exact lookup and word search", {"mode": "lexical", "references": False}),
    "B": ("Meaning search alone", {"mode": "semantic", "references": False}),
    "C": ("Word and meaning search joined", {"references": False}),
    "D": ("Joined search with reranking", {"references": False, "rerank": True}),
    "E": ("Joined search with references", {"references": True}),
}


def development() -> list[dict]:
    return read_json(DATA / "development_set.json")["questions"]


def recommended() -> RetrievalConfig:
    if FROZEN.exists():
        return RetrievalConfig(**read_json(FROZEN)["configuration"])
    return RetrievalConfig()


def commit() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()


def about(builder) -> dict:
    run = builder.retriever.run
    return {
        "measured_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "commit": commit(),
        "python": platform.python_version(),
        "processor": platform.processor(),
        "dataset": run["dataset"],
        "dataset_version": run["version"],
        "index_run": run["id"],
        "embedding_model": run["model"],
        "memory": memory(),
    }


def save_run(engine, builder, label, split, labels, config, summary) -> None:
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO corpus_benchmark_runs(index_run,dataset,label,split,labels_sha256,"
                "configuration,metrics) VALUES (:r,:d,:l,:s,:h,:c,:m)"
            ),
            {
                "r": builder.retriever.run["id"],
                "d": builder.retriever.run["dataset"],
                "l": label,
                "s": split,
                "h": labels,
                "c": json.dumps(asdict(config)),
                "m": json.dumps(summary),
            },
        )


HEAD = (
    "instrument_hit5",
    "provision_hit1",
    "provision_hit5",
    "recall5",
    "recall10",
    "mrr",
    "ndcg10",
)


def line(name: str, summary: dict) -> str:
    n = summary["natural"]
    cells = " ".join(f"{k}={n[k]:.3f}" for k in HEAD if k in n)
    for k in ("package_recall", "status_accepted", "false_sufficient"):
        if k in n:
            cells += f" {k}={n[k]:.3f}"
    exact = summary.get("exact_hit1")
    return f"{name:<28} {cells} exact={exact} ms={summary['latency_ms']['median']:.0f}"


def experiments(builder, questions, base, only) -> dict:
    plan = {k: (t, with_changes(base, c)) for k, (t, c) in EXPERIMENTS.items()}
    plan["F"] = ("The recommended system", base)
    found = {}
    for key, (title, config) in plan.items():
        if only and key not in only:
            continue
        started = time.monotonic()
        summary, rows = evaluation.run(builder, questions, config)
        summary["seconds"] = round(time.monotonic() - started, 1)
        found[key] = {
            "title": title,
            "configuration": asdict(config),
            "configuration_id": config.identity[:16],
            "summary": summary,
            "rows": rows,
        }
        print(line(f"{key} {title}", summary), flush=True)
    return found


def benchmark(args) -> int:
    held_out = args.split == "held_out"
    if held_out:
        if not FROZEN.exists():
            raise CorpusError("Freeze the settings first")
        if (RESULTS / "held_out.json").exists():
            raise CorpusError("The held-out questions were already used. A second run is not kept.")
        questions = [
            evaluation.bank_question(q) for q in read_json(BANK)["questions"] if q["held_out"]
        ]
    elif args.bank_labels:
        # The same labels as the held-out part has, so that both parts can be compared.
        questions = [
            evaluation.bank_question(q) for q in read_json(BANK)["questions"] if not q["held_out"]
        ]
    else:
        questions = development()
    engine = local_engine()
    builder = PackageBuilder(open_retriever(engine, reranker=True))
    for q in ("My landlord wants to evict me", "Transfer of plot"):  # Warm the caches.
        builder.build(q, with_changes(recommended(), {"rerank": True}))
    found = experiments(builder, questions, recommended(), args.only)
    labels = evaluation.labels_sha256(questions)
    result = {"split": args.split, "labels_sha256": labels, **about(builder), "experiments": found}
    for key, entry in found.items():
        if held_out or args.save:
            config = RetrievalConfig(**entry["configuration"])
            save_run(engine, builder, key, args.split, labels, config, entry["summary"])
    if held_out or args.save:
        name = args.save or args.split
        write_json(RESULTS / f"{name}.json", result)
        print("Saved", RESULTS / f"{name}.json")
    return 0


def compare(args) -> int:
    """Change one setting at a time and score the ranked list on the development questions."""
    engine = local_engine()
    builder = PackageBuilder(open_retriever(engine, reranker=args.rerank))
    base, found = recommended(), {}
    plan = json.loads(args.settings) if args.settings else PLAN
    for name, changes in {"base": {}, **plan}.items():
        config = with_changes(base, changes)
        summary, _ = evaluation.run(builder, development(), config, packages=False)
        found[name] = {"changes": changes, "summary": summary}
        print(line(name, summary), flush=True)
    if args.save:
        write_json(RESULTS / f"{args.save}.json", {**about(builder), "comparisons": found})
    return 0


PLAN = {
    "PostgreSQL ranking": {"lexical_method": "postgres"},
    "no expansion": {"expansion": False},
    "no adjustments": {"priors": False},
    "k=20": {"rrf_k": 20},
    "k=40": {"rrf_k": 40},
    "k=100": {"rrf_k": 100},
    "30 candidates": {"lexical_limit": 30, "semantic_limit": 30},
    "100 candidates": {"lexical_limit": 100, "semantic_limit": 100},
    "words 0.5": {"lexical_weight": 0.5},
    "meaning 0.5": {"semantic_weight": 0.5},
}


def leakage(args) -> int:
    """How close development questions are to held-out ones. Held-out text is never printed."""
    builder = PackageBuilder(open_retriever(local_engine()))
    if builder.retriever.embedder is None:
        raise CorpusError("The leakage check needs the embedding model")
    embed = builder.retriever.embedder.queries
    held = [q["question"] for q in read_json(BANK)["questions"] if q["held_out"]]
    mine = [q for q in development() if q["type"] != "exact"]
    first, second = embed([q["question"] for q in mine]), embed(held)
    scores = (first @ second.T).max(axis=1)
    close = sorted(
        (
            {"id": q["id"], "similarity": round(float(s), 4)}
            for q, s in zip(mine, scores, strict=True)
        ),
        key=lambda x: -x["similarity"],
    )
    write_json(
        RESULTS / "leakage.json", {"model": builder.retriever.run["model"], "closest": close}
    )
    print(json.dumps(close[:20], indent=1))
    return 0


def freeze(args) -> int:
    if FROZEN.exists():
        raise CorpusError("The settings are already frozen")
    config = RetrievalConfig(**json.loads(args.settings or "{}"))
    run = open_retriever(local_engine()).run
    write_json(
        FROZEN,
        {
            "frozen_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "chosen_on": "development questions only",
            "configuration_id": config.identity[:16],
            "configuration": asdict(config),
            "dataset": run["dataset"],
            "chunking": run["chunk_config"],
            "embedding_model": run["model"],
            "embedding_profile": run["profile"],
        },
    )
    print("Frozen", config.identity[:16])
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(required=True)
    for name, run in (
        ("benchmark", benchmark),
        ("compare", compare),
        ("leakage", leakage),
        ("freeze", freeze),
    ):
        command = commands.add_parser(name, help=run.__doc__)
        command.add_argument("--split", choices=("development", "held_out"), default="development")
        command.add_argument("--only", nargs="*", help="experiments to run, such as A C")
        command.add_argument("--save", help="name of the result file")
        command.add_argument("--settings", help="JSON with settings, or with named changes")
        command.add_argument("--rerank", action="store_true", help="load the reranking model")
        command.add_argument("--bank-labels", action="store_true")
        command.set_defaults(run=run)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        return args.run(args)
    except (CorpusError, DatabaseConfigError) as error:
        print(f"{type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

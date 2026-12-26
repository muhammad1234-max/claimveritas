"""Freeze the search before the benchmark is read, and check later that nothing moved.

    phase2c_freeze.py create     copy the committed search, hash it and write the manifest
    phase2c_freeze.py protocol   seal the evaluation protocol
    phase2c_freeze.py verify     compare everything with the manifest. Exit code 1 on a change

`LOCAL_DATABASE_URL` must be set in the process. The database session is read-only.
"""

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "backend"))

from phase2c import integrity  # noqa: E402
from phase2c.workspace import (  # noqa: E402
    MODELS,
    PRIVATE_CACHES,
    SEARCH_FILES,
    WORKSPACE,
    current_run,
    read_only_engine,
    snapshot_of,
    use_snapshot,
)

COMMIT = "4c8e19b15177dfcc9182eb73bfedf61029939f9d"  # Phase 2B as it was pushed.
TABLES = (
    "corpus_datasets", "corpus_instruments", "corpus_documents", "corpus_dataset_documents",
    "corpus_pages", "corpus_provisions", "corpus_notes", "corpus_references",
    "corpus_amendments", "corpus_chunkings", "corpus_chunks", "corpus_embedding_profiles",
    "corpus_embeddings", "corpus_index_runs",
)  # fmt: skip


def git(*words: str) -> str:
    done = subprocess.run(
        ["git", *words], cwd=REPOSITORY, check=True, capture_output=True, encoding="utf-8"
    )
    return done.stdout.strip()


def copy_search(target: Path) -> None:
    """The committed files, the pinned models and the two private caches of the index."""
    if target.exists():
        raise integrity.IntegrityError("The snapshot exists already")
    target.mkdir(parents=True)
    archive = target.parent / "search.tar"
    with archive.open("wb") as out:
        subprocess.run(
            ["git", "archive", COMMIT, "backend", "data", "scripts"],
            cwd=REPOSITORY, check=True, stdout=out,
        )  # fmt: skip
    shutil.unpack_archive(archive, target, "tar", filter="data")
    archive.unlink()
    for folder in (*MODELS, *PRIVATE_CACHES):
        shutil.copytree(REPOSITORY / folder, target / folder)


def database_state(snapshot: Path) -> dict:
    """A hash of every row that the search reads, and the settings that could log a question."""
    from sqlalchemy import text

    engine = read_only_engine(snapshot)
    state: dict = {"tables": {}}
    with engine.connect() as connection:
        state["read_only"] = connection.scalar(text("SHOW transaction_read_only"))
        state["database"] = connection.scalar(text("SELECT current_database()"))
        state["schema"] = connection.scalar(text("SELECT version_num FROM alembic_version"))
        state["server"] = connection.scalar(text("SHOW server_version"))
        state["logging"] = {
            name: connection.scalar(text(f"SHOW {name}"))
            for name in ("log_statement", "log_min_duration_statement",
                         "log_parameter_max_length_on_error", "shared_preload_libraries")
        }  # fmt: skip
        for table in TABLES:
            digest, count = hashlib.sha256(), 0
            rows = connection.execution_options(stream_results=True).execute(
                text(f"SELECT md5(t::text) FROM {table} t ORDER BY 1")
            )
            for (value,) in rows:
                digest.update(value.encode())
                count += 1
            state["tables"][table] = {"rows": count, "sha256": digest.hexdigest()}
        state["active_runs"] = [
            {k: str(v) for k, v in row.items()}
            for row in connection.execute(
                text(
                    "SELECT id,dataset,chunking,profile,status FROM corpus_index_runs WHERE active"
                )
            ).mappings()
        ]
    engine.dispose()
    return state


def hardware() -> dict:
    import psutil

    return {
        "machine": platform.platform(),
        "processor": platform.processor(),
        "cores": psutil.cpu_count(logical=False),
        "threads": psutil.cpu_count(),
        "memory_mb": round(psutil.virtual_memory().total / 1e6),
        "free_memory_mb": round(psutil.virtual_memory().available / 1e6),
        "free_disk_mb": round(shutil.disk_usage(WORKSPACE).free / 1e6),
    }


def measured(snapshot: Path) -> dict:
    """Everything that decides a search result. This part must never change."""
    files = integrity.tree(snapshot, SEARCH_FILES)
    parts = {
        "search_code": [n for n in files if "/karachi_property/" in n and n.endswith(".py")],
        "query_code": [n for n in files if n.endswith(("query.py", "planner.py", "vocabulary.py"))],
        "ranking_code": [n for n in files if n.endswith(("search.py", "general.py", "lexical.py"))],
        "area_code": [n for n in files if n.endswith("jurisdiction.py")],
        "dictionaries": [
            n for n in files if n.endswith(("glossary.py", "vocabulary.py", "terminology.py"))
        ],
        "evidence_statement": [
            n for n in files if n.endswith(("sufficiency.py", "evidence_check.json"))
        ],
        "settings": [n for n in files if n.endswith("phase_2b_configuration.json")],
        "lock_file": [n for n in files if n.endswith("uv.lock")],
        "models": [n for n in files if n.startswith(".cache/")],
        "private_caches": [n for n in files if n.startswith("data/raw/")],
    }
    from app.domains.karachi_property.retrieval import models
    from app.domains.karachi_property.retrieval.general import recommended

    config = recommended()
    baseline = integrity.read_json(snapshot / "data/karachi/retrieval/frozen_configuration.json")
    return {
        "commit": COMMIT,
        "files": files,
        "parts": {
            name: {
                "files": len(names),
                "sha256": integrity.sha256_json({n: files[n] for n in names}),
            }
            for name, names in parts.items()
        },
        "configuration": json.loads(json.dumps(vars(config))),
        "configuration_id": config.identity[:16],
        "baseline_configuration_id": baseline["configuration_id"],
        "models": {
            name: {
                "repository": models.spec(name).repository,
                "revision": models.spec(name).revision,
                "dimensions": models.spec(name).dimensions,
                "files": {f.local: f.sha256 for f in models.spec(name).files},
            }
            for name in (models.DEFAULT_EMBEDDER, models.DEFAULT_RERANKER)
        },
        "packages": {
            name: importlib.metadata.version(name)
            for name in ("numpy", "onnxruntime", "tokenizers", "sqlalchemy", "psycopg", "pydantic")
        },
        "python": platform.python_version(),
        "database": database_state(snapshot),
    }


def create(args) -> int:
    run = WORKSPACE / "results" / args.run
    if (run / "freeze_manifest.json").exists():
        raise integrity.IntegrityError("This run is frozen already")
    snapshot = WORKSPACE / "frozen" / COMMIT[:12]
    if not snapshot.exists():
        copy_search(snapshot)
    use_snapshot(snapshot)
    dirty = [x for x in git("status", "--porcelain").splitlines()]
    search = (
        "backend/app",
        "data/karachi",
        "scripts/retrieval",
        "scripts/legal",
        "backend/uv.lock",
    )
    changed = [x for x in dirty if x[3:].startswith(search)]
    manifest = {
        "created_at": integrity.now(),
        "branch": git("branch", "--show-current"),
        "head": git("rev-parse", "HEAD"),
        "working_tree": dirty,
        "uncommitted_search_changes": changed,
        "uncommitted_search_sha256": integrity.sha256_text(git("diff", "HEAD", "--", *search)),
        "snapshot": str(snapshot),
        "hardware": hardware(),
        "random_seeds": {"search": "none, the order is deterministic", "run_order": 20261226},
        "planner": "off in the settings, so no external inference",
        "allowed_to_change": [
            "backend/phase2c/**", "backend/tests/unit/test_phase2c_*.py", "scripts/phase2c_*.py",
            "docs/karachi/evaluation/phase-2c/**", str(WORKSPACE / "results"),
        ],
        "frozen": measured(snapshot),
    }  # fmt: skip
    if changed:
        raise integrity.IntegrityError(f"The search has uncommitted changes: {changed}")
    digest = integrity.write_json(run / "freeze_manifest.json", manifest, seal=True)
    (WORKSPACE / "results" / "current_run.txt").write_text(args.run, encoding="utf-8")
    kept = manifest["frozen"]
    print(json.dumps({"manifest_sha256": digest, "files": len(kept["files"]),
                      "configuration_id": kept["configuration_id"],
                      "database": kept["database"]}, indent=1))  # fmt: skip
    return 0


def verify(args) -> int:
    run = current_run()
    manifest = integrity.read_json(run / "freeze_manifest.json")
    snapshot = snapshot_of(manifest)
    use_snapshot(snapshot)
    found = integrity.differences(manifest["frozen"], json.loads(json.dumps(measured(snapshot))))
    # The repository itself must also still hold the frozen search.
    changed = git("diff", "--name-only", COMMIT, "--", "backend/app", "data/karachi",
                  "scripts/retrieval_evaluation.py", "scripts/retrieval_experiments.py",
                  "scripts/legal_index.py", "scripts/legal_search.py",
                  "backend/uv.lock")  # fmt: skip
    found += [f"repository/{x}: changed" for x in changed.splitlines()]
    record = {"checked_at": integrity.now(), "stage": args.stage, "unchanged": not found,
              "differences": found}  # fmt: skip
    with (run / "freeze_checks.jsonl").open("a", encoding="utf-8") as out:
        out.write(json.dumps(record) + "\n")
    print(json.dumps(record, indent=1))
    return 1 if found else 0


def protocol(args) -> int:
    run = current_run()
    source = REPOSITORY / "docs/karachi/evaluation/phase-2c/evaluation_protocol.json"
    value = integrity.read_json(source)
    value["sealed_at"] = integrity.now()
    value["freeze_manifest_sha256"] = integrity.sha256_file(run / "freeze_manifest.json")
    digest = integrity.write_json(run / "evaluation_protocol.json", value, seal=True)
    integrity.write_json(
        run / "protocol_seal.json",
        {"sha256": digest, "sealed_at": value["sealed_at"], "source_sha256":
         integrity.sha256_file(source)}, seal=True,
    )  # fmt: skip
    print(digest)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(required=True)
    part = commands.add_parser("create")
    part.add_argument("--run", required=True)
    part.set_defaults(go=create)
    part = commands.add_parser("verify")
    part.add_argument("--stage", default="check")
    part.set_defaults(go=verify)
    commands.add_parser("protocol").set_defaults(go=protocol)
    args = parser.parse_args()
    if not os.environ.get("LOCAL_DATABASE_URL"):
        raise SystemExit("Set LOCAL_DATABASE_URL to the local corpus database first.")
    return args.go(args)


if __name__ == "__main__":
    sys.exit(main())

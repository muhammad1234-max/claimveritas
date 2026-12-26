"""Ask the frozen search the 150 questions, once.

    phase2c_run.py prepare --system official    check every seal, close the private folder
    phase2c_run.py execute --system official    ask. Knows only the ticket and the questions
    phase2c_run.py finish  --system official    check the freeze again, seal the outcomes

`baseline` is the frozen Phase 2A of the protocol. It can only run after the official outcomes are
sealed. The three steps are separate processes, so that the step that asks never holds the key.
"""

import argparse
import getpass
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPOSITORY / "backend"))

from phase2c import integrity, retrieval_runner  # noqa: E402
from phase2c.integrity import IntegrityError  # noqa: E402
from phase2c.workspace import (  # noqa: E402
    WORKSPACE,
    current_run,
    read_only_engine,
    snapshot_of,
    use_snapshot,
)

BLIND = WORKSPACE / "blind" / "Karachi_Blind_150.jsonl"
PRIVATE = WORKSPACE / "private"
KEY = PRIVATE / "ClaimVeritas_Phase2C_Key_150.jsonl"
# Invented for the warm-up. They are in no benchmark.
WARM_UP = (
    "Which form does a lighthouse keeper sign for a lamp?",
    "chirag jalane ka licence kahan se milta hai",
    "کیا مینار پر چراغ لگانے کی فیس ہے؟",
)


def folder(system: str) -> Path:
    return current_run() if system == "official" else current_run() / "baseline_2a"


def access(words: list[str]) -> None:
    subprocess.run(["icacls", str(PRIVATE), *words], check=True, capture_output=True)


def prepare(args) -> int:
    run, place = current_run(), folder(args.system)
    done = subprocess.run(
        [sys.executable, str(REPOSITORY / "scripts/phase2c_freeze.py"), "verify",
         "--stage", f"before {args.system} run"], capture_output=True, encoding="utf-8",
    )  # fmt: skip
    if done.returncode:
        raise IntegrityError("The frozen search changed. Nothing was asked.")
    seal = integrity.read_json(run / "protocol_seal.json")
    integrity.check_file(run / "evaluation_protocol.json", seal["sha256"])
    checked = integrity.read_json(run / "dataset_validation.json")
    if checked["problems"]:
        raise IntegrityError("The benchmark did not pass its checks")
    integrity.check_file(BLIND, checked["files"]["blind"]["sha256"])
    integrity.check_file(KEY, checked["files"]["key"]["sha256"])
    mapping = integrity.read_json(PRIVATE / run.name / "mapping_manifest.json")
    for name, digest in mapping["files"].items():
        integrity.check_file(PRIVATE / run.name / name, digest)
    if args.system == "official" and (place / "predictions.jsonl").exists() and not args.resume:
        raise IntegrityError("The official run was started already. Use --resume after a stop.")
    if args.system == "baseline":
        sealed = integrity.read_json(run / "prediction_manifest.json")
        integrity.check_file(run / "predictions.jsonl", sealed["predictions_sha256"])
    protocol = integrity.read_json(run / "evaluation_protocol.json")
    ticket = {
        "system": args.system,
        "blind_sha256": checked["files"]["blind"]["sha256"],
        "seed": 20261226,
        "limit_seconds": protocol["run"]["time_limit_seconds"],
        "configuration_id": "67a7efd076d70437" if args.system == "official" else "332b9e7b88bbd58b",
        "protocol_sha256": seal["sha256"],
        "mapping_manifest_sha256": integrity.sha256_file(
            PRIVATE / run.name / "mapping_manifest.json"
        ),
        "prepared_at": integrity.now(),
    }
    integrity.write_json(place / "run_ticket.json", ticket)
    access(["/deny", f"{getpass.getuser()}:(OI)(CI)(R)"])
    print(json.dumps(ticket, indent=1))
    return 0


def execute(args) -> int:
    run, place = current_run(), folder(args.system)
    ticket = integrity.read_json(place / "run_ticket.json")
    snapshot = snapshot_of(integrity.read_json(run / "freeze_manifest.json"))
    use_snapshot(snapshot)
    rows = retrieval_runner.questions(BLIND, ticket["blind_sha256"])
    # The folder itself must be closed for this process, before the second guard is even set.
    closed = []
    for path in (KEY, PRIVATE / run.name / "mapped_reference_key.jsonl"):
        try:
            path.open("rb").close()
            closed.append(False)
        except PermissionError:
            closed.append(True)
    if not all(closed):
        raise IntegrityError("The private folder is still open to the runner")

    from phase2c.frozen_search import FrozenSearch, settings_of

    baseline = None
    if args.system == "baseline":
        baseline = integrity.read_json(
            snapshot / "data/karachi/retrieval/frozen_configuration.json"
        )["configuration"]
    engine = read_only_engine(snapshot)
    search = FrozenSearch(engine, baseline)
    identity = search.identity()
    if identity["configuration_id"] != ticket["configuration_id"]:
        raise IntegrityError("These are not the frozen settings")
    if not identity["embedding_model"] or (
        args.system == "official" and not identity["reranking_model"]
    ):
        raise IntegrityError("A model is missing")
    warm = []
    for words in WARM_UP:
        at = time.perf_counter()
        search(words)
        warm.append(round((time.perf_counter() - at) * 1000, 1))
    refused: list[str] = []
    uploads = Path.home() / ".claude"
    retrieval_runner.guard([BLIND, place, snapshot], [WORKSPACE, uploads, REPOSITORY / "docs"],
                           refused)  # fmt: skip
    probe = []
    for path in (KEY, uploads / "uploads"):
        try:
            os.listdir(path) if path.name == "uploads" else path.open("rb").close()
            probe.append(False)
        except PermissionError:
            probe.append(True)
    watcher = retrieval_runner.Watcher()
    watcher.start()
    began, at = integrity.now(), time.perf_counter()
    done = retrieval_runner.run(
        rows, search, place / "predictions.jsonl", place / "retrieval_traces.jsonl",
        seed=ticket["seed"], limit_seconds=ticket["limit_seconds"],
    )  # fmt: skip
    record = {
        "system": args.system, "began_at": began, "ended_at": integrity.now(),
        "seconds": round(time.perf_counter() - at, 1), **done,
        "identity": identity, "settings": settings_of(search),
        "open_seconds": search.open_seconds, "warm_up_ms": warm,
        "private_folder_closed_by_access_rights": all(closed),
        "private_files_refused_by_guard": all(probe),
        "refused_during_run": len(refused) - len(probe),
        "resources": watcher.result(),
    }  # fmt: skip
    with (place / "run_log.jsonl").open("a", encoding="utf-8") as out:
        out.write(json.dumps(record, default=str) + "\n")
    print(json.dumps({k: record[k] for k in ("seconds", "outcomes", "resumed_after", "resources",
          "open_seconds", "warm_up_ms", "private_folder_closed_by_access_rights",
          "private_files_refused_by_guard", "refused_during_run")}, indent=1))  # fmt: skip
    return 0


def finish(args) -> int:
    access(["/remove:d", getpass.getuser()])
    run, place = current_run(), folder(args.system)
    ticket = integrity.read_json(place / "run_ticket.json")
    rows = retrieval_runner.questions(BLIND, ticket["blind_sha256"])
    done = subprocess.run(
        [sys.executable, str(REPOSITORY / "scripts/phase2c_freeze.py"), "verify",
         "--stage", f"after {args.system} run"], capture_output=True, encoding="utf-8",
    )  # fmt: skip
    if done.returncode:
        raise IntegrityError("The frozen search changed during the run")
    sealed = retrieval_runner.seal(
        rows, place / "predictions.jsonl", place / "retrieval_traces.jsonl"
    )
    log = integrity.read_lines(place / "run_log.jsonl")
    manifest = {
        **sealed, "ticket": ticket, "processes": len(log),
        "interruptions": max(0, len(log) - 1), "runs": log,
        "freeze_manifest_sha256": integrity.sha256_file(run / "freeze_manifest.json"),
        "freeze_unchanged_after_run": True,
    }  # fmt: skip
    integrity.write_json(place / "prediction_manifest.json", manifest, seal=True)
    print(json.dumps(sealed, indent=1))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(required=True)
    for name, go in (("prepare", prepare), ("execute", execute), ("finish", finish)):
        part = commands.add_parser(name)
        part.add_argument("--system", choices=("official", "baseline"), required=True)
        part.add_argument("--resume", action="store_true")
        part.set_defaults(go=go)
    args = parser.parse_args()
    if not os.environ.get("LOCAL_DATABASE_URL"):
        raise SystemExit("Set LOCAL_DATABASE_URL to the local corpus database first.")
    return args.go(args)


if __name__ == "__main__":
    sys.exit(main())

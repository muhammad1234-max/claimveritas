"""Ask the frozen search each question once and keep every outcome.

This module knows nothing about answers. It must never import the mapper or the scorer, and it
refuses a question file with any field beside `id` and `question`.
"""

import json
import os
import random
import sys
import threading
import time
from pathlib import Path

from .integrity import IntegrityError, check_file, now, read_lines, sha256_file, sha256_text
from .schemas import RUN_FIELDS

BLOCKED_EVENTS = {"subprocess.Popen", "os.system", "os.startfile", "os.exec", "os.posix_spawn"}


def guard(allowed: list[Path], private: list[Path], log: list[str]) -> None:
    """Refuse, for the rest of the process, files outside the allowed ones below the private
    folders, new programs, and every connection that Python opens to another computer.

    Libraries in C open files and sockets without asking Python. The access rights of the folder
    and the check of the database address cover those.
    """
    allowed = [os.path.normcase(os.path.abspath(p)) for p in allowed]
    private = [os.path.normcase(os.path.abspath(p)) for p in private]

    def below(path: str, roots: list[str]) -> bool:
        return any(path == r or path.startswith(r + os.sep) for r in roots)

    def watch(event: str, args) -> None:
        if event in {"open", "os.listdir", "os.scandir"} and args and args[0] is not None:
            if isinstance(args[0], int):
                return
            path = os.path.normcase(os.path.abspath(os.fsdecode(args[0])))
            if below(path, private) and not below(path, allowed):
                log.append(f"{event} refused")
                raise PermissionError("The runner may not read this file")
        elif event == "socket.connect":
            address = args[1]
            if not (isinstance(address, tuple) and address[0] in {"127.0.0.1", "::1"}):
                log.append("connection refused")
                raise PermissionError("The runner may not use the network")
        elif event in BLOCKED_EVENTS:
            log.append(f"{event} refused")
            raise PermissionError("The runner may not start programs")

    sys.addaudithook(watch)


def questions(path: Path, expected_sha256: str) -> list[dict]:
    check_file(path, expected_sha256)
    rows = read_lines(path)
    if any(set(r) != RUN_FIELDS for r in rows):
        raise IntegrityError("The question file has fields that the search may not see")
    if len({r["id"] for r in rows}) != len(rows):
        raise IntegrityError("The question file uses an id twice")
    return rows


def order(rows: list[dict], seed: int) -> list[dict]:
    mixed = sorted(rows, key=lambda r: r["id"])
    random.Random(seed).shuffle(mixed)
    return mixed


def finished(path: Path, rows: list[dict]) -> set[str]:
    """Ids with an outcome. A half-written last line means the file cannot be trusted."""
    if not path.exists():
        return set()
    if not path.read_bytes().endswith(b"\n"):
        raise IntegrityError("The last outcome was not written completely")
    known = {r["id"]: sha256_text(r["question"]) for r in rows}
    seen: set[str] = set()
    for line in read_lines(path):
        if line["id"] in seen:
            raise IntegrityError(f"{line['id']} has two outcomes")
        if known.get(line["id"]) != line["input_sha256"]:
            raise IntegrityError(f"{line['id']} was asked with other words")
        seen.add(line["id"])
    return seen


def run(rows, ask, predictions: Path, traces: Path, *, seed: int, limit_seconds: float) -> dict:
    """`ask` gets the question text and nothing else. Errors and slow questions are outcomes."""
    if predictions.exists() and not os.access(predictions, os.W_OK):
        raise IntegrityError("This run is sealed. It cannot be repeated.")
    done = finished(predictions, rows)
    # A question whose trace was written without its outcome is asked again after a stop.
    counts = {"OK": 0, "ERROR": 0, "TIMEOUT": 0}
    with (
        predictions.open("a", encoding="utf-8", newline="\n") as out,
        traces.open("a", encoding="utf-8", newline="\n") as details,
    ):
        for place, row in enumerate(order(rows, seed), 1):
            if row["id"] in done:
                continue
            started, trace = time.perf_counter(), {}
            head = {"id": row["id"], "place": place, "input_sha256": sha256_text(row["question"])}
            try:
                result, trace = ask(row["question"])
                seconds = time.perf_counter() - started
                late = seconds > limit_seconds
                result = {**head, "outcome": "TIMEOUT" if late else "OK", **result}
            except Exception as error:  # An outcome too. The message could repeat the question.
                seconds = time.perf_counter() - started
                result = {**head, "outcome": "ERROR", "error": type(error).__name__}
            result["wall_ms"] = round(seconds * 1000, 1)
            result["finished_at"] = now()
            counts[result["outcome"]] += 1
            details.write(json.dumps({"id": row["id"], **trace}, ensure_ascii=False) + "\n")
            details.flush()
            out.write(json.dumps(result, ensure_ascii=False) + "\n")
            out.flush()
            os.fsync(out.fileno())
    return {"resumed_after": len(done), "asked_now": sum(counts.values()), "outcomes": counts}


def seal(rows: list[dict], predictions: Path, traces: Path) -> dict:
    """Every question must have exactly one outcome before the file is closed for good."""
    seen = finished(predictions, rows)
    if missing := {r["id"] for r in rows} - seen:
        raise IntegrityError(f"{len(missing)} questions have no outcome")
    lines = read_lines(predictions)
    for path in (predictions, traces):
        path.chmod(0o444)
    return {
        "sealed_at": now(),
        "outcomes": len(lines),
        "successful": sum(x["outcome"] == "OK" for x in lines),
        "failed": sum(x["outcome"] != "OK" for x in lines),
        "first_finished_at": min(x["finished_at"] for x in lines),
        "last_finished_at": max(x["finished_at"] for x in lines),
        "predictions_sha256": sha256_file(predictions),
        "traces_sha256": sha256_file(traces),
    }


class Watcher(threading.Thread):
    """Memory and processor use of this process and of the computer, twice a second."""

    def __init__(self):
        super().__init__(daemon=True)
        import psutil

        self.tools, self.process = psutil, psutil.Process()
        self.stopped = threading.Event()
        self.memory, self.system, self.own, self.all = [], [], [], []

    def run(self):
        self.process.cpu_percent()
        self.tools.cpu_percent()
        while not self.stopped.wait(0.5):
            self.memory.append(self.process.memory_info().rss)
            self.system.append(self.tools.virtual_memory().used)
            self.own.append(self.process.cpu_percent() / (self.tools.cpu_count() or 1))
            self.all.append(self.tools.cpu_percent())

    def result(self) -> dict:
        self.stopped.set()
        self.join()

        def mean(x):
            return round(sum(x) / len(x), 1) if x else None

        return {
            "peak_process_mb": round(max(self.memory, default=0) / 1e6),
            "peak_system_used_mb": round(max(self.system, default=0) / 1e6),
            "process_cpu_percent_of_all_threads": mean(self.own),
            "system_cpu_percent": mean(self.all),
            "samples": len(self.memory),
        }

"""One disposable local process per run, with a hard wall-time cap and no write tools."""

import multiprocessing
import time

from app.workflow.graph import run_workflow
from app.workflow.nodes import abort, report
from app.workflow.schemas import Limits, State


def _worker(pipe, factory, text, limits):
    def progress(state):
        # Only structured events and claim mapping cross before final quote serialization.
        data = state.model_dump(exclude={"initial", "linked", "evidence", "results", "assessment"})
        # Keep completed claim retry/attempt metadata for a later hard timeout.
        # No evidence or model explanations cross this progress boundary.
        data["results"] = [
            result.model_dump(exclude={"evidence", "assessment"}) for result in state.results
        ]
        pipe.send(("progress", data))

    try:
        with factory() as (model, tools):
            pipe.send(("source", tools.source))
            result = run_workflow(text, model, tools, limits=limits, emit=progress)
            pipe.send(("result", result))
    except Exception:
        pipe.send(("error", "worker_failure"))
    finally:
        pipe.close()


def run_isolated(text, factory, *, limits=None):
    """Factory must be a trusted spawn-picklable context manager, never a model tool name."""
    limits = limits or Limits()
    last = State(input_text=text)
    source = {}
    context = multiprocessing.get_context("spawn")
    receive, send = context.Pipe(duplex=False)
    worker = context.Process(target=_worker, args=(send, factory, text, limits), daemon=True)
    deadline = time.monotonic() + limits.timeout_seconds
    failure = "deadline"
    worker.start()
    send.close()
    try:
        while time.monotonic() < deadline:
            remaining = deadline - time.monotonic()
            if not receive.poll(max(0, min(0.05, remaining))):
                if not worker.is_alive():
                    failure = "worker_failure"
                    break
                continue
            try:
                kind, payload = receive.recv()
            except EOFError:
                failure = "worker_failure"
                break
            if kind == "result":
                return payload
            if kind == "source":
                source = payload
            elif kind == "progress":
                last = State.model_validate(payload)
            elif kind == "error":
                failure = payload
                break
        return report(abort(last, failure), source)
    finally:
        receive.close()
        # A blocked sync model/DB call cannot keep a timed-out request alive.
        worker.join(timeout=0.2)
        if worker.is_alive():
            worker.terminate()
            worker.join(timeout=1)
        if worker.is_alive():
            worker.kill()
            worker.join(timeout=1)

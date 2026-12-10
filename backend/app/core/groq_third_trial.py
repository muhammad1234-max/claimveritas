"""Fixed third-trial allocation and separately approved single-use execution."""

import hashlib
import json
import multiprocessing
import time
from datetime import UTC, datetime
from pathlib import Path

from app.core.budget import BudgetDenied
from app.core.groq import GroqClient, request_body
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.groq_diagnostic_trial import prepare as second_prepare
from app.core.groq_http import GroqHTTPTransport
from app.core.groq_trial import CLAIM, PROMPT, trial_settings
from app.workflow.schemas import Decomposition

TRIAL_ID = "third-groq-low-effort-decomposition-v1"
DIRECTORY = "artifacts/groq-diagnostic-trial3"
HISTORY = (
    "artifacts/groq-trial/initial-reservation.json",
    "artifacts/groq-trial/result.json",
    "artifacts/groq-diagnostic-trial2/allocation.json",
    "artifacts/groq-diagnostic-trial2/dispatch-reservation.json",
    "artifacts/groq-diagnostic-trial2/result.json",
)


def prepare(root: Path):
    # Existing preflight verifies key presence, offline app flag, fixed caps/schema
    # and diagnostics without starting a worker, allocating or contacting Groq.
    previous_plan = second_prepare(root)
    previous = json.loads((root / HISTORY[2]).read_text())
    guard = json.loads((root / HISTORY[3]).read_text())
    receipt = json.loads((root / HISTORY[4]).read_text())
    if (
        previous["plan"] != previous_plan
        or previous["status"] != "reserved_no_reset"
        or guard["status"] != "reserved_may_have_dispatched"
        or guard["trial_id"] != previous_plan["trial_id"]
        or len(receipt.get("records", [])) != 1
        or receipt["records"][0]["request_number"] != 1
    ):
        raise BudgetDenied("Verified consumed second allocation required")
    settings = trial_settings(root)
    before = request_body(PROMPT, Decomposition, settings)
    after = request_body(PROMPT, Decomposition, settings, reasoning_effort="low")

    def encode(body):
        return json.dumps(body, ensure_ascii=True, allow_nan=False).encode()

    prior_wire, proposed_wire = encode(before), encode(after)
    changed = [key for key in before if before[key] != after[key]]
    if (
        set(before) != set(after)
        or changed != ["reasoning_effort"]
        or before["reasoning_effort"] != "high"
        or hashlib.sha256(prior_wire).hexdigest() != previous_plan["payload_sha256"]
    ):
        raise BudgetDenied("Only high-to-low reasoning change is approved")
    return dict(
        trial_id=TRIAL_ID,
        mode="preparation-only-awaiting-dispatch-authorization",
        provider="groq",
        model=after["model"],
        endpoint=previous_plan["endpoint"],
        task="synthetic_decomposition",
        reasoning_effort="low",
        previous_reasoning_effort="high",
        changed_request_fields=changed,
        strict_schema=True,
        payload_bytes=len(proposed_wire),
        payload_sha256=hashlib.sha256(proposed_wire).hexdigest(),
        previous_payload_sha256=previous_plan["payload_sha256"],
        history_sha256={
            path: hashlib.sha256((root / path).read_bytes()).hexdigest() for path in HISTORY
        },
        input_reserved=len(proposed_wire) + 512,
        max_input_tokens=3072,
        max_completion_tokens=1024,
        max_total_reserved=4096,
        max_requests=1,
        retries=0,
        concurrency=1,
        http_timeout_seconds=15,
        worker_deadline_seconds=20,
        application_live_enabled=False,
        credential_available=True,
        dispatch_authorized=False,
    )


def allocate(root: Path):
    plan = prepare(root)
    _write_exclusive(
        root / DIRECTORY / "allocation.json",
        dict(
            status="prepared_awaiting_explicit_dispatch_authorization",
            prepared_at=datetime.now(UTC).isoformat(),
            plan=plan,
        ),
    )
    return plan


def _allocation(root):
    plan = prepare(root)
    path = root / DIRECTORY / "allocation.json"
    allocation_bytes = path.read_bytes()
    allocation = json.loads(allocation_bytes)
    if (
        allocation["plan"] != plan
        or allocation["status"] != "prepared_awaiting_explicit_dispatch_authorization"
    ):
        raise BudgetDenied("Third allocation differs from the authorized preparation")
    return plan, hashlib.sha256(allocation_bytes).hexdigest()


def _consumed_guard(root, plan, allocation_hash):
    guard = json.loads((root / DIRECTORY / "dispatch-reservation.json").read_text())
    if (
        guard.get("trial_id") != TRIAL_ID
        or guard.get("status") != "reserved_may_have_dispatched"
        or guard.get("allocation_sha256") != allocation_hash
        or guard.get("payload_sha256") != plan["payload_sha256"]
        or guard.get("authorization") != "owner-approved-single-third-low-effort-request"
    ):
        raise BudgetDenied("Valid consumed third dispatch guard required")


def _worker(pipe, root):
    client = None
    result = dict(
        status="failed",
        error="trial_failure",
        provider_usage=None,
        schema_validation="not_completed",
        pydantic_validation="not_completed",
        input_mapping="not_completed",
    )
    try:
        plan, allocation_hash = _allocation(root)
        _consumed_guard(root, plan, allocation_hash)  # mandatory before transport construction
        client = GroqClient(
            trial_settings(root), transport=GroqHTTPTransport(), reasoning_effort="low"
        )
        response = client.complete(prompt=PROMPT, response_schema=Decomposition)
        result["schema_validation"] = result["pydantic_validation"] = "passed"
        if (
            response.ambiguous
            or len(response.claims) != 1
            or response.claims[0].text != CLAIM
            or response.claims[0].start != 0
            or response.claims[0].end != len(CLAIM)
        ):
            raise ValueError("Synthetic input mapping rejected")
        result.update(
            status="completed",
            error=None,
            input_mapping="passed",
            decomposition=response.model_dump(mode="json"),
        )
    except Exception:
        pass  # only fixed categories and re-sanitized client telemetry cross this boundary
    finally:
        fields = {
            "provider",
            "model",
            "execution_mode",
            "request_number",
            "input_reserved",
            "output_limit",
            "token_usage",
            "status_code",
            "error_category",
            "latency_ms",
            "provider_diagnostics",
        }
        result["records"] = [
            {k: v for k, v in record.items() if k in fields}
            for record in (client.records if client is not None else [])
        ]
        if result["records"] and result["records"][-1]["token_usage"]:
            usage = result["records"][-1]["token_usage"]
            result["provider_usage"] = dict(
                input_tokens=usage["prompt_tokens"], output_tokens=usage["completion_tokens"]
            )
        pipe.send(result)
        pipe.close()


def execute_once(root: Path):
    plan, allocation_hash = _allocation(root)
    directory = root / DIRECTORY
    if (directory / "result.json").exists():
        raise BudgetDenied("Third result already recorded")
    _write_exclusive(
        directory / "dispatch-reservation.json",
        dict(
            trial_id=TRIAL_ID,
            status="reserved_may_have_dispatched",
            reserved_at=datetime.now(UTC).isoformat(),
            authorization="owner-approved-single-third-low-effort-request",
            allocation_sha256=allocation_hash,
            payload_sha256=plan["payload_sha256"],
        ),
    )  # exclusive create + flush/fsync; uncertain failures never reset this guard
    _consumed_guard(root, plan, allocation_hash)  # read-back before worker can start
    context = multiprocessing.get_context("spawn")
    receive, send = context.Pipe(duplex=False)
    process = context.Process(target=_worker, args=(send, root), daemon=True)
    result = dict(status="failed_or_unknown", error="process_deadline", provider_usage=None)
    deadline = time.monotonic() + 20
    try:
        process.start()
        send.close()
        if receive.poll(max(0, deadline - time.monotonic())):
            result = receive.recv()
    except Exception:
        result["error"] = "process_failure"
    finally:
        receive.close()
        if process.pid:
            process.join(min(0.2, max(0, deadline - time.monotonic())))
            if process.is_alive():
                process.terminate()
                process.join(1)
            if process.is_alive():
                process.kill()
                process.join(1)
    _write_exclusive(directory / "result.json", result)
    return result

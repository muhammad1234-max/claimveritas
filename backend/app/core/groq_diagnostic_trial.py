"""Fixed second diagnostic allocation; never used by the application's model factory."""

import hashlib
import json
import multiprocessing
import os
import time
from datetime import UTC, datetime
from pathlib import Path

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq import GroqClient, request_body
from app.core.groq_http import GroqHTTPTransport
from app.core.groq_trial import CLAIM, PROMPT, trial_settings
from app.core.provider_diagnostics import error_fields
from app.workflow.schemas import Decomposition

TRIAL_ID = "second-groq-decomposition-diagnostics-v1"
DIRECTORY = "artifacts/groq-diagnostic-trial2"


def prepare(root: Path):
    base = Settings(_env_file=root / ".env")
    if base.live_llm_enabled or not base.groq_api_key.get_secret_value():
        raise BudgetDenied("Application must remain offline with a private Groq key configured")
    ledger = root / "artifacts/groq-trial/initial-reservation.json"
    receipt = root / "artifacts/groq-trial/result.json"
    previous = json.loads(ledger.read_text())
    old = previous["plan"]
    if previous["status"] != "reserved_may_have_dispatched":
        raise BudgetDenied("Original consumed allocation required")
    settings = trial_settings(root)
    body = request_body(PROMPT, Decomposition, settings)
    expected = dict(
        model=old["model"],
        messages=[dict(role="user", content=old["prompt"])],
        response_format=old["strict_schema"],
        max_completion_tokens=old["max_output_tokens"],
        reasoning_effort=old["reasoning_effort"],
        stream=old["streaming"],
    )
    if body != expected or body["model"] != "openai/gpt-oss-120b":
        raise BudgetDenied("Request differs from the authorized previous trial")
    payload = json.dumps(body, ensure_ascii=True, allow_nan=False).encode()
    if len(payload) + 512 != old["input_reserved"] or len(payload) + 1536 > 4096:
        raise BudgetDenied("Request allocation differs")
    probes = {
        "unsupported_parameter": "Unsupported parameter: reasoning_format",
        "schema_rejected": "Invalid schema for response_format",
        "output_budget": "max_completion_tokens must be at least 2048",
        "model_permission": "The model `openai/gpt-oss-120b` does not exist",
    }
    if any(
        error_fields({"error": {"type": "invalid_request_error", "message": message}}).get(
            "category"
        )
        != category
        for category, message in probes.items()
    ):
        raise BudgetDenied("Diagnostic coverage preflight failed")
    # Only digests/configuration are persisted; no prompt, schema, headers or secret.
    return dict(
        trial_id=TRIAL_ID,
        provider="groq",
        model=body["model"],
        task="synthetic_decomposition",
        endpoint="https://api.groq.com/openai/v1/chat/completions",
        payload_sha256=hashlib.sha256(payload).hexdigest(),
        original_reservation_sha256=hashlib.sha256(ledger.read_bytes()).hexdigest(),
        original_receipt_sha256=hashlib.sha256(receipt.read_bytes()).hexdigest(),
        input_reserved=len(payload) + 512,
        max_output_tokens=1024,
        max_total_reserved=4096,
        max_requests=1,
        retries=0,
        concurrency=1,
        http_timeout_seconds=15,
        process_deadline_seconds=20,
        reasoning_effort="high",
        strict_schema=True,
        application_live_enabled=False,
        diagnostic_preflight="passed",
    )


def _write_exclusive(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, allow_nan=False)
        handle.flush()
        os.fsync(handle.fileno())


def allocate(root: Path):
    plan = prepare(root)
    _write_exclusive(
        root / DIRECTORY / "allocation.json",
        dict(plan=plan, reserved_at=datetime.now(UTC).isoformat(), status="reserved_no_reset"),
    )
    return plan


def _worker(pipe, root):
    client = None
    result = dict(status="failed", error="trial_failure", provider_usage=None)
    try:
        prepare(root)  # recheck payload and main application's disabled flag before dispatch
        client = GroqClient(trial_settings(root), transport=GroqHTTPTransport())
        response = client.complete(prompt=PROMPT, response_schema=Decomposition)
        if (
            response.ambiguous
            or len(response.claims) != 1
            or response.claims[0].text != CLAIM
            or response.claims[0].start != 0
            or response.claims[0].end != len(CLAIM)
        ):
            raise ValueError("Input mapping rejected")
        result = dict(
            status="completed", decomposition=response.model_dump(mode="json"), provider_usage=None
        )
    except Exception:
        pass  # no arbitrary exception/provider text crosses the process boundary
    finally:
        # Explicit projection drops ALL response headers, including rate-limit headers.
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
    plan = prepare(root)
    directory = root / DIRECTORY
    allocation = json.loads((directory / "allocation.json").read_text())
    if allocation["plan"] != plan or allocation["status"] != "reserved_no_reset":
        raise BudgetDenied("Independent durable allocation does not match")
    _write_exclusive(
        directory / "dispatch-reservation.json",
        dict(
            trial_id=TRIAL_ID,
            status="reserved_may_have_dispatched",
            reserved_at=datetime.now(UTC).isoformat(),
        ),
    )  # atomic, never reset/refund, including spawn failure or unknown timeout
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
            process.join(0.2)
            if process.is_alive():
                process.terminate()
                process.join(1)
            if process.is_alive():
                process.kill()
                process.join(1)
    _write_exclusive(directory / "result.json", result)
    return result

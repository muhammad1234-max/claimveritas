"""Fixed one-request trial preparation and exclusive durable reservation.

Application API/graph remains mock-only. Running this module never sends a request.
"""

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
from app.workflow.schemas import Decomposition

CLAIM = "A documented assessment is required."
PROMPT = (
    "Return strict JSON decomposition. Copy this single synthetic claim verbatim; "
    "use Python code-point start/end offsets, start inclusive/end exclusive. "
    "No legal analysis or additional claims. Set ambiguous=false.\n" + CLAIM
)
TRIAL_ID = "initial-groq-decomposition-v1"


def trial_settings(root: Path):
    base = Settings(_env_file=root / ".env")
    # Separate process-only allocation; never persist or enable the application's live flag.
    return base.model_copy(
        update=dict(
            llm_provider="groq",
            llm_model="openai/gpt-oss-120b",
            live_llm_enabled=True,
            llm_max_calls=1,
            llm_max_total_tokens=4096,
            llm_max_tokens_per_call=4096,
            llm_max_input_tokens=3072,
            llm_max_output_tokens=1024,
            llm_timeout_seconds=15,
            llm_max_retries=0,
        )
    )


def prepare(root: Path):
    settings = trial_settings(root)
    body = request_body(PROMPT, Decomposition, settings)
    reserved_input = len(json.dumps(body, ensure_ascii=True).encode()) + 512
    if reserved_input > 3072 or reserved_input + 1024 > 4096:
        raise BudgetDenied("Fixed trial exceeds allocation")
    return dict(
        trial_id=TRIAL_ID,
        mode="dry-run-no-network",
        model=settings.llm_model,
        endpoint=settings.groq_api_base + "/chat/completions",
        claim=CLAIM,
        prompt=PROMPT,
        input_reserved=reserved_input,
        max_output_tokens=1024,
        max_total_reserved=4096,
        max_requests=1,
        retries=0,
        http_timeout_seconds=15,
        process_deadline_seconds=20,
        key_configured=bool(settings.groq_api_key.get_secret_value()),
        strict_schema=body["response_format"],
        reasoning_effort="high",
        streaming=False,
        provider_tools=False,
    )


def reserve(path: Path, plan: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Atomic across processes, no TTL/reset/retry. Crashes remain reserved/unknown.
    with path.open("x", encoding="utf-8") as handle:
        json.dump(
            dict(
                trial_id=TRIAL_ID,
                status="reserved_may_have_dispatched",
                reserved_at=datetime.now(UTC).isoformat(),
                plan=plan,
            ),
            handle,
            indent=2,
        )
        handle.flush()
        os.fsync(handle.fileno())


def _worker(pipe, root):
    client = None
    result = dict(status="failed", error="trial_failure", provider_usage=None)
    try:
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
        result = dict(status="completed", decomposition=response.model_dump(mode="json"))
    except Exception:
        pass  # no provider text/exception detail crosses process boundary
    finally:
        result["records"] = client.records if client is not None else []
        if client is not None and client.records and client.records[-1]["token_usage"]:
            usage = client.records[-1]["token_usage"]
            result["provider_usage"] = dict(
                input_tokens=usage["prompt_tokens"], output_tokens=usage["completion_tokens"]
            )
        pipe.send(result)
        pipe.close()


def execute_once(root: Path):
    plan = prepare(root)
    if not plan["key_configured"]:
        raise BudgetDenied("GROQ_API_KEY is missing; no request reserved")
    plan["mode"] = "approved-single-request"
    ledger = root / "artifacts/groq-trial/initial-reservation.json"
    reserve(ledger, plan)  # fixed project path; no caller-controlled alternative trial ID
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
    # Keep reservation immutable; result is an additional exclusive file.
    with (ledger.parent / "result.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.flush()
        os.fsync(handle.fileno())
    return result

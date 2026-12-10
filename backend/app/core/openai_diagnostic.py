"""One independently authorized Responses diagnostic. Preparation never dispatches."""

import hashlib
import json
import multiprocessing
import time
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

from pydantic import Field

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.openai_http import OpenAIHTTPTransport
from app.core.openai_offline import (
    MODEL,
    FakeOpenAIHTTPS,
    cost,
    validated_output,
    validated_usage,
)
from app.core.openai_preparation import request_body
from app.workflow.groq_cli_model import bounded_http
from app.workflow.groq_preparation import FUTURE_CLAIM
from app.workflow.schemas import Decomposition, StrictModel

ALLOCATION = "openai-art11-decomposition-v1"
DIRECTORY = "artifacts/openai-diagnostics/" + ALLOCATION
MAX_COST = 20480  # USD millionths; $0.02048, not the full workflow allowance.


def encoded(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode()


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def payload():
    prompt = (
        "Return strict JSON decomposition. Copy this single claim verbatim; "
        "use Python code-point start/end offsets, start inclusive/end exclusive. "
        "No legal analysis or additional claims. Set ambiguous=false.\n" + FUTURE_CLAIM
    )
    body = request_body(prompt, Decomposition, MODEL, 1024, reasoning_effort="low")
    return dict(body, service_tier="default", stream=False)


def wire(body):
    # Identical to OpenAIHTTPTransport's actual serializer, distinct from canonical hashing.
    return json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode()


class Manifest(StrictModel):
    version: Literal[1] = 1
    allocation_id: Literal["openai-art11-decomposition-v1"] = ALLOCATION
    run_id: str
    provider: Literal["openai"] = "openai"
    model: Literal["gpt-6.1-sol"] = MODEL
    endpoint: Literal["https://api.openai.com/v1/responses"] = "https://api.openai.com/v1/responses"
    method: Literal["POST"] = "POST"
    reasoning_effort: Literal["low"] = "low"
    strict: Literal[True] = True
    claim: str
    payload_sha256: str
    wire_bytes: int
    estimated_input_bound: int
    input_planning_ceiling: Literal[2048] = 2048
    max_output_tokens: Literal[1024] = 1024
    max_requests: Literal[1] = 1
    retries: Literal[0] = 0
    concurrency: Literal[1] = 1
    http_timeout_seconds: Literal[15] = 15
    worker_deadline_seconds: Literal[20] = 20
    max_micro_usd: Literal[20480] = MAX_COST
    pricing_input_micro_usd_per_token: Literal[5] = 5
    pricing_output_micro_usd_per_token: Literal[10] = 10
    account_status: Literal["owner_verification_required"] = "owner_verification_required"
    bindings: dict[str, str]


class AccountProof(StrictModel):
    credit_usd: float = Field(ge=0.02048, allow_inf_nan=False, strict=True)
    observed_at: float = Field(ge=0, allow_inf_nan=False, strict=True)
    model_access_confirmed: Literal[True]
    account_limits_sufficient: Literal[True]
    standard_global_pricing_confirmed: Literal[True]
    no_other_intentional_requests: Literal[True]


def make_manifest(root):
    body = payload()
    size = len(wire(body))
    if size + 512 > 2048 or cost(size + 512, 1024) > MAX_COST:
        raise BudgetDenied("Diagnostic input/cost ceiling exceeded")
    files = (
        "backend/app/core/openai_diagnostic.py",
        "backend/app/core/openai_http.py",
        "backend/app/core/openai_offline.py",
        "backend/app/core/openai_preparation.py",
        "backend/app/core/config.py",
        "backend/app/core/structured.py",
        "backend/app/core/groq_diagnostic_trial.py",
        "backend/app/workflow/groq_cli_model.py",
        "backend/app/workflow/groq_preparation.py",
        "backend/app/workflow/schemas.py",
        "scripts/openai_diagnostic.py",
        "backend/uv.lock",
        "data/source_manifest.json",
        "data/raw/oj-l-202401689-en.xhtml",
        "data/parsed/sections.json",
        "data/parsed/references.json",
        "data/parsed/diagnostics.json",
        "data/qa/source_review.json",
    )
    return Manifest(
        run_id=str(uuid4()),
        claim=FUTURE_CLAIM,
        payload_sha256=hashlib.sha256(wire(body)).hexdigest(),
        wire_bytes=size,
        estimated_input_bound=size + 512,
        bindings={f: hashlib.sha256((root / f).read_bytes()).hexdigest() for f in files},
    ).model_dump(mode="json")


def pending(manifest):
    return {
        "manifest_sha256": digest(manifest),
        "status": "awaiting_explicit_owner_approval",
        "permission_to_dispatch": False,
    }


def prepare(root, directory):
    directory = Path(directory)
    if directory.name != ALLOCATION:
        raise BudgetDenied("Independent OpenAI allocation required")
    manifest = make_manifest(root)
    directory.mkdir(parents=True, exist_ok=False)
    _write_exclusive(directory / "manifest.json", manifest)
    _write_exclusive(directory / "authorization-required.json", pending(manifest))
    return manifest


def read_record(path):
    raw = path.read_bytes()
    if len(raw) > 32768:
        raise BudgetDenied("Oversized diagnostic record")
    return json.loads(raw)


def verify(root, directory):
    if Path(directory).name != ALLOCATION:
        raise BudgetDenied("Incorrect allocation")
    manifest = Manifest.model_validate(read_record(directory / "manifest.json")).model_dump(
        mode="json"
    )
    if str(UUID(manifest["run_id"])) != manifest["run_id"]:
        raise BudgetDenied("Noncanonical UUID")
    rebuilt = make_manifest(root)
    rebuilt["run_id"] = manifest["run_id"]
    if rebuilt != manifest or read_record(directory / "authorization-required.json") != pending(
        manifest
    ):
        raise BudgetDenied("Manifest/code/source/request binding changed")
    return manifest


def local_blockers(root):
    settings = Settings(_env_file=root / ".env")
    reasons = []
    if settings.live_llm_enabled:
        reasons.append("main_application_must_remain_offline")
    if (settings.llm_provider, settings.llm_model) != ("openai", MODEL):
        reasons.append("incorrect_provider_or_model")
    if not settings.openai_api_key.get_secret_value():
        reasons.append("local_OPENAI_API_KEY_missing")
    return reasons


def proof_check(proof):
    parsed = AccountProof.model_validate(proof)
    if not 0 <= time.time() - parsed.observed_at <= 300:
        raise BudgetDenied("Fresh owner-verified credit/account proof required")
    return parsed.model_dump(mode="json")


def authorize(root, directory, *, manifest_sha256, account_proof):
    """ONLY after the owner explicitly authorizes this manifest. No CLI auto-approval."""
    manifest = verify(root, directory)
    if digest(manifest) != manifest_sha256 or local_blockers(root):
        raise BudgetDenied("Incorrect digest or local readiness blocked")
    proof = proof_check(account_proof)
    if (directory / "authorization-consumed.json").exists():
        raise BudgetDenied("Allocation already consumed")
    _write_exclusive(
        directory / "owner-approval.json",
        {
            "manifest_sha256": manifest_sha256,
            "scope": "one_openai_decomposition",
            "account_proof": proof,
        },
    )


def require_approval(root, directory):
    manifest = verify(root, directory)
    approval = read_record(directory / "owner-approval.json")
    proof = proof_check(approval["account_proof"])
    if approval != {
        "manifest_sha256": digest(manifest),
        "scope": "one_openai_decomposition",
        "account_proof": proof,
    } or local_blockers(root):
        raise BudgetDenied("Owner approval or local readiness missing")
    return manifest


def consume(root, directory):
    manifest = require_approval(root, directory)
    _write_exclusive(
        directory / "authorization-consumed.json",
        {
            "manifest_sha256": digest(manifest),
            "max_micro_usd": MAX_COST,
            "status": "consumed_no_reset",
            "consumed_at": time.time(),
        },
    )
    return manifest


def perform(root, directory, *, fake=None):
    """Child-only exchange. Fake tests never read/transmit a real key."""
    manifest = require_approval(root, directory)
    consumed = read_record(directory / "authorization-consumed.json")
    if consumed["manifest_sha256"] != digest(manifest) or consumed["status"] != "consumed_no_reset":
        raise BudgetDenied("Authorization must be durable before dispatch")
    _write_exclusive(directory / "worker-claimed.json", {"manifest_sha256": digest(manifest)})
    _write_exclusive(
        directory / "request-reservation.json",
        {
            "manifest_sha256": digest(manifest),
            "max_requests": 1,
            "max_micro_usd": MAX_COST,
            "reserved_at": time.time(),
        },
    )
    result = {
        "status": "failed",
        "http_status": None,
        "provider_usage": None,
        "conservative_cost_micro_usd": None,
        "decomposition": None,
        "error": "transport_failure",
        "resumable": False,
    }
    started = time.monotonic()
    try:
        if fake is not None and type(fake) is not FakeOpenAIHTTPS:
            raise BudgetDenied("Invalid fake transport")
        sender = (
            fake
            if fake is not None
            else OpenAIHTTPTransport(Settings(_env_file=root / ".env").openai_api_key)
        )
        status, response = bounded_http(sender, payload(), {"timeout": 15, "retries": 0})
        result["http_status"] = status
        result["error"] = "provider_error"
        if status != 200:
            return result
        result["error"] = "invalid_usage"
        usage = validated_usage(response, manifest["estimated_input_bound"])
        result["provider_usage"] = usage.model_dump(mode="json")
        result["conservative_cost_micro_usd"] = cost(usage.input_tokens, usage.output_tokens)
        if result["conservative_cost_micro_usd"] > MAX_COST:
            raise BudgetDenied("Actual usage exceeds diagnostic cost allowance")
        result["error"] = "invalid_output"
        output = validated_output(status, response, Decomposition)
        if (
            output.ambiguous
            or len(output.claims) != 1
            or output.claims[0].text != FUTURE_CLAIM
            or output.claims[0].start != 0
            or output.claims[0].end != len(FUTURE_CLAIM)
        ):
            raise ValueError("Diagnostic input mapping rejected")
        result.update(status="completed", error=None, decomposition=output.model_dump(mode="json"))
    except TimeoutError:
        result["error"] = "timeout"
    except Exception:
        pass  # Only closed local categories persist; no raw exceptions, prompts or headers.
    finally:
        result["latency_ms"] = round((time.monotonic() - started) * 1000, 3)
        _write_exclusive(directory / "request-outcome.json", result)
    return result


def _worker(pipe, root, directory):
    try:
        pipe.send(perform(root, directory))
    except Exception:
        pipe.send({"status": "failed", "error": "worker_failure", "resumable": False})
    finally:
        pipe.close()


def execute_approved(root, directory):
    consume(root, directory)  # Durable before worker creation, even if startup is interrupted.
    context = multiprocessing.get_context("spawn")
    receive, send = context.Pipe(duplex=False)
    worker = context.Process(target=_worker, args=(send, root, directory), daemon=True)
    started = time.monotonic()
    result = {"status": "failed", "error": "worker_deadline", "resumable": False}
    try:
        worker.start()
        send.close()
        if receive.poll(max(0, 20 - (time.monotonic() - started))):
            result = receive.recv()
    finally:
        receive.close()
        if worker.pid is not None:
            worker.join(timeout=0.1)
            if worker.is_alive():
                worker.terminate()
                worker.join(timeout=1)
        _write_exclusive(directory / "result.json", result)
    return result

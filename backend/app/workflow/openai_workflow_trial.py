"""Normal G5/G3/G4 pipeline with a scoped OpenAI client, never a mock decomposition."""

import json
import time
from contextlib import contextmanager
from functools import partial
from queue import Empty, Queue
from threading import Lock, Thread
from typing import Literal
from uuid import UUID

from pydantic import Field
from sqlalchemy import text

from app.api.schemas import RunResponse, VerifyRequest
from app.api.workflow_service import WorkflowService
from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.groq_tokens import GroqTokenCounter
from app.core.model_diagnostics import ModelDiagnostics, ModelOutputFailure, reject
from app.core.openai_http import OpenAIHTTPTransport
from app.core.openai_offline import (
    CAPS,
    CONTRACTS,
    MODEL,
    FakeOpenAIHTTPS,
    OpenAICall,
    cost,
    validated_output,
    validated_usage,
)
from app.core.openai_preparation import request_body
from app.core.openai_workflow_trial import (
    WorkflowAudit,
    consume,
    digest,
    ledger,
    read_record,
    require_approval,
    verify,
)
from app.ingestion.snapshot import load_snapshot
from app.workflow.decomposition import offset_failure
from app.workflow.evidence_prompt import compact_prompt
from app.workflow.groq_cli import local_engine
from app.workflow.groq_optimized import optimized_limits
from app.workflow.offline import corpus_dependencies
from app.workflow.runner import run_isolated
from app.workflow.schemas import Decomposition, Limits


def bounded_exchange(sender, body):
    """45 seconds total for DNS/connect/read. No retry or continuation after timeout."""
    end = time.monotonic() + 45
    if hasattr(sender, "bind_deadline"):
        sender.bind_deadline(end)
    replies = Queue(maxsize=1)

    def run():
        try:
            if time.monotonic() >= end:
                return
            replies.put((True, sender(body, timeout=45, retries=0)))
        except TimeoutError:
            replies.put((False, "timeout"))
        except Exception:
            replies.put((False, "transport_failure"))

    Thread(target=run, daemon=True).start()
    try:
        passed, value = replies.get(timeout=max(0, end - time.monotonic()))
    except Empty:
        raise TimeoutError("Scoped OpenAI HTTP deadline") from None
    if time.monotonic() >= end:
        raise TimeoutError("Scoped OpenAI HTTP deadline")
    if not passed:
        if value == "timeout":
            raise TimeoutError("Scoped OpenAI HTTP deadline")
        raise ValueError("Scoped OpenAI transport failure")
    return value


class WorkflowClient:
    def __init__(self, root, directory, manifest, *, counter, fake=None, clock=None):
        self.root, self.directory, self.manifest = root, directory, manifest
        require_approval(root, directory, manifest, after_consumption=True)
        consumed = read_record(directory / "authorization-consumed.json")
        if consumed["manifest_sha256"] != digest(manifest) or consumed["mode"] != manifest["mode"]:
            raise BudgetDenied("Durable authorization required before model initialization")
        if manifest["mode"] == "offline_fake" and type(fake) is not FakeOpenAIHTTPS:
            raise BudgetDenied("Offline workflow requires explicit fake transport")
        if manifest["mode"] == "hosted" and (fake is not None or clock is not None):
            raise BudgetDenied("Hosted workflow cannot substitute fake responses or clocks")
        _write_exclusive(directory / "worker-claimed.json", {"manifest_sha256": digest(manifest)})
        self.counter, self.fake = counter, fake
        self.clock = clock
        self.wall = clock.wall if clock else time.time
        self.monotonic = clock.monotonic if clock else time.monotonic
        self.sleep = clock.sleep if clock else time.sleep
        self.started, self.last_response = self.monotonic(), None
        self.calls, self.measurements = [], []
        self.lock, self.blocked = Lock(), False

    def stop(self, reason):
        self.blocked = True
        if not (self.directory / "stopped.json").exists():
            _write_exclusive(self.directory / "stopped.json", {"reason": reason})

    def complete(self, *, prompt, response_schema):
        if not self.lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent workflow request forbidden")
        record = None
        diagnostic = ModelDiagnostics()
        try:
            number = len(self.calls)
            if self.blocked or number >= 3 or response_schema is not CONTRACTS[number]:
                raise BudgetDenied("Workflow stage/request limit")
            require_approval(self.root, self.directory, self.manifest, after_consumption=True)
            if verify(self.root, self.directory) != self.manifest:
                raise BudgetDenied("Changed workflow bindings")
            wait = (
                max(0, 65 - (self.monotonic() - self.last_response))
                if self.last_response is not None
                else 0
            )
            if self.monotonic() - self.started + wait + 45 > 360:
                raise TimeoutError("Insufficient worker allowance")
            if wait:
                before = self.monotonic()
                self.sleep(wait)
                if self.monotonic() - before < wait:
                    raise TimeoutError("Interrupted rate-limit spacing")
            body = request_body(prompt, response_schema, MODEL, 1024, reasoning_effort="low")
            body.update(service_tier="default", stream=False)
            wire = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode()
            bound = len(wire) + 512
            ordinary = len(self.counter.encoder.encode_ordinary(wire.decode()))
            measurement = dict(
                operation=response_schema.__name__,
                wire_bytes=len(wire),
                input_byte_framing_bound=bound,
                proxy_input_tokens=ordinary + 512,
                tokenizer="pinned_o200k_ordinary_proxy_not_verified_GPT6_tokenizer",
            )
            self.measurements.append(measurement)
            reserved = cost(bound, 1024)
            if (
                bound > CAPS[response_schema.__name__]
                or sum(c.reserved_micro_usd for c in self.calls) + reserved > 200000
            ):
                raise BudgetDenied("Required context/input/cost exceeds allocation")
            _write_exclusive(
                self.directory / f"request-{number + 1:02d}-reservation.json",
                {
                    **measurement,
                    "reserved_at": self.wall(),
                    "reserved_micro_usd": reserved,
                    "payload_sha256": digest(body),
                },
            )
            record = OpenAICall(
                operation=response_schema.__name__,
                status="failed",
                http_status=None,
                input_bound=bound,
                reserved_micro_usd=reserved,
                usage=None,
                accounted_micro_usd=None,
                latency_ms=0,
            )
            self.calls.append(record)
            started = self.monotonic()
            sender = (
                self.fake
                if self.fake is not None
                else OpenAIHTTPTransport(
                    Settings(_env_file=self.root / ".env").openai_api_key, max_timeout_seconds=45
                )
            )
            diagnostic.stage = "transport"
            status, response = bounded_exchange(sender, body)
            record.http_status = status
            self.last_response = self.monotonic()
            if status != 200:
                raise reject(diagnostic, "provider_http_failure")
            if not isinstance(response, dict):
                raise reject(diagnostic, "provider_envelope_invalid")
            completion = response.get("status")
            diagnostic.provider_completion_status = (
                completion
                if completion
                in ("completed", "incomplete", "failed", "cancelled", "queued", "in_progress")
                else "unknown"
            )
            diagnostic.stage = "usage"
            usage = validated_usage(response, bound)
            record.usage = usage
            record.accounted_micro_usd = cost(usage.input_tokens, usage.output_tokens)
            result = validated_output(status, response, response_schema, diagnostics=diagnostic)
            if response_schema is Decomposition:
                diagnostic.stage = "offsets"
                failure = offset_failure(result, self.manifest["claim"])
                diagnostic.offsets_verified = failure is None
                if failure:
                    category = (
                        "decomposition_coverage_invalid"
                        if failure == "incomplete_decomposition"
                        else "decomposition_offsets_invalid"
                    )
                    raise reject(diagnostic, category)
                diagnostic.stage = "trial_profile"
                if result.ambiguous:
                    diagnostic.profile_violation = "ambiguous_decomposition"
                    raise reject(diagnostic, "trial_ambiguous_decomposition")
                if len(result.claims) != 1:
                    diagnostic.profile_violation = "multiple_atomic_claims"
                    raise reject(diagnostic, "trial_multiple_atomic_claims")
            diagnostic.stage = "complete"
            record.status = "validated"
            return result
        except Exception as error:
            if isinstance(error, ModelOutputFailure):
                diagnostic = error.diagnostics
            elif isinstance(error, BudgetDenied):
                diagnostic.failure_category = "request_authorization_or_budget_failure"
            elif isinstance(error, TimeoutError):
                diagnostic.failure_category = "provider_timeout"
            elif diagnostic.stage == "usage" and isinstance(error, (ValueError, TypeError)):
                diagnostic.failure_category = "provider_usage_invalid"
            elif diagnostic.stage == "transport":
                diagnostic.failure_category = "provider_transport_failure"
            else:
                diagnostic.failure_category = "internal_processing_error"
            self.stop(diagnostic.failure_category)
            raise ModelOutputFailure(diagnostic) from None
        finally:
            if record is not None:
                record.diagnostics = diagnostic
                record.latency_ms = max(0, (self.monotonic() - started) * 1000)
                self.last_response = self.monotonic()
                _write_exclusive(
                    self.directory / f"request-{len(self.calls):02d}-outcome.json",
                    {**record.model_dump(mode="json"), "response_received_at": self.wall()},
                )
            self.lock.release()


class WorkflowModel:
    def __init__(self, client, sections):
        self.client, self.sections, self.context_audit = client, sections, None

    def complete(self, *, prompt, response_schema):
        try:
            transformed, context = compact_prompt(prompt, response_schema, self.sections)
            if context is not None:
                self.context_audit = context.model_dump(mode="json")
            return self.client.complete(prompt=transformed, response_schema=response_schema)
        except Exception:
            self.client.stop("model_or_context_failure")
            raise

    def result_identity(self):
        hosted = self.client.manifest["mode"] == "hosted"
        return {
            "model_id": "openai:gpt-6.1-sol" if hosted else "offline-openai-workflow",
            "assessment_mode": "hosted" if hosted else "mock",
        }

    def audit(self):
        return WorkflowAudit(
            execution_mode=self.client.manifest["mode"],
            calls=self.client.calls,
            measurements=self.client.measurements,
            context_audit=self.context_audit,
        ).model_dump(mode="json")


class ScopedResponse(RunResponse):
    assessment_mode: Literal["mock", "hosted"]
    mock_scenario: str = Field(default="", exclude=True)
    notice: str = "Quotations require deterministic source verification; not legal advice."


class ScopedRequest(VerifyRequest):
    mock_scenario: Literal["openai_hosted_trial", "openai_offline_trial"]


class WorkflowTrialService(WorkflowService):
    response_model = ScopedResponse

    def __init__(self, engine, *, mode, **kwargs):
        if mode not in ("hosted", "offline_fake"):
            raise BudgetDenied("Unknown workflow execution mode")
        self.mode = mode
        self.model_id = "openai:gpt-6.1-sol" if mode == "hosted" else "offline-openai-workflow"
        self.assessment_mode = "hosted" if mode == "hosted" else "mock"
        self.accepted_model_ids = {self.model_id}
        self.reasoning_prefix = (
            "OpenAI workflow: " if mode == "hosted" else "OFFLINE FAKE OpenAI workflow: "
        )
        super().__init__(engine, **kwargs)

    def validate_provider_audit(self, value):
        audit = WorkflowAudit.model_validate(value)
        if audit.execution_mode != self.mode:
            raise ValueError("Workflow mode/provenance mismatch")
        return audit.model_dump(mode="json")


class WorkflowLimits(Limits):
    # Scoped extension: the normal graph's 300-second ceiling remains unchanged.
    timeout_seconds: float = Field(default=360, gt=0, le=360, allow_inf_nan=False)


def limits():
    return WorkflowLimits(**{**optimized_limits().model_dump(), "timeout_seconds": 360})


@contextmanager
def dependencies(root, directory, *, fake=None, clock=None):
    manifest = verify(root, directory)
    counter = GroqTokenCounter(root / ".cache/groq/o200k_base.tiktoken")
    client = WorkflowClient(root, directory, manifest, counter=counter, fake=fake, clock=clock)
    snapshot = load_snapshot(root / "data")
    model = WorkflowModel(client, {s["id"]: s for s in snapshot["sections"]})
    settings = Settings(_env_file=root / ".env")
    with corpus_dependencies(root, settings.database_url.get_secret_value()) as tools:
        yield model, tools


def execute(root, directory, *, engine=None, executor=run_isolated, fake=None, clock=None):
    initial = verify(root, directory)
    if initial["mode"] == "hosted" and (
        engine is not None or executor is not run_isolated or fake is not None or clock is not None
    ):
        raise BudgetDenied("Hosted entrypoint rejects offline test injection before admission")
    manifest = consume(root, directory)
    db = engine if engine is not None else local_engine(root)
    try:
        with db.connect() as conn:
            if conn.execute(
                text("SELECT EXISTS(SELECT 1 FROM runs WHERE id=:id)"),
                {"id": UUID(manifest["run_id"])},
            ).scalar_one():
                raise BudgetDenied("Run UUID already exists; use read-only recovery")
        service = WorkflowTrialService(
            db,
            mode=manifest["mode"],
            executor=executor,
            factory=partial(dependencies, root, directory, fake=fake, clock=clock),
            limits=limits(),
        )
        saved = service.submit_request(
            ScopedRequest(
                text=manifest["claim"],
                request_id=UUID(manifest["run_id"]),
                mock_scenario="openai_hosted_trial"
                if manifest["mode"] == "hosted"
                else "openai_offline_trial",
            )
        )
        reloaded = service.get(saved.run_id)
        if saved != reloaded:
            raise ValueError("Persisted/readback result mismatch")
        receipt = {
            "manifest_sha256": digest(manifest),
            "mode": manifest["mode"],
            "ledger": ledger(directory),
            "readback_verified": True,
            "status": saved.status,
            "resumable": False,
        }
        _write_exclusive(directory / "result.json", receipt)
        return {"result": saved.model_dump(mode="json"), "receipt": receipt}
    finally:
        if engine is None:
            db.dispose()


def read(root, directory, *, engine=None):
    manifest = verify(root, directory)
    db = engine if engine is not None else local_engine(root)
    try:
        service = WorkflowTrialService(db, mode=manifest["mode"], limits=limits())
        saved = service.get(UUID(manifest["run_id"]))
        return {"result": saved.model_dump(mode="json"), "ledger": ledger(directory)}
    finally:
        if engine is None:
            db.dispose()

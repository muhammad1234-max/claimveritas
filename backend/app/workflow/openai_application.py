"""Normal G5 model client using the existing Responses protocol and source packer."""

import json
import multiprocessing
import time
from contextlib import contextmanager
from typing import Literal

from pydantic import Field

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.groq_tokens import GroqTokenCounter
from app.core.groq_workflow_guard import digest, read_record
from app.core.model_diagnostics import ModelDiagnostics, ModelOutputFailure, reject
from app.core.openai_http import OpenAIHTTPTransport
from app.core.openai_offline import FakeOpenAIHTTPS, OpenAICall, validated_output, validated_usage
from app.core.openai_preparation import request_body
from app.core.openai_session import (
    INPUT_CAPS,
    CapacitySessionPolicy,
    CaseAdmissionDenied,
    SessionStore,
    contained_decomposition,
    input_cap,
)
from app.ingestion.snapshot import load_snapshot
from app.workflow.decomposition import PassageDecomposition, resolve_passages
from app.workflow.evidence_prompt import compact_prompt
from app.workflow.offline import corpus_dependencies
from app.workflow.openai_workflow_trial import bounded_exchange
from app.workflow.schemas import Decomposition, StrictModel


class ApplicationAudit(StrictModel):
    protocol: Literal["openai-application-v1"] = "openai-application-v1"
    provider: Literal["openai"] = "openai"
    model: Literal["gpt-6.1-sol"] = "gpt-6.1-sol"
    execution_mode: Literal["hosted", "offline_fake_application"]
    session_id: str
    calls: list[OpenAICall] = Field(max_length=26)
    measurements: list[dict] = Field(max_length=26)


def stored_audit(store, run_id):
    calls = []
    for row in store.entries():
        if row["run_id"] != str(run_id):
            continue
        record = row["outcome"]
        if record is None:
            record = OpenAICall(
                operation=row["operation"],
                status="failed",
                http_status=None,
                input_bound=row["input_bound"],
                reserved_micro_usd=row["reserved_micro_usd"],
                usage=None,
                accounted_micro_usd=None,
                latency_ms=0,
                diagnostics=ModelDiagnostics(
                    stage="transport", failure_category="provider_timeout"
                ),
            ).model_dump(mode="json")
        calls.append(OpenAICall.model_validate(record))
    measurements = [
        r["measurement"]
        for r in store.entries()
        if r["run_id"] == str(run_id) and "measurement" in r
    ]
    return ApplicationAudit(
        execution_mode=store.policy.mode,
        session_id=store.session_id,
        calls=calls,
        measurements=measurements,
    ).model_dump(mode="json")


class ApplicationClient:
    def __init__(self, root, session_id, run_id, claim, *, fake=None):
        self.store = SessionStore(root, session_id)
        self.store.verify()
        self.run_id, self.claim = str(run_id), claim
        admitted = read_record(self.store.run_directory(run_id) / "admitted.json")
        if (
            admitted["claim_sha256"] != digest(claim)
            or admitted["manifest_sha256"] != self.store.manifest_digest
        ):
            raise BudgetDenied("Run admission does not match input")
        mode = self.store.policy.mode
        if (mode == "offline_fake_application" and type(fake) is not FakeOpenAIHTTPS) or (
            mode == "hosted" and fake is not None
        ):
            raise BudgetDenied("Transport/mode mismatch; no fallback")
        if mode == "hosted":
            settings = Settings(_env_file=self.store.root / ".env")
            if (
                not settings.live_llm_enabled
                or settings.app_inference_mode != "openai"
                or not settings.openai_api_key.get_secret_value()
            ):
                raise BudgetDenied("Local hosted access is disabled")
        self.fake, self.calls, self.measurements = fake, [], []
        if fake is not None and isinstance(self.store.policy, CapacitySessionPolicy):
            fake.max_request_bytes = self.store.policy.input_allocation_ceiling - 512
        vocab = self.store.root / ".cache/groq/o200k_base.tiktoken"
        self.counter = GroqTokenCounter(vocab) if vocab.is_file() else None
        _write_exclusive(
            self.store.run_directory(run_id) / "worker-claimed.json",
            dict(manifest_sha256=self.store.manifest_digest),
        )

    def complete(self, *, prompt, response_schema):
        record = number = None
        diagnostic = ModelDiagnostics()
        started = time.monotonic()
        try:
            if response_schema.__name__ not in INPUT_CAPS:
                raise BudgetDenied("Unsupported model operation")
            parent = multiprocessing.parent_process()
            if parent is not None and not parent.is_alive():
                raise BudgetDenied("Worker parent is unavailable")
            if self.store.policy.mode == "hosted" and parent is None:
                raise BudgetDenied("Hosted requests require the isolated application worker")
            wire_schema = (
                PassageDecomposition if response_schema is Decomposition else response_schema
            )
            if response_schema is Decomposition:
                instruction, separator, payload = prompt.rpartition("\n")
                prompt = (
                    instruction
                    + " Copy each atomic passage exactly from the input; do not rewrite it. "
                    "Python locates passages and calculates offsets. Each passage must occur "
                    "exactly once. Preserve conjunctions, punctuation, negation and all "
                    "non-whitespace input in the original order." + separator + payload
                )
            body = request_body(prompt, wire_schema, "gpt-6.1-sol", 1024, reasoning_effort="low")
            body.update(service_tier="default", stream=False)
            wire = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode()
            bound = len(wire) + 512
            self.measurements.append(
                dict(
                    operation=response_schema.__name__,
                    wire_bytes=len(wire),
                    input_byte_framing_bound=bound,
                    token_estimate_kind="conservative_byte_framing_allocation_not_actual_usage",
                    proxy_input_tokens=(
                        len(self.counter.encoder.encode_ordinary(wire.decode())) + 512
                        if self.counter
                        else None
                    ),
                    proxy_tokenizer="pinned_o200k_ordinary_not_verified_GPT6_tokenizer",
                )
            )
            number, reserved = self.store.reserve(
                self.run_id,
                response_schema.__name__,
                digest(body),
                bound,
                measurement=self.measurements[-1],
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
            sender = self.fake
            if sender is None:
                sender = OpenAIHTTPTransport(
                    Settings(_env_file=self.store.root / ".env").openai_api_key,
                    max_timeout_seconds=45,
                    max_request_bytes=(
                        input_cap(self.store.policy, response_schema.__name__) - 512
                        if isinstance(self.store.policy, CapacitySessionPolicy)
                        else 24064
                    ),
                )
            diagnostic.stage = "transport"
            status, response = bounded_exchange(sender, body)
            record.http_status = status
            if status != 200:
                raise reject(diagnostic, "provider_http_failure")
            diagnostic.stage = "usage"
            record.usage = validated_usage(response, bound)
            record.accounted_micro_usd = (
                record.usage.input_tokens * 5 + record.usage.output_tokens * 10
            )
            result = validated_output(status, response, wire_schema, diagnostics=diagnostic)
            if response_schema is Decomposition:
                diagnostic.stage = "offsets"
                diagnostic.atomic_claim_count = len(result.claims)
                diagnostic.ambiguous = result.ambiguous
                result, failure = resolve_passages(result, self.claim)
                diagnostic.offsets_verified = failure is None
                if failure:
                    raise reject(diagnostic, failure)
                # Normal G5 handles ambiguous and 1-5 claim outputs. No trial profile.
            diagnostic.stage, record.status = "complete", "validated"
            return result
        except Exception as error:
            if isinstance(error, ModelOutputFailure):
                diagnostic = error.diagnostics
            elif isinstance(error, CaseAdmissionDenied):
                diagnostic.failure_category = "case_admission_denied"
                directory = self.store.run_directory(self.run_id)
                index = len(list(directory.glob("admission-denied-*.json"))) + 1
                _write_exclusive(
                    directory / f"admission-denied-{index:04d}.json",
                    dict(
                        operation=response_schema.__name__,
                        input_byte_framing_bound=bound,
                        wire_bytes=len(wire),
                        dispatch_occurred=False,
                        manifest_sha256=self.store.manifest_digest,
                    ),
                )
            elif isinstance(error, BudgetDenied):
                diagnostic.failure_category = "request_authorization_or_budget_failure"
            elif isinstance(error, TimeoutError):
                diagnostic.failure_category = "provider_timeout"
            elif diagnostic.stage == "usage":
                diagnostic.failure_category = "provider_usage_invalid"
            else:
                diagnostic.failure_category = "provider_transport_failure"
            if not isinstance(error, CaseAdmissionDenied) and not contained_decomposition(
                self.store.policy,
                response_schema.__name__,
                diagnostic,
                record.usage if record is not None else None,
            ):
                self.store.stop(diagnostic.failure_category)
            raise ModelOutputFailure(diagnostic) from None
        finally:
            if record is not None:
                record.latency_ms = max(0, (time.monotonic() - started) * 1000)
                record.diagnostics = diagnostic
                self.store.outcome(number, record.model_dump(mode="json"))
                headers = getattr(locals().get("sender"), "rate_limits", {})
                if headers:
                    _write_exclusive(
                        self.store.directory / f"requests/{number:04d}-rate-limits.json", headers
                    )


class ApplicationModel:
    def __init__(self, client, sections):
        self.client, self.sections = client, {s["id"]: s for s in sections}

    def complete(self, *, prompt, response_schema):
        # The lossless packer predates normal hosted mode and deliberately blocks
        # reformulation for the old three-request diagnostic only. Normal G5's
        # evidence-driven reformulation uses its unchanged production prompt.
        if response_schema.__name__ == "Reformulation":
            return self.client.complete(prompt=prompt, response_schema=response_schema)
        transformed, _ = compact_prompt(prompt, response_schema, self.sections)
        return self.client.complete(prompt=transformed, response_schema=response_schema)

    def result_identity(self):
        hosted = self.client.store.policy.mode == "hosted"
        return dict(
            model_id="openai:gpt-6.1-sol" if hosted else "offline-openai-application-gpt-6.1-sol",
            assessment_mode="hosted" if hosted else "mock",
        )

    def audit(self):
        return ApplicationAudit(
            execution_mode=self.client.store.policy.mode,
            session_id=self.client.store.session_id,
            calls=self.client.calls,
            measurements=self.client.measurements,
        ).model_dump(mode="json")


@contextmanager
def application_dependencies(root, database_url, session_id, run_id, claim, fake=None):
    with corpus_dependencies(root, database_url) as tools:
        client = ApplicationClient(root, session_id, run_id, claim, fake=fake)
        yield ApplicationModel(client, load_snapshot(root / "data")["sections"]), tools

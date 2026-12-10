"""G8-B3 fixed low-effort workflow profile with fake HTTPS only, never a live factory."""

import json
from threading import Lock
from typing import Literal

from pydantic import Field, SecretStr, model_validator

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq import CATEGORIES, GroqClient
from app.core.groq_fake_https import OfflineGroqHTTPS
from app.core.provider_diagnostics import sanitize_diagnostics
from app.workflow.schemas import (
    Assessment,
    Decomposition,
    Limits,
    Reformulation,
    Selection,
    StrictModel,
)

MODEL = "openai/gpt-oss-120b"
FUTURE_CLAIM = (
    "The technical documentation of a high-risk AI system shall be drawn up before that "
    "system is placed on the market or put into service and shall be kept up-to-date."
)
CONTRACTS = (Decomposition, Selection, Assessment, Reformulation)
MAX_REQUESTS = 6
MAX_INPUT = 28672  # conservative UTF-8 byte/framing bound, not measured model tokens
MAX_OUTPUT = 1024


class ReportedTokens(StrictModel):
    prompt_tokens: int = Field(ge=0)
    completion_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)


class ProviderCall(StrictModel):
    operation: Literal["Decomposition", "Selection", "Assessment", "Reformulation"]
    provider: Literal["groq"]
    model: Literal["openai/gpt-oss-120b"]
    execution_mode: Literal["offline_fake"]
    request_number: int = Field(ge=1, le=6)
    input_reserved: int = Field(ge=1, le=MAX_INPUT)
    output_limit: Literal[1024]
    token_usage: ReportedTokens | None
    status_code: int | None
    error_category: str | None
    latency_ms: float = Field(ge=0, le=300000, allow_inf_nan=False)
    provider_diagnostics: dict | None = None

    @model_validator(mode="after")
    def safe_fields(self):
        if self.error_category is not None and self.error_category not in CATEGORIES | {"timeout"}:
            raise ValueError("Unrecognized provider failure category")
        if self.provider_diagnostics is not None and (
            sanitize_diagnostics(self.provider_diagnostics) != self.provider_diagnostics
        ):
            raise ValueError("Unsafe provider diagnostics")
        if self.status_code is not None and not 100 <= self.status_code <= 599:
            raise ValueError("Invalid HTTP status")
        return self


class ContextAudit(StrictModel):
    windows_before: int = Field(ge=0, le=15)
    windows_after: int = Field(ge=0, le=15)
    source_characters_before: int = Field(ge=0)
    source_characters_after: int = Field(ge=0)
    coverage_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    aliased_section_ids: list[str] = Field(max_length=15)
    partial_section_ids: list[str] = Field(max_length=15)


class TokenEstimate(StrictModel):
    operation: Literal["Decomposition", "Selection", "Assessment"]
    wire_bytes: int = Field(ge=1, le=28160)
    byte_framing_allocation_units: int = Field(ge=1, le=28672)
    serialized_ordinary_tokens: int = Field(ge=1, le=5632)
    estimated_input_tokens: int = Field(ge=1, le=5632)
    framing_allowance: Literal[512]
    tokenizer_sha256: Literal["446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d"]

    @model_validator(mode="after")
    def consistent(self):
        if (
            self.estimated_input_tokens != self.serialized_ordinary_tokens + 512
            or self.byte_framing_allocation_units != self.wire_bytes + 512
        ):
            raise ValueError("Inconsistent token estimate")
        return self


class ProviderAudit(StrictModel):
    execution_mode: Literal["offline_fake_https"]
    candidate_model: Literal["openai/gpt-oss-120b"]
    reasoning_effort: Literal["low"]
    max_requests: Literal[3, 6]
    context_policy: Literal[
        "complete_source_windows_without_search_paths_v1", "lossless_contained_windows_v2"
    ] = "complete_source_windows_without_search_paths_v1"
    provider_calls: list[ProviderCall] = Field(max_length=6)
    context_audit: ContextAudit | None = None
    token_estimates: list[TokenEstimate] | None = Field(default=None, max_length=3)

    @model_validator(mode="after")
    def ordered_calls(self):
        if len(self.provider_calls) > self.max_requests or [
            r.request_number for r in self.provider_calls
        ] != list(range(1, len(self.provider_calls) + 1)):
            raise ValueError("Provider records must preserve request order")
        if self.token_estimates is not None and [t.operation for t in self.token_estimates] != [
            r.operation for r in self.provider_calls
        ]:
            raise ValueError("Estimates must correspond to provider attempts")
        return self


class HostedProviderCall(ProviderCall):
    execution_mode: Literal["hosted"]


class HostedProviderAudit(ProviderAudit):
    execution_mode: Literal["hosted_https"]
    max_requests: Literal[3]
    context_policy: Literal["lossless_contained_windows_v2"]
    provider_calls: list[HostedProviderCall] = Field(max_length=3)


def validate_audit(value, *, allow_hosted=False):
    model = HostedProviderAudit if allow_hosted else ProviderAudit
    parsed = model.model_validate(value)
    return parsed.model_dump(
        mode="json",
        exclude={k for k in ("context_audit", "token_estimates") if getattr(parsed, k) is None},
    )


def provider_prompt(prompt, schema):
    """Drop duplicated search metadata only; preserve every source character and citation field.

    Full paths/ranks remain in graph state and persisted evidence. No source window,
    quotation, offset, condition, definition or exception is truncated here.
    """
    if not prompt.startswith("ClaimVeritas structured task.") or schema not in (
        Selection,
        Assessment,
    ):
        return prompt
    instruction, _, encoded = prompt.rpartition("\n")
    payload = json.loads(encoded)
    if schema is Selection:
        for window in payload["windows"]:
            window.pop("path", None)
    else:
        for evidence in payload["evidence"]:
            retrieval = evidence.get("retrieval", {})
            evidence["retrieval"] = {
                key: retrieval[key] for key in ("origin", "hop_depth") if key in retrieval
            }
    return instruction + "\n" + json.dumps(payload, ensure_ascii=False)


def workflow_limits():
    return Limits(
        max_steps=40,
        max_tool_calls=64,
        max_model_calls=MAX_REQUESTS,
        max_tokens_per_call=32768,
        max_total_tokens=196608,
        max_output_tokens=MAX_OUTPUT,
        timeout_seconds=90,
    )


class PreparedGroqModel:
    """ModelClient for unchanged LangGraph nodes; only injected in-memory HTTPS is permitted."""

    context_policy = "complete_source_windows_without_search_paths_v1"
    audit_execution_mode = "offline_fake_https"

    def __init__(self, exchange, *, settings=None, journal=None, request_limit=6):
        if type(request_limit) is not int or request_limit not in (3, 6):
            raise ValueError("Unsupported diagnostic request limit")
        self.request_limit = request_limit
        base = settings or Settings(_env_file=None, llm_provider="groq", llm_model=MODEL)
        if base.live_llm_enabled or base.llm_provider != "groq" or base.llm_model != MODEL:
            raise BudgetDenied("Offline Groq 120B preparation only; no provider/model fallback")
        self.settings = base.model_copy(
            update=dict(
                groq_api_key=SecretStr(""),
                llm_api_key=SecretStr(""),
                live_llm_enabled=False,
                llm_max_calls=request_limit,
                llm_max_input_tokens=MAX_INPUT,
                llm_max_output_tokens=MAX_OUTPUT,
                llm_max_tokens_per_call=MAX_INPUT + MAX_OUTPUT,
                llm_max_total_tokens=request_limit * (MAX_INPUT + MAX_OUTPUT),
                llm_timeout_seconds=15,
                llm_max_retries=0,
            )
        )
        self.journal = journal
        self.request_lock = Lock()
        fake_transport = OfflineGroqHTTPS(exchange, max_request_bytes=MAX_INPUT - 512)

        def transport(body, **options):
            if self.journal is not None:
                return self.journal.exchange(fake_transport, body, **options)
            return fake_transport(body, **options)

        self.client = GroqClient(
            self.settings,
            transport=transport,
            offline=True,
            reasoning_effort="low",
        )

    def complete(self, *, prompt, response_schema):
        if response_schema not in CONTRACTS:
            raise ValueError("Unapproved workflow response contract")
        if not self.request_lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent prepared workflow calls forbidden")
        before = len(self.client.records)
        passed = False
        try:
            response = self.client.complete(
                prompt=self.transform_prompt(prompt, response_schema),
                response_schema=response_schema,
            )
            self.validate_response(response, response_schema)
            passed = True
            return response
        finally:
            try:
                for record in self.client.records[before:]:
                    record["operation"] = response_schema.__name__
                if self.journal is not None:
                    self.journal.validate_last(passed)
            finally:
                self.request_lock.release()

    def transform_prompt(self, prompt, schema):
        return provider_prompt(prompt, schema)

    def validate_response(self, response, schema):
        pass

    def result_identity(self):
        return {}

    def audit(self):
        """No prompts, source windows, headers, reasoning or raw errors cross this boundary."""
        fields = {
            "operation",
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
        }
        records = []
        for record in self.client.records:
            safe = {key: value for key, value in record.items() if key in fields}
            if "provider_diagnostics" in record:
                safe["provider_diagnostics"] = sanitize_diagnostics(record["provider_diagnostics"])
            records.append(safe)
        return validate_audit(
            dict(
                execution_mode=self.audit_execution_mode,
                candidate_model=MODEL,
                reasoning_effort="low",
                max_requests=self.request_limit,
                context_policy=self.context_policy,
                **({"context_audit": self.context_audit} if hasattr(self, "context_audit") else {}),
                **({"token_estimates": self.measurements} if hasattr(self, "measurements") else {}),
                provider_calls=records,
            ),
            allow_hosted=not self.client.offline,
        )

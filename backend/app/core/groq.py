"""GroqCloud structured model adapter with an explicitly injected transport.

G8-B1 supplies no network sender. Tests inject fake HTTP replies. The application
factory permits only mock/offline modes; environment changes cannot activate live
workflow execution. An approved sender must honor timeout and zero-retry arguments.
"""

import json
import math
import re
import time
from dataclasses import dataclass, field

from pydantic import BaseModel

from app.core.budget import BudgetDenied, CallBudget
from app.core.provider_diagnostics import sanitize_diagnostics
from app.core.structured import strict_schema, validate_structure

MODELS = frozenset({"openai/gpt-oss-120b", "openai/gpt-oss-20b"})
REASONING_EFFORTS = frozenset({"high", "low"})
CATEGORIES = frozenset(
    {
        "invalid_envelope",
        "invalid_request",
        "authentication",
        "permission",
        "model_unavailable",
        "request_size",
        "schema_rejected",
        "rate_limit",
        "provider_failure",
        "invalid_usage",
        "usage_limit",
        "invalid_choices",
        "incomplete_output",
        "unexpected_message",
        "missing_content",
        "output_size",
        "invalid_structured_output",
        "transport_failure",
    }
)


class ProviderError(RuntimeError):
    """Only a static category crosses this boundary; provider bodies stay private."""

    def __init__(self, category):
        self.category = category if category in CATEGORIES else "provider_failure"
        super().__init__("Groq request failed: " + self.category)


@dataclass(frozen=True)
class GroqReply:
    status_code: int
    data: dict | None = field(default=None, repr=False)
    headers: dict = field(default_factory=dict, repr=False)
    diagnostics: dict = field(default_factory=dict, repr=False)


def rate_headers(headers):
    """Whitelist numeric rate metadata; never retain arbitrary response headers."""
    result = {}
    for name, value in headers.items():
        name = str(name).lower()
        if name in {
            "retry-after",
            "x-ratelimit-limit-requests",
            "x-ratelimit-limit-tokens",
            "x-ratelimit-remaining-requests",
            "x-ratelimit-remaining-tokens",
            "x-ratelimit-reset-requests",
            "x-ratelimit-reset-tokens",
        }:
            if isinstance(value, str) and re.fullmatch(r"[0-9.smh]{1,32}", value):
                result[name] = value
    return result


def request_body(
    prompt: str, schema: type[BaseModel], settings, *, reasoning_effort="high"
) -> dict:
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("A nonempty prompt is required")
    if settings.llm_provider != "groq" or settings.llm_model not in MODELS:
        raise ValueError("Unsupported Groq provider or model")
    if not isinstance(reasoning_effort, str) or reasoning_effort not in REASONING_EFFORTS:
        raise ValueError("Unsupported configured reasoning effort")
    shape = strict_schema(schema)
    return dict(
        model=settings.llm_model,
        messages=[{"role": "user", "content": prompt}],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": schema.__name__,
                "strict": True,
                "schema": shape,
            },
        },
        max_completion_tokens=settings.llm_max_output_tokens,
        reasoning_effort=reasoning_effort,
        stream=False,
    )


def _json_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON property")
        result[key] = value
    return result


class GroqClient:
    """Implements ModelClient. One shared client/budget per isolated workflow run."""

    def __init__(
        self, settings, *, transport=None, offline=False, budget=None, reasoning_effort="high"
    ):
        if type(offline) is not bool:
            raise ValueError("Offline mode must be a boolean")
        if not isinstance(reasoning_effort, str) or reasoning_effort not in REASONING_EFFORTS:
            raise ValueError("Unsupported configured reasoning effort")
        self.reasoning_effort = reasoning_effort
        self.settings = settings
        self.transport = transport
        self.offline = offline
        self.budget = budget or CallBudget(settings, offline=offline)
        if self.budget.settings != settings or self.budget.offline != offline:
            raise ValueError("Shared budget configuration differs")
        self.lock = self.budget.request_lock
        self.records = []
        self.blocked = False

    def complete(self, *, prompt, response_schema):
        if not self.lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent Groq requests are forbidden")
        try:
            if self.transport is None:
                raise BudgetDenied("No approved Groq transport is installed")
            if self.blocked:
                raise BudgetDenied("Groq client blocked after provider or rate-limit failure")
            body = request_body(
                prompt, response_schema, self.settings, reasoning_effort=self.reasoning_effort
            )
            # Envelope bytes + framing reserve are an allocation bound, not an
            # actual provider token count. Never truncate source windows silently.
            input_bound = len(json.dumps(body, ensure_ascii=True).encode()) + 512
            if input_bound > self.settings.llm_max_input_tokens:
                raise BudgetDenied("Groq input allocation exceeded")
            self.budget.reserve(input_bound + self.settings.llm_max_output_tokens)
            record = dict(
                provider="groq",
                model=self.settings.llm_model,
                execution_mode="offline_fake" if self.offline else "hosted",
                request_number=self.budget.calls,
                input_reserved=input_bound,
                output_limit=self.settings.llm_max_output_tokens,
                token_usage=None,
                status_code=None,
                error_category=None,
                rate_limits={},
                latency_ms=0,
            )
            started = time.monotonic()
            try:
                # Offline mode never hands a locally configured real credential to a fake.
                key = None if self.offline else self.settings.groq_api_key
                reply = self.transport(
                    body,
                    url=self.settings.groq_api_base + "/chat/completions",
                    api_key=key,
                    timeout=self.settings.llm_timeout_seconds,
                    retries=0,
                )
                if not isinstance(reply, GroqReply) or type(reply.status_code) is not int:
                    raise ProviderError("invalid_envelope")
                record["status_code"] = reply.status_code
                record["rate_limits"] = rate_headers(reply.headers)
                if reply.status_code != 200:
                    record["provider_diagnostics"] = sanitize_diagnostics(reply.diagnostics)
                    self.blocked = True
                    category = {
                        400: "invalid_request",
                        401: "authentication",
                        403: "permission",
                        404: "model_unavailable",
                        413: "request_size",
                        422: "schema_rejected",
                        429: "rate_limit",
                    }.get(reply.status_code, "provider_failure")
                    raise ProviderError(category)
                if time.monotonic() - started > self.settings.llm_timeout_seconds:
                    raise TimeoutError()
                self.blocked = any(
                    record["rate_limits"].get(k) == "0"
                    for k in ("x-ratelimit-remaining-requests", "x-ratelimit-remaining-tokens")
                )
                data = reply.data
                if (
                    not isinstance(data, dict)
                    or data.get("object") != "chat.completion"
                    or data.get("model") != self.settings.llm_model
                ):
                    raise ProviderError("invalid_envelope")
                usage = data.get("usage")
                if not isinstance(usage, dict) or any(
                    type(usage.get(k)) is not int or usage[k] < 0
                    for k in ("prompt_tokens", "completion_tokens", "total_tokens")
                ):
                    raise ProviderError("invalid_usage")
                record["token_usage"] = {
                    k: usage[k] for k in ("prompt_tokens", "completion_tokens", "total_tokens")
                }
                if (
                    usage["total_tokens"] != usage["prompt_tokens"] + usage["completion_tokens"]
                    or usage["prompt_tokens"] > input_bound
                    or usage["completion_tokens"] > self.settings.llm_max_output_tokens
                ):
                    raise ProviderError("usage_limit")
                choices = data.get("choices")
                if not isinstance(choices, list) or len(choices) != 1:
                    raise ProviderError("invalid_choices")
                choice = choices[0]
                if not isinstance(choice, dict) or choice.get("finish_reason") != "stop":
                    raise ProviderError("incomplete_output")
                message = choice.get("message")
                if (
                    not isinstance(message, dict)
                    or message.get("role") != "assistant"
                    or message.get("tool_calls")
                    or message.get("function_call")
                    or message.get("refusal")
                ):
                    raise ProviderError("unexpected_message")
                content = message.get("content")
                if not isinstance(content, str) or not content.strip():
                    raise ProviderError("missing_content")
                if len(content.encode()) > 100000:
                    raise ProviderError("output_size")
                try:
                    decoded = json.loads(
                        content,
                        object_pairs_hook=_json_pairs,
                        parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
                    )
                    validate_structure(decoded, body["response_format"]["json_schema"]["schema"])
                    parsed = response_schema.model_validate_json(content)
                except Exception:
                    raise ProviderError("invalid_structured_output") from None
                return parsed
            except TimeoutError:
                record["error_category"] = "timeout"
                self.blocked = True
                raise TimeoutError("Groq request timed out") from None
            except ProviderError as exc:
                record["error_category"] = exc.category
                self.blocked = True
                raise
            except Exception:
                record["error_category"] = "transport_failure"
                self.blocked = True
                raise ProviderError("transport_failure") from None
            finally:
                elapsed = (time.monotonic() - started) * 1000
                record["latency_ms"] = round(elapsed, 3) if math.isfinite(elapsed) else 0
                self.records.append(record)
        finally:
            self.lock.release()

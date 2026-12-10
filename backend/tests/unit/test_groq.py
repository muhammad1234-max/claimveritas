"""Offline Groq protocol, safeguards and real LangGraph/G4 synthetic-source checks."""

import json
from typing import Any

import pytest
from pydantic import BaseModel, ConfigDict, Field, RootModel, ValidationError

from app.core.budget import BudgetDenied, CallBudget
from app.core.config import Settings
from app.core.groq import GroqClient, GroqReply, ProviderError
from app.core.providers import build_model
from app.core.structured import strict_schema
from app.workflow.graph import run_workflow
from app.workflow.runner import run_isolated
from app.workflow.schemas import Assessment, Decomposition, Limits, Reformulation, Selection
from tests.groq_support import (
    FakeGroqTransport,
    blocked_groq_factory,
    groq_settings,
    reply,
)
from tests.workflow_support import (
    CLAIM,
    SID,
    SyntheticTools,
    assessment,
    decomposition,
    selection,
)


@pytest.mark.parametrize("model", ["openai/gpt-oss-120b", "openai/gpt-oss-20b"])
@pytest.mark.parametrize(
    "schema,payload",
    [
        (Decomposition, decomposition(CLAIM)),
        (Reformulation, {"query": "documentation"}),
        (Assessment, assessment()),
        (Selection, selection()),
    ],
)
def test_requested_models_structured_contracts_and_telemetry(model, schema, payload):
    transport = FakeGroqTransport([reply(payload, model)])
    client = build_model(groq_settings(model), mode="groq-offline", transport=transport)
    assert (
        client.complete(prompt="Synthetic prompt", response_schema=schema).model_dump() == payload
    )
    body, options = transport.requests[0]
    assert body["model"] == model
    assert body["response_format"]["json_schema"]["strict"] is True
    assert body["max_completion_tokens"] == 1024
    assert not set(body) & {"tools", "tool_choice", "store", "input", "text", "logprobs"}
    assert options == dict(
        url="https://api.groq.com/openai/v1/chat/completions", api_key=None, timeout=30, retries=0
    )
    record = client.records[0]
    assert record["model"] == model and record["execution_mode"] == "offline_fake"
    assert record["token_usage"]["total_tokens"] == 140
    assert record["latency_ms"] >= 0 and record["error_category"] is None
    assert "fake-groq-unit-key" not in json.dumps(client.records)


def test_preferred_configuration_and_ignored_secret_values(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "private-fixture-value")
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("LLM_MODEL", "openai/gpt-oss-20b")
    s = Settings(_env_file=None)
    assert s.llm_model == "openai/gpt-oss-20b"
    assert s.provider_key().get_secret_value() == "private-fixture-value"
    assert "private-fixture-value" not in repr(s)
    assert s.live_llm_enabled is False and s.llm_max_calls == 0


def test_disabled_empty_groq_key_no_openai_key_fallback_and_no_sender():
    for s in (groq_settings(), groq_settings(live_llm_enabled=True, groq_api_key="")):
        transport = FakeGroqTransport([])
        client = GroqClient(s, transport=transport)
        with pytest.raises(BudgetDenied):
            client.complete(prompt="test", response_schema=Reformulation)
        assert not transport.requests
    with pytest.raises(BudgetDenied, match="transport"):
        GroqClient(groq_settings(), offline=True).complete(
            prompt="t", response_schema=Reformulation
        )


@pytest.mark.parametrize(
    "overrides",
    [
        dict(llm_provider="xai"),
        dict(llm_provider="openai"),
        dict(llm_model="unlisted"),
        dict(llm_max_input_tokens=1),
        dict(llm_max_calls=0),
        dict(llm_max_total_tokens=1),
        dict(llm_max_tokens_per_call=1),
    ],
)
def test_preflight_denials_never_call_transport(overrides):
    transport = FakeGroqTransport([])
    client = GroqClient(groq_settings(**overrides), transport=transport, offline=True)
    with pytest.raises((BudgetDenied, ValueError)):
        client.complete(prompt="test", response_schema=Reformulation)
    assert not transport.requests


@pytest.mark.parametrize(
    "settings",
    [
        dict(groq_api_base="https://attacker.invalid"),
        dict(llm_timeout_seconds=31),
        dict(llm_max_retries=1),
        dict(llm_max_output_tokens=9000),
        dict(llm_max_calls=27),
    ],
)
def test_invalid_endpoints_and_limits(settings):
    with pytest.raises(ValidationError):
        groq_settings(**settings)


def test_shared_budget_and_concurrency_bound():
    s = groq_settings(llm_max_calls=1)
    budget = CallBudget(s, offline=True)
    a = GroqClient(
        s, transport=FakeGroqTransport([reply({"query": "safe"})]), offline=True, budget=budget
    )
    b = GroqClient(s, transport=FakeGroqTransport([]), offline=True, budget=budget)
    assert a.lock is b.lock
    a.complete(prompt="test", response_schema=Reformulation)
    with pytest.raises(BudgetDenied):
        b.complete(prompt="test", response_schema=Reformulation)
    a.lock.acquire()
    try:
        with pytest.raises(BudgetDenied, match="Concurrent"):
            a.complete(prompt="test", response_schema=Reformulation)
    finally:
        a.lock.release()


@pytest.mark.parametrize(
    "status,category",
    [
        (400, "invalid_request"),
        (401, "authentication"),
        (403, "permission"),
        (404, "model_unavailable"),
        (413, "request_size"),
        (422, "schema_rejected"),
        (429, "rate_limit"),
        (500, "provider_failure"),
        (503, "provider_failure"),
    ],
)
def test_http_errors_headers_no_retry_or_fallback(status, category):
    transport = FakeGroqTransport(
        [
            GroqReply(
                status,
                {"error": "secret provider body"},
                {
                    "Retry-After": "2",
                    "x-ratelimit-remaining-tokens": "0",
                    "Authorization": "private",
                    "x-ratelimit-reset-tokens": "7.66s",
                },
            )
        ]
    )
    client = GroqClient(groq_settings(), transport=transport, offline=True)
    with pytest.raises(ProviderError, match=category):
        client.complete(prompt="test", response_schema=Reformulation)
    with pytest.raises(BudgetDenied):
        client.complete(prompt="test", response_schema=Reformulation)
    assert len(transport.requests) == 1 and client.budget.calls == 1
    record = client.records[0]
    assert record["error_category"] == category
    assert record["rate_limits"]["retry-after"] == "2"
    assert "secret" not in json.dumps(record) and "private" not in json.dumps(record)


@pytest.mark.parametrize(
    "kind",
    [
        "missing",
        "empty",
        "json",
        "duplicate",
        "nan",
        "extra",
        "wrong_type",
        "truncated",
        "refusal",
        "tools",
        "identity",
        "choices",
        "usage",
        "usage_cap",
    ],
)
def test_bad_responses_cannot_bypass_validation(kind):
    response = reply({"query": "safe"}).data
    message = response["choices"][0]["message"]
    if kind in {"missing", "empty", "json", "duplicate", "nan", "extra", "wrong_type"}:
        message["content"] = {
            "missing": None,
            "empty": "",
            "json": "```json {} ```",
            "duplicate": '{"query":"x","query":"y"}',
            "nan": '{"query":NaN}',
            "extra": '{"query":"safe","execute":"drop database"}',
            "wrong_type": '{"query":123}',
        }[kind]
    elif kind == "truncated":
        response["choices"][0]["finish_reason"] = "length"
    elif kind == "refusal":
        message["refusal"] = "private provider text"
    elif kind == "tools":
        message["tool_calls"] = [{"function": "run_sql"}]
    elif kind == "identity":
        response["model"] = "unrequested model"
    elif kind == "choices":
        response["choices"] = []
    elif kind == "usage":
        response["usage"] = None
    else:
        response["usage"] = dict(prompt_tokens=100, completion_tokens=1025, total_tokens=1125)
    client = GroqClient(
        groq_settings(), transport=FakeGroqTransport([GroqReply(200, response)]), offline=True
    )
    with pytest.raises(ProviderError):
        client.complete(prompt="test", response_schema=Reformulation)
    assert client.budget.calls == 1 and client.records[0]["error_category"]


def test_timeout_and_transport_failure_are_sanitized():
    for failure in (
        TimeoutError("private error"),
        RuntimeError("private error"),
        ProviderError("private error"),
    ):

        def fail(*a, failure=failure, **k):
            raise failure

        client = GroqClient(groq_settings(), transport=fail, offline=True)
        with pytest.raises((TimeoutError, ProviderError)) as exc:
            client.complete(prompt="test", response_schema=Reformulation)
        assert "private" not in str(exc.value)
        assert client.records[0]["token_usage"] is None


def test_strict_schema_required_nested_and_property_names_preserved():
    class Child(BaseModel):
        model_config = ConfigDict(extra="forbid")
        title: str = "default"
        pattern: int = Field(ge=0)

    class Response(BaseModel):
        model_config = ConfigDict(extra="forbid")
        child: Child

    schema = strict_schema(Response)
    child = schema["$defs"]["Child"]
    assert set(child["required"]) == {"title", "pattern"}
    assert child["additionalProperties"] is False
    assert "minimum" not in child["properties"]["pattern"]
    for bad in (RootModel[str], Any, dict):
        with pytest.raises(ValueError):
            strict_schema(bad)

    class OpenMap(BaseModel):
        value: dict[str, str]

    with pytest.raises(ValueError):
        strict_schema(OpenMap)

    # A missing defaulted property must still fail the *requested* strict schema.
    for payload in ({"child": {"pattern": 1}}, {"child": {"pattern": 1, "title": "x", "extra": 2}}):
        client = GroqClient(
            groq_settings(), transport=FakeGroqTransport([reply(payload)]), offline=True
        )
        with pytest.raises(ProviderError, match="invalid_structured_output"):
            client.complete(prompt="synthetic", response_schema=Response)


def test_factory_never_enables_live_or_silently_uses_openai():
    assert build_model(groq_settings()).__class__.__name__ == "OfflineWorkflowModel"
    for values in ({"mode": "live"}, {"mode": "groq-offline"}):
        with pytest.raises(BudgetDenied):
            build_model(groq_settings(), **values)
    with pytest.raises(BudgetDenied):
        build_model(groq_settings(live_llm_enabled=True))


@pytest.mark.parametrize("reject", ["verify", "serialize", "source"])
def test_graph_keeps_g4_boundary_when_model_uses_groq_protocol(reject):
    tools = SyntheticTools()
    if reject == "verify":
        tools.reject = True
    elif reject == "serialize":
        tools.stale = True
    responses = [
        decomposition(CLAIM),
        selection("wrong" if reject == "source" else SID),
        assessment(),
    ]
    transport = FakeGroqTransport([reply(p) for p in responses])
    output = run_workflow(
        CLAIM, GroqClient(groq_settings(), transport=transport, offline=True), tools
    )
    assert output["atomic_results"][0]["evidence"] == []
    assert output["atomic_results"][0]["needs_review"]


def test_blocked_fake_transport_cannot_escape_isolated_graph_deadline():
    output = run_isolated(CLAIM, blocked_groq_factory, limits=Limits(timeout_seconds=10))
    assert output["status"] == "failed"
    assert output["atomic_results"][0]["evidence"] == []

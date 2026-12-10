"""Low-effort Groq through actual HTTPS bytes/parser and unmodified G5/G4 routing."""

import json

import pytest
from pydantic import BaseModel

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq import ProviderError
from app.core.groq_fake_https import FakeHTTPSReply, OfflineGroqHTTPS
from app.core.structured import strict_schema
from app.workflow.graph import run_workflow
from app.workflow.groq_preparation import (
    CONTRACTS,
    MAX_INPUT,
    PreparedGroqModel,
    provider_prompt,
    validate_audit,
    workflow_limits,
)
from app.workflow.schemas import Assessment, Decomposition, Reformulation, Selection
from tests.groq_https_support import HTTPSScenario
from tests.workflow_support import CLAIM, SyntheticTools, assessment, decomposition, selection


def check_schema(node, root=None):
    root = node if root is None else root
    assert set(node) <= {
        "type",
        "properties",
        "required",
        "additionalProperties",
        "items",
        "$ref",
        "$defs",
        "enum",
        "anyOf",
    }
    if "$ref" in node:
        assert node["$ref"].startswith("#/$defs/")
        assert node["$ref"][8:] in root["$defs"]
    if node.get("type") == "object":
        assert node["additionalProperties"] is False
        assert set(node["required"]) == set(node["properties"])
    for child in (*node.get("properties", {}).values(), *node.get("$defs", {}).values()):
        check_schema(child, root)
    if "items" in node:
        check_schema(node["items"], root)
    for child in node.get("anyOf", []):
        check_schema(child, root)


@pytest.mark.parametrize(
    "schema,payload",
    [
        (Decomposition, decomposition(CLAIM)),
        (Selection, selection()),
        (Assessment, assessment()),
        (Reformulation, {"query": "documentation"}),
    ],
)
def test_all_four_original_contracts_through_https(schema, payload):
    server = HTTPSScenario(responses=[payload])
    model = PreparedGroqModel(server)
    result = model.complete(prompt="Synthetic task", response_schema=schema)
    assert result.model_dump() == payload
    check_schema(strict_schema(schema))
    record = model.audit()["provider_calls"][0]
    assert record["operation"] == schema.__name__ and record["status_code"] == 200
    assert (
        record["execution_mode"] == "offline_fake" and record["token_usage"]["total_tokens"] == 140
    )
    assert record["output_limit"] == 1024 and len(server.requests) == 1


@pytest.mark.parametrize("schema", CONTRACTS)
@pytest.mark.parametrize("payload", [{}, {"unrecognized": "fixture-secret"}, []])
def test_missing_malformed_and_extra_fields_are_rejected(schema, payload):
    model = PreparedGroqModel(HTTPSScenario(responses=[payload]))
    with pytest.raises(ProviderError, match="invalid_structured_output"):
        model.complete(prompt="Synthetic task", response_schema=schema)
    assert model.audit()["provider_calls"][0]["error_category"] == "invalid_structured_output"
    assert "fixture-secret" not in json.dumps(model.audit())


def test_unsupported_contract_or_schema_cannot_dispatch(monkeypatch):
    class Unapproved(BaseModel):
        value: str

    server = HTTPSScenario()
    model = PreparedGroqModel(server)
    with pytest.raises(ValueError):
        model.complete(prompt="Synthetic task", response_schema=Unapproved)
    monkeypatch.setattr(
        Decomposition,
        "model_json_schema",
        lambda: {
            "type": "object",
            "properties": {"x": {"allOf": []}},
        },
    )
    with pytest.raises(ValueError):
        model.complete(prompt="Synthetic task", response_schema=Decomposition)
    assert server.requests == []


@pytest.mark.parametrize(
    "scenario,verdict,retries",
    [
        ("supported", "SUPPORTED", 0),
        ("contradicted", "CONTRADICTED", 0),
        ("review", "NEEDS_REVIEW", 0),
        ("insufficient", "INSUFFICIENT_EVIDENCE", 1),
        ("retry_success", "SUPPORTED", 1),
    ],
)
def test_real_graph_routes_fake_https_assessments(scenario, verdict, retries):
    server = HTTPSScenario(scenario)
    model = PreparedGroqModel(server)
    tools = SyntheticTools()
    output = run_workflow(CLAIM, model, tools, limits=workflow_limits())
    result = output["atomic_results"][0]
    assert output["status"] == "completed" and output["assessment_mode"] == "mock"
    assert result["machine_verdict"] == verdict and result["retry_count"] == retries
    assert len(server.requests) <= 6 and len(result["queries"]) <= 2
    assert output["provider_audit"] == model.audit()
    for evidence in result["evidence"]:
        assert tools.serialize(evidence["citation"]) == evidence["citation"]


def test_all_six_calls_and_one_reformulation_remain_bounded():
    server = HTTPSScenario(
        responses=[
            decomposition(CLAIM),
            selection(),
            assessment("insufficient"),
            {"query": "assessment requirements"},
            selection(),
            assessment("insufficient"),
        ]
    )
    output = run_workflow(
        CLAIM, PreparedGroqModel(server), SyntheticTools(), limits=workflow_limits()
    )
    assert output["atomic_results"][0]["machine_verdict"] == "INSUFFICIENT_EVIDENCE"
    assert output["atomic_results"][0]["retry_count"] == 1
    assert [r["operation"] for r in server.requests] == [
        "Decomposition",
        "Selection",
        "Assessment",
        "Reformulation",
        "Selection",
        "Assessment",
    ]
    assert len(output["provider_audit"]["provider_calls"]) == 6


@pytest.mark.parametrize("status", [400, 401, 403, 429, 500])
def test_provider_failures_route_to_review_without_retry_or_leaks(status):
    server = HTTPSScenario(fail_operation="Assessment", status=status)
    output = run_workflow(
        CLAIM, PreparedGroqModel(server), SyntheticTools(), limits=workflow_limits()
    )
    assert output["atomic_results"][0]["machine_verdict"] == "NEEDS_REVIEW"
    assert len(server.requests) == 3
    assert output["provider_audit"]["provider_calls"][-1]["status_code"] == status
    assert "fixture-secret" not in json.dumps(output)


def test_g4_rejection_and_invalid_assessment_ids_cannot_bypass_proofs():
    tools = SyntheticTools()
    tools.reject = True
    output = run_workflow(
        CLAIM, PreparedGroqModel(HTTPSScenario()), tools, limits=workflow_limits()
    )
    assert output["atomic_results"][0]["machine_verdict"] == "NEEDS_REVIEW"
    assert not output["atomic_results"][0]["evidence"]
    bad = assessment()
    bad["judgments"][0]["evidence_id"] = "invented"
    output = run_workflow(
        CLAIM,
        PreparedGroqModel(
            HTTPSScenario(
                responses=[
                    decomposition(CLAIM),
                    selection(),
                    bad,
                ]
            )
        ),
        SyntheticTools(),
        limits=workflow_limits(),
    )
    assert output["atomic_results"][0]["machine_verdict"] == "NEEDS_REVIEW"
    assert "invalid_assessment_citations" in output["atomic_results"][0]["errors"]


def test_budget_missing_usage_and_disabled_real_credential_paths():
    server = HTTPSScenario()
    model = PreparedGroqModel(
        server,
        settings=Settings(
            _env_file=None,
            llm_provider="groq",
            llm_model="openai/gpt-oss-120b",
            groq_api_key="private-fixture-value",
            llm_api_key="private-other-key",
        ),
    )
    assert not model.settings.groq_api_key.get_secret_value()
    assert not model.settings.llm_api_key.get_secret_value()
    with pytest.raises(BudgetDenied):
        model.complete(prompt="x" * MAX_INPUT, response_schema=Reformulation)
    assert not server.requests
    for overrides in (
        {"live_llm_enabled": True},
        {"llm_provider": "openai"},
        {"llm_model": "openai/gpt-oss-20b"},
    ):
        with pytest.raises(BudgetDenied):
            PreparedGroqModel(server, settings=Settings(_env_file=None, **overrides))
    with pytest.raises(BudgetDenied):
        OfflineGroqHTTPS(server)({}, api_key="private-fixture-value")
    bad_usage = FakeHTTPSReply(
        200,
        json.dumps(
            {
                "object": "chat.completion",
                "model": "openai/gpt-oss-120b",
                "choices": [],
            }
        ).encode(),
    )
    model = PreparedGroqModel(HTTPSScenario(responses=[bad_usage]))
    with pytest.raises(ProviderError, match="invalid_usage"):
        model.complete(prompt="Synthetic task", response_schema=Decomposition)
    assert model.audit()["provider_calls"][0]["error_category"] == "invalid_usage"


def test_graph_and_client_limits_apply_independently():
    server = HTTPSScenario()
    model = PreparedGroqModel(server)
    limits = workflow_limits().model_copy(update={"max_model_calls": 1})
    output = run_workflow(CLAIM, model, SyntheticTools(), limits=limits)
    assert output["status"] == "failed" and len(server.requests) == 1
    assert output["errors"] == ["model_call_budget"]
    for _ in range(5):
        model.complete(prompt=json.dumps({"input": CLAIM}), response_schema=Decomposition)
    with pytest.raises(BudgetDenied):
        model.complete(prompt="Synthetic task", response_schema=Decomposition)
    assert len(model.audit()["provider_calls"]) == 6


def test_audit_rejects_extra_provider_text():
    model = PreparedGroqModel(HTTPSScenario())
    model.complete(prompt=json.dumps({"input": CLAIM}), response_schema=Decomposition)
    audit = model.audit()
    audit["provider_calls"][0]["message"] = "private prompt echo"
    with pytest.raises(ValueError):
        validate_audit(audit)


def test_provider_context_compaction_preserves_all_source_and_citation_text():
    windows = [
        {
            "section_id": "known",
            "start": 3,
            "end": 20,
            "text": "Full original source: α\nβ",
            "section_length": 100,
            "origin": "reference_hop",
            "path": [{"large": "metadata"}],
        }
    ]
    payload = {"claim": CLAIM, "windows": windows}
    prompt = "ClaimVeritas structured task.\n" + json.dumps(payload, ensure_ascii=False)
    compact = json.loads(provider_prompt(prompt, Selection).rsplit("\n", 1)[-1])
    assert compact["windows"] == [{k: v for k, v in windows[0].items() if k != "path"}]
    assert windows[0]["path"]  # original graph input untouched
    citation = {
        "quote": "An exception applies: α\nβ",
        "start": 2,
        "end": 29,
        "source_url": "https://example.invalid",
        "document_version": "frozen",
    }
    evidence = [
        {
            "evidence_id": "e1",
            "citation": citation,
            "retrieval": {
                "origin": "reference_hop",
                "hop_depth": 2,
                "path": [1],
                "scores": {"semantic": 0.5},
            },
        }
    ]
    prompt = "ClaimVeritas structured task.\n" + json.dumps({"evidence": evidence})
    compact = json.loads(provider_prompt(prompt, Assessment).rsplit("\n", 1)[-1])
    assert compact["evidence"][0]["citation"] == citation
    assert compact["evidence"][0]["retrieval"] == {"origin": "reference_hop", "hop_depth": 2}
    assert evidence[0]["retrieval"]["path"] == [1]

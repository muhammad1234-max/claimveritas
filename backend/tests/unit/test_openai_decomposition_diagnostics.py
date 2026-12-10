"""Fake HTTPS reproductions, not a reconstruction of the discarded live output."""

import json

import pytest
from pydantic import BaseModel

import app.workflow.openai_workflow_trial as scoped
from app.core import openai_workflow_trial as admission
from app.core.groq_tokens import GroqTokenCounter
from app.core.model import MockModelClient
from app.core.model_diagnostics import ModelDiagnostics, ModelOutputFailure
from app.core.openai_offline import FakeOpenAIHTTPS, OpenAICall, validated_output
from app.workflow.groq_cli_model import VirtualClock
from app.workflow.groq_preparation import FUTURE_CLAIM
from app.workflow.nodes import Nodes
from app.workflow.schemas import Decomposition, Limits, State
from tests.g2_support import ROOT
from tests.workflow_support import SyntheticTools

PRIVATE = "PRIVATE-REJECTED-OUTPUT-DO-NOT-SAVE"


def decomposition(two=False):
    if two:
        split = FUTURE_CLAIM.index("and shall")
        left, right = FUTURE_CLAIM[:split].rstrip(), FUTURE_CLAIM[split:]
        spans = [(left, 0, len(left)), (right, split, len(FUTURE_CLAIM))]
    else:
        spans = [(FUTURE_CLAIM, 0, len(FUTURE_CLAIM))]
    return {
        "claims": [dict(text=t, start=a, end=b) for t, a, b in spans],
        "ambiguous": False,
    }


def envelope(value):
    return {
        "status": "completed",
        "model": "gpt-6.1-sol",
        "service_tier": "default",
        "usage": {"input_tokens": 191, "output_tokens": 393, "total_tokens": 584},
        "output": [
            {
                "type": "message",
                "role": "assistant",
                "content": [{"type": "output_text", "text": json.dumps(value)}],
            }
        ],
    }


def reply(fault):
    def respond(body):
        value = decomposition(two=fault == "two")
        if fault == "ambiguous":
            value["ambiguous"] = True
        if fault == "pydantic":
            value["claims"][0]["end"] = 0
        if fault == "empty_claims":
            value["claims"] = []
        if fault == "schema":
            value["unexpected"] = PRIVATE
        if fault == "missing_field":
            del value["ambiguous"]
        if fault == "offset":
            value["claims"][0]["end"] -= 1
        if fault == "invented_text":
            value["claims"][0]["text"] = PRIVATE
        if fault == "coverage":
            value["claims"][0].update(text=FUTURE_CLAIM[:10], end=10)
        data = envelope(value)
        if fault in {"incomplete", "failed", "unknown_status"}:
            data["status"] = PRIVATE if fault == "unknown_status" else fault
        if fault == "refusal":
            data["output"][0]["content"] = [{"type": "refusal", "refusal": PRIVATE}]
        if fault == "missing_output":
            del data["output"]
        if fault == "json":
            data["output"][0]["content"][0]["text"] = PRIVATE
        if fault == "missing_text":
            del data["output"][0]["content"][0]["text"]
        if fault == "model":
            data["model"] = PRIVATE
        if fault == "tier":
            data["service_tier"] = PRIVATE
        if fault == "envelope":
            data["output"] = PRIVATE
        if fault == "usage":
            del data["usage"]
        if fault == "timeout":
            raise TimeoutError(PRIVATE)
        if fault == "transport":
            raise RuntimeError(PRIVATE)
        if fault == "rate":
            return 429, {"error": {"message": PRIVATE}}
        return 200, data

    return respond


@pytest.fixture
def allocation(tmp_path):
    directory = tmp_path / admission.ALLOCATION
    manifest = admission.prepare(ROOT, directory, mode="offline_fake")
    admission.consume(ROOT, directory)
    return directory, manifest


def nodes_for(allocation, fault):
    directory, manifest = allocation
    fake = FakeOpenAIHTTPS(reply(fault), timeout_limit=45)
    client = scoped.WorkflowClient(
        ROOT,
        directory,
        manifest,
        counter=GroqTokenCounter(ROOT / ".cache/groq/o200k_base.tiktoken"),
        fake=fake,
        clock=VirtualClock(),
    )
    return Nodes(scoped.WorkflowModel(client, {}), SyntheticTools(), Limits()), client, fake


@pytest.mark.model
def test_one_atomic_claim_passes_normal_graph_transition(allocation):
    nodes, client, fake = nodes_for(allocation, "valid")
    result = nodes.execute("decompose", State(input_text=FUTURE_CLAIM))
    assert result["phase"] == "retrieve" and not result["errors"]
    diagnostic = client.calls[0].diagnostics
    assert diagnostic.stage == "complete" and diagnostic.failure_category is None
    assert diagnostic.provider_completion_status == "completed"
    assert diagnostic.schema_accepted and diagnostic.pydantic_accepted
    assert diagnostic.offsets_verified and diagnostic.atomic_claim_count == 1
    assert diagnostic.ambiguous is False and diagnostic.profile_violation is None
    assert len(fake.wires) == 1
    # Production prompt remains the normal G5 prompt, with no single-claim instruction.
    prompt = json.loads(fake.wires[0])["input"]
    assert "Split into 1-5 atomic claims" in prompt
    assert "Copy this single claim" not in prompt


def test_two_atomic_claims_are_valid_for_normal_g5():
    parsed = Decomposition.model_validate(decomposition(two=True))
    model = MockModelClient([parsed.model_dump()])
    nodes = Nodes(model, SyntheticTools(), Limits())
    result = nodes.execute("decompose", State(input_text=FUTURE_CLAIM))
    assert result["phase"] == "retrieve" and len(result["claims"]) == 2
    assert not result["errors"]


@pytest.mark.model
@pytest.mark.parametrize(
    "fault,category,stage",
    [
        ("two", "trial_multiple_atomic_claims", "trial_profile"),
        ("ambiguous", "trial_ambiguous_decomposition", "trial_profile"),
        ("pydantic", "structured_pydantic_invalid", "pydantic"),
        ("empty_claims", "structured_pydantic_invalid", "pydantic"),
        ("schema", "structured_schema_invalid", "schema"),
        ("missing_field", "structured_schema_invalid", "schema"),
        ("offset", "decomposition_offsets_invalid", "offsets"),
        ("invented_text", "decomposition_offsets_invalid", "offsets"),
        ("coverage", "decomposition_coverage_invalid", "offsets"),
        ("incomplete", "provider_response_incomplete", "envelope"),
        ("failed", "provider_response_failed", "envelope"),
        ("unknown_status", "provider_envelope_invalid", "envelope"),
        ("refusal", "provider_refusal", "envelope"),
        ("missing_output", "structured_output_missing", "envelope"),
        ("json", "structured_output_invalid_json", "json"),
        ("missing_text", "structured_output_missing", "json"),
        ("model", "provider_model_mismatch", "envelope"),
        ("tier", "provider_tier_mismatch", "envelope"),
        ("envelope", "provider_envelope_invalid", "envelope"),
        ("usage", "provider_usage_invalid", "usage"),
        ("timeout", "provider_timeout", "transport"),
        ("transport", "provider_transport_failure", "transport"),
        ("rate", "provider_http_failure", "transport"),
    ],
)
def test_precise_failures_stop_with_no_rejected_content(allocation, fault, category, stage):
    nodes, client, fake = nodes_for(allocation, fault)
    result = nodes.execute("decompose", State(input_text=FUTURE_CLAIM))
    assert result["status"] == "failed" and result["errors"] == [category]
    assert result["results"][0]["machine_verdict"] == "NEEDS_REVIEW"
    assert not result["results"][0]["evidence"] and result["tool_calls"] == 0
    diagnostic = client.calls[0].diagnostics
    assert diagnostic.failure_category == category and diagnostic.stage == stage
    assert any(e["code"] == category for e in result["trace"])
    if fault in {"two", "ambiguous"}:
        assert diagnostic.schema_accepted and diagnostic.pydantic_accepted
        assert diagnostic.offsets_verified
        assert diagnostic.atomic_claim_count == (2 if fault == "two" else 1)
        assert diagnostic.ambiguous == (fault == "ambiguous")
        assert diagnostic.profile_violation == (
            "multiple_atomic_claims" if fault == "two" else "ambiguous_decomposition"
        )
        assert client.calls[0].http_status == 200 and client.calls[0].usage is not None
    if stage == "offsets":
        assert diagnostic.offsets_verified is False and diagnostic.pydantic_accepted
        assert diagnostic.profile_violation is None
    if stage == "pydantic":
        assert diagnostic.schema_accepted and diagnostic.pydantic_accepted is False
    if fault == "unknown_status":
        assert diagnostic.provider_completion_status == "unknown"
    directory = allocation[0]
    outcome = (directory / "request-01-outcome.json").read_text()
    assert PRIVATE not in outcome and FUTURE_CLAIM not in outcome
    assert PRIVATE not in json.dumps(result)
    assert json.loads(outcome)["diagnostics"] == diagnostic.model_dump(mode="json")
    assert (directory / "stopped.json").exists()
    with pytest.raises(ModelOutputFailure):
        client.complete(prompt="Do not dispatch", response_schema=Decomposition)
    assert len(fake.wires) == 1


@pytest.mark.model
def test_internal_processing_exception_is_not_schema_rejection(allocation, monkeypatch):
    nodes, client, fake = nodes_for(allocation, "valid")

    def broken(*args, **kwargs):
        raise RuntimeError(PRIVATE)

    monkeypatch.setattr(scoped, "validated_output", broken)
    result = nodes.execute("decompose", State(input_text=FUTURE_CLAIM))
    assert result["errors"] == ["internal_processing_error"]
    assert client.calls[0].diagnostics.pydantic_accepted is None
    assert PRIVATE not in json.dumps(client.calls[0].model_dump())
    assert len(fake.wires) == 1


def test_unsupported_schema_and_legacy_record_compatibility():
    class OpenEnded(BaseModel):
        data: dict

    with pytest.raises(ModelOutputFailure) as error:
        validated_output(200, envelope({"data": {}}), OpenEnded)
    assert error.value.code == "structured_schema_unsupported"
    old = dict(
        operation="Decomposition",
        status="failed",
        http_status=200,
        input_bound=1689,
        reserved_micro_usd=18685,
        usage=None,
        accounted_micro_usd=None,
        latency_ms=11125,
    )
    assert OpenAICall.model_validate(old).model_dump(mode="json") == old
    with pytest.raises(ValueError):
        ModelDiagnostics.model_validate({"stage": "json", "raw_output": PRIVATE})
    with pytest.raises(ValueError):
        ModelDiagnostics(failure_category=PRIVATE)

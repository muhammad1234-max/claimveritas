"""Scoped workflow admission, reasoning accounting and budget/rate invariants."""

import json
import time
from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.core import openai_workflow_trial as admission
from app.core.budget import BudgetDenied
from app.core.groq_tokens import GroqTokenCounter
from app.core.openai_offline import FakeOpenAIHTTPS, validated_usage
from app.workflow.groq_cli_model import VirtualClock
from app.workflow.groq_preparation import FUTURE_CLAIM
from app.workflow.openai_workflow_trial import (
    ScopedResponse,
    WorkflowClient,
    WorkflowLimits,
    limits,
)
from app.workflow.schemas import Assessment, Decomposition, Limits, Selection
from tests.g2_support import ROOT


@pytest.fixture
def allocated(tmp_path):
    directory = tmp_path / admission.ALLOCATION
    m = admission.prepare(ROOT, directory, mode="offline_fake")
    admission.consume(ROOT, directory)
    return directory, m


def client(allocated, respond):
    directory, m = allocated
    fake = FakeOpenAIHTTPS(respond, timeout_limit=45)
    return WorkflowClient(
        ROOT,
        directory,
        m,
        counter=GroqTokenCounter(ROOT / ".cache/groq/o200k_base.tiktoken"),
        fake=fake,
        clock=VirtualClock(),
    ), fake


def response(body):
    name = body["text"]["format"]["name"]
    values = {
        "Decomposition": {
            "claims": [{"text": FUTURE_CLAIM, "start": 0, "end": len(FUTURE_CLAIM)}],
            "ambiguous": False,
        },
        "Selection": {"spans": []},
        "Assessment": {"conclusion": "insufficient", "confidence": "adequate", "judgments": []},
    }
    return 200, {
        "status": "completed",
        "model": "gpt-6.1-sol",
        "service_tier": "default",
        "usage": {
            "input_tokens": 100,
            "output_tokens": 40,
            "total_tokens": 140,
            "output_tokens_details": {"reasoning_tokens": 20},
        },
        "output": [
            {
                "type": "message",
                "role": "assistant",
                "content": [{"type": "output_text", "text": json.dumps(values[name])}],
            }
        ],
    }


@pytest.mark.parametrize(
    "detail,expected",
    [(None, None), ({}, None), ({"reasoning_tokens": 0}, 0), ({"reasoning_tokens": 20}, 20)],
)
def test_optional_reasoning_details_never_inflate_totals(detail, expected):
    raw = {
        "usage": {
            "input_tokens": 100,
            "output_tokens": 40,
            "total_tokens": 140,
            "output_tokens_details": detail,
        }
    }
    usage = validated_usage(raw, 1500)
    assert usage.reasoning_tokens == expected and usage.total_tokens == 140


def test_missing_details_are_unknown_and_invalid_details_fail():
    raw = {"usage": {"input_tokens": 100, "output_tokens": 40, "total_tokens": 140}}
    assert validated_usage(raw, 1500).reasoning_tokens is None
    for count in (-1, 41, "20", True):
        raw["usage"]["output_tokens_details"] = {"reasoning_tokens": count}
        with pytest.raises(ValueError):
            validated_usage(raw, 1500)


@pytest.mark.model
def test_three_calls_are_paced_and_no_fourth_dispatch(allocated):
    c, fake = client(allocated, response)
    for schema in (Decomposition, Selection, Assessment):
        c.complete(prompt="Test", response_schema=schema)
    assert len(fake.wires) == 3 and c.calls[0].usage.reasoning_tokens == 20
    assert c.calls[0].accounted_micro_usd == 900
    entries = admission.ledger(allocated[0])["requests"]
    for a, b in zip(entries, entries[1:], strict=False):
        assert b["reservation"]["reserved_at"] - a["outcome"]["response_received_at"] >= 65
    with pytest.raises(ValueError):
        c.complete(prompt="Test", response_schema=Assessment)
    assert len(fake.wires) == 3
    with pytest.raises(FileExistsError):
        admission.consume(ROOT, allocated[0])


@pytest.mark.model
def test_budget_exhaustion_stops_before_any_request(allocated):
    c, fake = client(allocated, response)
    with pytest.raises(ValueError):
        c.complete(prompt="x" * 3000, response_schema=Decomposition)
    assert not fake.wires and c.blocked and admission.ledger(allocated[0])["slots_consumed"] == 0


@pytest.mark.model
@pytest.mark.parametrize("status", [400, 401, 429, 500])
def test_provider_failure_has_no_retry(allocated, status):
    c, fake = client(allocated, lambda body: (status, {"error": {"message": "private echo"}}))
    with pytest.raises(ValueError):
        c.complete(prompt="Test", response_schema=Decomposition)
    with pytest.raises(ValueError):
        c.complete(prompt="Test", response_schema=Decomposition)
    assert len(fake.wires) == 1
    assert "private echo" not in (allocated[0] / "request-01-outcome.json").read_text()


def test_hosted_manifest_has_no_approval_or_consumption(tmp_path):
    directory = tmp_path / admission.ALLOCATION
    m = admission.prepare(ROOT, directory)
    with pytest.raises(FileNotFoundError):
        admission.consume(ROOT, directory)
    assert not (directory / "authorization-consumed.json").exists()
    assert admission.verify(ROOT, directory) == m


def test_limits_and_hosted_response_keep_normal_contracts():
    assert limits().timeout_seconds == 360
    with pytest.raises(ValueError):
        Limits(timeout_seconds=360)
    with pytest.raises(ValueError):
        WorkflowLimits(timeout_seconds=361)
    now = datetime.now(UTC)
    value = ScopedResponse(
        run_id=uuid4(),
        input_text="Test",
        status="failed",
        document_version="v",
        corpus_sha256="0" * 64,
        model_id="openai:gpt-6.1-sol",
        started_at=now,
        completed_at=now,
        duration_ms=0,
        atomic_results=[],
        assessment_mode="hosted",
        mock_scenario="openai_hosted_trial",
    )
    assert "mock_scenario" not in value.model_dump(mode="json")
    assert value.assessment_mode == "hosted"


def test_account_limits_and_headroom_are_not_inferred():
    proof = admission.AccountProof(
        observed_at=time.time(),
        remaining_credit_usd=5,
        available_tokens_today=100000,
        available_requests_today=100,
        owner_confirmed_headroom=True,
        model_access_confirmed=True,
        standard_global_pricing_confirmed=True,
        no_other_intentional_account_requests=True,
        configured_account_limits=admission.LIMITS,
    )
    assert admission.quota_blockers(proof) == []
    assert proof.configured_account_limits["rpd"] is None
    with pytest.raises(ValueError):
        admission.AccountProof.model_validate({})
    proof.configured_account_limits = {**admission.LIMITS, "tpm": 8000}
    assert "minute_limits_insufficient" in admission.quota_blockers(proof)


def test_hosted_entrypoint_rejects_test_injection_before_admission(tmp_path):
    from app.workflow.openai_workflow_trial import execute

    directory = tmp_path / admission.ALLOCATION
    admission.prepare(ROOT, directory)
    for changes in (
        {"clock": VirtualClock()},
        {"engine": object()},
        {"executor": lambda *a, **k: None},
        {"fake": FakeOpenAIHTTPS(response, timeout_limit=45)},
    ):
        with pytest.raises(BudgetDenied):
            execute(ROOT, directory, **changes)
    assert not (directory / "authorization-consumed.json").exists()

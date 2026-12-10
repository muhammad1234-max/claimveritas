"""Third-trial preparation only: fake wire comparison and durable independent allocation."""

import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.core.budget import BudgetDenied
from app.core.groq import GroqClient, ProviderError, request_body
from app.core.groq_diagnostic_trial import allocate as second_allocate
from app.core.groq_diagnostic_trial import execute_once as second_execute
from app.core.groq_third_trial import DIRECTORY, HISTORY, allocate, prepare
from app.core.groq_trial import PROMPT
from app.workflow.schemas import Decomposition
from tests.unit.test_groq_http_trial import FakeResponse
from tests.unit.test_groq_second_trial import fake_context, previous_trial
from tests.unit.test_groq_wire import PAYLOAD_SHA256, capture, check_subset


def history(root, monkeypatch):
    connection, transport, _ = previous_trial(root)
    connection.response = FakeResponse(
        400, b'{"error":{"code":"json_validate_failed","type":"invalid_request_error"}}'
    )
    fake_context(monkeypatch, transport)
    second_allocate(root)
    second_execute(root)
    return {p: (root / p).read_bytes() for p in HISTORY}


def test_third_low_client_bytes_change_only_reasoning_and_preserve_caps(tmp_path):
    settings, connection, transport = capture(tmp_path)
    client = GroqClient(settings, transport=transport, reasoning_effort="low")
    client.complete(prompt=PROMPT, response_schema=Decomposition)
    wire = connection.wire
    actual = json.loads(wire)
    before = request_body(PROMPT, Decomposition, settings)
    assert (
        hashlib.sha256(json.dumps(before, ensure_ascii=True).encode()).hexdigest() == PAYLOAD_SHA256
    )
    assert [k for k in before if before[k] != actual[k]] == ["reasoning_effort"]
    assert before["reasoning_effort"] == "high" and actual["reasoning_effort"] == "low"
    assert set(before) == set(actual)
    assert actual["response_format"] == before["response_format"]
    assert actual["response_format"]["json_schema"]["strict"] is True
    check_subset(actual["response_format"]["json_schema"]["schema"])
    assert len(wire) == 939 and client.records[0]["input_reserved"] == 1451
    assert actual["max_completion_tokens"] == 1024
    assert settings.llm_timeout_seconds == 15 and settings.llm_max_retries == 0
    assert settings.llm_max_calls == len(connection.requests) == client.budget.calls == 1
    assert "fixture-private-key" not in wire.decode()
    assert connection.closed
    with pytest.raises(BudgetDenied):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert len(connection.requests) == 1


@pytest.mark.parametrize("effort", [None, False, 1, [], "none", "LOW", "medium"])
def test_unapproved_effort_fails_without_dispatch(tmp_path, effort):
    settings, connection, transport = capture(tmp_path)
    with pytest.raises(ValueError):
        request_body(PROMPT, Decomposition, settings, reasoning_effort=effort)
    with pytest.raises(ValueError):
        GroqClient(settings, transport=transport, reasoning_effort=effort)
    assert not connection.requests


def test_prepare_is_offline_does_not_allocate_and_default_clients_stay_high(tmp_path, monkeypatch):
    before = history(tmp_path, monkeypatch)
    plan = prepare(tmp_path)
    assert plan["changed_request_fields"] == ["reasoning_effort"]
    assert plan["reasoning_effort"] == "low" and plan["previous_reasoning_effort"] == "high"
    assert plan["previous_payload_sha256"] == PAYLOAD_SHA256
    assert plan["max_requests"] == plan["concurrency"] == 1 and plan["retries"] == 0
    assert plan["max_completion_tokens"] == 1024 and plan["input_reserved"] == 1451
    assert plan["http_timeout_seconds"] == 15 and plan["worker_deadline_seconds"] == 20
    assert not plan["dispatch_authorized"] and not plan["application_live_enabled"]
    assert plan["credential_available"]
    assert "fixture-private-key" not in json.dumps(plan) and PROMPT not in json.dumps(plan)
    assert not (tmp_path / DIRECTORY).exists()
    assert all((tmp_path / path).read_bytes() == data for path, data in before.items())
    settings, _, _ = capture(tmp_path)
    assert request_body(PROMPT, Decomposition, settings)["reasoning_effort"] == "high"


def test_third_allocation_is_durable_exclusive_and_does_not_dispatch(tmp_path, monkeypatch):
    before = history(tmp_path, monkeypatch)

    def attempt(_):
        try:
            allocate(tmp_path)
            return True
        except FileExistsError:
            return False

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(attempt, range(8))) == 1
    directory = tmp_path / DIRECTORY
    record = json.loads((directory / "allocation.json").read_text())
    assert record["status"] == "prepared_awaiting_explicit_dispatch_authorization"
    assert record["prepared_at"] and record["plan"] == prepare(tmp_path)
    assert not (directory / "dispatch-reservation.json").exists()
    assert not (directory / "result.json").exists()
    assert all((tmp_path / path).read_bytes() == data for path, data in before.items())


def test_main_live_flag_or_unconsumed_history_blocks_preparation(tmp_path, monkeypatch):
    # Test the temporary .env flag, without a CI-level false override masking it.
    monkeypatch.delenv("LIVE_LLM_ENABLED", raising=False)
    history(tmp_path, monkeypatch)
    second_guard = tmp_path / HISTORY[3]
    saved = second_guard.read_text()
    second_guard.write_text('{"status":"not_consumed"}')
    with pytest.raises((BudgetDenied, KeyError)):
        prepare(tmp_path)
    second_guard.write_text(saved)
    (tmp_path / ".env").write_text("GROQ_API_KEY=fixture-private-key\nLIVE_LLM_ENABLED=true\n")
    with pytest.raises(BudgetDenied):
        prepare(tmp_path)
    assert not (tmp_path / DIRECTORY).exists()


def test_low_effort_failure_keeps_sanitization_and_no_retry(tmp_path):
    response = FakeResponse(
        400,
        b'{"error":{"code":"json_validate_failed","message":"fixture-private-key prompt",'
        b'"failed_generation":"private generated content"}}',
    )
    settings, connection, transport = capture(tmp_path, response)
    client = GroqClient(settings, transport=transport, reasoning_effort="low")
    with pytest.raises(ProviderError, match="invalid_request"):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert client.records[0]["provider_diagnostics"]["category"] == "output_validation"
    assert client.records[0]["token_usage"] is None
    assert json.loads(connection.wire)["reasoning_effort"] == "low"
    assert all(
        text not in json.dumps(client.records)
        for text in ("fixture-private-key", "private generated content", "failed_generation")
    )
    with pytest.raises(BudgetDenied):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert len(connection.requests) == 1

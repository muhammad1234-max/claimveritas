"""Offline diagnostic categories and second-allocation lifecycle; fake HTTP only."""

import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.core.budget import BudgetDenied
from app.core.groq_diagnostic_trial import DIRECTORY, allocate, execute_once, prepare
from app.core.groq_trial import PROMPT, reserve
from app.core.groq_trial import prepare as first_plan
from app.core.provider_diagnostics import error_fields, sanitize_diagnostics
from tests.unit.test_groq_http_trial import FakeResponse, setup


@pytest.mark.parametrize(
    "message,category",
    [
        ("Unsupported parameter: reasoning_format", "unsupported_parameter"),
        ("'reasoning_effort' is not supported with JSON mode", "unsupported_parameter"),
        ("Invalid schema for response_format: fixture-private-key", "schema_rejected"),
        ("JSON schema is not supported for this request", "schema_rejected"),
        ("max_completion_tokens must be at least 2048 with reasoning", "output_budget"),
        ("Output token limit exceeded", "output_budget"),
        ("The model `openai/gpt-oss-120b` does not exist or access is denied", "model_permission"),
        ("You do not have access to this model", "model_permission"),
    ],
)
def test_generic_400_message_hints_are_fixed_categories_only(message, category):
    result = error_fields({"error": {"code": "invalid_request_error", "message": message}})
    assert result["category"] == category
    assert result == sanitize_diagnostics(result)
    assert message not in json.dumps(result)
    assert "fixture-private-key" not in json.dumps(result)


@pytest.mark.parametrize(
    "code,category",
    [
        ("unsupported_parameter", "unsupported_parameter"),
        ("invalid_json_schema", "schema_rejected"),
        ("context_length_exceeded", "output_budget"),
        ("permission_denied", "model_permission"),
        ("model_not_found", "model_permission"),
    ],
)
def test_specific_codes_classify_without_message_or_speculation(code, category):
    result = error_fields({"error": {"code": code, "message": "unknown private content"}})
    assert result["category"] == category
    assert "unknown private content" not in json.dumps(result)


@pytest.mark.parametrize(
    "message",
    [
        None,
        {},
        ["Unsupported parameter"],
        "x" * 2049,
        "Echoed prompt: Unsupported parameter: fixture-secret",
        "unrecognized fixture-secret",
    ],
)
def test_unknown_overlong_or_echoed_messages_not_classified_or_retained(message):
    assert error_fields({"error": {"message": message}}) == {"body_status": "parsed"}
    assert sanitize_diagnostics({"category": "fixture-secret"}) == {"body_status": "unrecognized"}


def previous_trial(root):
    _, connection, transport = setup(root)
    ledger = root / "artifacts/groq-trial/initial-reservation.json"
    reserve(ledger, first_plan(root))
    (ledger.parent / "result.json").write_text('{"status":"failed"}')
    return connection, transport, ledger


def fake_context(monkeypatch, transport, *, timeout=False):
    import app.core.groq_diagnostic_trial as trial

    monkeypatch.setattr(trial, "GroqHTTPTransport", lambda: transport)

    class Pipe:
        value = None

        def send(self, value):
            self.value = value

        def recv(self):
            return self.value

        def poll(self, seconds):
            assert 0 <= seconds <= 20
            return not timeout

        def close(self):
            pass

    class Process:
        pid = 123
        terminated = False

        def __init__(self, *, target, args, daemon):
            self.target, self.args = target, args
            assert daemon

        def start(self):
            if not timeout:
                self.target(*self.args)

        def join(self, seconds):
            pass

        def is_alive(self):
            return timeout and not self.terminated

        def terminate(self):
            self.terminated = True

        def kill(self):
            self.terminated = True

    class Context:
        def Pipe(self, *, duplex):
            assert not duplex
            pipe = Pipe()
            return pipe, pipe

        def Process(self, **kwargs):
            return Process(**kwargs)

    monkeypatch.setattr(trial.multiprocessing, "get_context", lambda mode: Context())


def test_independent_allocation_exclusive_and_first_artifacts_immutable(tmp_path):
    connection, _, first = previous_trial(tmp_path)
    original = first.read_bytes()

    def attempt(_):
        try:
            allocate(tmp_path)
            return True
        except FileExistsError:
            return False

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(attempt, range(8))) == 1
    plan = prepare(tmp_path)
    assert plan["input_reserved"] == 1452
    assert plan["max_requests"] == plan["concurrency"] == 1
    assert plan["retries"] == 0 and plan["max_output_tokens"] == 1024
    assert plan["http_timeout_seconds"] == 15 and plan["process_deadline_seconds"] == 20
    assert not plan["application_live_enabled"]
    assert first.read_bytes() == original and not connection.requests
    assert all(value not in json.dumps(plan) for value in (PROMPT, "fixture-private-key"))


@pytest.mark.parametrize("status", [200, 400, 403, 429])
def test_second_execution_one_request_no_headers_or_raw_errors(tmp_path, monkeypatch, status):
    connection, transport, first = previous_trial(tmp_path)
    before = first.read_bytes()
    if status != 200:
        connection.response = FakeResponse(
            status,
            json.dumps(
                {
                    "error": {
                        "type": "invalid_request_error",
                        "code": "invalid_json_schema",
                        "param": "response_format",
                        "message": "Invalid schema: fixture-private-key",
                    }
                }
            ).encode(),
        )
    fake_context(monkeypatch, transport)
    allocate(tmp_path)
    result = execute_once(tmp_path)
    assert result["records"][0]["status_code"] == status
    assert result["records"][0]["request_number"] == len(connection.requests) == 1
    assert "rate_limits" not in result["records"][0]
    assert "fixture-private-key" not in json.dumps(result) and PROMPT not in json.dumps(result)
    if status != 200:
        assert result["provider_usage"] is None
        assert result["records"][0]["provider_diagnostics"]["category"] == "schema_rejected"
    else:
        assert result["status"] == "completed" and result["provider_usage"]["input_tokens"] == 100
    with pytest.raises(FileExistsError):
        execute_once(tmp_path)
    assert first.read_bytes() == before and len(connection.requests) == 1


def test_timeout_leaves_second_dispatch_guard_consumed_without_retry(tmp_path, monkeypatch):
    connection, transport, _ = previous_trial(tmp_path)
    fake_context(monkeypatch, transport, timeout=True)
    allocate(tmp_path)
    assert execute_once(tmp_path)["status"] == "failed_or_unknown"
    with pytest.raises(FileExistsError):
        execute_once(tmp_path)
    assert not connection.requests
    assert (tmp_path / DIRECTORY / "dispatch-reservation.json").exists()


def test_changed_request_or_main_live_flag_blocks_before_allocation(tmp_path):
    _, _, first = previous_trial(tmp_path)
    original = json.loads(first.read_text())
    original["plan"]["max_output_tokens"] = 512
    first.write_text(json.dumps(original))
    with pytest.raises(BudgetDenied):
        allocate(tmp_path)
    assert not (tmp_path / DIRECTORY).exists()
    (tmp_path / ".env").write_text("GROQ_API_KEY=fixture-private-key\nLIVE_LLM_ENABLED=true\n")
    with pytest.raises(BudgetDenied):
        allocate(tmp_path)

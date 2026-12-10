"""Offline third-dispatch worker/guard tests: fake process contexts and HTTPS only."""

import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.core.budget import BudgetDenied
from app.core.groq_third_trial import DIRECTORY, TRIAL_ID, _worker, allocate, execute_once
from tests.groq_support import reply
from tests.unit.test_groq_http_trial import FakeResponse
from tests.unit.test_groq_second_trial import fake_context
from tests.unit.test_groq_third_trial import history
from tests.unit.test_groq_wire import capture
from tests.workflow_support import decomposition


class Pipe:
    def send(self, value):
        self.value = value

    def close(self):
        pass


def execution(tmp_path, monkeypatch, response=None, *, timeout=False):
    import app.core.groq_third_trial as third

    historical = history(tmp_path, monkeypatch)
    _, connection, transport = capture(tmp_path, response)
    fake_context(monkeypatch, transport, timeout=timeout)
    monkeypatch.setattr(third, "GroqHTTPTransport", lambda: transport)
    allocate(tmp_path)
    return connection, historical


@pytest.mark.parametrize("status", [200, 400, 401, 429])
def test_durable_consumption_precedes_network_and_exactly_one_request(
    tmp_path, monkeypatch, status
):
    raw = json.dumps({"error": {"code": "json_validate_failed", "message": "fixture-private-key"}})
    response = FakeResponse() if status == 200 else FakeResponse(status, raw.encode())
    connection, historical = execution(tmp_path, monkeypatch, response)
    directory = tmp_path / DIRECTORY
    allocation_bytes = (directory / "allocation.json").read_bytes()
    events = []
    fsync = os.fsync

    def durable(fd):
        fsync(fd)
        events.append("fsync")

    monkeypatch.setattr(os, "fsync", durable)
    request = connection.request

    def observed(method, path, body, headers):
        guard = json.loads((directory / "dispatch-reservation.json").read_text())
        assert events[0] == "fsync"
        assert guard["status"] == "reserved_may_have_dispatched"
        assert guard["trial_id"] == TRIAL_ID
        assert guard["allocation_sha256"] == hashlib.sha256(allocation_bytes).hexdigest()
        assert guard["payload_sha256"] == hashlib.sha256(body).hexdigest()
        assert json.loads(body)["reasoning_effort"] == "low"
        events.append("network")
        return request(method, path, body, headers)

    monkeypatch.setattr(connection, "request", observed)
    result = execute_once(tmp_path)
    assert events.index("fsync") < events.index("network")
    assert len(connection.requests) == len(result["records"]) == 1
    record = result["records"][0]
    assert record["request_number"] == 1 and record["status_code"] == status
    assert "rate_limits" not in record
    assert "fixture-private-key" not in json.dumps(result)
    if status == 200:
        assert result["status"] == "completed"
        assert result["schema_validation"] == result["pydantic_validation"] == "passed"
        assert result["input_mapping"] == "passed"
        assert result["provider_usage"] == {"input_tokens": 100, "output_tokens": 40}
    else:
        assert result["status"] == "failed"
        assert result["provider_usage"] is None
        assert result["schema_validation"] == result["pydantic_validation"] == "not_completed"
    assert (directory / "allocation.json").read_bytes() == allocation_bytes
    assert all((tmp_path / path).read_bytes() == data for path, data in historical.items())
    with pytest.raises((FileExistsError, BudgetDenied)):
        execute_once(tmp_path)
    assert len(connection.requests) == 1


def test_worker_requires_consumed_guard_before_transport_construction(tmp_path, monkeypatch):
    import app.core.groq_third_trial as third

    execution(tmp_path, monkeypatch)

    def forbidden():
        pytest.fail("Transport must not be constructed without a consumed guard")

    monkeypatch.setattr(third, "GroqHTTPTransport", forbidden)
    pipe = Pipe()
    _worker(pipe, tmp_path)
    assert pipe.value["status"] == "failed" and pipe.value["records"] == []


@pytest.mark.parametrize(
    "field", ["allocation_sha256", "payload_sha256", "authorization", "status"]
)
def test_worker_rejects_inconsistent_guard_without_network(tmp_path, monkeypatch, field):
    connection, _ = execution(tmp_path, monkeypatch)
    directory = tmp_path / DIRECTORY
    allocation_hash = hashlib.sha256((directory / "allocation.json").read_bytes()).hexdigest()
    plan = json.loads((directory / "allocation.json").read_text())["plan"]
    guard = dict(
        trial_id=TRIAL_ID,
        status="reserved_may_have_dispatched",
        allocation_sha256=allocation_hash,
        payload_sha256=plan["payload_sha256"],
        authorization="owner-approved-single-third-low-effort-request",
    )
    guard[field] = "fixture-invalid"
    (directory / "dispatch-reservation.json").write_text(json.dumps(guard))
    pipe = Pipe()
    _worker(pipe, tmp_path)
    assert pipe.value["records"] == [] and not connection.requests


def test_changed_allocation_blocks_before_consumption(tmp_path, monkeypatch):
    connection, _ = execution(tmp_path, monkeypatch)
    directory = tmp_path / DIRECTORY
    path = directory / "allocation.json"
    allocation = json.loads(path.read_text())
    allocation["plan"]["max_completion_tokens"] = 1025
    path.write_text(json.dumps(allocation))
    with pytest.raises(BudgetDenied):
        execute_once(tmp_path)
    assert not (directory / "dispatch-reservation.json").exists()
    assert not connection.requests


def test_concurrent_dispatch_loses_without_second_request(tmp_path, monkeypatch):
    connection, _ = execution(tmp_path, monkeypatch)

    def attempt(_):
        try:
            return execute_once(tmp_path)["status"] == "completed"
        except (FileExistsError, BudgetDenied):
            return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(attempt, range(2))) == 1
    assert len(connection.requests) == 1


def test_deadline_consumes_guard_and_never_retries(tmp_path, monkeypatch):
    connection, _ = execution(tmp_path, monkeypatch, timeout=True)
    result = execute_once(tmp_path)
    assert result["status"] == "failed_or_unknown" and result["error"] == "process_deadline"
    assert (tmp_path / DIRECTORY / "dispatch-reservation.json").exists()
    with pytest.raises((BudgetDenied, FileExistsError)):
        execute_once(tmp_path)
    assert not connection.requests


def test_bad_mapping_is_not_saved_as_actual_model_response(tmp_path, monkeypatch):
    response = FakeResponse(
        raw=json.dumps(reply(decomposition("private wrong input")).data).encode()
    )
    connection, _ = execution(tmp_path, monkeypatch, response)
    result = execute_once(tmp_path)
    assert result["status"] == "failed" and result["input_mapping"] == "not_completed"
    assert result["schema_validation"] == result["pydantic_validation"] == "passed"
    assert "decomposition" not in result and "private wrong input" not in json.dumps(result)
    assert len(connection.requests) == 1


def test_guard_fsync_failure_aborts_before_network(tmp_path, monkeypatch):
    connection, _ = execution(tmp_path, monkeypatch)

    def broken_fsync(fd):
        raise OSError("private fixture")

    monkeypatch.setattr(os, "fsync", broken_fsync)
    with pytest.raises(OSError):
        execute_once(tmp_path)
    assert not connection.requests
    assert (tmp_path / DIRECTORY / "dispatch-reservation.json").exists()
    with pytest.raises(FileExistsError):
        execute_once(tmp_path)


def test_process_setup_failure_preserves_consumed_guard(tmp_path, monkeypatch):
    import app.core.groq_third_trial as third

    connection, _ = execution(tmp_path, monkeypatch)

    def broken_context(*args):
        raise OSError("private fixture")

    monkeypatch.setattr(third.multiprocessing, "get_context", broken_context)
    with pytest.raises(OSError):
        execute_once(tmp_path)
    assert not connection.requests
    assert (tmp_path / DIRECTORY / "dispatch-reservation.json").exists()
    with pytest.raises(FileExistsError):
        execute_once(tmp_path)

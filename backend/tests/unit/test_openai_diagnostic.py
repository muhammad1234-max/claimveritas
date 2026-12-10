"""Exact-manifest admission/one-shot accounting. Every exchange uses fake HTTPS."""

import json
import time

import pytest

from app.core import openai_diagnostic as trial
from app.core.budget import BudgetDenied
from app.core.openai_offline import MODEL, FakeOpenAIHTTPS
from tests.g2_support import ROOT


def proof(**changes):
    data = dict(
        credit_usd=5.0,
        observed_at=time.time(),
        model_access_confirmed=True,
        account_limits_sufficient=True,
        standard_global_pricing_confirmed=True,
        no_other_intentional_requests=True,
    )
    data.update(changes)
    return data


@pytest.fixture
def allocation(tmp_path, monkeypatch):
    monkeypatch.setattr(trial, "local_blockers", lambda root: [])
    directory = tmp_path / trial.ALLOCATION
    manifest = trial.prepare(ROOT, directory)
    return directory, manifest


def approve(directory, manifest):
    trial.authorize(ROOT, directory, manifest_sha256=trial.digest(manifest), account_proof=proof())


def reply(body):
    assert body["reasoning"] == {"effort": "low"}
    assert body["text"]["format"]["strict"] is True
    assert body["max_output_tokens"] == 1024 and body["tools"] == []
    assert body["model"] == MODEL and body["service_tier"] == "default"
    return 200, {
        "model": MODEL,
        "status": "completed",
        "service_tier": "default",
        "usage": {"input_tokens": 100, "output_tokens": 40, "total_tokens": 140},
        "output": [
            {
                "type": "message",
                "role": "assistant",
                "content": [
                    {
                        "type": "output_text",
                        "text": json.dumps(
                            {
                                "claims": [
                                    {
                                        "text": trial.FUTURE_CLAIM,
                                        "start": 0,
                                        "end": len(trial.FUTURE_CLAIM),
                                    }
                                ],
                                "ambiguous": False,
                            }
                        ),
                    }
                ],
            }
        ],
    }


def test_preparation_is_immutable_and_grants_nothing(allocation):
    directory, manifest = allocation
    assert trial.verify(ROOT, directory) == manifest
    assert trial.pending(manifest)["permission_to_dispatch"] is False
    assert not (directory / "owner-approval.json").exists()
    with pytest.raises(FileExistsError):
        trial.prepare(ROOT, directory)
    with pytest.raises(FileNotFoundError):
        trial.execute_approved(ROOT, directory)
    assert not (directory / "authorization-consumed.json").exists()
    manifest["max_micro_usd"] = 20481
    with pytest.raises(ValueError):
        trial.Manifest.model_validate(manifest)


def test_wrong_digest_or_request_drift_cannot_be_authorized(allocation, monkeypatch):
    directory, manifest = allocation
    with pytest.raises(BudgetDenied):
        trial.authorize(ROOT, directory, manifest_sha256="0" * 64, account_proof=proof())
    monkeypatch.setattr(trial, "FUTURE_CLAIM", "Changed claim")
    with pytest.raises(BudgetDenied):
        trial.verify(ROOT, directory)


@pytest.mark.parametrize(
    "changes",
    [
        {"credit_usd": 0.0},
        {"observed_at": 0.0},
        {"model_access_confirmed": False},
        {"standard_global_pricing_confirmed": False},
    ],
)
def test_unknown_low_or_stale_account_proof_blocks(allocation, changes):
    directory, manifest = allocation
    with pytest.raises((ValueError, BudgetDenied)):
        trial.authorize(
            ROOT, directory, manifest_sha256=trial.digest(manifest), account_proof=proof(**changes)
        )
    assert not (directory / "owner-approval.json").exists()


def test_consumption_and_reservation_are_durable_before_dispatch(allocation):
    directory, manifest = allocation
    approve(directory, manifest)

    def checked(body):
        assert (directory / "authorization-consumed.json").exists()
        assert (directory / "worker-claimed.json").exists()
        assert (directory / "request-reservation.json").exists()
        return reply(body)

    fake = FakeOpenAIHTTPS(checked)
    with pytest.raises(FileNotFoundError):
        trial.perform(ROOT, directory, fake=fake)
    assert not fake.wires
    trial.consume(ROOT, directory)
    result = trial.perform(ROOT, directory, fake=fake)
    assert result["status"] == "completed" and result["provider_usage"]["total_tokens"] == 140
    assert result["conservative_cost_micro_usd"] == 900
    assert len(fake.wires) == 1
    assert result["decomposition"]["claims"][0]["text"] == trial.FUTURE_CLAIM
    with pytest.raises(FileExistsError):
        trial.consume(ROOT, directory)
    with pytest.raises(FileExistsError):
        trial.perform(ROOT, directory, fake=fake)
    assert len(fake.wires) == 1


@pytest.mark.parametrize(
    "fault",
    [
        "rate",
        "auth",
        "refusal",
        "incomplete",
        "unknown_usage",
        "invalid_usage",
        "output_limit",
        "mapping",
        "timeout",
    ],
)
def test_failures_are_terminal_and_sanitized(allocation, fault):
    directory, manifest = allocation
    approve(directory, manifest)
    trial.consume(ROOT, directory)

    def failed(body):
        status, data = reply(body)
        if fault == "rate":
            return 429, {"error": {"message": "private echo"}}
        if fault == "auth":
            return 401, {"error": {"message": "private echo"}}
        if fault == "timeout":
            raise TimeoutError("private echo")
        if fault == "unknown_usage":
            data.pop("usage")
        elif fault == "invalid_usage":
            data["usage"]["total_tokens"] = 1
        elif fault == "output_limit":
            data["usage"] = dict(input_tokens=100, output_tokens=1025, total_tokens=1125)
        elif fault == "incomplete":
            data["status"] = "incomplete"
        elif fault == "refusal":
            data["output"][0]["content"] = [{"type": "refusal", "refusal": "private echo"}]
        elif fault == "mapping":
            data["output"][0]["content"][0]["text"] = '{"claims":[],"ambiguous":false}'
        return status, data

    fake = FakeOpenAIHTTPS(failed)
    result = trial.perform(ROOT, directory, fake=fake)
    assert result["status"] == "failed" and not result["resumable"]
    with pytest.raises(FileExistsError):
        trial.perform(ROOT, directory, fake=fake)
    assert len(fake.wires) == 1
    assert "private echo" not in (directory / "request-outcome.json").read_text()


def test_interruption_before_worker_start_consumes_authorization(allocation, monkeypatch):
    directory, manifest = allocation
    approve(directory, manifest)

    class Pipe:
        def close(self):
            pass

    class Worker:
        pid = None

        def __init__(self, **kwargs):
            pass

        def start(self):
            raise KeyboardInterrupt()

    class Context:
        Process = Worker

        def Pipe(self, **kwargs):
            return Pipe(), Pipe()

    monkeypatch.setattr(trial.multiprocessing, "get_context", lambda name: Context())
    with pytest.raises(KeyboardInterrupt):
        trial.execute_approved(ROOT, directory)
    assert (directory / "authorization-consumed.json").exists()
    assert not (directory / "request-reservation.json").exists()
    with pytest.raises(FileExistsError):
        trial.execute_approved(ROOT, directory)

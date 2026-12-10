"""Serialized Responses requests, durable reservations and closed failure paths."""

import json

import pytest

from app.core.budget import BudgetDenied
from app.core.openai_offline import (
    CAPS,
    DOLLAR_CAP,
    MODEL,
    FakeOpenAIHTTPS,
    OfflineOpenAIClient,
    cost,
)
from app.workflow.schemas import Decomposition


def response(body):
    return 200, {
        "model": MODEL,
        "status": "completed",
        "service_tier": "default",
        "output": [
            {
                "type": "message",
                "role": "assistant",
                "content": [
                    {
                        "type": "output_text",
                        "text": json.dumps(
                            {"claims": [{"text": "Test", "start": 0, "end": 4}], "ambiguous": False}
                        ),
                    }
                ],
            }
        ],
        "usage": {"input_tokens": 100, "output_tokens": 50, "total_tokens": 150},
    }


def test_wire_cost_and_durable_single_use(tmp_path):
    fake = FakeOpenAIHTTPS(response)
    client = OfflineOpenAIClient(tmp_path, transport=fake, max_requests=1)
    assert client.complete(prompt="Test", response_schema=Decomposition).claims[0].text == "Test"
    wire = json.loads(fake.wires[0])
    assert wire["reasoning"] == {"effort": "low"}
    assert wire["text"]["format"]["strict"] is True
    assert wire["max_output_tokens"] == 1024 and wire["tools"] == []
    assert wire["store"] is False and wire["service_tier"] == "default"
    assert client.calls[0].accounted_micro_usd == 1000
    assert cost(sum(CAPS.values()), 3072) == 197120 < DOLLAR_CAP
    with pytest.raises(FileExistsError):
        OfflineOpenAIClient(tmp_path, transport=fake)
    with pytest.raises(ValueError):
        client.complete(prompt="Test", response_schema=Decomposition)
    assert len(fake.wires) == 1


@pytest.mark.parametrize(
    "fault",
    [
        "refusal",
        "incomplete",
        "usage",
        "sum",
        "tokens",
        "json",
        "extra",
        "rate",
        "auth",
        "timeout",
        "tier",
        "model",
    ],
)
def test_failure_stops_and_retains_reservation(tmp_path, fault):
    def reply(body):
        assert (tmp_path / "openai-01-reservation.json").exists()
        status, data = response(body)
        if fault == "timeout":
            raise TimeoutError()
        if fault == "refusal":
            data["output"][0]["content"] = [{"type": "refusal", "refusal": "private"}]
        elif fault == "incomplete":
            data["status"] = "incomplete"
        elif fault == "usage":
            del data["usage"]
        elif fault == "sum":
            data["usage"]["total_tokens"] = 1
        elif fault == "tokens":
            data["usage"] = {"input_tokens": 100, "output_tokens": 1025, "total_tokens": 1125}
        elif fault in {"json", "extra"}:
            data["output"][0]["content"][0]["text"] = (
                "bad" if fault == "json" else '{"claims":[],"extra":1}'
            )
        elif fault in {"rate", "auth"}:
            status = 429 if fault == "rate" else 401
        elif fault == "tier":
            data["service_tier"] = "priority"
        elif fault == "model":
            data["model"] = "other"
        return status, data

    fake = FakeOpenAIHTTPS(reply)
    client = OfflineOpenAIClient(tmp_path, transport=fake)
    with pytest.raises(ValueError):
        client.complete(prompt="Test", response_schema=Decomposition)
    assert client.blocked and len(fake.wires) == 1
    with pytest.raises(ValueError):
        client.complete(prompt="Test", response_schema=Decomposition)
    assert len(fake.wires) == 1
    assert "private" not in (tmp_path / "openai-01-outcome.json").read_text()


def test_real_transport_and_oversize_are_rejected(tmp_path):
    with pytest.raises(BudgetDenied):
        OfflineOpenAIClient(tmp_path, transport=lambda *a: None)
    fake = FakeOpenAIHTTPS(response)
    client = OfflineOpenAIClient(tmp_path, transport=fake)
    with pytest.raises(ValueError):
        client.complete(prompt="x" * 4000, response_schema=Decomposition)
    assert not fake.wires


def test_credit_gate_and_actual_usage_details(tmp_path):
    from app.core.config import Settings
    from app.core.openai_offline import live_blockers

    settings = Settings(_env_file=None)
    assert settings.llm_provider == "openai" and settings.llm_model == MODEL
    assert "fresh_verified_remaining_credit_required" in live_blockers(settings)
    assert "fresh_verified_remaining_credit_required" in live_blockers(
        settings, credit_usd=5, observed_at=0, now=301
    )

    def detailed(body):
        status, data = response(body)
        data["usage"].update(
            input_tokens_details={"cached_tokens": 0},
            output_tokens_details={"reasoning_tokens": 20},
        )
        return status, data

    client = OfflineOpenAIClient(tmp_path, transport=FakeOpenAIHTTPS(detailed))
    client.complete(prompt="Test", response_schema=Decomposition)
    assert client.calls[0].usage.output_tokens == 50
    # Even observed credit cannot create authorization or enable a real sender.
    assert "separate_openai_allocation_and_authorization_required" in live_blockers(
        settings, credit_usd=5, observed_at=1, now=1, access_confirmed=True
    )


def test_factory_cannot_activate_live_or_accept_real_sender(tmp_path):
    from app.core.config import Settings
    from app.core.providers import build_model

    settings = Settings(_env_file=None)
    client = build_model(
        settings, mode="openai-offline", directory=tmp_path, transport=FakeOpenAIHTTPS(response)
    )
    assert isinstance(client, OfflineOpenAIClient)
    with pytest.raises(BudgetDenied):
        build_model(
            settings.model_copy(update={"live_llm_enabled": True}),
            mode="openai-offline",
            directory=tmp_path,
        )
    with pytest.raises(BudgetDenied):
        build_model(
            settings,
            mode="openai-offline",
            directory=tmp_path / "other",
            transport=lambda *a: pytest.fail("Live transport"),
        )

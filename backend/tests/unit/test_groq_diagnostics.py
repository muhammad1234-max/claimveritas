"""Synthetic provider errors and reconstruction of the failed request, no network."""

import json
from pathlib import Path

import pytest

from app.core.groq import GroqClient, GroqReply, ProviderError, request_body
from app.core.groq_trial import CLAIM, PROMPT, trial_settings
from app.core.provider_diagnostics import error_fields, sanitize_diagnostics
from app.core.structured import validate_structure
from app.workflow.schemas import Decomposition
from tests.groq_support import groq_settings
from tests.unit.test_groq_http_trial import FakeResponse, setup

ROOT = Path(__file__).resolve().parents[3]


def test_wire_schema_subset_serialization_and_original_pydantic_bounds():
    body = request_body(PROMPT, Decomposition, groq_settings())
    assert json.loads(json.dumps(body, allow_nan=False)) == body
    shape = body["response_format"]["json_schema"]["schema"]

    def check(node):
        assert set(node) <= {
            "type",
            "properties",
            "required",
            "additionalProperties",
            "items",
            "$defs",
            "$ref",
        }
        if node.get("type") == "object":
            assert node["additionalProperties"] is False
            assert set(node["required"]) == set(node["properties"])
        for child in (*node.get("properties", {}).values(), *node.get("$defs", {}).values()):
            check(child)
        if "items" in node:
            check(node["items"])
        if "$ref" in node:
            assert node["$ref"] == "#/$defs/AtomicClaim"

    check(shape)
    with pytest.raises(ValueError):
        Decomposition.model_validate_json('{"claims":[],"ambiguous":false}')


@pytest.mark.parametrize(
    "code",
    ["json_validate_failed", "invalid_json_schema", "unsupported_parameter", "invalid_value"],
)
def test_bounded_http400_diagnostics_reach_safe_telemetry(tmp_path, code):
    raw = json.dumps(
        {
            "error": {
                "code": code,
                "type": "invalid_request_error",
                "param": "response_format.json_schema.schema",
                "message": "fixture-private-key complete prompt",
                "failed_generation": "never retain this generated content",
            }
        }
    ).encode()
    settings, connection, transport = setup(tmp_path, FakeResponse(400, raw))
    client = GroqClient(settings, transport=transport)
    with pytest.raises(ProviderError, match="invalid_request"):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    diagnostic = client.records[0]["provider_diagnostics"]
    assert diagnostic["code"] == code and diagnostic["type"] == "invalid_request_error"
    assert diagnostic["param"] == "response_format.json_schema.schema"
    assert len(json.dumps(diagnostic)) < 512
    assert all(
        x not in json.dumps(client.records)
        for x in ("fixture-private-key", "complete prompt", "failed_generation", "never retain")
    )
    assert client.records[0]["status_code"] == 400
    assert len(connection.requests) == client.budget.calls == 1


@pytest.mark.parametrize(
    "error",
    [
        {"code": "gsk_fake_secret", "type": "Bearer secret", "param": "messages[0].secret"},
        {"code": ["invalid_value"], "type": {}, "param": ["model"]},
        {"param": "response_format." + "a" * 200},
        {"code": "json_validate_failed\nprivate", "type": "invalid_request_error\r"},
    ],
)
def test_unknown_injected_and_long_values_are_omitted(error):
    assert error_fields({"error": error}) == {"body_status": "parsed"}
    assert sanitize_diagnostics({"body_status": {}, "summary": "secret"}) == {
        "body_status": "unrecognized"
    }


@pytest.mark.parametrize(
    "raw,headers,expected",
    [
        (b"x" * 4097, None, "oversize"),
        (b"not-json secret", None, "malformed"),
        (b'{"error":{},"error":{}}', None, "malformed"),
        (b"{}", None, "unrecognized"),
        (b"<html>secret</html>", {"Content-Type": "text/html"}, "unexpected_content_type"),
        (
            b"secret",
            {"Content-Type": "application/json", "Content-Encoding": "gzip"},
            "unexpected_encoding",
        ),
    ],
)
def test_bad_error_bodies_preserve_original_http_failure(tmp_path, raw, headers, expected):
    response = FakeResponse(400, raw, headers)
    settings, connection, transport = setup(tmp_path, response)
    client = GroqClient(settings, transport=transport)
    with pytest.raises(ProviderError, match="invalid_request"):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert client.records[0]["provider_diagnostics"] == {"body_status": expected}
    assert client.records[0]["status_code"] == 400
    assert connection.closed
    assert "secret" not in json.dumps(client.records)


def test_error_read_timeout_does_not_hide_http_status(tmp_path):
    class Broken(FakeResponse):
        def read1(self, limit):
            raise TimeoutError("secret")

    settings, _, transport = setup(tmp_path, Broken(400))
    client = GroqClient(settings, transport=transport)
    with pytest.raises(ProviderError, match="invalid_request"):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert client.records[0]["provider_diagnostics"]["body_status"] == "read_failure"


def test_late_error_diagnostics_preserve_already_known_status(tmp_path, monkeypatch):
    import app.core.groq as groq

    settings, _, _ = setup(tmp_path)
    ticks = iter([0, 16])
    client = GroqClient(
        settings,
        transport=lambda *a, **k: GroqReply(400, diagnostics={"body_status": "read_failure"}),
    )
    monkeypatch.setattr(groq.time, "monotonic", lambda: next(ticks))
    with pytest.raises(ProviderError, match="invalid_request"):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert client.records[0]["status_code"] == 400
    assert client.records[0]["provider_diagnostics"]["body_status"] == "read_failure"


def test_saved_schema_and_request_serialization_match_builder_without_credentials():
    # Read immutable receipt if present; this test never rewrites or reserves it.
    path = ROOT / "artifacts/groq-trial/initial-reservation.json"
    if not path.exists():
        pytest.skip("Local historical receipt not supplied on clean checkout")
    plan = json.loads(path.read_text())["plan"]
    body = request_body(PROMPT, Decomposition, trial_settings(ROOT))
    assert body["model"] == plan["model"] == "openai/gpt-oss-120b"
    assert body["messages"] == [{"role": "user", "content": plan["prompt"]}]
    assert body["response_format"] == plan["strict_schema"]
    assert body["reasoning_effort"] == "high" and body["max_completion_tokens"] == 1024
    assert set(body) == {
        "model",
        "messages",
        "response_format",
        "reasoning_effort",
        "max_completion_tokens",
        "stream",
    }
    assert len(json.dumps(body, ensure_ascii=True).encode()) + 512 == plan["input_reserved"]
    shape = body["response_format"]["json_schema"]["schema"]
    assert set(shape["required"]) == set(shape["properties"])
    assert shape["additionalProperties"] is False
    child = shape["$defs"]["AtomicClaim"]
    assert set(child["required"]) == set(child["properties"])
    assert child["additionalProperties"] is False
    assert shape["properties"]["claims"]["items"]["$ref"] == "#/$defs/AtomicClaim"
    valid = dict(claims=[dict(text=CLAIM, start=0, end=len(CLAIM))], ambiguous=False)
    validate_structure(valid, shape)
    assert Decomposition.model_validate_json(json.dumps(valid)).claims[0].text == CLAIM
    for invalid in ({"claims": []}, dict(valid, unexpected=True)):
        with pytest.raises(ValueError):
            validate_structure(invalid, shape)

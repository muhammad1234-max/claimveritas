"""Inspect actual HTTPS body bytes using the production sender and a fake connection.

Groq's documented strict subset: https://console.groq.com/docs/structured-outputs
No credential/header/body logging and no real HTTP connection is used here.
"""

import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest

from app.core.budget import BudgetDenied
from app.core.groq import GroqClient, ProviderError, request_body
from app.core.groq_http import ENDPOINT, GroqHTTPTransport
from app.core.groq_trial import CLAIM, PROMPT
from app.core.structured import strict_schema, validate_structure
from app.workflow.schemas import Decomposition, StrictModel
from tests.groq_support import reply
from tests.unit.test_groq_http_trial import FakeConnection, FakeResponse, setup
from tests.workflow_support import decomposition

PAYLOAD_SHA256 = "24d77095bd4d7efd0e45a3cff2addee3038fe838278a8b76745b0926d1f6bc79"
ROOT = Path(__file__).resolve().parents[3]


def capture(tmp_path, response=None):
    settings, _, _ = setup(tmp_path)

    class Connection(FakeConnection):
        def request(self, method, path, body, headers):
            assert isinstance(body, bytes)
            self.wire = body  # test memory only, no disk artifact or headers captured
            super().request(method, path, body, headers)

    connection = Connection(response)

    def factory(host, port, timeout, context):
        assert host == "api.groq.com" and port == 443
        assert 0 < timeout <= 15 and context.check_hostname
        return connection

    return settings, connection, GroqHTTPTransport(connection_factory=factory)


def check_subset(node, root=None):
    """Independent check for this project's deliberately small documented subset.

    This is neither a general metaschema validator nor a claim to emulate Groq.
    """
    root = node if root is None else root
    assert set(node) <= {
        "type",
        "properties",
        "required",
        "additionalProperties",
        "items",
        "$defs",
        "$ref",
        "anyOf",
    }
    if "$ref" in node:
        assert set(node) == {"$ref"}
        ref = node["$ref"]
        assert ref.startswith("#/$defs/") and ref[8:] in root["$defs"]
        return
    if "anyOf" in node:
        assert len(node["anyOf"]) > 0
        for child in node["anyOf"]:
            check_subset(child, root)
    else:
        assert node["type"] in {"object", "array", "string", "integer", "boolean", "null"}
    if node.get("type") == "object":
        assert node["additionalProperties"] is False
        assert len(node["required"]) == len(set(node["required"]))
        assert set(node["required"]) == set(node["properties"])
        for child in node["properties"].values():
            check_subset(child, root)
    if node.get("type") == "array":
        check_subset(node["items"], root)
    for child in node.get("$defs", {}).values():
        check_subset(child, root)


def test_complete_client_to_https_wire_is_strict_and_unchanged(tmp_path):
    settings, connection, transport = capture(tmp_path)
    response = GroqClient(settings, transport=transport).complete(
        prompt=PROMPT, response_schema=Decomposition
    )
    wire = connection.wire
    assert len(wire) == 940
    assert hashlib.sha256(wire).hexdigest() == PAYLOAD_SHA256
    assert wire.count(b'"strict": true') == 1
    payload = json.loads(wire)
    assert payload == request_body(PROMPT, Decomposition, settings)
    assert set(payload) == {
        "model",
        "messages",
        "response_format",
        "max_completion_tokens",
        "reasoning_effort",
        "stream",
    }
    assert payload["response_format"]["type"] == "json_schema"
    assert payload["response_format"]["json_schema"]["strict"] is True
    assert payload["response_format"]["json_schema"]["name"] == "Decomposition"
    assert payload["model"] == "openai/gpt-oss-120b"
    assert payload["reasoning_effort"] == "high"
    assert payload["max_completion_tokens"] == 1024 and payload["stream"] is False
    assert b"fixture-private-key" not in wire
    assert len(connection.requests) == 1 and connection.closed
    assert response.claims[0].text == CLAIM
    check_subset(payload["response_format"]["json_schema"]["schema"])


def test_reconstructed_wire_matches_consumed_allocation_digest(tmp_path):
    allocation = ROOT / "artifacts/groq-diagnostic-trial2/allocation.json"
    if not allocation.exists():
        pytest.skip("Local historical allocation not supplied on clean checkout")
    settings, connection, transport = capture(tmp_path)
    GroqClient(settings, transport=transport).complete(prompt=PROMPT, response_schema=Decomposition)
    plan = json.loads(allocation.read_text())["plan"]
    assert hashlib.sha256(connection.wire).hexdigest() == plan["payload_sha256"]
    assert len(connection.wire) + 512 == plan["input_reserved"]


@pytest.mark.parametrize("strict", [False, None, "true", 1, 0])
def test_non_boolean_or_disabled_strict_never_reaches_https(tmp_path, strict):
    settings, connection, transport = capture(tmp_path)
    body = request_body(PROMPT, Decomposition, settings)
    body["response_format"]["json_schema"]["strict"] = strict
    with pytest.raises(BudgetDenied):
        transport(body, url=ENDPOINT, api_key=settings.groq_api_key, timeout=15, retries=0)
    assert not connection.requests and not hasattr(connection, "wire")


def test_missing_strict_never_reaches_https(tmp_path):
    settings, connection, transport = capture(tmp_path)
    body = request_body(PROMPT, Decomposition, settings)
    del body["response_format"]["json_schema"]["strict"]
    with pytest.raises(BudgetDenied):
        transport(body, url=ENDPOINT, api_key=settings.groq_api_key, timeout=15, retries=0)
    assert not connection.requests


@pytest.mark.parametrize(
    "change",
    [
        "open_root",
        "open_nested",
        "missing_required",
        "unknown_keyword",
        "remote_ref",
        "dangling_ref",
    ],
)
def test_independent_subset_check_rejects_incompatible_schema_changes(change):
    node = strict_schema(Decomposition)
    if change == "open_root":
        node["additionalProperties"] = True
    elif change == "open_nested":
        del node["$defs"]["AtomicClaim"]["additionalProperties"]
    elif change == "missing_required":
        node["required"].remove("ambiguous")
    elif change == "unknown_keyword":
        node["unevaluatedProperties"] = False
    else:
        node["properties"]["claims"]["items"]["$ref"] = (
            "https://example.invalid/schema" if change == "remote_ref" else "#/$defs/Absent"
        )
    with pytest.raises((AssertionError, KeyError)):
        check_subset(node)


def test_optional_value_remains_required_but_nullable_on_wire(tmp_path):
    class Nullable(StrictModel):
        value: str | None = None

    settings, connection, transport = capture(
        tmp_path, FakeResponse(raw=json.dumps(reply({"value": None}).data).encode())
    )
    assert (
        GroqClient(settings, transport=transport)
        .complete(prompt=PROMPT, response_schema=Nullable)
        .value
        is None
    )
    schema = json.loads(connection.wire)["response_format"]["json_schema"]["schema"]
    check_subset(schema)
    assert schema["required"] == ["value"]
    assert schema["properties"]["value"]["anyOf"] == [{"type": "string"}, {"type": "null"}]
    with pytest.raises(ValueError):
        validate_structure({}, schema)


@pytest.mark.parametrize(
    "invalid",
    [
        {"claims": [], "ambiguous": False},
        {"claims": [{"text": CLAIM, "start": -1, "end": 36}], "ambiguous": False},
        {"claims": [{"text": CLAIM, "start": 0, "end": 0}], "ambiguous": False},
        {"claims": [{"text": CLAIM, "start": "0", "end": 36}], "ambiguous": False},
        {"claims": [{"text": CLAIM, "start": 0, "end": 36}], "extra": True},
    ],
)
def test_actual_sender_response_still_enforces_original_pydantic_contract(tmp_path, invalid):
    settings, connection, transport = capture(
        tmp_path, FakeResponse(raw=json.dumps(reply(invalid).data).encode())
    )
    with pytest.raises(ProviderError, match="invalid_structured_output"):
        GroqClient(settings, transport=transport).complete(
            prompt=PROMPT, response_schema=Decomposition
        )
    assert len(connection.requests) == 1


def test_http400_from_strict_wire_never_downgrades_or_retries(tmp_path):
    raw = json.dumps({"error": {"code": "json_validate_failed", "message": "private fixture"}})
    settings, connection, transport = capture(tmp_path, FakeResponse(400, raw.encode()))
    client = GroqClient(settings, transport=transport)
    with pytest.raises(ProviderError, match="invalid_request"):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert json.loads(connection.wire)["response_format"]["json_schema"]["strict"] is True
    assert client.records[0]["provider_diagnostics"]["category"] == "output_validation"
    assert "private fixture" not in json.dumps(client.records)
    with pytest.raises(BudgetDenied):
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert len(connection.requests) == 1


def test_inlined_schema_comparison_preserves_shape_without_activating_it():
    original = strict_schema(Decomposition)
    comparison = deepcopy(original)
    comparison["properties"]["claims"]["items"] = comparison.pop("$defs")["AtomicClaim"]
    check_subset(comparison)
    for schema in (original, comparison):
        validate_structure(decomposition(CLAIM), schema)
        with pytest.raises(ValueError):
            validate_structure({"claims": [{"text": CLAIM}], "ambiguous": False}, schema)
    assert strict_schema(Decomposition) == original  # production references remain unchanged


def test_low_effort_comparison_is_one_local_change_only(tmp_path):
    settings, connection, transport = capture(tmp_path)
    original = request_body(PROMPT, Decomposition, settings)
    comparison = deepcopy(original)
    comparison["reasoning_effort"] = "low"
    transport(comparison, url=ENDPOINT, api_key=settings.groq_api_key, timeout=15, retries=0)
    sent = json.loads(connection.wire)
    assert sent.pop("reasoning_effort") == "low"
    expected = deepcopy(original)
    del expected["reasoning_effort"]
    assert sent == expected
    assert request_body(PROMPT, Decomposition, settings)["reasoning_effort"] == "high"

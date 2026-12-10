"""Synthetic development inputs, never frozen benchmark answers or predictions."""

import json

import pytest
from pydantic import ValidationError

from app.core.model_diagnostics import ModelOutputFailure
from app.core.openai_offline import FakeOpenAIHTTPS
from app.workflow.decomposition import PassageDecomposition, resolve_passages, span_failure
from app.workflow.schemas import AtomicClaim, Decomposition
from tests.application_support import CLAIM, Responder, session


def passages(parts, ambiguous=False):
    return PassageDecomposition(claims=[{"text": p} for p in parts], ambiguous=ambiguous)


@pytest.mark.parametrize(
    "parts",
    [
        ["Devices must retain logs."],
        ["Devices must not delete records."],
        ["Keep records", "and retain backups."],
        ["A applies.", "B does not."],
        ["“Café” — 適合性 😀.", "Not e\u0301!"],
        ["x", "y", "z", "a", "b"],
    ],
)
def test_unique_exact_passages_cover_unicode_and_order(parts):
    text = " \n" + " \t".join(parts) + "\n "
    result, failure = resolve_passages(passages(parts), text)
    assert failure is None
    assert [c.text for c in result.claims] == parts
    assert all(text[c.start : c.end] == c.text for c in result.claims)
    assert span_failure(result, text) is None


@pytest.mark.parametrize(
    "text,parts,category",
    [
        ("A and B", ["A", "B"], "decomposition_coverage_invalid"),
        ("A B", ["B"], "decomposition_coverage_invalid"),
        ("A B", ["A"], "decomposition_coverage_invalid"),
        ("A B", ["A C"], "decomposition_text_mismatch"),
        ("é", ["e\u0301"], "decomposition_text_mismatch"),
        ("A A", ["A", "A"], "decomposition_passage_ambiguous"),
        ("aaa", ["aa"], "decomposition_passage_ambiguous"),
        ("abcde", ["abc", "cde"], "decomposition_spans_overlap_or_unordered"),
        ("A B", ["B", "A"], "decomposition_spans_overlap_or_unordered"),
    ],
)
def test_never_guess_or_drop_content(text, parts, category):
    result, failure = resolve_passages(passages(parts), text)
    assert result is None and failure == category


@pytest.mark.parametrize(
    "claim,category",
    [
        (dict(text="abc", start=0, end=4), "decomposition_boundaries_invalid"),
        (dict(text="abc", start=1, end=1), "decomposition_boundaries_invalid"),
        (dict(text="abc", start=0, end=2), "decomposition_text_mismatch"),
    ],
)
def test_legacy_offsets_are_validated_without_repair(claim, category):
    value = Decomposition(claims=[AtomicClaim(**claim)], ambiguous=False)
    assert span_failure(value, "abc") == category


@pytest.mark.parametrize("parts", [[], ["x"] * 6, [""]])
def test_strict_contract_limits(parts):
    with pytest.raises(ValidationError):
        passages(parts)


def client_for(value, *, version2=False, fault=None):
    from uuid import uuid4

    from app.workflow.openai_application import ApplicationClient

    options = (
        dict(
            benchmark_cohort_id=str(uuid4()),
            case_failure_policy="continue_contained_decomposition_only_v1",
            dataset_sha256="a" * 64,
            batch_manifest_sha256="b" * 64,
        )
        if version2
        else {}
    )
    store = session(**options)
    run_id = uuid4()
    store.admit(run_id, CLAIM)

    def respond(body):
        status, envelope = Responder()(body)
        envelope["output"][0]["content"][0]["text"] = json.dumps(value)
        if fault == "usage":
            envelope.pop("usage")
        if fault == "incomplete":
            envelope["status"] = "incomplete"
        return status, envelope

    fake = FakeOpenAIHTTPS(respond, timeout_limit=45)
    return store, ApplicationClient(store.root, store.session_id, run_id, CLAIM, fake=fake)


def test_actual_wire_asks_for_passages_not_model_counted_offsets():
    store, client = client_for(dict(claims=[dict(text=CLAIM)], ambiguous=False))
    result = client.complete(
        prompt="Task\n" + json.dumps(dict(input=CLAIM)), response_schema=Decomposition
    )
    assert result.claims[0].start == 0 and result.claims[0].end == len(CLAIM)
    wire = json.loads(client.fake.wires[0])
    shape = wire["text"]["format"]
    assert shape["strict"] is True and shape["name"] == "PassageDecomposition"
    assert shape["schema"]["$defs"]["ClaimPassage"]["properties"].keys() == {"text"}
    assert len(client.fake.wires) == store.accounting()["slots_consumed"] == 1


@pytest.mark.parametrize("version2", [False, True])
@pytest.mark.parametrize(
    "fault,category",
    [
        (None, "decomposition_text_mismatch"),
        ("usage", "provider_usage_invalid"),
        ("incomplete", "provider_response_incomplete"),
    ],
)
def test_only_explicit_v2_allows_contained_failure_without_session_stop(version2, fault, category):
    private = "PRIVATE REJECTED SYNTHETIC PASSAGE"
    store, client = client_for(
        dict(claims=[dict(text=private)], ambiguous=False), version2=version2, fault=fault
    )
    with pytest.raises(ModelOutputFailure) as caught:
        client.complete(
            prompt="Task\n" + json.dumps(dict(input=CLAIM)), response_schema=Decomposition
        )
    assert caught.value.code == category
    assert (store.directory / "stopped.json").exists() == (not version2 or fault is not None)
    assert len(client.fake.wires) == 1
    assert private not in json.dumps(store.entries())
    assert private not in str(caught.value)


def test_offsets_in_new_wire_output_are_not_silently_accepted():
    store, client = client_for(dict(claims=[dict(text=CLAIM, start=1, end=5)], ambiguous=False))
    with pytest.raises(ModelOutputFailure, match="structured_schema_invalid"):
        client.complete(
            prompt="Task\n" + json.dumps(dict(input=CLAIM)), response_schema=Decomposition
        )
    assert store.accounting()["unknown_usage_requests"] == 0


def test_historical_v1_manifest_roundtrip_does_not_add_recovery_policy():
    from app.core.groq_workflow_guard import digest, read_record
    from app.core.openai_session import parse_policy

    store = session()
    original = read_record(store.directory / "manifest.json")
    assert original["version"] == 1
    assert "case_failure_policy" not in original and "benchmark_cohort_id" not in original
    assert digest(parse_policy(original).model_dump(mode="json")) == digest(original)
    changed = dict(original, version=2)
    with pytest.raises(ValidationError):
        parse_policy(changed)  # v2 cannot be inferred or enabled by a lone version change

import copy
import hashlib
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.api.schemas import EvidenceSpan, ReviewRequest, RunResponse, VerifyRequest

ROOT = Path(__file__).resolve().parents[3]


def fixture_run():
    return json.loads((ROOT / "contracts/fixtures/mock_run.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("text", ["", " \n\t", "a" * 1501, "bad\0input", 123, None])
def test_invalid_claims(text):
    with pytest.raises(ValidationError):
        VerifyRequest(text=text)


def test_claim_limit_and_original_whitespace():
    assert len(VerifyRequest(text="a" * 1500).text) == 1500
    assert VerifyRequest(text=" claim ").text == " claim "


def test_fixture_contract_and_synthetic_source_integrity():
    run = RunResponse.model_validate(fixture_run())
    source = json.loads((ROOT / "contracts/fixtures/synthetic_source.json").read_text())
    assert run.corpus_sha256 == hashlib.sha256(source["raw_text"].encode()).hexdigest()
    assert {r.machine_verdict.value for r in run.atomic_results} == {
        "SUPPORTED",
        "CONTRADICTED",
        "INSUFFICIENT_EVIDENCE",
        "NEEDS_REVIEW",
    }
    for result in run.atomic_results:
        for span in result.evidence:
            assert span.quote == source["raw_text"][span.start : span.end]
            assert span.canonical_section_id == source["canonical_section_id"]
            assert str(span.source_url) == source["source_url"]


@pytest.mark.parametrize(
    "change",
    [
        {"verified": False},
        {"end": 999},
        {"start": -1},
        {"retrieval_method": "reference_hop"},
        {
            "retrieval_path": [
                {
                    "from_section_id": "A",
                    "to_section_id": "B",
                    "reference_label": "demo",
                    "verified": True,
                }
            ]
        },
    ],
)
def test_invalid_span_contracts(change):
    data = fixture_run()["atomic_results"][0]["evidence"][0]
    data.update(change)
    with pytest.raises(ValidationError):
        EvidenceSpan.model_validate(data)


@pytest.mark.parametrize("mutation", ["edition", "order", "duplicates", "claims", "time", "review"])
def test_invalid_run_contracts(mutation):
    data = fixture_run()
    if mutation == "edition":
        data["atomic_results"][0]["evidence"][0]["document_version"] = "different"
    elif mutation == "order":
        data["atomic_results"][0]["ordinal"] = 1
    elif mutation == "duplicates":
        data["atomic_results"][1]["result_id"] = data["atomic_results"][0]["result_id"]
    elif mutation == "claims":
        data["atomic_results"] *= 2
    elif mutation == "time":
        data["completed_at"] = "2020-01-01T00:00:00Z"
    else:
        data["atomic_results"][3]["needs_review"] = False
    with pytest.raises(ValidationError):
        RunResponse.model_validate(data)


def test_unicode_offsets_are_code_points():
    data = copy.deepcopy(fixture_run()["atomic_results"][0]["evidence"][0])
    data.update(quote="A😀é", start=2, end=5)
    assert EvidenceSpan.model_validate(data).end == 5


def test_review_limits_and_extra_fields():
    ReviewRequest(final_verdict="SUPPORTED", note="a" * 1000)
    for payload in [
        {"final_verdict": "TRUE", "note": "demo"},
        {"final_verdict": "SUPPORTED", "note": "a" * 1001},
        {"final_verdict": "SUPPORTED", "note": "demo", "machine_verdict": "SUPPORTED"},
    ]:
        with pytest.raises(ValidationError):
            ReviewRequest.model_validate(payload)

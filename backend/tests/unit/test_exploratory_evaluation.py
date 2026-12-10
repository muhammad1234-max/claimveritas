"""Synthetic AI-only protocol cases; never human annotations or real benchmark results."""

from copy import deepcopy

import pytest

from app.evaluation import ai_assisted as ai
from app.evaluation import exploratory as ex
from app.evaluation.annotations import validate_frozen
from app.evaluation.benchmark import digest
from app.evaluation.metrics import summarize
from app.evaluation.records import model_input
from tests.evaluation_support import candidates, snapshot
from tests.unit.test_ai_assisted_evaluation import synthetic


@pytest.fixture(scope="module")
def setup():
    d, source = candidates(), snapshot()
    forms, _ = synthetic(d, source)
    a, b = forms[:2]
    rows = deepcopy(a["cases"])
    for row in rows:
        row.update(adjudication_action="accept_agreement", adjudication_note="Synthetic AI-only.")
        row["uncertainty"] = "Synthetic uncertainty; no human validation."
    record = dict(
        protocol=ex.PROTOCOL,
        role="ai_source_adjudication",
        annotation_origin=ex.ADJUDICATION_ORIGIN,
        adjudicator_model_identity="current_codex_assistant_exact_model_not_exposed",
        dataset_sha256=digest(d),
        source_sha256=d["source_sha256"],
        completed_at="2026-12-04T01:00:00Z",
        reviewed_ai_form_sha256=[digest(a), digest(b)],
        human_source_inspection=False,
        cases=rows,
    )
    adoption = dict(
        protocol=ex.PROTOCOL,
        dataset_sha256=digest(d),
        authority="project_owner_explicit_chat_instruction",
        recorded_at="2026-12-04T00:00:00Z",
        owner_authorized_method_and_candidate=True,
        human_source_inspection_attested=False,
        paid_execution_authorized=False,
    )
    return d, source, a, b, record, adoption


def test_exploratory_roundtrip_has_no_human_validation_or_spending_permission(setup):
    d, source, a, b, record, adoption = setup
    result = ex.freeze(d, a, b, record, adoption, source)
    assert validate_frozen(result, source) == result
    assert result["human_validated"] is False
    assert result["independently_human_generated"] is False
    assert result["reference_provenance"] == ex.PROVENANCE
    assert result["candidate_adoption"]["paid_execution_authorized"] is False
    assert result["annotations"][:2] == [a, b]
    assert summarize(result["cases"], [], labelled=True)["accuracy"]["total"] == 20
    assert all(model_input(c) == {"text": c["claim"]} for c in result["cases"])
    with pytest.raises(ValueError):
        ai.validate_frozen(result, source)


@pytest.mark.parametrize(
    "field",
    [
        "human_source_inspection",
        "human_source_inspection_attested",
        "paid_execution_authorized",
        "owner_authorized_method_and_candidate",
        "raw_quote",
        "reference",
        "group",
        "identity",
        "same_family",
        "review_binding",
        "timestamp",
    ],
)
def test_exploratory_fail_closed_and_no_human_protocol_bypass(setup, field):
    d, source, a, b, record, adoption = deepcopy(setup)
    if field == "human_source_inspection":
        record[field] = True
    elif field in ("human_source_inspection_attested", "paid_execution_authorized"):
        adoption[field] = True
    elif field == "owner_authorized_method_and_candidate":
        adoption[field] = False
    elif field == "raw_quote":
        record["cases"][0]["source_evidence"][0]["end"] = 100000000
    elif field == "reference":
        record["cases"][10]["reference_ids"] = ["0" * 64]
    elif field == "group":
        record["cases"][10]["evidence_groups"] = []
    elif field == "identity":
        record["adjudicator_model_identity"] = "fictional independent human"
    elif field == "same_family":
        b["reviewer_identity"]["model_family"] = a["reviewer_identity"]["model_family"]
    elif field == "review_binding":
        record["reviewed_ai_form_sha256"] = ["0" * 64, "1" * 64]
    else:
        record["completed_at"] = "2026-12-01T00:00:00Z"
    with pytest.raises(ValueError):
        ex.freeze(d, a, b, record, adoption, source)


def test_recomputed_checksum_cannot_relabel_ai_references_as_human_validated(setup):
    d, source, a, b, record, adoption = setup
    frozen = ex.freeze(d, a, b, record, adoption, source)
    frozen["human_validated"] = True
    frozen["benchmark_sha256"] = digest(
        {k: v for k, v in frozen.items() if k != "benchmark_sha256"}
    )
    with pytest.raises(ValueError):
        validate_frozen(frozen, source)

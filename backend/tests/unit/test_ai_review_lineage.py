"""Synthetic batch lineage only; no real reviewer/owner judgments are generated."""

from copy import deepcopy

import pytest

from app.evaluation import ai_assisted as ai
from app.evaluation.annotations import validate_frozen
from app.evaluation.benchmark import digest
from app.evaluation.metrics import summarize
from tests.evaluation_support import candidates, snapshot
from tests.unit.test_ai_assisted_evaluation import synthetic


@pytest.fixture(scope="module")
def setup():
    source = snapshot()
    parent = candidates()
    old, _ = synthetic(parent, source)
    current = deepcopy(parent)
    current["version"] = "SYNTHETIC-lineage-test-only"
    current["parent_candidate_sha256"] = digest(parent)
    ids = ["CV-03", "CV-14", "CV-16"]
    for c in current["cases"]:
        if c["id"] in ids:
            c["claim"] += " (SYNTHETIC test revision)"
    fresh = []
    bundles = []
    for i, role in enumerate(ai.ROLES[:2]):
        fragment = deepcopy(old[i])
        fragment["dataset_sha256"] = digest(current)
        fragment["completed_at"] = "2026-12-04T01:00:00Z"
        fragment["reviewer_identity"]["context_id"] += "-delta"
        fragment["reviewer_identity"]["model"] += "-new-batch"
        fragment["cases"] = [r for r in fragment["cases"] if r["id"] in ids]
        for row in fragment["cases"]:
            row["claim"] = next(c["claim"] for c in current["cases"] if c["id"] == row["id"])
        fresh.append(fragment)
        bundles.append(
            ai.consolidate(
                current, parent, old[i], fragment, role, source, ids, ["a" * 64, "b" * 64]
            )
        )
    return source, parent, current, old, fresh, bundles


def test_actual_original_batch_headers_and_rows_are_preserved(setup):
    source, _, d, old, fresh, bundles = setup
    for i, role in enumerate(ai.ROLES[:2]):
        f = bundles[i]
        assert ai.validate_form(d, f, role, source) == f
        assert f["batches"][0]["form"] == old[i]
        assert f["batches"][1]["form"] == fresh[i]
        assert len(f["cases"]) == 20
        assert "reviewer_identity" not in f and "completed_at" not in f
        assert ai.case_header(f, "CV-01") == old[i]
        assert ai.case_header(f, "CV-03") == fresh[i]
        assert sum(a["batch"] == 0 for a in f["assignments"]) == 17
    result = ai.compare(d, *bundles, source)
    assert result["different_model_families_reported"] is True
    assert result["case_reviewer_identities"]["CV-01"][0] == old[0]["reviewer_identity"]


@pytest.mark.parametrize(
    "problem",
    [
        "row",
        "hash",
        "batch",
        "source",
        "parent",
        "claim",
        "context",
        "assignment",
        "extra_fragment",
        "declared_cases",
        "raw_hash",
        "target",
        "original_claim",
    ],
)
def test_lineage_tampering_rejected(setup, problem):
    source, _, d, _, _, bundles = setup
    f = deepcopy(bundles[0])
    if problem == "row":
        f["cases"][0]["note"] = "substituted judgment"
    elif problem == "hash":
        f["assignments"][0]["original_row_sha256"] = "0" * 64
    elif problem == "batch":
        f["assignments"][2]["batch"] = 0
    elif problem == "source":
        f["batches"][0]["candidate_dataset"]["source_sha256"] = "0" * 64
    elif problem == "parent":
        d = dict(d, parent_candidate_sha256="0" * 64)
        f["dataset_sha256"] = digest(d)
    elif problem == "claim":
        f["batches"][1]["form"]["cases"][0]["claim"] = "wrong claim"
    elif problem == "context":
        f["batches"][1]["form"]["reviewer_identity"]["context_id"] = f["batches"][0]["form"][
            "reviewer_identity"
        ]["context_id"]
    elif problem == "assignment":
        f["assignments"][1] = deepcopy(f["assignments"][0])
    elif problem == "extra_fragment":
        f["batches"][1]["form"]["cases"].append(deepcopy(f["cases"][0]))
    elif problem == "declared_cases":
        f["batches"][1]["case_ids"] = ["CV-03", "CV-03", "CV-16"]
    elif problem == "raw_hash":
        f["batches"][0]["raw_file_sha256"] = "not-a-hash"
    elif problem == "target":
        f["batches"][1]["candidate_dataset"]["version"] = "wrong version"
    elif problem == "original_claim":
        f["batches"][0]["candidate_dataset"]["cases"][0]["claim"] = "wrong original"
    with pytest.raises(ValueError):
        ai.validate_form(d, f, "ai_reviewer_a", source)


def test_fragments_require_explicit_ids_and_do_not_impersonate_full_reviews(setup):
    source, _, d, _, fresh, _ = setup
    raw = deepcopy(fresh[0])
    for row in raw["cases"]:
        for span in row["source_evidence"]:
            section = next(s for s in source["sections"] if s["id"] == span["section_id"])
            span["quote"] = section["raw_text"][span["start"] : span["end"]]
            span["start"] = span["end"] = None
    form = ai.normalize_submission(
        d, raw, "ai_reviewer_a", source, "synthetic prompt", case_ids=["CV-03", "CV-14", "CV-16"]
    )
    assert [r["id"] for r in form["cases"]] == ["CV-03", "CV-14", "CV-16"]
    assert raw["cases"][0]["source_evidence"][0]["start"] is None
    with pytest.raises(ValueError):
        ai.validate_form(d, form, "ai_reviewer_a", source)
    with pytest.raises(ValueError):
        ai.normalize_submission(d, raw, "ai_reviewer_a", source, "synthetic prompt")


def test_context_independence_checked_across_all_batches(setup):
    source, _, d, _, _, bundles = setup
    a, b = deepcopy(bundles)
    b["batches"][1]["form"]["reviewer_identity"]["context_id"] = a["batches"][0]["form"][
        "reviewer_identity"
    ]["context_id"]
    with pytest.raises(ValueError, match="distinct review contexts"):
        ai.compare(d, a, b, source)


@pytest.mark.parametrize("problem", ["missing_row", "raw_bindings"])
def test_consolidation_checks_inputs_before_extracting_rows(setup, problem):
    source, parent, d, old, fragments, _ = setup
    fragment = deepcopy(fragments[0])
    hashes = ["a" * 64, "b" * 64]
    if problem == "missing_row":
        fragment["cases"].pop()
    else:
        hashes.pop()
    with pytest.raises(ValueError):
        ai.consolidate(
            d,
            parent,
            old[0],
            fragment,
            "ai_reviewer_a",
            source,
            ["CV-03", "CV-14", "CV-16"],
            hashes,
        )


def test_mixed_families_not_falsely_reported_as_all_same_or_different(setup):
    source, _, d, _, _, bundles = setup
    a, b = deepcopy(bundles)
    b["batches"][1]["form"]["reviewer_identity"]["model_family"] = a["batches"][1]["form"][
        "reviewer_identity"
    ]["model_family"]
    result = ai.compare(d, a, b, source)
    assert result["model_family_comparison_status"] == "mixed_reported"
    assert result["different_model_families_reported"] is False


def test_freeze_scorer_roundtrip_with_explicit_synthetic_owner_and_no_bypass(setup):
    source, _, d, _, _, bundles = setup
    forms, approval = synthetic(d, source)
    owner = forms[2]
    owner["completed_at"] = "2026-12-04T02:00:00Z"
    owner["reviewed_ai_form_sha256"] = [digest(f) for f in bundles]
    for row, original in zip(owner["cases"], bundles[0]["cases"], strict=True):
        row.update(deepcopy(original))
        row.update(adjudication_action="accept_agreement", adjudication_note="Synthetic only.")
    frozen = ai.freeze(d, *bundles, owner, approval, source)
    assert validate_frozen(frozen, source) == frozen
    result = summarize(frozen["cases"], [], labelled=True)
    assert result is not None
    assert frozen["reference_provenance"] == ai.PROVENANCE
    for row in owner["cases"]:
        row["source_inspected"] = None
    with pytest.raises(ValueError, match="actual human source inspection"):
        ai.freeze(d, *bundles, owner, approval, source)
    with pytest.raises(ValueError):
        ai.validate_form(d, bundles[0], "owner_adjudicator", source)


def test_owner_time_must_follow_every_originating_batch(setup):
    source, _, d, _, _, bundles = setup
    forms, approval = synthetic(d, source)
    owner = forms[2]
    owner["reviewed_ai_form_sha256"] = [digest(f) for f in bundles]
    with pytest.raises(ValueError, match="cannot precede"):
        ai.freeze(d, *bundles, owner, approval, source)

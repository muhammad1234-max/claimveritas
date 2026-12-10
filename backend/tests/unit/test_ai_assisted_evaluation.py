"""SYNTHETIC in-memory protocol fixtures, never actual AI reviews/human approvals."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from app.evaluation import ai_assisted as ai
from app.evaluation.annotations import freeze_reviewed, validate_form, validate_frozen
from app.evaluation.benchmark import digest
from app.evaluation.metrics import summarize
from app.evaluation.records import model_input
from tests.evaluation_support import candidates, snapshot, synthetic_forms


@pytest.fixture(scope="module")
def source():
    return snapshot()


def synthetic(dataset, source):
    legacy = synthetic_forms(dataset, source)
    forms = []
    for i, role in enumerate(ai.ROLES):
        form = ai.blank(dataset, role)
        form["completed_at"] = "2026-12-04T00:00:00Z"
        for target, row in zip(form["cases"], legacy[i]["cases"], strict=True):
            target.update(deepcopy(row))
            if i == 2:
                target.update(human_approved=True, source_inspected=True)
        if i < 2:
            form.update(
                reviewer_identity=dict(
                    provider="synthetic-test",
                    model=f"test-{i}",
                    model_family=f"synthetic-{i}",
                    context_id=f"test-context-{i}",
                ),
                separate_context_confirmed=True,
                blind_to_other_review=True,
                blind_to_application_predictions=True,
                frozen_sources_supplied=True,
                prompt_sha256="a" * 64,
                raw_submission_sha256="b" * 64,
            )
        else:
            form.update(
                human_adjudicator="SYNTHETIC-test-owner-not-a-person",
                reviewed_ai_form_sha256=[digest(f) for f in forms],
            )
        forms.append(form)
    approval = dict(
        dataset_sha256=digest(dataset),
        owner=forms[2]["human_adjudicator"],
        approved=True,
        approved_at="2026-12-04T00:00:00Z",
    )
    return forms, approval


def test_original_protocol_remains_strict_and_byte_equivalent_derivation(source):
    d = candidates()
    old = synthetic_forms(d, source)
    frozen = freeze_reviewed(d, *old, source)
    assert validate_frozen(frozen, source) == frozen
    forms, approval = synthetic(d, source)
    with pytest.raises(ValueError):
        validate_form(d, forms[0], "reviewer_a", source)
    with pytest.raises(ValueError):
        freeze_reviewed(d, *forms, source)
    new = ai.freeze(d, *forms, approval, source)
    assert validate_frozen(new, source) == new
    assert new["independently_human_generated"] is False
    assert new["reference_provenance"] == ai.PROVENANCE
    for a, b in zip(frozen["cases"], new["cases"], strict=True):
        assert {k: v for k, v in a.items() if k != "annotation_status"} == {
            k: v for k, v in b.items() if k != "annotation_status"
        }


@pytest.mark.parametrize("role", ai.ROLES)
def test_all_actual_blank_forms_fail_without_fabricated_declarations(source, role):
    d = candidates()
    blank = ai.blank(d, role)
    assert all(c["verdict"] is None for c in blank["cases"])
    assert "human_authored" not in blank and "no_model_generated_gold" not in blank
    assert all("bucket" not in c and "proposed_verdict" not in c for c in blank["cases"])
    with pytest.raises(ValueError):
        ai.validate_form(d, blank, role, source)


@pytest.mark.parametrize(
    "fault",
    [
        "one_approval",
        "one_inspection",
        "review_hash",
        "adoption",
        "early",
        "path",
        "span",
        "category",
        "action",
        "context",
        "blindness",
    ],
)
def test_false_missing_or_inconsistent_provenance_is_rejected(source, fault):
    d = candidates()
    forms, approval = synthetic(d, source)
    if fault == "one_approval":
        forms[2]["cases"][-1]["human_approved"] = False
    elif fault == "one_inspection":
        forms[2]["cases"][0]["source_inspected"] = None
    elif fault == "review_hash":
        forms[2]["reviewed_ai_form_sha256"] = ["x", "y"]
    elif fault == "adoption":
        approval["approved"] = None
    elif fault == "early":
        forms[2]["completed_at"] = "2026-01-01T00:00:00Z"
    elif fault == "path":
        forms[2]["cases"][10]["reference_ids"] = ["unreviewed-edge"]
    elif fault == "span":
        forms[2]["cases"][0]["source_evidence"][0]["end"] = 999999
    elif fault == "category":
        forms[2]["cases"][10].update(
            requires_cross_reference=False,
            genuine_multi_hop=False,
            reference_ids=[],
            adjudication_action="correct_agreement",
        )
    elif fault == "action":
        forms[2]["cases"][0]["adjudication_note"] = ""
    elif fault == "context":
        forms[1]["reviewer_identity"]["context_id"] = forms[0]["reviewer_identity"]["context_id"]
    elif fault == "blindness":
        forms[1]["blind_to_other_review"] = False
    with pytest.raises(ValueError):
        ai.freeze(d, *forms, approval, source)


def test_same_family_is_disclosed_not_falsely_independent(source):
    d = candidates()
    forms, approval = synthetic(d, source)
    forms[1]["reviewer_identity"]["model_family"] = forms[0]["reviewer_identity"]["model_family"]
    forms[2]["reviewed_ai_form_sha256"] = [digest(f) for f in forms[:2]]
    frozen = ai.freeze(d, *forms, approval, source)
    assert not frozen["reviewer_comparison"]["different_model_families_reported"]
    assert frozen["limitations"] == ai.LIMITATIONS


def test_unknown_family_does_not_count_as_a_different_family(source):
    d = candidates()
    forms, _ = synthetic(d, source)
    forms[0]["reviewer_identity"]["model_family"] = "unknown"
    comparison = ai.compare(d, *forms[:2], source)
    assert comparison["model_family_comparison_status"] == "unknown"
    assert not comparison["different_model_families_reported"]


def test_ai_negative_path_qualification_is_preserved_but_cannot_freeze_as_gold(source):
    d = candidates()
    forms, approval = synthetic(d, source)
    row = forms[0]["cases"][10]
    row.update(
        genuine_multi_hop=False,
        reference_ids=[],
        why_single_provision_insufficient="SYNTHETIC: multiple provisions; audited route rejected.",
    )
    ai.validate_form(d, forms[0], ai.ROLES[0], source)
    forms[2]["reviewed_ai_form_sha256"] = [digest(f) for f in forms[:2]]
    forms[2]["cases"][10].update(
        deepcopy(row),
        human_approved=True,
        source_inspected=True,
        adjudication_action="resolve_disagreement",
        adjudication_note="Synthetic owner response, not actual gold.",
    )
    with pytest.raises(ValueError, match="Multi-hop"):
        ai.freeze(d, *forms, approval, source)
    forms[2]["cases"][10].update(
        deepcopy(forms[1]["cases"][10]),
        human_approved=True,
        source_inspected=True,
        adjudication_action="resolve_disagreement",
        adjudication_note="Synthetic explicit qualification decision.",
    )
    assert ai.freeze(d, *forms, approval, source)["status"] == "frozen"


def test_negative_candidate_still_rejects_unreviewed_edges_and_missing_premises(source):
    d = candidates()
    forms, _ = synthetic(d, source)
    row = forms[0]["cases"][10]
    row.update(genuine_multi_hop=False, reference_ids=["not-audited"])
    with pytest.raises(ValueError):
        ai.validate_form(d, forms[0], ai.ROLES[0], source)
    row.update(reference_ids=[], evidence_groups=[])
    with pytest.raises(ValueError):
        ai.validate_form(d, forms[0], ai.ROLES[0], source)


def test_import_calculates_source_offsets_without_changing_judgments(source):
    d = candidates()
    forms, _ = synthetic(d, source)
    raw = deepcopy(forms[0])
    before = deepcopy(raw)
    sections = {s["id"]: s for s in source["sections"]}
    for c in raw["cases"]:
        for span in c["source_evidence"]:
            span["quote"] = sections[span["section_id"]]["raw_text"][span["start"] : span["end"]]
    normalized = ai.normalize_submission(d, raw, ai.ROLES[0], source, "Synthetic offline prompt")
    assert normalized["cases"] == before["cases"]
    assert raw["cases"][0]["source_evidence"][0].get("quote")  # no mutation
    raw["cases"][0]["source_evidence"][0]["quote"] = "SYNTHETIC fabricated source passage"
    with pytest.raises(ValueError, match="source-span rejected"):
        ai.normalize_submission(d, raw, ai.ROLES[0], source, "test")


def test_frozen_tampering_or_caller_relabeled_provenance_cannot_pass(source):
    d = candidates()
    forms, approval = synthetic(d, source)
    f = ai.freeze(d, *forms, approval, source)
    f["independently_human_generated"] = True
    f["benchmark_sha256"] = digest({k: v for k, v in f.items() if k != "benchmark_sha256"})
    with pytest.raises(ValueError):
        validate_frozen(f, source)


def test_existing_metrics_and_claim_only_projection_do_not_depend_on_protocol(source):
    d = candidates()
    forms, approval = synthetic(d, source)
    f = ai.freeze(d, *forms, approval, source)
    for case in f["cases"]:
        assert model_input(case) == {"text": case["claim"]}
    m = summarize(f["cases"], [], labelled=True)
    assert m["accuracy"]["total"] == 20 and m["accuracy"]["count"] == 0
    assert m["confusion_matrix"]["SUPPORTED"]["FAILED"] > 0


def test_readable_comparison_requires_human_action_and_shows_source(source):
    import importlib.util

    path = Path(__file__).resolve().parents[3] / "scripts/ai_review.py"
    spec = importlib.util.spec_from_file_location("ai_review_cli", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    d = candidates()
    forms, _ = synthetic(d, source)
    md = module.report(d, *forms[:2], source)
    assert all(c["id"] in md for c in d["cases"])
    assert "HUMAN APPROVAL PENDING" in md and "Original verified source slices" in md
    assert not ai.blank(d, ai.ROLES[2])["cases"][0]["human_approved"]
    assert json.loads(json.dumps(forms[0])) == forms[0]


def test_exact_quote_without_offsets_is_calculated_and_mismatch_rejected(source):
    d = candidates()
    forms, _ = synthetic(d, source)
    raw = deepcopy(forms[0])
    span = raw["cases"][0]["source_evidence"][0]
    original = dict(span)
    section = next(s for s in source["sections"] if s["id"] == span["section_id"])
    span.update(quote=section["raw_text"][span["start"] : span["end"]], start=None, end=None)
    result = ai.normalize_submission(d, raw, ai.ROLES[0], source, "synthetic prompt")
    assert result["cases"][0]["source_evidence"][0] == original
    span.update(start=original["start"] + 1, end=original["end"])
    with pytest.raises(ValueError):
        ai.normalize_submission(d, raw, ai.ROLES[0], source, "synthetic prompt")


def test_hosted_batch_accepts_new_frozen_provenance_but_creates_no_grant(source):
    import shutil
    from uuid import uuid4

    from app.evaluation.runner import prepare_batch
    from tests.g2_support import ROOT

    d = candidates()
    forms, approval = synthetic(d, source)
    frozen = ai.freeze(d, *forms, approval, source)
    # Windows sandbox temp prefixes can exceed MAX_PATH with durable journal names.
    tmp_path = ROOT / "artifacts/final-mvp-ai-protocol-test" / uuid4().hex[:8]
    tmp_path.mkdir(parents=True)
    shutil.copytree(ROOT / "data", tmp_path / "data")
    code = tmp_path / "backend/app"
    code.mkdir(parents=True)
    (code / "__init__.py").write_text('"""Synthetic allocation fixture only."""')
    p = prepare_batch(
        tmp_path,
        frozen,
        ["CV-01"],
        max_micro_usd=200000,
        max_run_micro_usd=200000,
        max_requests=6,
        max_tokens=60000,
        max_run_tokens=60000,
    )
    directory = tmp_path / "artifacts/openai-sessions" / p.session_id
    assert (directory / "authorization-required.json").exists()
    assert not (directory / "owner-approval.json").exists()
    assert not (directory / "requests").exists()


def test_prepared_packets_are_blind_and_share_exact_frozen_source(source):
    import importlib.util
    from uuid import uuid4
    from zipfile import ZipFile

    from tests.g2_support import ROOT

    spec = importlib.util.spec_from_file_location(
        "ai_review_packets", ROOT / "scripts/ai_review.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    target = ROOT / "artifacts/final-mvp-ai-protocol-test" / uuid4().hex[:8]
    module.prepare(candidates(), source, target / "forms", target / "packets")
    for role in ai.ROLES[:2]:
        with ZipFile(target / f"packets/{role}-blind.zip") as z:
            assert not any("candidate" in n or "adjudicator" in n for n in z.namelist())
            peer = ai.ROLES[1] if role == ai.ROLES[0] else ai.ROLES[0]
            assert not any(peer in n for n in z.namelist())
            claims = json.loads(z.read("claims.json"))
            assert len(claims["cases"]) == 20
            assert all(set(c) == {"id", "claim"} for c in claims["cases"])
            form = json.loads(z.read(f"{role}.json"))
            assert all(c["verdict"] is None for c in form["cases"])
            assert (
                z.read("data/parsed/sections.json")
                == (ROOT / "data/parsed/sections.json").read_bytes()
            )


def test_read_only_scorer_exports_ai_assisted_provenance(source, tmp_path, monkeypatch):
    import importlib.util
    import sys

    import sqlalchemy

    from tests.g2_support import ROOT

    d = candidates()
    forms, approval = synthetic(d, source)
    frozen = ai.freeze(d, *forms, approval, source)
    candidate_file, index = tmp_path / "synthetic.json", tmp_path / "index.json"
    candidate_file.write_text(json.dumps(frozen))
    index.write_text("[]")
    commands = []

    class ReadOnlyConnection:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def execute(self, sql):
            commands.append(str(sql))

    class FakeEngine:
        def connect(self):
            return ReadOnlyConnection()

        def dispose(self):
            pass

    monkeypatch.setattr(sqlalchemy, "create_engine", lambda *a, **k: FakeEngine())
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "evaluate.py",
            "score",
            "--dataset",
            str(candidate_file),
            "--records",
            str(index),
            "--output",
            str(tmp_path / "report"),
        ],
    )
    spec = importlib.util.spec_from_file_location("ai_scoring_test", ROOT / "scripts/evaluate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.main()
    result = json.loads((tmp_path / "report/summary.json").read_text())
    assert result["reference_provenance"] == ai.PROVENANCE
    assert result["independently_human_generated"] is False
    assert result["reference_limitations"] == ai.LIMITATIONS
    assert result["accuracy"]["total"] == 20 and result["accuracy"]["count"] == 0
    assert commands == ["SET TRANSACTION READ ONLY", "SET LOCAL statement_timeout='5s'"]

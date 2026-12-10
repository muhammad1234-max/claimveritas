"""Local reviewer assistance only; no completed human reviews are simulated or saved."""

import importlib.util
import json
from copy import deepcopy

import pytest

from app.evaluation.annotations import template
from tests.evaluation_support import candidates, snapshot
from tests.g2_support import ROOT

spec = importlib.util.spec_from_file_location(
    "annotation_review", ROOT / "scripts/annotation_review.py"
)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


@pytest.fixture(scope="module")
def source():
    return snapshot()


@pytest.mark.parametrize("role", ("reviewer_a", "reviewer_b", "adjudicator"))
def test_blank_packet_check_is_not_completed_review_validation(source, role):
    dataset = candidates()
    form = template(dataset, role)
    before = deepcopy(form)
    result = helper.check_form(dataset, source, form, role, blank=True)
    assert result["state"] == "blank_template_only_not_human_gold"
    with pytest.raises(ValueError, match="identity"):
        helper.check_form(dataset, source, form, role)
    assert form == before


@pytest.mark.parametrize("fault", ("missing", "extra", "claim", "role", "version"))
def test_changed_blank_packet_is_rejected_without_filling_judgments(source, fault):
    dataset = candidates()
    form = template(dataset, "reviewer_a")
    if fault == "missing":
        form["cases"].pop()
    elif fault == "extra":
        form["cases"][0]["proposed_label"] = "UNVERIFIED"
    elif fault == "claim":
        form["cases"][0]["claim"] += " altered"
    elif fault == "role":
        form["role"] = "reviewer_b"
    else:
        form["dataset_sha256"] = "wrong"
    with pytest.raises(ValueError, match="untouched blank"):
        helper.check_form(dataset, source, form, "reviewer_a", blank=True)


def test_full_source_and_span_retain_unicode_offsets_and_provenance(source):
    section = next(s for s in source["sections"] if "\u00a0" in s["raw_text"])
    result = helper.source_view(source, section["id"])
    assert result["raw_text"] == section["raw_text"]
    assert result["scope"] == "local_frozen_source_not_database_citation"
    start = section["raw_text"].index("\u00a0")
    end = min(start + 25, len(section["raw_text"]))
    result = helper.source_view(source, section["id"], start=start, end=end)
    assert result["quote"] == section["raw_text"][start:end]
    assert result["matched_original_slice"] is True
    assert result["section_sha256"] == section["raw_sha256"]
    assert "verified" not in result


@pytest.mark.parametrize(
    "proposal",
    [dict(start=-1, end=3), dict(start=0), dict(start=True, end=3), dict(text="FABRICATED STRING")],
)
def test_invalid_source_spans_are_rejected(source, proposal):
    with pytest.raises(ValueError, match="G4 source-span"):
        helper.source_view(source, source["sections"][0]["id"], **proposal)


def test_wrong_attribution_and_off_by_one_text_rejected(source):
    with pytest.raises(ValueError, match="Unknown"):
        helper.source_view(source, "unknown")
    section = next(s for s in source["sections"] if "shall" in s["raw_text"])
    start = section["raw_text"].index("shall")
    with pytest.raises(ValueError, match="text_mismatch"):
        helper.source_view(source, section["id"], start=start, end=start + 4, text="shall")


def test_neutral_full_index_and_read_only_blank_cli(source, capsys, tmp_path):
    # A blind packet has no candidates.json or proposed answers at all.
    assert (
        helper.main(["--dataset", str(tmp_path / "absent-private-dataset.json"), "sections"]) == 0
    )
    result = json.loads(capsys.readouterr().out)
    assert len(result["sections"]) == 347
    assert all(set(r) == {"section_id", "parent_label", "code_points"} for r in result["sections"])
    form = tmp_path / "blank.json"
    form.write_text(json.dumps(template(candidates(), "reviewer_a")), encoding="utf-8")
    before = form.read_bytes()
    assert helper.main(["check", "reviewer_a", str(form), "--blank"]) == 0
    assert json.loads(capsys.readouterr().out)["state"] == "blank_template_only_not_human_gold"
    assert helper.main(["check", "reviewer_a", str(form)]) == 1
    rejection = json.loads(capsys.readouterr().out)
    assert rejection["error"] == "annotation_check_failed"
    assert "identity required" in rejection["detail"]
    assert form.read_bytes() == before


def test_malformed_local_file_does_not_echo_rejected_content(tmp_path, capsys):
    form = tmp_path / "invalid.json"
    form.write_text("SECRET-REJECTED-TEXT {", encoding="utf-8")
    assert helper.main(["check", "reviewer_a", str(form)]) == 1
    output = capsys.readouterr().out
    assert "SECRET-REJECTED-TEXT" not in output
    assert "Traceback" not in output

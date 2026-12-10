"""G1 eligibility checks; these do not implement database ingestion or traversal."""

import copy
import json
from pathlib import Path

import pytest

from app.ingestion.references import apply_review, extract_references

DATA = Path(__file__).resolve().parents[3] / "data"


def read(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def test_diagnostics_and_unreviewed_occurrences_are_not_verified_edges():
    sections = {s["id"] for s in read("parsed/sections.json")}
    edges = read("parsed/references.json")
    diagnostics = read("parsed/diagnostics.json")["unresolved_references"]
    audit = read("qa/source_review.json")
    assert len(diagnostics) == 57
    assert all(e["verified"] is False and "to_section_id" not in e for e in diagnostics)
    assert all(e["to_section_id"] in sections and "reason" not in e for e in edges)
    verified = {
        (e["from_section_id"].split(":")[-1], e["target_label"], e["start"], e["mention"])
        for e in edges
        if e["verified"]
    }
    reviewed = {(r["from"], r["to"], r["start"], r["mention"]) for r in audit["references"]}
    assert verified == reviewed
    assert sum(not e["verified"] for e in edges) == 112


def test_review_refuses_to_promote_unresolved_diagnostics():
    diagnostics = read("parsed/diagnostics.json")["unresolved_references"]
    before = copy.deepcopy(diagnostics)
    audit = read("qa/source_review.json")
    # Even a matching explicit review entry cannot turn a diagnostic into an edge.
    entry = diagnostics[0]
    audit["references"] = [
        {
            "from": entry["from_section_id"].split(":")[-1],
            "to": entry["target_label"],
            "start": entry["start"],
            "mention": entry["mention"],
            "note": "Rejected test input",
        }
    ]
    with pytest.raises(ValueError, match="diagnostics are excluded"):
        apply_review(diagnostics, audit, audit["source_sha256"])
    assert diagnostics == before


@pytest.mark.parametrize("point", ["1", "4"])
def test_external_point_reference_cannot_resolve_to_same_numbered_local_article(point):
    text = f"Article 4, point ({point}), of Regulation (EU) 2016/679."
    roots = []
    for label, raw in [("ART_3", text), ("ART_4", "Synthetic target, not corpus expansion.")]:
        roots.append(
            {
                "id": f"test:{label}",
                "canonical_label": label,
                "parent_label": None,
                "root_label": label,
                "root_start": 0,
                "root_end": len(raw),
                "raw_text": raw,
            }
        )
    edges, diagnostics = extract_references(roots, {"ART_3", "ART_4"})
    assert edges == []
    assert len(diagnostics) == 1
    assert diagnostics[0]["reason"] == "external_instrument"
    assert diagnostics[0]["target_label"] is None
    assert diagnostics[0]["verified"] is False


def test_external_definitions_are_not_local_ai_act_edges():
    external_sources = {"ART_3_POINT_27", "ART_3_POINT_28", "ART_3_POINT_62"}
    edges = read("parsed/references.json")
    diagnostics = read("parsed/diagnostics.json")["unresolved_references"]
    assert not any(e["from_section_id"].split(":")[-1] in external_sources for e in edges)
    matches = [e for e in diagnostics if e["from_section_id"].split(":")[-1] in external_sources]
    assert len(matches) == 3
    assert all(e["reason"] == "external_instrument" and not e["verified"] for e in matches)

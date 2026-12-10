import copy
import importlib.util
import json
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from app.ingestion.parser import parse_sections, parse_tree
from app.ingestion.references import ROMANS, apply_review, expand_list, extract_references
from app.ingestion.source import H, load_manifest, load_source, parse_xml, sha256, validate_identity

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"


@pytest.fixture(scope="module")
def snapshot():
    manifest = load_manifest(DATA / "source_manifest.json")
    raw = load_source(DATA, manifest)
    sections = parse_sections(raw, manifest["selected_source_ids"])
    return manifest, raw, sections


def test_manifest_identity_source_and_inventory(snapshot):
    manifest, raw, sections = snapshot
    assert manifest["celex"] == "32024R1689"
    assert manifest["edition_type"] == "original_official_journal"
    assert manifest["language"] == "eng"
    assert len(raw) == 1262391
    assert [s["id"] for s in sections] == manifest["selected_section_ids"]
    assert len({s["id"] for s in sections}) == len(sections) == 347
    assert [s["order"] for s in sections] == list(range(len(sections)))
    assert sum(s["parent_label"] is None for s in sections) == 20
    assert parse_sections(raw, list(reversed(manifest["selected_source_ids"]))) == sections


def test_every_text_hash_parent_offset_and_source_locator(snapshot):
    _, raw, sections = snapshot
    tree = validate_identity(raw)
    by_id = {e.get("id"): e for e in tree.iter() if e.get("id")}
    by_label = {s["canonical_label"]: s for s in sections}
    for section in sections:
        text = section["raw_text"]
        assert sha256(text.encode()) == section["raw_sha256"]
        root_text = by_label[section["root_label"]]["raw_text"]
        assert root_text[section["root_start"] : section["root_end"]] == text
        assert text.strip()
        node = by_id[section["source_anchor"]]
        for index in section["source_locator"]:
            node = node[index]
        assert "".join(node.itertext()) == text
        if section["parent_label"]:
            parent = by_label[section["parent_label"]]
            assert parent["root_start"] <= section["root_start"]
            assert parent["root_end"] >= section["root_end"]


def test_curated_source_samples_and_order(snapshot):
    _, _, sections = snapshot
    audit = json.loads((DATA / "qa/source_review.json").read_text(encoding="utf-8"))
    by_label = {s["canonical_label"]: s for s in sections}
    positions = []
    assert len(audit["sections"]) >= 10
    for sample in audit["sections"]:
        section = by_label[sample["label"]]
        assert section["parent_label"] == sample["parent"]
        assert section["source_anchor"] == sample["source_anchor"]
        assert (
            re.sub(r"\s+", " ", section["raw_text"])
            .strip()
            .startswith(sample["expected_beginning_for_review_only"])
        )
        positions.append(section["order"])
    assert positions == sorted(positions)


def test_ambiguous_points_are_preserved_in_parent_not_invented(snapshot):
    _, _, sections = snapshot
    by_label = {s["canonical_label"]: s for s in sections}
    assert "ART_43_P1_POINT_A" not in by_label
    assert by_label["ART_43"]["omitted_ambiguous_labels"] == [
        "ART_43_P1_POINT_A",
        "ART_43_P1_POINT_B",
    ]
    assert by_label["ART_43_P1"]["raw_text"].count("(a)") >= 2


def test_snapshot_references_are_grounded_and_reviewed(snapshot):
    manifest, _, sections = snapshot
    available = {f"ART_{n}" for n in range(1, 114)} | {"ANNEX_" + r for r in ROMANS}
    edges, unresolved = extract_references(sections, available)
    audit = json.loads((DATA / "qa/source_review.json").read_text(encoding="utf-8"))
    assert not any(e["verified"] for e in edges)
    apply_review(edges, audit, manifest["raw_sha256"])
    assert sum(e["verified"] for e in edges) == len(audit["references"]) == 12
    assert len(edges) == 124 and len(unresolved) == 57
    assert any(
        e["from_section_id"].endswith(":ART_6_P3") and e["target_label"] == "ART_6_P2"
        for e in edges
    )
    by_id = {s["id"]: s for s in sections}
    for edge in edges + unresolved:
        assert (
            by_id[edge["from_section_id"]]["raw_text"][edge["start"] : edge["end"]]
            == edge["mention"]
        )
    assert all(e["to_section_id"] in by_id for e in edges)
    assert {e["reason"] for e in unresolved} == {"outside_subset", "external_instrument"}
    altered = copy.deepcopy(audit)
    altered["source_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="another source"):
        apply_review(edges, altered, manifest["raw_sha256"])
    altered = copy.deepcopy(audit)
    altered["references"][0]["start"] += 1
    with pytest.raises(ValueError, match="missing or ambiguous"):
        apply_review(edges, altered, manifest["raw_sha256"])


def test_compact_fixture_preserves_unicode_whitespace_and_hierarchy():
    tree = parse_xml((DATA / "fixtures/structure.xhtml").read_bytes())
    sections = parse_tree(tree, ["anx_III", "art_2", "art_1"])
    by_label = {s["canonical_label"]: s for s in sections}
    assert sections[0]["canonical_label"] == "ART_1"
    point = by_label["ART_1_P1_POINT_A"]
    assert point["parent_label"] == "ART_1_P1"
    assert "Nested text" in point["raw_text"]
    assert "“quoted” term, é and 😀.\n Preserve   spaces." in by_label["ART_1_P1"]["raw_text"]
    edges, _ = extract_references(sections, {"ART_1", "ART_2", "ANNEX_III"})
    assert {(e["from_section_id"].split(":")[-1], e["target_label"]) for e in edges} == {
        ("ART_1_P1_POINT_A", "ART_2"),
        ("ART_1_P1_POINT_A", "ANNEX_III"),
        ("ART_2_P1", "ART_1_P1"),
    }
    with pytest.raises(ValueError, match="Duplicate or missing"):
        parse_tree(tree, ["art_999"])
    with pytest.raises(ValueError, match="Duplicate or missing"):
        parse_tree(tree, ["art_1", "art_1"])
    paragraph = tree.find(f".//{H}div[@id='001.001']")
    paragraph.set("id", "002.001")
    with pytest.raises(ValueError, match="another article"):
        parse_tree(tree, ["art_1"])


@pytest.mark.parametrize(
    "raw", [b"", b"<html>broken", b"<!DOCTYPE x [<!ENTITY e 'evil'>]><x>&e;</x>"]
)
def test_invalid_xml_or_entities_rejected(raw):
    with pytest.raises((ValueError, ET.ParseError)):
        validate_identity(raw)


def test_wrong_edition_or_language_rejected(snapshot):
    _, raw, _ = snapshot
    for replacement in [b"L_202401689FR.000101.fmx.xml", b"02024R1689-20260727"]:
        with pytest.raises(ValueError, match="original English"):
            validate_identity(raw.replace(b"L_202401689EN.000101.fmx.xml", replacement))


def synthetic_root(text):
    return [
        {
            "id": "doc:ART_1",
            "canonical_label": "ART_1",
            "parent_label": None,
            "root_label": "ART_1",
            "root_start": 0,
            "root_end": len(text),
            "raw_text": text,
        }
    ]


def test_reference_ranges_missing_targets_external_and_relative():
    text = (
        "Articles 2 to 4. Article 999. Article 2 of Regulation (EU) 1/2000. "
        "Articles 4 to 2. paragraph 1 of this Article. Annex XIV."
    )
    _, unresolved = extract_references(synthetic_root(text), {"ART_1", "ART_2", "ART_3", "ART_4"})
    assert {e["reason"] for e in unresolved} == {
        "outside_subset",
        "missing_target",
        "external_instrument",
        "malformed_range",
        "unresolved_subdivision",
    }
    assert expand_list("VI and VII", roman=True) == ["VI", "VII"]
    assert expand_list("2, 3 and 4") == ["2", "3", "4"]


def test_source_checksums_and_safe_paths(snapshot, tmp_path):
    manifest, raw, _ = snapshot
    config = copy.deepcopy(manifest)
    config["raw_path"] = "source.xhtml"
    path = tmp_path / "source.xhtml"
    path.write_bytes(raw + b" ")
    with pytest.raises(ValueError, match="checksum/size"):
        load_source(tmp_path, config)
    config["raw_path"] = "../outside.xhtml"
    with pytest.raises(ValueError, match="escapes"):
        load_source(tmp_path, config)


def test_missing_source_does_not_download_implicitly(snapshot, tmp_path, monkeypatch):
    manifest, _, _ = snapshot

    def forbidden(*args, **kwargs):
        raise AssertionError("Unexpected network request")

    monkeypatch.setattr("urllib.request.urlopen", forbidden)
    with pytest.raises(FileNotFoundError, match="Pinned source missing"):
        load_source(tmp_path, manifest)


def test_explicit_download_validates_before_caching(snapshot, tmp_path, monkeypatch):
    manifest, raw, _ = snapshot

    class Response:
        status = 200
        url = "https://publications.europa.eu/source"

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def read(self, limit):
            return raw

    calls = []

    def fetch(*args, **kwargs):
        calls.append(True)
        return Response()

    monkeypatch.setattr("urllib.request.urlopen", fetch)
    assert load_source(tmp_path, manifest, fetch_missing=True) == raw
    assert load_source(tmp_path, manifest, fetch_missing=True) == raw
    assert len(calls) == 1
    other = tmp_path / "wrong"
    monkeypatch.setattr(Response, "status", 202)
    with pytest.raises(ValueError, match="Unexpected download"):
        load_source(other, manifest, fetch_missing=True)
    assert not (other / manifest["raw_path"]).exists()


def test_repeat_build_is_byte_identical_and_detects_tampering(tmp_path):
    spec = importlib.util.spec_from_file_location("g1_ingest", ROOT / "scripts/ingest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    target = tmp_path / "data"
    shutil.copytree(DATA, target, ignore=shutil.ignore_patterns("candidate-*", "acquisition.json"))
    first = module.build(target)
    before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in (target / "parsed").iterdir()}
    assert module.build(target) == first
    assert module.build(target, check=True) == first
    after = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in (target / "parsed").iterdir()}
    assert before == after
    (target / "parsed/sections.json").write_text("[]")
    with pytest.raises(ValueError, match="missing or changed"):
        module.build(target, check=True)
    manifest_path = target / "source_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest.pop("reference_extractor_version")
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="Reference extractor version"):
        module.build(target, check=True)

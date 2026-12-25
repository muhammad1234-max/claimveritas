"""Dataset validation, provenance and the Phase 0 reconciliation."""

import json
import re
from collections import Counter

import pytest

from app.domains.karachi_property.zoning.citations import cite
from app.domains.karachi_property.zoning.importer import DatasetError, load_dataset
from tests.zoning_support import DATA, dataset, write_dataset


def test_all_56_phase0_rows_are_accounted_for():
    loaded = load_dataset(DATA)
    assert loaded.quarantined == []
    records = [*loaded.dataset.rules, *loaded.dataset.roads]
    phase0 = [record for record in records if record.phase0_row is not None]
    assert sorted(record.phase0_row for record in phase0) == list(range(56))
    statuses = Counter(record.verification_status for record in phase0)
    assert statuses == {"VERIFIED_TRANSCRIPTION": 51, "SOURCE_CONFLICT": 3, "REQUIRES_REVIEW": 2}
    reconciliation = loaded.manifest["phase0_reconciliation"]
    assert reconciliation["by_status"] == statuses
    assert reconciliation["imported_rows"] == 56
    assert len(loaded.dataset.roads) == 26


def test_the_manifest_counts_match_the_records():
    loaded = load_dataset(DATA)
    data, counts = loaded.dataset, loaded.manifest["counts"]
    assert counts == {
        "rules": len(data.rules),
        "superseded_rules": len(data.rules) - len(data.live_rules),
        "roads": len(data.roads),
        "documents": len(data.documents),
        "pages": len(data.pages),
        "acquisitions": len(data.acquisitions),
    }


def test_replaced_tables_are_kept_and_point_to_their_replacement():
    data = dataset()
    old = [rule for rule in data.rules if rule.superseded_by]
    assert {rule.regulation for rule in old} == {"25-2.1", "25-3.1", "25-4"}
    for rule in old:
        assert data.instrument_version(rule.superseded_by).published_on == rule.superseded_on
        assert any(new.regulation == rule.regulation for new in data.live_rules)


def test_every_new_row_records_its_source_and_status():
    data = dataset()
    for rule in data.rules:
        document = data.document(rule.document_id)
        assert document.instrument_version_id == rule.instrument_version_id
        assert rule.applicability_status and rule.verification_status and rule.source_text
    for item in data.acquisitions:
        assert item.uncertainty and item.geographic_scope and item.date_accessed
    press = [item for item in data.acquisitions if item.legal_status == "PRESS_ONLY"]
    assert press and all(item.document_id is None and item.sha256 is None for item in press)


def test_every_record_cites_a_verified_page_of_the_official_file():
    data = dataset()
    pages = {(page.document_id, page.pdf_page): page.printed_page for page in data.pages}
    for record in (*data.rules, *data.roads):
        citation = cite(data, record)
        assert citation.page_url.startswith("https://www.sbca.gos.pk/pdf/")
        assert citation.page_url.endswith(f".pdf#page={record.pdf_page}")
        assert record.printed_page.split("-")[0] == pages[record.document_id, record.pdf_page]
    # The scan repeats some pages, so printed and PDF numbers drift apart by chapter 25.
    assert pages["kbtpr-2002-sbca-scan", 250] == "250"
    assert pages["kbtpr-2002-sbca-scan", 344] == "342"


def test_applicability_is_never_confirmed_and_press_is_never_operative():
    data = dataset()
    assert {rule.applicability_status for rule in data.rules} == {"CURRENT_STATUS_UNCONFIRMED"}
    assert all(rule.effective_date is None for rule in data.rules)
    assert data.notices and not any(notice.operative for notice in data.notices)


def test_dataset_holds_no_personal_identifiers_or_local_paths():
    for path in DATA.glob("*"):
        content = path.read_text(encoding="utf-8")
        assert not re.search(r"\b\d{5}-?\d{7}-?\d\b", content), path.name  # CNIC
        assert not re.search(r"(?:\+92|\b0)3\d{2}[- ]?\d{7}\b", content), path.name  # mobile
        assert not re.search(r"[A-Za-z]:\\", content), path.name


def test_missing_values_stay_empty_instead_of_zero():
    rule = dataset().rule("kbtpr-25-3.1-2000-2999")
    assert rule.floors_printed is None and rule.upper_floors is None
    assert dataset().rule("kbtpr-25-2.1-up-to-59").front_setback is None


@pytest.mark.parametrize(
    "field,value",
    [
        ("far_value", "9"),
        ("min_area_sq_yd", "-1"),
        ("max_area_sq_yd", "5"),
        ("min_inclusive", None),
        ("pdf_page", 999),
        ("verification_status", "PROBABLY_FINE"),
        ("plot_classification", "castle"),
        ("source_text", ""),
        ("authority_id", "nobody"),
        ("surprise", 1),
    ],
)
def test_invalid_rules_are_quarantined_with_a_reason(tmp_path, field, value):
    def change(files):
        rule = next(r for r in files["rules.json"] if r["id"] == "kbtpr-25-3.1-721-999")
        rule[field] = value

    loaded = load_dataset(write_dataset(tmp_path, change))
    (item,) = loaded.quarantined
    assert item.record_id == "kbtpr-25-3.1-721-999" and item.reasons
    assert loaded.dataset.rule("kbtpr-25-3.1-721-999") is None


def test_duplicate_ids_and_roads_without_a_rule_are_quarantined(tmp_path):
    def change(files):
        files["rules.json"].append(files["rules.json"][0])
        files["roads.json"][0]["rule_id"] = "missing"

    loaded = load_dataset(write_dataset(tmp_path, change))
    assert [item.record_type for item in loaded.quarantined] == ["rule", "road"]


def test_edited_files_and_broken_sources_are_refused(tmp_path):
    write_dataset(tmp_path)
    rules = json.loads((tmp_path / "rules.json").read_text(encoding="utf-8"))
    rules[0]["far_printed"] = "1:9"
    (tmp_path / "rules.json").write_text(json.dumps(rules), encoding="utf-8")
    with pytest.raises(DatasetError, match="manifest hash"):
        load_dataset(tmp_path)

    def operative_press(files):
        files["sources.json"]["notices"][0]["operative"] = True

    with pytest.raises(DatasetError, match="invalid record"):
        load_dataset(write_dataset(tmp_path, operative_press))
    with pytest.raises(DatasetError, match="Cannot read"):
        load_dataset(tmp_path / "missing")

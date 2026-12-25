"""The validation engine on the real dataset, and on copies with one planted fault."""

import hashlib
import json
from decimal import Decimal

import pytest

from app.domains.karachi_property.zoning.importer import load_dataset
from app.domains.karachi_property.zoning.validation import (
    as_json,
    as_markdown,
    check_files,
    summary,
    validate,
)
from tests.zoning_support import DATA, write_dataset

HOUSE_ROW = "kbtpr-2023-25-2.1-200-299"
NEXT_ROW = "kbtpr-2023-25-2.1-300-399"


@pytest.fixture(scope="module")
def findings():
    return validate(load_dataset(DATA))


def of(findings, kind, *, live=True):
    return [f for f in findings if f.type == kind and f.superseded is not live]


def planted(tmp_path, change):
    """Blocking findings after `change(rules, files)`. The real dataset has none."""

    def apply(files):
        change({rule["id"]: rule for rule in files["rules.json"]}, files)

    return [
        finding
        for finding in validate(load_dataset(write_dataset(tmp_path, apply)))
        if finding.severity == "BLOCKING"
    ]


# ---- the five review items ------------------------------------------------------------


def test_industrial_unit_conflict_is_found_by_arithmetic(findings):
    found = {f.rule_ids[0]: f for f in of(findings, "UNIT_CONFLICT")}
    first = found["kbtpr-25-6-up-to-1100"]
    assert first.detection == "AUTOMATIC" and first.severity == "WARNING"
    assert first.original_values == ["1100 sq yd", "460 m²"]
    assert first.measurement.converted == "919.7401 m²"
    assert first.measurement.relative_difference_percent == Decimal("49.99")
    assert found["kbtpr-25-6-1101-2500"].original_values == ["1101 sq yd", "461 m²"]
    assert first.sources[0].pdf_page == 349


def test_house_400_unit_conflict_is_found_and_is_historical(findings):
    (old,) = of(findings, "UNIT_CONFLICT", live=False)
    assert old.rule_ids == ["kbtpr-25-2.1-400-499"]
    assert old.original_values == ["400 sq yd", "366 m²"]
    assert old.severity == "INFORMATIONAL" and "replaced this text" in old.explanation


def test_house_height_conflict_is_found_by_arithmetic(findings):
    height = next(f for f in of(findings, "UNIT_CONFLICT") if ":height:" in f.id)
    assert height.original_values == ["25 ft", "10.66 m"]
    assert height.measurement.converted == "7.62 m"


def test_far_and_road_conflicts_are_reviewed_annotations(findings):
    (far,) = of(findings, "FAR_CONFLICT")
    assert far.rule_ids == ["kbtpr-25-5.2-2000-plus"]
    assert far.original_values == ["1:5.5", "1:6"]
    (road,) = of(findings, "ROAD_NAME_CONFLICT")
    assert "Nishtar Road" in road.original_values and road.sources[0].pdf_page == 264
    assert {far.detection, road.detection} == {"REVIEWED_ANNOTATION"}


def test_old_house_gaps_are_found_and_the_new_table_has_none(findings):
    assert not of(findings, "MISSING_RANGE")
    old = of(findings, "MISSING_RANGE", live=False)
    assert {tuple(f.original_values) for f in old} == {
        ("120-199", "400-499"),
        ("400-499", "1000 & larger"),
    }


def test_the_dataset_is_usable_and_ids_are_stable(findings):
    assert summary(findings)["by_severity"]["BLOCKING"] == 0
    assert len({f.id for f in findings}) == len(findings)
    assert findings == validate(load_dataset(DATA))


# ---- planted faults -------------------------------------------------------------------


def test_a_dropped_row_blocks(tmp_path):
    def drop(_rules, files):
        files["rules.json"][:] = [r for r in files["rules.json"] if r["id"] != HOUSE_ROW]

    (finding,) = planted(tmp_path, drop)
    assert finding.type == "MISSING_RANGE" and "199" in finding.explanation


@pytest.mark.parametrize(
    "changes,kind",
    [
        ({NEXT_ROW: {"min_area_sq_yd": "250", "printed_area_metric": None}}, "OVERLAPPING_RANGE"),
        (
            {
                NEXT_ROW: {
                    "min_area_sq_yd": "200",
                    "max_area_sq_yd": "299",
                    "printed_area_metric": None,
                }
            },
            "DUPLICATE_RANGE",
        ),
        (
            {HOUSE_ROW: {"max_area_sq_yd": "200", "max_inclusive": False}},
            "UNREACHABLE_RULE",
        ),
        ({HOUSE_ROW: {"printed_area_metric": "168-521.3 m²"}}, "UNIT_CONFLICT"),
        ({HOUSE_ROW: {"printed_area_metric": "168 m²"}}, "UNREADABLE_MEASUREMENT"),
        (
            {HOUSE_ROW: {"front_setback": {"feet": "5", "metres_printed": "15", "note": None}}},
            "UNIT_CONFLICT",
        ),
        ({HOUSE_ROW: {"jurisdiction": "Lahore"}}, "JURISDICTION_CONFLICT"),
        ({HOUSE_ROW: {"min_area_sq_yd": "400"}}, "INVALID_RECORD"),  # reversed range
    ],
)
def test_planted_faults_block(tmp_path, changes, kind):
    def change(rules, _files):
        for rule_id, values in changes.items():
            rules[rule_id].update(values)

    assert kind in {finding.type for finding in planted(tmp_path, change)}


@pytest.mark.parametrize(
    "first,second,kind",
    [(True, True, "AMBIGUOUS_BOUNDARY"), (False, False, "BOUNDARY_NOT_COVERED")],
)
def test_a_shared_boundary_is_reported(tmp_path, first, second, kind):
    def change(files):
        rules = {rule["id"]: rule for rule in files["rules.json"]}
        rules["kbtpr-2023-25-4-under-1-acre"]["max_inclusive"] = first
        rules["kbtpr-2023-25-4-1-to-2-acres"]["min_inclusive"] = second

    found = of(validate(load_dataset(write_dataset(tmp_path, change))), kind)
    assert [f.severity for f in found] == ["WARNING"] and "4840" in found[0].explanation


def test_an_annotation_must_cover_the_disputed_sizes(tmp_path):
    def shrink(rules, _files):
        for conflict in rules["kbtpr-25-6-up-to-1100"]["known_conflicts"]:
            conflict["affects_min_sq_yd"] = "1000"

    assert {f.type for f in planted(tmp_path, shrink)} == {"UNIT_CONFLICT"}


def test_rounding_in_the_printed_metres_is_not_a_conflict(findings):
    # 7.5 ft is 2.286 m and the page prints 2.25. That is rounding, not a contradiction.
    assert not any("7.5 ft" in value for f in findings for value in f.original_values)


@pytest.mark.parametrize(
    "change,kind",
    [
        (
            lambda s: s["documents"][1].update(sha256=s["documents"][0]["sha256"]),
            "DUPLICATE_DOCUMENT",
        ),
        (
            lambda s: s["documents"][1].update(source_url="https://example.com/a.pdf"),
            "UNOFFICIAL_SOURCE",
        ),
        (lambda s: s["documents"][1].update(sha256="b" * 64), "FINGERPRINT_CHANGED"),
        (lambda s: s["instrument_versions"][1].update(published_on="2030-01-01"), "INVALID_DATE"),
        (
            lambda s: s["instrument_versions"][1].update(published_on="2022-01-01"),
            "INVALID_INTERVAL",
        ),
    ],
)
def test_provenance_faults_block(tmp_path, change, kind):
    found = planted(tmp_path, lambda _rules, files: change(files["sources.json"]))
    assert kind in {finding.type for finding in found}


def test_two_roads_with_one_name_block(tmp_path):
    def change(_rules, files):
        files["roads.json"][1]["printed_name"] = files["roads.json"][0]["printed_name"]

    assert "ROAD_NAME_CONFLICT" in {f.type for f in planted(tmp_path, change)}


def test_downloaded_files_are_compared_with_the_fingerprints(tmp_path):
    loaded = load_dataset(DATA)
    assert check_files(loaded.dataset, tmp_path) == []
    name = loaded.dataset.documents[1].source_url.rsplit("/", 1)[-1]
    (tmp_path / name).write_bytes(b"another file")
    (finding,) = check_files(loaded.dataset, tmp_path)
    assert finding.severity == "BLOCKING"
    assert finding.original_values[1] == hashlib.sha256(b"another file").hexdigest()


def test_reports_are_complete_and_hold_no_local_path(findings):
    loaded = load_dataset(DATA)
    body = json.loads(as_json(loaded, findings))
    assert len(body["findings"]) == len(findings) == sum(body["summary"]["by_severity"].values())
    report = as_markdown(loaded, findings)
    assert all(f"`{finding.id}`" in report for finding in findings)
    assert "D:\\" not in report and "samples" not in report


def test_the_published_report_matches_the_data(findings):
    published = DATA.parents[2] / "docs/karachi/validation-report.md"
    assert published.read_text("utf-8") == as_markdown(load_dataset(DATA), findings), (
        "Run scripts/zoning_db.py validate --report docs/karachi/validation-report.md"
    )

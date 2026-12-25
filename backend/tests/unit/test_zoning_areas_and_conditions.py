"""Old City, Clifton and Katchi Abadi rows, and the printed conditions that can be checked."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.domains.karachi_property.schemas import Flag, Outcome
from app.domains.karachi_property.zoning.conditions import evaluate_note
from app.domains.karachi_property.zoning.records import SourceNote
from tests.zoning_support import HOUSE, dataset, look, printed, shown

MIXED = "residential_cum_commercial"


def old_city(zone="C", classification="commercial", area="200", road="30", **values):
    return look(
        special_area="old_city", old_city_zone=zone, classification=classification,
        plot_area=area, road_width=road, **values,
    )  # fmt: skip


def floors(ground, upper):
    return f"Ground floor {ground}% (max), upper floor {upper}% (max)"


@pytest.mark.parametrize(
    "zone,house,industrial,mixed,commercial",
    [
        ("A", "2.25", "2.25", "2.50", "3.00"),
        ("B", "2.50", "2.50", "3.00", "3.75"),
        ("C", "3.75", "3.75", "5.00", "7.00"),
        ("D", "3.75", "3.75", "5.00", "5.50"),
        ("E", "3.75", None, "7.00", "7.00"),
    ],
)
def test_old_city_ratio_depends_on_zone_and_use(zone, house, industrial, mixed, commercial):
    expected = {HOUSE: house, "industrial": industrial, MIXED: mixed, "commercial": commercial}
    for classification, ratio in expected.items():
        result = old_city(zone, classification)
        if ratio is None:
            assert result.outcome is Outcome.NO_MATCHING_RULE
            assert not shown(result, "APPLIES")
            continue
        assert result.outcome is Outcome.RULE_FOUND
        values = {value.key: value for value in result.matching_rules[0].values}
        assert values["far"].printed == f"1:{ratio}"


@pytest.mark.parametrize(
    "classification,area,row,footprint",
    [
        (HOUSE, "59", "2023-25-9-a.1-up-to-59", "65% (max)"),
        (HOUSE, "1000", "2023-25-9-a.1-1000-1500", "50% (max)"),
        (HOUSE, "3000", "2023-25-9-a.1-3000-plus", "35% (max)"),
        (MIXED, "120", "2023-25-9-b.1-up-to-120", floors(90, 85)),
        ("commercial", "120", "2023-25-9-c.1-up-to-120", floors(85, 80)),
        ("commercial", "1500", "2023-25-9-c.1-1000-1500", floors(65, 55)),
    ],
)  # fmt: skip
def test_old_city_size_rows(classification, area, row, footprint):
    result = old_city("C", classification, area)
    assert shown(result, "APPLIES")[1:] == [row]
    assert printed(result, row)["footprint"].printed == footprint
    # Nothing from the general tables is mixed in.
    assert not [r for r in shown(result) if "25-2.1" in r or "25-3.1" in r]


def test_old_city_asks_for_what_it_needs():
    result = look(special_area="old_city", classification=HOUSE)
    assert [m.field for m in result.missing_information] == ["plot_area", "old_city_zone"]
    result = old_city(road=None)
    assert [m.field for m in result.missing_information] == ["road_width"]
    assert not shown(result, "APPLIES")


@pytest.mark.parametrize(
    "classification,road,unit,conflict",
    [
        (HOUSE, "30", "ft", False),
        (HOUSE, "30.001", "ft", True),
        ("commercial", "10", "m", False),
        ("commercial", "10.001", "m", True),
        (MIXED, "33", "ft", True),
    ],
)
def test_wide_old_city_roads_meet_two_printed_texts(classification, road, unit, conflict):
    result = old_city("A", classification, road=road, road_width_unit=unit)
    assert (result.outcome is Outcome.SOURCE_CONFLICT) is conflict
    if conflict:
        assert len(shown(result, "CONFLICTING")) == 2
        assert len(shown(result, "APPLIES")) == 1  # the zone ratio still stands
        assert Flag.MANUAL_REVIEW_REQUIRED in result.flags


@pytest.mark.parametrize("classification", ["flat_site", "amenity"])
def test_plot_types_without_an_old_city_table(classification):
    result = old_city("A", classification)
    assert result.outcome is Outcome.OUTSIDE_COVERAGE and not shown(result, "APPLIES")


def test_old_city_fractional_size_is_a_gap():
    result = old_city(area="120.5")
    assert result.outcome is Outcome.SOURCE_GAP
    assert "2023-25-9-c.1-up-to-120" in shown(result, "RELATED")


@pytest.mark.parametrize(
    "classification,area,outcome",
    [
        ("commercial", "1000", Outcome.RULE_FOUND),
        ("commercial", "999.9999", Outcome.NO_MATCHING_RULE),
        ("flat_site", "5000", Outcome.RULE_FOUND),
        (HOUSE, "1000", Outcome.NO_MATCHING_RULE),
        ("industrial", "1000", Outcome.NO_MATCHING_RULE),
    ],
)
def test_clifton_high_density_zone(classification, area, outcome):
    result = look(
        special_area="clifton_high_density", classification=classification, plot_area=area
    )
    assert result.outcome is outcome
    if outcome is Outcome.RULE_FOUND:
        rule = result.matching_rules[0]
        assert next(v for v in rule.values if v.key == "far").printed == "1:9"
        parking = next(n for n in rule.conditions if n.regulation == "25-14.8.1")
        assert parking.status == "AUTHORITY_CONFIRMATION_REQUIRED"


def test_katchi_abadi_limits():
    house = look(special_area="katchi_abadi", classification=HOUSE, plot_area="100")
    assert set(shown(house, "APPLIES")) == {"2023-25-2.2.5", "2023-25-2.1-60-119"}
    height = look("height", special_area="katchi_abadi", classification=HOUSE)
    assert height.outcome is Outcome.RULE_FOUND
    assert printed(height, "2023-25-2.2.5")["height"].printed == "25 ft"
    for area, storeys in (("2419", "ground plus two"), ("2420", "ground plus three")):
        shop = look(special_area="katchi_abadi", classification="commercial", plot_area=area)
        assert any(storeys in line for line in shop.explanation)


def test_areas_without_figures_say_so():
    zone = look(special_area="other_high_density", classification="commercial", plot_area="200")
    assert zone.outcome is Outcome.OUTSIDE_COVERAGE and not shown(zone, "APPLIES")
    for area in ("old_city", "clifton_high_density", "other_high_density"):
        height = look("height", special_area=area, classification=HOUSE, plot_area="200")
        assert height.outcome is Outcome.OUTSIDE_COVERAGE
    mixed = look(classification=MIXED, plot_area="200")
    assert mixed.outcome is Outcome.NO_MATCHING_RULE


def test_replaced_rules_never_answer():
    old = {rule.id.removeprefix("kbtpr-") for rule in dataset().rules if rule.superseded_by}
    for classification in (HOUSE, "commercial", "flat_site"):
        for area in ("50", "150", "250", "450", "700", "2420", "5000", "20000"):
            result = look(classification=classification, plot_area=area)
            assert not old & set(shown(result))


# ---- conditions -----------------------------------------------------------------------


def note(evaluation, *checks):
    return SourceNote(
        regulation="1", text="x", pdf_page=1, printed_page="1", evaluation=evaluation, checks=checks
    )


AREA = {"input": "plot_area_sq_yd", "minimum": "400"}
KATCHI = {"input": "special_area", "values": ["katchi_abadi"]}


@pytest.mark.parametrize(
    "evaluation,checks,answers,expected",
    [
        ("DETERMINISTIC", [AREA], {"plot_area_sq_yd": Decimal(400)}, "SATISFIED"),
        ("DETERMINISTIC", [AREA], {"plot_area_sq_yd": Decimal("399.99")}, "NOT_SATISFIED"),
        ("NEEDS_USER_INPUT", [AREA, KATCHI], {"plot_area_sq_yd": Decimal(400)},
         "MORE_INFORMATION_REQUIRED"),
        # One failed check settles it, whatever else is unknown.
        ("NEEDS_USER_INPUT", [AREA, KATCHI], {"special_area": "none"}, "NOT_SATISFIED"),
        ("NEEDS_OFFICIAL_RECORD", [], {}, "AUTHORITY_CONFIRMATION_REQUIRED"),
        ("NEEDS_OFFICIAL_RECORD", [AREA], {"plot_area_sq_yd": Decimal(1)}, "NOT_SATISFIED"),
        ("LEGAL_INTERPRETATION", [], {}, "NOT_EVALUATED"),
        ("REFERENCE_ONLY", [], {}, "NOT_EVALUATED"),
        ("DETERMINISTIC", [AREA], None, "NOT_EVALUATED"),
    ],
)  # fmt: skip
def test_condition_status(evaluation, checks, answers, expected):
    assert evaluate_note(note(evaluation, *checks), answers)[0] == expected


def test_exclusive_bounds():
    above = note("DETERMINISTIC", {"input": "plot_area_sq_yd", "above": "119"})
    below = note("DETERMINISTIC", {"input": "plot_area_sq_yd", "below": "2420"})
    assert evaluate_note(above, {"plot_area_sq_yd": Decimal(119)})[0] == "NOT_SATISFIED"
    assert evaluate_note(below, {"plot_area_sq_yd": Decimal(2420)})[0] == "NOT_SATISFIED"


def test_a_note_cannot_claim_more_than_its_checks():
    with pytest.raises(ValidationError):
        note("DETERMINISTIC")
    with pytest.raises(ValidationError):
        note("REFERENCE_ONLY", AREA)


def test_every_class_of_condition_is_used():
    used = {n.evaluation for r in dataset().live_rules for n in (*r.conditions, *r.exceptions)}
    assert used == {
        "DETERMINISTIC", "NEEDS_USER_INPUT", "NEEDS_OFFICIAL_RECORD", "LEGAL_INTERPRETATION",
        "REFERENCE_ONLY",
    }  # fmt: skip


def rear(result):
    rule = next(rule for rule in result.matching_rules if rule.role == "APPLIES")
    return [n.status for n in rule.exceptions if "25-3.2(1)" in n.regulation][0]


@pytest.mark.parametrize(
    "values,status",
    [
        ({}, "MORE_INFORMATION_REQUIRED"),
        ({"rear_boundary": "another_plot"}, "NOT_SATISFIED"),
        ({"rear_boundary": "public_street_or_open_space"}, "MORE_INFORMATION_REQUIRED"),
        ({"rear_boundary": "public_street_or_open_space", "rear_street_width": "39.999"},
         "NOT_SATISFIED"),
        ({"rear_boundary": "public_street_or_open_space", "rear_street_width": "40"}, "SATISFIED"),
        ({"rear_boundary": "public_street_or_open_space", "rear_street_width": "12.192",
          "road_width_unit": "m"}, "SATISFIED"),
    ],
)  # fmt: skip
def test_rear_open_space_exemption(values, status):
    result = look(classification="commercial", plot_area="200", **values)
    assert result.outcome is Outcome.RULE_FOUND and rear(result) == status
    optional = {item.field for item in result.optional_information}
    assert ("rear_street_width" in optional) is (status == "MORE_INFORMATION_REQUIRED")
    assert any("25-3.2(1)" in line for line in result.explanation) is (status == "SATISFIED")

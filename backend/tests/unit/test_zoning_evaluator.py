"""Deterministic lookup behaviour against the verified dataset."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.domains.karachi_property.schemas import Flag, LookupRequest, Outcome
from app.domains.karachi_property.zoning.roads import match_road, normalise
from tests.zoning_support import HOUSE, dataset, look, printed, shown

BASE_FLAGS = {
    Flag.AS_PRINTED,
    Flag.CURRENT_STATUS_UNCONFIRMED,
    Flag.AMENDMENT_INFORMATION_MISSING,
    Flag.AUTHORITY_CONFIRMATION_REQUIRED,
}


# ---- the seven edge cases from Phase 0 ----------------------------------------------


def test_amenity_plot_to_shops():
    result = look("change_of_use", classification="amenity", proposed_use="commercial")
    assert result.outcome is Outcome.RULE_FOUND
    assert shown(result) == ["18-4.1.1"]
    assert "does not allow" in result.headline
    citation = result.matching_rules[0].citation
    assert (citation.pdf_page, citation.printed_page) == (250, "250")


def test_200_sq_yd_commercial_plot_uses_the_2023_table():
    result = look(classification="commercial", plot_area="200")
    assert result.outcome is Outcome.RULE_FOUND
    values = printed(result, "2023-25-3.1-121-299")
    assert values["floors"].printed == "G+4"
    assert any("ground floor plus 4 upper floors" in line for line in result.explanation)
    assert result.matching_rules[0].citation.pdf_page == 5
    assert "11 May 2023" in result.document_version
    assert result.matching_rules[0].not_printed == ["floor area ratio", "footprint"]
    # The column is an arcade, which Phase 0 had filed as a front setback.
    assert values["arcade"].value == 8 and "front_setback" not in values


def test_250_sq_yd_house_was_a_gap_until_the_2023_table():
    result = look(classification=HOUSE, plot_area="250")
    assert result.outcome is Outcome.RULE_FOUND
    assert shown(result, "APPLIES") == ["2023-25-2.1-200-299"]
    values = printed(result, "2023-25-2.1-200-299")
    assert (values["far"].printed, values["footprint"].printed) == ("1:2", "65%")


def test_house_height_conflict_keeps_both_values():
    result = look("height", classification=HOUSE, plot_area="240")
    assert result.outcome is Outcome.SOURCE_CONFLICT
    assert Flag.MANUAL_REVIEW_REQUIRED in result.flags
    assert result.matching_rules[0].conflicts[0].values == ["25 ft", "10.66 m"]


def test_all_26_roads_match_and_never_approve_a_plot():
    for road in dataset().roads:
        result = look("road", road_id=road.id)
        assert result.outcome is Outcome.RULE_FOUND
        assert result.roads[0].number == road.road_number
        assert any("does not approve any plot" in line for line in result.explanation)
        assert Flag.AUTHORITY_CONFIRMATION_REQUIRED in result.flags


@pytest.mark.parametrize(
    "authority,outcome",
    [
        ("cantonment", Outcome.OUTSIDE_JURISDICTION),
        ("site", Outcome.OUTSIDE_JURISDICTION),
        ("dha", Outcome.OUTSIDE_COVERAGE),
        ("other_agency", Outcome.OUTSIDE_COVERAGE),
    ],
)
def test_other_authorities_never_get_sbca_figures(authority, outcome):
    for investigation in ("building_limits", "height", "change_of_use", "road"):
        result = look(
            investigation,
            authority=authority,
            classification="commercial",
            proposed_use="flats",
            plot_area="200",
            road_name="Tariq Road",
        )
        assert result.outcome is outcome
        assert set(shown(result)) <= {"1-1.3"}
        assert not result.roads and not result.unresolved_notices


def test_2026_change_is_shown_apart_from_the_rules():
    result = look("change_of_use", classification=HOUSE, proposed_use="commercial", road_id="none")
    notice = result.unresolved_notices[0]
    assert notice.event_date.isoformat() == "2026-08-28" and not notice.operative
    assert BASE_FLAGS <= set(result.flags)
    assert "2026" not in "".join(rule.source_text for rule in result.matching_rules)


# ---- units, precision and boundaries ------------------------------------------------


@pytest.mark.parametrize(
    "value,unit,expected",
    [("1800", "sq_ft", "200"), ("167.225472", "sq_m", None), ("83.6127", "sq_m", "100.0000")],
)
def test_unit_conversion(value, unit, expected):
    if expected is None:
        with pytest.raises(ValidationError):  # more than four decimal places
            look(classification="commercial", plot_area=value, plot_area_unit=unit)
        return
    result = look(classification="commercial", plot_area=value, plot_area_unit=unit)
    assert result.normalized_inputs.plot_area_sq_yd == Decimal(expected)
    assert result.calculation_steps[0].kind == "CONVERSION"


def test_matching_uses_the_exact_value_not_the_displayed_one():
    # 1080.0001 sq ft is a hair over 120 sq yd, although it displays as 120 sq yd.
    result = look(classification="commercial", plot_area="1080.0001", plot_area_unit="sq_ft")
    assert result.normalized_inputs.plot_area_sq_yd == 120
    assert result.normalized_inputs.plot_area_rounded
    assert result.outcome is Outcome.SOURCE_GAP


@pytest.mark.parametrize(
    "classification,area,rule",
    [
        ("commercial", "0.0001", "2023-25-3.1-up-to-120"),
        ("commercial", "120", "2023-25-3.1-up-to-120"),
        ("commercial", "121", "2023-25-3.1-121-299"),
        ("commercial", "299", "2023-25-3.1-121-299"),
        ("commercial", "2999", "2023-25-3.1-2000-2999"),
        ("commercial", "3000", "2023-25-3.1-3000-plus"),
        (HOUSE, "59", "2023-25-2.1-up-to-59"),
        (HOUSE, "60", "2023-25-2.1-60-119"),
        (HOUSE, "199", "2023-25-2.1-120-199"),
        (HOUSE, "499", "2023-25-2.1-400-499"),
        (HOUSE, "1000", "2023-25-2.1-1000-plus"),
        (HOUSE, "200", "2023-25-2.1-200-299"),
        (HOUSE, "399", "2023-25-2.1-300-399"),
        (HOUSE, "400", "2023-25-2.1-400-499"),
        (HOUSE, "500", "2023-25-2.1-500-999"),
        (HOUSE, "999", "2023-25-2.1-500-999"),
        ("flat_site", "2420", "2023-25-4-under-1-acre"),
        ("flat_site", "4839.9999", "2023-25-4-under-1-acre"),
        ("flat_site", "4840", "2023-25-4-1-to-2-acres"),
        ("flat_site", "9680", "2023-25-4-1-to-2-acres"),
        ("flat_site", "9680.0001", "2023-25-4-over-2-acres"),
        ("amenity", "4839", "25-5.1-under-1-acre"),
        ("amenity", "4840", "25-5.1-1-acre-plus"),
        ("industrial", "2500", "25-6-1101-2500"),
        ("industrial", "45000", "25-6-30001-45000"),
        ("industrial", "45000.0001", "25-6-above-45000"),
    ],
)
def test_exact_boundaries(classification, area, rule):
    result = look(classification=classification, plot_area=area)
    assert result.outcome is Outcome.RULE_FOUND
    assert shown(result, "APPLIES") == [rule]


@pytest.mark.parametrize(
    "classification,area",
    [
        ("commercial", "120.5"),
        ("commercial", "299.0001"),
        (HOUSE, "59.5"),
        (HOUSE, "199.5"),
        (HOUSE, "399.5"),
        (HOUSE, "999.5"),
    ],
)
def test_gaps_never_borrow_a_neighbour(classification, area):
    result = look(classification=classification, plot_area=area)
    assert result.outcome is Outcome.SOURCE_GAP
    assert not shown(result, "ALTERNATIVE", "CONDITIONAL")
    assert all("gap" in rule for rule in shown(result, "APPLIES"))


@pytest.mark.parametrize(
    "classification,area,conflicting",
    [
        (HOUSE, "400", False),  # The 2023 table prints 336 m² where the old one printed 366.
        ("industrial", "550", False),
        ("industrial", "551", True),
        ("industrial", "1100", True),
        ("industrial", "1101", False),
    ],
)
def test_printed_unit_conflicts_apply_only_where_the_units_disagree(
    classification, area, conflicting
):
    result = look(classification=classification, plot_area=area)
    assert (result.outcome is Outcome.SOURCE_CONFLICT) is conflicting
    if classification == "industrial" and conflicting:
        assert shown(result, "CONFLICTING") == ["25-6-up-to-1100", "25-6-1101-2500"]


# ---- overlaps, conditions and missing information -----------------------------------


def test_overlapping_category_g_rows_are_both_shown():
    unknown = look(classification=HOUSE, plot_area="4000")
    assert unknown.outcome is Outcome.MORE_INFORMATION_REQUIRED
    assert [item.field for item in unknown.missing_information] == ["residential_category"]
    both = look(classification=HOUSE, plot_area="4000", residential_category="G")
    assert both.outcome is Outcome.MULTIPLE_RULES_FOUND
    assert shown(both, "ALTERNATIVE") == ["2023-25-2.1-1000-plus", "2023-25-2.1-g-category"]
    neither = look(classification=HOUSE, plot_area="4000", residential_category="neither")
    assert neither.outcome is Outcome.RULE_FOUND


@pytest.mark.parametrize(
    "values,fields",
    [
        ({"authority": "unknown"}, ["authority"]),
        ({}, ["classification", "plot_area"]),
        ({"classification": "commercial"}, ["plot_area"]),
        ({"plot_area": "200"}, ["classification"]),
        (
            {"classification": "commercial", "plot_area": "200", "special_area": "unknown"},
            ["special_area"],
        ),
    ],
)
def test_missing_information_is_asked_for(values, fields):
    result = look(**values)
    assert result.outcome is Outcome.MORE_INFORMATION_REQUIRED
    assert [item.field for item in result.missing_information] == fields
    assert not shown(result, "APPLIES")


def test_height_is_for_houses_only():
    result = look("height", classification="commercial", plot_area="200")
    assert result.outcome is Outcome.OUTSIDE_COVERAGE
    assert look("height", classification=HOUSE, plot_area="500").outcome is Outcome.RULE_FOUND


def test_house_to_shop_follows_the_road():
    def change(**values):
        return look("change_of_use", classification=HOUSE, proposed_use="commercial", **values)

    assert [m.field for m in change().missing_information] == ["road_name"]
    listed = change(road_name="Tariq Road")
    assert listed.outcome is Outcome.RULE_FOUND
    assert shown(listed) == ["18-4.2.1", "18-13.1"]
    unlisted = change(road_name="Quiet Lane")
    assert [m.field for m in unlisted.missing_information] == ["road_width"]
    assert "18-4.8" in shown(change(road_name="Quiet Lane", road_width="199.999"), "APPLIES")
    assert "18-4.7" in shown(change(road_name="Quiet Lane", road_width="200"), "APPLIES")
    # 60.96 m is exactly 200 ft.
    metres = change(road_name="Quiet Lane", road_width="60.96", road_width_unit="m")
    assert "18-4.7" in shown(metres, "APPLIES")


def test_school_and_clinic_rows_check_use_size_and_road():
    def change(use, area, width=None):
        return look(
            "change_of_use",
            classification=HOUSE,
            proposed_use=use,
            plot_area=area,
            road_width=width,
        )

    assert [m.field for m in change("clinic", "240").missing_information] == ["road_width"]
    assert "narrower" in change("clinic", "240", "59").headline
    assert "still needed" in change("clinic", "240", "60").headline
    assert change("hospital", "300", "100").outcome is Outcome.NO_MATCHING_RULE
    assert change("clinic", "240.5", "80").outcome is Outcome.SOURCE_GAP
    largest = change("university", "2000", "150")
    assert largest.outcome is Outcome.SOURCE_CONFLICT
    assert Flag.MANUAL_REVIEW_REQUIRED in largest.flags


def test_amenity_plot_to_school_depends_on_the_reserved_purpose():
    result = look("change_of_use", classification="amenity", proposed_use="primary_school")
    assert [m.field for m in result.missing_information] == ["reserved_purpose"]


@pytest.mark.parametrize(
    "classification,use,outcome",
    [
        ("industrial", "flats", Outcome.RULE_FOUND),
        ("industrial", "hospital", Outcome.NO_MATCHING_RULE),
        ("commercial", "residential", Outcome.NO_MATCHING_RULE),
        ("flat_site", "commercial", Outcome.NO_MATCHING_RULE),
        (HOUSE, "residential", Outcome.NO_MATCHING_RULE),
    ],
)
def test_other_changes_of_use(classification, use, outcome):
    result = look("change_of_use", classification=classification, proposed_use=use)
    assert result.outcome is outcome


# ---- roads --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "typed,number",
    [
        ("Shahrah-e-Faisal", 1),
        ("  shara i faisal ", 1),
        ("TARIQ RD.", 2),
        ("Nazimabad A Road", 6),
        ("Khayaban-e-Saadi", 18),
        ("Sher Shah Suri Road", 7),
    ],
)
def test_documented_spellings_match(typed, number):
    assert match_road(typed, dataset().roads).exact.road_number == number


@pytest.mark.parametrize(
    "typed,numbers",
    [
        ("Nishtar Road", [20]),
        ("Lawrence Road", [20]),
        ("Khayaban", [9, 10, 18, 19]),
        ("Tariq Road PECHS", [2]),
    ],
)
def test_partial_or_ambiguous_names_ask_instead_of_guessing(typed, numbers):
    result = look("road", road_name=typed)
    assert result.outcome is Outcome.MORE_INFORMATION_REQUIRED
    assert [road.number for road in result.roads] == numbers
    assert {road.match for road in result.roads} == {"CANDIDATE"}


@pytest.mark.parametrize("typed", ["Tarik Road", "M.A. Jinnah Road", "Road"])
def test_unlisted_and_misspelled_names_do_not_match(typed):
    result = look("road", road_name=typed)
    assert result.outcome is Outcome.NO_MATCHING_RULE
    assert not result.roads


def test_no_two_listed_roads_share_a_spelling():
    names = [
        name
        for road in dataset().roads
        for name in {normalise(n) for n in (road.printed_name, *road.spelling_variants)}
    ]
    assert len(names) == len(set(names))


def test_road_with_unclear_identity_needs_review():
    result = look("road", road_id="kbtpr-18-13.1-road-20")
    assert Flag.MANUAL_REVIEW_REQUIRED in result.flags


# ---- request validation and response honesty ----------------------------------------


@pytest.mark.parametrize(
    "values",
    [
        {"plot_area": "0"},
        {"plot_area": "-5"},
        {"plot_area": "NaN"},
        {"plot_area": "Infinity"},
        {"plot_area": "abc"},
        {"plot_area": "10000001"},
        {"plot_area_unit": "marla"},
        {"road_width": "0"},
        {"road_name": "x" * 121},
        {"road_name": "a\nb"},
        {"road_id": "../x"},
        {"authority": "kda"},
        {"investigation": "ownership"},
        {"address": "House 1"},
    ],
)
def test_invalid_requests_are_rejected(values):
    with pytest.raises(ValidationError):
        LookupRequest(**({"investigation": "building_limits"} | values))


def test_answers_are_repeatable_and_make_no_approval_claims():
    requests = [
        dict(classification=c, plot_area=a)
        for c in ("commercial", HOUSE, "flat_site", "amenity", "industrial")
        for a in ("100", "250", "450", "1000", "4000", "50000")
    ]
    for values in requests:
        first, second = look(**values), look(**values)
        assert first == second
        body = first.model_dump_json().casefold()
        for claim in ("is approved", "is legal", "you can build", "safe to buy", "guarantee"):
            assert claim not in body
        for rule in first.matching_rules:
            assert rule.citation.page_url.endswith(f"#page={rule.citation.pdf_page}")

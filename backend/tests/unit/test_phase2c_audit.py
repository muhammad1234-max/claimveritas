"""The audit of the Phase 2C test, on invented laws and questions with values worked out by hand."""

import ast
import json
from collections import Counter
from pathlib import Path

import pytest

from phase2c_audit import (
    conversion_audit,
    evidence_groups,
    files,
    integrity,
    mapping_audit,
    reporting,
    statistics,
)
from phase2c_audit import eligibility as fit
from phase2c_audit import failure_audit as failure
from phase2c_audit import independent_metrics as metrics
from phase2c_audit import reference_lineage as lineage
from phase2c_audit import safety_audit as safety

PACKAGE = Path(files.__file__).parent
KBTPR = "Karachi Building and Town Planning Regulations 2002"
RENT = "Sind Rented Premises Ordinance 1979"


def units(title, text):
    return [p.unit for p in lineage.pinpoints(title, text)]


# Isolation


def test_the_audit_never_imports_the_search_or_the_first_scorer():
    for path in PACKAGE.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text("utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else (
                [node.module or ""] if isinstance(node, ast.ImportFrom) else [])  # fmt: skip
            assert not [n for n in names if n.split(".")[0] in {"app", "phase2c", "torch"}], path


def test_the_writer_stays_in_the_audit_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(files, "AUDIT", tmp_path / "audit")
    assert files.write_text("a/b.txt", "x").read_text() == "x"
    with pytest.raises(PermissionError):
        files.write_text("../results/predictions.jsonl", "x")


# Integrity


def test_a_changed_and_a_missing_file_are_both_found():
    assert integrity.tampered({"a": "1", "b": "2", "c": "3"}, {"a": "1", "b": "9"}) == ["b", "c"]


def test_a_changed_byte_changes_the_hash(tmp_path):
    path = tmp_path / "p.jsonl"
    path.write_bytes(b'{"rank": 1}')
    before = files.sha256(path)
    path.write_bytes(b'{"rank": 2}')
    assert files.sha256(path) != before


def test_repeated_ids_wrong_ranks_and_missing_questions_are_found():
    def row(name, *ranks):
        return {"id": name, "ranked": [{"rank": r, "key": f"a:s{r}"} for r in ranks]}

    out = integrity.predictions_ok([row("Q1", 1, 2), row("Q1", 1), row("Q2", 2, 1)], {"Q1", "Q3"})
    assert out["repeated"] == ["Q1"]
    assert out["ranks_not_1_to_n"] == ["Q2"]
    assert out["missing"] == ["Q3"] and out["unknown"] == ["Q2"]


# Conversion


def test_csv_with_a_bom_line_breaks_commas_and_urdu_survives():
    data = '\ufeffid,question,refs\r\nQ1,"کرایہ, دار","one\ntwo"\r\n'.encode()
    head, rows, facts = conversion_audit.read_csv(data)
    assert head == ["id", "question", "refs"] and facts["bom"]
    assert rows == [{"id": "Q1", "question": "کرایہ, دار", "refs": "one\ntwo"}]
    made = json.loads(json.dumps(rows[0], ensure_ascii=False))
    assert conversion_audit.differences(rows, [made], head) == []


def test_text_space_and_row_differences_are_told_apart():
    left = [{"id": "Q1", "q": "a"}, {"id": "Q2", "q": "b "}, {"id": "Q3", "q": "c"}]
    right = [{"id": "Q1", "q": "A"}, {"id": "Q2", "q": "b"}, {"id": "Q4", "q": "d"}]
    found = {d["id"]: d["problem"] for d in conversion_audit.differences(left, right, ["q"])}
    assert found == {"Q1": "TEXT", "Q2": "LINE_ENDS_OR_SPACES", "Q3": "MISSING_IN_JSONL",
                     "Q4": "MISSING_IN_CSV"}  # fmt: skip


def test_a_date_made_by_a_spreadsheet_is_counted():
    assert conversion_audit.shape([{"id": "1", "p": "10-Jan"}, {"id": "2", "p": "10-1"}])[
        "cells_changed_to_a_date"] == 1  # fmt: skip


# Lineage


@pytest.mark.parametrize(
    ("title", "text", "expected"),
    [
        (RENT, "15", ["s15"]),
        (RENT, "8–10", ["s8", "s9", "s10"]),  # A range is three sections.
        (RENT, "15(1),15(2)(ii)", ["s15"]),  # Two subsections are one section.
        (RENT, "15-A", ["s15a"]),
        (RENT, "7A", ["s7a"]),
        (KBTPR, "25-10.1", ["reg25-10.1"]),  # The dash belongs to the number.
        (KBTPR, "18-4.1–18-4.3", ["reg18-4.1", "reg18-4.2", "reg18-4.3"]),
        (KBTPR, "3-2.5, 3-2.14", ["reg3-2.5", "reg3-2.14"]),  # Not 3-2.1 and not a decimal.
        ("Code of Civil Procedure 1908", "Order XXXIX rules 1, 2", ["o39r1", "o39r2"]),
        ("Qanun-e-Shahadat Order 1984", "117", ["art117"]),
        ("Limitation Act 1908", "First Schedule article 113", ["art113"]),
    ],
)
def test_locators(title, text, expected):
    assert units(title, text) == expected


def test_a_range_over_two_parents_is_refused():
    with pytest.raises(ValueError, match="two parents"):
        units(KBTPR, "3-2.1–4-2.3")


def test_stored_names_and_cited_names_meet():
    assert lineage.tail("cpc-1908:oXXXIX.r1") == "o39r1"
    assert lineage.tail("srpo-1979:s15-A") == "s15a"
    assert lineage.tail("kbtpr-2002:reg25-9.1") == "reg25-9.1"
    assert lineage.tail("limitation-1908:first-schedule.113") == "art113"


def test_a_missing_provision_stays_missing_and_two_copies_are_alternatives():
    names = lineage.index([
        {"instrument": "registration-1908", "key": "registration-1908:s17"},
        {"instrument": "registration-sindh", "key": "registration-sindh:s17"},
    ])  # fmt: skip
    held, lost = lineage.pinpoints("Registration Act 1908", "17, 18")
    assert lineage.resolve(held, names) == ["registration-1908:s17", "registration-sindh:s17"]
    assert lineage.resolve(lost, names) == []


def test_a_mapped_reference_without_an_original_is_an_error():
    row = {"id": "Q", "instrument": RENT, "pinpoint": "8–9", "source_url": "u", "pdf_page": "",
           "lead_basis": "", "other_references": ""}  # fmt: skip
    entries = lineage.originals(row)
    twice = [{"title": RENT, "locator": ["8–9"], "lead": True}] * 2
    assert [len(g) for g in lineage.group(twice, entries)] == [2]  # One reference became two.
    with pytest.raises(ValueError, match="no original"):
        lineage.group([*twice, {"title": "Other", "locator": ["1"], "lead": False}], entries)


# Mapping quality


def test_a_deleted_rule_is_hollow_and_a_short_rule_is_not():
    assert mapping_audit.hollow("9-7.2 * * * *")
    assert not mapping_audit.hollow("No tenant shall be evicted.")


def test_weak_text_and_another_edition_lower_the_confidence():
    row = {"text_status": "NATIVE_TEXT"}
    assert mapping_audit.confidence("A", row, False) == "HIGH"
    assert mapping_audit.confidence("A", row, True) == "MEDIUM"
    assert mapping_audit.confidence("A", {"text_status": "REQUIRES_REVIEW"}, False) == "MEDIUM"
    assert mapping_audit.confidence("K", None, False) == "NONE"


# Evidence groups


def part(ref, accepted, need="REQUIRED", role="CORE_DIRECT", any_of=None):
    return {"ref": ref, "accepted": accepted, "need": need, "role": role, "any_of": any_of}


def test_copies_alternatives_optional_and_missing_points():
    found = evidence_groups.groups([
        part(0, ["a:s1", "b:s1"]),
        part(1, ["b:s1"]),  # The same provision again.
        part(2, ["c:s2"], any_of="1"),
        part(3, ["d:s9"], any_of="1"),  # Either of the two will do.
        part(4, ["e:s3"], need="OPTIONAL"),
        part(5, [], role="CONDITIONAL"),  # Required, and the corpus does not have it.
    ])  # fmt: skip
    assert [g["accepted"] for g in found] == [["a:s1", "b:s1"], ["c:s2", "d:s9"], []]
    assert [g["held"] for g in found] == [True, True, False]


def test_an_unknown_role_and_a_second_line_are_refused():
    assert evidence_groups.read("001 D! P?")["001"][1][0]["need"] == "OPTIONAL"
    with pytest.raises(ValueError, match="Unknown role"):
        evidence_groups.read("001 Q!")
    with pytest.raises(ValueError, match="twice"):
        evidence_groups.read("001 D!\n001 D!")


def test_overlapping_groups_become_one_point():
    assert fit.merged([["a"], ["b", "c"], ["c", "d"]]) == [["a"], ["b", "c", "d"]]


def test_a_named_defect_is_repaired_and_no_other():
    old = {"original_role": "CORE", "original_status": "EXACT_MATCH", "original_accepted": ["a:s1"],
           "accepted": ["a:s1"], "step": None, "policy_role": "CORE"}  # fmt: skip
    lost = {"original_role": None, "original_status": None, "original_accepted": [],
            "accepted": ["a:s2"], "step": "DROPPED_NUMBER", "policy_role": "CORE"}  # fmt: skip
    assert fit.original_groups([old, lost]) == [["a:s1"]]
    assert fit.corrected_groups([old, lost], {"DROPPED_NUMBER"}) == [["a:s1"], ["a:s2"]]
    assert fit.corrected_groups([old, lost], {"SAME_PROVISION_TWICE"}) == [["a:s1"]]


# Rank measures


def test_a_neighbour_is_no_hit_and_a_part_is():
    assert metrics.covers("a:s1", "a:s1.2")
    assert not metrics.covers("a:s1", "a:s10")
    assert not metrics.covers("a:s1", "a:s1-A")
    assert metrics.covers("a:*", "a:para9")


@pytest.mark.parametrize("rank", [1, 3, 5, 6, 10, 11, 20])
def test_every_cut_includes_its_last_place(rank):
    keys = [f"x:s{n}" for n in range(1, 21)]
    keys[rank - 1] = "a:s1"
    m = metrics.question(keys, [["a:s1"]])
    assert m["first"] == rank
    for cut in metrics.CUTS:
        assert m[f"hit@{cut}"] is (rank <= cut)


def test_pieces_of_one_provision_take_one_place():
    m = metrics.question(["x:s1", "x:s1", "x:s1", "a:s1"], [["a:s1"]])
    assert m["first"] == 2


def test_measures_by_hand():
    # Q1: points at places 1 and 7. Q2: one point, at place 2. Q3: right law, nothing found.
    one = metrics.question(["a:s1", *[f"x:s{n}" for n in range(5)], "a:s2"], [["a:s1"], ["a:s2"]])
    two = metrics.question(["x:s1", "b:s1"], [["c:s1", "b:s1"]])
    three = metrics.question(["d:s5"], [["d:s1"]], every=2)
    m = metrics.total([one, two, three])
    assert m["hit@1"]["numerator"] == 1 and m["hit@5"]["numerator"] == 2
    assert m["mrr"]["value"] == pytest.approx((1 + 0.5 + 0) / 3)
    assert m["recall@5"]["value"] == pytest.approx((0.5 + 1 + 0) / 3)  # Each question weighs 1.
    assert m["recall@10"]["value"] == pytest.approx(2 / 3)
    assert m["micro_recall@5"]["value"] == 2 / 4  # Each point weighs 1.
    assert m["complete@5"]["numerator"] == 1 and m["complete@10"]["numerator"] == 2
    assert m["right_instrument_wrong_provision@5"]["numerator"] == 1
    assert m["instrument_hit@5"]["numerator"] == 3


def test_a_point_that_the_corpus_lacks_stops_completeness_of_the_whole():
    m = metrics.question(["a:s1"], [["a:s1"]], every=2)
    assert m["complete@10"] and not m["whole_complete@10"]
    assert m["whole_recall@10"] == 0.5


# Statistics


def test_wilson_against_published_values():
    low, high = statistics.share(53, 135)["ci95"]
    assert (round(low, 4), round(high, 4)) == (0.3143, 0.4768)
    assert statistics.share(0, 10)["ci95"][0] == 0
    assert statistics.share(10, 10)["ci95"][1] == 1


def test_an_empty_denominator_has_no_rate():
    assert statistics.share(0, 0)["value"] is None
    assert statistics.mean([])["ci95"] is None
    assert statistics.against(None, None, 0.8) == "NOT_AVAILABLE"


def test_the_exact_paired_test():
    assert statistics.mcnemar(5, 0) == 2 / 32
    assert statistics.mcnemar(0, 0) == 1
    assert statistics.mcnemar(20, 12) == pytest.approx(0.2153, abs=1e-4)
    out = statistics.paired([True, True, False, False], [True, False, True, False])
    assert (out["won"], out["lost"], out["difference"]["value"]) == (1, 1, 0)


def test_the_bootstrap_repeats_and_holds_the_mean():
    a = statistics.mean([0, 0, 1, 1, 1])
    assert a == statistics.mean([0, 0, 1, 1, 1])
    assert a["ci95"][0] < a["value"] < a["ci95"][1]


def test_a_target_is_passed_by_the_whole_interval_only():
    assert statistics.against(0.85, [0.81, 0.9], 0.8) == "PASSED"
    assert statistics.against(0.85, [0.75, 0.9], 0.8) == "INCONCLUSIVE"
    assert statistics.against(0.75, [0.6, 0.9], 0.8) == "FAILED"
    assert statistics.against(0.03, [0.01, 0.09], 0.05, below=True) == "INCONCLUSIVE"


# Statements


def test_the_two_error_rates_have_different_denominators():
    said = {"a": True, "b": True, "c": False, "d": False, "e": False, "f": True}
    real = {"a": True, "b": False, "c": True, "d": False, "e": False}  # f was never judged.
    m = safety.matrix(said, real)
    assert m["false_positive_rate"]["denominator"] == 3  # b, d, e
    assert m["false_discovery_rate"]["denominator"] == 2  # a, b
    assert m["false_negative_rate"]["value"] == 0.5
    assert m["positive_without_a_judgement"] == 1
    cells = ("true_positive", "false_positive", "false_negative", "true_negative")
    assert m["judged"] == sum(m[x] for x in cells) == 5


def test_unjudged_results_give_a_range_and_not_a_rate():
    out = safety.bounds(
        {"a": True, "b": True, "c": True}, {"a": True, "b": False, "c": False}, {"b"}
    )
    assert out["none_right"]["numerator"] == 2 and out["all_plausible_right"]["numerator"] == 1


def test_a_signal_is_compared_with_its_rate_elsewhere():
    out = safety.signal({"a": True, "b": True, "c": False}, {"a": True, "b": False, "c": False})
    assert out["recall"]["value"] == 1 and out["precision"]["value"] == 0.5
    assert out["rate_elsewhere"]["value"] == 0.5


# Stages and ceilings


def trace(joined, **channels):
    return {"channels": channels,
            "candidates": [{"key": k, "before": n} for n, k in enumerate(joined, 1)]}  # fmt: skip


def test_each_miss_has_the_last_stage_that_still_had_it():
    many = [f"x:s{n}" for n in range(1, 21)]

    def stage(place=None, final=None, **channels):
        joined, ranked = list(many), list(many)
        if place:
            joined[place - 1] = "a:s1"
        if final:
            ranked[final - 1] = "a:s1"
        return failure.stage(failure.places(["a:s1"], trace(joined, **channels), ranked))

    assert stage() == "NOT_IN_A_RECORDED_PLACE"
    assert stage(lexical=["y:s1", "a:s1"]) == "FOUND_BUT_NOT_KEPT"
    assert stage(place=11, final=11) == "KEPT_OUTSIDE_THE_RERANKED_TEN"
    assert stage(place=10, final=8) == "KEPT_AT_6_TO_10"
    assert stage(place=5, final=6) == "MOVED_OUT_BY_THE_RERANKER"


def test_ceilings_respect_the_number_of_places():
    groups = {
        "q": [[f"a:s{n}"] for n in range(1, 7)],
        "r": [["b:s1"]],
    }  # Six points for five places.
    traces = {"q": trace([f"a:s{n}" for n in range(1, 7)], lexical=[]),
              "r": trace(["x:s1"], lexical=["b:s1"])}  # fmt: skip
    ranked = {i: [c["key"] for c in t["candidates"]] for i, t in traces.items()}
    out = failure.ceilings(["q", "r"], groups, traces, ranked)
    kept, all_of_it = out["all_twenty_candidates"], out["candidates_and_recorded"]
    assert kept["best_possible_hit@5"]["numerator"] == 1
    assert all_of_it["best_possible_hit@5"]["numerator"] == 2
    assert kept["best_possible_group_coverage@5"]["value"] == pytest.approx((5 / 6 + 0) / 2)
    assert kept["best_possible_complete@10"]["numerator"] == 1


def test_questions_still_needed_for_a_target():
    assert failure.needed(0.8, 135, 92) == 16  # 108 are needed.
    assert failure.needed(0.8, 137, 97) == 13  # 109.6 becomes 110.
    assert failure.needed(0.8, 10, 9) == 0


def test_neighbours_are_in_the_same_law():
    assert failure.neighbour(["a:s15"], ["a:s14"])
    assert not failure.neighbour(["a:s15"], ["b:s14", "a:s17"])


def test_concentration_by_hand():
    out = failure.concentration({"q": ["a:s1", "a:s2"], "r": ["a:s1", "a:s3"]},
                                Counter({"a:s3": 1}), cuts=(1,))  # fmt: skip
    assert out["share_of_the_most_repeated"][1] == 0.5
    assert out["key_share_of_the_same_provisions"][1] == 0
    assert out["distinct"] == 3 and out["seen_once"] == 2


# Public files


def test_a_question_or_its_id_can_never_reach_a_public_file():
    class Fake:
        ids = ("KHI-001",)
        key = {"KHI-001": {"id": "KHI-001", "question": "May my landlord lock the red door of my "
                                                        "shop at night"}}  # fmt: skip

    assert reporting.leaks("53 of 135", Fake) == []
    assert reporting.leaks("See KHI-001", Fake) == ["KHI-001"]
    assert reporting.leaks("… landlord LOCK the red\ndoor of my shop …", Fake)


def test_a_rate_is_written_with_its_counts_and_interval():
    assert reporting.full(statistics.share(53, 135)) == "39.3% (53/135), 31.4% to 47.7%"
    assert reporting.full(statistics.share(0, 0)) == "none"

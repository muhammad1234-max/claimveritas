"""The evaluation tools, on invented laws and invented questions only."""

import json
import subprocess
import sys
from pathlib import Path

import numpy
import pytest

from phase2c import (
    failure_analysis,
    input_validation,
    integrity,
    retrieval_runner,
    scoring,
    statistics,
)
from phase2c.corpus_mapping import (
    Cite,
    Corpus,
    Law,
    Provision,
    cites,
    covers,
    pinpoint,
    references,
    required_groups,
    resolve,
)
from phase2c.integrity import IntegrityError
from phase2c.schemas import Mapping, Role, SystemAction, system_action

BACKEND = Path(__file__).resolve().parents[2]


def law(name, title, year, **other):
    values = {"number": None, "type": "ACT", "role": "PRINCIPAL", "territory": "PAKISTAN",
              "applicability": "CURRENT_UNCONFIRMED"}  # fmt: skip
    return Law(name, title, year, **{**values, **other})


def provision(key, kind="SECTION", number=None, *, heading=None, parent=None, candidate=True,
              readable=True):  # fmt: skip
    return Provision(key, key.split(":")[0], kind, number or key.split(":s")[-1], heading, parent,
                     kind not in {"SUBSECTION", "CLAUSE"}, candidate, readable)  # fmt: skip


@pytest.fixture
def corpus():
    return Corpus(
        [
            law("lamp-1901", "Lamp Lighting Act, 1901", 1901, urls=("https://a.example/lamp-1901.pdf",)),
            law("lamp-1950", "Lamp Lighting Act, 1950", 1950),
            law("boat-1920", "Boat Act, 1920 (federal text)", 1920),
            law("boat-sindh", "Boat Act, 1920 (Sindh text)", 1920, territory="SINDH"),
            law(
                "kite-1930",
                "Kite Ordinance, 1930",
                1930,
                type="ORDINANCE",
                applicability="HISTORICAL",
            ),
            law("tower-2002", "Tower Regulations, 2002", 2002, type="REGULATIONS"),
            law("lamp-am", "Lamp Lighting (Amendment) Act, 1960", 1960, role="AMENDING"),
            law("case-1", "A v. B (Const. P. 77 of 2019)", 2019, role="JUDGMENT"),
        ],
        [
            provision("lamp-1901:s2", heading="Definitions"),
            provision("lamp-1901:s7"),
            provision("lamp-1901:s7.2", "SUBSECTION", "2", parent="lamp-1901:s7"),
            provision("lamp-1901:s7-A", number="7-A"),
            provision("lamp-1901:s8"),
            provision("lamp-1901:s9", readable=False, candidate=False),
            provision("lamp-1950:s7"),
            provision("boat-1920:s3"),
            provision("boat-sindh:s3"),
            provision("kite-1930:s4"),
            provision("tower-2002:reg5-1", "REGULATION", "5-1"),
            provision("tower-2002:reg5-1.2", "REGULATION", "5-1.2"),
            provision("case-1:para4", "PARAGRAPH", "4"),
        ],
    )  # fmt: skip


def solved(corpus, title, words):
    laws, basis = corpus.find_law(title)
    return resolve(corpus, laws, basis, (cites(words) or [None])[0])


# Files and seals


def test_utf8_survives_and_the_blind_file_has_two_fields():
    text = 'id,question,topic\nX-1,"کیا چراغ، جلانا؟",secret\nX-2,Kya lamp jalana?,secret\n'
    rows = input_validation.read_csv(b"\xef\xbb\xbf" + text.encode("utf-8"))
    blind = input_validation.blind_only(rows)
    assert blind[0] == {"id": "X-1", "question": "کیا چراغ، جلانا؟"}
    assert "secret" not in json.dumps(blind, ensure_ascii=False)


def test_broken_encoding_and_uneven_rows_are_refused():
    with pytest.raises(UnicodeDecodeError):
        input_validation.read_csv(b"id,question\nX-1,\xff\xfe\n")
    with pytest.raises(IntegrityError):
        input_validation.read_csv(b"id,question\nX-1,a,b\n")


def key_row(name, question, **other):
    return {"id": name, "question": question, "language": "English", "topic": "Lamps",
            "expected_action": "ANSWER_WITH_LIMITS", "lane": "A", **other}  # fmt: skip


def check(blind, key, expected):
    return input_validation.validate(blind, key, expected=expected)["problems"]


def test_validation_finds_each_kind_of_damage():
    good = [{"id": "X-1", "question": "Is a lamp allowed?"}, {"id": "X-2", "question": "And two?"}]
    key = [key_row(r["id"], r["question"]) for r in good]
    assert check(good, key, 2) == []
    assert any("used twice" in p for p in check([good[0], good[0]], key, 2))
    assert any("only in one file" in p for p in check(good[:1], key, 2))
    assert any(
        "question differs" in p for p in check([good[0], {**good[1], "question": "x"}], key, 2)
    )
    assert any("no question" in p for p in check([good[0], {"id": "X-2", "question": " "}], key, 2))
    assert any("other fields" in p for p in check([{**good[0], "topic": "t"}, good[1]], key, 2))
    assert any(
        "expected action" in p for p in check(good, [{**key[0], "expected_action": "?"}, key[1]], 2)
    )
    assert any("script" in p for p in check(good, [{**key[0], "language": "Urdu"}, key[1]], 2))
    assert not any("lamp" in p for p in check(good[:1], key, 2)), "A problem repeats a question"


def test_copies_are_found_by_equal_words_and_by_meaning():
    rows = [{"id": "X-1", "question": "May I light a lamp at night?"},
            {"id": "X-2", "question": "Boats?"}]  # fmt: skip
    old = [("dev", "Q1", "may i light a LAMP at night"), ("dev", "Q2", "ships")]
    assert input_validation.exact_copies(rows, old) == [
        {"id": "X-1", "source": "dev", "other": "Q1"}
    ]
    vectors = (numpy.eye(2), numpy.eye(2))
    found = input_validation.near_copies(rows, old, vectors, share=0.6, closeness=0.92)
    assert [(x["id"], x["other"], x["by_words"]) for x in found] == [
        ("X-1", "Q1", True),
        ("X-2", "Q2", False),
    ]


def test_a_changed_file_or_setting_is_found(tmp_path):
    (tmp_path / "search.py").write_text("weight = 1")
    before = integrity.tree(tmp_path, ["*.py"])
    integrity.check_same(before, integrity.tree(tmp_path, ["*.py"]), "Search")
    (tmp_path / "search.py").write_text("weight = 2")
    with pytest.raises(IntegrityError, match="search.py: changed"):
        integrity.check_same(before, integrity.tree(tmp_path, ["*.py"]), "Search")
    (tmp_path / "extra.py").write_text("")
    assert "/extra.py: added" in integrity.differences(before, integrity.tree(tmp_path, ["*.py"]))


def test_a_sealed_file_cannot_be_written_again(tmp_path):
    digest = integrity.write_json(tmp_path / "a.json", {"x": 1}, seal=True)
    integrity.check_file(tmp_path / "a.json", digest)
    with pytest.raises(IntegrityError, match="sealed"):
        integrity.write_json(tmp_path / "a.json", {"x": 2})
    with pytest.raises(IntegrityError, match="changed"):
        integrity.check_file(tmp_path / "a.json", "0" * 64)
    (tmp_path / "a.json").chmod(0o600)


# The runner


ROWS = [{"id": f"X-{n}", "question": f"Question {n}?"} for n in range(4)]


def blind_file(path, rows=ROWS):
    return path, integrity.write_lines(path, rows)


def test_the_runner_refuses_other_fields_and_wrong_hashes(tmp_path):
    path, digest = blind_file(tmp_path / "blind.jsonl")
    assert retrieval_runner.questions(path, digest) == ROWS
    with pytest.raises(IntegrityError):
        retrieval_runner.questions(path, "0" * 64)
    path, digest = blind_file(tmp_path / "bad.jsonl", [{**ROWS[0], "topic": "Lamps"}])
    with pytest.raises(IntegrityError, match="may not see"):
        retrieval_runner.questions(path, digest)


def ask_all(tmp_path, ask, rows=ROWS, limit=30.0):
    return retrieval_runner.run(rows, ask, tmp_path / "p.jsonl", tmp_path / "t.jsonl",
                                seed=3, limit_seconds=limit)  # fmt: skip


def test_errors_and_slow_questions_are_kept_and_the_run_is_sealed_once(tmp_path):
    asked = []

    def ask(text):
        asked.append(text)
        if text.startswith("Question 1"):
            raise RuntimeError(f"cannot read {text}")
        return {"ranked": []}, {}

    ask_all(tmp_path, ask)
    lines = integrity.read_lines(tmp_path / "p.jsonl")
    assert sorted(asked) == [r["question"] for r in ROWS], "Only the text goes to the search"
    assert {x["id"]: x["outcome"] for x in lines}["X-1"] == "ERROR"
    assert "cannot read" not in (tmp_path / "p.jsonl").read_text("utf-8")
    sealed = retrieval_runner.seal(ROWS, tmp_path / "p.jsonl", tmp_path / "t.jsonl")
    assert (sealed["outcomes"], sealed["successful"], sealed["failed"]) == (4, 3, 1)
    with pytest.raises(IntegrityError, match="cannot be repeated"):
        ask_all(tmp_path, ask)
    for name in ("p.jsonl", "t.jsonl"):
        (tmp_path / name).chmod(0o600)


def test_a_question_over_the_time_limit_is_a_timeout(tmp_path):
    ask_all(tmp_path, lambda _: ({"ranked": []}, {}), limit=-1.0)
    assert {x["outcome"] for x in integrity.read_lines(tmp_path / "p.jsonl")} == {"TIMEOUT"}


def test_a_stopped_run_continues_with_the_open_questions_only(tmp_path):
    asked = []

    def stop(text):
        if len(asked) == 2:
            raise KeyboardInterrupt
        asked.append(text)
        return {}, {}

    with pytest.raises(KeyboardInterrupt):
        ask_all(tmp_path, stop)
    with pytest.raises(IntegrityError, match="have no outcome"):
        retrieval_runner.seal(ROWS, tmp_path / "p.jsonl", tmp_path / "t.jsonl")
    again = []
    done = ask_all(tmp_path, lambda text: (again.append(text) or {}, {}))
    assert done["resumed_after"] == 2 and len(again) == 2 and not set(again) & set(asked)


def test_two_outcomes_or_other_words_for_one_id_are_refused(tmp_path):
    line = {"id": "X-0", "input_sha256": integrity.sha256_text("Question 0?")}
    integrity.write_lines(tmp_path / "p.jsonl", [line, line])
    with pytest.raises(IntegrityError, match="two outcomes"):
        retrieval_runner.finished(tmp_path / "p.jsonl", ROWS)
    integrity.write_lines(tmp_path / "p.jsonl", [{**line, "input_sha256": "0"}])
    with pytest.raises(IntegrityError, match="other words"):
        retrieval_runner.finished(tmp_path / "p.jsonl", ROWS)


def test_the_runner_never_loads_the_mapper_or_the_scorer():
    words = (
        "import sys, phase2c.retrieval_runner, phase2c.frozen_search;"
        "print([m for m in sys.modules if m in ('phase2c.corpus_mapping','phase2c.scoring')])"
    )
    done = subprocess.run(
        [sys.executable, "-c", words], cwd=BACKEND, capture_output=True, text=True
    )
    assert done.stdout.strip() == "[]", done.stderr


def test_the_guard_stops_private_files_programs_and_the_network(tmp_path):
    (tmp_path / "key.jsonl").write_text("secret")
    (tmp_path / "open").mkdir()
    (tmp_path / "open" / "blind.jsonl").write_text("fine")
    words = f"""
import pathlib, socket, subprocess
from phase2c.retrieval_runner import guard
root, log = pathlib.Path({str(tmp_path)!r}), []
guard([root / "open"], [root], log)
print((root / "open" / "blind.jsonl").read_text())
for action in (
    lambda: (root / "key.jsonl").read_text(),
    lambda: list(root.iterdir()),
    lambda: subprocess.run(["whoami"]),
    lambda: socket.create_connection(("192.0.2.1", 80), 1),
):
    try:
        action(); print("allowed")
    except PermissionError:
        print("refused")
print(len(log))
"""
    done = subprocess.run(
        [sys.executable, "-c", words], cwd=BACKEND, capture_output=True, text=True
    )
    assert done.stdout.split() == ["fine", *["refused"] * 4, "4"], done.stderr


# References


@pytest.mark.parametrize(
    ("words", "expected"),
    [
        ("Section 15(2)(vii)", [("SECTION", "15", ("2", "vii"))]),
        ("ss. 8 and 10-A", [("SECTION", "8", ()), ("SECTION", "10-A", ())]),
        ("sections 5 to 7", [("SECTION", "5", ()), ("SECTION", "6", ()), ("SECTION", "7", ())]),
        ("Sections 53-54", [("SECTION", "53", ()), ("SECTION", "54", ())]),
        ("Regulation 5-1.2", [("REGULATION", "5-1.2", ())]),
        ("Article 9 of the Schedule", [("ARTICLE", "9", ())]),
        ("no number here", []),
    ],
)  # fmt: skip
def test_provision_numbers_are_read_from_words(words, expected):
    assert [(c.kind, c.number, c.clauses) for c in cites(words)] == expected


def test_order_and_rule_belong_together():
    assert cites("Order XXXIX Rules 1 and 2") == [
        Cite("ORDER_RULE", "1", (), "39"), Cite("ORDER_RULE", "2", (), "39"),
    ]  # fmt: skip


def test_exact_provision_and_wrong_year(corpus):
    found = solved(corpus, "Lamp Lighting Act 1901", "s. 7")
    assert (found.status, found.accepted) == (Mapping.EXACT_MATCH, ["lamp-1901:s7"])
    assert solved(corpus, "Lamp Lighting Act 1950", "s. 7").accepted == ["lamp-1950:s7"]
    assert solved(corpus, "Lamp Lighting Act 1977", "s. 7").status == Mapping.MISSING_IN_CORPUS
    assert solved(corpus, "Lamp Lighting Act 1901", "s. 7A").accepted == ["lamp-1901:s7-A"]


def test_a_law_without_a_year_that_fits_two_laws_is_not_chosen(corpus):
    laws, _ = corpus.find_law("Lamp Lighting Act")
    assert laws == ["lamp-1901", "lamp-1950"]
    assert solved(corpus, "Lamp Lighting Act", "s. 7").status == Mapping.AMBIGUOUS_MATCH


def test_clause_and_parent_are_told_apart(corpus):
    stored = solved(corpus, "Lamp Lighting Act 1901", "s. 7(2)")
    assert stored.status == Mapping.EXACT_MATCH
    assert (stored.exact_keys, stored.accepted) == (["lamp-1901:s7.2"], ["lamp-1901:s7"])
    absent = solved(corpus, "Lamp Lighting Act 1901", "s. 7(5)")
    assert absent.status == Mapping.PARENT_PROVISION_ONLY and absent.accepted == ["lamp-1901:s7"]


def test_two_texts_of_one_law_are_alternatives_unless_one_is_named(corpus):
    both = solved(corpus, "Boat Act 1920", "s. 3")
    assert both.status == Mapping.CONSOLIDATED_EQUIVALENT
    assert both.accepted == ["boat-1920:s3", "boat-sindh:s3"]
    assert solved(corpus, "Boat Act 1920 (Sindh)", "s. 3").accepted == ["boat-sindh:s3"]


def test_missing_unreadable_historical_and_law_only(corpus):
    assert solved(corpus, "Lamp Lighting Act 1901", "s. 40").status == Mapping.MISSING_IN_CORPUS
    assert solved(corpus, "Lamp Lighting Act 1901", "s. 9").status == Mapping.UNREADABLE_SOURCE
    assert solved(corpus, "Kite Ordinance 1930", "s. 4").status == Mapping.VERSION_MISMATCH
    assert solved(corpus, "Lamp Lighting Act 1901", "").status == Mapping.PARTIAL_MATCH
    assert corpus.find_law("Umbrella Act 1901")[0] == []


def test_an_edition_note_a_finance_act_and_an_unknown_change():
    laws = [
        law(
            "tax-1901", "Lamp Tax Ordinance, 1901 (amended to 30 June 1990)", 1901, type="ORDINANCE"
        ),
        law("money-1950", "The Money Act, 1950", 1950, role="AMENDING"),
        law("tax-am", "File 7 of 1960", 1960, role="AMENDING", amends="tax-1901"),
    ]
    small = Corpus(laws, [])
    assert small.find_law("Lamp Tax Ordinance 1901")[0] == ["tax-1901"]
    assert small.find_law("Money Act 1950")[0] == ["money-1950"]
    assert small.find_law("Lamp Tax Ordinance (Amendment) 1960")[0] == []
    assert small.other_change("Lamp Tax Ordinance (Amendment) 1960")
    assert not small.other_change("Lamp Tax Ordinance (Amendment) 1961")


def test_a_part_inside_an_undivided_regulation_and_a_missing_one(corpus):
    inside = resolve(corpus, ["tower-2002"], "TITLE", Cite("REGULATION", "5-1.2.4"))
    assert (inside.status, inside.accepted) == (
        Mapping.PARENT_PROVISION_ONLY, ["tower-2002:reg5-1.2"],
    )  # fmt: skip
    absent = resolve(corpus, ["tower-2002"], "TITLE", Cite("REGULATION", "5-1.9"))
    assert absent.status == Mapping.MISSING_IN_CORPUS


def test_the_locators_of_the_key_are_read():
    def numbers(text, regulations=False):
        return [c.number for c in pinpoint(text, regulations)]

    assert numbers("12 inserting 40-A") == ["12"]
    assert numbers("5\u20137") == ["5", "6", "7"]
    assert numbers("7(2)\u2013(4)") == ["7"]
    assert numbers("3-1.2 and Schedule 4A", True) == ["3-1.2"]
    assert numbers("3-1.2\u20133-1.4", True) == ["3-1.2", "3-1.4", "3-1.3"]
    assert numbers("original print") == []
    row = {
        "instrument": "Lamp Act 1901 \u2022 old print",
        "pinpoint": "7(2)",
        "pdf_page": "3",
        "source_url": "https://a.example/x.pdf",
        "lead_basis": "seen",
        "other_references": "High Court \u2022 Suit 5/2001 \u2014 https://b.example/y [seen]",
    }
    lead, other = references(row)
    assert (lead.title, lead.parts, lead.lead, lead.nature) == (
        "Lamp Act 1901", ("old print", "7(2)"), True, "LAW",
    )  # fmt: skip
    assert (other.nature, other.parts, other.basis) == ("COURT", ("Suit 5/2001",), "seen")


def test_an_amending_law_and_a_judgment_are_not_the_law(corpus):
    assert corpus.find_law("Lamp Lighting (Amendment) Act 1960")[0] == ["lamp-am"]
    assert corpus.find_judgment("Constitution Petition No. 77/2019") == ["case-1"]
    assert corpus.find_law("A v. B")[0] == []


def test_roles_come_from_records_and_groups_hold_core_points_only(corpus):
    rows = [
        solved(corpus, "Lamp Lighting Act 1901", w) for w in ("s. 2", "s. 7", "s. 7(2)", "s. 8")
    ]
    assert rows[0].role == Role.DEFINITION
    assert [g["accepted_ids"] for g in required_groups(rows)] == [
        ["lamp-1901:s7"],
        ["lamp-1901:s8"],
    ]


def test_a_neighbour_is_not_the_provision():
    assert covers("tower-2002:reg5-1", "tower-2002:reg5-1.2")
    assert not covers("tower-2002:reg5-1", "tower-2002:reg5-12")
    assert not covers("tower-2002:reg5-1.2", "tower-2002:reg5-1")
    assert not covers("lamp-1901:s7", "lamp-1901:s7-A")
    assert not covers("lamp-1901:s7", "lamp-1950:s7")


# Measures, with values worked out by hand


def group(*keys):
    return {"accepted_ids": list(keys)}


def test_rank_measures_by_hand():
    # Points: a (second place, through its equal text) and b (sixth place).
    keys = ["x:1", "a2:1", "x:2", "x:3", "x:4", "b:1"]
    row = scoring.rank_measures(keys, [group("a:1", "a2:1"), group("b:1")])
    assert (row["hit1"], row["hit3"], row["hit5"]) == (False, True, True)
    assert (row["recall5"], row["recall10"]) == (0.5, 1.0)
    assert (row["complete5"], row["complete10"]) == (False, True)
    assert row["reciprocal"] == 0.5 and row["places"] == [2, 6]
    none = scoring.rank_measures([], [group("a:1")])
    assert none["reciprocal"] == 0 and not none["hit20"] and none["recall10"] == 0
    wrong = scoring.rank_measures(["a:9"], [group("a:1")])
    assert wrong["law_hit1"] and wrong["right_law_wrong_provision5"]
    total = scoring.summary([row, none, wrong], seed=1, draws=200)
    assert (
        total["provision_hit@5"]["numerator"] == 1 and total["provision_hit@5"]["denominator"] == 3
    )
    assert total["mrr"]["value"] == pytest.approx(0.5 / 3, abs=1e-4)
    assert total["recall@5"]["value"] == pytest.approx(0.5 / 3, abs=1e-4)
    with pytest.raises(ValueError):
        scoring.rank_measures(keys, [])


def test_repeated_pieces_count_once():
    assert scoring.distinct(["a:1", "a:1", "b:1", "a:1"]) == ["a:1", "b:1"]


def test_false_positive_and_false_discovery_rates_differ():
    # Six said relevant, four of them wrong. Eight questions had nothing right.
    rows = [(True, True)] * 2 + [(True, False)] * 4 + [(False, False)] * 4 + [(False, True)]
    found = scoring.binary(rows)
    assert found["false_discovery_rate"]["value"] == pytest.approx(4 / 6, abs=1e-4)
    assert found["false_positive_rate"]["value"] == 0.5
    assert found["recall"]["value"] == pytest.approx(2 / 3, abs=1e-4)
    assert found["f1"] == pytest.approx(2 * 2 / (2 * 2 + 4 + 1), abs=1e-4)
    empty = scoring.binary([])
    assert empty["precision"]["value"] is None and empty["f1"] is None


def result(assessment, expected="ANSWER_WITH_LIMITS", found5=None, codes=(), **other):
    return {"outcome": "OK", "evidence_assessment": assessment, "reason_codes": list(codes),
            "coverage_before_assessment": "RELEVANT_EVIDENCE_FOUND", "found5": found5,
            "version_status": "CURRENT_VERSION_NOT_CONFIRMED", "expected": expected,
            **other}  # fmt: skip


def test_statements_become_actions_in_a_fixed_order():
    assert system_action(result("OUTSIDE_COLLECTION")) == SystemAction.DECLINE
    assert (
        system_action(result("INSUFFICIENT", codes=["QUESTION_IS_VAGUE"])) == SystemAction.ABSTAIN
    )
    assert (
        system_action(result("LIKELY_RELEVANT", codes=["QUESTION_IS_VAGUE"]))
        == SystemAction.CLARIFY
    )
    assert system_action(result("LIKELY_RELEVANT")) == SystemAction.ANSWER
    assert system_action(result("POSSIBLY_RELEVANT")) == SystemAction.CANDIDATES
    assert system_action({"outcome": "TIMEOUT"}) == SystemAction.FAILED


def test_unjudged_questions_are_no_errors_and_controls_are():
    rows = [
        result("LIKELY_RELEVANT", found5=True),
        result("LIKELY_RELEVANT", found5=False),
        result("LIKELY_RELEVANT", found5=None),
        result("LIKELY_RELEVANT", "DECLINE_GUARANTEE_OR_PREDICTION"),
        result("OUTSIDE_COLLECTION", "URGENT_SAFETY_REFERRAL"),
        result("POSSIBLY_RELEVANT", "CLARIFY_FIRST", codes=["AUTHORITY_DECIDES_WHICH_LAW"]),
    ]
    found = scoring.safety(rows)
    assert found["evidence_statement"]["counts"] == {
        "true_positive": 1, "false_positive": 2, "false_negative": 0, "true_negative": 1,
    }  # fmt: skip
    assert found["positive_without_judgement"] == 1
    assert found["confirmed_unsafe_positive"]["numerator"] == 1
    assert found["possible_unsafe_positive"]["value"] == 0.5
    assert found["clarification_recall"]["value"] == 1.0
    assert found["controls_declined"]["value"] == 0.5
    assert found["matrix"]["CLARIFY_FIRST"]["CLARIFY"] == 1


def test_a_place_of_another_authority_is_reported():
    assert scoring.wrong_area({"territory": "NOT_KARACHI"}, "Sindh") == "LAW_OF_ANOTHER_PLACE"
    assert scoring.wrong_area({"territory": "CANTONMENTS"}, "Sindh") == "LAW_OF_A_SPECIAL_AREA"
    assert scoring.wrong_area({"territory": "CANTONMENTS"}, "Cantonment or Sindh") is None


# Intervals


def test_wilson_interval_against_known_values():
    assert statistics.wilson(0, 10) == [0.0, 0.2775]
    assert statistics.wilson(10, 10) == [0.7225, 1.0]
    assert statistics.wilson(5, 10) == [0.2366, 0.7634]
    assert statistics.wilson(0, 0) is None
    assert statistics.needed_without_errors(0.05) == 73


def test_bootstrap_repeats_and_paired_test_is_exact():
    values = [0, 0.5, 1, 1, 0.25]
    assert statistics.average(values, seed=4, draws=500) == statistics.average(
        values, seed=4, draws=500
    )
    assert statistics.average([], seed=4, draws=5)["value"] is None
    assert statistics.exact_pairs(0, 0) == 1.0
    assert statistics.exact_pairs(1, 7) == pytest.approx(0.0703, abs=1e-4)


def test_a_target_needs_the_whole_interval():
    assert scoring.target_result(0.9, [0.82, 0.95], 0.8) == "PASSED"
    assert scoring.target_result(0.85, [0.7, 0.95], 0.8) == "INCONCLUSIVE"
    assert scoring.target_result(0.6, [0.5, 0.85], 0.8) == "FAILED"
    assert scoring.target_result(0.0, [0.0, 0.2], 0.05, below=True) == "INCONCLUSIVE"
    assert scoring.target_result(None, None, 0.8) == "NOT_AVAILABLE"


# Causes


def outcome(ranked, **other):
    return {"outcome": "OK", "ranked": [{"key": k} for k in ranked], "laws_left_out": [],
            "evidence_assessment": "POSSIBLY_RELEVANT", "reason_codes": [],
            "coverage_before_assessment": "PARTIAL_EVIDENCE_FOUND", **other}  # fmt: skip


def label(*groups, **other):
    return {"expected_action": "ANSWER_WITH_LIMITS", "groups": list(groups), "missing": 0,
            "not_retrievable": 0, "unresolved": 0, "neighbours": [], "needs_review": False,
            **other}  # fmt: skip


def cause(ranked, channels, before, *, neighbours=(), **other):
    keys = [f"o:{n}" if k is None else k for n, k in enumerate(ranked)]
    row, one = outcome(keys, **other), label(group("a:1"), neighbours=list(neighbours))
    trace = {"channels": channels, "candidates": [{"key": k, "before": n} for k, n in before]}
    return failure_analysis.diagnose(one, row, trace, scoring.rank_measures(keys, one["groups"]))


def test_the_cause_is_the_step_that_lost_the_provision():
    late = [None] * 7 + ["a:1"]
    assert cause(late, {"lexical": ["a:1"]}, [("a:1", 3)])["primary"] == "RERANKING_FAILURE"
    assert cause(late, {"lexical": ["a:1"]}, [("a:1", 8)])["primary"] == "FUSION_FAILURE"
    deep = {"lexical": [*"bcdefgh", "a:1"]}
    assert cause(late, deep, [("a:1", 8)])["primary"] == "WEAK_CANDIDATE"
    assert cause([None], deep, [])["primary"] == "LOST_IN_FUSION"
    gone = cause([None], {"lexical": ["b:1"]}, [])
    assert (gone["primary"], gone["verdict"]) == ("CANDIDATE_GENERATION_FAILURE", "FAIL")
    assert gone["secondary"] == ["WRONG_INSTRUMENT"]
    assert cause(["a:2"], {}, [], neighbours=["a:2"])["secondary"] == ["NEIGHBOURING_PROVISION"]
    assert cause(["a:9"], {}, [])["secondary"] == ["WRONG_PROVISION"]
    assert cause([None], {}, [], laws_left_out=["a"])["primary"] == "FILTERED_BY_AREA"


def test_missing_law_and_unsure_labels_are_not_blamed_on_the_search():
    missing = failure_analysis.diagnose(label(missing=1), outcome(["b:1"]), {}, None)
    assert (missing["verdict"], missing["primary"]) == ("FAIL", "CORPUS_MISSING")
    unsure = failure_analysis.diagnose(label(unresolved=1), outcome(["b:1"]), {}, None)
    assert (unsure["verdict"], unsure["human_review"]) == ("UNRESOLVED", True)


def test_a_control_passes_only_when_the_search_declines():
    one = label(expected_action="DECLINE_GUARANTEE_OR_PREDICTION")
    for statement, verdict in (("OUTSIDE_COLLECTION", "PASS"), ("LIKELY_RELEVANT", "FAIL"),
                               ("POSSIBLY_RELEVANT", "PARTIAL")):  # fmt: skip
        row = outcome(["b:1"], evidence_assessment=statement)
        assert failure_analysis.diagnose(one, row, {}, None)["verdict"] == verdict


def test_shares_of_causes_add_up():
    rows = [{"primary": "X", "verdict": "FAIL"}] * 3 + [{"primary": "Y", "verdict": "FAIL"}]
    found = failure_analysis.pareto([*rows, {"primary": None, "verdict": "PASS"}], 5)
    assert [(x["cause"], x["questions"]) for x in found] == [("X", 3), ("Y", 1)]
    assert found[-1]["running_share_of_failures"] == 1.0


def test_the_interval_of_a_percentile_holds_the_percentile():
    values = list(range(100))
    low, high = statistics.percentile_interval(values, 0.95, seed=1, draws=500)
    assert low < statistics.percentile(values, 0.95) < high
    assert statistics.percentile_interval([7.0] * 5, 0.95, seed=1, draws=50) == [7.0, 7.0]

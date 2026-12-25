"""Splitting laws into provisions, on made-up text that copies the hard layouts we met."""

import pytest

from app.domains.karachi_property.legal_corpus import amendments, normalization, parsing, references
from tests.legal_corpus_support import FILLER, LAW, by_id, instrument, pages, parse


def test_sections_are_found_in_the_body_and_not_in_the_contents_list():
    found, report = parse(LAW)
    items = by_id(found)
    assert [i for i in items if i in {"s1", "s2", "s3", "s3-A", "s4"}] == [
        "s1",
        "s2",
        "s3",
        "s3-A",
        "s4",
    ]
    assert items["s1"].pdf_page == 2
    assert items["s3"].heading == "Fair rent"
    assert items["s3"].path[0].startswith("CHAPTER II")
    assert report["missing_numbers"] == []


def test_nested_subsections_and_clauses_keep_their_parents():
    items = by_id(parse(LAW)[0])
    assert items["s1.2"].parent_id == "test-law:s1"
    assert [items[f"s2.{x}"].kind for x in "abc"] == ["CLAUSE"] * 3
    for item in items.values():
        if item.parent_id:
            parent = items[item.parent_id.split(":")[1]]
            assert parent.start <= item.start and item.end <= parent.end


def test_a_provision_can_run_over_two_pages_and_keeps_proviso_and_explanation():
    item = by_id(parse(LAW)[0])["s3"]
    assert (item.pdf_page, item.end_page) == (3, 4)
    assert {"HAS_PROVISO", "HAS_EXPLANATION", "EDITOR_NOTE_INSIDE"} <= set(item.flags)


def test_original_words_are_never_changed():
    texts = ["1. Title.\u2014 Caf\u0065\u0301  words   stay.\n" + FILLER, "2. End.\u2014 " + FILLER]
    found, _ = parse(texts)
    whole = normalization.join_pages(pages(texts))
    first = found[0]
    assert "Cafe\u0301  words   stay" in whole[first.start : first.end]
    assert normalization.normalize(whole[first.start : first.end]).startswith(
        "1. Title.\u2014 Caf\u00e9 words stay."
    )


def test_ids_do_not_change_between_runs_or_when_a_later_section_changes():
    first = [i.id for i in parse(LAW)[0]]
    assert first == [i.id for i in parse(LAW)[0]]
    changed = [*LAW[:-1], LAW[-1].replace("hereby", "now")]
    assert first == [i.id for i in parse(changed)[0]]


def test_roman_clauses_and_chapters():
    assert parsing.CLAUSE.search("(iv) a house;").group(1) == "iv"
    assert parsing.CHAPTER.search("CHAPTER XIV\nAPPEALS").group(1) == "CHAPTER XIV"
    assert [amendments.roman(n) for n in (4, 9, 14, 40, 97)] == ["IV", "IX", "XIV", "XL", "XCVII"]


def test_a_number_used_twice_gets_its_own_id_and_its_own_clauses():
    section = (
        "2. Meaning.\u2014 (1) First.\n(2) Second:\n(2A) one:\n(a) x house;\n(b) y house;\n"
        "(2A) two:\n(a) p flat;\n(b) q flat;\n" + FILLER
    )
    items = by_id(
        parse(["1. Title.\u2014 " + FILLER + "\n" + section, "3. End.\u2014 " + FILLER])[0]
    )
    again = items["s2.2A~2"]
    owned = [i for i in items.values() if i.parent_id == again.id]
    assert len(owned) == 2
    assert all(again.start <= i.start and i.end <= again.end for i in owned)


def test_schedule_entries_belong_to_the_schedule():
    entries = "".join(f"{n}. Suit number {n} for a thing. Three years.\n" for n in range(1, 9))
    items = by_id(parse([*LAW[:-1], LAW[-1].replace("1. First form of notice.\n", entries)])[0])
    assert items["schedule-i"].kind == "SCHEDULE"
    assert items["schedule-i.7"].kind == "SCHEDULE_ITEM"
    assert items["schedule-i.7"].parent_id == "test-law:schedule-i"
    assert items["s4"].end <= items["schedule-i"].start


def test_decimal_regulations_keep_their_levels_and_ignore_measurements():
    body = "".join(
        f"3-2.{n} Rule number {n} about walls.\n3-2.{n}.1 " + FILLER + "\n" for n in range(1, 20)
    )
    text = body.replace("walls.\n", "walls of at least 2.5 feet.\n", 1)
    items = by_id(parse([text], type="REGULATIONS")[0])
    assert items["reg3-2.4.1"].parent_id == "test-law:reg3-2.4"
    assert "reg2.5" not in items


def test_amending_laws_do_not_yield_sections_for_the_words_they_insert():
    texts = [
        "1. Short title.\u2014 This Act may be called the Test (Amendment) Act, 1995. " + FILLER,
        "2. Amendment of section 3.\u2014 In the Ordinance, for section 3, the following shall be "
        "substituted:\u2014\n\u201c3. Fair rent.\u2014 The rent shall be fair.\u201d\n"
        "3. Insertion of section 9-A.\u2014 After section 9, the following "
        "shall be inserted:\u2014\n"
        "\u201c9-A. Appeals.\u2014 There is an appeal.\u201d " + FILLER,
    ]
    law = instrument(id="test-am", role="AMENDING", amends="test-law", number="IV of 1995")
    found, _ = parsing.parse_document(law, "test-am", "0" * 64, pages(texts))
    assert [i.number for i in found if i.parent_id is None] == ["1", "2", "3"]
    text = normalization.join_pages(pages(texts))
    rows = amendments.from_amending_law(law, found, text, {("test-law", "3"): "test-law:s3"})
    assert [(r["relation"], r["target_number"]) for r in rows] == [
        ("SUBSTITUTES", "3"),
        ("INSERTS", "9"),
    ]
    assert rows[0]["target_provision"] == "test-law:s3"
    assert rows[1]["target_provision"] is None


def test_scanned_text_is_labelled_and_tables_keep_their_lines():
    table = "Plot size\nFAR\n400 sq yds | 1:3\n600 sq yds | 1:4\n" * 3
    found, report = parse([table], method="ocr", type="FORM")
    assert report["structure"] == "PAGES"
    assert found[0].text_status == "OCR_UNVERIFIED"
    assert "400 sq yds | 1:3\n600 sq yds | 1:4" in table[found[0].start : found[0].end]


def linked(texts=LAW, **changes):
    law, other = (
        instrument(**changes),
        instrument(id="tpa-1882", title="Transfer of Property Act, 1882", year=1882, type="ACT"),
    )
    found, _ = parsing.parse_document(law, "test-law", "0" * 64, pages(texts))
    lookup = references.section_lookup(found) | {("tpa-1882", "15"): "tpa-1882:s15"}
    titles = references.TitleIndex({law.id: law, other.id: other})
    text = normalization.join_pages(pages(texts))
    return references.extract_edges(law, "test-law", text, found, titles, lookup)


def test_references_are_resolved_only_when_the_text_names_the_target():
    edges = {e.target_label: e for e in linked()}
    inside = edges["section 2"]
    assert (inside.relation, inside.target_provision) == ("SUBJECT_TO", "test-law:s2")
    outside = edges["section 15 of Transfer of Property Act, 1882"]
    assert outside.target_provision == "tpa-1882:s15"
    unknown = next(e for label, e in edges.items() if "Old Test Ordinance" in label)
    assert (unknown.resolution, unknown.target_instrument) == ("UNRESOLVED", None)


def test_a_bare_section_number_in_a_judgment_is_not_guessed():
    texts = ["1. The tenant relied on section 15.\n" + FILLER, "2. The appeal fails.\n" + FILLER]
    edges = linked(texts, role="JUDGMENT", type="JUDGMENT")
    assert [e.resolution for e in edges] == ["UNRESOLVED"]


@pytest.mark.parametrize(
    ("mentioned", "expected"),
    [
        ({"copy": True}, "CURRENT_UNCONFIRMED"),
        ({"copy": False}, "AMENDMENT_CHAIN_INCOMPLETE"),
        ({"copy": None}, "AMENDMENT_CHAIN_INCOMPLETE"),
        ({}, "AMENDMENT_CHAIN_INCOMPLETE"),
    ],
)
def test_a_missing_amendment_lowers_the_status(mentioned, expected):
    assert (
        amendments.applicability(instrument(), [{"mentioned_in_copy": mentioned}]).value == expected
    )


def test_no_known_amendment_never_means_confirmed():
    assert amendments.applicability(instrument(), []).value == "CURRENT_UNCONFIRMED"
    old = instrument(applicability="HISTORICAL")
    assert amendments.applicability(old, []).value == "HISTORICAL"


def test_footnotes_become_amendment_rows_and_numbers_match_in_either_style():
    law = instrument()
    found, _ = parse(LAW)
    text = normalization.join_pages(pages(LAW))
    rows = amendments.from_footnotes(
        law, "test-law", found, text, {("test-law", "IV of 1995"): "test-am"}
    )
    assert [(r["relation"], r["amending_instrument"]) for r in rows] == [("SUBSTITUTES", "test-am")]
    assert amendments.law_number("14", "79") == "XIV of 1979"
    assert amendments.reflected("Subs. by Ord. XIV of 79", "XIV of 1979")
    assert not amendments.reflected("Subs. by Ord. XIV of 1980", "XIV of 1979")


def test_the_title_of_the_next_chapter_is_not_part_of_a_section():
    texts = ["1. One.\u2014 " + FILLER + "\nCHAPTER II\nDuties\n2. Two.\u2014 " + FILLER]
    first = by_id(parse(texts)[0])["s1"]
    assert "CHAPTER II" not in texts[0][first.start : first.end]


@pytest.mark.parametrize(
    "note",
    [
        "In section 14 for proviso to sub-section (1) substituted vide Sind Ordinance XII",
        "The Sub-section (4) of Sect. 14 is omitted Vide Sind Ordinance No. II of 1980.",
        "1Ins. by Act No. XX of 1929, s. 13.",
    ],
)
def test_editors_notes_are_recognised(note):
    assert parsing.EDITOR_NOTE.search("The law.\n" + note)
    assert not parsing.EDITOR_NOTE.search("The rent added by the tenant shall be paid.")


def test_a_note_after_the_signature_is_not_part_of_the_last_paragraph():
    note = "\nJUDGE\nAdditional note: parks must stay open. " + FILLER * 3
    texts = ["1. Facts.\n" + FILLER + "\n2. The petition is allowed.\n" + FILLER + note]
    items = by_id(parse(texts, role="JUDGMENT", type="JUDGMENT")[0])
    assert "Additional note" not in texts[0][items["para2"].start : items["para2"].end]
    assert "paraafter-signature" in items


def test_an_amended_regulation_with_a_footnote_mark_is_its_own_unit():
    rows = [f"5-1.{n}. Rule title {n}\n{FILLER}" for n in range(1, 40)]
    rows[16] = f"2[5-1.17. Withdrawal of Allotment\n{FILLER}]"
    rows[17] = f"*[5-1.18. Transfer\n{FILLER}]"
    provisions, _ = parse(["\n".join(rows)], role="SUBORDINATE", type="REGULATIONS")
    numbers = {p.number for p in provisions}
    assert {"5-1.16", "5-1.17", "5-1.18", "5-1.19"} <= numbers


def test_a_letter_after_a_decimal_number_does_not_join_two_definitions():
    rows = [f'2-{n}. "Term {n}" means something. {FILLER}' for n in range(1, 40)]
    rows.insert(12, f'1[2-12a. "Architect" means a registered person. {FILLER}]')
    rows.insert(20, f'2[2-19 (a). "Layout Plan" as defined elsewhere. {FILLER}]')
    items = by_id(parse(["\n".join(rows)], role="SUBORDINATE", type="REGULATIONS")[0])
    assert {"reg2-12", "reg2-12a", "reg2-13", "reg2-19", "reg2-19a", "reg2-20"} <= set(items)
    assert items["reg2-12"].end <= items["reg2-12a"].start


def test_pages_that_were_scanned_twice_or_out_of_order_keep_their_units():
    rows = [f"5-1.{n}. Rule title {n}\n{FILLER}" for n in range(1, 40)]
    again = [f"5-1.{n}. Rule title {n}\n{FILLER}" for n in (30, 31)]
    wrap = "The limits printed in regulation\n5-1.7 shall be applied to every plot.\n1.5 feet."
    table = "Plot sizes\n120-199 70% G+2 3 ft."
    text = "\n".join([*rows, *again, wrap, table])
    provisions, report = parse([text], role="SUBORDINATE", type="REGULATIONS")
    items = by_id(provisions)
    assert report["units_out_of_order"] == 2
    assert items["reg5-1.30"].start < items["reg5-1.30~2"].start
    assert "Rule title 31" not in text[items["reg5-1.30~2"].start : items["reg5-1.30~2"].end]
    assert not [name for name in items if "199" in name or name == "reg5-1.7~2"]


@pytest.mark.parametrize(
    "words,target,basis",
    [
        ("Section 9 of the Transfer of Property Act applies.", "tpa-1882", "TITLE_WITHOUT_YEAR"),
        ("Section 9, CPC applies.", "cpc-1908", "SHORT_NAME"),
        ("Section 9 of the Motor Vehicles Act applies.", None, "EXPLICIT_TEXT"),
    ],
)
def test_a_law_named_without_its_year_is_found_only_if_it_is_clear(words, target, basis):
    laws = {
        "tpa-1882": instrument(id="tpa-1882", title="Transfer of Property Act, 1882", year=1882),
        "test-law": instrument(role="JUDGMENT", type="JUDGMENT"),
    }
    text = "1. " + words + " " + FILLER + "\n2. " + FILLER
    found, _ = parsing.parse_document(laws["test-law"], "test-law", "0" * 64, pages([text]))
    sections = {("tpa-1882", "9"): "tpa-1882:s9", ("cpc-1908", "9"): "cpc-1908:s9"}
    edge = references.extract_edges(
        laws["test-law"], "test-law", text, found, references.TitleIndex(laws), sections
    )[0]
    assert (edge.target_instrument, edge.basis) == (target, basis)
    assert (edge.resolution == "RESOLVED") == bool(target)

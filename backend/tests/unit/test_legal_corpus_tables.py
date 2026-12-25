"""Time limits must come from their own row, not from a nearby part title."""

from app.domains.karachi_property.legal_corpus import tables


def row(number, period):
    return {"number": number, "pdf_page": 1, "period_text": period}


def test_part_titles_are_not_taken_for_a_time_limit():
    rows = [
        row("1", "Thirty days .. Part II.—Ninety days."),
        row("3", "Part I.—Thirty days. Six months. .. *"),
        row("39", "Part V.—Two years. 1[Three years]"),
    ]
    assert [r["period"] for r in tables.periods(rows)] == [
        "Thirty days",
        "Six months",
        "Three years",
    ]


def test_a_footnote_mark_glued_to_a_row_number_is_removed():
    rows = [row("51", "Three years"), row("252", "Three years"), row("54", "Three years")]
    assert [r["article"] for r in tables.periods(rows)] == ["51", "52", "54"]


def test_an_unclear_limit_stays_empty():
    assert tables.periods([row("4", "* * *")])[0]["period"] is None


def test_words_on_one_line_are_joined_from_left_to_right():
    words = [(50, 100, "years"), (10, 101, "Three "), (10, 80, "contd.")]
    assert [text for _, text in tables.lines(words)] == ["Three years", "contd."]

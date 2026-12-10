import pytest

from app.verification.quotes import Match, Reason, Rejection, match_quote


@pytest.mark.parametrize(
    ("raw", "proposed", "original"),
    [
        ("gamma alpha omega", "alpha", "alpha"),
        ("a\r\n  b\t\u00a0c", "a b c", "a\r\n  b\t\u00a0c"),
        ("a\u2028b\u202fc", "a b c", "a\u2028b\u202fc"),
        ("A😀 ‘résumé’ “AI”", "'résumé' \"AI\"", "‘résumé’ “AI”"),
        ("«x» 日本語 e\u0301", "日本語 e\u0301", "日本語 e\u0301"),
        ("A\u00a0\u00a0B.", "A ", "A\u00a0\u00a0"),
        ("begin " + "word " * 2000 + "end", "word " * 2000 + "end", "word " * 2000 + "end"),
    ],
)
def test_returns_only_original_text_at_python_offsets(raw, proposed, original):
    result = match_quote(raw, proposed)
    assert isinstance(result, Match)
    assert result.quote == raw[result.start : result.end] == original
    assert result.start == raw.index(original)


@pytest.mark.parametrize(
    ("raw", "proposed"),
    [
        ("A  B / A B", "A B"),
        ("banana", "ana"),
        ("A ’x’ A 'x'", "'x'"),
    ],
)
def test_all_equivalent_occurrences_require_offsets(raw, proposed):
    assert match_quote(raw, proposed) == Rejection(Reason.AMBIGUOUS)
    start = raw.index(proposed)
    assert match_quote(raw, {"start": start, "end": start + len(proposed)}) == Match(
        start, start + len(proposed), proposed
    )


@pytest.mark.parametrize(
    "candidate",
    [
        "",
        "\r\n ",
        None,
        False,
        [],
        123,
        {},
        {"start": 0},
        {"end": 2},
        {"start": False, "end": 1},
        {"start": 1, "end": 1},
        {"start": 2, "end": 1},
        {"start": -1, "end": 1},
        {"start": 0, "end": 5},
        {"start": 0.0, "end": 2},
        {"start": "0", "end": 2},
        {"start": 0, "end": 2, "verified": True},
        {"start": 0, "end": 2, "quote": "bc"},
        {"start": 0, "end": 2, "quote": None},
        {"start": 0, "end": 3, "quote": "ab"},
    ],
)
def test_invalid_proposals_never_return_displayable_text(candidate):
    result = match_quote("abcd", candidate)
    assert isinstance(result, Rejection)
    assert set(result.payload()) == {"verified", "reason"}


@pytest.mark.parametrize(
    ("raw", "proposed"),
    [
        ("shall apply", "shall not apply"),
        ("may", "shall"),
        ("1–2", "1-2"),
        ("café", "cafe\u0301"),
        ("AI", "ai"),
        ("a\u200bb", "ab"),
        ("abc def", "abc … def"),
        ("hello", "<b>hello</b>"),
        ("oﬃce", "office"),
        ("‘term’", "“term”"),
        ("required.", "required!"),
    ],
)
def test_substantive_and_unicode_changes_are_rejected(raw, proposed):
    assert match_quote(raw, proposed) == Rejection(Reason.TEXT_MISMATCH)


def test_offsets_require_exact_accompanying_text():
    raw = "😀A\u00a0B."
    assert match_quote(raw, {"start": 1, "end": 4, "quote": "A B"}) == Rejection(
        Reason.TEXT_MISMATCH
    )
    assert match_quote(raw, {"start": 1, "end": 4}) == Match(1, 4, "A\u00a0B")
    assert match_quote(raw, {"start": 2, "end": 3}) == Rejection(Reason.TEXT_MISMATCH)

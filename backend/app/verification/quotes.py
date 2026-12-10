"""Matching uses Unicode code points. Every successful quotation is a source slice."""

from dataclasses import dataclass
from enum import StrEnum

# The accepted whitespace set is explicit. Zero-width and formatting controls stay literal.
SPACE = frozenset(" \t\r\n\u00a0\u202f\u2028\u2029")
QUOTES = {"“": '"', "”": '"', "‘": "'", "’": "'"}


class Reason(StrEnum):
    MALFORMED = "malformed"
    UNKNOWN_SECTION = "unknown_section"
    SOURCE_MISMATCH = "source_mismatch"
    INVALID_SPAN = "invalid_span"
    TEXT_MISMATCH = "text_mismatch"
    AMBIGUOUS = "ambiguous"
    STALE_CITATION = "stale_citation"


@dataclass(frozen=True)
class Rejection:
    reason: Reason

    def payload(self) -> dict:
        return {"verified": False, "reason": self.reason.value}


@dataclass(frozen=True)
class Match:
    start: int
    end: int
    quote: str


def normalized(text: str) -> tuple[str, list[int]]:
    """Boundary i maps to the original start of unit i, including a final sentinel."""
    chars, boundaries = [], []
    in_space = False
    for index, char in enumerate(text):
        space = char in SPACE
        if not (space and in_space):
            boundaries.append(index)
            chars.append(" " if space else QUOTES.get(char, char))
        in_space = space
    boundaries.append(len(text))
    return "".join(chars), boundaries


def match_quote(raw: str, proposal: object) -> Match | Rejection:
    if isinstance(proposal, dict):
        if set(proposal) not in ({"start", "end"}, {"start", "end", "quote"}):
            return Rejection(Reason.MALFORMED)
        start, end = proposal["start"], proposal["end"]
        if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(raw):
            return Rejection(Reason.INVALID_SPAN)
        original = raw[start:end]
        if not original.strip() or ("quote" in proposal and proposal["quote"] != original):
            return Rejection(Reason.TEXT_MISMATCH)
        return Match(start, end, original)
    if not isinstance(proposal, str) or not proposal.strip():
        return Rejection(Reason.MALFORMED)

    haystack, boundaries = normalized(raw)
    needle, _ = normalized(proposal)
    position = haystack.find(needle)
    if position < 0:
        return Rejection(Reason.TEXT_MISMATCH)
    # Include overlapping occurrences and typographic variants, even for exact matches.
    if haystack.find(needle, position + 1) >= 0:
        return Rejection(Reason.AMBIGUOUS)
    start = raw.find(proposal)
    if start >= 0:
        if raw.find(proposal, start + 1) >= 0:
            return Rejection(Reason.AMBIGUOUS)
        end = start + len(proposal)
    else:
        start, end = boundaries[position], boundaries[position + len(needle)]
    return Match(start, end, raw[start:end])

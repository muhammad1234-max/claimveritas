"""Read what amending laws say they change, and what footnotes say was changed.

Nothing here edits a law. A principal text and its amendments stay separate, and the output
says which amendments the stored copy mentions and which it does not.
"""

import re
from datetime import date

from .references import INSTRUMENT, NUMBER, Owners
from .schemas import Applicability, Instrument

MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
DATE = re.compile(
    r"(?P<day>\d{1,2})\s*(?:st|nd|rd|th)?\s*(?:day\s+of\s+)?(?P<month>January|February|March|April|May|June|"
    r"July|August|September|October|November|December)[,.]?\s*(?P<year>1[89]\d\d|20[0-3]\d)",
    re.I,
)
OWN_NUMBER = re.compile(
    r"\b(?:ACT|ORDINANCE)\s*(?:NO|N0)?\s*[.:]?\s*(?P<number>[IVXLC]+|\d+)\s+OF\s+(?P<year>1[89]\d\d|20[0-3]\d)",
    re.I,
)
SECTION = re.compile(
    rf"\b(?:section|article|rule|regulation|schedule)\s+(?P<number>{NUMBER}|[IVX]+)", re.I
)
OPERATIONS = (
    (
        "SUBSTITUTES",
        re.compile(
            r"shall\s+(?:respectively\s+)?be\s+substituted|the\s+following\s+shall\s+be\s+substituted",
            re.I,
        ),
    ),
    ("INSERTS", re.compile(r"shall\s+be\s+(?:inserted|added)", re.I)),
    ("OMITS", re.compile(r"shall\s+(?:stand\s+)?(?:be\s+)?(?:omitted|deleted)", re.I)),
    (
        "REPEALS",
        re.compile(r"(?:is|are|shall\s+stand|stands?|shall\s+be)\s+(?:hereby\s+)?repealed", re.I),
    ),
)
FOOTNOTE = re.compile(
    r"^[ \t]*(?P<mark>\d{1,2})?[ \t]*\[?(?:The\s+(?:words?|original|existing)[^\n]{0,120}?|"
    r"New\s+|Section\s+|"
    r"Sub-?section\s+|Clause\s+|Proviso\s+|Certain\s+words[^\n]{0,60})?"
    r"(?P<verb>Subs(?:tituted|\.|,)|Ins(?:erted|\.|,)|Added|Omitted|Rep(?:ealed|\.)|Amended|omitted|"
    r"substituted|inserted|added|subs\.|ins\.|rep\.)[^\n]{0,200}(?:\n[^\n]{0,120})?",
    re.M,
)
VERBS = {"s": "SUBSTITUTES", "i": "INSERTS", "a": "INSERTS", "o": "OMITS", "r": "REPEALS"}
CITED = re.compile(
    r"\b(?P<kind>Act|Ord(?:inance)?|P\.?\s?O|Order)\b\.?,?\s*(?:No\.?,?\s*)?(?P<number>[IVXLC]+|\d{1,3})\s+of\s+"
    r"(?P<year>(?:1[89]|20)?\d\d)\b",
    re.I,
)


def roman(value: int) -> str:
    out = ""
    for size, mark in (
        (100, "C"),
        (90, "XC"),
        (50, "L"),
        (40, "XL"),
        (10, "X"),
        (9, "IX"),
        (5, "V"),
        (4, "IV"),
        (1, "I"),
    ):
        while value >= size:
            out, value = out + mark, value - size
    return out


def law_number(number: str, year: str | int) -> str:
    number = roman(int(number)) if number.isdigit() else number.upper()
    year = str(year)
    if len(year) == 2:
        year = ("20" if int(year) < 40 else "19") + year
    return f"{number} of {year}"


def first_date(text: str) -> str | None:
    for match in DATE.finditer(text):
        month = MONTHS.index(match["month"][:3].lower()) + 1
        try:
            return date(int(match["year"]), month, int(match["day"])).isoformat()
        except ValueError:
            continue
    return None


def header(text: str) -> dict:
    """Number and first printed date on the opening page. The date is not called a start date."""
    top = text[:2500]
    number = OWN_NUMBER.search(top)
    commencement = re.search(
        r"(?:shall|to)\s+come\s+into\s+force\s+([^.\n]{3,90})", text[:6000], re.I
    )
    return {
        "number": law_number(number["number"], number["year"]) if number else None,
        "printed_date": first_date(top),
        "commencement_words": re.sub(r"\s+", " ", commencement[1]).strip()
        if commencement
        else None,
    }


def outside_quotes(text: str) -> str:
    return re.sub(
        r"\u201c[^\u201d]{0,12000}\u201d",
        lambda m: "\u201c" + " " * (len(m[0]) - 2) + "\u201d",
        text,
    )


def from_amending_law(instrument, provisions, text, sections) -> list[dict]:
    """One row for each operation that a numbered unit of an amending law states."""
    rows = []
    for unit in provisions:
        if unit.kind not in {"SECTION", "PAGE", "REGULATION", "RULE"} or unit.parent_id:
            continue
        body = text[unit.start : unit.end]
        plain = outside_quotes(body)
        for relation, rule in OPERATIONS:
            for match in rule.finditer(plain):
                named = list(SECTION.finditer(plain, 0, match.end()))
                if instrument.amends in {"kbtpr-2002", "kda-order-1957"}:
                    named = list(
                        re.finditer(
                            r"(?P<number>\b\d{1,2}[-.]\d{1,2}(?:[.-]\d{1,2})*)",
                            plain[: match.end()],
                        )
                    )
                number = named[-1]["number"].upper() if named else None
                start = unit.start + (named[-1].start() if named else match.start())
                rows.append(
                    {
                        "id": f"{unit.id}>am{len(rows) + 1}",
                        "relation": relation,
                        "amending_instrument": instrument.id,
                        "amending_provision": unit.id,
                        "target_instrument": instrument.amends,
                        "target_number": number,
                        "target_provision": sections.get(
                            (instrument.amends, number.replace("-", ""))
                        )
                        if number
                        else None,
                        "pdf_page": unit.pdf_page + text.count("\f", unit.start, start),
                        "start": start,
                        "end": unit.start + match.end(),
                        "quoted_blocks": body.count("\u201c"),
                        "basis": "EXPLICIT_TEXT",
                        "verification": "MACHINE_EXTRACTED",
                    }
                )
    return rows


def from_footnotes(instrument, document_id, provisions, text, by_number) -> list[dict]:
    """Rows from editors' notes such as "Subs. by Ord. No. XIV of 2001, s. 5"."""
    owners, rows = Owners(provisions), []
    for match in FOOTNOTE.finditer(text):
        cited = CITED.search(match.group(0))
        owner = owners.at(match.start())
        named = None if cited else INSTRUMENT.search(match.group(0))
        if owner is None or not (cited or named):
            continue
        if named:
            number, label = None, re.sub(r"\s+", " ", f"{named['title']}, {named['year']}")
        else:
            number = law_number(cited["number"], cited["year"])
            kind = cited["kind"].title()
            label = (
                f"{'Ordinance' if kind.startswith('Ord') and kind != 'Order' else kind} {number}"
            )
        while owner.parent_id and "." in owner.id.split(":")[-1]:
            owner = next(p for p in owners.rows if p.id == owner.parent_id)
        rows.append(
            {
                "id": f"{document_id}>note{len(rows) + 1}",
                "relation": VERBS.get(match["verb"][0].lower(), "AMENDS"),
                "amending_label": label,
                "amending_instrument": by_number.get((instrument.id, number)),
                "target_instrument": instrument.id,
                "near_provision": owner.id,
                "pdf_page": owner.pdf_page + text.count("\f", owner.start, match.start()),
                "start": match.start(),
                "end": match.end(),
                "basis": "EDITORIAL_FOOTNOTE",
                "verification": "MACHINE_EXTRACTED",
            }
        )
    return rows


def reflected(principal_text: str, number: str) -> bool:
    """Does the stored copy of a law mention this amending law by number and year?"""
    mark, year = number.split(" of ")
    return bool(re.search(rf"\b{mark}\s+of\s+(?:{year}|{year[2:]})\b", principal_text, re.I))


def applicability(instrument: Instrument, known: list[dict]) -> Applicability:
    """Never upgrade a status here. "No amendment found" is not proof that none exists."""
    if instrument.territory == "UNCLEAR":
        return Applicability.JURISDICTION_UNCLEAR
    if instrument.applicability != Applicability.CURRENT_UNCONFIRMED:
        return instrument.applicability
    for amendment in known:
        # An amending law without a readable number cannot be matched, so it counts as a gap.
        if not any(amendment["mentioned_in_copy"].values()):
            return Applicability.AMENDMENT_CHAIN_INCOMPLETE
    return Applicability.CURRENT_UNCONFIRMED

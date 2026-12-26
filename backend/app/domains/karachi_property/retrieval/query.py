"""Understand a query with fixed rules. No language model is used and nothing is answered.

The original words are always kept and always searched. What is recognised here adds an exact
lookup, an extra search with the statute's own words, and hints that move results a little.
"""

import re
from dataclasses import dataclass, field

from ..legal_corpus.references import SHORT_NAMES, roman
from .glossary import CONCEPTS, ELSEWHERE, FILLER, MIXED_PLACES, PLACES
from .limits import Limit, limits_for

URDU_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
ROMAN_URDU = re.compile(
    r"\b(?:kya|hai|hain|mein|mera|meri|mere|nahi|nahin|kaise|kab|kahan|karun|karein|karna|hun|"
    r"sakta|sakte|sakti|ghar|makan|malik|kiraya|kirayedar|zameen|qabza|behn\w*|bhai|wirasat|"
    r"raha|rahi|chahiye|dafa|tak|abhi|wapis|baghair|bina|paise|gaya|liye|walid|hissa)\b",
    re.I,
)
NUMBER = r"\d{1,3}(?:-?[A-Za-z]{1,2})?(?![\w-]*\d)"
DECIMAL = r"\d{1,2}-\d{1,2}(?:\.\d{1,2}){0,4}|\d{1,2}(?:\.\d{1,2}){1,4}"
UNIT = re.compile(
    r"(?P<word>\bsections?|\bsec\.?|\bs\.|\bu/s|\bss\.|\bdafa|دفعہ|\barticles?|\bart\.?|آرٹیکل"
    r"|\bregulations?|\breg\.?|\brules?|\bclauses?|\bpara(?:graph)?s?)\s*"
    rf"(?:no\.?\s*)?(?P<number>{DECIMAL}|{NUMBER})(?P<sub>(?:\s?\(\w{{1,4}}\))*)",
    re.I,
)
ORDER = re.compile(
    r"\border\s+(?P<order>[IVXL]+|\d{1,2})\s*,?\s*(?:rule|r\.?)\s*(?P<rule>\d{1,3}(?:-?[A-Z])?)",
    re.I,
)
BARE_DECIMAL = re.compile(r"(?<![\w.-])(\d{1,2}-\d{1,2}(?:\.\d{1,2}){0,4})(?![\w-]|\.\d)")
YEAR = re.compile(r"\b(1[89]\d\d|20\d\d)\b")
# A short question about a rule needs no facts: "What can a Consumer Court order?"
GENERAL = re.compile(
    r"(?:what|who|which|how|does (?:a|an|the)|can (?:a|an|the)|must (?:a|an|the))\b"
)
PAST = re.compile(
    r"\b(?:in|during|since|before|until|as of|on|dated?|from)\s+(?:\w+\s+){0,2}(1[89]\d\d|20\d\d)\b"
    r"|\b(?:in force|applied|covered)\b.{0,30}\b(1[89]\d\d|20\d\d)\b",
    re.I,
)
AMENDMENT = re.compile(
    r"\bamend\w*|\bsubstitut\w*|\binserted\b|\brepeal\w*|\bomitted\b|ترمیم", re.I
)
KINDS = {
    "s": ("SECTION", "ARTICLE"),
    "dafa": ("SECTION", "ARTICLE"),
    "a": ("ARTICLE", "SCHEDULE_ITEM"),
    "r": ("RULE", "REGULATION"),
    "reg": ("REGULATION", "RULE"),
    "c": ("REGULATION", "PARAGRAPH", "SECTION"),
    "p": ("PARAGRAPH",),
}
TYPE_WORDS = "act|ordinance|order|rules|regulations|regulation|by-?laws|code|bill"
# Names that people use and titles do not show. The other short names come from Phase 1B.
MORE_NAMES = {
    "rent ordinance": "srpo-1979",
    "sindh rent law": "srpo-1979",
    "sindh rented premises": "srpo-1979",
    "سندھ رینٹڈ پریمسز": "srpo-1979",
    "sindh buildings control": "sbco-1979",
    "sindh building control": "sbco-1979",
    "karachi building and town planning": "kbtpr-2002",
    "tpa": "tpa-1882",
    "sra": "specific-relief-1877",
    "mflo": "mflo-1961",
    "ppc": "ppc-1860",
    "cpc": "cpc-1908",
    "qso": "qanun-e-shahadat-1984",
    "firo": "firo-2001",
    "slga": "slga-2013",
    "constitution": "constitution-1973",
    "penal code": "ppc-1860",
    "civil procedure code": "cpc-1908",
}


@dataclass(frozen=True)
class Identifier:
    """A provision that the query names, such as section 15."""

    text: str
    kinds: tuple[str, ...]
    number: str
    sub: str = ""


@dataclass(frozen=True)
class NamedInstrument:
    id: str
    text: str
    basis: str  # TITLE, TITLE_AND_YEAR or SHORT_NAME


@dataclass(frozen=True)
class QueryAnalysis:
    query: str
    normalized: str
    language: str
    instruments: tuple[NamedInstrument, ...] = ()
    identifiers: tuple[Identifier, ...] = ()
    concepts: tuple[str, ...] = ()
    domains: dict[str, int] = field(default_factory=dict)
    territories: tuple[str, ...] = ()
    jurisdiction_explicit: bool = False
    jurisdiction_note: str = ""
    elsewhere: tuple[str, ...] = ()
    historical_year: int | None = None
    about_amendments: bool = False
    expansion: str = ""
    limits: tuple[Limit, ...] = ()
    content_words: tuple[str, ...] = ()
    vague: bool = False

    def as_dict(self) -> dict:
        return {
            "query": self.query,
            "normalized": self.normalized,
            "language": self.language,
            "instruments": [vars(x) for x in self.instruments],
            "identifiers": [vars(x) for x in self.identifiers],
            "concepts": list(self.concepts),
            "domain_hints": self.domains,
            "jurisdiction_hints": list(self.territories),
            "jurisdiction_explicit": self.jurisdiction_explicit,
            "jurisdiction_note": self.jurisdiction_note or None,
            "places_outside_karachi": list(self.elsewhere),
            "historical_year": self.historical_year,
            "about_amendments": self.about_amendments,
            "expansion": self.expansion,
            "limits": [x.name for x in self.limits],
            "vague": self.vague,
        }


def simplify(text: str) -> str:
    """Lower case, plain spaces, one spelling for the names that the laws spell in two ways."""
    text = text.translate(URDU_DIGITS).lower().replace("’", "'").replace("&", " and ")
    text = re.sub(r"\bsind\b", "sindh", text)
    text = re.sub(r"\bco-operative", "cooperative", text)
    text = re.sub(r"[^\w\s().'/-]", " ", text)
    text = re.sub(r"\bbuildings\b(?= control)", "building", text)
    return re.sub(r"\s+", " ", text).strip()


def language_of(text: str) -> str:
    letters = [c for c in text if c.isalpha()]
    urdu = sum("\u0600" <= c <= "\u06ff" for c in letters)
    if urdu > len(letters) * 0.4:
        return "ur"
    return "roman-ur" if len(ROMAN_URDU.findall(text)) >= 2 or urdu else "en"


class TitleBook:
    """Find instruments named in a query. Built from the titles in the active dataset."""

    def __init__(self, instruments):
        self.rows = []
        self.byid = {row["id"]: row for row in instruments}
        for row in instruments:
            title = re.sub(r"\([^)]*text\)|\(amended[^)]*\)|\(file[^)]*\)", "", row["title"])
            name = re.sub(r"[()]", " ", simplify(title))
            name = re.sub(r"^the ", "", re.sub(r"\s+", " ", name).strip())
            years = YEAR.findall(name)
            core = re.sub(r"\s+", " ", YEAR.sub("", name)).strip(" ,-")
            kind = re.search(rf"\b({TYPE_WORDS})$|^code of|^constitution", core)
            short = re.sub(rf"\s+(?:{TYPE_WORDS})$", "", core)
            year = str(row["year"] or (years[-1] if years else ""))
            # A short generic title is not proof that the query names the law.
            if len(short) < 4 or row["role"] == "JUDGMENT":
                continue
            self.rows.append((core, short, year, bool(kind), row))
        names = {k.lower(): v for k, v in SHORT_NAMES.items()} | MORE_NAMES
        self.names = {k: v for k, v in names.items() if v in self.byid}

    def find(self, text: str, about_amendments: bool) -> list[NamedInstrument]:
        plain = re.sub(r"\s+", " ", re.sub(r"[()]", " ", text))
        years = set(YEAR.findall(plain))
        found = []
        for core, _short, year, typed, row in self.rows:
            if row["role"] == "AMENDING" and not about_amendments:
                continue
            for name in {core, core.removeprefix("sindh "), core.removeprefix("west pakistan ")}:
                if typed and re.search(rf"\b{re.escape(name)}\b", plain):
                    found.append((len(name), core, year, row))
                    break
        # The longest title wins, so "Cantonments Act" is not read inside a longer name.
        spans, kept = [], []
        for size, core, year, row in sorted(found, key=lambda x: (-x[0], x[3]["id"])):
            name = core if core in plain else re.sub(r"^(?:sindh|west pakistan) ", "", core)
            at = plain.find(name)
            if any(a <= at and at + size <= b and size < b - a for a, b in spans):
                continue
            spans.append((at, at + size))
            kept.append((name, year, row))
        if years and any(year in years for _, year, _ in kept):
            named = {name for name, year, _ in kept if year in years}
            kept = [x for x in kept if x[1] in years or x[0] not in named]
        rows = [
            NamedInstrument(row["id"], name, "TITLE_AND_YEAR" if year in years else "TITLE")
            for name, year, row in kept
        ]
        for name, instrument in self.names.items():
            if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", plain) and not any(
                r.id == instrument or name in r.text for r in rows
            ):
                rows.append(NamedInstrument(instrument, name, "SHORT_NAME"))
        return rows


def _number(text: str) -> str:
    """`53A` and `53-a` become `53-A`. Decimal regulation numbers stay as they are."""
    text = text.upper()
    match = re.fullmatch(r"(\d+)-?([A-Z]{1,2})", text)
    return f"{match[1]}-{match[2]}" if match else text


def identifiers(text: str) -> list[Identifier]:
    found, taken = [], []
    for m in ORDER.finditer(text):
        order = m["order"].upper()
        order = roman(int(order)) if order.isdigit() else order
        found.append(Identifier(m[0], ("ORDER_RULE",), f"{order}.{_number(m['rule'])}"))
        taken.append(m.span())
    for m in UNIT.finditer(text):
        if any(a < m.end() and m.start() < b for a, b in taken):
            continue
        word = m["word"].lower().rstrip(".")
        key = (
            "a" if word.startswith(("art", "آ")) else
            "reg" if word.startswith("reg") else
            "r" if word.startswith("rule") else
            "c" if word.startswith("clause") else
            "p" if word.startswith("para") else "s"
        )  # fmt: skip
        found.append(Identifier(m[0].strip(), KINDS[key], _number(m["number"]), m["sub"].strip()))
        taken.append(m.span())
    for m in BARE_DECIMAL.finditer(text):
        if not any(a < m.end() and m.start() < b for a, b in taken):
            found.append(Identifier(m[0], KINDS["reg"], m[1]))
    return found


def analyse(query: str, titles: TitleBook, listed=None) -> QueryAnalysis:
    """`listed` replaces the topic list, for comparisons. Without it the full list is used."""
    normalized = simplify(query)
    about_amendments = bool(AMENDMENT.search(normalized))
    named = titles.find(normalized, about_amendments)
    units = identifiers(normalized)
    concepts = [c for c in (CONCEPTS if listed is None else listed) if c.said.search(normalized)]
    domains: dict[str, int] = {}
    for concept in concepts:
        for letter in concept.domains:
            domains[letter] = domains.get(letter, 0) + 1
    territories = []
    for pattern, places in PLACES:
        if pattern.search(normalized):
            territories += [p for p in places if p not in territories]
            if "DHA_CITY" in places:
                break
    note = ""
    if MIXED_PLACES.search(normalized) and not territories:
        note = (
            "The place named holds land under more than one authority. Which one controls the "
            "property decides which rules apply."
        )
    elif territories:
        note = "The place in the question points to a special authority. This is not confirmed."
    past = PAST.search(normalized)
    named_years = {str(titles.byid[n.id].get("year")) for n in named}
    years = [y for y in (past.groups() if past else ()) if y]
    year = next((int(y) for y in years if y not in named_years), None)
    words = [w for w in re.findall(r"[^\W\d_]{2,}", normalized) if w not in FILLER]
    topics = [c for c in concepts if c.topic]
    precise = [c for c in concepts if c.name not in {"plot", "home"}]  # These say too little.
    return QueryAnalysis(
        query=query,
        normalized=normalized,
        language=language_of(query),
        instruments=tuple(named),
        identifiers=tuple(units),
        concepts=tuple(c.name for c in concepts),
        domains=domains,
        territories=tuple(territories),
        jurisdiction_explicit=bool(territories),
        jurisdiction_note=note,
        elsewhere=tuple(dict.fromkeys(m[0].lower() for m in ELSEWHERE.finditer(normalized))),
        historical_year=year if year and year < 2020 else None,
        about_amendments=about_amendments,
        expansion="; ".join(dict.fromkeys(c.law for c in precise or concepts)),
        limits=tuple(limits_for(normalized)),
        content_words=tuple(dict.fromkeys(words)),
        vague=not named
        and not units
        and len(set(words)) <= 3
        and len(topics) <= 2
        and not (topics and GENERAL.match(normalized)),
    )

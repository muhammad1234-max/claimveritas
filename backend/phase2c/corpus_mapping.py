"""Turn the references of the answer key into provisions of the corpus, by identity and not by
likeness of meaning.

A law is found by its title, year and number. A provision is found by its kind and number inside
that law. Whatever cannot be found this way stays unresolved. This module sees the key and the
corpus. It never sees a search result, and it never searches.
"""

import re
from dataclasses import dataclass, field

from .schemas import CONFIDENT, Mapping, Role

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
STOP = {"the", "of", "and", "for", "in", "to", "pakistan", "west", "as", "amended", "up", "text",
        "federal", "official", "copy", "file", "marked", "approved", "no", "a", "an",
        "on"}  # fmt: skip
TYPES = {"act", "ordinance", "order", "rules", "rule", "regulations", "regulation", "code",
         "constitution", "bylaws", "notification", "policy"}  # fmt: skip
# One kind of law can be named by different words for its parts.
KINDS = {
    "SECTION": ("SECTION",),
    "ARTICLE": ("ARTICLE", "SCHEDULE_ITEM"),
    "REGULATION": ("REGULATION", "PARAGRAPH", "SECTION"),
    "RULE": ("RULE", "REGULATION", "SECTION"),
    "PARAGRAPH": ("PARAGRAPH",),
    "ORDER": ("ORDER",),
    "ORDER_RULE": ("RULE",),
    "SCHEDULE": ("SCHEDULE",),
    "PAGE": ("PAGE",),
    # A number without a word, such as "17(2)". The main parts of a law come first.
    "ANY": ("SECTION", "ARTICLE", "REGULATION", "RULE", "PARAGRAPH", "SCHEDULE_ITEM"),
}
NUMBER = r"\d+(?:[-.]\d+)*(?:\s?-?\s?(?-i:[A-Z]{1,2})(?![a-zA-Z]))?(?:-\d+)*"
CLAUSES = r"(?:\s*\(\s*[0-9a-zA-Z]{1,5}\s*\))*"
ONE = rf"{NUMBER}{CLAUSES}"
MANY = rf"{ONE}(?:\s*(?:,|and|&|to|\u2013|\u2014|/|;|or)\s*(?:and\s+)?{ONE})*"
WORDS = (
    ("SECTION", r"(?:\bsections?|\bsecs?\.?|\bss?\.|\u00a7{1,2}|\bss?(?=\s*\d))"),
    ("ARTICLE", r"(?:\barticles?|\barts?\.?)"),
    (
        "REGULATION",
        r"(?:\b(?:sub-?)?regulations?|\bregs?\.?|\bby-?laws?(?=\s*\d)|\bclauses?|\bcl\.)",
    ),
    ("PARAGRAPH", r"(?:\bparagraphs?|\bparas?\.?)"),
    ("RULE", r"(?:\brules?|\brr?\.)"),
)
ORDER_RULE = re.compile(
    rf"\b(?:order|o\.)\s*([IVXLC]+|\d+)\s*(?:-?\s*([A-Z]))?\s*,?\s*(?:rules?|rr?\.)\s*({MANY})",
    re.I,
)  # fmt: skip
PLAIN = [(kind, re.compile(rf"{word}\s*(?:nos?\.?\s*)?({MANY})", re.I)) for kind, word in WORDS]
ITEM = re.compile(rf"({NUMBER})({CLAUSES})")
RANGE = re.compile(rf"({ONE})\s*(?:to|\u2013|\u2014)\s*({ONE})")


@dataclass(frozen=True)
class Cite:
    kind: str
    number: str
    clauses: tuple[str, ...] = ()
    order: str | None = None


def roman(value: str) -> str:
    if value.isdigit():
        return value
    total, last = 0, 0
    for letter in reversed(value.upper()):
        size = ROMAN[letter]
        total += size if size >= last else -size
        last = max(last, size)
    return str(total)


def same_number(value: str) -> str:
    """`7A`, `7-A` and `7 A` are one number, and so are `25-10.1` and `25.10.1`."""
    value = value.split("~")[0].upper()
    value = re.sub(r"(?<=\d)\s*-?\s*(?=[A-Z])", ".", re.sub(r"\s+", " ", value.strip()))
    return re.sub(r"[\s.\-]+", ".", value).strip(".")


def _items(kind: str, text: str, order: str | None = None) -> list[Cite]:
    found = []
    if kind != "REGULATION":  # "53-54" is a range of sections, but one number in regulations.
        text = re.sub(r"\b(\d+)-(\d+)\b", r"\1 to \2", text)
    for match in RANGE.finditer(text):
        first, last = (ITEM.match(x)[1] for x in match.groups())
        if first.isdigit() and last.isdigit() and 0 < int(last) - int(first) <= 10:
            found += [Cite(kind, str(n), (), order) for n in range(int(first), int(last) + 1)]
    for match in ITEM.finditer(text):
        clauses = tuple(re.findall(r"[0-9a-zA-Z]+", match[2]))
        cite = Cite(kind, match[1], clauses, order)
        if not any(same_number(cite.number) == same_number(c.number) for c in found):
            found.append(cite)
    return found


def cites(text: str) -> list[Cite]:
    """Every provision number that the words name, in the order of the text."""
    found, taken = [], []
    for match in ORDER_RULE.finditer(text):
        order = roman(match[1]) + (f".{match[2].upper()}" if match[2] else "")
        found += [(match.start(), c) for c in _items("ORDER_RULE", match[3], order)]
        taken.append(match.span())
    for kind, pattern in PLAIN:
        for match in pattern.finditer(text):
            if any(a < match.end() and match.start() < b for a, b in taken):
                continue
            found += [(match.start(), c) for c in _items(kind, match[1])]
            taken.append(match.span())
    return list(dict.fromkeys(c for _, c in sorted(found, key=lambda x: x[0])))


@dataclass(frozen=True)
class Law:
    id: str
    title: str
    year: int | None
    number: str | None
    type: str
    role: str
    territory: str
    applicability: str
    urls: tuple[str, ...] = ()
    amends: str | None = None


@dataclass(frozen=True)
class Provision:
    key: str
    law: str
    kind: str
    number: str
    heading: str | None
    parent: str | None
    unit: bool  # A search result can be this provision itself.
    candidate: bool
    readable: bool


def title_words(title: str) -> frozenset[str]:
    title = title.casefold().replace("co-operative", "cooperative").replace("by-laws", "bylaws")
    title = re.sub(
        r"\((?:as )?amended (?:up )?to [^)]*\)", " ", title
    )  # The edition, not the name.
    title = title.replace("powers-of-attorney", "power attorney").replace("bye-laws", "bylaws")
    words = re.findall(r"[^\W\d_]+", title.replace("\u2019", "'").replace("'s", ""))
    fixed = {"sind": "sindh", "premise": "premises", "powers": "power", "societies": "society",
             "lands": "land", "properties": "property", "immoveable": "immovable",
             "buildings": "building"}  # fmt: skip
    return frozenset(fixed.get(w, w) for w in words if w not in STOP and len(w) > 1)


def years(text: str) -> set[int]:
    return {int(x) for x in re.findall(r"\b(1[89]\d\d|20\d\d)\b", text)}


class Corpus:
    """The identity data of laws and provisions, without a way to search their words."""

    def __init__(self, laws: list[Law], provisions: list[Provision]):
        self.laws = {x.id: x for x in laws}
        self.words = {x.id: title_words(x.title) for x in laws}
        self.provisions = {}
        for p in provisions:  # Copies of one law share their keys. The usable copy counts.
            old = self.provisions.get(p.key)
            if old is None or (p.candidate, p.readable) > (old.candidate, old.readable):
                self.provisions[p.key] = p
        self.numbers: dict[tuple[str, str], list[Provision]] = {}
        for p in self.provisions.values():
            self.numbers.setdefault((p.law, self.plain(p)), []).append(p)
        self.urls = {}
        for law in laws:
            for url in law.urls:
                self.urls.setdefault(self.file(url), set()).add(law.id)

    @staticmethod
    def file(url: str) -> str:
        """The name of the file, because one official file is often served from two addresses."""
        return url.split("#")[0].split("?")[0].rstrip("/").rsplit("/", 1)[-1].casefold()

    @staticmethod
    def plain(p: Provision) -> str:
        number = p.number
        if p.kind == "RULE":
            number = re.sub(r"^r(?=\d)", "", number)
        return same_number(number)

    # Laws

    def find_law(self, title: str, url: str = "", amending: bool | None = None):
        """Ids of the law, and how it was found. Several ids are real alternatives."""
        wanted, dates = title_words(title), years(title)
        if amending is None:
            amending = bool({"amendment", "amending"} & wanted)
        rows = []
        for law in self.laws.values():
            if (law.role == "AMENDING") != amending or law.role == "JUDGMENT":
                continue
            own = self.words[law.id]
            known = years(law.title) | ({law.year} if law.year else set())
            if dates and known and not dates & known:
                continue
            if wanted & TYPES and own & TYPES and not self._types(wanted) & self._types(own):
                continue
            a, b = wanted - {"sindh"}, own - {"sindh"}
            if not a or not b:
                continue
            if "sindh" in wanted and "sindh" not in own and law.territory != "SINDH":
                continue
            rows.append((a == b, len(a & b) / len(a | b), len(a & b) / len(b), law))
        exact = [r[3] for r in rows if r[0]]
        if exact:
            return self._alternatives(exact, wanted), "TITLE_AND_YEAR" if dates else "TITLE"
        # Extra words are common, such as "as applied in Sindh". Missing ones are not accepted.
        near = [r for r in rows if r[2] == 1 and r[1] >= 0.6 and dates]
        if near:
            top = max(r[1] for r in near)
            return self._alternatives([r[3] for r in near if r[1] == top], wanted), "TITLE_WORDS"
        if not amending and self._equal(wanted, dates):
            return self.find_law(title, url, True)  # A Finance Act changes laws without saying so.
        return self._by_file(url)

    def _equal(self, wanted, dates) -> bool:
        return any(self.words[x.id] == wanted and x.year in dates for x in self.laws.values()
                   if x.role == "AMENDING")  # fmt: skip

    def _by_file(self, url: str):
        ids = self.urls.get(self.file(url)) if url else None
        if ids and len(self.file(url)) > 6:
            return sorted(ids), "OFFICIAL_FILE"
        return [], "NOT_FOUND"

    @staticmethod
    def _types(words) -> set[str]:
        """Rules and regulations differ from an Act. Singular and plural are one type."""
        return {w.rstrip("s") for w in words & TYPES}

    def _alternatives(self, laws: list[Law], wanted) -> list[str]:
        """Prefer the text of Sindh when it is asked for, and a current text to an older one."""
        if "sindh" in wanted and len(laws) > 1:
            laws = [x for x in laws if x.territory == "SINDH"] or laws
        current = [x for x in laws if x.applicability != "HISTORICAL"]
        return sorted(x.id for x in current or laws)

    def find_judgment(self, text: str) -> list[str]:
        """By the number and year of the case, which must both be in the title."""
        wanted = set(re.findall(r"\b(\d{1,5})(?:-?[A-Z])?\s*(?:of|/)\s*(\d{4})\b", text))
        return sorted(
            law.id for law in self.laws.values()
            if law.role == "JUDGMENT" and wanted
            & set(re.findall(r"\b(\d{1,5})(?:-?[A-Z])?\s*(?:of|/)\s*(\d{4})\b", law.title))
        )  # fmt: skip

    def other_change(self, title: str) -> bool:
        """An amending law of the same year for the same law is held, but not under this name."""
        base, _ = self.find_law(re.sub(r"\([^)]*amendment[^)]*\)", " ", title, flags=re.I)[:-4])
        return any(x.amends in base and x.year in years(title) for x in self.laws.values()
                   if x.amends)  # fmt: skip

    # Provisions

    def holder(self, p: Provision) -> Provision | None:
        """The section, regulation or article that a search result would show."""
        seen = set()
        while p and not p.unit and p.key not in seen:
            seen.add(p.key)
            p = self.provisions.get(p.parent) if p.parent else None
        return p if p and p.unit else None

    def find_provision(self, law: str, cite: Cite) -> tuple[list[Provision], bool]:
        """The provisions with this number, and whether the clause itself is stored."""
        rows = self.numbers.get((law, same_number(cite.number)), [])
        if cite.kind == "ORDER_RULE":
            rows = [p for p in self.provisions.values() if p.law == law and p.kind == "RULE"
                    and self._order_of(p) == cite.order
                    and self.plain(p) == same_number(cite.number)]  # fmt: skip
        else:
            rows = [p for p in rows if p.kind in KINDS[cite.kind]]
            for kind in KINDS[cite.kind]:  # The named kind first, then what it may also be called.
                if named := [p for p in rows if p.kind == kind]:
                    rows = named
                    break
            # A compilation can print other laws after the main one. Their keys name the part.
            rows = [p for p in rows if re.search(r":(?:s|art|reg|r|para)\d", p.key)] or rows
            if not rows and cite.kind == "REGULATION":
                rows = self._undivided(law, same_number(cite.number))
                return rows, False
        if not cite.clauses:
            return rows, True
        inner = []
        for p in rows:
            key = p.key
            for clause in cite.clauses:
                step = [k for k in (f"{key}.{clause}", f"{key}.{clause.lower()}")
                        if k in self.provisions]  # fmt: skip
                if not step:
                    break
                key = step[0]
            else:
                inner.append(self.provisions[key])
        return (inner, True) if inner else (rows, False)

    def _undivided(self, law: str, number: str) -> list[Provision]:
        """The regulation that holds a part which was not stored alone. When other parts of it
        are stored, the cited one is really missing."""
        above = number.rpartition(".")[0]
        rows = [p for p in self.numbers.get((law, above), []) if p.kind == "REGULATION"]
        if any(x.key.startswith(p.key + ".") for p in rows for x in self.provisions.values()):
            return []
        return rows

    @staticmethod
    def _order_of(p: Provision) -> str | None:
        match = re.search(r":o([IVXLC]+|\d+)(?:-?([A-Z]))?\.", p.key)
        return roman(match[1]) + (f".{match[2]}" if match[2] else "") if match else None


LEADING = re.compile(rf"\s*({MANY})")
LAST = re.compile(r"^(.*?)(\d+)$")


def pinpoint(text: str, regulations: bool) -> list[Cite]:
    """The locator of the key: with a word ("First Schedule article 9") or a bare number.

    In regulations "3-1" is one number. In an Act it is a range. Only the numbers at the start of
    a bare locator count, so "12 inserting 40-A" cites 12.
    """
    if named := cites(text):
        return named
    match = LEADING.match(text)
    if not match:
        return []
    kind = "REGULATION" if regulations else "ANY"
    found = _items(kind, match[1])
    if regulations and (ends := RANGE.search(match[1])):
        first, last = (LAST.match(ITEM.match(x)[1]) for x in ends.groups())
        if first and last and first[1] == last[1] and 0 < int(last[2]) - int(first[2]) <= 10:
            found += [Cite(kind, f"{first[1]}{n}")
                      for n in range(int(first[2]) + 1, int(last[2]))]  # fmt: skip
    return found


OTHER = re.compile(r"^(?P<left>.+?) \u2014 (?P<url>\S+)(?: \[(?P<basis>.*)\])?$")
OFFICE = re.compile(r"\b(?:act|ordinance|order|code|regulations?|rules)\b", re.I)


@dataclass(frozen=True)
class Reference:
    title: str
    parts: tuple[str, ...]
    url: str
    basis: str
    lead: bool

    @property
    def nature(self) -> str:
        """LAW, COURT, GAZETTE or OFFICE, from the printed name alone."""
        if OFFICE.search(self.title):
            return "LAW"
        if "court" in self.title.casefold():
            return "COURT"
        return "GAZETTE" if "gazette" in self.title.casefold() else "OFFICE"


def references(row: dict) -> list[Reference]:
    """The lead reference and the other ones, in the order of the key."""
    found = []
    if row["instrument"].strip():
        title, *parts = row["instrument"].split(" \u2022 ")
        url = row["source_url"] + (f"#page={row['pdf_page']}" if row["pdf_page"] else "")
        found.append(Reference(title.strip(), (*parts, row["pinpoint"]), url, row["lead_basis"],
                               True))  # fmt: skip
    for line in row["other_references"].split("\n"):
        if not line.strip():
            continue
        match = OTHER.match(line.strip())
        if not match:
            raise ValueError("A reference has a form that is not known")
        title, *parts = match["left"].split(" \u2022 ")
        found.append(Reference(title.strip(), tuple(parts), match["url"], match["basis"] or "",
                               False))  # fmt: skip
    return found


def locate(reference: Reference, regulations: bool) -> list[Cite]:
    """Numbers from the last part that has any. Edition notes have none."""
    for part in reversed(reference.parts):
        if found := pinpoint(part, regulations):
            return found
    return []


@dataclass
class Resolved:
    status: Mapping
    laws: list[str] = field(default_factory=list)
    law_basis: str = "NOT_FOUND"
    cite: Cite | None = None
    accepted: list[str] = field(default_factory=list)  # Keys that a search result can have.
    exact_keys: list[str] = field(default_factory=list)
    retrievable: bool = False
    role: Role | None = None
    note: str = ""

    @property
    def confident(self) -> bool:
        return self.status in CONFIDENT and bool(self.accepted)


DEFINITIONS = re.compile(r"\b(?:definitions?|interpretation)\b", re.I)
EXTENT = re.compile(r"\b(?:extent|short title|application of)\b", re.I)
EXCEPTIONS = re.compile(r"\b(?:exceptions?|exemptions?|savings?|not to apply)\b", re.I)


def role_of(corpus: Corpus, law: str, provision: Provision | None) -> Role:
    """From recorded facts and printed headings only. It is not a legal judgement."""
    row = corpus.laws[law]
    if row.role == "JUDGMENT":
        return Role.JUDICIAL
    if row.role == "GUIDANCE":
        return Role.ADMINISTRATIVE
    if row.role == "AMENDING":
        return Role.AMENDMENT
    if row.applicability == "HISTORICAL":
        return Role.HISTORICAL
    heading = (provision.heading if provision else None) or ""
    for pattern, role in ((DEFINITIONS, Role.DEFINITION), (EXTENT, Role.JURISDICTION),
                          (EXCEPTIONS, Role.EXCEPTION)):  # fmt: skip
        if pattern.search(heading):
            return role
    return Role.CORE


def resolve(corpus: Corpus, laws: list[str], basis: str, cite: Cite | None) -> Resolved:
    """One citation inside laws that are already known."""
    if not laws:
        return Resolved(Mapping.MISSING_IN_CORPUS, cite=cite, note="LAW_NOT_HELD")
    out = Resolved(Mapping.UNRESOLVED, laws, basis, cite)
    if len({(corpus.laws[x].year, corpus.words[x] - {"sindh"}) for x in laws}) > 1:
        out.status, out.note = Mapping.AMBIGUOUS_MATCH, "SEVERAL_LAWS_FIT"
        return out
    if cite is None:
        out.status, out.note = Mapping.PARTIAL_MATCH, "LAW_ONLY"
        out.role = role_of(corpus, laws[0], None)
        return out
    found = {law: corpus.find_provision(law, cite) for law in laws}
    held = {law: rows for law, (rows, _) in found.items() if rows}
    if not held:
        out.status, out.note = Mapping.MISSING_IN_CORPUS, "NUMBER_NOT_HELD"
        return out
    first = next(iter(held))
    out.role = role_of(corpus, first, corpus.holder(held[first][0]) or held[first][0])
    if any(len({p.key for p in rows}) > 1 for rows in held.values()):
        out.status, out.note = Mapping.AMBIGUOUS_MATCH, "NUMBER_USED_TWICE"
        return out
    rows = [r[0] for r in held.values()]
    out.exact_keys = sorted(p.key for p in rows)
    holders = [h for p in rows if (h := corpus.holder(p))]
    out.accepted = sorted({h.key for h in holders})
    out.retrievable = any(h.candidate for h in holders)
    if not any(p.readable for p in rows):
        out.status, out.accepted = Mapping.UNREADABLE_SOURCE, []
    elif all(corpus.laws[x].applicability == "HISTORICAL" for x in held):
        out.status = Mapping.VERSION_MISMATCH
    elif not all(found[x][1] for x in held):
        out.status, out.note = Mapping.PARENT_PROVISION_ONLY, "CLAUSE_NOT_STORED_ALONE"
    elif len(held) > 1:
        texts = {corpus.laws[x].territory for x in held}
        out.status = (Mapping.CONSOLIDATED_EQUIVALENT if len(texts) > 1
                      else Mapping.EQUIVALENT_OFFICIAL_COPY)  # fmt: skip
    else:
        out.status = Mapping.EXACT_MATCH
    return out


def covers(accepted: str, key: str) -> bool:
    """A result is the provision itself or lies inside it. A neighbour never counts."""
    return key == accepted or key.startswith(accepted + ".")


def required_groups(rows: list[Resolved]) -> list[dict]:
    """One group for each cited core provision. Alternatives exist only between texts of one law.

    Two citations of clauses in one section need the same result, so they form one group.
    """
    groups: dict[tuple, dict] = {}
    for r in rows:
        if r.role == Role.CORE and r.confident:
            groups.setdefault(tuple(r.accepted), {
                "accepted_ids": r.accepted, "retrievable": r.retrievable, "laws": r.laws,
            })  # fmt: skip
    return list(groups.values())

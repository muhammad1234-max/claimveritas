"""Find links between provisions in their own words. Nothing is added from general knowledge."""

import bisect
import re
from collections import defaultdict

from .schemas import Edge, Instrument

NUMBER = r"\d{1,3}(?!\d)(?:-?[A-Z]{1,2}\b)?"
INSTRUMENT = re.compile(
    r"(?P<title>(?:[A-Z][\w'\u2019.-]*|\((?:[A-Z][\w&'\u2019 ,-]*)\))"
    r"(?:,?[ \n]+(?:[A-Z][\w'\u2019.-]*|of|and|the|for|in|"
    r"to|&|\([\w&'\u2019 ,-]+\)))*?[ \n]+(?:Act|Ordinance|Order|Code|Rules|Regulations))"
    r",?[ \n]*(?:of[ \n]+)?(?P<year>1[89]\d\d|20[0-3]\d)\b"
)
UNIT = re.compile(
    rf"\b(?P<kind>[Ss]ections?|[Aa]rticles?|[Rr]ules?|[Rr]egulations?|sections? *\.)[ \n]+"
    rf"(?P<first>{NUMBER})(?P<sub>(?:[ \n]?\(\w{{1,4}}\))*)"
    rf"(?P<more>(?:[ \n]*(?:,|and|or|to|&)[ \n]*{NUMBER}(?:\(\w{{1,4}}\))*)*)"
)
OWN = re.compile(r"\s*(?:,\s*)?(?:of|to)\s+(?:this|the said)\s+(?:Act|Ordinance|Order|Code)", re.I)
OTHER_TARGET = re.compile(r"\s*(?:,\s*)?(?:of|to|in|under)\s+(?:the\s+)?(?=[A-Z(])")
BEFORE = (
    (
        "SUBJECT_TO",
        re.compile(r"subject\s+to\s+(?:the\s+)?(?:provisions?\s+of\s+)?(?:this\s+)?$", re.I),
    ),
    (
        "OVERRIDES",
        re.compile(r"notwithstanding\s+anything(?:\s+\w+){0,8}\s+(?:in|under|to)\s+$", re.I),
    ),
    (
        "EXCEPTION_TO",
        re.compile(r"(?:except|save)\s+as\s+(?:otherwise\s+)?provided\s+(?:in|by|under)\s+$", re.I),
    ),
    (
        "DEFINES",
        re.compile(
            r"(?:as\s+defined|meaning\s+(?:assigned|given)(?:\s+to\s+\w+)?)\s+(?:in|under|by)\s+$",
            re.I,
        ),
    ),
    (
        "IMPLEMENTS",
        re.compile(r"exercise\s+of\s+(?:the\s+)?powers?\s+conferred\s+(?:by|under)\s+$", re.I),
    ),
    (
        "REQUIRES_PROCEDURE",
        re.compile(
            r"in\s+(?:accordance\s+with|the\s+manner\s+\w+\s+(?:in|by))\s+(?:the\s+provisions\s+of\s+)?$",
            re.I,
        ),
    ),
)
NOISE = {"the", "sindh", "sind", "west", "pakistan", "of", "and", "a", "an", "&", "said"}


# Short titles that the sources themselves use for a law in the registry.
ALIASES = {
    ("kda order", 1957): "kda-order-1957",
    ("pdoha building control and town planning regulations", 2020): "dha-bctp-2020",
    ("cantonment act", 1924): "cantonments-1924",
    ("land revenue act", 1967): "land-revenue-1967",
    ("ordinance", 1979): None,
}


def title_key(title: str) -> frozenset[str]:
    words = re.findall(r"[a-z]+", title.lower().replace("co-operative", "cooperative"))
    fixes = {"buildings": "building", "trust": "trusts", "societies": "society"}
    return frozenset(fixes.get(word, word) for word in words) - NOISE


class TitleIndex:
    """Match a title written in a text to an instrument in the registry, by words and year."""

    def __init__(self, instruments: dict[str, Instrument]):
        self.by_year = defaultdict(list)
        for item in sorted(instruments.values(), key=lambda i: i.id):
            if item.role == "JUDGMENT" or item.year is None:
                continue
            plain = re.sub(r"\([^)]*(?:text|repealed|amended)[^)]*\)|,?\s*\d{4}.*$", "", item.title)
            years = {item.year, *map(int, re.findall(r"\b(1[89]\d\d|20\d\d)\b", item.title)[:1])}
            for year in years:
                self.by_year[year].append((title_key(plain), item))
        self.cache = {}

    def find(self, title: str, year: int, prefer_sindh: bool) -> str | None:
        found = (title, year, prefer_sindh)
        if found not in self.cache:
            alias = re.sub(r"^the ", "", title.lower())
            if (alias, year) in ALIASES:
                return ALIASES[(alias, year)]
            self.cache[found] = self._find(title_key(title), year, prefer_sindh)
        return self.cache[found]

    def _find(self, key, year, prefer_sindh):
        matches = [
            item
            for words, item in self.by_year[year]
            if words == key and (item.role != "AMENDING" or "amendment" in key)
        ]
        if len(matches) > 1:
            wanted = [i for i in matches if (i.territory == "SINDH") == prefer_sindh]
            matches = wanted or matches
        return matches[0].id if matches else None


class Owners:
    """Find the smallest provision that holds a position in a document."""

    def __init__(self, provisions):
        self.rows = sorted(provisions, key=lambda p: (p.start, -p.end))
        self.starts = [p.start for p in self.rows]

    def at(self, offset: int):
        for index in range(bisect.bisect_right(self.starts, offset) - 1, -1, -1):
            if self.rows[index].end > offset:
                return self.rows[index]
            if self.rows[index].parent_id is None and self.rows[index].kind != "PAGE":
                break
        return None


def section_lookup(provisions) -> dict[tuple[str, str], str]:
    """(instrument, number) to provision id. The first registered copy of a law wins."""
    found = {}
    for item in provisions:
        if item.kind in {"SECTION", "ARTICLE", "RULE", "REGULATION"} and item.parent_id is None:
            if "~" not in item.id and ":part" not in item.id:
                found.setdefault((item.instrument_id, item.number.replace("-", "")), item.id)
    return found


def extract_edges(
    instrument, document_id, text, provisions, titles, sections, notes=()
) -> list[Edge]:
    """`notes` are editors' footnotes. They are recorded as amendments, not as references."""
    owners, edges = Owners(provisions), []
    sindh = instrument.territory != "PAKISTAN" or document_id.startswith("shc-")

    note_starts = [a for a, _ in notes]

    def add(relation, start, end, target, number, label):
        index = bisect.bisect_right(note_starts, start) - 1
        if index >= 0 and start < notes[index][1]:
            return
        owner = owners.at(start)
        if owner is None:
            return
        provision = sections.get((target, number.replace("-", ""))) if target and number else None
        if number and provision and provision == owner.id and target == instrument.id:
            return
        resolution = (
            "RESOLVED"
            if provision or (target and not number)
            else ("INSTRUMENT_ONLY" if target else "UNRESOLVED")
        )
        edges.append(
            Edge(
                id=f"{owner.id}>ref{len(edges) + 1}",
                relation=relation,
                source_id=owner.id,
                source_instrument=instrument.id,
                target_instrument=target,
                target_provision=provision,
                target_label=label[:200],
                resolution=resolution,
                basis="EXPLICIT_TEXT",
                text=re.sub(r"\s+", " ", text[start:end])[:200],
                start=start,
                end=end,
                pdf_page=owner.pdf_page + text.count("\f", owner.start, start),
                verification="MACHINE_EXTRACTED",
            )
        )

    names = [
        (m.start("title"), m.end(), re.sub(r"\s+", " ", m.group("title")), int(m.group("year")))
        for m in INSTRUMENT.finditer(text)
    ]
    at = {}
    for start, end, title, year in names:
        words = title.split(" ")
        target, label = None, f"{title}, {year}"
        # A capitalised word before the title can be swallowed. Drop words from the left.
        for skip in range(min(len(words) - 1, 5)):
            if target := titles.find(" ".join(words[skip:]), year, sindh):
                label = f"{' '.join(words[skip:])}, {year}"
                break
        at[start] = (end, target, label)
    starts, used = sorted(at), set()

    for match in UNIT.finditer(text):
        before = text[max(0, match.start() - 90) : match.start()]
        relation = next((name for name, rule in BEFORE if rule.search(before)), "REFERENCES")
        target, label, end = instrument.id, None, match.end()
        rest = text[match.end() : match.end() + 60]
        if not OWN.match(rest) and (link := OTHER_TARGET.match(rest)):
            position = match.end() + link.end()
            index = bisect.bisect_left(starts, position)
            if index < len(starts) and starts[index] - position <= 3:
                end, target, label = at[starts[index]]
                used.add(starts[index])
            elif re.match(
                r"(?:Act|Ordinance|Code|Constitution|Order)\b", text[position : position + 14]
            ):
                if text[position:].startswith("Constitution"):
                    target, label = "constitution-1973", "Constitution"
                elif instrument.role in {"JUDGMENT", "AMENDING"}:
                    target, label = None, "short name in the text"
            else:
                target = None
                label = re.sub(r"\s+", " ", text[position : position + 50])
        elif instrument.role == "JUDGMENT" or instrument.role == "AMENDING":
            # "Section 15" alone in these texts means another law, which the words do not name.
            target, label = None, "law not named beside the number"
        numbers = re.findall(
            NUMBER, match.group("first") + " " + re.sub(r"\(\w+\)", "", match.group("more"))
        )
        for number in dict.fromkeys(numbers):
            name = f"{match.group('kind').rstrip('s. ').lower()} {number}"
            add(
                relation,
                match.start(),
                end,
                target,
                number,
                f"{name} of {label}" if label else name,
            )
    for start in starts:
        if start not in used:
            end, target, label = at[start]
            before = text[max(0, start - 90) : start]
            relation = next((name for name, rule in BEFORE if rule.search(before)), "REFERENCES")
            if target != instrument.id:
                add(relation, start, end, target, "", label)
    return edges


def missing_instruments(edges, limit: int = 200) -> list[dict]:
    """Laws that the corpus names but does not hold, most often named first."""
    count, places = defaultdict(int), defaultdict(set)
    for edge in edges:
        if edge.target_instrument is None and re.search(r"\b\d{4}$", edge.target_label):
            label = re.sub(r"^(?:\w+ \d+\S* of )", "", edge.target_label)
            count[label] += 1
            places[label].add(edge.source_instrument)
    rows = [
        {
            "title": k,
            "mentions": n,
            "instruments": len(places[k]),
            "examples": sorted(places[k])[:5],
        }
        for k, n in count.items()
    ]
    return sorted(rows, key=lambda r: (-r["instruments"], -r["mentions"], r["title"]))[:limit]

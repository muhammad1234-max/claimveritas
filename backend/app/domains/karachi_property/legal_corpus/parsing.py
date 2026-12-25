"""Split a document into its own numbered units without rewriting any of its words.

A contents list, a footnote and a quoted amendment can all look like a new section. The parser
collects every candidate line, then keeps the increasing run of numbers that holds the most
text. A contents list loses because its lines are short.
"""

import bisect
import re
from itertools import pairwise

from .extraction import PAGE_BREAK
from .normalization import fingerprint, language
from .schemas import Instrument, Provision

NUMBERED = re.compile(
    r"^[ \t]*(?:\d{1,3}[ \t]*(?=[\[\u201c\"]))?[\[\u201c\"*' \t]*"
    r"(?:(?:Section|Article|Rule)[ \t]+)?"
    r"(?P<number>\d{1,3}(?:[ \t]?-?[ \t]?[A-Z]{1,2}(?=[ \t]*[.:\]]))?)"
    r"(?:[ \t]*[.:\]]|(?<=\[\d{3}),)[ \t]*[\])]?"
    r"[ \t:\u2013\u2014_-]*(?=[A-Za-z\u201c\"\[(*\u2018'\d]|$)",
    re.M,
)
# An amended regulation starts with a footnote mark: "2[5-1.17." or "*[3-2.18."
DECIMAL = re.compile(
    r"^[ \t]*(?:(?:\d{1,2}|\*{1,3})?[ \t]*[\[\u201c\"])?[ \t]*"
    r"(?P<number>\d{1,2}[A-Z]?[-.]\d{1,3}(?:[.-]\d{1,3}){0,4}(?:[ \t]\([a-z]\)(?=\.)|[A-Za-z])?)"
    r"(?:[.:]?[ \t]+(?=[A-Z\u201c\"\[(*\u2018'a-z])"
    # The space after the number is often missing in scans: "1[18-4.2.2.Residential".
    r"|(?<=\d)[.:,]?[ \t]*(?=(?:\d?\[)?[A-Z\u201c\"][a-z\u201c\"A-Z])"
    r"|(?<=\d)[.:]?(?=[ \t]\d?\[[A-Z]))",
    re.M,
)
FOOTNOTE = re.compile(
    r"\W*(?:Subs?(?:tituted|\.)|Ins(?:erted|\.)|Omitted|Added|Rep(?:ealed|\.)|"
    r"The (?:words?|original|"
    r"full.?stop|comma|brackets)|For (?:the )?(?:words?|Statement|S\.?O)|See\b|Ibid|New |Now |"
    r"Section \d+\w* (?:ins|sub|om|add)|Sub-?(?:section|clause)|Clause|Proviso|Vide|Amended|Again|"
    r"Published|Certain words|This (?:Act|Ordinance) (?:has been|was)|Added)",
    re.I,
)
# What may follow a real section number: a footnote mark such as "1[" is fine, "2.5" is not.
NOT_A_SECTION = re.compile(
    r"\d(?!\d?[ \t]*[\[*])|(?:of|and|or|to|in|for|the|by|at|on|with|per|read|sub)\b|[a-z]{1,2}\b"
)
CHAPTER = re.compile(
    r"^[ \t]*((?:CHAPTER|PART)[ \t]*[-\u2013\u2014]?[ \t]*(?:[IVXLC]+|\d+)[A-Z]?\b[^\n]{0,80})",
    re.M,
)
SCHEDULE = re.compile(
    r"^[ \t]*\[?((?:THE[ \t]+)?(?:(?:FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH|SEVENTH|EIGHTH|NINTH|"
    r"TENTH|ELEVENTH|TWELFTH)[ \t]+)?SCHEDULE(?:[ \t]*[-\u2013]?[ \t]*(?:[IVX]+|\d+|[A-Z]))?|"
    r"APPENDIX[ \t]*[-\u2013\u201c\"]?[ \t]*[A-Z0-9]?\u201d?)[ \t.:\u2014-]*$",
    re.M,
)
CPC_ORDER = re.compile(r"^[ \t]*\d?\[?ORDER[ \t]+([IVXL]+(?:-?[A-Z])?)\b", re.M)
SUBSECTION = re.compile(
    r"(?:^|(?<=[.:\u2014\u2013_ -]))[ \t]*\[?\((\d{1,2}(?:-?[A-Z])?)\)[ \t]", re.M
)
CLAUSE = re.compile(r"^[ \t]*\[?\(([a-z]{1,2}|[ivxl]{1,6})\)[ \t]", re.M)
SIGNATURE = re.compile(
    r"^[ \t]*(?:CHIEF[ \t]+JUSTICE|J[ \t]*U[ \t]*D[ \t]*G[ \t]*E|Judge)[ \t]*$", re.M
)
# These schedules are tables. The text layer reads them column by column, so rows are not reliable.
TABLE_SCHEDULES = {"limitation-1908"}
PROVISO = re.compile(r"\bProvided(?: further| also| that|,)", re.I)
EXPLANATION = re.compile(r"^[ \t]*\[?Explanation\b", re.M | re.I)
# An editor's note in the middle of a section is not part of the law and must not be quoted as law.
EDITOR_NOTE = re.compile(
    r"^[ \t]*\[?\d{0,2}[ \t]*(?:[A-Z][\w .,()&/\u2018\u2019\u201c\u201d'\"-]{0,80} )?"
    r"(?:[Ss]ubs(?:\.|tituted)|[Ii]ns(?:\.|erted)|[Oo]mitted|[Aa]dded|[Rr]ep(?:\.|ealed))[ \t,]+"
    r"(?:[\w()-]+[ \t]+){0,8}?(?:by|[Vv]ide)\b"
    r"[^\n]{0,70}?(?:\bAct\b|\bOrd|Amd|Amdt|\bP\.? ?O\b|\bA\.? ?O\b|S\.? ?R\.? ?O|\b[Ii]bid)",
    re.M,
)
HEADING = re.compile(r"(.{3,160}?)(?:\.?[ \t]*[\u2014\u2013:_]|\.[ \t]*-|\.[ \t]+|\.$|$)", re.S)

KINDS = {
    "CONSTITUTION": ("ARTICLE", "art"),
    "ORDER": ("ARTICLE", "art"),
    "RULES": ("RULE", "r"),
    "REGULATIONS": ("REGULATION", "reg"),
    "JUDGMENT": ("PARAGRAPH", "para"),
}
FULL_TEXT_FALLBACK = {"FORM", "GUIDANCE"}


def number_key(number: str) -> tuple[int, str]:
    match = re.match(r"(\d+)[\s-]*([A-Z]*)", number)
    return int(match.group(1)), match.group(2)


def clean_number(number: str) -> str:
    whole, letters = number_key(number)
    return f"{whole}-{letters}" if letters else str(whole)


def quoted_spans(text: str) -> list[tuple[int, int]]:
    """Quoted blocks in an amending law hold the new words of another law."""
    spans, position = [], 0
    while (start := text.find("\u201c", position)) >= 0:
        depth, end = 1, start + 1
        while depth and end < min(len(text), start + 12000):
            depth += {"\u201c": 1, "\u201d": -1}.get(text[end], 0)
            end += 1
        if depth:
            # Unbalanced quotes are common. Fall back to the next closing mark.
            end = text.find("\u201d", start) + 1 or start + 1
        spans.append((start, end))
        position = end
    return spans


def best_chain(items: list[tuple[tuple[int, str], int]], end: int) -> list[int]:
    """Pick the increasing run with the most text. Each item is (key, offset)."""
    if not items:
        return []
    offsets = [offset for _, offset in items] + [end]
    score, back = [], []
    for i, (key, offset) in enumerate(items):
        size = min(offsets[i + 1] - offset, 400)
        best, previous = -20.0 * min(key[0] - 1, 40), None
        for j in range(max(0, i - 400), i):
            other = items[j][0]
            if other > key or (other == key and not key[1]):
                continue
            jump = max(key[0] - other[0] - 1, 0)
            value = score[j] - 25 * min(jump, 60) - (60 if other == key else 0)
            if value > best:
                best, previous = value, j
        score.append(best + size)
        back.append(previous)
    at = max(range(len(items)), key=score.__getitem__)
    chain = []
    while at is not None:
        chain.append(at)
        at = back[at]
    return chain[::-1]


class PageMap:
    def __init__(self, text: str, pages: list[dict]):
        self.starts = [0] + [m.end() for m in re.finditer(PAGE_BREAK, text)]
        self.pages = pages

    def page(self, offset: int) -> dict:
        return self.pages[bisect.bisect_right(self.starts, offset) - 1]


def trimmed(text: str, start: int, end: int) -> tuple[int, int]:
    while end > start and text[end - 1].isspace():
        end -= 1
    while start < end and text[start].isspace():
        start += 1
    return start, end


def _heading(body: str) -> str | None:
    match = HEADING.match(body.lstrip(' .:-\u2014\u2013_*[]\u201c"'))
    if not match:
        return None
    heading = re.sub(r"\s+", " ", match.group(1)).strip(" .-\u2014\u2013:[]")
    return heading if 3 <= len(heading) <= 120 and not heading.startswith("(") else None


def _candidates(text, start, end, skip) -> list[tuple[str, int, int]]:
    found = []
    for match in NUMBERED.finditer(text, start, end):
        if any(a < match.start("number") < b - 1 for a, b in skip):
            continue
        following = text[match.end() : match.end() + 60]
        if FOOTNOTE.match(following) or NOT_A_SECTION.match(following):
            continue
        found.append((match.group("number"), match.start("number"), match.end()))
    return found


def _chain(text, start, end, skip):
    found = _candidates(text, start, end, skip)
    chosen = best_chain([(number_key(n), a) for n, a, _ in found], end)
    return found, chosen


def _contents(found, chosen) -> dict[str, tuple[int, int]]:
    """Entries before the body are the contents list. They give reliable headings."""
    if not chosen:
        return {}
    first = found[chosen[0]][1]
    entries = {}
    for number, start, after in found:
        if start < first:
            entries.setdefault(clean_number(number), (start, after))
    return entries


def _children(text, start, end, base):
    """Subsections and clauses. They only add detail: the parent always keeps the full text.

    The owner of a clause is the offset of its subsection, because a law can use one number twice.
    """
    rows, found, expected = [], [], 1
    for match in SUBSECTION.finditer(text, start, end):
        key = number_key(match.group(1))
        if key[0] == expected or (key[1] and key[0] == expected - 1):
            found.append((match.group(1), match.start() + match.group(0).index("(")))
            expected = key[0] + 1
    marks = [offset for _, offset in found] + [end]
    for (number, offset), stop in zip(found, marks[1:], strict=True):
        rows.append(("SUBSECTION", number, offset, stop, base))
    blocks = [(r[2], r[3], r[2]) for r in rows] or [(start, end, base)]
    for a, b, owner in blocks:
        letters = [
            (m.group(1), m.start() + m.group(0).index("(")) for m in CLAUSE.finditer(text, a, b)
        ]
        wanted, picked = "a", []
        for letter, offset in letters:
            if letter == wanted:
                picked.append((letter, offset))
                wanted = chr(ord(letter) + 1) if letter < "z" else "~"
        stops = [offset for _, offset in picked] + [b]
        if len(picked) > 1:
            for (letter, offset), stop in zip(picked, stops[1:], strict=True):
                rows.append(("CLAUSE", letter, offset, stop, owner))
    return rows


def decimal_key(number: str) -> tuple[tuple[int, str], ...]:
    """Order of a decimal number. A letter counts, so 2-12, 2-12a and 2-13 follow each other."""
    parts = re.split(r"[.-]", number)
    return tuple((int(re.sub(r"\D", "", x) or 0), re.sub(r"[\d\s]", "", x).lower()) for x in parts)


def _decimal_units(text: str, start: int, end: int) -> list[tuple[str, int, int]]:
    found = []
    for match in DECIMAL.finditer(text, start, end):
        number = re.sub(r"[ \t()]", "", match.group("number"))
        key = decimal_key(number)
        parts = [whole for whole, _ in key]
        if parts[0] == 0 or parts[0] > 40:
            continue
        found.append((number, match.start("number"), match.end(), tuple(parts), key))
    # Keep the increasing run, so that dimensions such as "2.5 feet" are not taken as clauses.
    score, back = [], []
    for i, row in enumerate(found):
        size = min((found[i + 1][1] if i + 1 < len(found) else end) - row[1], 300)
        best, previous = 0.0, None
        for j in range(max(0, i - 250), i):
            if found[j][4] < row[4]:
                skipped = abs(row[3][0] - found[j][3][0]) + (
                    len(row[3]) > 1
                    and max(
                        0,
                        row[3][1] - found[j][3][1] - 1
                        if row[3][0] == found[j][3][0]
                        else row[3][1] - 1,
                    )
                )
                value = score[j] - 30 * min(skipped, 20)
                if value > best:
                    best, previous = value, j
        score.append(best + size)
        back.append(previous)
    if not found:
        return []
    at, chain = max(range(len(found)), key=score.__getitem__), []
    while at is not None:
        chain.append(found[at][:3])
        at = back[at]
    return chain[::-1]


# A number at the start of a line that opens a unit: "25-12.4. Three copies", "2-71 (a). "Layout".
# "25-3 shall be applied" is the end of a sentence that runs on from the line above.
OUT_OF_ORDER = re.compile(
    r"^[ \t]*(?:(?:\d{1,2}|\*{1,3})?[ \t]*[\[\u201c\"]{1,2})?[ \t]*(?P<mark>\d)??"
    r"(?P<number>\d{1,2}[A-Z]?-\d{1,3}(?:\.\d{1,3}){0,4}(?:[A-Za-z]\b|(?P<letter>[ \t]\([a-z]\)))?)"
    r"(?P<stop>[ \t]*[.:]{0,2})[ \t]*(?=[\[(\u201c\"]*(?P<next>[A-Z][A-Za-z]+|\d+%)|\[)",
    re.M,
)


def _misplaced_units(text: str, units: list[tuple[str, int, int]]):
    """Units that the increasing run cannot hold, with the numbers it already uses.

    A scan can hold pages twice or out of order. The 2002 building regulations print 25-12 to
    25-14 after 25-15, for example. Without this step their text would join the unit before them.
    Only sources that write numbers with a hyphen are searched, because "2.5" is often a size.
    """
    if sum("-" in number for number, _, _ in units) < len(units) * 0.8:
        return []
    known = [start for _, start, _ in units]
    chapters = {decimal_key(number)[0] for number, _, _ in units}
    extra = []
    for match in OUT_OF_ORDER.finditer(text, units[0][1]):
        start = match.start("number")
        near = bisect.bisect_left(known, start - 3)
        if near < len(known) and known[near] <= start + 3:
            continue
        number = re.sub(r"[ \t()]", "", match.group("number"))
        before = text[max(0, match.start() - 40) : match.start()].rstrip()
        finished = not before or before[-1] in ".:;])\"\u201d'*-" or "REGULATIONS" in before[-24:]
        titled = match["next"] and (match["next"].isupper() or match["stop"].strip())
        if not (finished or titled) or decimal_key(number)[0] not in chapters:
            continue
        if decimal_key(number)[1][0] > 150:  # "120-199" in a table is a range of plot sizes.
            continue
        # A footnote mark can be glued to the number: mark 2 and 9-14 read "29-14".
        here = units[max(0, bisect.bisect_right(known, start) - 1)][0]
        chapter = decimal_key(here)[0][0]
        if decimal_key(number)[0][0] != chapter and re.match(rf"\d{chapter}-", number):
            number, start = number[1:], start + 1
        extra.append((number, start, match.end()))
    return extra


def _cut_schedules(text, units, contents):
    """End the body at the first schedule after the last section named in the contents list."""
    last = units[-1]
    if contents:
        final = max(number_key(number) for number in contents)
        last = next((u for u in reversed(units) if number_key(u[0]) <= final), last)
    schedules = [m for m in SCHEDULE.finditer(text) if m.start() > last[1]]
    if not schedules:
        return units, len(text), []
    limit = schedules[0].start()
    return [u for u in units if u[1] < limit], limit, schedules


def _later_parts(text, last_start, skip):
    """One file can hold two laws, such as an Act and then its Rules, each numbered from 1."""
    parts, limit, position = [], len(text), last_start + 1
    while len(parts) < 6:
        found, chosen = _chain(text, position, len(text), skip)
        items = [found[i] for i in chosen]
        if len(items) < 5 or number_key(items[0][0])[0] > 2:
            break
        if parts:
            parts[-1] = (parts[-1][0], items[0][1])
        else:
            limit = items[0][1]
        parts.append((items, len(text)))
        position = items[-1][1] + 1
    return limit, parts


def _recover(text, units, end, skip):
    """Find section numbers that are not at the start of a line.

    The Sindh Code prints headings in the margin, and the text layer sometimes puts the margin
    words and the section number on one line: "Functions of the Council. 4. (1) The Council".
    Only numbers missing between two known neighbours are searched for.
    """
    result = []
    for this, following in pairwise([*units, None]):
        result.append(this)
        low = number_key(this[0])[0]
        high = number_key(following[0])[0] if following else low
        position, stop = this[2], following[1] if following else end
        for number in range(low + 1, min(high, low + 12)):
            # The last form is a footnote mark glued to the number: mark 3 and section 9 read "39."
            pattern = (
                r"(?:(?<=[a-z][.:] )|(?<=[a-z] )|(?<=\{)|(?<=[\"\u201c])|^[1-9])"
                rf"{number}[\"\u201d]?\.[ \t]*(?=[\[(A-Z\d])"
            )
            for match in re.compile(pattern, re.M).finditer(text, position, stop):
                inside = any(a < match.start() < b - 1 for a, b in skip)
                before = text[max(0, match.start() - 14) : match.start()]
                if inside or re.search(
                    r"(?:[Ss]ections?|rule|[Aa]rticle|clause|No\.?|and|or|s\.) *$", before
                ):
                    continue
                result.append((str(number), match.start(), match.end()))
                position = match.end()
                break
    return result


def parse_document(instrument: Instrument, document_id: str, sha: str, pages: list[dict]):
    """Return (provisions, report)."""
    text = PAGE_BREAK.join(page["text"] for page in pages)
    where = PageMap(text, pages)
    kind, short = KINDS.get(instrument.type, ("SECTION", "s"))
    rows: list[dict] = []
    used: dict[str, int] = {}

    def add(kind_, number, start, end, *, parent=None, path=(), heading=None, code=None, suffix=""):
        start, end = trimmed(text, start, end)
        if end <= start:
            return None
        ident = f"{parent}.{number}" if code is None else f"{document_id}:{code}{number}"
        ident = re.sub(r"\s+", "", ident) + suffix
        used[ident] = used.get(ident, 0) + 1
        if used[ident] > 1:
            ident += f"~{used[ident]}"
        body = text[start:end]
        flags = []
        if PROVISO.search(body):
            flags.append("HAS_PROVISO")
        if EXPLANATION.search(body):
            flags.append("HAS_EXPLANATION")
        if re.search(r"\*[ \t]*\*[ \t]*\*|\[Omitted|\bOmitted\]", body):
            flags.append("OMITTED_TEXT")
        if kind_ == "SCHEDULE_ITEM" and instrument.id in TABLE_SCHEDULES:
            flags.append("COLUMNS_MIXED")
        if EDITOR_NOTE.search(body):
            flags.append("EDITOR_NOTE_INSIDE")
        first, last = where.page(start), where.page(end - 1)
        methods = {p["method"] for p in pages[first["page"] - 1 : last["page"]]}
        scanned = bool(methods - {"native", "blank"})
        rows.append(
            dict(
                id=ident,
                instrument_id=instrument.id,
                document_id=document_id,
                document_sha256=sha,
                kind=kind_,
                number=number,
                parent_id=parent,
                path=tuple(path),
                heading=heading,
                start=start,
                end=end,
                pdf_page=first["page"],
                end_page=last["page"],
                printed_page=first.get("printed_page"),
                text_sha256=fingerprint(body),
                language=language(body),
                text_status="OCR_UNVERIFIED" if scanned else "NATIVE_TEXT",
                flags=tuple(flags),
            )
        )
        return ident

    chapters = [
        (m.start(), re.sub(r"\s+", " ", m.group(1)).strip()) for m in CHAPTER.finditer(text)
    ]

    def before_next_chapter(start, stop):
        """The next chapter's title stands above its first section and is not part of this one."""
        for offset, _ in chapters:
            if start < offset < stop and len(text[offset:stop].strip()) < 200:
                return offset
        return stop

    def chapter(offset):
        before = [name for at, name in chapters if at <= offset]
        return (before[-1],) if before else ()

    structure, contents, missing = "SECTIONS", {}, []
    skip = quoted_spans(text) if instrument.role == "AMENDING" else []
    units: list[tuple[str, int, int]] = []
    if instrument.type not in FULL_TEXT_FALLBACK:
        if instrument.type == "REGULATIONS":
            units = _decimal_units(text, 0, len(text))
            structure = "DECIMAL"
        if len(units) < 25:
            structure = "SECTIONS"
            found, chosen = _chain(text, 0, len(text), skip)
            units = [found[i] for i in chosen]
            contents = _contents(found, chosen)
            numbers = {number_key(number)[0] for number, _, _ in units}
            if instrument.type != "JUDGMENT" and numbers and len(numbers) < max(numbers) * 0.4:
                units = []  # Most numbers are lost, for example in Word automatic numbering.
    suffixes: dict[int, str] = {}
    if structure == "DECIMAL":
        # A unit that is in its place keeps the plain id. A second copy gets "~2".
        times = {number: 1 for number, _, _ in units}
        moved = _misplaced_units(text, units)
        for number, start, _ in moved:
            times[number] = times.get(number, 0) + 1
            suffixes[start] = f"~{times[number]}" if times[number] > 1 else ""
        units = sorted([*units, *moved], key=lambda unit: unit[1])
    body_end = None
    if instrument.id == "cpc-1908" and units:
        orders = [m for m in CPC_ORDER.finditer(text)]
        body_end = next(
            (m.start() for m in orders if m.group(1) == "I" and m.start() > units[0][1] + 5000),
            None,
        )
        if body_end:
            found, chosen = _chain(text, 0, body_end, skip)
            units, contents = [found[i] for i in chosen], _contents(found, chosen)
    if len(units) < 2:
        structure = "PAGES"
        for page, start in zip(pages, where.starts, strict=True):
            add("PAGE", str(page["page"]), start, start + len(page["text"]), code="p")
        return [Provision(**row) for row in rows], {
            "structure": structure,
            "units": len(rows),
            "missing_numbers": [],
        }

    if structure == "SECTIONS" and instrument.type != "JUDGMENT":
        units = _recover(text, units, units[-1][1], skip)
    limit = len(text)
    schedules, extra = [], []
    if structure == "SECTIONS" and instrument.id == "cpc-1908":
        limit = body_end or limit
    elif structure == "SECTIONS" and instrument.type != "JUDGMENT":
        units, limit, schedules = _cut_schedules(text, units, contents)
        if not schedules:
            limit, extra = _later_parts(text, units[-1][1], skip)

    signed = None
    if instrument.type == "JUDGMENT":
        signed = SIGNATURE.search(text, units[-1][2])
        limit = signed.start() if signed else limit
    stops = [start for _, start, _ in units] + [limit]
    decimal_ids: dict[str, str] = {}
    for (number, start, after), stop in zip(units, stops[1:], strict=True):
        stop = before_next_chapter(after, stop)
        body = text[after:stop]
        if structure == "DECIMAL":
            flat = number.replace("-", ".")
            parent = next(
                (
                    decimal_ids[flat.rsplit(".", n)[0]]
                    for n in range(1, flat.count(".") + 1)
                    if flat.rsplit(".", n)[0] in decimal_ids
                ),
                None,
            )
            decimal_ids[flat] = add(
                kind,
                number,
                start,
                stop,
                parent=parent,
                path=chapter(start),
                heading=_heading(body),
                code=short,
                suffix=suffixes.get(start, ""),
            )
            continue
        label = clean_number(number)
        heading = None
        if label in contents:
            a, b = contents[label]
            heading = _heading(text[b : b + 200].split("\n")[0])
        if heading is None and instrument.type != "JUDGMENT":
            heading = _heading(body[:400])
        ident = add(kind, label, start, stop, path=chapter(start), heading=heading, code=short)
        if instrument.type == "JUDGMENT" or ident is None:
            continue
        made: dict = {}
        for child, name, a, b, owner in _children(text, after, stop, ident):
            parent = made.get(owner, owner)
            if made_id := add(child, name, a, b, parent=parent, path=chapter(start)):
                made[a] = made_id

    if signed and len(text[signed.end() :].strip()) > 200:
        # Often another judge's note. It must not be quoted as the last paragraph of the order.
        add(kind, "after-signature", signed.start(), len(text), code=short)

    if instrument.id == "cpc-1908" and body_end:
        marks = [m for m in CPC_ORDER.finditer(text, body_end)]
        for this, following in pairwise([*marks, None]):
            stop = following.start() if following else len(text)
            order = add(
                "ORDER", this.group(1), this.start(), stop, path=("FIRST SCHEDULE",), code="o"
            )
            if order is None:
                continue
            found, chosen = _chain(text, this.end(), stop, [])
            rules = [found[i] for i in chosen]
            ends = [r[1] for r in rules] + [stop]
            for (number, start, after), end in zip(rules, ends[1:], strict=True):
                add(
                    "RULE",
                    f"r{clean_number(number)}",
                    start,
                    end,
                    parent=order,
                    path=("FIRST SCHEDULE", f"ORDER {this.group(1)}"),
                    heading=_heading(text[after : after + 300]),
                )
    for this, following in pairwise([*schedules, None]):
        stop = following.start() if following else len(text)
        name = re.sub(r"\W+", "-", this.group(1).lower().replace("the ", "")).strip("-")
        owner = add("SCHEDULE", name, this.start(), stop, heading=this.group(1).strip(), code="")
        found, chosen = _chain(text, this.end(), stop, skip)
        if owner and len(chosen) >= 5:
            items = [found[i] for i in chosen]
            for (number, start, after), end in zip(
                items, [r[1] for r in items[1:]] + [stop], strict=True
            ):
                add(
                    "SCHEDULE_ITEM",
                    clean_number(number),
                    start,
                    end,
                    parent=owner,
                    path=(this.group(1).strip(),),
                    heading=_heading(text[after : min(end, after + 300)]),
                )
    for part, (items, stop) in enumerate(extra, 2):
        for (number, start, after), end in zip(
            items, [r[1] for r in items[1:]] + [stop], strict=True
        ):
            add(
                kind,
                clean_number(number),
                start,
                end,
                path=(f"PART {part} OF THE FILE",),
                heading=_heading(text[after : min(end, after + 300)]),
                code=f"part{part}-{short}",
            )

    if structure == "SECTIONS":
        whole = sorted({number_key(number)[0] for number, _, _ in units})
        missing = sorted(set(range(1, whole[-1] + 1)) - set(whole))
    report = {
        "structure": structure,
        "units": len(units),
        **({"units_out_of_order": len(suffixes)} if structure == "DECIMAL" else {}),
        "missing_numbers": missing,
        "contents_entries": len(contents),
        "contents_not_found": sorted(
            set(contents) - {clean_number(n) for n, _, _ in units}, key=number_key
        )
        if structure == "SECTIONS"
        else [],
    }
    return [Provision(**row) for row in rows], report

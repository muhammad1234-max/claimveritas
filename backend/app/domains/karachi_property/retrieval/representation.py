"""What the embedding model reads for a chunk, kept apart from the words that may be quoted.

Every line comes from the corpus: titles, chapter names, headings, recorded amendment targets and
printed table captions. Nothing is summarised and no value of a table is interpreted. Offsets and
quotations are never touched, because they come from the source text and not from here.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass, field

VERSIONS = {
    "2a": "Title | chapter | parent heading | number and heading, then the text",
    "2b-labelled": "Named lines, clean headings, amendment targets and time limits, then the text",
}
KIND = {
    "SECTION": "Section", "ARTICLE": "Article", "RULE": "Rule", "REGULATION": "Regulation",
    "PARAGRAPH": "Paragraph", "SCHEDULE": "Schedule", "SCHEDULE_ITEM": "Schedule entry",
    "ORDER": "Order", "PAGE": "Page",
}  # fmt: skip
CONTENTS = re.compile(r"(?:\s*\.){4,}\s*\d*\s*$")  # Leaders of a table of contents.
FOOTNOTE = re.compile(r"(?<=[a-z)])\s*\d{1,3}(?:\[)?\s*$")
CAPTION = re.compile(
    r"(?m)^[ \t]*(Table[ \t]*(?:No\.?[ \t]*)?[\w.-]{1,8}[ \t]*[:\-–.][ \t]*\S.{2,120})$"
)
FIGURE = re.compile(r"\d")
MOST_ROWS, HEADER_LINES = 40, 10


@dataclass(frozen=True)
class Facts:
    """What the corpus records about the provision that holds a chunk."""

    title: str
    year: int | None = None
    kind: str = "SECTION"
    number: str = ""
    heading: str = ""
    path: tuple[str, ...] = ()
    parent_heading: str = ""
    amends: tuple[str, ...] = ()  # Recorded targets, such as "Sindh ... Act, section 7".
    period: str | None = None  # A time limit read by Phase 1B for this schedule entry.
    opening: str = ""  # First words of a long section, for its later chunks.


@dataclass(frozen=True)
class TableRow:
    """One printed line of a table with its caption and header. The layout is not confirmed."""

    caption: str
    header: str
    row: str
    note: str = field(default="as printed, columns not confirmed")


def clean_heading(heading: str | None) -> str:
    """A heading without the page number of a contents list or the number of a footnote."""
    heading = re.sub(r"\s+", " ", heading or "").strip()
    heading = CONTENTS.sub("", heading)
    return FOOTNOTE.sub("", heading).strip(" .-–—:")


def _title(facts: Facts) -> str:
    known = facts.year and str(facts.year) not in facts.title
    return f"{facts.title}, {facts.year}" if known else facts.title


def context(facts: Facts) -> str:
    """The lines before the text."""
    lines = [f"Law: {_title(facts)}"]
    chapter = [clean_heading(p) for p in facts.path[:1]]
    parent = clean_heading(facts.parent_heading)
    lines += [f"Chapter: {c}" for c in chapter if c]
    heading = clean_heading(facts.heading)
    if parent and parent not in {heading, *chapter}:
        lines.append(f"Part of: {parent}")
    number = facts.number.split("~")[0].removeprefix("r")
    name = f"{KIND.get(facts.kind, facts.kind.title())} {number}".strip()
    lines.append(f"{name}: {heading}" if heading else name)
    if facts.amends:
        lines.append(f"Changes: {'; '.join(facts.amends[:2])}")
    if facts.period:
        lines.append(f"Time limit: {facts.period}")
    if facts.opening:
        lines.append(f"Opening words: {facts.opening}")
    return "\n".join(lines)


def embedding_input(facts: Facts, text: str) -> str:
    return f"{context(facts)}\nText: {text}"


def table_rows(text: str) -> list[TableRow]:
    """Printed rows below each caption. A line without two figures is not taken for a row."""
    found = []
    marks = [*CAPTION.finditer(text)]
    for n, mark in enumerate(marks):
        end = marks[n + 1].start() if n + 1 < len(marks) else len(text)
        lines = [re.sub(r"\s+", " ", x).strip() for x in text[mark.end() : end].splitlines()]
        lines = [x for x in lines if x]
        first = next(
            (
                i
                for i, x in enumerate(lines)
                if len(FIGURE.findall(x)) >= 2 and i <= HEADER_LINES * 2
            ),
            None,
        )
        if first is None:
            continue
        header = " ".join(x for x in lines[:first] if not x.lower().startswith("note"))[-200:]
        rows = [x for x in lines[first:] if len(re.findall(r"\d+", x)) >= 2][:MOST_ROWS]
        found += [TableRow(re.sub(r"\s+", " ", mark[1]).strip(), header, x[:200]) for x in rows]
    return found


def table_inputs(facts: Facts, rows: Iterable[TableRow]) -> list[str]:
    """One searchable text for each table: its caption, columns and rows, never a new value."""
    tables: dict[tuple[str, str], list[str]] = {}
    for row in rows:
        tables.setdefault((row.caption, row.header), []).append(row.row)
    return [
        f"{context(facts)}\n{caption}\nColumns: {header}\nRows, {TableRow('', '', '').note}: "
        + "; ".join(lines[:8])
        for (caption, header), lines in tables.items()
    ]

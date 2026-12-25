"""Read a ruled table by position, for pages where the text layer mixes the columns."""

import re
from pathlib import Path

import pypdfium2 as pdfium

ROW_START = re.compile(r"^\s*(?:\d{0,2}\s*\[)?\s*(\d{1,3}(?:-?[A-Z])?)\s*[.\[\]]*\s*[.—–-]")
ROW_IN_LINE = re.compile(r"\.\.\s*(\d{1,3})\s*\.\s*[—–-]\s*$")
PERIOD = re.compile(
    r"\b(One|Two|Three|Six|Ten|Twelve|Fifteen|Twenty|Thirty|Sixty|Ninety)\s+(days?|months?|years?)\b"
)
PART_TITLE = re.compile(
    r"Part\s+[IVX ]+\s*\.?\s*[—–-][—–.\s-]*(?:N[—–-]+)?[A-Z][a-z]+\s+(?:[Yy]ears?|days|months)"
)


def words(page) -> list[tuple[float, float, str]]:
    """Return (left, middle height, text) for each piece of text on a page."""
    layer = page.get_textpage()
    found = []
    for index in range(layer.count_rects()):
        left, bottom, right, top = layer.get_rect(index)
        text = layer.get_text_bounded(left, bottom, right, top)
        if text.strip():
            found.append((left, (bottom + top) / 2, text))
    return found


def column_edges(page) -> list[float]:
    """Return the x positions of vertical rules, and the top and bottom of the table."""
    rules = []
    for item in page.get_objects():
        if item.type == 2:  # A drawn path.
            left, bottom, right, top = item.get_bounds()
            if right - left < 2 and top - bottom > 8:
                rules.append((round(left), bottom, top))
    if not rules:
        return []
    return [
        *sorted({x for x, _, _ in rules}),
        min(bottom for _, bottom, _ in rules),
        max(top for _, _, top in rules),
    ]


def lines(cell: list[tuple[float, float, str]]) -> list[tuple[float, str]]:
    """Join pieces of text that stand on the same line, from top to bottom."""
    rows: list[list] = []
    for left, middle, text in sorted(cell, key=lambda w: (-w[1], w[0])):
        if rows and abs(rows[-1][0] - middle) < 5:
            rows[-1][1].append((left, text))
        else:
            rows.append([middle, [(left, text)]])
    return [
        (middle, " ".join("".join(t for _, t in sorted(parts)).split())) for middle, parts in rows
    ]


def read_rows(path: Path, first: int, last: int) -> list[dict]:
    """Read numbered rows of a three-column table that runs over several pages."""
    rows: list[dict] = []
    document = pdfium.PdfDocument(path)
    try:
        for number in range(first, last + 1):
            page = document[number - 1]
            edges = column_edges(page)
            if len(edges) != 4:
                continue
            one, two, bottom, top = edges
            inside = [w for w in words(page) if bottom - 2 <= w[1] <= top + 2]
            columns = [
                lines([w for w in inside if w[0] < one - 1]),
                lines([w for w in inside if one - 1 <= w[0] < two - 1]),
                lines([w for w in inside if w[0] >= two - 1]),
            ]
            starts = []
            for height, text in columns[0]:
                match = ROW_START.match(text)
                if match:
                    starts.append((height, match.group(1)))
                second = ROW_IN_LINE.search(text)
                if second:  # The next row's number was set at the end of this line.
                    starts.append((height - 10, second.group(1)))
            for column, items in enumerate(columns):
                for height, text in items:
                    # A cell belongs to the last row that starts at or above it.
                    above = [n for h, n in starts if h >= height - 6]
                    if not above:
                        if rows and not text.startswith(("Description", "Period", "Time", "run.")):
                            rows[-1]["cells"][column].append(text)
                        continue
                    key = (number, above[-1])
                    if not rows or rows[-1]["key"] != key:
                        found = next((r for r in rows if r["key"] == key), None)
                        if found is None:
                            found = {"key": key, "cells": [[], [], []]}
                            rows.append(found)
                        found["cells"][column].append(text)
                    else:
                        rows[-1]["cells"][column].append(text)
    finally:
        document.close()
    return [
        {
            "number": row["key"][1],
            "pdf_page": row["key"][0],
            "description": " ".join(row["cells"][0]),
            "period_text": " ".join(row["cells"][1]),
            "starts": " ".join(row["cells"][2]),
        }
        for row in rows
    ]


def periods(rows: list[dict]) -> list[dict]:
    """Return one time limit for each row. A row without a clear limit gets None."""
    result, last = [], 0
    for row in rows:
        digits = re.match(r"\d+", row["number"]).group()
        letter = row["number"][len(digits) :].strip("-")
        value = int(digits)
        # A footnote mark can be glued to the front: "252" is article 52 with mark 2.
        if last and value > last + 20 and int(digits[1:] or 0) >= last:
            value = int(digits[1:])
        last = max(last, value)
        found = PERIOD.search(PART_TITLE.sub(" ", row["period_text"]))
        result.append(
            {
                "article": f"{value}-{letter}" if letter else str(value),
                "pdf_page": row["pdf_page"],
                "period": " ".join(found.group().split()) if found else None,
            }
        )
    return result

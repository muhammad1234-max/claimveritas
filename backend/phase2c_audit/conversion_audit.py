"""Compare the supplied CSV files with the JSONL that the test used, field by field."""

import csv
import io
import re

ARABIC = re.compile(r"[\u0600-\u06ff]")


def read_csv(data: bytes) -> tuple[list[str], list[dict], dict]:
    text = data.decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text, newline="")))
    head, body = rows[0], rows[1:]
    facts = {
        "bytes": len(data),
        "bom": data.startswith(b"\xef\xbb\xbf"),
        "crlf": data.count(b"\r\n"),
        "columns": len(head),
        "rows": len(body),
        "blank_rows": sum(not any(r) for r in body),
        "rows_with_another_width": sum(len(r) != len(head) for r in body),
        "replacement_characters": text.count("\ufffd"),
        "semicolon_separated": len(head) == 1 and ";" in head[0],
    }
    return head, [dict(zip(head, r, strict=False)) for r in body], facts


def differences(left: list[dict], right: list[dict], fields: list[str]) -> list[dict]:
    """Every field whose text is not identical. Nothing is trimmed before the comparison."""
    found = []
    other = {r["id"]: r for r in right}
    for r in left:
        twin = other.pop(r["id"], None)
        if twin is None:
            found.append({"id": r["id"], "field": "(row)", "problem": "MISSING_IN_JSONL"})
            continue
        for name in fields:
            a, b = r.get(name), twin.get(name)
            if a != b:
                same = str(a).replace("\r\n", "\n").strip() == str(b).strip()
                found.append({"id": r["id"], "field": name,
                              "problem": "LINE_ENDS_OR_SPACES" if same else "TEXT"})  # fmt: skip
    found += [{"id": x, "field": "(row)", "problem": "MISSING_IN_CSV"} for x in other]
    return found


def shape(rows: list[dict]) -> dict:
    """What could go wrong in a table: line breaks, commas, dashes, scripts, booleans, blanks."""
    values = [str(v) for r in rows for v in r.values()]
    ids = [r["id"] for r in rows]
    return {
        "rows": len(rows),
        "unique_ids": len(set(ids)),
        "ids_in_order": ids == sorted(ids),
        "cells_with_line_breaks": sum("\n" in v for v in values),
        "cells_with_commas": sum("," in v for v in values),
        "cells_with_semicolons": sum(";" in v for v in values),
        "cells_with_arabic_script": sum(bool(ARABIC.search(v)) for v in values),
        "cells_with_an_en_dash": sum("\u2013" in v for v in values),
        "cells_changed_to_a_date": sum(
            bool(re.fullmatch(r"\d{1,2}-(?:[A-Z][a-z]{2})|[A-Z][a-z]{2}-\d{2}", v)) for v in values
        ),
        "text_booleans": sum(v in ("True", "False") for v in values),
        "empty_cells": sum(v == "" for v in values),
    }

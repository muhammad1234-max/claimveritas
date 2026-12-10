"""Deterministic rank fusion and conservative legal-identifier recognition."""

import math
import re


def validate_query(query: str) -> str:
    if not isinstance(query, str) or not query.strip() or len(query) > 1500 or "\0" in query:
        raise ValueError("Query must contain 1–1500 characters and no NUL.")
    return query.strip()


def bounded(value: int, maximum: int, name: str) -> int:
    if type(value) is not int or not 1 <= value <= maximum:
        raise ValueError(f"{name} must be between 1 and {maximum}.")
    return value


def identifier_labels(query: str) -> list[str]:
    """Recognize explicit labels, Article 6(2)(a), and Annex III; never invent nodes."""
    labels = set(
        re.findall(
            r"\b(?:ART_\d+(?:_P\d+)?(?:_POINT_[A-Z0-9]+)?|"
            r"ANNEX_[IVX]+(?:_ITEM_\d+(?:_\d+)*)?)\b",
            query.upper(),
        )
    )
    for match in re.finditer(
        r"\b(?:article|art\.)\s*(\d+)(?:\s*\(\s*(\d+)\s*\))?"
        r"(?:\s*\(\s*([a-z])\s*\))?",
        query,
        re.I,
    ):
        article, paragraph, point = match.groups()
        label = f"ART_{int(article)}"
        if paragraph:
            label += f"_P{int(paragraph)}"
        if point:
            label += f"_POINT_{point.upper()}"
        labels.add(label)
    for match in re.finditer(r"\bannex\s+([IVX]+)\b", query, re.I):
        labels.add("ANNEX_" + match[1].upper())
    return sorted(labels)


def rrf(lexical: list[dict], semantic: list[dict], *, k: int = 60) -> list[dict]:
    """One vote per distinct section per method. Scores are not probabilities."""
    bounded(k, 1000, "RRF k")
    merged = {}
    for method, rows in [("lexical", lexical), ("semantic", semantic)]:
        seen = set()
        for row in rows:
            sid = row["section_id"]
            if sid in seen:
                continue
            seen.add(sid)
            rank = len(seen)
            item = merged.setdefault(sid, {"section_id": sid, "ranks": {}, "scores": {}})
            item["ranks"][method] = rank
            item["scores"][method] = row["score"]
            if "chunk" in row:
                item["chunk"] = row["chunk"]
    for item in merged.values():
        item["rrf_score"] = math.fsum(1 / (k + r) for r in item["ranks"].values())
    rows = sorted(merged.values(), key=lambda r: (-r["rrf_score"], r["section_id"]))
    return [dict(row, rank=rank) for rank, row in enumerate(rows, 1)]

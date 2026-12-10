"""Conservative explicit-text references; resolution is separate from review.

Only inspected audit entries become verified edges. External, missing, ambiguous
and unselected targets remain diagnostics. No semantic/inferred reference links.
"""

import re

ROMANS = "I II III IV V VI VII VIII IX X XI XII XIII".split()
REFERENCE_EXTRACTOR_VERSION = "explicit_text_v1.0.1"
ARTICLE = re.compile(
    r"\bArticles?\s+(\d+(?:\(\d+\))?(?:\([a-z]\))?"
    r"(?:(?:\s*,\s*|\s+and\s+|\s+to\s+)\d+(?:\(\d+\))?(?:\([a-z]\))?)*)"
)
ANNEX = re.compile(r"\bAnnex(?:es)?\s+([IVX]+(?:(?:\s*,\s*|\s+and\s+|\s+to\s+)[IVX]+)*)\b")
RELATIVE = re.compile(r"\bparagraphs?\s+(\d+(?:(?:\s*,\s*|\s+and\s+|\s+to\s+)\d+)*)")
EXTERNAL = re.compile(
    r"(?:\s*,\s*points?\s+\([a-z0-9]+\))?\s*,?\s+of\s+"
    r"(?:(?:that|the)\s+)?(?:Regulation|Directive|Decision|Treaty)\b"
)


def expand_list(value: str, *, roman: bool = False) -> list[str]:
    parts = re.split(r"\s*,\s*|\s+and\s+", value)
    result = []
    for part in parts:
        limits = re.split(r"\s+to\s+", part)
        if len(limits) == 1:
            result.append(part)
        else:
            start, end = limits
            a, b = (
                (ROMANS.index(start) + 1, ROMANS.index(end) + 1)
                if roman
                else (int(start), int(end))
            )
            if not 0 < a <= b <= 200:
                raise ValueError("Invalid reference range.")
            result.extend(ROMANS[n - 1] if roman else str(n) for n in range(a, b + 1))
    return result


def extract_references(sections: list[dict], available_roots: set[str]) -> tuple[list, list]:
    by_label = {s["canonical_label"]: s for s in sections}
    edges, unresolved = [], []
    for root in (s for s in sections if s["parent_label"] is None):
        descendants = [s for s in sections if s["root_label"] == root["canonical_label"]]
        text = root["raw_text"]
        for pattern, category in [(ARTICLE, "article"), (ANNEX, "annex"), (RELATIVE, "relative")]:
            for match in pattern.finditer(text):
                source = min(
                    (
                        s
                        for s in descendants
                        if s["root_start"] <= match.start() and s["root_end"] >= match.end()
                    ),
                    key=lambda s: len(s["raw_text"]),
                )
                base = {
                    "from_section_id": source["id"],
                    "mention": match[0],
                    "start": match.start() - source["root_start"],
                    "end": match.end() - source["root_start"],
                    "extraction_method": REFERENCE_EXTRACTOR_VERSION,
                    "verified": False,
                }
                if EXTERNAL.match(text[match.end() :]):
                    unresolved.append(dict(base, reason="external_instrument", target_label=None))
                    continue
                try:
                    tokens = expand_list(match[1], roman=category == "annex")
                except (ValueError, IndexError):
                    unresolved.append(dict(base, reason="malformed_range", target_label=None))
                    continue
                for token in tokens:
                    if category == "article":
                        number, *qualifiers = re.findall(r"\d+|[a-z]+", token)
                        target = "ART_" + number
                        if qualifiers:
                            paragraph = target + "_P" + qualifiers[0]
                            point = target + "_POINT_" + qualifiers[0]
                            target = point if point in by_label else paragraph
                        if len(qualifiers) == 2:
                            target += "_POINT_" + qualifiers[1].upper()
                    elif category == "annex":
                        target = "ANNEX_" + token
                        preceding = text[max(0, match.start() - 35) : match.start()]
                        point = re.search(r"\bpoint\s+(\d+)\s+of\s+$", preceding)
                        if point:
                            target += "_ITEM_" + point[1]
                    else:
                        suffix = text[match.end() :]
                        explicit_article = re.match(r"\s+of\s+Article\s+(\d+)", suffix)
                        previous_article = re.search(
                            r"\bArticle\s+(\d+),?\s*$",
                            text[max(0, match.start() - 35) : match.start()],
                        )
                        ambiguous = re.match(r"\s+of\s+(?:that|the)\s+", suffix)
                        if explicit_article:
                            external_tail = suffix[explicit_article.end() :]
                            if EXTERNAL.match(external_tail):
                                unresolved.append(
                                    dict(base, reason="external_instrument", target_label=None)
                                )
                                continue
                        if ambiguous or (
                            not root["canonical_label"].startswith("ART_")
                            and not explicit_article
                            and not previous_article
                        ):
                            unresolved.append(
                                dict(base, reason="ambiguous_relative", target_label=None)
                            )
                            continue
                        qualified = explicit_article or previous_article
                        target_root = (
                            "ART_" + qualified[1] if qualified else root["canonical_label"]
                        )
                        target = target_root + "_P" + token
                    if target in by_label:
                        edges.append(
                            dict(base, to_section_id=by_label[target]["id"], target_label=target)
                        )
                    else:
                        root_target = re.match(r"(?:ART_\d+|ANNEX_[IVX]+)", target)[0]
                        reason = (
                            "outside_subset" if root_target in available_roots else "missing_target"
                        )
                        if root_target in by_label:
                            reason = "unresolved_subdivision"
                        unresolved.append(dict(base, target_label=target, reason=reason))

    # Repeated references at different source offsets are distinct occurrences.
    def key(e):
        return (e["from_section_id"], e["start"], e.get("target_label") or "")

    return sorted(edges, key=key), sorted(unresolved, key=key)


def apply_review(edges: list[dict], audit: dict, source_hash: str) -> list[dict]:
    if audit["source_sha256"] != source_hash:
        raise ValueError("Reference audit belongs to another source snapshot.")
    if any("reason" in edge or not edge.get("to_section_id") for edge in edges):
        raise ValueError(
            "Only resolved reference occurrences may be reviewed; diagnostics are excluded."
        )
    for review in audit["references"]:
        candidates = [
            e
            for e in edges
            if e["from_section_id"].split(":")[-1] == review["from"]
            and e["target_label"] == review["to"]
            and e["mention"] == review["mention"]
            and e["start"] == review["start"]
        ]
        if len(candidates) != 1:
            raise ValueError(f"Reference audit is missing or ambiguous: {review}")
        candidates[0].update(
            verified=True,
            review_method="source_inspection",
            reviewer=audit["reviewer"],
            review_note=review["note"],
        )
    return edges

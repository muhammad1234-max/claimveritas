"""Decode XHTML text without whitespace normalization; map each section to its root.

raw_text is XML-decoded character data including internal formatting whitespace,
not HTML markup or rendered browser text. Python code-point offsets refer to it.
"""

import re
import xml.etree.ElementTree as ET
from collections import Counter

from app.ingestion.source import DOCUMENT_VERSION, PARSER_VERSION, H, sha256, validate_identity

SOURCE_URL = "https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng"


def text_spans(root: ET.Element) -> tuple[str, dict]:
    pieces = []
    spans = {}
    position = 0

    def visit(node):
        nonlocal position
        start = position
        if node.text:
            pieces.append(node.text)
            position += len(node.text)
        for child in node:
            visit(child)
            if child.tail:
                pieces.append(child.tail)
                position += len(child.tail)
        spans[node] = (start, position)

    visit(root)
    return "".join(pieces), spans


def parse_sections(raw: bytes, selected_ids: list[str]) -> list[dict]:
    tree = validate_identity(raw)
    return parse_tree(tree, selected_ids)


def parse_tree(tree: ET.Element, selected_ids: list[str]) -> list[dict]:
    """Parse a validated source tree (also useful for isolated synthetic fixtures)."""
    nodes = {e.get("id"): e for e in tree.iter() if e.get("id")}
    id_counts = Counter(e.get("id") for e in tree.iter() if e.get("id"))
    if len(set(selected_ids)) != len(selected_ids) or any(i not in nodes for i in selected_ids):
        raise ValueError("Duplicate or missing selected root identifiers.")
    # Always preserve source order, independent of configuration ordering.
    roots = [e for e in tree.iter() if e.get("id") in selected_ids]
    sections = []
    labels = set()
    ambiguous = set()
    for root in roots:
        anchor = root.get("id")
        article = anchor.startswith("art_")
        label = "ART_" + anchor[4:] if article else "ANNEX_" + anchor[4:]
        raw_text, spans = text_spans(root)
        parents = {c: p for p in root.iter() for c in p}
        node_labels = {}

        def add(
            canonical,
            kind,
            start,
            end,
            parent,
            source_anchor,
            locator,
            *,
            raw_text=raw_text,
            label=label,
        ):
            if canonical in labels:
                ambiguous.add(canonical)
                return
            if not raw_text[start:end].strip():
                raise ValueError(f"Empty section: {canonical}")
            labels.add(canonical)
            sections.append(
                {
                    "id": f"{DOCUMENT_VERSION}:{canonical}",
                    "document_version": DOCUMENT_VERSION,
                    "canonical_label": canonical,
                    "parent_label": parent,
                    "kind": kind,
                    "order": len(sections),
                    "root_label": label,
                    "root_start": start,
                    "root_end": end,
                    "source_anchor": source_anchor,
                    "source_locator": locator,
                    "source_url": f"{SOURCE_URL}#{source_anchor}",
                    "raw_text": raw_text[start:end],
                    "raw_sha256": sha256(raw_text[start:end].encode()),
                    "parser_version": PARSER_VERSION,
                }
            )

        add(label, "article" if article else "annex", 0, len(raw_text), None, anchor, [])
        node_labels[root] = label
        # Parent-first DOM walk: official paragraph IDs and table row labels.
        for node in root.iter():
            if node is root:
                continue
            current = parents[node]
            while current not in node_labels:
                current = parents[current]
            parent = node_labels[current]
            ident = node.get("id", "")
            paragraph = re.fullmatch(r"(\d{3})\.(\d{3})", ident)
            suffix = kind = None
            if article and paragraph:
                if int(paragraph[1]) != int(anchor[4:]):
                    raise ValueError("Paragraph ID belongs to another article.")
                suffix, kind = f"P{int(paragraph[2])}", "paragraph"
            elif node.tag == H + "tr":
                cells = ["".join(c.itertext()).strip() for c in node if c.tag == H + "td"]
                first = next((c for c in cells if c), "")
                match = re.fullmatch(r"\(([0-9]+|[a-z]+)\)", first)
                item = re.fullmatch(r"(\d+(?:\.\d+)*)\.", first)
                if match:
                    suffix, kind = f"POINT_{match[1].upper()}", "point"
                elif item and not article and anchor != "anx_I":
                    suffix, kind = f"ITEM_{item[1].replace('.', '_')}", "item"
            elif not article and node.get("class") == "oj-enumeration-spacing":
                match = re.match(r"\s*(\d+)\.", "".join(node.itertext()))
                if match:
                    suffix, kind = f"ITEM_{match[1]}", "item"
            if suffix:
                canonical = f"{parent}_{suffix}"
                start, end = spans[node]
                # Use an actual nearest ancestor anchor, never a made-up fragment.
                ancestor = node
                locator = []
                while not ancestor.get("id") or id_counts[ancestor.get("id")] != 1:
                    p = parents[ancestor]
                    locator.insert(0, list(p).index(ancestor))
                    ancestor = p
                add(canonical, kind, start, end, parent, ancestor.get("id"), locator)
                node_labels[node] = canonical
        # Annex I has two independently numbered lists. Keep whole-annex scope;
        # do not invent ambiguous ITEM_1 labels. Annex VII headings retained in root.
    sections = [
        s
        for s in sections
        if not any(
            s["canonical_label"] == a or s["canonical_label"].startswith(a + "_") for a in ambiguous
        )
    ]
    for order, section in enumerate(sections):
        section["order"] = order
        if section["parent_label"] is None:
            section["omitted_ambiguous_labels"] = sorted(
                a for a in ambiguous if a.startswith(section["canonical_label"] + "_")
            )
    return sections

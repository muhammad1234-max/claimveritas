"""Validated immutable G1 snapshot loading and deterministic filesystem rebuild."""

import json
import re
from collections import Counter
from pathlib import Path

from app.ingestion import parser as parser_module
from app.ingestion import references, source


def encoded(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def build(data_dir: Path, *, check: bool = False, fetch_missing: bool = False) -> dict:
    manifest = source.load_manifest(data_dir / "source_manifest.json")
    if manifest.get("reference_extractor_version") != references.REFERENCE_EXTRACTOR_VERSION:
        raise ValueError("Reference extractor version differs from the pinned manifest.")
    raw = source.load_source(data_dir, manifest, fetch_missing=fetch_missing)
    sections = parser_module.parse_sections(raw, manifest["selected_source_ids"])
    expected = manifest["selected_section_ids"]
    if [s["id"] for s in sections] != expected:
        raise ValueError("Section inventory differs from manifest; review parser/coverage changes.")
    tree = source.validate_identity(raw)
    available = set()
    for node in tree.iter():
        ident = node.get("id", "")
        if re.fullmatch(r"art_\d+", ident):
            available.add("ART_" + ident[4:])
        elif re.fullmatch(r"anx_[IVX]+", ident):
            available.add("ANNEX_" + ident[4:])
    edges, unresolved = references.extract_references(sections, available)
    audit = json.loads((data_dir / "qa/source_review.json").read_text(encoding="utf-8"))
    references.apply_review(edges, audit, source.sha256(raw))
    diagnostics = {
        "unresolved_references": unresolved,
        "omitted_ambiguous_labels": [
            a for s in sections for a in s.get("omitted_ambiguous_labels", [])
        ],
        "counts": {
            "sections": len(sections),
            "resolved_occurrences": len(edges),
            "reviewed_occurrences": sum(e["verified"] for e in edges),
            "unresolved_occurrences": len(unresolved),
            "unresolved_by_reason": dict(sorted(Counter(e["reason"] for e in unresolved).items())),
        },
    }
    for name, value in [
        ("sections.json", sections),
        ("references.json", edges),
        ("diagnostics.json", diagnostics),
    ]:
        content = encoded(value)
        expected_hash = manifest["artifacts_sha256"][name]
        if source.sha256(content) != expected_hash:
            raise ValueError(f"Derived snapshot checksum mismatch: {name}")
        path = data_dir / "parsed" / name
        if check:
            if not path.exists() or path.read_bytes() != content:
                raise ValueError(f"Derived artifact missing or changed: {name}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists() or path.read_bytes() != content:
                temporary = path.with_suffix(".tmp")
                temporary.write_bytes(content)
                temporary.replace(path)
    return diagnostics["counts"]


def load_snapshot(data_dir: Path) -> dict:
    build(data_dir, check=True)
    manifest_path = data_dir / "source_manifest.json"
    return {
        "manifest": source.load_manifest(manifest_path),
        "manifest_sha256": source.sha256(manifest_path.read_bytes()),
        "sections": json.loads((data_dir / "parsed/sections.json").read_text(encoding="utf-8")),
        "references": json.loads((data_dir / "parsed/references.json").read_text(encoding="utf-8")),
        "diagnostics": json.loads(
            (data_dir / "parsed/diagnostics.json").read_text(encoding="utf-8")
        ),
    }

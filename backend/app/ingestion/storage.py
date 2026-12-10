"""Atomic, compare-before-reuse corpus persistence. No retrieval or graph engine."""

import json
import math
import re
from collections import Counter
from datetime import date, datetime

from sqlalchemy import text

from app.ingestion.embeddings import canonical, digest, profile_id, vector_literal, weighted_mean


def source_records(snapshot: dict) -> dict[str, list[dict]]:
    manifest = snapshot["manifest"]
    doc = manifest["document_version"]
    records = {
        "documents": [
            {
                "id": doc,
                "celex": manifest["celex"],
                "title": manifest["title"],
                "edition_type": manifest["edition_type"],
                "publication_date": date.fromisoformat(manifest["publication_date"]),
                "language": manifest["language"],
                "source_url": manifest["edition_url"],
                "downloaded_at": datetime.fromisoformat(manifest["acquisition"]["retrieved_at"]),
                "raw_sha256": manifest["raw_sha256"],
                "parser_version": manifest["parser_version"],
                "reference_extractor_version": manifest["reference_extractor_version"],
                "manifest_sha256": snapshot["manifest_sha256"],
                "source_metadata": manifest,
            }
        ],
        "sections": [],
        "section_references": [],
        "reference_diagnostics": [],
    }
    for section in snapshot["sections"]:
        records["sections"].append(
            {
                "id": section["id"],
                "document_id": doc,
                "canonical_label": section["canonical_label"],
                "parent_id": f"{doc}:{section['parent_label']}"
                if section["parent_label"]
                else None,
                "root_id": f"{doc}:{section['root_label']}",
                "kind": section["kind"],
                "source_order": section["order"],
                "raw_text": section["raw_text"],
                "raw_sha256": section["raw_sha256"],
                "root_start": section["root_start"],
                "root_end": section["root_end"],
                "source_url": section["source_url"],
                "source_anchor": section["source_anchor"],
                "source_locator": section["source_locator"],
                "parser_metadata": {
                    "parser_version": section["parser_version"],
                    "omitted_ambiguous_labels": section.get("omitted_ambiguous_labels", []),
                },
            }
        )
    for source in snapshot["references"] + snapshot["diagnostics"]["unresolved_references"]:
        resolved = "to_section_id" in source
        if (not resolved and source["verified"]) or (resolved and "reason" in source):
            raise ValueError("Reference classification/target mismatch.")
        row = {
            "document_id": doc,
            "from_section_id": source["from_section_id"],
            "target_label": source["target_label"],
            "start_offset": source["start"],
            "end_offset": source["end"],
            "mention": source["mention"],
            "extraction_method": source["extraction_method"],
            "verified": source["verified"],
        }
        if resolved:
            row.update(
                to_section_id=source["to_section_id"],
                classification="verified" if source["verified"] else "unreviewed",
                review_metadata={
                    k: source[k]
                    for k in ("reviewer", "review_method", "review_note")
                    if k in source
                },
            )
        else:
            row["reason"] = source["reason"]
        row["id"] = digest(canonical(row).encode())
        records["section_references" if resolved else "reference_diagnostics"].append(row)
    return records


JSON_FIELDS = {"source_metadata", "source_locator", "parser_metadata", "review_metadata", "profile"}
TABLE_KEYS = {
    "documents": ("id",),
    "sections": ("id",),
    "section_references": ("id",),
    "reference_diagnostics": ("id",),
    "embedding_profiles": ("id",),
    "section_embeddings": ("section_id",),
    "embedding_chunks": ("section_id", "ordinal"),
}


def insert_rows(connection, table: str, rows: list[dict]) -> int:
    if table not in TABLE_KEYS:
        raise ValueError("Unknown corpus table.")
    if not rows:
        return 0
    columns = list(rows[0])
    if not all(re.fullmatch(r"[a-z_][a-z0-9_]*", c) for c in columns):
        raise ValueError("Invalid storage column identifier.")
    values = [
        f"CAST(:{c} AS jsonb)"
        if c in JSON_FIELDS
        else f"CAST(:{c} AS vector(384))"
        if c == "embedding"
        else f":{c}"
        for c in columns
    ]
    sql = (
        f"INSERT INTO {table} ({','.join(columns)}) VALUES ({','.join(values)}) "
        "ON CONFLICT DO NOTHING"
    )
    parameters = [
        {
            k: canonical(v) if k in JSON_FIELDS else vector_literal(v) if k == "embedding" else v
            for k, v in row.items()
        }
        for row in rows
    ]
    result = connection.execute(text(sql), parameters)
    return result.rowcount


def scoped_rows(
    connection, table: str, columns: list[str], document_id: str, profile: str | None = None
) -> list[dict]:
    if table not in TABLE_KEYS:
        raise ValueError("Unknown corpus table.")
    projection = ",".join(
        "embedding::text AS embedding" if c == "embedding" else c for c in columns
    )
    if table == "documents":
        where, params = "id=:doc", {"doc": document_id}
    elif table == "embedding_profiles":
        where, params = "id=:profile", {"profile": profile}
    elif table in ("section_embeddings", "embedding_chunks"):
        where = "section_id IN (SELECT id FROM sections WHERE document_id=:doc)"
        params = {"doc": document_id}
    else:
        where, params = "document_id=:doc", {"doc": document_id}
    rows = [
        dict(r)
        for r in connection.execute(
            text(f"SELECT {projection} FROM {table} WHERE {where}"), params
        ).mappings()
    ]
    for row in rows:
        if "embedding" in row:
            row["embedding"] = json.loads(row["embedding"])
    return rows


def assert_exact(
    connection, table: str, expected: list[dict], document_id: str, profile: str | None = None
) -> None:
    if not expected:
        return
    actual = scoped_rows(connection, table, list(expected[0]), document_id, profile)
    key = TABLE_KEYS[table]
    indexed = {tuple(row[k] for k in key): row for row in actual}
    if len(actual) != len(expected):
        raise ValueError(f"Stored {table} inventory differs from pinned input.")
    for row in expected:
        stored = indexed.get(tuple(row[k] for k in key))
        if stored is None:
            raise ValueError(f"Stored {table} identifier differs from pinned input.")
        for column, value in row.items():
            if column == "embedding":
                if len(stored[column]) != 384 or any(
                    abs(a - b) > 1e-5 for a, b in zip(value, stored[column], strict=True)
                ):
                    raise ValueError("Stored embedding differs; refusing silent replacement.")
            elif stored[column] != value:
                raise ValueError(
                    f"Stored {table}.{column} differs; immutable source cannot be overwritten."
                )


def embedding_records(bundle: dict, pin: dict) -> dict[str, list[dict]]:
    pid = profile_id(pin)
    result = {
        "embedding_profiles": [
            {
                "id": pid,
                "model_id": pin["model_id"],
                "model_revision": pin["revision"],
                "dimensions": pin["dimensions"],
                "fastembed_version": pin["fastembed_version"],
                "profile": pin,
            }
        ],
        "section_embeddings": [],
        "embedding_chunks": [],
    }
    for source in bundle["sections"]:
        result["section_embeddings"].append(dict(source, profile_id=pid))
    for source in bundle["chunks"]:
        row = dict(source, profile_id=pid)
        row["start_offset"] = row.pop("start")
        row["end_offset"] = row.pop("end")
        result["embedding_chunks"].append(row)
    return result


def import_snapshot(engine, snapshot: dict, pin: dict, bundle: dict) -> dict:
    """All-or-nothing import, including vectors, with per-document transaction lock."""
    records = source_records(snapshot)
    records.update(embedding_records(bundle, pin))
    doc = snapshot["manifest"]["document_version"]
    inserted = {}
    with engine.begin() as connection:
        connection.execute(
            text("SELECT pg_advisory_xact_lock(hashtextextended(:doc,0))"), {"doc": doc}
        )
        for table, rows in records.items():
            inserted[table] = insert_rows(connection, table, rows)
            assert_exact(connection, table, rows, doc, profile_id(pin))
        # Force deferred source/hierarchy constraints before reporting success.
        connection.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))
        result = verify_database(connection, snapshot, pin)
    return {"inserted": inserted, "state": result}


def verify_database(connection, snapshot: dict, pin: dict) -> dict:
    doc = snapshot["manifest"]["document_version"]
    for table, rows in source_records(snapshot).items():
        assert_exact(connection, table, rows, doc)
    profile = embedding_records({"sections": [], "chunks": []}, pin)["embedding_profiles"]
    assert_exact(connection, "embedding_profiles", profile, doc, profile_id(pin))
    aggregates = scoped_rows(
        connection,
        "section_embeddings",
        ["section_id", "profile_id", "source_sha256", "chunk_count", "embedding"],
        doc,
    )
    chunks = scoped_rows(
        connection,
        "embedding_chunks",
        [
            "section_id",
            "ordinal",
            "profile_id",
            "source_sha256",
            "start_offset",
            "end_offset",
            "raw_sha256",
            "token_count",
            "embedding",
        ],
        doc,
    )
    by_section = {s["id"]: s for s in snapshot["sections"]}
    if {r["section_id"] for r in aggregates} != set(by_section):
        raise ValueError("Section embedding coverage is incomplete.")
    grouped = {key: [] for key in by_section}
    for chunk in chunks:
        grouped[chunk["section_id"]].append(chunk)
    for aggregate in aggregates:
        section = by_section[aggregate["section_id"]]
        planned = sorted(grouped[section["id"]], key=lambda c: c["ordinal"])
        if len(planned) != aggregate["chunk_count"] or not planned:
            raise ValueError("Stored chunk coverage is incomplete.")
        position = 0
        for ordinal, chunk in enumerate(planned):
            if chunk["ordinal"] != ordinal or chunk["start_offset"] != position:
                raise ValueError("Embedding chunks have gaps, overlap or unstable ordering.")
            position = chunk["end_offset"]
            raw = section["raw_text"][chunk["start_offset"] : position]
            if digest(raw.encode()) != chunk["raw_sha256"] or not 0 < chunk["token_count"] <= 480:
                raise ValueError("Stored chunk provenance does not match source.")
        if position != len(section["raw_text"]):
            raise ValueError("Embedding chunks silently truncate source text.")
        for row in [aggregate, *planned]:
            if (
                row["profile_id"] != profile_id(pin)
                or row["source_sha256"] != section["raw_sha256"]
            ):
                raise ValueError("Mixed model profile or source hashes detected.")
            vector = row["embedding"]
            if (
                len(vector) != 384
                or not all(math.isfinite(x) for x in vector)
                or abs(math.fsum(x * x for x in vector) - 1) > 1e-4
            ):
                raise ValueError("Invalid stored embedding dimensions/norm.")
        mean = weighted_mean(planned)
        if max(abs(a - b) for a, b in zip(mean, aggregate["embedding"], strict=True)) > 1e-5:
            raise ValueError("Section embedding aggregation does not match its chunks.")
    verified = connection.execute(
        text("SELECT count(*) FROM verified_section_references WHERE document_id=:doc"),
        {"doc": doc},
    ).scalar_one()
    counts = Counter(r["verified"] for r in snapshot["references"])
    if verified != counts[True]:
        raise ValueError("Trusted-reference view differs from pinned inspection audit.")
    return {
        "document_id": doc,
        "documents": 1,
        "sections": len(by_section),
        "section_embeddings": len(aggregates),
        "embedding_chunks": len(chunks),
        "dimensions": 384,
        "vector_nulls": 0,  # NOT NULL plus complete exact inventory verified above.
        "diagnostics_by_reason": snapshot["diagnostics"]["counts"]["unresolved_by_reason"],
        "resolved_references": len(snapshot["references"]),
        "verified_references": verified,
        "unreviewed_references": counts[False],
        "reference_diagnostics": len(snapshot["diagnostics"]["unresolved_references"]),
        "profile_id": profile_id(pin),
        "source_sha256": snapshot["manifest"]["raw_sha256"],
    }

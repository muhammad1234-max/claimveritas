"""The steps before any prediction is opened: conversion, lineage, mapping and roles."""

from collections import Counter
from urllib.parse import parse_qs, urlsplit

from . import conversion_audit, evidence_groups, files, mapping_audit
from . import reference_lineage as lineage
from .corpus import Corpus

ANNOTATIONS = files.AUDIT / "annotations"
KBTPR = "kbtpr-2002"


def conversion() -> dict:
    downloads = files.Path.home() / "Downloads"
    pairs = (("85f3ed27-Karachi_Review_150.csv", "Karachi_Review_150.csv", files.BLIND),
             ("cebc6bee-ClaimVeritas_Phase2C_Key_150.csv", "ClaimVeritas_Phase2C_Key_150.csv",
              files.KEY))  # fmt: skip
    out, rows = {"files": []}, []
    for kept, name, target in pairs:
        path = files.PRIVATE / "originals" / kept
        head, table, facts = conversion_audit.read_csv(path.read_bytes())
        made = files.lines(target)
        shared = [x for x in head if x in made[0]]
        found = conversion_audit.differences(table, made, shared)
        rows += [{"file": target.name, **x} for x in found]
        again = downloads / name
        out["files"].append({
            "csv": kept, "sha256": files.sha256(path), "facts": facts,
            "download_has_the_same_hash": again.exists()
            and files.sha256(again) == files.sha256(path),
            "jsonl": target.name, "jsonl_bytes": target.stat().st_size,
            "jsonl_sha256": files.sha256(target), "columns_compared": shared,
            "columns_only_in_csv": [x for x in head if x not in made[0]],
            "columns_only_in_jsonl": [x for x in made[0] if x not in head],
            "cells_compared": len(shared) * len(table), "cells_that_differ": len(found),
            "csv_shape": conversion_audit.shape(table), "jsonl_shape": conversion_audit.shape(made),
        })  # fmt: skip
    supplied = files.WORKSPACE / "supplied-originals"
    out["original_jsonl_supplied"] = supplied.exists() and any(supplied.iterdir())
    files.write_json("input_integrity_audit.json", out)
    files.write_csv("input_conversion_differences.csv", rows,
                    ["file", "id", "field", "problem"])  # fmt: skip
    return out


def resource(url: str) -> str:
    """One document, whatever page of it is cited."""
    parts = urlsplit(url)
    return (parse_qs(parts.query).get("doc") or [parts.netloc + parts.path])[0]


def build() -> dict:
    corpus = Corpus()
    names = lineage.index(corpus.rows)
    located = files.load(ANNOTATIONS / "located_v1.json")
    roles = evidence_groups.read((ANNOTATIONS / "roles_v1.txt").read_text("utf-8"))
    mapped = {x["id"]: x for x in files.lines(files.MAPPED)}
    rows, table, seen = [], [], set()
    for row in files.lines(files.KEY):
        entries = lineage.originals(row)
        groups = lineage.group(mapped[row["id"]]["references"], entries)
        tokens = roles[row["id"].split("-")[1]]
        if len(tokens) != len(entries):
            raise ValueError(f"{row['id']} has {len(entries)} references, {len(tokens)} roles")
        first_use: dict[tuple, int] = {}
        for entry, old, token in zip(entries, groups, tokens, strict=True):
            seen.add(resource(entry.url))
            spread = evidence_groups.spread(token, len(entry.parts))
            spare = list(old)
            for place, (point, role) in enumerate(zip(entry.parts, spread, strict=True)):
                keys, how, why = mapping_audit.locate(entry, point, names, located)
                stored = [b for k in keys if (b := corpus.best(k))]
                if not stored and keys:  # A whole file stands for the reference.
                    stored = [r for r in corpus.rows if r["instrument"] == keys[0]][:1]
                    keys = [keys[0] + ":*"]
                top = stored[0] if stored else None
                kind = mapping_audit.classify(entry, point, how, top, len(keys))
                edition = KBTPR in (top or {}).get("instrument", "")
                twin = next((o for o in old if set(o["accepted"]) & set(keys)), None)
                if twin is None:  # A row without a target belongs to the first part without one.
                    twin = next((o for o in spare if not o["accepted"]
                                 or how == "PARENT_ONLY"), None)  # fmt: skip
                if twin in spare:
                    spare.remove(twin)
                same = tuple(keys) or (entry.title, entry.pinpoint, place)
                repeat = first_use.setdefault(same, entry.index)
                rows.append({
                    "question": row["id"], "ref": entry.index, "part": place, "lead": entry.lead,
                    "title": entry.title, "notes": entry.notes, "pinpoint": entry.pinpoint,
                    "url": entry.url, "page": entry.page, "via": point.via,
                    "laws": list(point.laws), "unit": point.unit, "clause": point.clause,
                    "original_accepted": twin["accepted"] if twin else [],
                    "original_status": twin["status"] if twin else "DROPPED_BY_THE_PARSER",
                    "original_role": twin["role"] if twin else None,
                    "accepted": keys, "how": how, "why": why, "class": kind,
                    "class_name": mapping_audit.CLASSES[kind],
                    "searchable": any(b["candidate"] for b in stored),
                    "text_status": top["text_status"] if top else None,
                    "hollow": bool(top) and mapping_audit.hollow(top["text"]),
                    "heading_only": bool(top) and mapping_audit.shell(top, corpus),
                    "later_edition": edition,
                    "applicability": corpus.laws[top["instrument"]]["applicability"]
                    if top else None,
                    "confidence": mapping_audit.confidence(kind, top, edition),
                    "repeat_of": repeat if repeat != entry.index else None, **role,
                })  # fmt: skip
            table.append(_lineage(row, entry, old, rows[-len(entry.parts) :]))
    files.write_lines("pinpoints.jsonl", rows)
    files.write_csv("reference_lineage.csv", table)
    count = reconcile(table, rows, len(seen))
    files.write_json("reference_count_reconciliation.json", count)
    mapping_tables(rows)
    return count


def _lineage(row, entry, old, parts) -> dict:
    extra, lost = max(len(old) - 1, 0), len(parts) - len(old)
    kinds = []
    if extra:
        kinds.append("LEGITIMATE_EXPANSION")
    if lost > 0:
        kinds.append("PINPOINT_LOST")
    if all(p["repeat_of"] is not None for p in parts):
        kinds.append("REPEATS_ANOTHER_REFERENCE")
    return {
        "question_id": row["id"], "original_reference_index": entry.index,
        "original_instrument": " \u2022 ".join([entry.title, *entry.notes]),
        "original_pinpoint": entry.pinpoint, "original_source_url": entry.url,
        "original_pdf_page": entry.page, "normalized_instrument": entry.title,
        "normalized_pinpoint": ", ".join(p["unit"] + p["clause"] for p in parts),
        "normalized_reference_type": parts[0]["via"],
        "expansion_rule": "ONE_ROW_FOR_EACH_NUMBER" if len(parts) > 1 else "NONE",
        "expanded_target_count": len(old), "audited_target_count": len(parts),
        "expanded_target_ids": [o["accepted"] for o in old],
        "audited_target_ids": [p["accepted"] for p in parts],
        "mapping_status": [o["status"] for o in old],
        "duplicate_group": parts[0]["repeat_of"],
        "legal_equivalence_group": [p["accepted"][0] if p["accepted"] else None for p in parts],
        "audit_classification": kinds or ["ONE_TO_ONE"],
        "reviewer_notes": "; ".join(dict.fromkeys(p["why"] for p in parts if p["why"])),
    }  # fmt: skip


def reconcile(table: list[dict], rows: list[dict], resources: int) -> dict:
    """original + legitimate + accidental - lost = final, and then what the final set should be."""
    final = sum(t["expanded_target_count"] for t in table)
    accidental = sum(len(t["expanded_target_ids"]) - len({tuple(x) for x in
                     t["expanded_target_ids"]}) for t in table
                     if t["expanded_target_count"] > 1)  # fmt: skip
    grown = sum(max(t["expanded_target_count"] - 1, 0) for t in table) - accidental
    lost = sum(t["expanded_target_count"] == 0 for t in table)
    dropped = [r for r in rows if r["original_status"] == "DROPPED_BY_THE_PARSER"]
    return {
        "original_references": len(table), "legitimate_expansions": grown,
        "accidental_expansions": accidental, "references_lost_whole": lost,
        "references_merged": 0, "final_mapped_references": final,
        "equation_holds": len(table) + grown + accidental - lost == final,
        "references_that_grew": Counter(t["expanded_target_count"] for t in table),
        "pinpoints_in_the_audit": len(rows), "pinpoints_dropped_inside_references": len(dropped),
        "second_equation_holds": final + len(dropped) == len(rows),
        "references_that_repeat_another": sum(t["duplicate_group"] is not None for t in table),
        "pinpoints_that_repeat_another": sum(r["repeat_of"] is not None for r in rows),
        "distinct_source_documents": resources,
    }  # fmt: skip


SHOWN = ("question", "ref", "part", "title", "pinpoint", "unit", "clause", "original_status",
         "original_accepted", "accepted", "class", "class_name", "confidence", "searchable",
         "text_status", "hollow", "heading_only", "later_edition", "applicability",
         "why")  # fmt: skip


def mapping_tables(rows: list[dict]) -> None:
    files.write_csv("mapping_quality_audit.csv", rows, SHOWN)
    changed = [r for r in rows if sorted(r["accepted"]) != sorted(r["original_accepted"])]
    files.write_csv("incorrect_mappings.csv", changed, SHOWN)
    files.write_csv("ambiguous_mappings.csv", [r for r in rows if r["class"] in "FGJQ"], SHOWN)
    files.write_csv("unsearchable_targets.csv",
                    [r for r in rows if not r["searchable"]], SHOWN)  # fmt: skip


def lock_roles() -> dict:
    """Write the role layer and its hash. The marker says whether predictions were opened."""
    if (files.AUDIT / "reference_role_manifest.json").exists():
        raise SystemExit("The roles are locked")
    rows = files.lines(files.AUDIT / "pinpoints.jsonl")
    layer, queue, required = [], [], []
    for r in rows:
        r = dict(r, notes=list(r["notes"]))
        time = ("DELETED_IN_THE_STORED_EDITION" if r["hollow"] else
                "LATER_EDITION_THAN_CITED" if r["later_edition"] else r["applicability"]
            )  # fmt: skip
        layer.append({
            "question": r["question"], "ref": r["ref"], "part": r["part"],
            "reference_type": r["via"], "role": r["role"], "need": r["need"],
            "any_of": r["any_of"], "legal_equivalence": r["accepted"],
            "temporal_applicability": time, "mapping_confidence": r["confidence"],
            "human_review_status": "NOT_REVIEWED", "status": "RETROSPECTIVE_PROVISIONAL",
        })  # fmt: skip
        if r["lawyer"] or r["class"] in "FGJQ" or r["need"] == "UNRESOLVED":
            queue.append({"question": r["question"], "ref": r["ref"], "title": r["title"],
                          "pinpoint": r["pinpoint"], "role": r["role"], "need": r["need"],
                          "class": r["class_name"], "reason": r["why"] or time})  # fmt: skip
    for q in dict.fromkeys(r["question"] for r in rows):
        mine = [dict(r, accepted=r["accepted"]) for r in rows if r["question"] == q]
        required.append({"question": q, "groups": evidence_groups.groups(mine)})
    made = [files.write_lines("reference_roles_v1.jsonl", layer),
            files.write_lines("required_evidence_groups.jsonl", required),
            files.write_csv("legal_role_review_queue.csv", queue)]  # fmt: skip
    kept = [*made, ANNOTATIONS / "roles_v1.txt", ANNOTATIONS / "located_v1.json",
            files.AUDIT / "pinpoints.jsonl"]  # fmt: skip
    return files.load(files.write_json("reference_role_manifest.json", {
        "predictions_opened_before_the_lock": False,
        "inputs": ["question", "criteria", "references", "text of the law"],
        "made_by": "the auditor, without a lawyer",
        "files": {p.relative_to(files.AUDIT).as_posix(): files.sha256(p) for p in kept},
        "roles": Counter(x["role"] for x in layer), "need": Counter(x["need"] for x in layer),
        "required_groups": sum(len(x["groups"]) for x in required),
        "required_groups_not_held": sum(not g["held"] for x in required for g in x["groups"]),
    }))  # fmt: skip

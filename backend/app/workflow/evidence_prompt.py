"""Provider-neutral lossless evidence packing; no model client or network side effects."""

import json

from app.core.groq_tokens import ContextBudgetExceeded
from app.core.groq_workflow_guard import digest
from app.workflow.groq_preparation import ContextAudit
from app.workflow.schemas import Assessment, Reformulation, Selection


def coverage(windows, sections):
    intervals = {}
    for window in windows:
        section = sections[window["section_id"]]
        start, end = window["start"], window["end"]
        if (
            not 0 <= start < end <= len(section["raw_text"])
            or section["raw_text"][start:end] != window["text"]
        ):
            raise ContextBudgetExceeded("Source window integrity mismatch")
        root = section["root_label"]
        root_section = sections[section["document_version"] + ":" + root]
        a, b = section["root_start"] + start, section["root_start"] + end
        if root_section["raw_text"][a:b] != window["text"]:
            raise ContextBudgetExceeded("Hierarchy offset integrity mismatch")
        intervals.setdefault(root, []).append(
            (section["root_start"] + start, section["root_start"] + end)
        )
    merged = {}
    for root, spans in intervals.items():
        union = []
        for start, end in sorted(spans):
            if union and start <= union[-1][1]:
                union[-1][1] = max(union[-1][1], end)
            else:
                union.append([start, end])
        merged[root] = union
    return merged


def pack_selection(payload, sections):
    """Remove only fully contained, byte-identical text at identical root coordinates.

    No cutoff, summarization, relevance filter or new character window is applied.
    Original offered IDs/offset mappings remain available as aliases. G5 validates
    selections against its original windows; G4 validates the actual stored section.
    """
    windows = payload["windows"]
    before = coverage(windows, sections)
    kept, aliases = [], []
    for index, window in enumerate(windows):
        section = sections[window["section_id"]]
        left = section["root_start"] + window["start"]
        right = section["root_start"] + window["end"]
        container = None
        for other_index, other in sorted(
            enumerate(windows), key=lambda pair: (-len(pair[1]["text"]), pair[0])
        ):
            parent = sections[other["section_id"]]
            a = parent["root_start"] + other["start"]
            b = parent["root_start"] + other["end"]
            if (
                section["root_label"] == parent["root_label"]
                and a <= left < right <= b
                and (b - a > right - left or b - a == right - left and other_index < index)
                and other["text"][left - a : right - a] == window["text"]
            ):
                container = other
                break
        if container is None:
            kept.append(window)
        else:
            parent = sections[container["section_id"]]
            aliases.append(
                {
                    "section_id": window["section_id"],
                    "start": window["start"],
                    "end": window["end"],
                    "container": container["section_id"],
                    "delta": section["root_start"] - parent["root_start"],
                }
            )
    if before != coverage(kept, sections):
        raise ContextBudgetExceeded("Evidence coverage would change")
    links = {}
    for window in windows:
        for step in window.get("path", []):
            if step["kind"] == "reference":
                ident = step["reference_id"]
                links[ident] = [
                    ident,
                    sections[step["from_section_id"]]["canonical_label"],
                    sections[step["to_section_id"]]["canonical_label"],
                ]
    packed = []
    for window in kept:
        entry = {k: v for k, v in window.items() if k != "path"}
        section = sections[window["section_id"]]
        packed.append(entry)
    audit = ContextAudit(
        windows_before=len(windows),
        windows_after=len(kept),
        source_characters_before=sum(len(w["text"]) for w in windows),
        source_characters_after=sum(len(w["text"]) for w in kept),
        coverage_sha256=digest(before),
        aliased_section_ids=[a["section_id"] for a in aliases],
        partial_section_ids=[
            w["section_id"] for w in windows if w["start"] != 0 or w["end"] != w["section_length"]
        ],
    )
    return dict(
        payload,
        windows=packed,
        aliases=aliases,
        audited_links=list(links.values()),
        link_columns=["reference_id", "from_label", "to_label"],
        document_version=sections[windows[0]["section_id"]]["document_version"]
        if windows
        else None,
        context_scope="bounded_source_windows; no absence inference outside supplied context",
    ), audit


def compact_prompt(prompt, schema, sections):
    context_audit = None
    if schema is Reformulation:
        raise ContextBudgetExceeded("Diagnostic reformulation disabled")
    instruction, _, encoded = prompt.rpartition("\n")
    payload = json.loads(encoded)
    if schema is Selection:
        payload, audit = pack_selection(payload, sections)
        context_audit = audit
    elif schema is Assessment:
        # Full citation/path/hash/edition provenance remains in graph/DB. No quote edits.
        original_source = payload["evidence"][0]["citation"]
        payload["source"] = {
            k: original_source[k] for k in ("document_version", "corpus_sha256", "language")
        }
        payload["source"]["document_url"] = original_source["source_url"].split("#", 1)[0]
        for evidence in payload["evidence"]:
            citation = evidence["citation"]
            if citation["verified"] is not True or any(
                citation[k] != payload["source"][k]
                for k in ("document_version", "corpus_sha256", "language")
            ):
                raise ContextBudgetExceeded("Inconsistent verified source context")
            evidence["citation"] = {
                k: citation[k]
                for k in (
                    "verified",
                    "canonical_section_id",
                    "canonical_label",
                    "start",
                    "end",
                    "quote",
                )
            }
            evidence["retrieval"] = {k: evidence["retrieval"][k] for k in ("origin", "hop_depth")}
    transformed = (
        instruction + "\n" + json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    )
    return transformed, context_audit

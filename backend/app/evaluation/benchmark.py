"""Validate candidates and require independent annotation before benchmark freezing."""

import hashlib
import json
from collections import Counter

from app.evaluation.metrics import VERDICTS


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=True).encode()).hexdigest()


def validate(dataset, sections):
    cases = dataset["cases"]
    if len(cases) != 20 or len({c["id"] for c in cases}) != 20:
        raise ValueError("Exactly twenty unique cases required")
    if Counter(c["bucket"] for c in cases) != dict(
        supported=6, contradicted=4, multi_hop=5, insufficient=5
    ):
        raise ValueError("Incorrect proposal buckets")
    for case in cases:
        if not case["claim"].strip() or case["document_id"] != dataset["document_id"]:
            raise ValueError("Invalid claim or source")
        for sid in case["candidate_sections"] + case["gold_sections"]:
            if sid not in sections:
                raise ValueError("Unknown evidence section")
        for span in case["source_spans"]:
            raw = sections[span["section_id"]]["raw_text"]
            if raw[span["start"] : span["end"]] != span["quote"] or not span["quote"]:
                raise ValueError("Candidate source slice mismatch")
    return dataset


def annotation_template(dataset):
    return dict(
        annotator=None,
        dataset_sha256=digest(dataset),
        completed_at=None,
        cases=[
            dict(
                id=c["id"],
                claim=c["claim"],
                verdict=None,
                sections=[],
                requires_cross_reference=None,
                reference_path=[],
                note="",
            )
            for c in dataset["cases"]
        ],
    )


def freeze(dataset, first, second, adjudication):
    """Legacy archive format; final CLI scoring requires annotations.validate_frozen v2."""
    people = [a.get("annotator") for a in (first, second, adjudication)]
    if any(not isinstance(p, str) or not p.strip() for p in people) or len(set(people)) != 3:
        raise ValueError("Three distinct named human reviewers required")
    expected = {c["id"] for c in dataset["cases"]}
    from pathlib import Path

    root = Path(__file__).resolve().parents[3]
    sections = {
        s["id"]: s
        for s in json.loads((root / "data/parsed/sections.json").read_text(encoding="utf-8"))
    }
    audited = [
        r
        for r in json.loads((root / "data/parsed/references.json").read_text(encoding="utf-8"))
        if r["verified"]
    ]

    def descendant(child, ancestor):
        while child in sections:
            if child == ancestor:
                return True
            label = sections[child]["parent_label"]
            if not label:
                break
            child = dataset["document_id"] + ":" + label
        return False

    for form in (first, second, adjudication):
        if form["dataset_sha256"] != digest(dataset) or not form.get("completed_at"):
            raise ValueError("Annotation version/date mismatch")
        if len(form["cases"]) != 20 or {c["id"] for c in form["cases"]} != expected:
            raise ValueError("Incomplete annotation")
        for row in form["cases"]:
            if row["verdict"] not in VERDICTS or type(row["requires_cross_reference"]) is not bool:
                raise ValueError("Incomplete human judgment")
            if any(sid not in sections for sid in row["sections"]):
                raise ValueError("Unknown annotated evidence section")
            if row["verdict"] in {"SUPPORTED", "CONTRADICTED"} and not row["sections"]:
                raise ValueError("Decisive gold verdict requires evidence")
            path = row["reference_path"]
            if len(path) > 2 or any(edge not in audited for edge in path):
                raise ValueError("Only audited bounded reference paths allowed")
            if row["requires_cross_reference"] and not path:
                raise ValueError("Cross-reference judgment requires an audited path")
            for previous, current in zip(path, path[1:], strict=False):
                if not descendant(current["from_section_id"], previous["to_section_id"]):
                    raise ValueError("Disconnected annotated reference path")
            if path and not any(
                descendant(sid, path[-1]["to_section_id"]) for sid in row["sections"]
            ):
                raise ValueError("Annotated path does not reach gold evidence")
            if not row["note"].strip():
                raise ValueError("Source rationale required, including disagreement resolution")
    final = {c["id"]: c for c in adjudication["cases"]}
    cases = [
        dict(
            c,
            gold_verdict=final[c["id"]]["verdict"],
            gold_sections=final[c["id"]]["sections"],
            requires_cross_reference=final[c["id"]]["requires_cross_reference"],
            required_reference_path=final[c["id"]]["reference_path"],
            annotation_status="human_adjudicated",
        )
        for c in dataset["cases"]
    ]
    result = dict(dataset, cases=cases, status="frozen", annotations=[first, second, adjudication])
    return dict(result, benchmark_sha256=digest(result))

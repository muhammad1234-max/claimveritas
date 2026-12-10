"""In-memory SYNTHETIC annotation/prediction fixtures; never real human gold."""

import json
from copy import deepcopy
from uuid import uuid4

from app.evaluation.annotations import ROLES, template
from app.ingestion.snapshot import load_snapshot
from app.ingestion.storage import source_records
from tests.g2_support import ROOT


def candidates():
    return json.loads((ROOT / "evaluation/candidates.json").read_text(encoding="utf-8"))


def snapshot():
    return load_snapshot(ROOT / "data")


def synthetic_forms(dataset, source):
    sections = {s["id"]: s for s in source["sections"]}
    refs = [r for r in source_records(source)["section_references"] if r["verified"]]
    forms = []
    for role in ROLES:
        f = template(dataset, role)
        f.update(
            annotator="synthetic-" + role,
            completed_at="2026-12-02T00:00:00Z",
            human_authored=True,
            no_model_generated_gold=True,
            original_corpus_reviewed=True,
            completed_independently=role != "adjudicator",
        )
        for row, c in zip(f["cases"], dataset["cases"], strict=True):
            multi = c["bucket"] == "multi_hop"
            verdict = {
                "supported": "SUPPORTED",
                "contradicted": "CONTRADICTED",
                "multi_hop": "SUPPORTED",
                "insufficient": "INSUFFICIENT_EVIDENCE",
            }[c["bucket"]]
            row.update(
                verdict=verdict,
                logical_form="single",
                requires_cross_reference=multi,
                genuine_multi_hop=multi,
                note="Synthetic algorithm fixture, NOT human annotation.",
            )
            if c["bucket"] != "insufficient":
                if multi:
                    edges = [
                        next(
                            r
                            for r in refs
                            if r["from_section_id"] == p["from_section_id"]
                            and r["to_section_id"] == p["to_section_id"]
                        )
                        for p in c["required_reference_path"]
                    ]
                    row["reference_ids"] = [r["id"] for r in edges]
                    selected = [
                        (edges[0]["from_section_id"], "context"),
                        (edges[-1]["to_section_id"], "supports"),
                    ]
                    row["why_single_provision_insufficient"] = (
                        "Synthetic distinct-provision fixture only."
                    )
                else:
                    selected = [
                        (
                            c["candidate_sections"][0],
                            "supports" if verdict == "SUPPORTED" else "contradicts",
                        )
                    ]
                for sid, relation in selected:
                    raw = sections[sid]["raw_text"]
                    start = next(i for i, ch in enumerate(raw) if not ch.isspace())
                    row["source_evidence"].append(
                        dict(
                            section_id=sid,
                            start=start,
                            end=min(start + 80, len(raw)),
                            relation=relation,
                        )
                    )
                    row["evidence_groups"].append(dict(section_ids=[sid], relation=relation))
            if role == "adjudicator":
                row.update(
                    adjudication_action="accept_agreement",
                    adjudication_note="Synthetic consensus for algorithm test only.",
                )
        forms.append(f)
    return forms


def prediction(source, claim="Synthetic requirement."):
    sid = source["manifest"]["document_version"] + ":ART_11"
    raw = next(s["raw_text"] for s in source["sections"] if s["id"] == sid)
    calls = [
        dict(
            operation=n,
            status="validated",
            http_status=200,
            usage=dict(input_tokens=100, output_tokens=20, total_tokens=120, reasoning_tokens=5),
            diagnostics=dict(failure_category=None),
        )
        for n in ("Decomposition", "Selection", "Assessment")
    ]
    atom = dict(
        machine_verdict="SUPPORTED",
        needs_review=False,
        evidence=[
            dict(
                canonical_section_id=sid,
                start=176,
                end=339,
                quote=raw[176:339],
                verified=True,
                role="supports",
                retrieval_metadata=dict(path=[]),
            )
        ],
        workflow_metadata=dict(
            claim=dict(text=claim, start=0, end=len(claim)),
            errors=[],
            attempts=[dict(initial=[dict(section_id=sid)])],
            assessment=dict(
                conclusion="supports",
                confidence="adequate",
                judgments=[
                    dict(evidence_id="e1", relation="supports", explanation="Synthetic fixture.")
                ],
            ),
            provider_audit=dict(provider="openai", execution_mode="hosted", calls=calls),
        ),
    )
    payload = dict(
        run_id=str(uuid4()),
        input_text=claim,
        document_version=source["manifest"]["document_version"],
        corpus_sha256=source["manifest"]["raw_sha256"],
        status="completed",
        assessment_mode="hosted",
        model_id="openai:gpt-6.1-sol",
        duration_ms=2000,
        atomic_results=[atom],
        errors=[],
        trace=[dict(operation="hybrid_search", status=s) for s in ("started", "ok")],
    )
    return deepcopy(payload)

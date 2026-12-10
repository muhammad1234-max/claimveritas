"""Independent human annotation protocol. Blank forms are never completed gold."""

from datetime import datetime

from app.evaluation.benchmark import digest, validate
from app.evaluation.metrics import VERDICTS
from app.ingestion.storage import source_records
from app.verification.quotes import Rejection, match_quote

PROTOCOL = "independent-human-v2"
ROLES = ("reviewer_a", "reviewer_b", "adjudicator")
RELATIONS = {"supports", "contradicts", "context"}


def template(dataset, role):
    if role not in ROLES:
        raise ValueError("Unknown review role")
    return dict(
        protocol=PROTOCOL,
        role=role,
        annotator=None,
        completed_at=None,
        dataset_sha256=digest(dataset),
        source_sha256=dataset["source_sha256"],
        human_authored=None,
        no_model_generated_gold=None,
        original_corpus_reviewed=None,
        completed_independently=None,
        cases=[
            dict(
                id=c["id"],
                claim=c["claim"],
                verdict=None,
                logical_form=None,
                source_evidence=[],
                evidence_groups=[],
                requires_cross_reference=None,
                genuine_multi_hop=None,
                reference_ids=[],
                why_single_provision_insufficient="",
                note="",
                adjudication_action=None,
                adjudication_note="",
            )
            for c in dataset["cases"]
        ],
    )


def descendant(sections, child, ancestor):
    seen = set()
    while child in sections and child not in seen:
        if child == ancestor:
            return True
        seen.add(child)
        parent = sections[child]["parent_label"]
        child = sections[child]["document_version"] + ":" + parent if parent else None
    return False


def validate_form(dataset, form, role, snapshot):
    sections = {s["id"]: s for s in snapshot["sections"]}
    validate(dataset, sections)
    if (
        not isinstance(form, dict)
        or set(form) != set(template(dataset, role))
        or form["protocol"] != PROTOCOL
        or form["role"] != role
        or form["dataset_sha256"] != digest(dataset)
        or form["source_sha256"] != dataset["source_sha256"]
        or dataset["source_sha256"] != snapshot["manifest"]["raw_sha256"]
    ):
        raise ValueError("Annotation protocol/source/version mismatch")
    if not isinstance(form["annotator"], str) or not form["annotator"].strip():
        raise ValueError("Human reviewer identity required")
    if any(
        form[k] is not True
        for k in ("human_authored", "no_model_generated_gold", "original_corpus_reviewed")
    ):
        raise ValueError("Human/source-review declarations required")
    if form["completed_independently"] is not (role != "adjudicator"):
        raise ValueError("Independent reviewers and informed adjudication must be distinguished")
    try:
        stamp = datetime.fromisoformat(form["completed_at"].replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            raise ValueError
    except (AttributeError, TypeError, ValueError):
        raise ValueError("Completed review needs an ISO timestamp with timezone") from None
    validate_rows(dataset, form["cases"], snapshot, set(template(dataset, role)["cases"][0]))
    return form


def validate_rows(
    dataset, rows, snapshot, expected_keys, *, candidate_qualification=False, case_ids=None
):
    """Shared mechanical evidence checks; declares no human or AI authorship."""
    sections = {s["id"]: s for s in snapshot["sections"]}
    validate(dataset, sections)
    cases = {c["id"]: c for c in dataset["cases"]}
    required = set(cases) if case_ids is None else set(case_ids)
    if (
        not required
        or required - set(cases)
        or (case_ids is not None and len(case_ids) != len(required))
    ):
        raise ValueError("Distinct existing fragment case IDs required")
    if not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
        raise ValueError("Cases must be annotation objects")
    if (
        len(rows) != len(required)
        or len({r["id"] for r in rows}) != len(required)
        or {r["id"] for r in rows} != required
    ):
        raise ValueError("Exactly the required case judgments are needed")
    audited = {r["id"]: r for r in source_records(snapshot)["section_references"] if r["verified"]}
    for row in rows:
        if set(row) != expected_keys or row["claim"] != cases[row["id"]]["claim"]:
            raise ValueError("Claim/annotation fields changed")
        if row["verdict"] not in VERDICTS or row["logical_form"] not in {"single", "conjunction"}:
            raise ValueError("Verdict and case aggregation form required")
        if any(type(row[k]) is not bool for k in ("requires_cross_reference", "genuine_multi_hop")):
            raise ValueError("Dependency judgment required")
        if not isinstance(row["note"], str) or not row["note"].strip():
            raise ValueError(
                "Source-grounded rationale required, including insufficient-evidence search scope"
            )
        evidence_ids = set()
        if not isinstance(row["source_evidence"], list) or not isinstance(
            row["evidence_groups"], list
        ):
            raise ValueError("Evidence and groups must be arrays")
        for e in row["source_evidence"]:
            if (
                not isinstance(e, dict)
                or set(e) != {"section_id", "start", "end", "relation"}
                or e["relation"] not in RELATIONS
            ):
                raise ValueError("Evidence requires explicit source offsets and relationship")
            if e["section_id"] not in sections:
                raise ValueError("Unknown annotated source section")
            matched = match_quote(
                sections[e["section_id"]]["raw_text"], {"start": e["start"], "end": e["end"]}
            )
            if isinstance(matched, Rejection):
                raise ValueError("Annotated source span fails G4")
            evidence_ids.add(e["section_id"])
        groups = row["evidence_groups"]
        for group in groups:
            if (
                not isinstance(group, dict)
                or set(group) != {"section_ids", "relation"}
                or group["relation"] not in RELATIONS
                or not isinstance(group["section_ids"], list)
                or not group["section_ids"]
                or set(group["section_ids"]) - evidence_ids
            ):
                raise ValueError(
                    "Required evidence groups must reference inspected source evidence"
                )
            if not all(
                any(
                    e["section_id"] == sid and e["relation"] == group["relation"]
                    for e in row["source_evidence"]
                )
                for sid in group["section_ids"]
            ):
                raise ValueError("Group/source relationship mismatch")
        desired = {"SUPPORTED": "supports", "CONTRADICTED": "contradicts"}.get(row["verdict"])
        if desired and not any(g["relation"] == desired for g in groups):
            raise ValueError("Decisive gold verdict needs evidence of that relationship")
        if row["verdict"] == "INSUFFICIENT_EVIDENCE" and groups:
            raise ValueError("Insufficient gold has no decisive gold retrieval identifiers")
        path = row["reference_ids"]
        if not isinstance(path, list) or any(not isinstance(r, str) for r in path):
            raise ValueError(
                "Reference paths contain occurrence ID strings, not unreviewed objects"
            )
        if len(path) > 2 or len(set(path)) != len(path) or any(r not in audited for r in path):
            raise ValueError("Only the frozen audited occurrence allowlist is permitted")
        edges = [audited[r] for r in path]
        if any(
            not descendant(sections, b["from_section_id"], a["to_section_id"])
            for a, b in zip(edges, edges[1:], strict=False)
        ):
            raise ValueError("Disconnected reference path")
        if edges and (
            not any(descendant(sections, edges[0]["from_section_id"], sid) for sid in evidence_ids)
            or not any(
                descendant(sections, sid, edges[-1]["to_section_id"]) for sid in evidence_ids
            )
        ):
            raise ValueError("Both path origin and target require annotated evidence")
        if row["requires_cross_reference"]:
            roots = {sections[sid]["root_label"] for g in groups for sid in g["section_ids"]}
            root_groups = [
                {sections[sid]["root_label"] for sid in g["section_ids"]} for g in groups
            ]
            distinct_groups = any(
                a.isdisjoint(b) for i, a in enumerate(root_groups) for b in root_groups[i + 1 :]
            )
            # An AI candidate may honestly find cross-provision reasoning necessary
            # while rejecting this benchmark's audited traversal qualification.
            # Final owner/human reference validation never enables this exception.
            qualified_path = row["genuine_multi_hop"] and bool(edges)
            declined_candidate = (
                candidate_qualification and row["genuine_multi_hop"] is False and not path
            )
            if (
                not (qualified_path or declined_candidate)
                or len(groups) < 2
                or len(roots) < 2
                or not distinct_groups
                or not row["why_single_provision_insufficient"].strip()
            ):
                raise ValueError(
                    "Multi-hop gold requires distinct provisions and necessity rationale"
                )
        elif row["genuine_multi_hop"] or path:
            raise ValueError("Dependency path cannot silently become a single-provision case")
    return rows


def disagreements(first, second):
    by_id = {r["id"]: r for r in second["cases"]}
    fields = (
        "verdict",
        "logical_form",
        "source_evidence",
        "evidence_groups",
        "requires_cross_reference",
        "genuine_multi_hop",
        "reference_ids",
    )
    return {r["id"]: [k for k in fields if r[k] != by_id[r["id"]][k]] for r in first["cases"]}


def freeze_reviewed(dataset, first, second, final, snapshot):
    for form, role in zip((first, second, final), ROLES, strict=True):
        validate_form(dataset, form, role, snapshot)
    people = {f["annotator"].strip().casefold() for f in (first, second, final)}
    if len(people) != 3:
        raise ValueError("Two independent people and a distinct human adjudicator required")
    times = [
        datetime.fromisoformat(f["completed_at"].replace("Z", "+00:00"))
        for f in (first, second, final)
    ]
    if times[2] < max(times[:2]):
        raise ValueError("Adjudication cannot precede independent review")
    cases, diffs = finalized_cases(dataset, first, second, final)
    result = dict(
        dataset,
        cases=cases,
        status="frozen",
        annotation_protocol=PROTOCOL,
        candidate_dataset=dataset,
        candidate_dataset_sha256=digest(dataset),
        annotations=[first, second, final],
        disagreements=diffs,
    )
    return dict(result, benchmark_sha256=digest(result))


def finalized_cases(dataset, first, second, final, *, status="human_adjudicated_v2"):
    """Derive references after caller validates provenance and source evidence."""
    diffs = disagreements(first, second)
    cases = []
    source = {c["id"]: c for c in dataset["cases"]}
    for row in final["cases"]:
        action = row["adjudication_action"]
        expected = "resolve_disagreement" if diffs[row["id"]] else "accept_agreement"
        if action not in {expected, "correct_agreement"} or not row["adjudication_note"].strip():
            raise ValueError("Explicit adjudication decision and rationale required")
        if action == "accept_agreement":
            first_row = next(r for r in first["cases"] if r["id"] == row["id"])
            if any(
                row[k] != first_row[k]
                for k in (
                    "verdict",
                    "logical_form",
                    "source_evidence",
                    "evidence_groups",
                    "requires_cross_reference",
                    "genuine_multi_hop",
                    "reference_ids",
                )
            ):
                raise ValueError("Changed agreement needs explicit correction")
        c = source[row["id"]]
        expected_verdict = {
            "supported": "SUPPORTED",
            "contradicted": "CONTRADICTED",
            "insufficient": "INSUFFICIENT_EVIDENCE",
        }.get(c["bucket"])
        if expected_verdict and row["verdict"] != expected_verdict:
            raise ValueError(
                "Bucket not qualified; preserve human truth and request versioned revision"
            )
        if c["bucket"] == "multi_hop" and not row["requires_cross_reference"]:
            raise ValueError(
                "Multi-hop bucket not qualified; owner-approved versioned revision required"
            )
        cases.append(
            dict(
                c,
                gold_verdict=row["verdict"],
                gold_sections=sorted(
                    {sid for g in row["evidence_groups"] for sid in g["section_ids"]}
                ),
                gold_evidence_groups=row["evidence_groups"],
                logical_form=row["logical_form"],
                requires_cross_reference=row["requires_cross_reference"],
                required_reference_ids=row["reference_ids"],
                annotation_status=status,
            )
        )
    by_id = {c["id"]: c for c in cases}
    return [by_id[c["id"]] for c in dataset["cases"]], diffs


def validate_frozen(dataset, snapshot):
    from app.evaluation.ai_assisted import PROTOCOL as AI_PROTOCOL
    from app.evaluation.ai_assisted import validate_frozen as validate_ai
    from app.evaluation.exploratory import PROTOCOL as EXPLORATORY_PROTOCOL
    from app.evaluation.exploratory import validate_frozen as validate_exploratory

    if dataset.get("annotation_protocol") == EXPLORATORY_PROTOCOL:
        return validate_exploratory(dataset, snapshot)
    if dataset.get("annotation_protocol") == AI_PROTOCOL:
        return validate_ai(dataset, snapshot)
    if dataset.get("annotation_protocol") != PROTOCOL or dataset.get("status") != "frozen":
        raise ValueError("Final scoring requires v2 human-adjudicated gold")
    if dataset.get("benchmark_sha256") != digest(
        {k: v for k, v in dataset.items() if k != "benchmark_sha256"}
    ):
        raise ValueError("Frozen benchmark checksum mismatch")
    # Preserve the exact original candidate version to revalidate every judgment.
    original = dataset.get("candidate_dataset")
    if original is None or digest(original) != dataset["candidate_dataset_sha256"]:
        raise ValueError("Original candidate version required for frozen revalidation")
    rebuilt = freeze_reviewed(original, *dataset["annotations"], snapshot)
    if rebuilt != dataset:
        raise ValueError("Frozen annotations/derived references inconsistent")
    return dataset

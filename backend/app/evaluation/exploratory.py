"""Separate AI-only references: no human inspection, gold or financial grant implied."""

from app.evaluation.ai_assisted import compare, review_headers, timestamp
from app.evaluation.annotations import finalized_cases, template, validate_rows
from app.evaluation.benchmark import digest

PROTOCOL = "dual-model-ai-exploratory-v1"
PROVENANCE = "ai_annotated_exploratory_not_human_validated"
ADJUDICATION_ORIGIN = "project_codex_source_grounded_adjudication_not_independent_review"
LIMITATIONS = [
    "AI-annotated exploratory references: neither independent human gold nor human validated.",
    "Agreement with these labels is reference agreement, not independently measured "
    "legal accuracy.",
    "The coding assistant adjudicated source/structure; it is not a third independent reviewer.",
    "Reviewer identities, context separation and source supply are reported, not authenticated.",
    "GPT-family overlap, correlated errors, shared training data and development "
    "exposure can bias results.",
    "Twenty selected cases, artificial negatives and overlapping provisions limit generalization.",
    "G4 proves original quotation authenticity, not legal entailment or premise necessity.",
    "Original independent-human and later actual-owner-validation requirements remain unmet.",
]


def validate_adjudication(dataset, first, second, record, snapshot):
    compared = compare(dataset, first, second, snapshot)
    if compared["different_model_families_reported"] is not True:
        raise ValueError("Exploratory dual-model protocol requires distinct reported families")
    if not isinstance(record, dict) or set(record) != {
        "protocol",
        "role",
        "annotation_origin",
        "adjudicator_model_identity",
        "dataset_sha256",
        "source_sha256",
        "completed_at",
        "reviewed_ai_form_sha256",
        "human_source_inspection",
        "cases",
    }:
        raise ValueError("Explicit AI-only source adjudication record required")
    if (
        record["protocol"] != PROTOCOL
        or record["role"] != "ai_source_adjudication"
        or record["annotation_origin"] != ADJUDICATION_ORIGIN
        or record["adjudicator_model_identity"] != "current_codex_assistant_exact_model_not_exposed"
        or record["dataset_sha256"] != digest(dataset)
        or record["source_sha256"] != dataset["source_sha256"]
        or record["reviewed_ai_form_sha256"] != compared["reviewed_ai_form_sha256"]
        or record["human_source_inspection"] is not False
    ):
        raise ValueError("Exploratory adjudication provenance/version/reviews mismatch")
    if timestamp(record["completed_at"]) < max(
        timestamp(h["completed_at"]) for f in (first, second) for h in review_headers(f)
    ):
        raise ValueError("AI adjudication cannot precede its source reviews")
    keys = set(template(dataset, "adjudicator")["cases"][0]) | {"uncertainty"}
    validate_rows(dataset, record["cases"], snapshot, keys)
    for row in record["cases"]:
        if not isinstance(row["uncertainty"], str) or not row["uncertainty"].strip():
            raise ValueError("Explicit AI adjudication uncertainty required")
    return compared


def freeze(dataset, first, second, adjudication, adoption, snapshot):
    compared = validate_adjudication(dataset, first, second, adjudication, snapshot)
    if not isinstance(adoption, dict) or set(adoption) != {
        "protocol",
        "dataset_sha256",
        "authority",
        "recorded_at",
        "owner_authorized_method_and_candidate",
        "human_source_inspection_attested",
        "paid_execution_authorized",
    }:
        raise ValueError("Separate owner instruction adopting exact method/candidate required")
    if (
        adoption["protocol"] != PROTOCOL
        or adoption["dataset_sha256"] != digest(dataset)
        or adoption["authority"] != "project_owner_explicit_chat_instruction"
        or adoption["owner_authorized_method_and_candidate"] is not True
        or adoption["human_source_inspection_attested"] is not False
        or adoption["paid_execution_authorized"] is not False
    ):
        raise ValueError("Exploratory adoption is not human validation or spending permission")
    timestamp(adoption["recorded_at"])
    cases, differences = finalized_cases(dataset, first, second, adjudication, status=PROVENANCE)
    result = dict(
        dataset,
        cases=cases,
        status="frozen",
        annotation_protocol=PROTOCOL,
        reference_provenance=PROVENANCE,
        independently_human_generated=False,
        human_validated=False,
        reference_labels_are_independent_ground_truth=False,
        candidate_dataset=dataset,
        candidate_dataset_sha256=digest(dataset),
        annotations=[first, second, adjudication],
        candidate_adoption=adoption,
        disagreements=differences,
        reviewer_comparison=compared,
        limitations=LIMITATIONS,
    )
    return dict(result, benchmark_sha256=digest(result))


def validate_frozen(dataset, snapshot):
    if dataset.get("status") != "frozen" or dataset.get("annotation_protocol") != PROTOCOL:
        raise ValueError("Frozen exploratory AI references required")
    if dataset.get("benchmark_sha256") != digest(
        {k: v for k, v in dataset.items() if k != "benchmark_sha256"}
    ):
        raise ValueError("Exploratory reference checksum mismatch")
    original = dataset.get("candidate_dataset")
    if not isinstance(original, dict) or digest(original) != dataset.get(
        "candidate_dataset_sha256"
    ):
        raise ValueError("Exact original candidate binding required")
    rebuilt = freeze(original, *dataset["annotations"], dataset["candidate_adoption"], snapshot)
    if rebuilt != dataset:
        raise ValueError("Exploratory labels/provenance/lineage inconsistent")
    return dataset

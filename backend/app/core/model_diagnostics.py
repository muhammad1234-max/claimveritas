"""Closed, content-free validation telemetry; never retain rejected provider text."""

from typing import Literal

from pydantic import Field

from app.workflow.schemas import StrictModel

FailureCategory = Literal[
    "provider_http_failure",
    "provider_transport_failure",
    "provider_timeout",
    "provider_usage_invalid",
    "provider_response_incomplete",
    "provider_response_failed",
    "provider_envelope_invalid",
    "provider_model_mismatch",
    "provider_tier_mismatch",
    "provider_refusal",
    "structured_output_missing",
    "structured_output_invalid_json",
    "structured_schema_invalid",
    "structured_schema_unsupported",
    "structured_pydantic_invalid",
    "decomposition_offsets_invalid",
    "decomposition_coverage_invalid",
    "decomposition_boundaries_invalid",
    "decomposition_text_mismatch",
    "decomposition_spans_overlap_or_unordered",
    "decomposition_passage_ambiguous",
    "trial_multiple_atomic_claims",
    "trial_ambiguous_decomposition",
    "request_authorization_or_budget_failure",
    "case_admission_denied",
    "internal_processing_error",
]


class ModelDiagnostics(StrictModel):
    stage: Literal[
        "admission",
        "transport",
        "usage",
        "envelope",
        "json",
        "schema",
        "pydantic",
        "offsets",
        "trial_profile",
        "complete",
    ] = "admission"
    failure_category: FailureCategory | None = None
    provider_completion_status: (
        Literal[
            "completed",
            "incomplete",
            "failed",
            "cancelled",
            "queued",
            "in_progress",
            "unknown",
        ]
        | None
    ) = None
    schema_accepted: bool | None = None
    pydantic_accepted: bool | None = None
    atomic_claim_count: int | None = Field(default=None, ge=0, le=5)
    ambiguous: bool | None = None
    offsets_verified: bool | None = None
    profile_violation: Literal["multiple_atomic_claims", "ambiguous_decomposition"] | None = None


class ModelOutputFailure(ValueError):
    def __init__(self, diagnostics: ModelDiagnostics):
        self.diagnostics = ModelDiagnostics.model_validate(diagnostics.model_dump())
        if self.diagnostics.failure_category is None:
            raise ValueError("A fixed failure category is required")
        self.code = self.diagnostics.failure_category
        super().__init__(self.code)


def reject(diagnostics: ModelDiagnostics, category: FailureCategory):
    diagnostics.failure_category = category
    return ModelOutputFailure(diagnostics)

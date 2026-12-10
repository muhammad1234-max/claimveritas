"""Initial v1 contract. Source integrity itself is enforced by the G4 service.

Offsets are Python Unicode code points, start inclusive/end exclusive. Never use
JavaScript UTF-16 slicing to reconstruct evidence: display the returned quote.
"""

from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

from app.core.config import MAX_ATOMIC_CLAIMS, MAX_INPUT_CHARACTERS, MAX_REFERENCE_HOPS
from app.core.model import MockScenario


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Verdict(StrEnum):
    SUPPORTED = "SUPPORTED"
    CONTRADICTED = "CONTRADICTED"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    NEEDS_REVIEW = "NEEDS_REVIEW"


class VerifyRequest(Contract):
    text: Annotated[str, Field(strict=True, min_length=1, max_length=MAX_INPUT_CHARACTERS)]
    mock_scenario: MockScenario = "insufficient"
    request_id: UUID | None = None
    inference_mode: Literal["mock", "openai"] = "mock"

    @field_validator("text")
    @classmethod
    def require_content(cls, value: str) -> str:
        if not value.strip() or "\0" in value:
            raise ValueError("Enter a claim containing non-whitespace characters.")
        return value


class ReviewRequest(Contract):
    final_verdict: Verdict
    note: str = Field(max_length=1000, strict=True)


class ReviewDecision(ReviewRequest):
    review_id: UUID
    result_id: UUID
    original_machine_verdict: Verdict
    created_at: datetime


class ReferenceStep(Contract):
    from_section_id: str = Field(min_length=1)
    to_section_id: str = Field(min_length=1)
    reference_label: str = Field(min_length=1)
    verified: Literal[True]
    kind: Literal["reference", "containment"] = "reference"
    reference_id: str | None = None


class EvidenceSpan(Contract):
    document_version: str = Field(min_length=1)
    canonical_section_id: str = Field(min_length=1)
    source_url: HttpUrl
    quote: str = Field(min_length=1)
    start: int = Field(ge=0, strict=True)
    end: int = Field(gt=0, strict=True)
    verified: Literal[True]
    role: Literal["supports", "contradicts", "context"]
    retrieval_method: Literal["lexical", "semantic", "hybrid", "reference_hop", "fixture"]
    retrieval_path: list[ReferenceStep] = Field(max_length=128)
    retrieval_metadata: dict = Field(default_factory=dict)
    source_provenance: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def check_span_and_path(self) -> "EvidenceSpan":
        if sum(s.kind == "reference" for s in self.retrieval_path) > MAX_REFERENCE_HOPS:
            raise ValueError("Reference path exceeds the two-hop limit.")
        if self.end - self.start != len(self.quote):
            raise ValueError("Span length must match quote code-point length.")
        for previous, current in zip(self.retrieval_path, self.retrieval_path[1:], strict=False):
            if previous.to_section_id != current.from_section_id:
                raise ValueError("Reference path must be contiguous.")
        if (
            self.retrieval_path
            and self.retrieval_path[-1].to_section_id != self.canonical_section_id
        ):
            raise ValueError("Reference path must terminate at the evidence section.")
        if (self.retrieval_method == "reference_hop") != bool(self.retrieval_path):
            raise ValueError("Only reference-hop evidence has a nonempty traversal path.")
        return self


class AtomicResult(Contract):
    result_id: UUID
    ordinal: int = Field(ge=0)
    atomic_claim: str = Field(min_length=1, max_length=MAX_INPUT_CHARACTERS)
    machine_verdict: Verdict
    needs_review: bool
    reasoning: str = Field(min_length=1, max_length=2000)
    retry_count: int = Field(ge=0, le=1)
    evidence: list[EvidenceSpan] = Field(max_length=15)
    review_decision: ReviewDecision | None = None
    review_history: list[ReviewDecision] = Field(default_factory=list)
    workflow_metadata: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def check_review(self) -> "AtomicResult":
        if self.machine_verdict == Verdict.NEEDS_REVIEW and not self.needs_review:
            raise ValueError("NEEDS_REVIEW requires its review flag.")
        if self.review_decision and (
            self.review_decision.result_id != self.result_id
            or self.review_decision.original_machine_verdict != self.machine_verdict
        ):
            raise ValueError("Review must reference this result and its original verdict.")
        return self


class RunResponse(Contract):
    run_id: UUID
    input_text: str = Field(min_length=1, max_length=MAX_INPUT_CHARACTERS)
    status: Literal["running", "completed", "failed"]
    document_version: str = Field(min_length=1)
    corpus_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    model_id: str = Field(min_length=1)
    started_at: datetime
    completed_at: datetime | None
    duration_ms: int = Field(ge=0)
    atomic_results: list[AtomicResult] = Field(max_length=MAX_ATOMIC_CLAIMS)
    assessment_mode: Literal["mock", "hosted"] = "mock"
    mock_scenario: str | None = Field(default="legacy_fixture", exclude_if=lambda v: v is None)
    trace: list[dict] = Field(default_factory=list)
    usage: dict[str, int] = Field(default_factory=dict)
    errors: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_results(self) -> "RunResponse":
        if self.completed_at is not None and self.completed_at < self.started_at:
            raise ValueError("Completion cannot precede start.")
        if self.status == "completed" and not self.atomic_results:
            raise ValueError("Completed runs require atomic results.")
        if [r.ordinal for r in self.atomic_results] != list(range(len(self.atomic_results))):
            raise ValueError("Atomic results must preserve contiguous decomposition order.")
        if len({r.result_id for r in self.atomic_results}) != len(self.atomic_results):
            raise ValueError("Result IDs must be unique within a run.")
        if any(
            e.document_version != self.document_version
            for r in self.atomic_results
            for e in r.evidence
        ):
            raise ValueError("Evidence cannot mix corpus editions.")
        return self


class ErrorDetail(Contract):
    code: Literal[
        "INVALID_INPUT", "NOT_IMPLEMENTED", "NOT_FOUND", "METHOD_NOT_ALLOWED", "INTERNAL_ERROR"
    ]
    message: str


class ErrorResponse(Contract):
    error: ErrorDetail


class HealthResponse(Contract):
    status: Literal["ok"] = "ok"
    stage: Literal["G0"] = "G0"

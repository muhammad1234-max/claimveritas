"""Validated internal workflow contracts. HTTP/run persistence remain later gates."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.api.schemas import Verdict, VerifyRequest

Text = Annotated[str, Field(strict=True, min_length=1, max_length=1500)]
Count = Annotated[int, Field(strict=True, ge=0)]
Phase = Literal[
    "decompose",
    "retrieve",
    "follow_references",
    "select_and_verify_spans",
    "assess_evidence",
    "decide",
    "reformulate",
    "mark_review",
    "finish_claim",
    "finalize",
    "end",
]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, revalidate_instances="always")


class AtomicClaim(StrictModel):
    text: Text
    start: Count
    end: Annotated[int, Field(strict=True, gt=0)]


class Decomposition(StrictModel):
    claims: list[AtomicClaim] = Field(min_length=1, max_length=5)
    ambiguous: bool


class SpanSelection(StrictModel):
    section_id: Text
    start: Count
    end: Annotated[int, Field(strict=True, gt=0)]

    @model_validator(mode="after")
    def ordered(self):
        if self.end <= self.start or self.end - self.start > 3000:
            raise ValueError("Select an ordered span of at most 3000 code points.")
        return self


class Selection(StrictModel):
    spans: list[SpanSelection] = Field(max_length=15)


class EvidenceJudgment(StrictModel):
    evidence_id: Text
    relation: Literal["supports", "contradicts", "context"]
    explanation: Annotated[str, Field(strict=True, min_length=1, max_length=600)]


class Assessment(StrictModel):
    conclusion: Literal["supports", "contradicts", "mixed", "insufficient"]
    confidence: Literal["adequate", "uncertain"]
    judgments: list[EvidenceJudgment] = Field(max_length=15)


class Reformulation(StrictModel):
    query: Text


class Citation(StrictModel):
    verified: Literal[True]
    document_version: Text
    canonical_section_id: Text
    canonical_label: Text
    section_sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    corpus_sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
    celex: Text
    edition_type: Text
    publication_date: Text
    language: Text
    source_url: Text
    source_anchor: Text
    source_locator: list[Count]
    root_id: Text
    root_start: Count
    root_end: Count
    quote: Annotated[str, Field(min_length=1, max_length=3000)]
    start: Count
    end: Count

    @model_validator(mode="after")
    def lengths(self):
        if self.end - self.start != len(self.quote):
            raise ValueError("Invalid section offsets.")
        if self.root_end - self.root_start != len(self.quote) or not self.quote.strip():
            raise ValueError("Invalid original slice.")
        return self


class Evidence(StrictModel):
    evidence_id: Text
    citation: Citation
    # Trusted G3 metadata, including scores, origin, chunk and complete containment path.
    retrieval: dict


class ClaimResult(StrictModel):
    claim: AtomicClaim
    machine_verdict: Verdict
    needs_review: bool
    retry_count: Annotated[int, Field(strict=True, ge=0, le=1)]
    queries: list[Text] = Field(min_length=1, max_length=2)
    attempts: list[dict] = Field(default_factory=list, max_length=2)
    evidence: list[Evidence] = Field(default_factory=list, max_length=15)
    assessment: Assessment | None = None
    reason: str
    errors: list[str] = Field(default_factory=list)


class Event(StrictModel):
    sequence: Count
    timestamp: str
    node: str
    operation: str
    status: Literal["started", "ok", "error", "rejected"]
    claim_index: Count
    retry_count: Annotated[int, Field(strict=True, ge=0, le=1)]
    section_ids: list[str] = Field(default_factory=list)
    paths: list[list[dict]] = Field(default_factory=list)
    code: str | None = None


class Limits(StrictModel):
    max_reformulations: Annotated[int, Field(strict=True, ge=0, le=1)] = 1
    max_steps: Annotated[int, Field(ge=1, le=100)] = 80
    max_tool_calls: Annotated[int, Field(ge=0, le=500)] = 500
    max_model_calls: Annotated[int, Field(ge=0, le=26)] = 26
    max_tokens_per_call: Annotated[int, Field(ge=1, le=100000)] = 64000
    max_total_tokens: Annotated[int, Field(ge=1, le=2000000)] = 1500000
    max_output_tokens: Annotated[int, Field(ge=1, le=8192)] = 8192
    timeout_seconds: Annotated[float, Field(gt=0, le=300, allow_inf_nan=False)] = 90.0


class State(StrictModel):
    input_text: Text
    phase: Phase = "decompose"
    claims: list[AtomicClaim] = Field(default_factory=list, max_length=5)
    current_index: Count = 0
    queries: list[Text] = Field(default_factory=list, max_length=2)
    attempts: list[dict] = Field(default_factory=list, max_length=2)
    retry_count: Annotated[int, Field(strict=True, ge=0, le=1)] = 0
    initial: list[dict] = Field(default_factory=list, max_length=5)
    linked: list[dict] = Field(default_factory=list, max_length=10)
    retrieval_diagnostics: dict = Field(default_factory=dict)
    evidence: list[Evidence] = Field(default_factory=list, max_length=15)
    assessment: Assessment | None = None
    verdict: Verdict | None = None
    errors: list[str] = Field(default_factory=list)
    results: list[ClaimResult] = Field(default_factory=list, max_length=5)
    trace: list[Event] = Field(default_factory=list)
    status: Literal["running", "completed", "failed"] = "running"
    steps: Count = 0
    tool_calls: Count = 0
    model_calls: Count = 0
    reserved_tokens: Count = 0

    @model_validator(mode="after")
    def input_and_position(self):
        VerifyRequest(text=self.input_text)
        if self.current_index > len(self.claims):
            raise ValueError("Claim index out of range.")
        if self.phase not in {"decompose", "end", "finalize"}:
            if self.current_index >= len(self.claims) or not self.queries:
                raise ValueError("An active claim and query are required.")
        if self.queries and len(self.queries) != self.retry_count + 1:
            raise ValueError("Query count differs from retry count.")
        return self

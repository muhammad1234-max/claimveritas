"""Read-only presentation of one accepted historical run. No execution entry point."""

from typing import Literal
from uuid import UUID

from fastapi import HTTPException
from pydantic import Field
from sqlalchemy import text

from app.api.provenance import present_retrieval
from app.api.schemas import Contract, ReferenceStep
from app.api.service import ROOT, DemoService
from app.core.openai_workflow_trial import WorkflowAudit
from app.ingestion.snapshot import load_snapshot
from app.verification.service import QuoteVerifier
from app.workflow.openai_workflow_trial import ScopedResponse, WorkflowTrialService

RUN_ID = UUID("a93313c1-0a16-48d2-ab8a-f2850d89b7a6")
CLAIM = (
    "The technical documentation of a high-risk AI system shall be drawn up before that "
    "system is placed on the market or put into service."
)


class StageUsage(Contract):
    operation: Literal["Decomposition", "Selection", "Assessment"]
    http_status: Literal[200]
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    reasoning_tokens: int | None = Field(default=None, ge=0)
    latency_ms: float = Field(ge=0, allow_inf_nan=False)


class HistoricalRetrieval(Contract):
    section_id: str
    origin: Literal["initial_search", "reference_hop"]
    path: list[ReferenceStep]


class PresentationResponse(Contract):
    kind: Literal["historical_live_read_only"] = "historical_live_read_only"
    run: ScopedResponse
    stages: list[StageUsage] = Field(min_length=3, max_length=3)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=0)
    reasoning_tokens: int | None = Field(ge=0)
    standard_estimated_micro_usd: int = Field(ge=0)
    retrieval: list[HistoricalRetrieval]


def load_presentation(engine) -> PresentationResponse:
    # OptionEngine shares the pool without changing the normal application's engine.
    readonly = engine.execution_options(postgresql_readonly=True)
    with readonly.connect() as conn:
        if conn.execute(text("SHOW transaction_read_only")).scalar_one() != "on":
            raise HTTPException(503)
    reader = WorkflowTrialService(readonly, mode="hosted")
    # Invoke the common SELECT/source-validation reader directly; never workflow
    # execution or expiry recovery, which can write running reservations.
    run = DemoService.get(reader, RUN_ID)
    if (
        run.run_id != RUN_ID
        or run.status != "completed"
        or run.assessment_mode != "hosted"
        or run.model_id != "openai:gpt-6.1-sol"
        or run.input_text != CLAIM
        or len(run.atomic_results) != 1
        or run.errors
    ):
        raise HTTPException(503)
    result = run.atomic_results[0]
    if result.retry_count or result.workflow_metadata.get("errors") or not result.evidence:
        raise HTTPException(503)
    audit = WorkflowAudit.model_validate(result.workflow_metadata["provider_audit"])
    if audit.execution_mode != "hosted" or [c.operation for c in audit.calls] != [
        "Decomposition",
        "Selection",
        "Assessment",
    ]:
        raise HTTPException(503)
    stages = []
    for call in audit.calls:
        if call.status != "validated" or call.http_status != 200 or call.usage is None:
            raise HTTPException(503)
        stages.append(
            StageUsage(
                operation=call.operation,
                http_status=call.http_status,
                latency_ms=call.latency_ms,
                input_tokens=call.usage.input_tokens,
                output_tokens=call.usage.output_tokens,
                reasoning_tokens=call.usage.reasoning_tokens,
            )
        )
    retrieval = []
    snapshot = load_snapshot(ROOT / "data")
    with readonly.connect() as conn:
        verifier = QuoteVerifier(conn, snapshot)
        for attempt in result.workflow_metadata["attempts"]:
            for hit in [*attempt["initial"], *attempt["references"]["results"]]:
                provenance = present_retrieval(
                    verifier, snapshot, hit, {"canonical_section_id": hit["section_id"]}
                )
                retrieval.append(
                    HistoricalRetrieval(
                        section_id=hit["section_id"],
                        origin=hit["origin"],
                        path=provenance["retrieval_path"],
                    )
                )
    inputs = sum(s.input_tokens for s in stages)
    outputs = sum(s.output_tokens for s in stages)
    reasons = [s.reasoning_tokens for s in stages]
    return PresentationResponse(
        run=run,
        stages=stages,
        input_tokens=inputs,
        output_tokens=outputs,
        total_tokens=inputs + outputs,
        reasoning_tokens=sum(reasons) if all(n is not None for n in reasons) else None,
        # Historical approved standard uncached rates, not today's invoice/credit.
        standard_estimated_micro_usd=inputs * 2 + outputs * 10,
        retrieval=retrieval,
    )

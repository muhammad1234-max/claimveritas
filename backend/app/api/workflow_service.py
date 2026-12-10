"""G7 workflow execution, transactional finalization and G6-compatible run reads."""

import json
import logging
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from functools import partial
from threading import BoundedSemaphore
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import text

from app.api.provenance import present_retrieval
from app.api.schemas import VerifyRequest
from app.api.service import ROOT, DemoService
from app.core.config import Settings
from app.ingestion.embeddings import load_pin, validate_cache
from app.ingestion.snapshot import load_snapshot
from app.ingestion.storage import verify_database
from app.workflow.mock import OfflineWorkflowModel
from app.workflow.offline import corpus_dependencies
from app.workflow.runner import run_isolated
from app.workflow.schemas import ClaimResult, Event, Limits

logger = logging.getLogger(__name__)


@contextmanager
def workflow_dependencies(root, database_url, scenario):
    with corpus_dependencies(root, database_url) as tools:
        yield OfflineWorkflowModel(scenario), tools


class WorkflowService(DemoService):
    """Reuse G6 read/review behavior. All new requests execute G5 in an isolated process."""

    reasoning_prefix = "Offline mock assessment. "
    allows_hosted = False

    def __init__(self, engine, *, executor=run_isolated, factory=None, limits=None):
        super().__init__(engine)
        self.executor = executor
        self.factory = factory
        self.limits = limits or Limits()
        self.capacity = BoundedSemaphore(1)

    def ready(self):
        if Settings().live_llm_enabled and not self.allows_hosted:
            raise HTTPException(503, detail="PROVIDER_DISABLED")
        try:
            snapshot = load_snapshot(ROOT / "data")
        except Exception:
            raise HTTPException(503, detail="CORPUS_UNAVAILABLE") from None
        try:
            pin = load_pin(ROOT / "data/embedding_model.json")
            validate_cache(ROOT / ".cache/fastembed", pin)
        except Exception:
            raise HTTPException(503, detail="MODEL_CACHE_UNAVAILABLE") from None
        try:
            with self.engine.connect() as conn:
                if conn.execute(text("SELECT version_num FROM alembic_version")).scalar_one() != (
                    "0004_workflow_runs"
                ):
                    raise ValueError("Migration required")
                verify_database(conn, snapshot, pin)
        except Exception:
            raise HTTPException(503, detail="DATABASE_UNAVAILABLE") from None
        return {"status": "ok", "mode": "offline", "provider_calls": "disabled"}

    def submit(self, statement):
        return self.submit_request(VerifyRequest(text=statement))

    def submit_request(self, body):
        if Settings().live_llm_enabled:
            raise HTTPException(503, detail="PROVIDER_DISABLED")
        run_id = body.request_id or uuid4()
        # Detect request retries before paying the cost of snapshot/model validation.
        with self.engine.connect() as conn:
            old = (
                conn.execute(
                    text("SELECT input_text,mock_scenario FROM runs WHERE id=:id"), {"id": run_id}
                )
                .mappings()
                .one_or_none()
            )
        if old:
            if old["input_text"] != body.text or old["mock_scenario"] != body.mock_scenario:
                raise HTTPException(409)
            return self.get(run_id)
        if not self.capacity.acquire(blocking=False):
            raise HTTPException(503)
        try:
            return self._execute(run_id, body)
        finally:
            self.capacity.release()

    def _execute(self, run_id, body):
        if not self._reserve(run_id, body):
            return self.get(run_id)
        return self._run_reserved(run_id, body)

    def _reserve(self, run_id, body):
        self.ready()
        started = datetime.now(UTC)
        with self.engine.begin() as conn:
            verifier = self.verifier(conn)
            doc = verifier.document
            created = conn.execute(
                text("""
                INSERT INTO runs(id,input_text,document_id,corpus_sha256,model_id,
                                 started_at,completed_at,status,mock_scenario)
                VALUES (:id,:input,:doc,:hash,:model,
                        :start,NULL,'running',:scenario)
                ON CONFLICT(id) DO NOTHING RETURNING id
            """),
                dict(
                    id=run_id,
                    input=body.text,
                    doc=doc["id"],
                    hash=doc["raw_sha256"],
                    start=started,
                    scenario=body.mock_scenario,
                    model=self.model_id,
                ),
            ).scalar_one_or_none()
        if created is None:
            # A concurrent process may have reserved this id.
            with self.engine.connect() as conn:
                existing = (
                    conn.execute(
                        text("SELECT input_text,mock_scenario FROM runs WHERE id=:id"),
                        {"id": run_id},
                    )
                    .mappings()
                    .one()
                )
            if (existing["input_text"], existing["mock_scenario"]) != (
                body.text,
                body.mock_scenario,
            ):
                raise HTTPException(409)
            return False
        return True

    def _run_reserved(self, run_id, body):
        factory = self.factory or partial(
            workflow_dependencies,
            ROOT,
            self.engine.url.render_as_string(hide_password=False),
            body.mock_scenario,
        )
        try:
            output = self.executor(body.text, factory, limits=self.limits)
            self._finish(run_id, body.text, output)
        except Exception:
            logger.warning("workflow_finalization_failed run_id=%s", run_id)
            self._fail(run_id, "workflow_or_output_failure")
        saved = self.get(run_id)
        logger.info(
            "workflow_finished run_id=%s status=%s duration_ms=%d model_calls=%d",
            run_id,
            saved.status,
            saved.duration_ms,
            saved.usage.get("model_calls", 0),
        )
        return saved

    def _finish(self, run_id, original, output):
        if (
            output["input_text"] != original
            or output["model_id"] != self.model_id
            or output["assessment_mode"] != self.assessment_mode
            or output["status"] not in {"completed", "failed"}
        ):
            raise ValueError("Invalid workflow output")
        results = [
            ClaimResult.model_validate_json(json.dumps(item)) for item in output["atomic_results"]
        ]
        if not 1 <= len(results) <= 5:
            raise ValueError("Invalid claim count")
        for item in results:
            if original[item.claim.start : item.claim.end] != item.claim.text:
                raise ValueError("Invalid input mapping")
        trace = [Event.model_validate(e).model_dump(mode="json") for e in output["trace"]]
        usage = output["usage"]
        provider_audit = (
            self.validate_provider_audit(output["provider_audit"])
            if "provider_audit" in output
            else None
        )
        for key, cap in {
            "steps": self.limits.max_steps,
            "tool_calls": self.limits.max_tool_calls,
            "model_calls": self.limits.max_model_calls,
            "reserved_token_bound": self.limits.max_total_tokens,
        }.items():
            if type(usage.get(key)) is not int or not 0 <= usage[key] <= cap:
                raise ValueError("Invalid resource counters")
        with self.engine.begin() as conn:
            run = (
                conn.execute(text("SELECT * FROM runs WHERE id=:id FOR UPDATE"), {"id": run_id})
                .mappings()
                .one()
            )
            if run["status"] != "running":
                return
            snapshot = load_snapshot(ROOT / "data")
            verifier = self.verifier(conn)
            if output["source"] and (
                output["source"]["document_version"] != run["document_id"]
                or output["source"]["raw_sha256"] != run["corpus_sha256"]
            ):
                raise ValueError("Source mismatch")
            for ordinal, result in enumerate(results):
                rid = uuid4()
                judgments = (
                    {j.evidence_id: j for j in result.assessment.judgments}
                    if result.assessment
                    else {}
                )
                why = self.reasoning_prefix + (
                    " ".join(j.explanation for j in judgments.values())[:1800]
                    if judgments
                    else result.reason
                )
                metadata = result.model_dump(
                    mode="json", exclude={"evidence", "machine_verdict", "needs_review"}
                )
                if provider_audit is not None:
                    metadata["provider_audit"] = provider_audit
                conn.execute(
                    text("""
                    INSERT INTO atomic_results(id,run_id,ordinal,atomic_claim,machine_verdict,
                        needs_review,reasoning,retry_count,workflow_metadata)
                    VALUES (:id,:run,:ordinal,:claim,:verdict,:review,:why,:retry,
                            CAST(:metadata AS jsonb))
                """),
                    dict(
                        id=rid,
                        run=run_id,
                        ordinal=ordinal,
                        claim=result.claim.text,
                        verdict=result.machine_verdict.value,
                        review=result.needs_review,
                        why=why,
                        retry=result.retry_count,
                        metadata=json.dumps(metadata),
                    ),
                )
                for index, evidence in enumerate(result.evidence):
                    proof = verifier.serialize(evidence.citation.model_dump())
                    if proof.get("verified") is not True:
                        raise ValueError("Citation revalidation failed")
                    retrieval = dict(evidence.retrieval)
                    judgment = judgments.get(evidence.evidence_id)
                    retrieval["role"] = judgment.relation if judgment else "context"
                    present_retrieval(verifier, snapshot, retrieval, proof)
                    conn.execute(
                        text("""
                        INSERT INTO evidence_spans(result_id,ordinal,section_id,proof,retrieval)
                        VALUES (:id,:ordinal,:sid,CAST(:proof AS jsonb),CAST(:retrieval AS jsonb))
                    """),
                        dict(
                            id=rid,
                            ordinal=index,
                            sid=proof["canonical_section_id"],
                            proof=json.dumps(proof),
                            retrieval=json.dumps(retrieval),
                        ),
                    )
            conn.execute(
                text("""
                UPDATE runs SET status=:status,completed_at=:end,trace=CAST(:trace AS jsonb),
                    usage=CAST(:usage AS jsonb),errors=CAST(:errors AS jsonb) WHERE id=:id
            """),
                dict(
                    id=run_id,
                    status=output["status"],
                    end=datetime.now(UTC),
                    trace=json.dumps(trace),
                    usage=json.dumps(usage),
                    errors=json.dumps(output["errors"]),
                ),
            )

    def _fail(self, run_id, code):
        with self.engine.begin() as conn:
            conn.execute(
                text("""
                UPDATE runs SET status='failed',completed_at=:now,errors=CAST(:errors AS jsonb)
                WHERE id=:id AND status='running'
            """),
                dict(id=run_id, now=datetime.now(UTC), errors=json.dumps([code])),
            )

    def get(self, run_id):
        with self.engine.connect() as conn:
            row = (
                conn.execute(
                    text("SELECT status,started_at FROM runs WHERE id=:id"), {"id": run_id}
                )
                .mappings()
                .one_or_none()
            )
        if (
            row
            and row["status"] == "running"
            and (
                datetime.now(UTC) - row["started_at"]
                > timedelta(seconds=self.limits.timeout_seconds + 30)
            )
        ):
            self._fail(run_id, "interrupted_or_expired")
        return super().get(run_id)

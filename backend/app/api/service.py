"""G6 offline fixture adapter and transactional PostgreSQL run/review storage."""

import json
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import text

from app.api.provenance import present_retrieval
from app.api.schemas import ReviewDecision, ReviewRequest, RunResponse, Verdict
from app.ingestion.snapshot import load_snapshot
from app.verification.service import QuoteVerifier

ROOT = Path(__file__).resolve().parents[3]
if not (ROOT / "data").exists():
    ROOT = Path("/app")
EXAMPLES = {
    "Technical documentation must be prepared before market placement.": Verdict.SUPPORTED,
    "Technical documentation may always be prepared after market placement.": Verdict.CONTRADICTED,
    "The requirements have uncertain applicability to my system.": Verdict.NEEDS_REVIEW,
}


class DemoService:
    model_id = "offline-scripted-mock"
    assessment_mode = "mock"
    accepted_model_ids = {"offline-scripted-mock", "offline-g6-fixture"}
    response_model = RunResponse

    def validate_provider_audit(self, value):
        from app.workflow.groq_preparation import validate_audit

        return validate_audit(value)

    def __init__(self, engine):
        self.engine = engine

    def verifier(self, connection):
        return QuoteVerifier(connection, load_snapshot(ROOT / "data"))

    def submit_request(self, body):
        return self.submit(body.text)

    def submit(self, statement):
        claims = [line.strip() for line in statement.splitlines() if line.strip()]
        if len(claims) > 5:
            raise HTTPException(422)
        run_id, now = uuid4(), datetime.now(UTC)
        with self.engine.begin() as conn:
            snapshot = load_snapshot(ROOT / "data")
            verifier = QuoteVerifier(conn, snapshot)
            doc = verifier.document
            conn.execute(
                text("""
                INSERT INTO runs VALUES (:id,:input,:doc,:hash,:model,:start,:end)
            """),
                dict(
                    id=run_id,
                    input=statement,
                    doc=doc["id"],
                    hash=doc["raw_sha256"],
                    model="offline-g6-fixture",
                    start=now,
                    end=now,
                ),
            )
            for ordinal, claim in enumerate(claims):
                verdict = EXAMPLES.get(claim, Verdict.INSUFFICIENT_EVIDENCE)
                rid = uuid4()
                conn.execute(
                    text("""
                    INSERT INTO atomic_results VALUES
                        (:id,:run,:ordinal,:claim,:verdict,:review,:why)
                """),
                    dict(
                        id=rid,
                        run=run_id,
                        ordinal=ordinal,
                        claim=claim,
                        verdict=verdict.value,
                        review=verdict == Verdict.NEEDS_REVIEW,
                        why="Scripted offline demonstration. "
                        + (
                            "This input has no configured assessment fixture."
                            if claim not in EXAMPLES
                            else "Inspect the original source and record your own review."
                        ),
                    ),
                )
                if verdict != Verdict.INSUFFICIENT_EVIDENCE:
                    sid = doc["id"] + ":ART_11_P1"
                    proof = verifier.verify_quote(sid, {"start": 30, "end": 193})
                    proof = verifier.serialize(proof)
                    if proof.get("verified") is not True:
                        raise HTTPException(503)
                    conn.execute(
                        text("INSERT INTO evidence_spans VALUES (:id,0,:sid,CAST(:p AS jsonb))"),
                        dict(id=rid, sid=sid, p=json.dumps(proof)),
                    )
        return self.get(run_id)

    def get(self, run_id):
        with self.engine.connect() as conn:
            run = (
                conn.execute(text("SELECT * FROM runs WHERE id=:id"), {"id": run_id})
                .mappings()
                .one_or_none()
            )
            if run is None:
                raise HTTPException(404)
            if run["model_id"] not in self.accepted_model_ids:
                raise HTTPException(503)
            snapshot = load_snapshot(ROOT / "data")
            verifier = QuoteVerifier(conn, snapshot)
            if (
                run["document_id"] != verifier.document["id"]
                or run["corpus_sha256"] != verifier.document["raw_sha256"]
            ):
                raise HTTPException(503)
            results = []
            for row in conn.execute(
                text("SELECT * FROM atomic_results WHERE run_id=:id ORDER BY ordinal"),
                {"id": run_id},
            ).mappings():
                metadata = row["workflow_metadata"]
                if "provider_audit" in metadata:
                    try:
                        self.validate_provider_audit(metadata["provider_audit"])
                    except ValueError:
                        raise HTTPException(503) from None
                evidence = []
                for stored in conn.execute(
                    text("SELECT * FROM evidence_spans WHERE result_id=:id ORDER BY ordinal"),
                    {"id": row["id"]},
                ).mappings():
                    proof = verifier.serialize(stored["proof"])
                    if (
                        proof.get("verified") is not True
                        or proof["canonical_section_id"] != stored["section_id"]
                    ):
                        raise HTTPException(503)
                    provenance = {
                        "role": "context",
                        "retrieval_method": "fixture",
                        "retrieval_path": [],
                    }
                    if run["model_id"] != "offline-g6-fixture":
                        provenance = present_retrieval(
                            verifier, snapshot, stored["retrieval"], proof
                        )
                    evidence.append(
                        {
                            **{
                                k: proof[k]
                                for k in (
                                    "document_version",
                                    "canonical_section_id",
                                    "source_url",
                                    "quote",
                                    "start",
                                    "end",
                                    "verified",
                                )
                            },
                            **provenance,
                        }
                    )
                reviews = [
                    self.decision(r)
                    for r in conn.execute(
                        text(
                            "SELECT * FROM review_decisions WHERE result_id=:id ORDER BY sequence"
                        ),
                        {"id": row["id"]},
                    ).mappings()
                ]
                results.append(
                    dict(
                        result_id=row["id"],
                        ordinal=row["ordinal"],
                        atomic_claim=row["atomic_claim"],
                        machine_verdict=row["machine_verdict"],
                        needs_review=row["needs_review"],
                        reasoning=row["reasoning"],
                        retry_count=row["retry_count"],
                        workflow_metadata=row["workflow_metadata"],
                        evidence=evidence,
                        review_decision=reviews[-1] if reviews else None,
                        review_history=reviews,
                    )
                )
            return self.response_model(
                assessment_mode=self.assessment_mode,
                run_id=run["id"],
                input_text=run["input_text"],
                status=run["status"],
                document_version=run["document_id"],
                corpus_sha256=run["corpus_sha256"],
                model_id=run["model_id"],
                started_at=run["started_at"],
                completed_at=run["completed_at"],
                duration_ms=max(
                    0,
                    int(
                        (
                            (run["completed_at"] or datetime.now(UTC)) - run["started_at"]
                        ).total_seconds()
                        * 1000
                    ),
                ),
                mock_scenario=(
                    None
                    if self.response_model is RunResponse
                    and (
                        self.assessment_mode == "hosted"
                        or run["model_id"] == "offline-openai-application-gpt-6.1-sol"
                    )
                    else run["mock_scenario"]
                ),
                trace=run["trace"],
                usage=run["usage"],
                errors=run["errors"],
                atomic_results=results,
            )

    @staticmethod
    def decision(row):
        return ReviewDecision(
            review_id=row["id"],
            result_id=row["result_id"],
            original_machine_verdict=row["original_machine_verdict"],
            final_verdict=row["final_verdict"],
            note=row["note"],
            created_at=row["created_at"],
        )

    def review(self, result_id, body: ReviewRequest):
        with self.engine.begin() as conn:
            row = (
                conn.execute(text("SELECT * FROM atomic_results WHERE id=:id"), {"id": result_id})
                .mappings()
                .one_or_none()
            )
            if row is None:
                raise HTTPException(404)
            decision = ReviewDecision(
                review_id=uuid4(),
                result_id=result_id,
                original_machine_verdict=row["machine_verdict"],
                final_verdict=body.final_verdict,
                note=body.note,
                created_at=datetime.now(UTC),
            )
            conn.execute(
                text("""
                INSERT INTO review_decisions(id,result_id,original_machine_verdict,
                    final_verdict,note,created_at)
                VALUES (:review_id,:result_id,:original_machine_verdict,
                        :final_verdict,:note,:created_at)
            """),
                decision.model_dump(),
            )
            return decision

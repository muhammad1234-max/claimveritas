"""Persist offline G6 runs and append-only reviewer decisions."""

from alembic import op
from sqlalchemy import text

revision = "0003_runs_reviews"
down_revision = "0002_corpus_storage"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
CREATE TABLE runs (
 id uuid PRIMARY KEY, input_text text NOT NULL CHECK(length(input_text) BETWEEN 1 AND 1500),
 document_id text NOT NULL REFERENCES documents(id), corpus_sha256 char(64) NOT NULL,
 model_id text NOT NULL, started_at timestamptz NOT NULL, completed_at timestamptz NOT NULL
);
CREATE TABLE atomic_results (
 id uuid PRIMARY KEY, run_id uuid NOT NULL REFERENCES runs(id), ordinal integer NOT NULL,
 atomic_claim text NOT NULL, machine_verdict text NOT NULL CHECK(machine_verdict IN
 ('SUPPORTED','CONTRADICTED','INSUFFICIENT_EVIDENCE','NEEDS_REVIEW')),
 needs_review boolean NOT NULL, reasoning text NOT NULL, UNIQUE(run_id,ordinal)
);
CREATE TABLE evidence_spans (
 result_id uuid NOT NULL REFERENCES atomic_results(id), ordinal integer NOT NULL,
 section_id text NOT NULL REFERENCES sections(id), proof jsonb NOT NULL,
 PRIMARY KEY(result_id,ordinal)
);
CREATE TABLE review_decisions (
 sequence bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
 id uuid UNIQUE NOT NULL, result_id uuid NOT NULL REFERENCES atomic_results(id),
 original_machine_verdict text NOT NULL,
 final_verdict text NOT NULL CHECK(final_verdict IN
 ('SUPPORTED','CONTRADICTED','INSUFFICIENT_EVIDENCE','NEEDS_REVIEW')),
 note text NOT NULL CHECK(length(note)<=1000), created_at timestamptz NOT NULL
);
CREATE INDEX ix_reviews_result ON review_decisions(result_id,sequence);
""")
    for table in ("runs", "atomic_results", "evidence_spans", "review_decisions"):
        op.execute(
            f"CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON {table} "
            "FOR EACH ROW EXECUTE FUNCTION claimveritas_immutable_row()"
        )


def downgrade():
    if op.get_bind().execute(text("SELECT EXISTS(SELECT 1 FROM runs)")).scalar():
        raise RuntimeError("Preserve populated runs before downgrade.")
    for table in ("review_decisions", "evidence_spans", "atomic_results", "runs"):
        op.execute(f"DROP TABLE {table}")

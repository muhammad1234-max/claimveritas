"""Add bounded workflow execution metadata while preserving G6 runs."""

from alembic import op
from sqlalchemy import text

revision = "0004_workflow_runs"
down_revision = "0003_runs_reviews"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
ALTER TABLE runs ADD COLUMN status text NOT NULL DEFAULT 'completed'
 CHECK(status IN ('running','completed','failed'));
ALTER TABLE runs ADD COLUMN mock_scenario text NOT NULL DEFAULT 'legacy_fixture';
ALTER TABLE runs ADD COLUMN trace jsonb NOT NULL DEFAULT '[]';
ALTER TABLE runs ADD COLUMN usage jsonb NOT NULL DEFAULT '{}';
ALTER TABLE runs ADD COLUMN errors jsonb NOT NULL DEFAULT '[]';
ALTER TABLE runs ALTER COLUMN completed_at DROP NOT NULL;
ALTER TABLE atomic_results ADD COLUMN retry_count integer NOT NULL DEFAULT 0
 CHECK(retry_count BETWEEN 0 AND 1);
ALTER TABLE atomic_results ADD COLUMN workflow_metadata jsonb NOT NULL DEFAULT '{}';
ALTER TABLE evidence_spans ADD COLUMN retrieval jsonb NOT NULL DEFAULT '{}';
DROP TRIGGER immutable_row ON runs;
CREATE FUNCTION claimveritas_finalize_run() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='DELETE' THEN RAISE EXCEPTION 'Run deletion is forbidden'; END IF;
 IF OLD.status <> 'running' OR NEW.status NOT IN ('completed','failed')
 OR NEW.completed_at IS NULL OR NEW.completed_at < OLD.started_at
 OR (NEW.id,NEW.input_text,NEW.document_id,NEW.corpus_sha256,NEW.model_id,
     NEW.started_at,NEW.mock_scenario) IS DISTINCT FROM
    (OLD.id,OLD.input_text,OLD.document_id,OLD.corpus_sha256,OLD.model_id,
     OLD.started_at,OLD.mock_scenario) THEN
   RAISE EXCEPTION 'Only running-to-terminal transitions are allowed';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER finalize_run BEFORE UPDATE OR DELETE ON runs
 FOR EACH ROW EXECUTE FUNCTION claimveritas_finalize_run();
""")


def downgrade():
    if op.get_bind().execute(text("SELECT EXISTS(SELECT 1 FROM runs)")).scalar():
        raise RuntimeError("Preserve populated runs before downgrade.")
    op.execute("""
DROP TRIGGER finalize_run ON runs;
DROP FUNCTION claimveritas_finalize_run();
CREATE TRIGGER immutable_row BEFORE UPDATE OR DELETE ON runs
 FOR EACH ROW EXECUTE FUNCTION claimveritas_immutable_row();
ALTER TABLE evidence_spans DROP COLUMN retrieval;
ALTER TABLE atomic_results DROP COLUMN workflow_metadata, DROP COLUMN retry_count;
ALTER TABLE runs DROP COLUMN errors, DROP COLUMN usage, DROP COLUMN trace,
 DROP COLUMN mock_scenario, DROP COLUMN status;
ALTER TABLE runs ALTER COLUMN completed_at SET NOT NULL;
""")

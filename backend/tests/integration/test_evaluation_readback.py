"""Read-only accepted engineering milestone; never counted as a benchmark prediction."""

from copy import deepcopy
from uuid import UUID

import pytest
from sqlalchemy import text

from app.evaluation.metrics import summarize
from app.evaluation.records import normalize
from app.ingestion.snapshot import load_snapshot
from app.verification.service import QuoteVerifier
from app.workflow.openai_workflow_trial import WorkflowTrialService
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]
RUN_ID = UUID("a93313c1-0a16-48d2-ab8a-f2850d89b7a6")


@pytest.mark.parametrize("tamper", [False, True])
def test_read_only_actual_saved_trace_usage_and_g4(tamper):
    with repository() as repo:
        if not repo.connection.execute(
            text("SELECT EXISTS(SELECT 1 FROM runs WHERE id=:id)"), {"id": RUN_ID}
        ).scalar_one():
            pytest.skip("Optional accepted live engineering record absent on this checkout")
        saved = (
            WorkflowTrialService(repo.connection.engine, mode="hosted")
            .get(RUN_ID)
            .model_dump(mode="json")
        )
        saved = deepcopy(saved)
        if tamper:
            saved["atomic_results"][0]["evidence"][0]["quote"] = "REJECTED-UNVERIFIED-TEXT"
        verifier = QuoteVerifier(repo.connection, load_snapshot(ROOT / "data"))

        def check(e):
            return (
                verifier.serialize(dict(e["source_provenance"], quote=e["quote"])).get("verified")
                is True
            )

        case = dict(id="engineering-art11-not-a-benchmark-case", claim=saved["input_text"])
        row = normalize(case, saved, load_snapshot(ROOT / "data"), check)
        assert row["status"] == ("failed" if tamper else "completed")
        assert row["quote_checks"] == ([False, True] if tamper else [True, True])
        assert row["provider_usage"]["input_tokens"] == 3569
        assert row["provider_usage"]["output_tokens"] == 596
        assert row["provider_usage"]["reasoning_tokens"] == 333
        assert row["tool_checks"] == [True] * 6
        report = summarize([case], [row], input_usd_per_million=2, output_usd_per_million=10)
        assert report["accuracy"] is None
        assert report["estimated_cost_usd"] == pytest.approx(0.013098)
        assert "REJECTED-UNVERIFIED-TEXT" not in str(row)

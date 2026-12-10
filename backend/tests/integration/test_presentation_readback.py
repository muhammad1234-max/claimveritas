"""Read the original hosted milestone only; no model calls or application writes."""

from copy import deepcopy
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api.presentation import RUN_ID, load_presentation
from app.api.service import DemoService
from app.main import create_app
from app.verification.service import QuoteVerifier
from tests.integration.test_retrieval_database import repository

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]


def require_saved(repo):
    if not repo.connection.execute(
        text("SELECT EXISTS(SELECT 1 FROM runs WHERE id=:id)"), {"id": RUN_ID}
    ).scalar_one():
        pytest.skip("Original accepted hosted record absent; never fabricate a substitute")


def test_authentic_historical_endpoint_and_no_execution_methods(monkeypatch):
    with repository() as repo:
        require_saved(repo)
        service = SimpleNamespace(engine=repo.connection.engine)

        def no_dispatch(*args, **kwargs):
            pytest.fail("Historical read must never execute a workflow")

        monkeypatch.setattr("app.api.workflow_service.WorkflowService._execute", no_dispatch)
        with TestClient(create_app(lambda: service)) as client:
            response = client.get("/api/v1/presentation/art11")
            assert response.status_code == 200, response.text
            record = response.json()
            assert record["kind"] == "historical_live_read_only"
            assert record["run"]["run_id"] == str(RUN_ID)
            assert record["run"]["assessment_mode"] == "hosted"
            assert "mock_scenario" not in record["run"]
            assert record["input_tokens"] == 3569 and record["output_tokens"] == 596
            assert record["reasoning_tokens"] == 333 and record["total_tokens"] == 4165
            assert record["standard_estimated_micro_usd"] == 13098
            assert len(record["stages"]) == 3
            assert all(stage["http_status"] == 200 for stage in record["stages"])
            assert len(record["run"]["atomic_results"][0]["evidence"]) == 2
            assert any(
                len([s for s in h["path"] if s["kind"] == "reference"]) == 2
                for h in record["retrieval"]
            )
            for method in (client.post, client.put, client.delete):
                assert method("/api/v1/presentation/art11").status_code == 405
            assert client.get("/api/v1/presentation/unknown").status_code == 404


@pytest.mark.parametrize("fault", ["mode", "claim", "usage", "path"])
def test_bad_historical_metadata_fails_closed(monkeypatch, fault):
    with repository() as repo:
        require_saved(repo)
        original = DemoService.get

        def altered(self, run_id):
            record = deepcopy(original(self, run_id))
            if fault == "mode":
                record.assessment_mode = "mock"
            elif fault == "claim":
                record.input_text = "UNVERIFIED ALTERNATIVE INPUT"
            elif fault == "usage":
                record.atomic_results[0].workflow_metadata["provider_audit"]["calls"][0][
                    "usage"
                ] = None
            else:
                hits = record.atomic_results[0].workflow_metadata["attempts"][0]["references"][
                    "results"
                ]
                next(s for h in hits for s in h["path"] if s["kind"] == "reference")[
                    "reference_id"
                ] = "unreviewed"
            return record

        monkeypatch.setattr(DemoService, "get", altered)
        with pytest.raises(HTTPException) as error:
            load_presentation(repo.connection.engine)
        assert error.value.status_code == 503


def test_g4_rejection_prevents_historical_quotation_output(monkeypatch):
    with repository() as repo:
        require_saved(repo)
        monkeypatch.setattr(QuoteVerifier, "serialize", lambda *a, **k: {"verified": False})
        with TestClient(
            create_app(lambda: SimpleNamespace(engine=repo.connection.engine))
        ) as client:
            response = client.get("/api/v1/presentation/art11")
            assert response.status_code == 503
            assert "quote" not in response.text

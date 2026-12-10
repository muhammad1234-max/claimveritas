"""FastAPI -> isolated LangGraph -> fake HTTPS -> real G3/G4 -> PostgreSQL, offline only."""

import copy
import json
from contextlib import contextmanager
from functools import partial

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.api.workflow_service import WorkflowService
from app.main import create_app
from app.workflow.groq_preparation import FUTURE_CLAIM, PreparedGroqModel, workflow_limits
from app.workflow.offline import corpus_dependencies
from tests.g2_support import ROOT
from tests.groq_https_support import HTTPSScenario
from tests.integration.test_retrieval_database import repository

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


@contextmanager
def prepared_dependencies(root, url, scenario="supported", fail_operation=None):
    with corpus_dependencies(root, url) as tools:
        yield PreparedGroqModel(HTTPSScenario(scenario, fail_operation=fail_operation)), tools


@pytest.fixture
def service():
    with repository() as repo:
        url = repo.connection.engine.url.render_as_string(hide_password=False)
        yield WorkflowService(
            repo.connection.engine,
            factory=partial(prepared_dependencies, ROOT, url),
            limits=workflow_limits(),
        )


def test_future_claim_https_pipeline_persists_and_reloads(service):
    with TestClient(create_app(lambda: service)) as client:
        response = client.post("/api/v1/verify", json={"text": FUTURE_CLAIM})
        assert response.status_code == 200
        run = response.json()
        assert run["status"] == "completed", run["errors"]
        assert run["assessment_mode"] == "mock"
        result = run["atomic_results"][0]
        assert result["machine_verdict"] == "SUPPORTED", result
        audit = result["workflow_metadata"]["provider_audit"]
        assert (
            audit["reasoning_effort"] == "low" and audit["execution_mode"] == "offline_fake_https"
        )
        assert [r["operation"] for r in audit["provider_calls"]] == [
            "Decomposition",
            "Selection",
            "Assessment",
        ]
        assert max(r["input_reserved"] for r in audit["provider_calls"]) <= 28672
        attempts = result["workflow_metadata"]["attempts"]
        references = attempts[0]["references"]
        assert references["trusted_occurrences"] == 12
        assert references["excluded_unreviewed_occurrences"] == 112
        assert references["excluded_unresolved_diagnostics"] == 57
        assert result["evidence"]
        for evidence in result["evidence"]:
            with service.engine.connect() as conn:
                raw = conn.execute(
                    text("SELECT raw_text FROM sections WHERE id=:id"),
                    {"id": evidence["canonical_section_id"]},
                ).scalar_one()
            assert evidence["quote"] == raw[evidence["start"] : evidence["end"]]
            assert evidence["verified"] and evidence["retrieval_method"] != "fixture"
        assert client.get(f"/api/v1/runs/{run['run_id']}").json() == run
        assert client.get(f"/api/v1/runs/{run['run_id']}/evidence").status_code == 200


def test_fake_provider_error_is_persisted_without_raw_error(service):
    service.factory = partial(
        prepared_dependencies,
        ROOT,
        service.engine.url.render_as_string(hide_password=False),
        "supported",
        "Assessment",
    )
    run = service.submit(FUTURE_CLAIM)
    assert run.atomic_results[0].machine_verdict.value == "NEEDS_REVIEW"
    audit = run.atomic_results[0].workflow_metadata["provider_audit"]
    assert len(audit["provider_calls"]) == 3
    assert audit["provider_calls"][-1]["provider_diagnostics"]["code"] == "json_validate_failed"
    assert "fixture-secret" not in run.model_dump_json()
    assert service.get(run.run_id) == run


def test_audit_tampering_is_rejected_at_read_boundary(service, monkeypatch):
    run = service.submit(FUTURE_CLAIM)
    result = run.atomic_results[0]
    bad = copy.deepcopy(result.workflow_metadata)
    bad["provider_audit"]["provider_calls"][0]["message"] = "private payload"
    with pytest.raises(DBAPIError):
        with service.engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE atomic_results SET workflow_metadata=CAST(:value AS jsonb) WHERE id=:id"
                ),
                {"id": result.result_id, "value": json.dumps(bad)},
            )
    assert service.get(run.run_id) == run
    import app.workflow.groq_preparation as preparation

    validate = preparation.validate_audit

    def corrupted_read(value):
        candidate = copy.deepcopy(value)
        candidate["provider_calls"][0]["message"] = "private payload"
        return validate(candidate)

    with monkeypatch.context() as patch:
        patch.setattr(preparation, "validate_audit", corrupted_read)
        with pytest.raises(HTTPException):
            service.get(run.run_id)
    assert service.get(run.run_id) == run


def test_bad_audit_at_output_cannot_persist_atomic_results(service):
    from app.workflow.runner import run_isolated

    def forged(statement, factory, *, limits):
        output = run_isolated(statement, factory, limits=limits)
        output["provider_audit"]["provider_calls"][0]["message"] = "private provider echo"
        return output

    service.executor = forged
    run = service.submit(FUTURE_CLAIM)
    assert run.status == "failed" and not run.atomic_results
    assert run.errors == ["workflow_or_output_failure"]
    assert "private provider echo" not in run.model_dump_json()

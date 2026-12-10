"""Actual G3/G4/graph/PG execution. Only hosted-model behavior is mocked."""

import copy
from contextlib import contextmanager
from functools import partial
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.api.provenance import present_retrieval
from app.api.schemas import VerifyRequest
from app.api.workflow_service import WorkflowService
from app.main import create_app
from app.workflow.graph import run_workflow
from app.workflow.mock import OfflineWorkflowModel
from app.workflow.offline import corpus_dependencies
from app.workflow.schemas import Limits, Selection
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]

QUERY = "technical documentation prepared before placing a system on the market"


def execute_inline(statement, factory, *, limits):
    with factory() as (model, tools):
        return run_workflow(statement, model, tools, limits=limits)


@pytest.fixture
def service():
    # Use real, verified public corpus. Tests append UUID run/review records only.
    with repository() as repo:
        yield WorkflowService(repo.connection.engine, executor=execute_inline)


@pytest.mark.parametrize(
    "scenario,verdict,retry",
    [
        ("supported", "SUPPORTED", 0),
        ("contradicted", "CONTRADICTED", 0),
        ("linked", "SUPPORTED", 0),
        ("review", "NEEDS_REVIEW", 0),
        ("insufficient", "INSUFFICIENT_EVIDENCE", 1),
        ("retry_success", "SUPPORTED", 1),
        ("retry_abstain", "INSUFFICIENT_EVIDENCE", 1),
    ],
)
def test_integrated_pipeline_and_paths(service, scenario, verdict, retry):
    with TestClient(create_app(lambda: service)) as client:
        response = client.post("/api/v1/verify", json={"text": QUERY, "mock_scenario": scenario})
        assert response.status_code == 200, response.text
        run = response.json()
        assert run["status"] == "completed", run["errors"]
        assert run["model_id"] == "offline-scripted-mock"
        result = run["atomic_results"][0]
        assert result["machine_verdict"] == verdict, result
        assert result["retry_count"] == retry
        attempts = result["workflow_metadata"]["attempts"]
        assert len(attempts) == retry + 1
        assert attempts[0]["references"]["trusted_occurrences"] == 12
        assert attempts[0]["references"]["excluded_unreviewed_occurrences"] == 112
        assert attempts[0]["references"]["excluded_unresolved_diagnostics"] == 57
        assert run["usage"]["model_calls"] >= 3
        for evidence in result["evidence"]:
            with service.engine.connect() as conn:
                raw = conn.execute(
                    text("SELECT raw_text FROM sections WHERE id=:id"),
                    {"id": evidence["canonical_section_id"]},
                ).scalar_one()
            assert evidence["quote"] == raw[evidence["start"] : evidence["end"]]
            assert evidence["retrieval_method"] != "fixture"
            assert sum(s["kind"] == "reference" for s in evidence["retrieval_path"]) <= 2
        if scenario == "linked":
            linked = [e for e in result["evidence"] if e["retrieval_path"]]
            assert linked and any(len(e["retrieval_path"]) > 2 for e in linked)
        assert client.get(f"/api/v1/runs/{run['run_id']}").json() == run


def test_two_claims_and_review_persistence(service, monkeypatch):
    monkeypatch.setenv("LOCAL_REVIEW_ENABLED", "true")
    text_input = QUERY + "\nA quality management system is required."
    body = VerifyRequest(text=text_input, mock_scenario="review", request_id=uuid4())
    first = service.submit_request(body)
    assert len(first.atomic_results) == 2
    for result in first.atomic_results:
        span = result.workflow_metadata["claim"]
        assert text_input[span["start"] : span["end"]] == result.atomic_claim
    # Retrying an identical request reuses its completed run.
    assert service.submit_request(body) == first
    with pytest.raises(HTTPException) as mismatch:
        service.submit_request(body.model_copy(update={"text": "different"}))
    assert mismatch.value.status_code == 409
    with TestClient(create_app(lambda: service)) as client:
        result = first.atomic_results[0]
        reply = client.post(
            f"/api/v1/results/{result.result_id}/reviews",
            json={"final_verdict": "SUPPORTED", "note": "G7 test review"},
        )
        assert reply.status_code == 200
        saved = client.get(f"/api/v1/runs/{first.run_id}").json()
        assert saved["atomic_results"][0]["machine_verdict"] == "NEEDS_REVIEW"
        assert saved["atomic_results"][0]["review_decision"]["final_verdict"] == "SUPPORTED"


class InvalidModel(OfflineWorkflowModel):
    def complete(self, *, prompt, response_schema):
        if response_schema is Selection:
            # The quote field is forbidden, even when it could look plausible.
            return response_schema.model_validate(
                {
                    "spans": [
                        {
                            "section_id": "invented",
                            "start": 0,
                            "end": 20,
                            "quote": "fabricated",
                        }
                    ]
                }
            )
        return super().complete(prompt=prompt, response_schema=response_schema)


@contextmanager
def malformed_dependencies(root, url):
    with corpus_dependencies(root, url) as tools:
        yield InvalidModel("supported"), tools


@contextmanager
def blocked_dependencies(root, url):
    import time

    class BlockedModel(OfflineWorkflowModel):
        def complete(self, **kwargs):
            time.sleep(60)
            return super().complete(**kwargs)

    with corpus_dependencies(root, url) as tools:
        yield BlockedModel("supported"), tools


def test_malformed_llm_cannot_produce_a_quote(service):
    service.factory = partial(
        malformed_dependencies, ROOT, service.engine.url.render_as_string(hide_password=False)
    )
    saved = service.submit_request(VerifyRequest(text=QUERY))
    assert saved.atomic_results[0].machine_verdict.value == "NEEDS_REVIEW"
    assert saved.atomic_results[0].evidence == []
    assert saved.atomic_results[0].workflow_metadata["errors"] == ["model_output_invalid"]


def test_forged_quote_at_output_boundary_rolls_back_results(service):
    good = service.submit_request(VerifyRequest(text=QUERY, mock_scenario="supported"))
    with service.engine.connect() as conn:
        proof = conn.execute(
            text("SELECT proof FROM evidence_spans WHERE result_id=:id AND ordinal=0"),
            {"id": good.atomic_results[0].result_id},
        ).scalar_one()

    def bad_executor(statement, factory, *, limits):
        output = execute_inline(statement, factory, limits=limits)
        output["atomic_results"][0]["evidence"][0]["citation"]["quote"] = "X" * len(proof["quote"])
        return output

    service.executor = bad_executor
    saved = service.submit_request(VerifyRequest(text=QUERY, mock_scenario="supported"))
    assert saved.status == "failed" and saved.atomic_results == []
    assert saved.errors == ["workflow_or_output_failure"]


def test_persisted_paths_reject_unreviewed_and_invalid_containment(service):
    run = service.submit_request(VerifyRequest(text=QUERY, mock_scenario="linked"))
    result = next(e for e in run.atomic_results[0].evidence if e.retrieval_path)
    with service.engine.connect() as conn:
        verifier = service.verifier(conn)
        from app.ingestion.snapshot import load_snapshot

        snapshot = load_snapshot(ROOT / "data")
        proof = conn.execute(
            text("SELECT proof FROM evidence_spans WHERE result_id=:id AND section_id=:sid"),
            {"id": run.atomic_results[0].result_id, "sid": result.canonical_section_id},
        ).scalar_one()
        metadata = copy.deepcopy(result.retrieval_metadata)
        reference = next(s for s in metadata["path"] if s["kind"] == "reference")
        reference["verified"] = False
        with pytest.raises(HTTPException):
            present_retrieval(verifier, snapshot, metadata, proof)
        metadata = copy.deepcopy(result.retrieval_metadata)
        metadata["path"][0]["to_section_id"] = result.canonical_section_id
        with pytest.raises(HTTPException):
            present_retrieval(verifier, snapshot, metadata, proof)


def test_timeout_is_persisted_as_failed_and_can_be_loaded(service):
    service.executor = __import__("app.workflow.runner", fromlist=["run_isolated"]).run_isolated
    service.factory = partial(
        blocked_dependencies, ROOT, service.engine.url.render_as_string(hide_password=False)
    )
    service.limits = Limits(timeout_seconds=10.0)
    run = service.submit_request(VerifyRequest(text=QUERY))
    assert run.status == "failed"
    assert run.errors == ["deadline"]
    assert not any(r.evidence for r in run.atomic_results)
    assert service.get(run.run_id).errors == ["deadline"]


def test_interrupted_run_and_terminal_immutability(service):
    rid = uuid4()
    with service.engine.begin() as conn:
        doc = service.verifier(conn).document
        conn.execute(
            text("""
          INSERT INTO runs(id,input_text,document_id,corpus_sha256,model_id,started_at,
                           completed_at,status,mock_scenario)
          VALUES (:id,'interrupted',:doc,:hash,'offline-scripted-mock',
                  now()-interval '10 minutes',NULL,'running','insufficient')
        """),
            dict(id=rid, doc=doc["id"], hash=doc["raw_sha256"]),
        )
    run = service.get(rid)
    assert run.status == "failed" and run.errors == ["interrupted_or_expired"]
    service._fail(rid, "different")
    assert service.get(rid).errors == ["interrupted_or_expired"]


def test_dependency_readiness_and_paid_provider_guard(service, monkeypatch):
    assert service.ready()["provider_calls"] == "disabled"
    monkeypatch.setenv("LIVE_LLM_ENABLED", "true")
    with TestClient(create_app(lambda: service)) as client:
        response = client.post("/api/v1/verify", json={"text": QUERY})
        assert response.status_code == 503 and "no API key" in response.json()["error"]["message"]


@pytest.mark.parametrize("dependency", ["load_snapshot", "validate_cache"])
def test_missing_source_or_model_has_safe_remedy(service, monkeypatch, dependency):
    import app.api.workflow_service as module

    def missing(*args, **kwargs):
        raise FileNotFoundError("PRIVATE-ERROR-DO-NOT-ECHO")

    monkeypatch.setattr(module, dependency, missing)
    with TestClient(create_app(lambda: service)) as client:
        response = client.get("/api/v1/ready")
        assert response.status_code == 503
        assert "PRIVATE" not in response.text
        expected = (
            "Pinned source unavailable" if dependency == "load_snapshot" else "Embedding cache"
        )
        assert expected in response.json()["error"]["message"]


def test_concurrent_duplicate_request_reuses_running_reservation(service):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    reserved, proceed = Event(), Event()
    calls = []

    def wait_executor(statement, factory, *, limits):
        calls.append(statement)
        reserved.set()
        assert proceed.wait(timeout=20)
        return execute_inline(statement, factory, limits=limits)

    service.executor = wait_executor
    body = VerifyRequest(text=QUERY, mock_scenario="supported", request_id=uuid4())
    with ThreadPoolExecutor(max_workers=1) as pool:
        future = pool.submit(service.submit_request, body)
        try:
            assert reserved.wait(timeout=20)
            interim = service.submit_request(body)
            assert interim.status == "running" and interim.atomic_results == []
        finally:
            proceed.set()
        terminal = future.result(timeout=30)
    assert terminal.status == "completed" and calls == [QUERY]
    assert terminal.run_id == interim.run_id

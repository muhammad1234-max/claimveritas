"""Real source validation and run/review transactions in an isolated local schema."""
# ruff: noqa: F811

from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.api.schemas import ReviewRequest, Verdict
from app.api.service import EXAMPLES, DemoService
from app.main import create_app
from tests.integration.test_corpus_database import corpus, populated  # noqa: F401

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]


def test_submission_read_evidence_review_and_append_only(populated, monkeypatch):
    engine, _ = populated
    service = DemoService(engine)
    monkeypatch.setenv("LOCAL_REVIEW_ENABLED", "true")
    claims = "\n".join([*EXAMPLES, "Unknown fixture topic."])
    with TestClient(create_app(lambda: service)) as client:
        response = client.post("/api/v1/verify", json={"text": claims})
        assert response.status_code == 200, response.text
        run = response.json()
        assert {r["machine_verdict"] for r in run["atomic_results"]} == {v.value for v in Verdict}
        assert len(run["atomic_results"]) == 4
        assert len(client.get(f"/api/v1/runs/{run['run_id']}/evidence").json()) == 3
        result = run["atomic_results"][0]
        path = f"/api/v1/results/{result['result_id']}/reviews"
        for verdict in ("NEEDS_REVIEW", "CONTRADICTED"):
            reply = client.post(path, json={"final_verdict": verdict, "note": "Human test review."})
            assert reply.status_code == 200
        saved = client.get(f"/api/v1/runs/{run['run_id']}").json()
        updated = saved["atomic_results"][0]
        assert updated["machine_verdict"] == result["machine_verdict"]
        assert len(updated["review_history"]) == 2
        assert updated["review_decision"]["final_verdict"] == "CONTRADICTED"
        with engine.connect() as conn:
            for evidence in updated["evidence"]:
                raw = conn.execute(
                    text("SELECT raw_text FROM sections WHERE id=:id"),
                    {"id": evidence["canonical_section_id"]},
                ).scalar_one()
                assert raw[evidence["start"] : evidence["end"]] == evidence["quote"]
        assert client.get(f"/api/v1/runs/{uuid4()}").status_code == 404
        assert client.post("/api/v1/verify", json={"text": "\n".join(["a"] * 6)}).status_code == 422
        assert (
            client.post(path, json={"final_verdict": "SUPPORTED", "note": "x" * 1001}).status_code
            == 422
        )
        assert (
            client.post(
                path,
                json={"final_verdict": "SUPPORTED", "note": ""},
                headers={"Origin": "https://evil.invalid"},
            ).status_code
            == 403
        )
        monkeypatch.setenv("LOCAL_REVIEW_ENABLED", "false")
        assert client.post(path, json={"final_verdict": "SUPPORTED", "note": ""}).status_code == 403
    # Independent service object and connection retain persisted results.
    assert DemoService(engine).get(run["run_id"]).atomic_results[0].review_decision is not None
    with pytest.raises(DBAPIError), engine.begin() as conn:
        conn.execute(text("UPDATE atomic_results SET machine_verdict='SUPPORTED'"))


def test_unknown_review_and_source_tampering_fail_closed(populated):
    engine, _ = populated
    service = DemoService(engine)
    with pytest.raises(HTTPException) as missing:
        service.review(uuid4(), ReviewRequest(final_verdict="SUPPORTED", note=""))
    assert missing.value.status_code == 404
    run = service.submit(next(iter(EXAMPLES)))
    with engine.connect() as conn:
        proof = conn.execute(
            text("SELECT proof FROM evidence_spans WHERE result_id=:id"),
            {"id": run.atomic_results[0].result_id},
        ).scalar_one()
    proof["quote"] = "invented"
    verifier = None
    with engine.connect() as conn:
        verifier = service.verifier(conn)
        assert verifier.serialize(proof)["verified"] is False

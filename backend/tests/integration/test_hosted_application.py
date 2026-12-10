"""Normal FastAPI -> real graph/G3/G4/PG -> fake Responses wire, no CLI profile."""

import json
import time
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.application import ApplicationService, HostedService
from app.core.openai_offline import FakeOpenAIHTTPS
from app.main import create_app
from tests.application_support import CLAIM, Responder, session
from tests.integration.test_retrieval_database import repository
from tests.integration.test_workflow_api import execute_inline

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


def finish(client, run_id):
    deadline = time.monotonic() + 330
    while time.monotonic() < deadline:
        response = client.get("/api/v1/runs/" + str(run_id))
        assert response.status_code == 200, response.text
        run = response.json()
        if run["status"] != "running":
            return run
        time.sleep(0.05)
    pytest.fail("Offline workflow exceeded test deadline")


@pytest.mark.parametrize(
    "scenario,atoms",
    [
        ("supported", 1),
        ("supported", 2),
        ("supported", 5),
        ("reformulation", 1),
        ("all_reformulation", 5),
        ("insufficient", 1),
        ("rate_limit", 1),
        ("missing_usage", 1),
        ("timeout", 1),
        ("invalid_output", 1),
        ("budget", 1),
    ],
)
def test_normal_application_path(scenario, atoms, monkeypatch):
    monkeypatch.setenv("LOCAL_REVIEW_ENABLED", "true")
    options = dict(max_run_micro_usd=1000) if scenario == "budget" else {}
    options.update(
        benchmark_cohort_id=str(uuid4()),
        case_failure_policy="continue_accounted_case_failures_v1",
        dataset_sha256="a" * 64,
        batch_manifest_sha256="b" * 64,
    )
    store = session(**options)
    responder = Responder("supported" if scenario == "all_reformulation" else scenario)
    assessments = {}

    def respond(body):
        status, envelope = responder(body)
        if scenario == "all_reformulation" and body["text"]["format"]["name"] == "Assessment":
            payload = json.loads(body["input"].rpartition("\n")[2])
            key = payload["claim"]
            assessments[key] = assessments.get(key, 0) + 1
            value = json.loads(envelope["output"][0]["content"][0]["text"])
            if assessments[key] == 1:
                value["conclusion"] = "insufficient"
                for judgment in value["judgments"]:
                    judgment["relation"] = "context"
            envelope["output"][0]["content"][0]["text"] = json.dumps(value)
        return status, envelope

    fake = FakeOpenAIHTTPS(respond, timeout_limit=45)
    statement = "\n".join(f"Part {i + 1}: {CLAIM}" for i in range(atoms))
    run_id = uuid4()
    with repository() as repo:
        hosted = HostedService(
            repo.connection.engine, store=store, fake=fake, executor=execute_inline
        )
        service = ApplicationService(repo.connection.engine, hosted=hosted)
        with TestClient(create_app(lambda: service)) as client:
            assert client.get("/api/v1/mode").json()["transport"] == "fake_https"
            body = dict(text=statement, request_id=str(run_id), inference_mode="openai")
            accepted = client.post("/api/v1/verify", json=body)
            assert accepted.status_code in (200, 202), accepted.text
            run = finish(client, run_id)
            receipt = client.get(f"/api/v1/runs/{run_id}/accounting")
            assert receipt.status_code == 200, receipt.text
            # Unmounted private journals have an explicit unavailable response.
            from pathlib import Path
            from tempfile import TemporaryDirectory

            import app.api.application as application_module

            original = service.injected_hosted
            with TemporaryDirectory() as empty:
                with monkeypatch.context() as patch:
                    patch.setattr(application_module, "ROOT", Path(empty))
                    service.injected_hosted = None
                    unavailable = client.get(f"/api/v1/runs/{run_id}/accounting")
                    assert unavailable.status_code == 503
                    assert unavailable.json()["error"]["message"] == (
                        "Accounting unavailable in this deployment."
                    )
                    service.injected_hosted = original
            assert receipt.json()["ledger"]["slots_consumed"] == len(fake.wires)
            assert len(run["atomic_results"]) == atoms
            assert run["assessment_mode"] == "mock" and run["model_id"].startswith(
                "offline-openai-"
            )
            if scenario in {"supported", "reformulation", "all_reformulation", "insufficient"}:
                assert run["status"] == "completed", run
                assert all(
                    a["machine_verdict"]
                    == ("INSUFFICIENT_EVIDENCE" if scenario == "insufficient" else "SUPPORTED")
                    for a in run["atomic_results"]
                ), run
                for atomic in run["atomic_results"]:
                    assert atomic["retry_count"] == int(
                        scenario in {"reformulation", "all_reformulation", "insufficient"}
                    )
                    refs = atomic["workflow_metadata"]["attempts"][0]["references"]
                    assert (
                        refs["trusted_occurrences"] == 12
                        and refs["excluded_unreviewed_occurrences"] == 112
                    )
                    assert refs["excluded_unresolved_diagnostics"] == 57
                    for e in atomic["evidence"]:
                        assert (
                            e["verified"]
                            and e["quote"]
                            == repo.sections[e["canonical_section_id"]]["raw_text"][
                                e["start"] : e["end"]
                            ]
                        )
                expected = (
                    1 + 2 * atoms
                    if scenario == "supported"
                    else 26
                    if scenario == "all_reformulation"
                    else 6
                )
                assert len(fake.wires) == expected
            else:
                assert all(a["machine_verdict"] == "NEEDS_REVIEW" for a in run["atomic_results"]), (
                    run
                )
                assert len(fake.wires) == (0 if scenario == "budget" else 2)
            assert "PRIVATE" not in json.dumps(run) + receipt.text
            before = len(fake.wires)
            assert client.post("/api/v1/verify", json=body).json() == run
            assert len(fake.wires) == before
            result_id = run["atomic_results"][0]["result_id"]
            review = client.post(
                f"/api/v1/results/{result_id}/reviews",
                json=dict(final_verdict="NEEDS_REVIEW", note="Offline integration review"),
            )
            assert review.status_code == 200, review.text
            assert client.get(f"/api/v1/runs/{run_id}").json()["atomic_results"][0][
                "review_history"
            ]

"""Actual corpus, G3/G4 and append-only review persistence; Groq HTTPS is always fake."""

from contextlib import contextmanager
from functools import partial

import pytest
from fastapi.testclient import TestClient

from app.api.workflow_service import WorkflowService
from app.core.groq_tokens import GroqTokenCounter
from app.core.groq_workflow_guard import (
    WorkflowJournal,
    consume_authorization,
    inspect_journal,
    prepare_allocation,
)
from app.ingestion.snapshot import load_snapshot
from app.main import create_app
from app.workflow.graph import run_workflow
from app.workflow.groq_optimization_preflight import optimized_plan, paired_probe
from app.workflow.groq_optimized import OptimizedGroqModel, optimized_limits
from app.workflow.groq_preparation import FUTURE_CLAIM
from app.workflow.offline import corpus_dependencies
from tests.g2_support import ROOT
from tests.groq_https_support import HTTPSScenario
from tests.integration.test_retrieval_database import repository
from tests.integration.test_workflow_database import actual_tools as _actual_tools
from tests.unit.test_groq_workflow_guard import Clock, quota

actual_tools = _actual_tools
pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


class VirtuallyScheduledModel(OptimizedGroqModel):
    def complete(self, **kwargs):
        if self.client.records:
            self.journal.clock.advance(65)  # No actual waiting; no network sender.
        return super().complete(**kwargs)


def prepared(root, directory):
    plan = optimized_plan(root, quota())  # Simulated headroom only; no account lookup.
    prepare_allocation(directory, plan)
    consume_authorization(directory, plan, scope="offline-test")
    return plan


def model_and_journal(root, directory, plan, scenario="supported"):
    counter = GroqTokenCounter(root / ".cache/groq/o200k_base.tiktoken")
    sections = {s["id"]: s for s in load_snapshot(root / "data")["sections"]}
    clock = Clock()
    journal = WorkflowJournal(
        directory, plan, scope="offline-test", token_counter=counter, clock=clock, monotonic=clock
    )
    return VirtuallyScheduledModel(
        HTTPSScenario(scenario), sections=sections, counter=counter, journal=journal
    ), journal


def test_paired_exact_citations_and_measured_token_budget():
    report = paired_probe(ROOT, quota())
    assert not report["ready_for_live"] and report["hosted_requests"] == 0
    assert report["same_verified_citations"]
    assert [r["operation"] for r in report["after"]] == ["Decomposition", "Selection", "Assessment"]
    assert (
        report["after"][1]["estimated_input_tokens"] < report["before"][1]["estimated_input_tokens"]
    )
    assert report["context_audit"]["source_characters_after"] == 18177
    assert report["context_audit"]["windows_after"] == 9
    assert (
        report["estimated_fixture_with_completion_caps"] > 8000
    )  # Must not batch into one minute.
    assert max(r["estimated_input_tokens"] + 1024 for r in report["after"]) < 7200


def test_three_serial_guarded_requests_real_corpus_and_trusted_paths(actual_tools, tmp_path):
    plan = prepared(ROOT, tmp_path)
    model, journal = model_and_journal(ROOT, tmp_path, plan)
    output = run_workflow(
        FUTURE_CLAIM, model, actual_tools, limits=optimized_limits(), clock=journal.clock
    )
    atomic = output["atomic_results"][0]
    assert output["status"] == "completed" and atomic["machine_verdict"] == "SUPPORTED"
    assert atomic["retry_count"] == 0 and journal.snapshot()["slots_consumed"] == 3
    records = journal.snapshot()["requests"]
    assert [r["reservation"]["reserved_at"] for r in records] == [1000.0, 1065.0, 1130.0]
    audit = model.audit()
    assert len(audit["token_estimates"]) == 3
    assert audit["context_audit"]["partial_section_ids"]  # Honest inherited context limits.
    references = atomic["attempts"][0]["references"]
    assert references["trusted_occurrences"] == 12
    assert references["excluded_unreviewed_occurrences"] == 112
    assert references["excluded_unresolved_diagnostics"] == 57
    for hit in references["results"]:
        assert all(
            s["reference_id"] in actual_tools.retrieval.repository.audited
            for s in hit["path"]
            if s["kind"] == "reference"
        )
    for evidence in atomic["evidence"]:
        assert actual_tools.serialize(evidence["citation"]) == evidence["citation"]


@contextmanager
def optimized_dependencies(root, url, directory, plan):
    model, _ = model_and_journal(root, directory, plan, "review")
    with corpus_dependencies(root, url) as tools:
        yield model, tools


def test_api_persistence_estimates_full_provenance_and_reviewer_history(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCAL_REVIEW_ENABLED", "true")
    plan = prepared(ROOT, tmp_path)
    with repository() as repo:
        service = WorkflowService(
            repo.connection.engine,
            factory=partial(
                optimized_dependencies,
                ROOT,
                repo.connection.engine.url.render_as_string(hide_password=False),
                tmp_path,
                plan,
            ),
            limits=optimized_limits(),
        )
        with TestClient(create_app(lambda: service)) as client:
            response = client.post("/api/v1/verify", json={"text": FUTURE_CLAIM})
            assert response.status_code == 200
            run = response.json()
            atomic = run["atomic_results"][0]
            assert run["assessment_mode"] == "mock" and atomic["machine_verdict"] == "NEEDS_REVIEW"
            audit = atomic["workflow_metadata"]["provider_audit"]
            assert (
                audit["context_policy"] == "lossless_contained_windows_v2"
                and len(audit["token_estimates"]) == 3
            )
            for verdict in ("SUPPORTED", "INSUFFICIENT_EVIDENCE"):
                review = client.post(
                    f"/api/v1/results/{atomic['result_id']}/reviews",
                    json={"final_verdict": verdict, "note": "Offline optimized profile review"},
                )
                assert review.status_code == 200
            saved = client.get(f"/api/v1/runs/{run['run_id']}").json()
            result = saved["atomic_results"][0]
            assert (
                result["machine_verdict"] == "NEEDS_REVIEW" and len(result["review_history"]) == 2
            )
            assert result["workflow_metadata"] == atomic["workflow_metadata"]
            assert result["evidence"] == atomic["evidence"]
    assert inspect_journal(tmp_path)["slots_consumed"] == 3

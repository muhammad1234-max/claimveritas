"""Isolated CLI pipeline, real corpus and PostgreSQL; every provider reply is fake."""

from concurrent.futures import ThreadPoolExecutor

import pytest

from app.core.groq_trial_admission import load_manifest
from app.workflow.groq_cli import prepare_offline, read_trial, run_trial
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


def test_entire_cli_path_paces_three_calls_and_reloads_original_verified_result(tmp_path):
    manifest = prepare_offline(ROOT, tmp_path)
    with repository() as repo:
        report = run_trial(ROOT, tmp_path, engine=repo.connection.engine)
        saved = report["result"]
        receipt = report["receipt"]
        assert saved["status"] == "completed" and saved["assessment_mode"] == "mock"
        assert saved["atomic_results"][0]["machine_verdict"] == "SUPPORTED"
        assert receipt["hosted_requests"] == 0 and receipt["actual_provider_usage"] is None
        assert receipt["journal"]["slots_consumed"] == 3
        requests = receipt["journal"]["requests"]
        assert [r["reservation"]["operation"] for r in requests] == [
            "Decomposition",
            "Selection",
            "Assessment",
        ]
        times = [r["reservation"]["reserved_at"] for r in requests]
        assert times[1] - times[0] >= 65 and times[2] - times[1] >= 65
        assert times[2] - times[0] < 240
        assert all(
            r["outcome"]["status_code"] == 200 and r["validation"]["passed"] for r in requests
        )
        assert [r["reservation"]["estimated_input_tokens"] for r in requests] == [828, 4953, 1343]
        assert all(r["outcome"]["latency_ms"] < 15000 for r in requests)
        assert receipt["synthetic_reported_usage"]["total_tokens"] == 420
        atomic = saved["atomic_results"][0]
        refs = atomic["workflow_metadata"]["attempts"][0]["references"]
        assert (
            refs["trusted_occurrences"] == 12
            and refs["excluded_unreviewed_occurrences"] == 112
            and refs["excluded_unresolved_diagnostics"] == 57
        )
        for evidence in atomic["evidence"]:
            raw = repo.sections[evidence["canonical_section_id"]]["raw_text"]
            assert evidence["quote"] == raw[evidence["start"] : evidence["end"]]
        assert read_trial(ROOT, tmp_path, engine=repo.connection.engine)["result"] == saved
        with pytest.raises(FileExistsError):
            run_trial(ROOT, tmp_path, engine=repo.connection.engine)
        assert load_manifest(tmp_path) == manifest


@pytest.mark.parametrize("scenario", ["rate_limit", "invalid_output", "missing_usage"])
def test_provider_failures_persist_review_with_no_later_dispatch(tmp_path, scenario):
    prepare_offline(ROOT, tmp_path, scenario=scenario)
    with repository() as repo:
        report = run_trial(ROOT, tmp_path, engine=repo.connection.engine)
        atomic = report["result"]["atomic_results"][0]
        assert atomic["machine_verdict"] == "NEEDS_REVIEW" and not atomic["evidence"]
        assert report["receipt"]["journal"]["slots_consumed"] == 2
        assert report["receipt"]["journal"]["stopped"]
        assert (
            read_trial(ROOT, tmp_path, engine=repo.connection.engine)["result"] == report["result"]
        )
        with pytest.raises(FileExistsError):
            run_trial(ROOT, tmp_path, engine=repo.connection.engine)


def test_request_or_worker_timeout_preserves_accounting_and_never_reissues(tmp_path):
    prepare_offline(ROOT, tmp_path, scenario="timeout")
    with repository() as repo:
        report = run_trial(ROOT, tmp_path, engine=repo.connection.engine, deadline_seconds=20)
        assert report["result"]["status"] == "failed"
        assert set(report["result"]["errors"]) & {"deadline", "model_timeout"}
        slots = report["receipt"]["journal"]["slots_consumed"]
        assert slots in (0, 1)  # A cold cache can consume the worker allowance before HTTP.
        assert report["receipt"]["journal"]["pending_or_unknown_usage"] is bool(slots)
        if slots:
            outcome = report["receipt"]["journal"]["requests"][-1]["outcome"]
            assert outcome is None or outcome["category"] == "timeout"
        again = read_trial(ROOT, tmp_path, engine=repo.connection.engine)
        assert again["result"] == report["result"] and not again["receipt"]["resumable"]
        with pytest.raises(FileExistsError):
            run_trial(ROOT, tmp_path, engine=repo.connection.engine)


def test_interruption_before_worker_creation_has_read_only_recovery(tmp_path, monkeypatch):
    import app.workflow.groq_cli as cli

    manifest = prepare_offline(ROOT, tmp_path)

    def interrupted(*args, **kwargs):
        raise KeyboardInterrupt()

    monkeypatch.setattr(cli, "trial_executor", interrupted)
    with repository() as repo:
        with pytest.raises(KeyboardInterrupt):
            run_trial(ROOT, tmp_path, engine=repo.connection.engine)
        with pytest.raises(FileExistsError):
            run_trial(ROOT, tmp_path, engine=repo.connection.engine)
        saved = read_trial(ROOT, tmp_path, engine=repo.connection.engine)
        assert (
            saved["result"]["status"] == "running"
            and saved["receipt"]["journal"]["slots_consumed"] == 0
        )
        assert saved["result"]["run_id"] == manifest["run_id"]


def test_concurrent_invocations_claim_exactly_one_worker(tmp_path):
    prepare_offline(ROOT, tmp_path)
    with repository() as repo:

        def invoke(_):
            try:
                return run_trial(ROOT, tmp_path, engine=repo.connection.engine)["receipt"][
                    "journal"
                ]["slots_consumed"]
            except FileExistsError:
                return -1

        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(invoke, range(2))) == [-1, 3]

"""Actual revised input, G3/G4/PG and fake HTTPS; no paid model or saved decomposition."""

import json

import pytest

import app.workflow.openai_workflow_trial as scoped
from app.core import openai_single_obligation_trial as single
from app.core.openai_offline import FakeOpenAIHTTPS
from app.workflow.groq_cli_model import VirtualClock
from app.workflow.mock import OfflineWorkflowModel
from app.workflow.openai_workflow_trial import execute, read
from tests.g2_support import ROOT
from tests.integration.test_openai_scoped_workflow import responder
from tests.integration.test_retrieval_database import repository
from tests.integration.test_workflow_api import execute_inline

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


def respond(scenario):
    original = responder(scenario)

    def reply(body):
        status, data = original(body)
        if body["text"]["format"]["name"] == "Decomposition":
            payload = json.loads(body["input"].rpartition("\n")[2])
            assert payload["input"] == single.CLAIM
            assert "Split into 1-5 atomic claims" in body["input"]
            assert "Copy this single claim" not in body["input"]
            value = json.loads(data["output"][0]["content"][0]["text"])
            if scenario == "multiple":
                cut = single.CLAIM.index("before that")
                left = single.CLAIM[:cut].rstrip()
                value["claims"] = [
                    dict(text=left, start=0, end=len(left)),
                    dict(text=single.CLAIM[cut:], start=cut, end=len(single.CLAIM)),
                ]
            elif scenario == "ambiguous":
                value["ambiguous"] = True
            elif scenario == "pydantic":
                value["claims"][0]["end"] = 0
            elif scenario == "offset":
                value["claims"][0]["end"] -= 1
            data["output"][0]["content"][0]["text"] = json.dumps(value)
        return status, data

    return reply


@pytest.mark.parametrize(
    "scenario",
    [
        "supported",
        "insufficient",
        "multiple",
        "ambiguous",
        "pydantic",
        "offset",
        "rate_limit",
        "missing_usage",
        "timeout",
        "budget",
        "bad_span",
    ],
)
def test_new_single_obligation_experiment(tmp_path, monkeypatch, scenario):
    directory = tmp_path / single.ALLOCATION
    single.prepare(ROOT, directory, mode="offline_fake")
    fake = FakeOpenAIHTTPS(respond(scenario), timeout_limit=45)
    monkeypatch.setattr(
        OfflineWorkflowModel,
        "complete",
        lambda *a, **k: pytest.fail("Internal mock workflow invoked"),
    )
    if scenario == "budget":
        monkeypatch.setattr(scoped, "cost", lambda *args: 200001)
    with repository() as repo:
        db = repo.connection.engine
        report = execute(
            ROOT, directory, engine=db, executor=execute_inline, fake=fake, clock=VirtualClock()
        )
        saved = report["result"]
        assert saved["input_text"] == single.CLAIM
        assert report["receipt"]["readback_verified"]
        assert not report["receipt"]["resumable"]
        assert read(ROOT, directory, engine=db)["result"] == saved
        atomic = saved["atomic_results"][0]
        metadata = atomic["workflow_metadata"]
        if scenario in {"supported", "insufficient"}:
            assert len(fake.wires) == 3 and saved["status"] == "completed"
            assert atomic["machine_verdict"] == (
                "SUPPORTED" if scenario == "supported" else "INSUFFICIENT_EVIDENCE"
            )
            audit = metadata["provider_audit"]
            assert all(c["status"] == "validated" for c in audit["calls"])
            attempt = metadata["attempts"][0]
            assert any("ART_11" in h["section_id"] for h in attempt["initial"])
            refs = attempt["references"]
            assert refs["trusted_occurrences"] == 12
            assert refs["excluded_unreviewed_occurrences"] == 112
            assert refs["excluded_unresolved_diagnostics"] == 57
            assert atomic["evidence"]
            for e in atomic["evidence"]:
                raw = repo.sections[e["canonical_section_id"]]["raw_text"]
                assert e["quote"] == raw[e["start"] : e["end"]]
                assert e["quote"] != single.CLAIM
            entries = report["receipt"]["ledger"]["requests"]
            for a, b in zip(entries, entries[1:], strict=False):
                assert b["reservation"]["reserved_at"] - a["outcome"]["response_received_at"] >= 65
        else:
            # Decomposition/admission aborts the run; later failures end in per-claim review.
            assert saved["status"] == (
                "failed"
                if scenario in {"multiple", "ambiguous", "pydantic", "offset", "budget"}
                else "completed"
            )
            assert not atomic["evidence"]
            assert atomic["machine_verdict"] == "NEEDS_REVIEW"
            assert len(fake.wires) == (
                0
                if scenario == "budget"
                else 1
                if scenario in {"multiple", "ambiguous", "pydantic", "offset"}
                else 2
            )
            categories = dict(
                multiple="trial_multiple_atomic_claims",
                ambiguous="trial_ambiguous_decomposition",
                pydantic="structured_pydantic_invalid",
                offset="decomposition_offsets_invalid",
            )
            if scenario in categories:
                assert metadata["errors"] == [categories[scenario]]
                diagnostic = metadata["provider_audit"]["calls"][0]["diagnostics"]
                assert diagnostic["failure_category"] == categories[scenario]
                if scenario == "multiple":
                    assert diagnostic["atomic_claim_count"] == 2
                    assert diagnostic["schema_accepted"] and diagnostic["pydantic_accepted"]
                    assert diagnostic["offsets_verified"]
            if scenario == "budget":
                assert not fake.wires
            if scenario in {"rate_limit", "missing_usage", "timeout"}:
                assert (directory / "stopped.json").exists()
                assert metadata["provider_audit"]["calls"][-1]["status"] == "failed"
        assert "private echo" not in json.dumps(saved)
        with pytest.raises(FileExistsError):
            execute(
                ROOT, directory, engine=db, executor=execute_inline, fake=fake, clock=VirtualClock()
            )
        assert len(fake.wires) <= 3
        if scenario == "supported":
            (ROOT / "artifacts/openai-single-obligation-offline-report.json").write_text(
                json.dumps(report, indent=2)
            )


def test_new_allocation_interruption_stays_nonresumable(tmp_path):
    directory = tmp_path / single.ALLOCATION
    single.prepare(ROOT, directory, mode="offline_fake")

    def interrupted(*a, **k):
        raise KeyboardInterrupt()

    with repository() as repo:
        with pytest.raises(KeyboardInterrupt):
            execute(ROOT, directory, engine=repo.connection.engine, executor=interrupted)
        assert read(ROOT, directory, engine=repo.connection.engine)["ledger"]["slots_consumed"] == 0
        with pytest.raises(FileExistsError):
            execute(ROOT, directory, engine=repo.connection.engine, executor=interrupted)


class SingleObligationResponder:
    def __call__(self, body):
        return respond("supported")(body)


def test_new_profile_spawned_worker_and_readback(tmp_path):
    directory = tmp_path / single.ALLOCATION
    single.prepare(ROOT, directory, mode="offline_fake")
    with repository() as repo:
        report = execute(
            ROOT,
            directory,
            engine=repo.connection.engine,
            fake=FakeOpenAIHTTPS(SingleObligationResponder(), timeout_limit=45),
            clock=VirtualClock(),
        )
        assert report["result"]["input_text"] == single.CLAIM
        assert report["result"]["status"] == "completed"
        assert report["receipt"]["ledger"]["slots_consumed"] == 3
        assert report["receipt"]["readback_verified"]
        assert read(ROOT, directory, engine=repo.connection.engine)["result"] == report["result"]
        (ROOT / "artifacts/openai-single-obligation-spawned-report.json").write_text(
            json.dumps(report, indent=2)
        )

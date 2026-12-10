"""Whole pipeline with actual corpus/PG, production HTTPS serialization and fake replies."""

import json

import pytest

import app.workflow.openai_workflow_trial as scoped
from app.core import openai_workflow_trial as admission
from app.core.openai_offline import FakeOpenAIHTTPS
from app.workflow.groq_cli_model import VirtualClock
from app.workflow.mock import OfflineWorkflowModel
from app.workflow.openai_workflow_trial import execute, read
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository
from tests.integration.test_workflow_api import execute_inline

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


def responder(scenario):
    def respond(body):
        name = body["text"]["format"]["name"]
        payload = json.loads(body["input"].rpartition("\n")[2])
        if name == "Decomposition":
            claim = payload["input"]
            value = {"claims": [{"text": claim, "start": 0, "end": len(claim)}], "ambiguous": False}
        elif name == "Selection":
            if scenario == "rate_limit":
                return 429, {"error": {"message": "private echo"}}
            if scenario == "missing_usage":
                return 200, {"status": "completed", "model": "gpt-6.1-sol"}
            if scenario == "timeout":
                raise TimeoutError("private echo")
            spans = []
            for window in payload["windows"]:
                a = window["text"].find("The technical documentation of a")
                if a >= 0:
                    spans = [
                        {
                            "section_id": window["section_id"],
                            "start": window["start"] + a,
                            "end": window["start"] + window["text"].index(".", a) + 1,
                        }
                    ]
                    break
            assert spans, "Article 11 claim must be present in actually offered source windows"
            if scenario == "bad_span":
                spans[0]["end"] += 100000
            value = {"spans": spans}
        else:
            relation = "context" if scenario == "insufficient" else "supports"
            value = {
                "conclusion": "insufficient" if scenario == "insufficient" else "supports",
                "confidence": "adequate",
                "judgments": [
                    {
                        "evidence_id": e["evidence_id"],
                        "relation": relation,
                        "explanation": "Offline test judgment, not real model accuracy.",
                    }
                    for e in payload["evidence"]
                ],
            }
        return 200, {
            "status": "completed",
            "model": "gpt-6.1-sol",
            "service_tier": "default",
            "usage": {
                "input_tokens": 100,
                "output_tokens": 40,
                "total_tokens": 140,
                "output_tokens_details": {"reasoning_tokens": 20},
            },
            "output": [
                {
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": json.dumps(value)}],
                }
            ],
        }

    return respond


@pytest.mark.parametrize(
    "scenario",
    ["supported", "insufficient", "rate_limit", "missing_usage", "timeout", "budget", "bad_span"],
)
def test_complete_scoped_pipeline(tmp_path, scenario, monkeypatch):
    directory = tmp_path / admission.ALLOCATION
    admission.prepare(ROOT, directory, mode="offline_fake")
    fake = FakeOpenAIHTTPS(responder(scenario), timeout_limit=45)
    if scenario == "supported":
        monkeypatch.setattr(
            OfflineWorkflowModel,
            "complete",
            lambda *a, **k: pytest.fail("Mock workflow client invoked"),
        )
    if scenario == "budget":
        original_cost = scoped.cost
        monkeypatch.setattr(
            scoped,
            "cost",
            lambda input_tokens, output_tokens: (
                200001 if input_tokens > 20000 else original_cost(input_tokens, output_tokens)
            ),
        )
    with repository() as repo:
        db = repo.connection.engine
        report = execute(
            ROOT, directory, engine=db, executor=execute_inline, fake=fake, clock=VirtualClock()
        )
        saved = report["result"]
        receipt = report["receipt"]
        assert receipt["readback_verified"] and not receipt["resumable"]
        assert "mock_scenario" not in saved
        atomic = saved["atomic_results"][0]
        if scenario in ("supported", "insufficient"):
            assert len(fake.wires) == 3 and saved["status"] == "completed"
            assert atomic["machine_verdict"] == (
                "SUPPORTED" if scenario == "supported" else "INSUFFICIENT_EVIDENCE"
            )
            assert atomic["workflow_metadata"]["provider_audit"]["execution_mode"] == "offline_fake"
            refs = atomic["workflow_metadata"]["attempts"][0]["references"]
            assert (
                refs["trusted_occurrences"] == 12 and refs["excluded_unreviewed_occurrences"] == 112
            )
            assert refs["excluded_unresolved_diagnostics"] == 57
            for evidence in atomic["evidence"]:
                raw = repo.sections[evidence["canonical_section_id"]]["raw_text"]
                assert evidence["quote"] == raw[evidence["start"] : evidence["end"]]
        else:
            assert len(fake.wires) == (1 if scenario == "budget" else 2)
            assert atomic["machine_verdict"] == "NEEDS_REVIEW" and not atomic["evidence"]
        assert read(ROOT, directory, engine=db)["result"] == saved
        with pytest.raises(FileExistsError):
            execute(
                ROOT, directory, engine=db, executor=execute_inline, fake=fake, clock=VirtualClock()
            )
        assert len(fake.wires) <= 3
        if scenario == "supported":
            (ROOT / "artifacts/openai-workflow-fixture-measurements.json").write_text(
                json.dumps(atomic["workflow_metadata"]["provider_audit"]["measurements"], indent=2)
            )


class FixtureResponder:
    def __call__(self, body):
        return responder("supported")(body)


def test_spawned_worker_uses_real_graph_and_persistence(tmp_path):
    directory = tmp_path / admission.ALLOCATION
    admission.prepare(ROOT, directory, mode="offline_fake")
    with repository() as repo:
        report = execute(
            ROOT,
            directory,
            engine=repo.connection.engine,
            fake=FakeOpenAIHTTPS(FixtureResponder(), timeout_limit=45),
            clock=VirtualClock(),
        )
        assert report["result"]["status"] == "completed"
        assert report["receipt"]["ledger"]["slots_consumed"] == 3
        assert report["receipt"]["readback_verified"]


def test_interruption_has_read_only_recovery_and_no_redispatch(tmp_path):
    directory = tmp_path / admission.ALLOCATION
    admission.prepare(ROOT, directory, mode="offline_fake")

    def interrupted(*a, **k):
        raise KeyboardInterrupt()

    with repository() as repo:
        db = repo.connection.engine
        with pytest.raises(KeyboardInterrupt):
            execute(ROOT, directory, engine=db, executor=interrupted)
        assert read(ROOT, directory, engine=db)["ledger"]["slots_consumed"] == 0
        with pytest.raises(FileExistsError):
            execute(ROOT, directory, engine=db, executor=interrupted)

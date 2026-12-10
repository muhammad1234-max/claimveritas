"""Real G5/G3/G4/PostgreSQL with serialized fake OpenAI Responses only."""

import json
from contextlib import contextmanager
from functools import partial

import pytest

from app.api.schemas import ReviewRequest, VerifyRequest
from app.core.groq_tokens import GroqTokenCounter
from app.core.openai_offline import MODEL, FakeOpenAIHTTPS
from app.ingestion.snapshot import load_snapshot
from app.workflow.groq_cli_model import OfflineScenario
from app.workflow.groq_optimized import optimized_limits
from app.workflow.groq_preparation import FUTURE_CLAIM
from app.workflow.mock import OfflineWorkflowModel
from app.workflow.offline import corpus_dependencies
from app.workflow.openai_offline import OpenAIOfflineModel, OpenAIOfflineService
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository
from tests.integration.test_workflow_api import execute_inline

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


@contextmanager
def factory(directory, database_url, scenario="supported"):
    fixture = OfflineScenario(scenario)
    fixture.model = OfflineWorkflowModel(scenario)

    def respond(body):
        # Translate only the existing deterministic fake fixture's envelope.
        groq = {
            "response_format": {"json_schema": {"name": body["text"]["format"]["name"]}},
            "messages": [{"content": body["input"]}],
            "model": "openai/gpt-oss-120b",
        }
        reply = fixture(json.dumps(groq).encode())
        data = json.loads(reply.body)
        return 200, {
            "model": MODEL,
            "status": "completed",
            "service_tier": "default",
            "output": [
                {
                    "type": "message",
                    "role": "assistant",
                    "content": [
                        {"type": "output_text", "text": data["choices"][0]["message"]["content"]}
                    ],
                }
            ],
            "usage": {"input_tokens": 100, "output_tokens": 40, "total_tokens": 140},
        }

    snapshot = load_snapshot(ROOT / "data")
    model = OpenAIOfflineModel(
        directory,
        transport=FakeOpenAIHTTPS(respond),
        sections={s["id"]: s for s in snapshot["sections"]},
        counter=GroqTokenCounter(ROOT / ".cache/groq/o200k_base.tiktoken"),
    )
    with corpus_dependencies(ROOT, database_url) as tools:
        yield model, tools


@pytest.mark.parametrize(
    "scenario,verdict",
    [
        ("supported", "SUPPORTED"),
        ("contradicted", "CONTRADICTED"),
        ("review", "NEEDS_REVIEW"),
        ("insufficient", "INSUFFICIENT_EVIDENCE"),
    ],
)
def test_real_workflow_and_persistence(tmp_path, scenario, verdict):
    with repository() as repo:
        db = repo.connection.engine
        service = OpenAIOfflineService(
            db,
            executor=execute_inline,
            factory=partial(factory, tmp_path),
            limits=optimized_limits(),
        )
        # WorkflowService supplies the local DB URL/scenario to its dependency factory.
        service.factory = partial(
            factory, tmp_path, db.url.render_as_string(hide_password=False), scenario
        )
        saved = service.submit_request(VerifyRequest(text=FUTURE_CLAIM))
        assert saved.status == "completed", saved.errors
        assert saved.atomic_results[0].machine_verdict == verdict
        audit = saved.atomic_results[0].workflow_metadata["provider_audit"]
        assert audit["provider"] == "openai" and 1 <= len(audit["calls"]) <= 3
        assert all(c["status"] == "validated" for c in audit["calls"])
        refs = saved.atomic_results[0].workflow_metadata["attempts"][0]["references"]
        assert refs["trusted_occurrences"] == 12
        assert refs["excluded_unreviewed_occurrences"] == 112
        for evidence in saved.atomic_results[0].evidence:
            raw = repo.sections[evidence.canonical_section_id]["raw_text"]
            assert raw[evidence.start : evidence.end] == evidence.quote
        assert service.get(saved.run_id) == saved
        if scenario == "review":
            result = saved.atomic_results[0]
            service.review(
                result.result_id,
                ReviewRequest(final_verdict="SUPPORTED", note="Offline test review"),
            )
            reloaded = service.get(saved.run_id).atomic_results[0]
            assert reloaded.machine_verdict == "NEEDS_REVIEW"
            assert reloaded.review_decision.final_verdict == "SUPPORTED"
            assert len(reloaded.review_history) == 1

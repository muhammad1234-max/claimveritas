"""Actual-corpus, paired-payload experiment with fake HTTPS only. No dispatch option."""

import hashlib
import json

from app.core.config import Settings
from app.core.groq_fake_https import FakeHTTPSReply
from app.core.groq_tokens import GroqTokenCounter
from app.core.groq_workflow_guard import TokenWorkflowPlan, quota_blockers
from app.ingestion.snapshot import load_snapshot
from app.workflow.graph import run_workflow
from app.workflow.groq_optimized import OptimizedGroqModel, optimized_limits
from app.workflow.groq_preparation import (
    CONTRACTS,
    FUTURE_CLAIM,
    MODEL,
    PreparedGroqModel,
    workflow_limits,
)
from app.workflow.groq_quota_preflight import project_plan
from app.workflow.mock import OfflineWorkflowModel
from app.workflow.offline import corpus_dependencies


def optimized_plan(root, quota):
    original = project_plan(root, quota)
    bindings = original["bindings"]
    for name in (
        "backend/app/core/groq_tokens.py",
        "backend/app/workflow/groq_optimized.py",
        "backend/app/workflow/groq_optimization_preflight.py",
        "backend/app/workflow/nodes.py",
        "backend/app/workflow/schemas.py",
        "data/groq_tokenizer.json",
        "backend/app/workflow/groq_guarded_runner.py",
        "backend/uv.lock",
    ):
        bindings[name] = hashlib.sha256((root / name).read_bytes()).hexdigest()
    return TokenWorkflowPlan(
        claim_sha256=original["claim_sha256"],
        source_sha256=original["source_sha256"],
        bindings=bindings,
        quota=quota,
    ).model_dump(mode="json")


def fake_reply(payload):
    return FakeHTTPSReply(
        200,
        json.dumps(
            {
                "object": "chat.completion",
                "model": MODEL,
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": json.dumps(payload)},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": 100, "completion_tokens": 40, "total_tokens": 140},
            }
        ).encode(),
    )


def paired_probe(root, quota):
    settings = Settings(_env_file=root / ".env")
    if settings.live_llm_enabled:
        raise ValueError("Main inference must remain disabled")
    plan = optimized_plan(root, quota)
    snapshot = load_snapshot(root / "data")
    sections = {s["id"]: s for s in snapshot["sections"]}
    counter = GroqTokenCounter(root / ".cache/groq/o200k_base.tiktoken")
    scripted = OfflineWorkflowModel("supported")
    fixtures, before = [], []

    def baseline_exchange(wire):
        body = json.loads(wire)
        name = body["response_format"]["json_schema"]["name"]
        payload = scripted.complete(
            prompt=body["messages"][0]["content"],
            response_schema=next(s for s in CONTRACTS if s.__name__ == name),
        )
        fixtures.append((name, payload.model_dump(mode="json")))
        before.append(dict(counter.measure(body), operation=name))
        return fake_reply(payload.model_dump(mode="json"))

    with corpus_dependencies(root, settings.database_url.get_secret_value()) as tools:
        baseline = run_workflow(
            FUTURE_CLAIM, PreparedGroqModel(baseline_exchange), tools, limits=workflow_limits()
        )
        responses = iter(fixtures)

        def optimized_exchange(wire):
            body = json.loads(wire)
            name, payload = next(responses)
            if name != body["response_format"]["json_schema"]["name"]:
                raise ValueError("Paired fixture routing changed")
            return fake_reply(payload)

        model = OptimizedGroqModel(optimized_exchange, sections=sections, counter=counter)
        optimized = run_workflow(FUTURE_CLAIM, model, tools, limits=optimized_limits())
        original_citations = [
            e["citation"] for r in baseline["atomic_results"] for e in r["evidence"]
        ]
        final_citations = [
            e["citation"] for r in optimized["atomic_results"] for e in r["evidence"]
        ]
        if (
            baseline["status"] != "completed"
            or optimized["status"] != "completed"
            or not original_citations
            or original_citations != final_citations
        ):
            raise ValueError("Paired citation/routing check failed")
        for citation in final_citations:
            if tools.serialize(citation) != citation:
                raise ValueError("G4 quotation check failed")
    return {
        "status": "blocked",
        "ready_for_live": False,
        "blockers": quota_blockers(plan)
        + [
            "hosted_admission_and_labels_pending",
            "scheduled_live_runner_not_enabled",
            "separate_execution_approval_required",
        ],
        "before": before,
        "after": model.measurements,
        "context_audit": model.audit()["context_audit"],
        "same_verified_citations": True,
        "scripted_verdict": "SUPPORTED",
        "max_requests": 3,
        "completion_cap_each": 1024,
        "max_estimated_tokens": 11776,
        "estimated_input_tokens_for_fixture": sum(
            r["estimated_input_tokens"] for r in model.measurements
        ),
        "estimated_fixture_with_completion_caps": sum(
            r["estimated_input_tokens"] + 1024 for r in model.measurements
        ),
        "quota_fraction": 0.9,
        "min_request_spacing_seconds": 65,
        "worker_deadline_seconds": 240,
        "hosted_requests": 0,
        "actual_provider_tokens": None,
        "authorization_consumed": False,
    }

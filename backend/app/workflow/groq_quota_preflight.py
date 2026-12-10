"""Read-only, fake-HTTPS context measurement. This module cannot dispatch live calls."""

import hashlib
import json
from pathlib import Path

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_fake_https import FakeHTTPSReply
from app.core.groq_workflow_guard import CONTRACTS, FreeQuota, digest, prepared_plan
from app.core.structured import strict_schema
from app.ingestion.snapshot import load_snapshot
from app.workflow.graph import run_workflow
from app.workflow.groq_preparation import FUTURE_CLAIM, MODEL, PreparedGroqModel, workflow_limits
from app.workflow.mock import OfflineWorkflowModel
from app.workflow.offline import corpus_dependencies


def project_plan(root: Path, quota: FreeQuota):
    settings = Settings(_env_file=root / ".env")
    if settings.live_llm_enabled:
        raise BudgetDenied("Main application live inference must remain disabled")
    snapshot = load_snapshot(root / "data")
    paths = (
        "backend/app/core/groq_workflow_guard.py",
        "backend/app/core/groq_http.py",
        "backend/app/workflow/groq_preparation.py",
        "backend/app/workflow/groq_quota_preflight.py",
        "data/embedding_model.json",
    )
    bindings = {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in paths}
    bindings["snapshot"] = snapshot["manifest_sha256"]
    bindings.update({f"schema/{n}": digest(strict_schema(s)) for n, s in CONTRACTS.items()})
    return prepared_plan(FUTURE_CLAIM, snapshot["manifest"]["raw_sha256"], bindings, quota)


def probe_context(root: Path):
    """Retain metadata only. Scripted usage is not an estimate of real-model tokens."""
    scripted = OfflineWorkflowModel("supported")

    def exchange(wire):
        body = json.loads(wire)
        name = body["response_format"]["json_schema"]["name"]
        response = scripted.complete(
            prompt=body["messages"][0]["content"], response_schema=CONTRACTS[name]
        )
        return FakeHTTPSReply(
            200,
            json.dumps(
                {
                    "id": "offline-preflight",
                    "object": "chat.completion",
                    "model": MODEL,
                    "choices": [
                        {
                            "index": 0,
                            "message": {"role": "assistant", "content": response.model_dump_json()},
                            "finish_reason": "stop",
                        }
                    ],
                    "usage": {"prompt_tokens": 100, "completion_tokens": 40, "total_tokens": 140},
                }
            ).encode(),
        )

    model = PreparedGroqModel(exchange)
    settings = Settings(_env_file=root / ".env")
    with corpus_dependencies(root, settings.database_url.get_secret_value()) as tools:
        result = run_workflow(FUTURE_CLAIM, model, tools, limits=workflow_limits())
    if result["status"] != "completed":
        raise BudgetDenied("Offline context probe failed")
    return [
        {"operation": r["operation"], "input_allocation_units": r["input_reserved"]}
        for r in model.client.records
    ]


def assess_preflight(plan, contexts):
    quota = FreeQuota.model_validate(plan["quota"])
    blockers = quota.blockers()
    for item in contexts:
        if item["input_allocation_units"] > plan["max_input_allocation_units"]:
            blockers.append(item["operation"] + "_context_exceeds_conservative_allowance")
    # Actual Groq token admission cannot be certified by this byte/framing measurement.
    blockers.append("matched_tokenizer_or_documented_server_admission_proof_missing")
    return {
        "status": "blocked",
        "ready_for_live": False,
        "blockers": blockers,
        "max_requests": plan["max_requests"],
        "per_request_input_allocation_units": plan["max_input_allocation_units"],
        "per_request_completion_tokens": plan["max_completion_tokens"],
        "total_allocation_units": plan["max_total_allocation_units"],
        "allocation_method": plan["allocation_method"],
        "expected_actual_tokens": None,
        "http_timeout_seconds": 15,
        "worker_deadline_seconds": 240,
        "contexts": contexts,
        "hosted_requests": 0,
        "authorization_consumed": False,
    }

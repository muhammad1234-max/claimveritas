"""Independent three-request workflow allocation. Preparation never grants dispatch."""

import hashlib
import time
from typing import Literal
from uuid import UUID, uuid4

from pydantic import Field

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.openai_diagnostic import encoded, read_record
from app.core.openai_offline import CAPS, MODEL, OpenAICall, cost
from app.workflow.groq_preparation import FUTURE_CLAIM
from app.workflow.schemas import StrictModel

ALLOCATION = "openai-art11-workflow-v2"
DIRECTORY = "artifacts/openai-workflow/" + ALLOCATION
LIMITS = dict(
    tpm=1000000, rpm=5000, tpd=1350000, ipm=50000, rpd=None, input_tpm=None, output_tpm=None
)


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


class Manifest(StrictModel):
    version: Literal[1] = 1
    allocation_id: Literal["openai-art11-workflow-v2"] = ALLOCATION
    run_id: str
    mode: Literal["hosted", "offline_fake"]
    provider: Literal["openai"] = "openai"
    model: Literal["gpt-6.1-sol"] = MODEL
    reasoning_effort: Literal["low"] = "low"
    endpoint: Literal["https://api.openai.com/v1/responses"] = "https://api.openai.com/v1/responses"
    strict: Literal[True] = True
    claim: str
    max_requests: Literal[3] = 3
    retries: Literal[0] = 0
    concurrency: Literal[1] = 1
    max_reformulations: Literal[0] = 0
    max_output_tokens: Literal[1024] = 1024
    input_caps: dict[str, int]
    max_micro_usd: Literal[200000] = 200000
    full_reservation_micro_usd: Literal[197120] = 197120
    http_seconds: Literal[45] = 45
    worker_seconds: Literal[360] = 360
    response_end_spacing_seconds: Literal[65] = 65
    quota_fraction: Literal[0.9] = 0.9
    configured_account_limits: dict
    configured_limits_source: Literal["owner_dashboard_report_2026_12_01"] = (
        "owner_dashboard_report_2026_12_01"
    )
    available_quota: Literal["not_observed_reconfirm_before_dispatch"] = (
        "not_observed_reconfirm_before_dispatch"
    )
    bindings: dict[str, str]


class AccountProof(StrictModel):
    observed_at: float = Field(ge=0, allow_inf_nan=False)
    remaining_credit_usd: float = Field(ge=0.20, allow_inf_nan=False)
    available_tokens_today: int = Field(ge=40392, strict=True)
    available_requests_today: int = Field(ge=4, strict=True)
    owner_confirmed_headroom: Literal[True]
    model_access_confirmed: Literal[True]
    standard_global_pricing_confirmed: Literal[True]
    no_other_intentional_account_requests: Literal[True]
    configured_account_limits: dict


class WorkflowAudit(StrictModel):
    provider: Literal["openai"] = "openai"
    model: Literal["gpt-6.1-sol"] = MODEL
    execution_mode: Literal["hosted", "offline_fake"]
    max_requests: Literal[3] = 3
    calls: list[OpenAICall] = Field(max_length=3)
    measurements: list[dict] = Field(max_length=3)
    context_audit: dict | None = None


def make_manifest(root, *, mode="hosted"):
    files = (
        "backend/app/core/openai_workflow_trial.py",
        "backend/app/core/openai_single_obligation_trial.py",
        "backend/app/workflow/openai_workflow_trial.py",
        "backend/app/core/openai_http.py",
        "backend/app/core/openai_offline.py",
        "backend/app/core/openai_preparation.py",
        "backend/app/core/openai_diagnostic.py",
        "backend/app/core/structured.py",
        "backend/app/core/config.py",
        "backend/app/core/model.py",
        "backend/app/core/model_diagnostics.py",
        "backend/app/workflow/decomposition.py",
        "backend/app/workflow/evidence_prompt.py",
        "backend/app/workflow/graph.py",
        "backend/app/workflow/nodes.py",
        "backend/app/workflow/schemas.py",
        "backend/app/workflow/runner.py",
        "backend/app/workflow/offline.py",
        "backend/app/api/workflow_service.py",
        "backend/app/api/service.py",
        "backend/app/api/provenance.py",
        "backend/app/core/groq_tokens.py",
        "scripts/openai_workflow_trial.py",
        "backend/uv.lock",
        "data/embedding_model.json",
        "data/source_manifest.json",
        "data/parsed/sections.json",
        "data/parsed/references.json",
        "data/parsed/diagnostics.json",
        "data/qa/source_review.json",
        "data/groq_tokenizer.json",
        "data/raw/oj-l-202401689-en.xhtml",
    )
    files += tuple(
        str(p.relative_to(root)).replace("\\", "/")
        for folder in ("retrieval", "verification")
        for p in sorted((root / "backend/app" / folder).glob("*.py"))
    )
    assert cost(sum(CAPS.values()), 3072) == 197120
    return Manifest(
        run_id=str(uuid4()),
        mode=mode,
        claim=FUTURE_CLAIM,
        input_caps=CAPS,
        configured_account_limits=LIMITS,
        bindings={f: hashlib.sha256((root / f).read_bytes()).hexdigest() for f in files},
    ).model_dump(mode="json")


def prepare(root, directory, *, mode="hosted"):
    if directory.name != ALLOCATION:
        raise BudgetDenied("Independent workflow allocation required")
    manifest = make_manifest(root, mode=mode)
    directory.mkdir(parents=True, exist_ok=False)
    _write_exclusive(directory / "manifest.json", manifest)
    _write_exclusive(
        directory / "authorization-required.json",
        {"manifest_sha256": digest(manifest), "permission_to_dispatch": False},
    )
    return manifest


def verify(root, directory):
    if directory.name == "openai-art11-single-obligation-v1":
        from app.core.openai_single_obligation_trial import verify as verify_single

        return verify_single(root, directory)
    manifest = Manifest.model_validate(read_record(directory / "manifest.json")).model_dump(
        mode="json"
    )
    if directory.name != ALLOCATION or str(UUID(manifest["run_id"])) != manifest["run_id"]:
        raise BudgetDenied("Allocation/UUID mismatch")
    rebuilt = make_manifest(root, mode=manifest["mode"])
    rebuilt["run_id"] = manifest["run_id"]
    if rebuilt != manifest or read_record(directory / "authorization-required.json") != {
        "manifest_sha256": digest(manifest),
        "permission_to_dispatch": False,
    }:
        raise BudgetDenied("Workflow request/code/source bindings changed")
    return manifest


def quota_blockers(proof):
    reasons = []
    q = proof.configured_account_limits
    if q != LIMITS:
        reasons.append("account_limits_differ_from_owner_report")
    if q.get("tpm", 0) * 0.9 < 25088 or q.get("rpm", 0) * 0.9 < 1:
        reasons.append("minute_limits_insufficient")
    if q.get("tpd", 0) * 0.9 < 36352:
        reasons.append("daily_token_limit_insufficient")
    if proof.available_tokens_today * 0.9 < 36352 or proof.available_requests_today * 0.9 < 3:
        reasons.append("available_daily_headroom_insufficient")
    if proof.available_tokens_today > q.get("tpd", 0):
        reasons.append("inconsistent_daily_headroom")
    return reasons


def readiness(root, manifest):
    settings = Settings(_env_file=root / ".env")
    blockers = [
        "separate_exact_manifest_approval_required",
        "fresh_credit_and_daily_headroom_required",
    ]
    if settings.live_llm_enabled:
        blockers.append("main_application_must_remain_offline")
    if (settings.llm_provider, settings.llm_model) != ("openai", MODEL):
        blockers.append("provider_model_mismatch")
    if not settings.openai_api_key.get_secret_value():
        blockers.append("local_OPENAI_API_KEY_missing")
    return blockers


def authorize(root, directory, *, manifest_sha256, account_proof):
    """Call ONLY after separate owner authorization. Never called by preparation CLI."""
    manifest = verify(root, directory)
    proof = AccountProof.model_validate(account_proof)
    if (
        manifest["mode"] != "hosted"
        or manifest_sha256 != digest(manifest)
        or not 0 <= time.time() - proof.observed_at <= 300
        or quota_blockers(proof)
        or len(readiness(root, manifest)) != 2
    ):
        raise BudgetDenied("Fresh owner proof or exact-manifest approval missing")
    if (directory / "authorization-consumed.json").exists():
        raise BudgetDenied("Allocation consumed")
    _write_exclusive(
        directory / "owner-approval.json",
        {
            "manifest_sha256": manifest_sha256,
            "scope": "one_openai_workflow",
            "account_proof": proof.model_dump(mode="json"),
        },
    )


def require_approval(root, directory, manifest, *, after_consumption=False):
    if manifest["mode"] == "offline_fake":
        return
    grant = read_record(directory / "owner-approval.json")
    proof = AccountProof.model_validate(grant["account_proof"])
    if grant != {
        "manifest_sha256": digest(manifest),
        "scope": "one_openai_workflow",
        "account_proof": proof.model_dump(mode="json"),
    } or quota_blockers(proof):
        raise BudgetDenied("Invalid workflow authorization")
    age = time.time() - proof.observed_at
    if not after_consumption and not 0 <= age <= 300:
        raise BudgetDenied("Fresh credit/headroom confirmation required")
    if len(readiness(root, manifest)) != 2:
        raise BudgetDenied("Main application/local configuration unsafe")
    if after_consumption:
        consumed = read_record(directory / "authorization-consumed.json")
        if (
            not 0 <= time.time() - consumed["at"] <= 360
            or not 0 <= consumed["at"] - proof.observed_at <= 300
            or consumed["manifest_sha256"] != digest(manifest)
        ):
            raise BudgetDenied("Workflow authorization deadline")


def consume(root, directory):
    manifest = verify(root, directory)
    require_approval(root, directory, manifest)
    _write_exclusive(
        directory / "authorization-consumed.json",
        {
            "manifest_sha256": digest(manifest),
            "at": time.time(),
            "mode": manifest["mode"],
            "max_micro_usd": 200000,
        },
    )
    return manifest


def ledger(directory):
    # Read-only recovery: a pending/invalid outcome never grants a new dispatch.
    requests = []
    for number in range(1, 4):
        reservation = directory / f"request-{number:02d}-reservation.json"
        if not reservation.exists():
            break
        outcome = directory / f"request-{number:02d}-outcome.json"
        requests.append(
            dict(
                reservation=read_record(reservation),
                outcome=read_record(outcome) if outcome.exists() else None,
            )
        )
    return dict(
        requests=requests,
        slots_consumed=len(requests),
        resumable=False,
        unknown_usage=any(r["outcome"] is None or r["outcome"]["usage"] is None for r in requests),
    )

"""CLI-only immutable trial identity and fresh, owner-supplied quota proof."""

import hashlib
import time
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

from pydantic import Field, model_validator

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.groq_workflow_guard import (
    FreeQuota,
    digest,
    quota_blockers,
    read_record,
    validate_plan,
)
from app.workflow.groq_optimization_preflight import optimized_plan
from app.workflow.groq_preparation import FUTURE_CLAIM
from app.workflow.schemas import StrictModel


class AccountProof(StrictModel):
    quota_policy: Literal["verified_headroom", "owner_low_activity_assumption"] = (
        "verified_headroom"
    )
    historical_requests_reported: int | None = Field(default=None, ge=0)
    historical_tokens_reported: int | None = Field(default=None, ge=0)
    source: Literal["owner_console", "offline_fixture"] = "owner_console"
    account_limits_confirmed: Literal[True] = True
    quota: FreeQuota = Field(default_factory=FreeQuota)
    headroom_checked_at: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    available_tokens_this_minute: int | None = Field(default=None, ge=0, le=8000)
    free_plan_no_paid_overage_confirmed: bool = False

    @model_validator(mode="after")
    def confirmed_caps(self):
        assumed = self.quota_policy == "owner_low_activity_assumption"
        if assumed != bool(
            self.quota.assumption_scope and self.quota.owner_acknowledged_unverified_headroom
        ):
            raise ValueError("Explicit owner assumption acknowledgement required")
        if assumed and (
            self.source != "owner_console"
            or self.headroom_checked_at is not None
            or self.quota.available_requests_today is not None
            or self.quota.available_tokens_today is not None
            or self.available_tokens_this_minute is not None
        ):
            raise ValueError("Assumed headroom must not be presented as observed balances")
        if (self.quota.rpm, self.quota.rpd, self.quota.tpm, self.quota.tpd) != (
            30,
            1000,
            8000,
            200000,
        ):
            raise ValueError("Account limits differ from the owner-confirmed profile")
        return self


class TrialManifest(StrictModel):
    version: Literal[1] = 1
    run_id: str
    mode: Literal["offline_fake_https", "hosted_https"]
    fixture: Literal[
        "supported",
        "review",
        "insufficient",
        "rate_limit",
        "invalid_output",
        "missing_usage",
        "timeout",
    ] = "supported"
    virtual_pacing: bool = False
    pacing_anchor: Literal["previous_response_end"] = "previous_response_end"
    plan: dict
    account: AccountProof

    @model_validator(mode="after")
    def identity(self):
        if str(UUID(self.run_id)) != self.run_id:
            raise ValueError("Canonical run UUID required")
        self.plan = validate_plan(self.plan)
        if self.plan["version"] != 2 or self.plan["quota"] != self.account.quota.model_dump(
            mode="json"
        ):
            raise ValueError("Plan/account mismatch")
        if self.mode == "hosted_https" and (
            self.virtual_pacing
            or self.fixture != "supported"
            or self.account.source != "owner_console"
        ):
            raise ValueError("Hosted execution cannot use virtual clocks or scripted scenarios")
        return self


def parse_manifest(value):
    try:
        return TrialManifest.model_validate(value).model_dump(mode="json")
    except (ValueError, TypeError):
        raise BudgetDenied("Invalid immutable trial manifest") from None


def make_manifest(root, account, *, mode, fixture="supported", virtual_pacing=False):
    plan = optimized_plan(root, account.quota)
    for name in (
        "backend/app/core/groq_trial_admission.py",
        "backend/app/workflow/groq_cli_model.py",
        "backend/app/workflow/groq_cli.py",
        "backend/app/api/service.py",
        "backend/app/api/workflow_service.py",
        "backend/app/workflow/graph.py",
        "backend/app/workflow/runner.py",
        "backend/app/workflow/groq_preparation.py",
        "scripts/groq_workflow_trial.py",
    ):
        plan["bindings"][name] = hashlib.sha256((root / name).read_bytes()).hexdigest()
    return TrialManifest(
        run_id=str(uuid4()),
        mode=mode,
        fixture=fixture,
        virtual_pacing=virtual_pacing,
        plan=plan,
        account=account,
    ).model_dump(mode="json")


def live_blockers(root, manifest, *, now=None):
    manifest = parse_manifest(manifest)
    now = time.time() if now is None else now
    proof = AccountProof.model_validate(manifest["account"])
    reasons = quota_blockers(manifest["plan"])
    assumed = proof.quota_policy == "owner_low_activity_assumption"
    if not assumed and (
        proof.headroom_checked_at is None or not 0 <= now - proof.headroom_checked_at <= 300
    ):
        reasons.append("fresh_headroom_proof_required")
    if not assumed and (
        proof.available_tokens_this_minute is None
        or proof.available_tokens_this_minute * 0.9 < 6656
    ):
        reasons.append("minute_headroom_unconfirmed_or_low")
    if not proof.free_plan_no_paid_overage_confirmed:
        reasons.append("free_plan_no_overage_unconfirmed")
    settings = Settings(_env_file=root / ".env")
    if settings.live_llm_enabled:
        reasons.append("main_application_must_remain_offline")
    if not settings.groq_api_key.get_secret_value():
        reasons.append("local_credential_unavailable")
    return reasons


def verify_bindings(root, manifest):
    manifest = parse_manifest(manifest)
    rebuilt = make_manifest(
        root,
        AccountProof.model_validate(manifest["account"]),
        mode=manifest["mode"],
        fixture=manifest["fixture"],
        virtual_pacing=manifest["virtual_pacing"],
    )
    if rebuilt["plan"] != manifest["plan"]:
        raise BudgetDenied("Code/source/schema/configuration bindings changed")
    if hashlib.sha256(FUTURE_CLAIM.encode()).hexdigest() != manifest["plan"]["claim_sha256"]:
        raise BudgetDenied("Trial claim binding changed")


def load_manifest(directory):
    return parse_manifest(read_record(Path(directory) / "manifest.json"))


def write_manifest(directory, manifest):
    manifest = parse_manifest(manifest)
    scope = manifest["plan"]["quota"]["assumption_scope"]
    if scope and Path(directory).name != scope:
        raise BudgetDenied("Assumption is limited to its named single-use allocation")
    _write_exclusive(Path(directory) / "manifest.json", manifest)
    from app.core.groq_workflow_guard import prepare_allocation

    prepare_allocation(Path(directory), manifest["plan"])


def approve_live_once(root, directory):
    """Only call after separate explicit execution approval; never invoked by preflight."""
    manifest = load_manifest(directory)
    verify_bindings(root, manifest)
    if manifest["mode"] != "hosted_https" or live_blockers(root, manifest):
        raise BudgetDenied("Live gate remains blocked")
    _write_exclusive(
        Path(directory) / "owner-approval.json",
        {"manifest_sha256": digest(manifest), "scope": "one_live_workflow"},
    )


def require_approval(root, directory, manifest):
    if manifest["mode"] == "hosted_https":
        verify_bindings(root, manifest)
        if live_blockers(root, manifest) or read_record(
            Path(directory) / "owner-approval.json"
        ) != {"manifest_sha256": digest(manifest), "scope": "one_live_workflow"}:
            raise BudgetDenied("Fresh quota proof and separate live approval required")

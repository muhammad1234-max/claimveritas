"""Scoped local workflow execution; the normal web application stays offline."""

import time
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from typing import Literal
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.api.schemas import RunResponse, VerifyRequest
from app.api.workflow_service import WorkflowService
from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.groq_tokens import GroqTokenCounter
from app.core.groq_trial_admission import (
    AccountProof,
    live_blockers,
    load_manifest,
    make_manifest,
    require_approval,
    verify_bindings,
    write_manifest,
)
from app.core.groq_workflow_guard import (
    FreeQuota,
    WorkflowJournal,
    consume_authorization,
    digest,
    inspect_journal,
)
from app.ingestion.snapshot import load_snapshot
from app.workflow.groq_cli_model import HOSTED_MODEL_ID, ScopedGroqModel, VirtualClock
from app.workflow.groq_optimized import optimized_limits
from app.workflow.groq_preparation import FUTURE_CLAIM, validate_audit
from app.workflow.offline import corpus_dependencies
from app.workflow.runner import run_isolated


class TrialRunResponse(RunResponse):
    assessment_mode: Literal["mock", "hosted"] = "mock"
    notice: str = "Local research trial. Not legal advice or compliance certification."


class TrialService(WorkflowService):
    response_model = TrialRunResponse

    def __init__(self, engine, *, mode, **kwargs):
        if mode not in {"offline_fake_https", "hosted_https"}:
            raise BudgetDenied("Unknown scoped trial mode")
        self.hosted = mode == "hosted_https"
        self.model_id = HOSTED_MODEL_ID if self.hosted else "offline-scripted-mock"
        self.assessment_mode = "hosted" if self.hosted else "mock"
        self.accepted_model_ids = {self.model_id}
        self.reasoning_prefix = (
            "Groq model assessment. Quote integrity does not prove entailment. "
            if self.hosted
            else "Offline mock assessment. "
        )
        super().__init__(engine, **kwargs)

    def validate_provider_audit(self, value):
        return validate_audit(value, allow_hosted=self.hosted)

    def _finish(self, run_id, original, output):
        if self.hosted and "provider_audit" not in output:
            raise BudgetDenied("Hosted output requires provider provenance")
        return super()._finish(run_id, original, output)


def local_engine(root):
    settings = Settings(_env_file=root / ".env")
    if settings.live_llm_enabled:
        raise BudgetDenied("Main application must stay offline")
    url = make_url(settings.database_url.get_secret_value())
    if url.host not in {"127.0.0.1", "localhost", "::1"}:
        raise BudgetDenied("Only local development PostgreSQL is admitted")
    return create_engine(
        url,
        hide_parameters=True,
        pool_timeout=5,
        connect_args={
            "connect_timeout": 5,
            "options": (
                "-c statement_timeout=5000 -c lock_timeout=2000 -c transaction_timeout=10000"
            ),
        },
    )


def prepare_offline(root, directory, *, scenario="supported", virtual_pacing=True):
    proof = AccountProof(
        source="offline_fixture",
        quota=FreeQuota(
            split_status="shared_only",
            available_requests_today=1000,
            available_tokens_today=200000,
            exclusive_quota_window_confirmed=True,
        ),
        headroom_checked_at=time.time(),
        available_tokens_this_minute=8000,
        free_plan_no_paid_overage_confirmed=True,
    )
    manifest = make_manifest(
        root, proof, mode="offline_fake_https", fixture=scenario, virtual_pacing=virtual_pacing
    )
    write_manifest(directory, manifest)
    return manifest


def prepare_live(root, directory, proof):
    manifest = make_manifest(root, proof, mode="hosted_https")
    blockers = live_blockers(root, manifest)
    if blockers:
        return {"status": "blocked", "blockers": blockers, "hosted_requests": 0}
    write_manifest(directory, manifest)
    return {
        "status": "prepared_not_authorized",
        "run_id": manifest["run_id"],
        "manifest_sha256": digest(manifest),
        "hosted_requests": 0,
    }


@contextmanager
def trial_dependencies(root, directory):
    manifest = load_manifest(directory)
    verify_bindings(root, manifest)
    require_approval(root, directory, manifest)
    counter = GroqTokenCounter(root / ".cache/groq/o200k_base.tiktoken")
    clock = VirtualClock() if manifest["virtual_pacing"] else None
    timing = {"clock": clock.wall, "monotonic": clock.monotonic} if clock else {}
    scope = (
        "offline-test" if manifest["mode"] == "offline_fake_https" else "owner-approved-live-once"
    )
    journal = WorkflowJournal(
        directory, manifest["plan"], scope=scope, token_counter=counter, **timing
    )
    snapshot = load_snapshot(root / "data")
    model = ScopedGroqModel(
        root=root,
        directory=directory,
        manifest=manifest,
        sections={s["id"]: s for s in snapshot["sections"]},
        counter=counter,
        journal=journal,
        sleep=clock.sleep if clock else time.sleep,
    )
    settings = Settings(_env_file=root / ".env")
    with corpus_dependencies(root, settings.database_url.get_secret_value()) as tools:
        yield model, tools


def trial_executor(statement, factory, *, limits):
    # Production parent hard cap includes cache initialization, tools and all pacing.
    return run_isolated(statement, factory, limits=limits)


def run_trial(root, directory, *, engine=None, deadline_seconds=240):
    directory = Path(directory)
    manifest = load_manifest(directory)
    if not 0 < deadline_seconds <= 240 or (
        manifest["mode"] == "hosted_https" and deadline_seconds != 240
    ):
        raise BudgetDenied("Worker deadline must retain the verified ceiling")
    verify_bindings(root, manifest)
    require_approval(root, directory, manifest)
    scope = (
        "offline-test" if manifest["mode"] == "offline_fake_https" else "owner-approved-live-once"
    )
    # Before DB/run reservation and worker creation. Any interrupted attempt consumes invocation.
    _write_exclusive(
        directory / "invocation-claimed.json",
        {
            "manifest_sha256": digest(manifest),
            "run_id": manifest["run_id"],
            "claimed_at": time.time(),
        },
    )
    consume_authorization(directory, manifest["plan"], scope=scope)
    owns_engine = engine is None
    db = local_engine(root) if owns_engine else engine
    try:
        with db.connect() as connection:
            if connection.execute(
                text("SELECT EXISTS(SELECT 1 FROM runs WHERE id=:id)"),
                {"id": UUID(manifest["run_id"])},
            ).scalar_one():
                raise BudgetDenied("Run UUID already exists; use read-only recovery")
        service = TrialService(
            db,
            mode=manifest["mode"],
            executor=trial_executor,
            factory=partial(trial_dependencies, root, directory),
            limits=optimized_limits().model_copy(update={"timeout_seconds": deadline_seconds}),
        )
        saved = service.submit_request(
            VerifyRequest(text=FUTURE_CLAIM, request_id=UUID(manifest["run_id"]))
        )
        receipt = accounting(directory, manifest)
        receipt.update(run_id=manifest["run_id"], status=saved.status)
        _write_exclusive(directory / "result.json", receipt)
        return {"receipt": receipt, "result": saved.model_dump(mode="json")}
    finally:
        if owns_engine:
            db.dispose()


def accounting(directory, manifest):
    journal = inspect_journal(directory)
    known = [
        r["outcome"]["usage"] for r in journal["requests"] if r["outcome"] and r["outcome"]["usage"]
    ]
    usage = {
        k: sum(u[k] for u in known) for k in ("prompt_tokens", "completion_tokens", "total_tokens")
    }
    responses = sum(
        1 for r in journal["requests"] if r["outcome"] and r["outcome"]["status_code"] is not None
    )
    return {
        "execution_mode": manifest["mode"],
        "journal": journal,
        "actual_provider_usage": usage
        if manifest["mode"] == "hosted_https" and known and not journal["pending_or_unknown_usage"]
        else None,
        "synthetic_reported_usage": usage if manifest["mode"] == "offline_fake_https" else None,
        "hosted_requests": (
            journal["slots_consumed"] if responses == journal["slots_consumed"] else None
        )
        if manifest["mode"] == "hosted_https"
        else 0,
        "possibly_dispatched_request_slots": journal["slots_consumed"],
        "known_http_responses": responses,
        "estimates_are_not_actual_usage": True,
        "resumable": False,
    }


def read_trial(root, directory, *, engine=None):
    manifest = load_manifest(directory)
    owns_engine = engine is None
    db = local_engine(root) if owns_engine else engine
    try:
        # GET/recovery only: never invokes a model factory or recycles an authorization.
        service = TrialService(db, mode=manifest["mode"], limits=optimized_limits())
        try:
            saved = service.get(UUID(manifest["run_id"]))
        except HTTPException as exc:
            if exc.status_code != 404:
                raise
            saved = None
        return {
            "receipt": accounting(Path(directory), manifest),
            "result": saved.model_dump(mode="json") if saved else None,
        }
    finally:
        if owns_engine:
            db.dispose()

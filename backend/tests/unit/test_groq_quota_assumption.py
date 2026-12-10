"""Explicit one-experiment assumption; no invented remaining balances or live requests."""

import pytest

from app.core.groq_tokens import GroqTokenCounter
from app.core.groq_trial_admission import AccountProof, live_blockers, make_manifest, write_manifest
from app.core.groq_workflow_guard import (
    FreeQuota,
    WorkflowJournal,
    consume_authorization,
    quota_blockers,
)
from app.workflow.schemas import Assessment, Decomposition, Selection
from tests.g2_support import ROOT
from tests.groq_support import reply
from tests.unit.test_groq_workflow_guard import OPTIONS, Clock, body

ID = "art11-low-activity-once-v1"


def assumption(**changes):
    values = dict(
        quota_policy="owner_low_activity_assumption",
        free_plan_no_paid_overage_confirmed=True,
        historical_requests_reported=3,
        historical_tokens_reported=3025,
        quota=FreeQuota(
            split_status="shared_only",
            exclusive_quota_window_confirmed=True,
            assumption_scope=ID,
            owner_acknowledged_unverified_headroom=True,
        ),
    )
    values.update(changes)
    return AccountProof(**values)


def test_unavailable_observations_remain_null_and_assumption_is_explicit(monkeypatch):
    from app.core.config import Settings

    # Admission is tested offline; never require a developer's ignored API key.
    monkeypatch.setattr(
        "app.core.groq_trial_admission.Settings",
        lambda **kwargs: Settings(_env_file=None, groq_api_key="fixture-private-key"),
    )
    manifest = make_manifest(ROOT, assumption(), mode="hosted_https")
    assert live_blockers(ROOT, manifest) == []
    assert quota_blockers(manifest["plan"]) == []
    assert manifest["account"]["headroom_checked_at"] is None
    assert manifest["plan"]["quota"]["available_tokens_today"] is None
    assert manifest["plan"]["max_total_estimated_tokens"] == 11776


@pytest.mark.parametrize(
    "change",
    [
        {"headroom_checked_at": 1.0},
        {"available_tokens_this_minute": 8000},
        {"quota": FreeQuota(split_status="shared_only")},
    ],
)
def test_assumption_cannot_be_unacknowledged_or_mislabeled_verified(change):
    with pytest.raises(ValueError):
        assumption(**change)


def test_unknown_split_and_nonexclusive_account_still_block():
    proof = assumption()
    proof.quota.split_status = "unknown"
    proof.quota.exclusive_quota_window_confirmed = False
    manifest = make_manifest(ROOT, proof, mode="hosted_https")
    assert {"separate_limits_unconfirmed", "organization_headroom_unconfirmed"} <= set(
        live_blockers(ROOT, manifest)
    )
    default = make_manifest(ROOT, AccountProof(), mode="hosted_https")
    assert "fresh_headroom_proof_required" in live_blockers(ROOT, default)


def test_preparation_is_named_exclusive_and_not_dispatch_authorization(tmp_path):
    manifest = make_manifest(ROOT, assumption(), mode="hosted_https")
    from app.core.budget import BudgetDenied

    with pytest.raises(BudgetDenied):
        write_manifest(tmp_path / "wrong", manifest)
    directory = tmp_path / ID
    write_manifest(directory, manifest)
    assert not (directory / "owner-approval.json").exists()
    with pytest.raises(FileExistsError):
        write_manifest(directory, manifest)


@pytest.mark.model
def test_null_balances_allow_bounded_fake_dispatch_without_reset(tmp_path):
    manifest = make_manifest(ROOT, assumption(), mode="hosted_https")
    directory = tmp_path / ID
    write_manifest(directory, manifest)
    consume_authorization(directory, manifest["plan"], scope="offline-test")
    counter = GroqTokenCounter(ROOT / ".cache/groq/o200k_base.tiktoken")
    clock = Clock()
    journal = WorkflowJournal(
        directory,
        manifest["plan"],
        scope="offline-test",
        token_counter=counter,
        clock=clock,
        monotonic=clock,
    )
    for schema in (Decomposition, Selection, Assessment):
        request = body(schema)
        if schema is Decomposition:
            import json

            from app.workflow.groq_preparation import FUTURE_CLAIM

            request["messages"][0]["content"] = json.dumps({"input": FUTURE_CLAIM})
        journal.exchange(lambda *a, **k: reply({}), request, **OPTIONS)
        journal.validate_last(True)
        clock.advance(65)
    assert journal.snapshot()["slots_consumed"] == 3
    from app.core.budget import BudgetDenied

    with pytest.raises(BudgetDenied):
        journal.exchange(lambda *a, **k: pytest.fail("Fourth dispatch"), body(), **OPTIONS)

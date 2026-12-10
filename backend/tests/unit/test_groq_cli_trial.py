"""Scoped admission, timing and hosted-wire branches without real credentials/network."""

import json
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq_tokens import GroqTokenCounter
from app.core.groq_trial_admission import (
    AccountProof,
    approve_live_once,
    live_blockers,
    make_manifest,
    require_approval,
    verify_bindings,
    write_manifest,
)
from app.core.groq_workflow_guard import WorkflowJournal, consume_authorization
from app.workflow.groq_cli import prepare_live, prepare_offline
from app.workflow.groq_cli_model import RequestPacer, ScopedGroqModel, VirtualClock, bounded_http
from app.workflow.groq_preparation import FUTURE_CLAIM, validate_audit
from app.workflow.schemas import Decomposition
from tests.g2_support import ROOT
from tests.groq_support import reply
from tests.unit.test_groq_http_trial import FakeConnection, FakeResponse
from tests.unit.test_groq_workflow_guard import body, journal, quota
from tests.workflow_support import decomposition


def proof(**overrides):
    return AccountProof(
        **dict(
            {
                "quota": quota(),
                "headroom_checked_at": time.time(),
                "available_tokens_this_minute": 8000,
                "free_plan_no_paid_overage_confirmed": True,
            },
            **overrides,
        )
    )


def test_confirmed_caps_do_not_imply_split_or_headroom_confirmation(tmp_path):
    manifest = make_manifest(ROOT, AccountProof(), mode="hosted_https")
    blockers = live_blockers(ROOT, manifest)
    assert "separate_limits_unconfirmed" in blockers
    assert "fresh_headroom_proof_required" in blockers
    assert "minute_headroom_unconfirmed_or_low" in blockers
    assert prepare_live(ROOT, tmp_path, AccountProof())["status"] == "blocked"
    assert not (tmp_path / "manifest.json").exists()


@pytest.mark.parametrize(
    "change,category",
    [
        ({"headroom_checked_at": -400}, "fresh_headroom_proof_required"),
        ({"headroom_checked_at": 60}, "fresh_headroom_proof_required"),
        ({"available_tokens_this_minute": 7000}, "minute_headroom_unconfirmed_or_low"),
        ({"free_plan_no_paid_overage_confirmed": False}, "free_plan_no_overage_unconfirmed"),
        ({"quota": quota(split_status="unknown")}, "separate_limits_unconfirmed"),
        (
            {"quota": quota(split_status="separate", input_tpm=6000, output_tpm=1024)},
            "input_minute_limit_too_low",
        ),
    ],
)
def test_live_gate_requires_each_account_proof(change, category, monkeypatch):
    # Timestamp parameters are offsets from a test-local clock, not collection
    # time: a slow suite must not turn the future-proof fixture into a fresh one.
    now = time.time()
    monkeypatch.setattr("app.core.groq_trial_admission.time.time", lambda: now)
    change = dict(change)
    if "headroom_checked_at" in change:
        change["headroom_checked_at"] += now
    manifest = make_manifest(ROOT, proof(**change), mode="hosted_https")
    assert category in live_blockers(ROOT, manifest)


def test_offline_proof_cannot_be_reused_for_hosted_mode(tmp_path):
    offline = prepare_offline(ROOT, tmp_path)
    with pytest.raises(ValueError):
        make_manifest(ROOT, AccountProof.model_validate(offline["account"]), mode="hosted_https")


def test_separate_owner_approval_is_exclusive_and_bound_to_manifest(tmp_path, monkeypatch):
    import app.core.groq_trial_admission as admission

    dummy = Settings(_env_file=None, groq_api_key="fixture-private-key")
    monkeypatch.setattr(admission, "Settings", lambda **k: dummy)
    manifest = make_manifest(ROOT, proof(), mode="hosted_https")
    write_manifest(tmp_path, manifest)
    with pytest.raises(FileNotFoundError):
        require_approval(ROOT, tmp_path, manifest)

    def approve(_):
        try:
            approve_live_once(ROOT, tmp_path)
            return True
        except FileExistsError:
            return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(approve, range(2))) == 1
    require_approval(ROOT, tmp_path, manifest)
    altered = dict(manifest, run_id="00000000-0000-0000-0000-000000000000")
    with pytest.raises(BudgetDenied):
        require_approval(ROOT, tmp_path, altered)


def test_bindings_drift_stops_before_dispatch(tmp_path, monkeypatch):
    import app.core.groq_trial_admission as admission

    manifest = prepare_offline(ROOT, tmp_path)
    original = admission.make_manifest

    def drift(*args, **kwargs):
        altered = original(*args, **kwargs)
        altered["plan"]["bindings"]["snapshot"] = "0" * 64
        return altered

    monkeypatch.setattr(admission, "make_manifest", drift)
    with pytest.raises(BudgetDenied):
        verify_bindings(ROOT, manifest)


def test_pacing_precedes_http_budget_and_respects_deadline(tmp_path):
    clock = VirtualClock()
    ledger = journal(tmp_path, clock=clock.monotonic)
    # Fixture journal's monotonic and wall clock share one test clock.
    pacer = RequestPacer(ledger, sleep=clock.sleep)
    pacer.before_request()
    pacer.last_dispatch = clock.monotonic()
    clock.sleep(4)
    pacer.before_request()
    assert clock.elapsed == 65 and pacer.waited == 61
    pacer.last_dispatch = clock.monotonic()
    clock.sleep(165)
    with pytest.raises(TimeoutError):
        pacer.before_request()
    assert ledger.snapshot()["slots_consumed"] == 0


def test_pending_or_failed_request_never_waits_or_dispatches_again(tmp_path):
    ledger = journal(tmp_path)
    ledger.reserve(body())
    pacer = RequestPacer(ledger, sleep=lambda s: pytest.fail("Pending request waited"))
    with pytest.raises(BudgetDenied):
        pacer.before_request()
    assert ledger.snapshot()["pending_or_unknown_usage"]


def test_output_tokens_have_a_full_clear_window_after_response_end(tmp_path):
    clock = VirtualClock()
    ledger = journal(tmp_path, clock=clock.monotonic)
    pacer = RequestPacer(ledger, sleep=clock.sleep)
    pacer.before_request()
    pacer.last_dispatch = 0
    clock.sleep(15)
    pacer.last_response = clock.monotonic()
    pacer.before_request()
    assert clock.elapsed == 80
    pacer.last_dispatch = clock.monotonic()
    clock.sleep(15)
    pacer.last_response = clock.monotonic()
    pacer.before_request()
    assert clock.elapsed == 160 and pacer.waited == 130
    clock.sleep(15)
    assert clock.elapsed == 175  # Three 15-second responses plus two full 65-second waits.


def test_request_deadline_bounds_a_blocked_sender_without_retry():
    from threading import Event

    release = Event()
    calls = []

    def blocked(body, **options):
        calls.append(1)
        release.wait(2)
        return reply({})

    try:
        started = time.monotonic()
        with pytest.raises(TimeoutError):
            bounded_http(blocked, {}, {}, seconds=0.05)
        assert time.monotonic() - started < 1
        assert calls == [1]
    finally:
        release.set()


def test_late_http_thread_cannot_start_a_post_after_bound_deadline():
    from pydantic import SecretStr

    from app.core.groq_http import GroqHTTPTransport
    from tests.unit.test_groq_workflow_guard import OPTIONS

    instant = [0.0]
    sender = GroqHTTPTransport(
        connection_factory=lambda *a, **k: pytest.fail("Late connection"), clock=lambda: instant[0]
    )
    sender.bind_deadline(0.01)
    instant[0] = 1.0
    with pytest.raises(TimeoutError):
        sender(body(), **dict(OPTIONS, api_key=SecretStr("fixture-private-key")))


@pytest.mark.model
def test_hosted_transport_branch_uses_only_dummy_key_and_fake_https(tmp_path, monkeypatch):
    import app.core.groq_trial_admission as admission
    import app.workflow.groq_cli_model as scoped
    from app.core.groq_http import GroqHTTPTransport

    dummy = Settings(_env_file=None, groq_api_key="fixture-private-key")
    monkeypatch.setattr(admission, "Settings", lambda **k: dummy)
    monkeypatch.setattr(scoped, "Settings", lambda **k: dummy)
    manifest = make_manifest(ROOT, proof(), mode="hosted_https")
    write_manifest(tmp_path, manifest)
    approve_live_once(ROOT, tmp_path)
    consume_authorization(tmp_path, manifest["plan"], scope="owner-approved-live-once")
    counter = GroqTokenCounter(ROOT / ".cache/groq/o200k_base.tiktoken")
    ledger = WorkflowJournal(
        tmp_path, manifest["plan"], scope="owner-approved-live-once", token_counter=counter
    )
    response = FakeResponse(raw=json.dumps(reply(decomposition(FUTURE_CLAIM)).data).encode())
    connection = FakeConnection(response)
    monkeypatch.setattr(
        scoped,
        "GroqHTTPTransport",
        lambda **k: GroqHTTPTransport(
            connection_factory=lambda *a, **k: connection, max_request_bytes=28160
        ),
    )
    model = ScopedGroqModel(
        root=ROOT,
        directory=tmp_path,
        manifest=manifest,
        sections={},
        counter=counter,
        journal=ledger,
    )
    result = model.complete(
        prompt=json.dumps({"input": FUTURE_CLAIM}), response_schema=Decomposition
    )
    assert result.claims[0].text == FUTURE_CLAIM
    audit = model.audit()
    assert audit["execution_mode"] == "hosted_https"
    assert len(connection.requests) == 1 and ledger.snapshot()["slots_consumed"] == 1
    assert model.result_identity()["assessment_mode"] == "hosted"
    with pytest.raises(ValueError):
        validate_audit(audit)  # Main mock-only audit reader cannot accept this mode.
    assert validate_audit(audit, allow_hosted=True) == audit
    assert "fixture-private-key" not in json.dumps(audit)

"""Durable session and strict production-wire tests; never permits a live transport."""

import json
from uuid import uuid4

import pytest

from app.core.budget import BudgetDenied
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.openai_session import ProjectLock, SessionStore
from app.workflow.schemas import Decomposition
from tests.application_support import CLAIM, admitted_client, session


def test_production_wire_and_actual_accounting():
    store = session()
    client = admitted_client(store)
    result = client.complete(
        prompt="Test\n" + json.dumps(dict(input=CLAIM)), response_schema=Decomposition
    )
    assert len(result.claims) == 1
    totals = store.accounting()
    assert totals["slots_consumed"] == 1
    assert totals["standard_estimated_micro_usd"] == 600
    assert totals["conservative_usage_micro_usd"] == 900
    assert totals["outstanding_micro_usd"] == 0
    assert client.calls[0].usage.reasoning_tokens == 20
    assert store.entries()[0]["payload_sha256"]
    with pytest.raises(FileExistsError):
        from app.workflow.openai_application import ApplicationClient

        ApplicationClient(store.root, store.session_id, client.run_id, CLAIM, fake=client.fake)


def test_unknown_usage_retains_full_reservation():
    store = session()
    client = admitted_client(store)
    store.reserve(client.run_id, "Decomposition", "a" * 64, 1700)
    assert store.accounting()["outstanding_micro_usd"] == 18740
    with pytest.raises(BudgetDenied):
        store.reserve(client.run_id, "Decomposition", "a" * 64, 1700)
    with pytest.raises(BudgetDenied):
        store.admit(uuid4(), CLAIM)


@pytest.mark.parametrize("override", [dict(max_run_micro_usd=1), dict(max_run_tokens=1)])
def test_budget_gate_precedes_fake_dispatch(override):
    store = session(**override)
    client = admitted_client(store)
    with pytest.raises(ValueError):
        client.complete(
            prompt="Test\n" + json.dumps(dict(input=CLAIM)), response_schema=Decomposition
        )
    assert client.fake.wires == []
    assert store.accounting()["slots_consumed"] == 0
    assert (store.directory / "stopped.json").exists()


def test_lock_and_unapproved_session_fail_closed():
    store = session()
    first = ProjectLock(store.root)
    try:
        with pytest.raises(BudgetDenied):
            ProjectLock(store.root)
    finally:
        first.close()
    _write_exclusive(store.directory / "stopped.json", dict(category="provider_timeout"))
    with pytest.raises(BudgetDenied):
        SessionStore(store.root, store.session_id).verify()


def test_provider_header_gate_and_rolling_rate_gate():
    store = session()
    client = admitted_client(store)
    _write_exclusive(store.directory / "requests/0000-rate-limits.json", {"remaining-tokens": 1})
    with pytest.raises(BudgetDenied, match="Provider-reported"):
        store.reserve(client.run_id, "Decomposition", "a" * 64, 1700)
    assert not client.fake.wires


def test_worker_guard_requires_matching_manifest():
    store = session()
    run_id = uuid4()
    store.admit(run_id, CLAIM)
    _write_exclusive(
        store.run_directory(run_id) / "worker-claimed.json", dict(manifest_sha256="0" * 64)
    )
    with pytest.raises(BudgetDenied, match="worker admission"):
        store.reserve(run_id, "Decomposition", "a" * 64, 1700)


def test_maximum_normal_input_can_reach_strict_decomposition():
    store = session()
    client = admitted_client(store)
    claim = "A" * 1500
    # Admission and offset contracts remain exact; this direct protocol test uses
    # a synthetic claim mapped to a fresh independently admitted fake run.
    other = session()
    run_id = uuid4()
    other.admit(run_id, claim)
    from app.workflow.openai_application import ApplicationClient

    client = ApplicationClient(other.root, other.session_id, run_id, claim, fake=client.fake)
    result = client.complete(
        prompt="Test\n" + json.dumps(dict(input=claim)), response_schema=Decomposition
    )
    assert result.claims[0].end == 1500

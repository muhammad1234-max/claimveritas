"""Durable workflow grants and conservative rate admission, without real HTTP or sleeps."""

import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

import pytest

from app.core.budget import BudgetDenied
from app.core.config import Settings
from app.core.groq import GroqReply, request_body
from app.core.groq_workflow_guard import (
    FreeQuota,
    WorkflowJournal,
    consume_authorization,
    inspect_journal,
    prepare_allocation,
    prepared_plan,
    read_record,
)
from app.workflow.graph import run_workflow
from app.workflow.groq_guarded_runner import run_guarded
from app.workflow.groq_preparation import PreparedGroqModel, workflow_limits
from app.workflow.groq_quota_preflight import assess_preflight
from app.workflow.schemas import Assessment, Decomposition, Reformulation, Selection
from tests.groq_https_support import HTTPSScenario
from tests.groq_support import reply
from tests.workflow_support import CLAIM, SyntheticTools, decomposition


class Clock:
    value = 1000.0

    def __call__(self):
        return self.value

    def advance(self, seconds):
        self.value += seconds


def quota(**overrides):
    return FreeQuota(
        **dict(
            {
                "split_status": "shared_only",
                "available_requests_today": 1000,
                "available_tokens_today": 200000,
                "exclusive_quota_window_confirmed": True,
            },
            **overrides,
        )
    )


def plan_for(q=None):
    return prepared_plan(CLAIM, "a" * 64, {"code": "b" * 64}, q or quota())


def journal(tmp_path, q=None, clock=None):
    plan = plan_for(q)
    prepare_allocation(tmp_path, plan)
    consume_authorization(tmp_path, plan, scope="offline-test")
    clock = clock or Clock()
    return WorkflowJournal(tmp_path, plan, scope="offline-test", clock=clock, monotonic=clock)


def body(schema=Decomposition, text=None):
    prompt = json.dumps({"input": CLAIM}) if schema is Decomposition else (text or "Test")
    return request_body(
        prompt,
        schema,
        Settings(_env_file=None, llm_provider="groq", llm_model="openai/gpt-oss-120b"),
        reasoning_effort="low",
    )


OPTIONS = dict(
    api_key=None, url="https://api.groq.com/openai/v1/chat/completions", timeout=15, retries=0
)


def test_unknown_or_separate_quota_limits_fail_closed(tmp_path):
    assert "separate_limits_unconfirmed" in FreeQuota().blockers()
    for q in (
        quota(split_status="unknown"),
        quota(available_tokens_today=None),
        quota(exclusive_quota_window_confirmed=False),
        quota(split_status="separate", input_tpm=6000, output_tpm=1024),
        quota(split_status="separate", input_tpm=6144, output_tpm=512),
    ):
        plan = plan_for(q)
        directory = tmp_path / str(len(list(tmp_path.iterdir())))
        prepare_allocation(directory, plan)
        with pytest.raises(BudgetDenied):
            consume_authorization(directory, plan, scope="offline-test")
        assert not (directory / "authorization-consumed.json").exists()


def test_authorization_and_worker_claim_are_exclusive_and_not_resumable(tmp_path):
    plan = plan_for()
    prepare_allocation(tmp_path, plan)

    def consume(_):
        try:
            consume_authorization(tmp_path, plan, scope="offline-test")
            return True
        except FileExistsError:
            return False

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(consume, range(8))) == 1
    clock = Clock()
    WorkflowJournal(tmp_path, plan, scope="offline-test", clock=clock, monotonic=clock)
    with pytest.raises(FileExistsError):
        WorkflowJournal(tmp_path, plan, scope="offline-test", clock=clock, monotonic=clock)
    changed = dict(plan, model="different")
    with pytest.raises(BudgetDenied):
        WorkflowJournal(tmp_path, changed, scope="offline-test")


def test_reservation_fsync_precedes_transport_and_preserves_actual_usage(tmp_path, monkeypatch):
    ledger = journal(tmp_path)
    events = []
    fsync = os.fsync

    def sync(fd):
        fsync(fd)
        events.append("fsync")

    monkeypatch.setattr(os, "fsync", sync)

    def transport(request, **options):
        saved = json.loads((tmp_path / "request-01-reservation.json").read_text())
        assert saved["input_units"] > 0 and saved["usage_status"] == "unknown_until_reported"
        assert events[0] == "fsync"
        events.append("https")
        return reply(decomposition(CLAIM))

    ledger.exchange(transport, body(), **OPTIONS)
    ledger.validate_last(True)
    report = ledger.snapshot()
    assert report["slots_consumed"] == 1 and report["input_tokenizer_estimate"] is None
    assert report["requests"][0]["outcome"]["usage"]["prompt_tokens"] == 100
    assert report["requests"][0]["reservation"]["input_units"] != 100
    assert events.index("fsync") < events.index("https")


def test_six_slots_and_one_reformulation_are_hard_limits(tmp_path):
    clock = Clock()
    ledger = journal(tmp_path, clock=clock)
    sequence = [Decomposition, Selection, Assessment, Reformulation, Selection, Assessment]
    for number, schema in enumerate(sequence):
        if number == 3:
            clock.advance(65)
        ledger.exchange(lambda *a, **k: reply({}), body(schema), **OPTIONS)
        ledger.validate_last(True)
    assert ledger.snapshot()["slots_consumed"] == 6
    with pytest.raises(BudgetDenied):
        ledger.exchange(lambda *a, **k: pytest.fail("Seventh request forbidden"), body(), **OPTIONS)
    assert ledger.snapshot()["slots_consumed"] == 6


def test_new_rate_window_requires_stop_without_automatic_wait_or_retry(tmp_path):
    ledger = journal(tmp_path)
    ledger.exchange(lambda *a, **k: reply({}), body(), **OPTIONS)
    ledger.validate_last(True)
    request = body(Selection, "x" * 4400)
    with pytest.raises(BudgetDenied, match="rate window"):
        ledger.exchange(
            lambda *a, **k: pytest.fail("Over-quota request forbidden"), request, **OPTIONS
        )
    assert ledger.snapshot()["slots_consumed"] == 1 and ledger.snapshot()["stopped"]


@pytest.mark.parametrize("schema", [Selection, Assessment])
def test_over_budget_context_is_rejected_before_dispatch(tmp_path, schema):
    ledger = journal(tmp_path)
    ledger.exchange(lambda *a, **k: reply({}), body(), **OPTIONS)
    ledger.validate_last(True)
    with pytest.raises(BudgetDenied):
        ledger.exchange(
            lambda *a, **k: pytest.fail("Oversized payload forbidden"),
            body(schema, "x" * 7000),
            **OPTIONS,
        )
    assert ledger.snapshot()["slots_consumed"] == 1


@pytest.mark.parametrize("status", [400, 401, 403, 429, 500])
def test_http_errors_sanitized_and_stop_permanently(tmp_path, status):
    ledger = journal(tmp_path)

    def fail(*args, **kwargs):
        return GroqReply(
            status,
            diagnostics={
                "body_status": "parsed",
                "code": "json_validate_failed",
                "message": "private-key prompt echo",
            },
        )

    ledger.exchange(fail, body(), **OPTIONS)
    ledger.validate_last(False)
    report = ledger.snapshot()
    assert report["stopped"] and report["slots_consumed"] == 1
    assert "private-key" not in json.dumps(report)
    assert report["requests"][0]["outcome"]["status_code"] == status
    with pytest.raises(BudgetDenied):
        ledger.exchange(fail, body(Selection), **OPTIONS)


@pytest.mark.parametrize(
    "usage",
    [
        None,
        {},
        {"prompt_tokens": 1, "completion_tokens": 1},
        {"prompt_tokens": 2, "completion_tokens": 1025, "total_tokens": 1027},
    ],
)
def test_unknown_or_invalid_usage_stops_with_no_refund(tmp_path, usage):
    ledger = journal(tmp_path)
    with pytest.raises(BudgetDenied):
        ledger.exchange(lambda *a, **k: reply({}, usage=usage), body(), **OPTIONS)
    ledger.validate_last(False)
    assert ledger.snapshot()["stopped"] and ledger.snapshot()["slots_consumed"] == 1


def test_pending_crash_record_blocks_resume_and_clock_rollback(tmp_path):
    clock = Clock()
    ledger = journal(tmp_path, clock=clock)
    ledger.reserve(body())  # simulated crash before outcome, no network
    with pytest.raises(BudgetDenied):
        ledger.reserve(body(Selection))
    with pytest.raises(FileExistsError):
        WorkflowJournal(tmp_path, ledger.plan, scope="offline-test")
    assert ledger.snapshot()["requests"][0]["outcome"] is None


def test_guard_fsync_failure_and_schema_failure_cannot_continue(tmp_path, monkeypatch):
    ledger = journal(tmp_path)

    def broken(fd):
        raise OSError("fixture private")

    monkeypatch.setattr(os, "fsync", broken)
    with pytest.raises(OSError):
        ledger.exchange(lambda *a, **k: pytest.fail("Dispatch before fsync"), body(), **OPTIONS)
    assert (tmp_path / "request-01-reservation.json").exists()


def test_zero_retries_timeout_endpoint_and_wrong_claim_rejected(tmp_path):
    ledger = journal(tmp_path)
    options = dict(OPTIONS, retries=1)
    with pytest.raises(BudgetDenied):
        ledger.exchange(lambda *a, **k: pytest.fail("Retry forbidden"), body(), **options)
    assert ledger.snapshot()["slots_consumed"] == 0


def test_graph_fake_https_with_durable_slots_and_g4(tmp_path):
    clock = Clock()
    ledger = journal(tmp_path, clock=clock)
    server = HTTPSScenario()

    class PacedModel(PreparedGroqModel):
        def complete(self, **kwargs):
            if self.client.records:
                clock.advance(65)  # virtual inter-request window; no sleeping/retry
            return super().complete(**kwargs)

    model = PacedModel(server, journal=ledger)
    output = run_workflow(CLAIM, model, SyntheticTools(), limits=workflow_limits())
    assert output["atomic_results"][0]["machine_verdict"] == "SUPPORTED"
    assert ledger.snapshot()["slots_consumed"] == 3
    assert not ledger.snapshot()["stopped"]


def test_timeout_and_rejected_structured_response_stop(tmp_path):
    ledger = journal(tmp_path)
    model = PreparedGroqModel(HTTPSScenario(responses=[{}]), journal=ledger)
    output = run_workflow(CLAIM, model, SyntheticTools(), limits=workflow_limits())
    assert output["status"] == "failed"
    assert ledger.snapshot()["stopped"] and ledger.snapshot()["slots_consumed"] == 1


def test_separate_output_limit_applies_even_below_combined_tpm(tmp_path):
    ledger = journal(tmp_path, quota(split_status="separate", input_tpm=8000, output_tpm=1024))
    ledger.exchange(lambda *a, **k: reply({}), body(), **OPTIONS)
    ledger.validate_last(True)
    with pytest.raises(BudgetDenied, match="rate window"):
        ledger.exchange(
            lambda *a, **k: pytest.fail("Separate OTPM ignored"), body(Selection), **OPTIONS
        )
    assert ledger.snapshot()["slots_consumed"] == 1


def test_deadline_and_wrong_claim_stop_before_any_request(tmp_path):
    clock = Clock()
    ledger = journal(tmp_path / "deadline", clock=clock)
    clock.advance(241)
    with pytest.raises(BudgetDenied, match="deadline"):
        ledger.exchange(lambda *a, **k: pytest.fail("Deadline ignored"), body(), **OPTIONS)
    assert ledger.snapshot()["slots_consumed"] == 0
    ledger = journal(tmp_path / "claim")
    request = body()
    request["messages"][0]["content"] = json.dumps({"input": "Different claim"})
    with pytest.raises(BudgetDenied, match="input claim"):
        ledger.exchange(lambda *a, **k: pytest.fail("Wrong claim dispatched"), request, **OPTIONS)


def test_second_reformulation_rejected_independently_of_graph(tmp_path):
    clock = Clock()
    ledger = journal(tmp_path, clock=clock)
    for schema in (Decomposition, Selection, Reformulation, Selection):
        ledger.exchange(lambda *a, **k: reply({}), body(schema), **OPTIONS)
        ledger.validate_last(True)
        clock.advance(40)
    with pytest.raises(BudgetDenied, match="second reformulation"):
        ledger.exchange(
            lambda *a, **k: pytest.fail("Second reformulation dispatched"),
            body(Reformulation),
            **OPTIONS,
        )


def test_transport_timeout_retains_consumed_slot_and_unknown_usage(tmp_path):
    ledger = journal(tmp_path)

    def timeout(*args, **kwargs):
        raise TimeoutError("private provider text")

    with pytest.raises(TimeoutError):
        ledger.exchange(timeout, body(), **OPTIONS)
    ledger.validate_last(False)
    report = ledger.snapshot()
    assert report["slots_consumed"] == 1 and report["stopped"]
    assert report["requests"][0]["outcome"]["usage"] is None
    assert "private provider text" not in json.dumps(report)


@pytest.mark.parametrize(
    "overrides", [{"retries": False}, {"timeout": 16}, {"url": "https://example.invalid"}]
)
def test_transport_policy_is_independently_enforced(tmp_path, overrides):
    ledger = journal(tmp_path)
    with pytest.raises(BudgetDenied):
        ledger.exchange(
            lambda *a, **k: pytest.fail("Unsafe transport options"),
            body(),
            **dict(OPTIONS, **overrides),
        )
    assert ledger.snapshot()["slots_consumed"] == 0


@pytest.mark.parametrize("contents", [b'{"a":1,"a":2}', b"NaN", b"{", b"x" * 65537])
def test_journal_reader_rejects_malformed_or_unbounded_records(tmp_path, contents):
    path = tmp_path / "bad.json"
    path.write_bytes(contents)
    with pytest.raises(BudgetDenied):
        read_record(path)


def test_scope_tampering_and_invalid_outcome_fail_closed(tmp_path):
    ledger = journal(tmp_path)
    path = tmp_path / "authorization-consumed.json"
    saved = json.loads(path.read_text())
    saved["scope"] = "owner-approved-live-once"
    path.write_text(json.dumps(saved))  # Synthetic corruption, never a real allocation.
    with pytest.raises(BudgetDenied):
        ledger.exchange(lambda *a, **k: pytest.fail("Scope changed"), body(), **OPTIONS)
    path.write_text(json.dumps(dict(saved, scope="offline-test")))
    ledger.reserve(body())
    assert inspect_journal(tmp_path)["pending_or_unknown_usage"]
    assert inspect_journal(tmp_path)["resumable"] is False
    (tmp_path / "request-01-outcome.json").write_text('{"raw_secret":"fixture"}')
    with pytest.raises(BudgetDenied):
        inspect_journal(tmp_path)


def test_preflight_remains_blocked_without_tokenizer_or_console_confirmation():
    result = assess_preflight(
        plan_for(FreeQuota()), [{"operation": "Selection", "input_allocation_units": 24657}]
    )
    assert not result["ready_for_live"] and result["hosted_requests"] == 0
    assert "Selection_context_exceeds_conservative_allowance" in result["blockers"]
    assert "separate_limits_unconfirmed" in result["blockers"]
    assert result["expected_actual_tokens"] is None
    assert not result["authorization_consumed"]


@contextmanager
def blocked_request_factory(ledger):
    def blocked(wire):
        time.sleep(30)  # Deliberately blocked FAKE server, killed by parent deadline.
        raise AssertionError("Deadline did not terminate worker")

    yield PreparedGroqModel(blocked, journal=ledger), SyntheticTools()


def test_hard_worker_deadline_preserves_consumed_pending_request(tmp_path):
    plan = plan_for()
    prepare_allocation(tmp_path, plan)
    consume_authorization(tmp_path, plan, scope="offline-test")
    started = time.monotonic()
    output = run_guarded(
        CLAIM, blocked_request_factory, tmp_path, plan, scope="offline-test", deadline_seconds=10
    )
    assert time.monotonic() - started < 15
    assert output["status"] == "failed"
    report = inspect_journal(tmp_path)
    assert report["slots_consumed"] == 1 and report["pending_or_unknown_usage"]
    assert report["resumable"] is False
    with pytest.raises(FileExistsError):
        WorkflowJournal(tmp_path, plan, scope="offline-test")

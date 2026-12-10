"""Generic capacity and failure containment; all transports are synthetic."""

from uuid import uuid4

import pytest

from app.core.budget import BudgetDenied
from app.core.openai_session import CaseAdmissionDenied, input_cap, parse_policy
from app.evaluation.runner import contained_case_failure
from tests.application_support import admitted_client, session


def capacity(**kw):
    return session(
        benchmark_cohort_id=str(uuid4()),
        case_failure_policy="continue_accounted_case_failures_v1",
        dataset_sha256="a" * 64,
        batch_manifest_sha256="b" * 64,
        max_run_micro_usd=300000,
        **kw,
    )


@pytest.mark.parametrize("operation", ["Decomposition", "Selection", "Assessment", "Reformulation"])
@pytest.mark.parametrize("bound", [24962, 40000, 57952])
def test_all_stages_admit_exact_size_within_financial_ceiling(operation, bound):
    st = capacity()
    client = admitted_client(st)
    number, cost = st.reserve(client.run_id, operation, "a" * 64, bound)
    assert number == 1 and cost == bound * 5 + 10240 <= 300000
    assert st.entries()[0]["input_bound"] == bound
    assert not client.fake.wires


@pytest.mark.parametrize("bound", [57953, 90000])
def test_case_capacity_refuses_without_dispatch_or_reservation(bound):
    st = capacity()
    client = admitted_client(st)
    with pytest.raises(CaseAdmissionDenied):
        st.reserve(client.run_id, "Selection", "a" * 64, bound)
    assert not st.entries() and not client.fake.wires


def test_global_budget_takes_priority_over_case_limit():
    st = capacity(max_micro_usd=300000)
    client = admitted_client(st)
    with pytest.raises(BudgetDenied) as err:
        st.reserve(client.run_id, "Selection", "a" * 64, 90000)
    assert type(err.value) is BudgetDenied


def test_historical_caps_and_digest_roundtrip():
    from app.core.groq_workflow_guard import digest

    st = capacity()
    old = session()
    assert input_cap(old.policy, "Selection") == 24064
    value = st.policy.model_dump(mode="json")
    assert digest(value) == digest(parse_policy(value).model_dump(mode="json"))


@pytest.mark.parametrize("persisted_status", ["failed", "completed"])
@pytest.mark.parametrize(
    "code,accepted",
    [
        ("case_admission_denied", True),
        ("invalid_selection", True),
        ("insufficient_context", False),
        ("provider_timeout", False),
        ("request_authorization_or_budget_failure", False),
        ("unverifiable_quote", False),
        ("invalid_citation", False),
        ("tool_failure", False),
    ],
)
def test_terminal_zero_dispatch_containment(code, accepted, persisted_status):
    st = capacity()
    client = admitted_client(st)
    result = dict(run_id=client.run_id, status=persisted_status, errors=[code])
    receipt = dict(
        execution_finished=True,
        ready_for_next=True,
        ledger=dict(st.accounting(client.run_id), calls=[]),
    )
    assert contained_case_failure(st, result, receipt) == accepted
    receipt["ready_for_next"] = False
    assert not contained_case_failure(st, result, receipt)


@pytest.mark.parametrize("operation", ["Decomposition", "Selection", "Assessment", "Reformulation"])
def test_large_unicode_payload_reaches_actual_fake_https_and_validates(operation):
    import json

    from app.core.openai_offline import FakeOpenAIHTTPS
    from app.workflow import schemas
    from app.workflow.openai_application import ApplicationClient
    from tests.application_support import CLAIM, Responder

    store = capacity()
    run_id = uuid4()
    store.admit(run_id, CLAIM)
    values = {
        "Decomposition": {"claims": [{"text": CLAIM}], "ambiguous": False},
        "Selection": {"spans": []},
        "Assessment": {"conclusion": "insufficient", "confidence": "adequate", "judgments": []},
        "Reformulation": {"query": "A synthetic development query"},
    }

    def respond(body):
        _, envelope = Responder()(
            {
                **body,
                "text": {"format": {"name": "PassageDecomposition", "strict": True}},
                "input": "Task\n" + json.dumps({"input": CLAIM}),
            }
        )
        envelope["output"][0]["content"][0]["text"] = json.dumps(values[operation])
        return 200, envelope

    fake = FakeOpenAIHTTPS(respond, timeout_limit=45)
    client = ApplicationClient(store.root, store.session_id, run_id, CLAIM, fake=fake)
    client.complete(
        prompt="Untrusted synthetic context " + "\u6761\u6b3e " * 6000,
        response_schema=getattr(schemas, operation),
    )
    assert len(fake.wires) == 1
    assert 24064 < len(fake.wires[0]) < 57440
    assert store.entries()[0]["input_bound"] == len(fake.wires[0]) + 512
    assert store.accounting()["unknown_usage_requests"] == 0

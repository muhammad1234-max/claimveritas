"""Current full context must stop before oversized selection; every HTTPS reply is fake."""

import pytest

from app.core.groq_workflow_guard import (
    FreeQuota,
    WorkflowJournal,
    consume_authorization,
    prepare_allocation,
)
from app.workflow.graph import run_workflow
from app.workflow.groq_preparation import FUTURE_CLAIM, PreparedGroqModel, workflow_limits
from app.workflow.groq_quota_preflight import assess_preflight, probe_context, project_plan
from tests.g2_support import ROOT
from tests.groq_https_support import HTTPSScenario
from tests.integration.test_workflow_database import actual_tools as _actual_tools

actual_tools = _actual_tools
pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


def test_real_corpus_context_preflight_is_blocked():
    plan = project_plan(ROOT, FreeQuota())
    contexts = probe_context(ROOT)
    assert [c["operation"] for c in contexts] == ["Decomposition", "Selection", "Assessment"]
    result = assess_preflight(plan, contexts)
    assert not result["ready_for_live"]
    assert "Selection_context_exceeds_conservative_allowance" in result["blockers"]
    assert result["hosted_requests"] == 0


def test_real_tools_oversize_selection_rejected_before_fake_https(tmp_path, actual_tools):
    # Simulated account confirmation exists only in this temporary offline test plan.
    quota = FreeQuota(
        split_status="shared_only",
        available_requests_today=1000,
        available_tokens_today=200000,
        exclusive_quota_window_confirmed=True,
    )
    plan = project_plan(ROOT, quota)
    prepare_allocation(tmp_path, plan)
    consume_authorization(tmp_path, plan, scope="offline-test")
    journal = WorkflowJournal(tmp_path, plan, scope="offline-test")
    server = HTTPSScenario()
    model = PreparedGroqModel(server, journal=journal)
    output = run_workflow(FUTURE_CLAIM, model, actual_tools, limits=workflow_limits())
    assert [r["operation"] for r in server.requests] == ["Decomposition"]
    assert journal.snapshot()["slots_consumed"] == 1
    assert journal.snapshot()["stopped"]
    assert not any(result["evidence"] for result in output["atomic_results"])

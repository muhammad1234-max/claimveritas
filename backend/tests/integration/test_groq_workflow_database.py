"""Real G3/G4 tools and frozen corpus; only Groq HTTP replies are synthetic."""

import pytest

from app.core.providers import build_model
from app.workflow.graph import run_workflow
from tests.groq_support import FakeGroqTransport, groq_settings, reply
from tests.integration.test_workflow_database import actual_tools as _actual_tools
from tests.integration.test_workflow_database import scenario

actual_tools = _actual_tools

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


@pytest.mark.parametrize("model", ["openai/gpt-oss-120b", "openai/gpt-oss-20b"])
@pytest.mark.parametrize(
    "name,verdict,retry",
    [("direct", "SUPPORTED", 0), ("retry", "SUPPORTED", 1), ("review", "NEEDS_REVIEW", 0)],
)
def test_actual_graph_with_groq_protocol(actual_tools, model, name, verdict, retry):
    case = scenario(name)
    transport = FakeGroqTransport([reply(r, model) for r in case.responses])
    client = build_model(groq_settings(model), mode="groq-offline", transport=transport)
    output = run_workflow(case.input_text, client, actual_tools)
    assert output["status"] == "completed", output["errors"]
    result = output["atomic_results"][0]
    assert result["machine_verdict"] == verdict
    assert result["retry_count"] == retry
    assert {r["model"] for r in client.records} == {model}
    assert all(r["token_usage"]["total_tokens"] == 140 for r in client.records)
    assert all(r["execution_mode"] == "offline_fake" for r in client.records)
    assert output["assessment_mode"] == "mock"  # fake replies never presented as hosted judgments
    for evidence in result["evidence"]:
        c = evidence["citation"]
        assert actual_tools.serialize(c) == c
        section = actual_tools.retrieval.repository.sections[c["canonical_section_id"]]
        assert c["quote"] == section["raw_text"][c["start"] : c["end"]]
        path = evidence["retrieval"]["path"]
        assert all(
            s["reference_id"] in actual_tools.retrieval.repository.audited
            for s in path
            if s["kind"] == "reference"
        )
    if retry == 0:
        assert any(e["retrieval"]["hop_depth"] == 2 for e in result["evidence"])

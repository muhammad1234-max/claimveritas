"""Actual G1–G4 tools, pinned CPU encoder, and explicitly scripted assessments."""

import json

import pytest
from sqlalchemy import text

from app.core.model import MockModelClient
from app.ingestion.embeddings import FastEmbedCPU, load_pin
from app.ingestion.snapshot import load_snapshot
from app.retrieval.service import RetrievalService
from app.verification.service import QuoteVerifier
from app.workflow.graph import run_workflow
from app.workflow.offline import Scenario
from app.workflow.tools import CorpusTools
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


@pytest.fixture(scope="module")
def actual_tools():
    with repository() as repo:
        encoder = FastEmbedCPU(
            ROOT / ".cache/fastembed", load_pin(ROOT / "data/embedding_model.json")
        )
        verifier = QuoteVerifier(repo.connection, load_snapshot(ROOT / "data"))
        yield CorpusTools(RetrievalService(repo, encoder), verifier)


def scenario(name):
    return Scenario.model_validate_json(
        (ROOT / f"scripts/fixtures/g5-{name}.json").read_text(encoding="utf-8")
    )


@pytest.mark.parametrize(
    ("name", "verdict", "retry"),
    [("direct", "SUPPORTED", 0), ("retry", "SUPPORTED", 1), ("review", "NEEDS_REVIEW", 0)],
)
def test_real_workflow_paths_quotes_and_original_database(actual_tools, name, verdict, retry):
    case = scenario(name)
    output = run_workflow(case.input_text, MockModelClient(case.responses), actual_tools)
    assert output["status"] == "completed", output["errors"]
    result = output["atomic_results"][0]
    assert result["machine_verdict"] == verdict, result["errors"]
    assert result["retry_count"] == retry
    assert len(result["attempts"]) == retry + 1
    repo = actual_tools.retrieval.repository
    for evidence in result["evidence"]:
        citation = evidence["citation"]
        assert actual_tools.serialize(citation) == citation
        section = repo.sections[citation["canonical_section_id"]]
        assert citation["quote"] == section["raw_text"][citation["start"] : citation["end"]]
        assert citation["corpus_sha256"] == repo.source["raw_sha256"]
    paths = [e["retrieval"]["path"] for e in result["evidence"]]
    for path in paths:
        reference_steps = [s for s in path if s["kind"] == "reference"]
        assert len(reference_steps) <= 2
        assert all(step["reference_id"] in repo.audited for step in reference_steps)
    if name != "retry":
        linked = next(e for e in result["evidence"] if e["citation"]["canonical_label"] == "ART_9")
        assert linked["retrieval"]["hop_depth"] == 2
        assert linked["citation"]["quote"] == "Risk management system"
    assert repo.connection.execute(text("SELECT count(*) FROM sections")).scalar_one() == 347
    assert (
        repo.connection.execute(text("SELECT count(*) FROM embedding_chunks")).scalar_one() == 375
    )
    assert repo.connection.execute(
        text("SELECT version_num FROM alembic_version")
    ).scalar_one() == ("0004_workflow_runs")


@pytest.mark.parametrize("include_diagnostics", [False, True])
def test_unreviewed_and_diagnostic_edges_stay_excluded_through_workflow(
    actual_tools, include_diagnostics
):
    repo = actual_tools.retrieval.repository
    original = repo.edges
    untrusted = [
        dict(row)
        for row in repo.connection.execute(
            text("SELECT * FROM section_references WHERE NOT verified")
        ).mappings()
    ]
    diagnostics = [
        dict(row)
        for row in repo.connection.execute(text("SELECT * FROM reference_diagnostics")).mappings()
    ]
    assert len(untrusted) == 112 and len(diagnostics) == 57
    try:
        repo.edges = original + untrusted + (diagnostics if include_diagnostics else [])
        case = scenario("direct")
        output = run_workflow(case.input_text, MockModelClient(case.responses), actual_tools)
        if include_diagnostics:
            # Diagnostics lack target IDs and violate the G3 repository edge contract.
            # The workflow must stop safely even if a caller corrupts that boundary.
            result = output["atomic_results"][0]
            assert result["machine_verdict"] == "NEEDS_REVIEW"
            assert result["reason"] == "tool_failure"
            assert result["evidence"] == []
            return
        assert output["atomic_results"][0]["machine_verdict"] == "SUPPORTED"
        references = output["atomic_results"][0]["attempts"][0]["references"]
        assert references["diagnostics"]["invalid_or_unreviewed_edges"] == 112
        assert references["excluded_unreviewed_occurrences"] == 112
        assert references["excluded_unresolved_diagnostics"] == 57
        assert references["trusted_occurrences"] == 12
    finally:
        repo.edges = original


def test_real_graph_determinism_and_fabricated_source_selection(actual_tools):
    case = scenario("direct")
    first = run_workflow(case.input_text, MockModelClient(case.responses), actual_tools)
    second = run_workflow(case.input_text, MockModelClient(case.responses), actual_tools)
    for output in (first, second):
        for event in output["trace"]:
            event.pop("timestamp")
    assert first == second
    responses = json.loads(json.dumps(case.responses))
    responses[1]["spans"][0]["section_id"] = "different-edition:ART_11_P1"
    output = run_workflow(case.input_text, MockModelClient(responses), actual_tools)
    assert output["atomic_results"][0]["machine_verdict"] == "NEEDS_REVIEW"
    assert output["atomic_results"][0]["evidence"] == []

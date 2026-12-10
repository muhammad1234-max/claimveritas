import json
import multiprocessing
import time

import pytest
from pydantic import ValidationError

from app.core.model import MockModelClient
from app.workflow.graph import EDGES, build_graph, run_workflow
from app.workflow.nodes import Nodes
from app.workflow.runner import run_isolated
from app.workflow.schemas import Assessment, Limits, State
from tests.workflow_support import (
    CLAIM,
    SID,
    TEXT,
    SyntheticTools,
    assessment,
    blocked_factory,
    decomposition,
    failed_factory,
    selection,
    successful_factory,
)


def run(responses, tools=None, **kwargs):
    return run_workflow(CLAIM, MockModelClient(responses), tools or SyntheticTools(), **kwargs)


def result(output):
    return output["atomic_results"][0]


@pytest.mark.parametrize(
    ("conclusion", "verdict", "confidence"),
    [
        ("supports", "SUPPORTED", "adequate"),
        ("contradicts", "CONTRADICTED", "adequate"),
        ("mixed", "NEEDS_REVIEW", "adequate"),
        ("supports", "NEEDS_REVIEW", "uncertain"),
    ],
)
def test_first_pass_routes_and_original_quotes(conclusion, verdict, confidence):
    tools = SyntheticTools()
    output = run([decomposition(CLAIM), selection(), assessment(conclusion, confidence)], tools)
    assert output["status"] == "completed"
    assert result(output)["machine_verdict"] == verdict
    assert result(output)["retry_count"] == 0
    assert tools.searches == [CLAIM]
    for evidence in result(output)["evidence"]:
        citation = evidence["citation"]
        assert citation["quote"] == TEXT[citation["start"] : citation["end"]]
        assert tools.serialize(citation) == citation
    assert output["assessment_mode"] == "mock"


@pytest.mark.parametrize("success", [True, False])
def test_one_retry_then_success_or_insufficient(success):
    tools = SyntheticTools()
    second = [selection(), assessment()] if success else [{"spans": []}]
    output = run(
        [
            decomposition(CLAIM),
            selection(),
            assessment("insufficient"),
            {"query": "assessment required documentation"},
            *second,
        ],
        tools,
    )
    assert output["status"] == "completed"
    assert result(output)["machine_verdict"] == (
        "SUPPORTED" if success else "INSUFFICIENT_EVIDENCE"
    )
    assert result(output)["retry_count"] == 1
    assert len(tools.searches) == 2
    assert result(output)["queries"] == [CLAIM, "assessment required documentation"]


def test_empty_retrieval_never_claims_contradiction():
    tools = SyntheticTools()
    tools.empty = True
    output = run([decomposition(CLAIM), {"query": "assessment documentation"}], tools)
    assert result(output)["machine_verdict"] == "INSUFFICIENT_EVIDENCE"
    assert result(output)["evidence"] == []
    assert len(tools.searches) == 2
    assert output["usage"]["model_calls"] == 2


def test_conflicting_relations_override_supported_conclusion():
    tools = SyntheticTools()
    spans = {
        "spans": [
            {"section_id": SID, "start": 0, "end": 12},
            {"section_id": SID, "start": 13, "end": len(TEXT)},
        ]
    }
    response = assessment()
    response["judgments"].append(
        {
            "evidence_id": "e2",
            "relation": "contradicts",
            "explanation": "Scripted conflict in e2.",
        }
    )
    output = run([decomposition(CLAIM), spans, response], tools)
    assert result(output)["machine_verdict"] == "NEEDS_REVIEW"
    assert result(output)["reason"] == "uncertain_or_conflicting"
    assert result(output)["retry_count"] == 0


@pytest.mark.parametrize("value", ["", " ", "x" * 1501, 10, None])
def test_invalid_user_input_fails_before_any_model_or_tool(value):
    model = MockModelClient([])
    tools = SyntheticTools()
    with pytest.raises(ValidationError):
        run_workflow(value, model, tools)
    assert model.calls == 0 and tools.searches == []


@pytest.mark.parametrize(
    "response",
    [
        {"claims": [], "ambiguous": False},
        {"claims": [{"text": CLAIM, "start": 0, "end": len(CLAIM)}] * 6, "ambiguous": False},
        {
            "claims": [{"text": "New invented duty", "start": 0, "end": len(CLAIM)}],
            "ambiguous": False,
        },
        {"claims": [{"text": CLAIM[:10], "start": 0, "end": 10}], "ambiguous": False},
        {**decomposition(CLAIM), "ambiguous": True},
        {**decomposition(CLAIM), "extra": "injected"},
        "invalid json",
    ],
)
def test_malformed_or_ambiguous_decomposition_abstains(response):
    tools = SyntheticTools()
    output = run([response], tools)
    assert output["status"] == "failed"
    assert result(output)["machine_verdict"] == "NEEDS_REVIEW"
    assert result(output)["claim"]["text"] == CLAIM
    assert tools.searches == []


@pytest.mark.parametrize(
    "response",
    [
        selection("invented:ARTICLE"),
        {"spans": [{"section_id": SID, "start": 0, "end": 1000}]},
        {"spans": [{"section_id": SID, "start": False, "end": 5}]},
        {"spans": [{"section_id": SID, "start": 0, "end": 5, "quote": "invented"}]},
        {"spans": [{"section_id": SID, "start": 0, "end": 3001}]},
    ],
)
def test_invalid_or_model_written_quotation_never_reaches_report(response):
    output = run([decomposition(CLAIM), response])
    assert result(output)["machine_verdict"] == "NEEDS_REVIEW"
    assert result(output)["evidence"] == []
    assert output["usage"]["model_calls"] == 2
    assert "invented" not in json.dumps(output)


@pytest.mark.parametrize("failure", ["retrieve", "follow", "verify", "serialize"])
def test_tool_errors_are_sanitized_and_terminate(failure):
    tools = SyntheticTools()
    tools.failure = failure
    output = run([decomposition(CLAIM), selection(), assessment()], tools)
    assert result(output)["machine_verdict"] == "NEEDS_REVIEW"
    assert result(output)["evidence"] == []
    assert "SECRET" not in json.dumps(output)
    assert len(tools.searches) == 1
    assert any(event["status"] == "error" for event in output["trace"])


@pytest.mark.parametrize("flag", ["reject", "stale"])
def test_verifier_and_serialization_rejections_fail_closed(flag):
    tools = SyntheticTools()
    setattr(tools, flag, True)
    output = run([decomposition(CLAIM), selection(), assessment()], tools)
    assert result(output)["machine_verdict"] == "NEEDS_REVIEW"
    assert result(output)["evidence"] == []


@pytest.mark.parametrize(
    "changes",
    [
        {"conclusion": "TRUE"},
        {"judgments": [{"evidence_id": "other", "relation": "supports", "explanation": "fake"}]},
        {"judgments": []},
        {"judgments": [{"evidence_id": "e1", "relation": "context", "explanation": "irrelevant"}]},
    ],
)
def test_invalid_assessment_cannot_become_confident_result(changes):
    output = run([decomposition(CLAIM), selection(), {**assessment(), **changes}])
    assert result(output)["machine_verdict"] == "NEEDS_REVIEW"
    assert result(output)["assessment"] is None
    assert result(output)["retry_count"] == 0


def test_provider_timeout_routes_to_review_without_retry():
    class TimeoutModel(MockModelClient):
        def complete(self, **kwargs):
            if self.calls == 2:
                raise TimeoutError("SECRET-TIMEOUT")
            return super().complete(**kwargs)

    tools = SyntheticTools()
    output = run_workflow(
        CLAIM,
        TimeoutModel([decomposition(CLAIM), selection()]),
        tools,
    )
    assert result(output)["reason"] == "model_timeout"
    assert len(tools.searches) == 1 and output["usage"]["model_calls"] == 3
    assert "SECRET" not in json.dumps(output)


@pytest.mark.parametrize(
    "limits,code",
    [
        (Limits(max_steps=1), "step_budget"),
        (Limits(max_tool_calls=0), "tool_budget"),
        (Limits(max_model_calls=0), "model_call_budget"),
        (Limits(max_tokens_per_call=1), "model_input_budget"),
        (Limits(max_total_tokens=1), "model_token_budget"),
        (Limits(max_output_tokens=1), "model_output_budget"),
    ],
)
def test_resource_limits_finish_with_failure_and_record_status(limits, code):
    output = run([decomposition(CLAIM), selection(), assessment()], limits=limits)
    assert output["status"] == "failed"
    assert code in output["errors"]
    assert result(output)["evidence"] == []


def test_multiple_claims_reset_retry_and_preserve_source_mapping():
    second = "The assessment can be omitted."
    tools = SyntheticTools()
    output = run_workflow(
        CLAIM + " " + second,
        MockModelClient(
            [
                decomposition(CLAIM, second),
                selection(),
                assessment("insufficient"),
                {"query": "assessment required"},
                selection(),
                assessment(),
                selection(),
                assessment("contradicts"),
            ]
        ),
        tools,
    )
    assert [r["machine_verdict"] for r in output["atomic_results"]] == ["SUPPORTED", "CONTRADICTED"]
    assert [r["retry_count"] for r in output["atomic_results"]] == [1, 0]
    for item in output["atomic_results"]:
        claim = item["claim"]
        assert output["input_text"][claim["start"] : claim["end"]] == claim["text"]
    assert len(tools.searches) == 3


def test_node_boundaries_and_graph_edges():
    nodes = Nodes(
        MockModelClient([decomposition(CLAIM), selection(), assessment()]),
        SyntheticTools(),
        Limits(),
    )
    state = State(input_text=CLAIM)
    for name in [
        "decompose",
        "retrieve",
        "follow_references",
        "select_and_verify_spans",
        "assess_evidence",
        "decide",
        "finish_claim",
        "finalize",
    ]:
        assert state.phase == name
        state = State.model_validate(nodes.execute(name, state))
    assert state.status == "completed"
    with pytest.raises(ValueError, match="Invalid node transition"):
        nodes.execute("retrieve", state)
    edges = {(edge.source, edge.target) for edge in build_graph(nodes).get_graph().edges}
    for name, targets in EDGES.items():
        assert all((name, target) in edges for target in targets)


def test_duplicate_selection_and_deterministic_execution():
    spans = selection()
    spans["spans"] *= 2
    responses = [decomposition(CLAIM), spans, assessment()]
    first, second = run(responses), run(responses)
    for output in (first, second):
        for event in output["trace"]:
            event.pop("timestamp")
    assert first == second
    assert len(result(first)["evidence"]) == 1


def test_cooperative_deadline_after_slow_tool():
    class Clock:
        value = 0.0

        def __call__(self):
            return self.value

    clock = Clock()

    class SlowTools(SyntheticTools):
        def retrieve(self, query):
            clock.value = 100.0
            return super().retrieve(query)

    output = run([decomposition(CLAIM)], SlowTools(), clock=clock)
    assert output["errors"] == ["deadline"]


def test_reference_depth_violation_is_rejected():
    class InvalidTools(SyntheticTools):
        def follow(self, query, seeds):
            return {"results": [{"section_id": "other", "hop_depth": 3, "path": []}]}

    output = run([decomposition(CLAIM)], InvalidTools())
    assert result(output)["reason"] == "invalid_traversal"


@pytest.mark.parametrize("factory", [blocked_factory, failed_factory, successful_factory])
def test_isolated_runner_stops_blocking_work_and_reaps_child(factory):
    before = {child.pid for child in multiprocessing.active_children()}
    started = time.monotonic()
    timeout = 20.0 if factory == successful_factory else 10.0
    output = run_isolated(CLAIM, factory, limits=Limits(timeout_seconds=timeout))
    assert time.monotonic() - started < timeout + 7
    if factory == successful_factory:
        assert output["status"] == "completed", output
    else:
        assert output["status"] == "failed" and result(output)["evidence"] == []
        assert output["errors"] == ["deadline" if factory == blocked_factory else "worker_failure"]
    if factory == blocked_factory:
        assert any(event["operation"] == "hybrid_search" for event in output["trace"])
    assert {child.pid for child in multiprocessing.active_children()} == before


def test_invalid_state_and_repeat_retry_rejected():
    with pytest.raises(ValidationError):
        State(input_text=CLAIM, phase="retrieve")
    with pytest.raises(ValidationError):
        State(input_text=CLAIM, retry_count=2)
    state = State(
        input_text=CLAIM,
        phase="reformulate",
        claims=[decomposition(CLAIM)["claims"][0]],
        queries=[CLAIM, "second"],
        retry_count=1,
    )
    nodes = Nodes(MockModelClient([]), SyntheticTools(), Limits())
    final = State.model_validate(nodes.execute("reformulate", state))
    assert final.phase == "mark_review" and final.errors == ["retry_limit"]


def test_worker_progress_preserves_retry_metadata_without_quotations():
    import copy
    from contextlib import contextmanager

    from app.workflow.runner import _worker
    from tests.workflow_support import CLAIM, SyntheticTools, assessment, decomposition, selection

    class Pipe:
        messages = []

        def send(self, message):
            self.messages.append(copy.deepcopy(message))

        def close(self):
            pass

    @contextmanager
    def factory():
        yield (
            MockModelClient(
                [
                    decomposition(CLAIM),
                    selection(),
                    assessment("insufficient"),
                    {"query": "assessment requirements"},
                    selection(),
                    assessment(),
                ]
            ),
            SyntheticTools(),
        )

    pipe = Pipe()
    _worker(pipe, factory, CLAIM, Limits())
    progress = [
        payload for kind, payload in pipe.messages if kind == "progress" and payload["results"]
    ]
    assert progress
    recorded = progress[-1]["results"][0]
    assert recorded["retry_count"] == 1 and len(recorded["queries"]) == 2
    assert "evidence" not in recorded and "assessment" not in recorded
    from app.workflow.nodes import abort

    recovered = abort(State.model_validate(progress[-1]), "deadline")
    assert recovered.results[0].retry_count == 1
    assert recovered.results[0].evidence == []


def test_invalid_model_instance_is_revalidated():
    class ForgedModel(MockModelClient):
        def complete(self, **kwargs):
            if kwargs["response_schema"] is Assessment:
                return Assessment.model_construct(
                    conclusion="TRUE", confidence="adequate", judgments=[]
                )
            return super().complete(**kwargs)

    output = run_workflow(CLAIM, ForgedModel([decomposition(CLAIM), selection()]), SyntheticTools())
    assert result(output)["reason"] == "model_output_invalid"


def test_five_claims_each_get_at_most_one_retry():
    claims = [f"Assessment requirement {i}." for i in range(5)]
    responses = [decomposition(*claims)]
    for index in range(5):
        responses += [
            selection(),
            assessment("insufficient"),
            {"query": f"alternative assessment {index}"},
            selection(),
            assessment(),
        ]
    tools = SyntheticTools()
    output = run_workflow(" ".join(claims), MockModelClient(responses), tools)
    assert output["status"] == "completed"
    assert len(output["atomic_results"]) == 5
    assert all(r["retry_count"] == 1 for r in output["atomic_results"])
    assert len(tools.searches) == 10
    assert output["usage"]["model_calls"] == 26
    assert output["usage"]["steps"] == 62


def test_empty_selection_then_invalid_retry_ends_in_review():
    output = run([decomposition(CLAIM), {"spans": []}, {"query": CLAIM}])
    assert result(output)["reason"] == "invalid_reformulation"
    assert result(output)["retry_count"] == 0


def test_trace_contains_metadata_without_model_prompts():
    output = run([decomposition(CLAIM), selection(), assessment()])
    serialized = json.dumps(output["trace"])
    assert CLAIM not in serialized and "Scripted relation" not in serialized
    assert [event["sequence"] for event in output["trace"]] == list(range(len(output["trace"])))
    assert any(
        event["operation"] == "serialize_quote" and event["status"] == "ok"
        for event in output["trace"]
    )


def test_langsmith_environment_cannot_enable_workflow_tracing(monkeypatch):
    import langsmith

    monkeypatch.setenv("LANGSMITH_TRACING", "true")

    def forbidden(*args, **kwargs):
        pytest.fail("Workflow attempted external tracing")

    monkeypatch.setattr(langsmith.Client, "create_run", forbidden)
    output = run([decomposition(CLAIM), selection(), assessment()])
    assert output["status"] == "completed"


def test_reformulation_and_review_nodes_independently():
    claim = decomposition(CLAIM)["claims"][0]
    nodes = Nodes(
        MockModelClient([{"query": "assessment requirements"}]), SyntheticTools(), Limits()
    )
    initial = State(input_text=CLAIM, claims=[claim], queries=[CLAIM], phase="reformulate")
    updated = State.model_validate(nodes.execute("reformulate", initial))
    assert updated.retry_count == 1 and updated.phase == "retrieve"
    assert initial.retry_count == 0
    review = State(
        input_text=CLAIM,
        claims=[claim],
        queries=[CLAIM],
        phase="mark_review",
        errors=["model_timeout"],
    )
    updated = State.model_validate(nodes.execute("mark_review", review))
    assert updated.verdict.value == "NEEDS_REVIEW" and updated.phase == "finish_claim"
    assert updated.evidence == [] and updated.assessment is None

"""Compile the approved sequential LangGraph and capture safe terminal states."""

from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph
from langsmith import tracing_context

from app.core.model import AuditedModelClient
from app.workflow.nodes import Nodes, abort, report
from app.workflow.schemas import Limits, State

EDGES = {
    "decompose": ("retrieve",),
    "retrieve": ("follow_references", "mark_review"),
    "follow_references": ("select_and_verify_spans", "mark_review"),
    "select_and_verify_spans": ("assess_evidence", "mark_review"),
    "assess_evidence": ("decide", "mark_review"),
    "decide": ("reformulate", "mark_review", "finish_claim"),
    "reformulate": ("retrieve", "mark_review"),
    "mark_review": ("finish_claim",),
    "finish_claim": ("retrieve", "finalize", "mark_review"),
    "finalize": (),
}


def build_graph(nodes: Nodes):
    builder = StateGraph(State)

    def node_function(name):
        def execute(state: State):
            return nodes.execute(name, state)

        return execute

    def next_node(state: State):
        return state.phase

    for name, targets in EDGES.items():
        builder.add_node(name, node_function(name))
        builder.add_conditional_edges(
            name,
            next_node,
            {**{target: target for target in targets}, "end": END},
        )
    builder.add_edge(START, "decompose")
    return builder.compile()


def run_workflow(text, model, tools, *, limits=None, emit=None, clock=None):
    """In-process interface. The isolated runner supplies the hard wall-time boundary."""
    limits = limits or Limits()
    last = State(input_text=text)

    def remember(state):
        nonlocal last
        last = state.model_copy(deep=True)
        if emit:
            emit(state)

    options = {"clock": clock} if clock else {}
    nodes = Nodes(model, tools, limits, emit=remember, **options)
    graph = build_graph(nodes)
    try:
        # Disable externally configured LangSmith tracing for this local, offline workflow.
        with tracing_context(enabled=False):
            final = graph.invoke(last, {"recursion_limit": limits.max_steps + 1})
        last = State.model_validate(final)
    except GraphRecursionError:
        last = abort(last, "step_budget")
    except Exception:
        last = abort(last, "workflow_failure")
    output = report(last, tools.source)
    if isinstance(model, AuditedModelClient):
        output["provider_audit"] = model.audit()
        output.update(model.result_identity())
    return output

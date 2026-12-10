"""Hard process deadline for a trusted, explicitly scoped experiment factory.

No HTTP transport or application route is enabled here. A factory accepts the
worker-owned journal and must wire every provider call through that journal.
"""

from contextlib import contextmanager
from functools import partial
from pathlib import Path

from app.core.budget import BudgetDenied
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.groq_workflow_guard import WORKER_SECONDS, WorkflowJournal, validate_plan
from app.workflow.groq_preparation import workflow_limits
from app.workflow.runner import run_isolated


@contextmanager
def guarded_dependencies(factory, directory, plan, scope, tokenizer_file):
    counter = None
    if plan["version"] == 2:
        from app.core.groq_tokens import GroqTokenCounter

        if tokenizer_file is None:
            raise BudgetDenied("Local pinned tokenizer path required")
        counter = GroqTokenCounter(Path(tokenizer_file))
    journal = WorkflowJournal(directory, plan, scope=scope, token_counter=counter)
    with factory(journal) as (model, tools):
        # Do not accept an unguarded client or silently attach accounting after dispatch.
        if getattr(model, "journal", None) is not journal:
            raise BudgetDenied("Experiment model must use the worker-owned journal")
        yield model, tools


def run_guarded(
    text, factory, directory, plan, *, scope, deadline_seconds=WORKER_SECONDS, tokenizer_file=None
):
    plan = validate_plan(plan)
    if not 0 < deadline_seconds <= WORKER_SECONDS:
        raise BudgetDenied("Experiment deadline exceeds fixed allowance")
    if plan["version"] == 2:
        from app.workflow.groq_optimized import optimized_limits

        limits = optimized_limits()
    else:
        limits = workflow_limits()
    limits = limits.model_copy(update={"timeout_seconds": deadline_seconds})
    result = run_isolated(
        text,
        partial(guarded_dependencies, factory, directory, plan, scope, tokenizer_file),
        limits=limits,
    )
    _write_exclusive(directory / "worker-outcome.json", {"status": result["status"]})
    return result

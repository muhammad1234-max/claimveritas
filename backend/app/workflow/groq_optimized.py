"""Three-request offline diagnostic: lossless text deduplication, no relevance pruning."""

from app.core.groq import request_body
from app.core.groq_tokens import STAGE_INPUT_CAPS, ContextBudgetExceeded
from app.workflow.evidence_prompt import compact_prompt
from app.workflow.evidence_prompt import coverage as coverage
from app.workflow.evidence_prompt import pack_selection as pack_selection
from app.workflow.groq_preparation import PreparedGroqModel, workflow_limits
from app.workflow.schemas import Decomposition


def optimized_limits():
    return workflow_limits().model_copy(
        update={"max_model_calls": 3, "max_reformulations": 0, "timeout_seconds": 240}
    )


class OptimizedGroqModel(PreparedGroqModel):
    context_policy = "lossless_contained_windows_v2"

    def __init__(self, exchange, *, sections, counter, journal=None):
        self.sections, self.counter = sections, counter
        self.measurements = []
        super().__init__(exchange, journal=journal, request_limit=3)

    def transform_prompt(self, prompt, schema):
        transformed, audit = compact_prompt(prompt, schema, self.sections)
        if audit is not None:
            self.context_audit = audit
        body = request_body(transformed, schema, self.settings, reasoning_effort="low")
        measurement = dict(self.counter.measure(body), operation=schema.__name__)
        if measurement["estimated_input_tokens"] > STAGE_INPUT_CAPS[schema.__name__]:
            raise ContextBudgetExceeded("Required evidence exceeds diagnostic context budget")
        self.measurements.append(measurement)
        return transformed

    def validate_response(self, response, schema):
        if schema is Decomposition and len(response.claims) != 1:
            raise ContextBudgetExceeded("Diagnostic admits exactly one atomic claim")

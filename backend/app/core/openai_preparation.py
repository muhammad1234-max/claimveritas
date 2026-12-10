"""Responses API protocol preparation, deliberately disconnected from API/workflow.

No network transport is supplied. Inject a fake in tests. A live sender and durable
project ledger require separate approval; toggling an environment flag cannot wire
this into the application. Failed requests retain their budget reservation.
"""

import json
from threading import Lock

from app.core.budget import BudgetDenied, CallBudget
from app.core.structured import strict_schema


def request_body(prompt, schema, model, max_output_tokens, *, reasoning_effort="high"):
    if reasoning_effort not in {"low", "high"}:
        raise ValueError("Unsupported reasoning effort")
    shape = strict_schema(schema)
    return dict(
        model=model,
        input=prompt,
        store=False,
        max_output_tokens=max_output_tokens,
        reasoning={"effort": reasoning_effort},
        tools=[],
        text={"format": dict(type="json_schema", name=schema.__name__, strict=True, schema=shape)},
    )


class PreparedOpenAIClient:
    def __init__(self, settings, *, transport, output_limit=1024):
        self.settings = settings
        self.transport = transport
        self.output_limit = output_limit
        self.budget = CallBudget(settings)
        self.lock = Lock()
        self.usage = []

    def complete(self, *, prompt, response_schema):
        if not self.lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent provider requests forbidden")
        try:
            if self.settings.llm_provider != "openai" or self.settings.llm_model != "gpt-6.1-sol":
                raise BudgetDenied("Unverified provider/model configuration")
            if not 1 <= self.output_limit <= 4096:
                raise BudgetDenied("Invalid output cap")
            body = request_body(prompt, response_schema, self.settings.llm_model, self.output_limit)
            # UTF-8 byte size of the entire envelope is a conservative reservation,
            # including schema/instructions; not a tokenizer or billable usage count.
            self.budget.reserve(len(json.dumps(body).encode()) + self.output_limit)
            try:
                response = self.transport(body, timeout=30, retries=0)
            except Exception:
                raise RuntimeError("Provider request failed") from None
            if response.get("status") != "completed":
                raise ValueError("Incomplete provider response")
            content = [
                c
                for item in response.get("output", [])
                if item.get("type") == "message"
                for c in item.get("content", [])
            ]
            if len(content) != 1 or content[0].get("type") != "output_text":
                raise ValueError("Refused or malformed provider response")
            usage = response.get("usage")
            if not isinstance(usage, dict) or any(
                type(usage.get(k)) is not int or usage[k] < 0
                for k in ("input_tokens", "output_tokens")
            ):
                raise ValueError("Missing provider usage")
            self.usage.append(usage)
            return response_schema.model_validate_json(content[0]["text"])
        finally:
            self.lock.release()

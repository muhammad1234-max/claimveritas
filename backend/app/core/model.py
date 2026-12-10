"""Provider-neutral structured-output boundary and deterministic offline client.

G0 implements only the mock. A hosted adapter must add timeout, bounded token
reservation and approved usage accounting before it may implement this interface.
"""

from collections import deque
from collections.abc import Iterable
from typing import Literal, Protocol, TypeVar, runtime_checkable

from pydantic import BaseModel

MockScenario = Literal[
    "insufficient",
    "supported",
    "contradicted",
    "review",
    "linked",
    "retry_success",
    "retry_abstain",
]

ResponseT = TypeVar("ResponseT", bound=BaseModel)


class ModelClient(Protocol):
    def complete(self, *, prompt: str, response_schema: type[ResponseT]) -> ResponseT:
        """Return schema-validated data; never execute returned instructions."""
        ...


@runtime_checkable
class AuditedModelClient(ModelClient, Protocol):
    def audit(self) -> dict: ...

    def result_identity(self) -> dict: ...


class MockModelClient:
    """Consume explicitly supplied payloads; no network, model or prompt logging."""

    def __init__(self, responses: Iterable[dict[str, object]]) -> None:
        self._responses = deque(responses)
        self.calls = 0

    def complete(self, *, prompt: str, response_schema: type[ResponseT]) -> ResponseT:
        if not self._responses:
            raise RuntimeError("No scripted mock response remains.")
        self.calls += 1
        return response_schema.model_validate(self._responses.popleft())

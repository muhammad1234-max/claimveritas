"""Synthetic Groq HTTPS server responses for G8-B3. Never sends network traffic."""

import json

from app.core.groq_fake_https import FakeHTTPSReply
from app.core.structured import strict_schema
from app.workflow.groq_preparation import CONTRACTS
from app.workflow.mock import OfflineWorkflowModel
from tests.groq_support import reply


class HTTPSScenario:
    def __init__(self, scenario="supported", *, responses=None, fail_operation=None, status=400):
        self.model = OfflineWorkflowModel(scenario)
        self.responses = iter(responses) if responses is not None else None
        self.fail_operation, self.status = fail_operation, status
        self.requests = []

    def __call__(self, wire):
        body = json.loads(wire)
        fmt = body["response_format"]["json_schema"]
        schema = next(s for s in CONTRACTS if s.__name__ == fmt["name"])
        assert body["model"] == "openai/gpt-oss-120b"
        assert body["reasoning_effort"] == "low"
        assert fmt["strict"] is True and fmt["schema"] == strict_schema(schema)
        assert body["max_completion_tokens"] == 1024 and body["stream"] is False
        assert not set(body) & {"tools", "tool_choice", "input", "store", "logprobs"}
        self.requests.append({"operation": schema.__name__, "wire_bytes": len(wire)})
        if self.fail_operation == schema.__name__:
            return FakeHTTPSReply(
                self.status,
                json.dumps(
                    {
                        "error": {
                            "code": "json_validate_failed",
                            "type": "invalid_request_error",
                            "message": "fixture-secret echoed source and full prompt",
                        }
                    }
                ).encode(),
            )
        if self.responses is not None:
            payload = next(self.responses)
            if isinstance(payload, FakeHTTPSReply):
                return payload
        else:
            payload = self.model.complete(
                prompt=body["messages"][0]["content"], response_schema=schema
            ).model_dump(mode="json")
        return FakeHTTPSReply(200, json.dumps(reply(payload).data).encode())

"""HTTP-shaped Groq fixtures; never import or construct a network client."""

import json
import time
from collections import deque
from contextlib import contextmanager

from app.core.config import Settings
from app.core.groq import GroqClient, GroqReply
from tests.workflow_support import SyntheticTools


def groq_settings(model="openai/gpt-oss-120b", **overrides):
    values = dict(
        llm_provider="groq",
        llm_model=model,
        groq_api_key="fake-groq-unit-key",
        llm_api_key="fake-openai-unit-key",
        live_llm_enabled=False,
        llm_max_calls=10,
        llm_max_total_tokens=300000,
        llm_max_tokens_per_call=32768,
        llm_max_input_tokens=30000,
        llm_max_output_tokens=1024,
    )
    values.update(overrides)
    return Settings(_env_file=None, **values)


def reply(payload, model="openai/gpt-oss-120b", **changes):
    data = dict(
        object="chat.completion",
        model=model,
        choices=[
            dict(
                index=0,
                finish_reason="stop",
                message={"role": "assistant", "content": json.dumps(payload)},
            )
        ],
        usage=dict(prompt_tokens=100, completion_tokens=40, total_tokens=140),
    )
    data.update(changes)
    return GroqReply(200, data)


class FakeGroqTransport:
    def __init__(self, responses):
        self.responses = deque(responses)
        self.requests = []

    def __call__(self, body, **options):
        self.requests.append((body, options))
        return self.responses.popleft()


def block(*args, **kwargs):
    time.sleep(60)


@contextmanager
def blocked_groq_factory():
    yield GroqClient(groq_settings(), transport=block, offline=True), SyntheticTools()

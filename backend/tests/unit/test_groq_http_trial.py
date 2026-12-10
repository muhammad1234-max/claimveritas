"""No network: fake HTTPS connections and fake process contexts only."""

import json
import ssl
from concurrent.futures import ThreadPoolExecutor

import pytest
from pydantic import SecretStr

from app.core.budget import BudgetDenied
from app.core.groq import GroqClient, ProviderError, request_body
from app.core.groq_http import ENDPOINT, GroqHTTPTransport
from app.core.groq_trial import (
    CLAIM,
    PROMPT,
    _worker,
    execute_once,
    prepare,
    reserve,
    trial_settings,
)
from app.workflow.schemas import Decomposition
from tests.groq_support import reply
from tests.workflow_support import decomposition


class FakeResponse:
    def __init__(self, status=200, raw=None, headers=None):
        self.status = status
        self.raw = raw if raw is not None else json.dumps(reply(decomposition(CLAIM)).data).encode()
        self.headers = headers or {"Content-Type": "application/json", "Retry-After": "2"}
        self.reads = 0

    def getheaders(self):
        return list(self.headers.items())

    def getheader(self, name, default=None):
        return self.headers.get(name, default)

    def read1(self, limit):
        self.reads += 1
        value, self.raw = self.raw[:limit], self.raw[limit:]
        return value


class FakeConnection:
    def __init__(self, response=None):
        self.response = response or FakeResponse()
        self.sock = self
        self.requests = []
        self.closed = False
        self.timeouts = []

    def set_debuglevel(self, level):
        assert level == 0

    def connect(self):
        pass

    def settimeout(self, value):
        self.timeouts.append(value)

    def request(self, method, path, body, headers):
        assert headers["Authorization"] == "Bearer fixture-private-key"
        assert headers["Accept-Encoding"] == "identity"
        self.requests.append((method, path, json.loads(body)))

    def getresponse(self):
        return self.response

    def close(self):
        self.closed = True


def setup(tmp_path, response=None, clock=None):
    (tmp_path / ".env").write_text("GROQ_API_KEY=fixture-private-key\nLIVE_LLM_ENABLED=false\n")
    settings = trial_settings(tmp_path)
    connection = FakeConnection(response)

    def factory(host, port, timeout, context):
        assert host == "api.groq.com" and port == 443
        assert 0 < timeout <= 15
        assert context.check_hostname and context.verify_mode == ssl.CERT_REQUIRED
        return connection

    options = dict(connection_factory=factory)
    if clock is not None:
        options["clock"] = clock
    return settings, connection, GroqHTTPTransport(**options)


def test_https_transport_with_existing_schema_adapter_and_single_use(tmp_path):
    settings, connection, transport = setup(tmp_path)
    client = GroqClient(settings, transport=transport)
    assert client.complete(prompt=PROMPT, response_schema=Decomposition).claims[0].text == CLAIM
    assert len(connection.requests) == 1 and connection.closed
    assert connection.requests[0][:2] == ("POST", "/openai/v1/chat/completions")
    assert all(0 < t <= 15 for t in connection.timeouts)
    assert client.records[0]["token_usage"]["total_tokens"] == 140
    assert "fixture-private-key" not in json.dumps(client.records)
    with pytest.raises(BudgetDenied):
        transport({}, url=ENDPOINT, api_key=settings.groq_api_key, timeout=15, retries=0)


@pytest.mark.parametrize("status", [301, 302, 307, 400, 401, 403, 429, 500, 503])
def test_no_redirect_retry_or_raw_error_retention(tmp_path, status):
    response = FakeResponse(status, b"private echoed credential")
    s, c, t = setup(tmp_path, response)
    with pytest.raises(ProviderError):
        GroqClient(s, transport=t).complete(prompt=PROMPT, response_schema=Decomposition)
    assert len(c.requests) == 1 and c.closed
    assert response.reads == 0 if status < 400 else response.reads > 0


@pytest.mark.parametrize(
    "overrides",
    [
        dict(url="https://evil.invalid"),
        dict(retries=1),
        dict(timeout=16),
        dict(api_key=None),
        dict(api_key=SecretStr("bad\r\nheader")),
    ],
)
def test_transport_preflight_blocks_network(tmp_path, overrides):
    s, c, t = setup(tmp_path)
    options = dict(url=ENDPOINT, retries=0, timeout=15, api_key=s.groq_api_key)
    options.update(overrides)
    with pytest.raises(BudgetDenied):
        t(request_body(PROMPT, Decomposition, s), **options)
    assert not c.requests


@pytest.mark.parametrize(
    "raw,headers",
    [
        (b"x" * 65537, None),
        (b"not json", None),
        (b'{"object":1,"object":2}', None),
        (b"{}", {"Content-Type": "text/html"}),
        (b"{}", {"Content-Type": "application/json", "Content-Encoding": "gzip"}),
    ],
)
def test_bounded_and_malformed_responses_fail_safely(tmp_path, raw, headers):
    s, c, t = setup(tmp_path, FakeResponse(raw=raw, headers=headers))
    with pytest.raises(ProviderError) as error:
        GroqClient(s, transport=t).complete(prompt=PROMPT, response_schema=Decomposition)
    assert "not json" not in str(error.value) and c.closed


def test_transport_deadline_and_exception_sanitization(tmp_path):
    values = iter([0, 20])
    s, c, t = setup(tmp_path, clock=lambda: next(values))
    with pytest.raises(TimeoutError):
        t(
            request_body(PROMPT, Decomposition, s),
            url=ENDPOINT,
            api_key=s.groq_api_key,
            timeout=15,
            retries=0,
        )
    assert not c.requests

    def fail(*args, **kwargs):
        raise OSError("fixture-private-key")

    client = GroqClient(s, transport=GroqHTTPTransport(connection_factory=fail))
    with pytest.raises(ProviderError) as error:
        client.complete(prompt=PROMPT, response_schema=Decomposition)
    assert "fixture-private-key" not in str(error.value)


def test_dry_run_loads_key_without_enabling_app_or_reserving_request(tmp_path):
    s, _, _ = setup(tmp_path)
    plan = prepare(tmp_path)
    assert plan["key_configured"] and plan["max_requests"] == 1
    assert plan["input_reserved"] + plan["max_output_tokens"] <= 4096
    assert "fixture-private-key" not in json.dumps(plan)
    assert "false" in (tmp_path / ".env").read_text()
    assert not (tmp_path / "artifacts/groq-trial").exists()
    assert s.llm_max_calls == 1 and s.llm_max_retries == 0


def test_oversize_or_tools_request_cannot_dispatch(tmp_path):
    s, c, t = setup(tmp_path)
    body = request_body("x" * 5000, Decomposition, s)
    with pytest.raises(BudgetDenied):
        t(body, url=ENDPOINT, api_key=s.groq_api_key, timeout=15, retries=0)
    body = request_body(PROMPT, Decomposition, s)
    body["tools"] = []
    with pytest.raises(BudgetDenied):
        t(body, url=ENDPOINT, api_key=s.groq_api_key, timeout=15, retries=0)
    assert not c.requests


def test_reservation_is_exclusive_durable_and_not_refunded(tmp_path):
    path = tmp_path / "initial-reservation.json"

    def attempt(_):
        try:
            reserve(path, {"synthetic": True})
            return True
        except FileExistsError:
            return False

    with ThreadPoolExecutor(max_workers=8) as pool:
        assert sum(pool.map(attempt, range(16))) == 1
    assert json.loads(path.read_text())["status"] == "reserved_may_have_dispatched"


def test_worker_preserves_mapping_and_never_returns_bad_generated_content(tmp_path, monkeypatch):
    import app.core.groq_trial as trial

    s, c, transport = setup(tmp_path)
    c.response = FakeResponse(raw=json.dumps(reply(decomposition("other claim")).data).encode())
    monkeypatch.setattr(trial, "GroqHTTPTransport", lambda: transport)

    class Pipe:
        def send(self, value):
            self.value = value

        def close(self):
            pass

    pipe = Pipe()
    _worker(pipe, tmp_path)
    assert pipe.value["status"] == "failed"
    assert "other claim" not in json.dumps(pipe.value)
    assert pipe.value["provider_usage"]["input_tokens"] == 100


def test_trial_parent_hard_deadline_leaves_immutable_reservation(tmp_path, monkeypatch):
    import app.core.groq_trial as trial

    setup(tmp_path)

    class Pipe:
        def poll(self, timeout):
            assert 0 <= timeout <= 20
            return False

        def close(self):
            pass

    class Process:
        pid = 123
        terminated = False

        def start(self):
            pass

        def join(self, timeout):
            pass

        def is_alive(self):
            return not self.terminated

        def terminate(self):
            self.terminated = True

        def kill(self):
            self.terminated = True

    process = Process()

    class Context:
        def Pipe(self, duplex):
            return Pipe(), Pipe()

        def Process(self, **kwargs):
            return process

    monkeypatch.setattr(trial.multiprocessing, "get_context", lambda *a: Context())
    result = execute_once(tmp_path)
    assert result["status"] == "failed_or_unknown" and process.terminated
    with pytest.raises(FileExistsError):
        execute_once(tmp_path)

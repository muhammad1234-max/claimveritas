"""In-memory HTTPS exchange through the production serializer/parser; no network factory."""

from dataclasses import dataclass, field
from threading import Lock

from pydantic import SecretStr

from app.core.budget import BudgetDenied
from app.core.groq_http import GroqHTTPTransport


@dataclass(frozen=True)
class FakeHTTPSReply:
    status: int
    body: bytes = field(repr=False)
    headers: dict = field(default_factory=lambda: {"Content-Type": "application/json"}, repr=False)


class OfflineGroqHTTPS:
    """Serial bounded exchanges. Callback receives only request bytes, never credentials/headers."""

    def __init__(self, exchange, *, max_requests=6, max_request_bytes=28160):
        if not callable(exchange):
            raise ValueError("Offline exchange callback required")
        if type(max_requests) is not int or not 1 <= max_requests <= 26:
            raise ValueError("Invalid offline request count")
        self.exchange = exchange
        self.max_requests = max_requests
        self.max_request_bytes = max_request_bytes
        self.calls = 0
        self.lock = Lock()

    def __call__(self, body, *, api_key, **options):
        if api_key is not None:
            raise BudgetDenied("Offline HTTPS must never receive a configured credential")
        if not self.lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent offline exchanges forbidden")
        try:
            if self.calls >= self.max_requests:
                raise BudgetDenied("Offline exchange limit exhausted")
            self.calls += 1
            exchange = self.exchange

            class Response:
                def __init__(self, reply):
                    if not isinstance(reply, FakeHTTPSReply):
                        raise ValueError("Fake HTTPS reply required")
                    self.status, self.raw, self.headers = reply.status, reply.body, reply.headers

                def getheaders(self):
                    return list(self.headers.items())

                def getheader(self, name, default=None):
                    return self.headers.get(name, default)

                def read1(self, limit):
                    value, self.raw = self.raw[:limit], self.raw[limit:]
                    return value

            class Connection:
                sock = None

                def set_debuglevel(self, level):
                    if level != 0:
                        raise ValueError("Debug logging forbidden")

                def connect(self):
                    pass

                def request(self, method, path, body, headers):
                    if method != "POST" or path != "/openai/v1/chat/completions":
                        raise ValueError("Unexpected offline endpoint")
                    self.response = Response(exchange(body))

                def getresponse(self):
                    return self.response

                def close(self):
                    pass

            def factory(host, **kwargs):
                if host != "api.groq.com":
                    raise ValueError("Unexpected offline host")
                return Connection()

            sender = GroqHTTPTransport(
                connection_factory=factory, max_request_bytes=self.max_request_bytes
            )
            return sender(body, api_key=SecretStr("offline-https-fixture-key"), **options)
        finally:
            self.lock.release()

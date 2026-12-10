"""Single-use HTTPS transport. No connection occurs until explicitly called.

The trial runner adds a process-wide deadline (also bounds DNS resolution).
No proxy environment, redirects, SDK retry mechanism or payload logging is used.
"""

import http.client
import json
import math
import ssl
import time
from threading import Lock

from pydantic import SecretStr

from app.core.budget import BudgetDenied
from app.core.groq import MODELS, GroqReply, ProviderError, _json_pairs, rate_headers
from app.core.provider_diagnostics import error_fields

ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"


class GroqHTTPTransport:
    def __init__(
        self,
        *,
        connection_factory=http.client.HTTPSConnection,
        clock=time.monotonic,
        max_request_bytes=4096,
    ):
        if type(max_request_bytes) is not int or not 1 <= max_request_bytes <= 32768:
            raise ValueError("Bounded HTTP request size required")
        self.max_request_bytes = max_request_bytes
        self.factory = connection_factory
        self.clock = clock
        self.used = False
        self.absolute_deadline = None
        self.lock = Lock()

    def bind_deadline(self, deadline):
        if self.used or type(deadline) not in (int, float) or not math.isfinite(deadline):
            raise BudgetDenied("Invalid external HTTP deadline")
        self.absolute_deadline = deadline

    def __call__(self, body, *, url, api_key, timeout, retries):
        if not self.lock.acquire(blocking=False):
            raise BudgetDenied("Concurrent HTTP calls forbidden")
        connection = None
        try:
            if self.used:
                raise BudgetDenied("Initial HTTP transport already consumed")
            if url != ENDPOINT or type(retries) is not int or retries != 0:
                raise BudgetDenied("Unapproved endpoint or retries")
            if not 0 < timeout <= 15:
                raise BudgetDenied("HTTP timeout must be at most 15 seconds")
            if not isinstance(api_key, SecretStr):
                raise BudgetDenied("Private Groq credential required")
            key = api_key.get_secret_value()
            if not key or len(key) > 512 or any(ord(c) < 33 or ord(c) > 126 for c in key):
                raise BudgetDenied("Invalid private credential")
            if (
                not isinstance(body, dict)
                or body.get("model") not in MODELS
                or not 512 <= body.get("max_completion_tokens", 0) <= 1024
                or body.get("stream") is not False
                or set(body)
                != {
                    "model",
                    "messages",
                    "max_completion_tokens",
                    "reasoning_effort",
                    "stream",
                    "response_format",
                }
                or body.get("response_format", {}).get("json_schema", {}).get("strict") is not True
            ):
                raise BudgetDenied("Unapproved initial request shape")
            payload = json.dumps(body, ensure_ascii=True, allow_nan=False).encode()
            if len(payload) > self.max_request_bytes:
                raise BudgetDenied("Initial HTTP payload too large")
            self.used = True  # uncertain failures consume the attempt, too
            deadline = self.clock() + timeout
            if self.absolute_deadline is not None:
                deadline = min(deadline, self.absolute_deadline)

            def remaining():
                seconds = deadline - self.clock()
                if seconds <= 0:
                    raise TimeoutError()
                if connection and connection.sock:
                    connection.sock.settimeout(seconds)
                return seconds

            try:
                connection = self.factory(
                    "api.groq.com",
                    port=443,
                    timeout=remaining(),
                    context=ssl.create_default_context(),
                )
                connection.set_debuglevel(0)
                connection.connect()
                remaining()
                connection.request(
                    "POST",
                    "/openai/v1/chat/completions",
                    body=payload,
                    headers={
                        "Authorization": "Bearer " + key,
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                        "Accept-Encoding": "identity",
                    },
                )
                remaining()
                response = connection.getresponse()
                headers = rate_headers(dict(response.getheaders()))
                # Never follow redirects. Read only bounded JSON errors, retain no raw text.
                if response.status != 200:
                    diagnostic = {"body_status": "unrecognized"}
                    if 400 <= response.status <= 599:
                        diagnostic = self._error(response, remaining)
                    return GroqReply(response.status, None, headers, diagnostic)
                if response.getheader("Content-Encoding", "identity") != "identity":
                    raise ProviderError("invalid_envelope")
                if "application/json" not in response.getheader("Content-Type", "").lower():
                    raise ProviderError("invalid_envelope")
                chunks, size = [], 0
                while True:
                    remaining()
                    chunk = response.read1(min(8192, 65537 - size))
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > 65536:
                        raise ProviderError("output_size")
                    chunks.append(chunk)
                remaining()
                data = json.loads(
                    b"".join(chunks),
                    object_pairs_hook=_json_pairs,
                    parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
                )
                return GroqReply(200, data, headers)
            except TimeoutError:
                raise TimeoutError("Groq HTTP deadline exceeded") from None
            except ProviderError:
                raise
            except Exception:
                raise ProviderError("transport_failure") from None
        finally:
            if connection is not None:
                try:
                    connection.close()
                except Exception:
                    pass
            self.lock.release()

    @staticmethod
    def _error(response, remaining):
        try:
            if response.getheader("Content-Encoding", "identity") != "identity":
                return {"body_status": "unexpected_encoding"}
            if "application/json" not in response.getheader("Content-Type", "").lower():
                return {"body_status": "unexpected_content_type"}
            chunks, size = [], 0
            while True:
                remaining()
                chunk = response.read1(min(1024, 4097 - size))
                if not chunk:
                    break
                size += len(chunk)
                if size > 4096:
                    return {"body_status": "oversize"}
                chunks.append(chunk)
            remaining()
            try:
                payload = json.loads(
                    b"".join(chunks),
                    object_pairs_hook=_json_pairs,
                    parse_constant=lambda _: (_ for _ in ()).throw(ValueError()),
                )
            except (ValueError, UnicodeError, RecursionError):
                return {"body_status": "malformed"}
            return error_fields(payload)
        except Exception:
            # Preserve the known HTTP status even if diagnostics time out/fail.
            return {"body_status": "read_failure"}

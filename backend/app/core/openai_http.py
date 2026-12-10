"""Fixed-origin bounded Responses transport under explicit application admission.

Tests inject in-memory connections. Constructing/importing this class performs no
network access. Any live caller still needs an independently approved spend guard.
"""

import http.client
import json
import time

from pydantic import SecretStr


class OpenAIHTTPTransport:
    def __init__(
        self,
        key: SecretStr,
        *,
        connection_factory=None,
        max_timeout_seconds=15,
        max_request_bytes=24064,
    ):
        if max_timeout_seconds not in (15, 45):
            raise ValueError("Unapproved HTTP deadline")
        if type(max_request_bytes) is not int or not 1 <= max_request_bytes <= 57440:
            raise ValueError("Invalid request byte ceiling")
        self.max_request_bytes = max_request_bytes
        self.max_timeout_seconds = max_timeout_seconds
        self._key = key
        self._connection_factory = connection_factory or http.client.HTTPSConnection
        self.deadline = None
        self.rate_limits = {}

    def bind_deadline(self, deadline):
        self.deadline = deadline

    def __call__(self, body, *, timeout, retries):
        if (
            retries != 0
            or not 0 < timeout <= self.max_timeout_seconds
            or not self._key.get_secret_value()
        ):
            raise ValueError("Invalid Responses transport limits")
        deadline = min(self.deadline or float("inf"), time.monotonic() + timeout)

        def remaining():
            allowance = deadline - time.monotonic()
            if allowance <= 0:
                raise TimeoutError("Responses deadline")
            return allowance

        wire = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode()
        if len(wire) > self.max_request_bytes:
            raise ValueError("Responses request size limit")
        connection = self._connection_factory("api.openai.com", timeout=remaining())
        try:
            connection.connect()
            connection.sock.settimeout(remaining())
            connection.request(
                "POST",
                "/v1/responses",
                body=wire,
                headers={
                    "Authorization": "Bearer " + self._key.get_secret_value(),
                    "Content-Type": "application/json",
                },
            )
            connection.sock.settimeout(remaining())
            response = connection.getresponse()
            self.rate_limits = {}
            getter = getattr(response, "getheader", None)
            if getter:
                for name in (
                    "limit-requests",
                    "remaining-requests",
                    "limit-tokens",
                    "remaining-tokens",
                ):
                    value = getter("x-ratelimit-" + name)
                    if (
                        isinstance(value, str)
                        and value.isascii()
                        and value.isdigit()
                        and len(value) <= 12
                    ):
                        self.rate_limits[name] = int(value)
            connection.sock.settimeout(remaining())
            raw = response.read(65537)
            remaining()
            if len(raw) > 65536:
                raise ValueError("Responses body size limit")
            # Never retain provider error messages, raw bodies or authorization.
            if response.status != 200:
                return response.status, {}
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError("Responses envelope must be an object")
            return response.status, data
        except TimeoutError:
            raise TimeoutError("Responses deadline") from None
        except Exception:
            raise ValueError("Responses transport failed") from None
        finally:
            connection.close()

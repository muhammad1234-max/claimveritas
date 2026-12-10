import socket

import pytest
from fastapi.testclient import TestClient
from pytest_socket import SocketConnectBlockedError

from app.main import create_app

# Windows asyncio needs a loopback socketpair for its internal wake-up pipe.
# HTTP uses TestClient's in-memory ASGI transport; non-loopback connects stay blocked.
pytestmark = pytest.mark.allow_hosts(["127.0.0.1", "::1"])


def test_health_and_openapi_without_services():
    with TestClient(create_app()) as client:
        assert client.get("/api/v1/health").json() == {"status": "ok", "stage": "G0"}
        schema = client.get("/openapi.json").json()
        assert "/api/v1/verify" in schema["paths"]
        assert "RunResponse" in schema["components"]["schemas"]


def test_validation_does_not_echo_input():
    with TestClient(create_app()) as client:
        response = client.post("/api/v1/verify", json={"text": "a" * 1501})
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "INVALID_INPUT"
        assert "a" * 1501 not in response.text


def test_workflow_dependency_errors_are_sanitized():
    def unavailable():
        raise RuntimeError("private-db-error")

    with TestClient(
        create_app(service_factory=unavailable), raise_server_exceptions=False
    ) as client:
        response = client.post("/api/v1/verify", json={"text": "Synthetic claim"})
        assert response.status_code == 500
        assert response.json()["error"]["code"] == "INTERNAL_ERROR"
        assert "private-db-error" not in response.text
        assert client.get("/missing").status_code == 404
        assert client.post("/api/v1/health").json()["error"]["code"] == "METHOD_NOT_ALLOWED"
        assert client.get("/api/v1/runs/not-a-uuid").status_code == 422


def test_external_network_is_blocked():
    with (
        socket.socket() as connection,
        pytest.warns(UserWarning, match="203.0.113.1"),
        pytest.raises(SocketConnectBlockedError),
    ):
        connection.connect(("203.0.113.1", 443))


def test_unexpected_errors_do_not_expose_exception_details():
    app = create_app()

    @app.get("/test-error", include_in_schema=False)
    def failing_route():
        raise RuntimeError("SENSITIVE-TEST-VALUE")

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/test-error")
        assert response.status_code == 500
        assert response.json()["error"]["code"] == "INTERNAL_ERROR"
        assert "SENSITIVE-TEST-VALUE" not in response.text

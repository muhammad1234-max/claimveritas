"""The local explorer routes: off by default, local only, and never an export."""

import pytest
from fastapi.testclient import TestClient

from app.api.dev_retrieval import SWITCH, explorer_enabled
from app.domains.karachi_property.retrieval.store import IndexUnavailable
from app.main import create_app

# Windows asyncio needs a loopback socketpair. No outside connection is allowed.
pytestmark = pytest.mark.allow_hosts(["127.0.0.1", "::1"])
URL = "/api/v1/dev/retrieval"
HOSTED = "postgresql://database.example/x"


class FakeExplorer:
    def status(self):
        return {"meaning_search": "ready"}

    def search(self, query, changes):
        return {"query": query, "changes": changes, "citation_records": [{"provision_id": "a:s1"}]}

    def inspect(self, provision_id):
        return {"provision_id": provision_id}


def client(factory=FakeExplorer, host="127.0.0.1"):
    return TestClient(create_app(explorer_factory=factory), client=(host, 5000))


def test_the_routes_do_not_exist_unless_switched_on():
    http = TestClient(create_app())
    assert http.get(f"{URL}/status").status_code == 404
    assert http.post(f"{URL}/search", json={"query": "rent"}).status_code == 404


@pytest.mark.parametrize(
    ("environ", "expected"),
    [
        ({}, False),
        ({SWITCH: "0"}, False),
        ({SWITCH: "1"}, True),
        (
            {SWITCH: "1", "CLAIMVERITAS_ENV": "production", "DATABASE_URL": "postgresql://h/x"},
            False,
        ),
        ({SWITCH: "1", "CLAIMVERITAS_ENV": "nonsense"}, False),
    ],
)
def test_the_switch_never_works_with_a_hosted_database(environ, expected):
    assert explorer_enabled(environ) is expected


def test_other_computers_are_refused():
    http = client(host="10.0.0.8")
    assert http.get(f"{URL}/status").status_code == 404
    assert http.post(f"{URL}/search", json={"query": "rent"}).status_code == 404


def test_the_routes_are_not_in_the_public_contract():
    paths = create_app(explorer_factory=FakeExplorer).openapi()["paths"]
    assert not [p for p in paths if "retrieval" in p]


def test_a_provision_opens_only_after_a_search_found_it():
    http = client()
    assert http.get(f"{URL}/provisions/a:s1").status_code == 404
    found = http.post(f"{URL}/search", json={"query": "rent", "top_k": 5}).json()
    assert found["changes"]["top_k"] == 5 and found["changes"]["mode"] == "hybrid"
    assert http.get(f"{URL}/provisions/a:s1").json() == {"provision_id": "a:s1"}
    assert http.get(f"{URL}/provisions/a:s2").status_code == 404


@pytest.mark.parametrize(
    "body",
    [{}, {"query": ""}, {"query": "x" * 1001}, {"query": "x", "top_k": 500},
     {"query": "x", "reference_hops": 5}, {"query": "x", "unknown": 1}],
)  # fmt: skip
def test_bad_input_is_refused_without_repeating_it(body):
    answer = client().post(f"{URL}/search", json=body)
    assert answer.status_code == 422
    assert answer.json()["error"]["code"] == "INVALID_INPUT"


def test_a_missing_index_gives_a_plain_message():
    def broken():
        raise IndexUnavailable("secret detail")

    answer = client(broken).get(f"{URL}/status")
    assert answer.status_code == 503 and "secret" not in answer.text
    assert "legal_index.py" in answer.json()["error"]["message"]


def test_only_known_systems_can_be_chosen():
    http = client()
    for system in ("phase_2a", "improved", "signals", "laws_in_parallel", "planner"):
        body = {"query": "rent", "system": system}
        assert http.post(f"{URL}/search", json=body).json()["changes"]["system"] == system
    assert http.post(f"{URL}/search", json={"query": "rent"}).json()["changes"]["system"] == (
        "phase_2a"
    )
    for body in ({"system": "other"}, {"weights": []}, {"planner_key": "x"}):
        assert http.post(f"{URL}/search", json={"query": "rent", **body}).status_code == 422

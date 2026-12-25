"""HTTP contract for the zoning routes, with the real dataset and no database."""

import json
import logging

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.api.domain_routes import LookupLimit
from app.domains.karachi_property.zoning.repository import ZoningDataUnavailable
from app.domains.karachi_property.zoning.service import ZoningService
from app.domains.registry import get_domain, list_domains
from app.main import create_app
from tests.zoning_support import dataset

# Windows asyncio needs a loopback socketpair. No outside connection is allowed.
pytestmark = pytest.mark.allow_hosts(["127.0.0.1", "::1"])
LOOKUP = "/api/v1/karachi/zoning/lookup"


class MemoryZoning(ZoningService):
    def __init__(self):
        super().__init__(None)

    def dataset(self):
        return dataset()


def client(zoning=MemoryZoning):
    return TestClient(create_app(zoning), raise_server_exceptions=False)


def test_karachi_property_is_the_only_domain():
    assert [domain.identifier for domain in list_domains()] == ["karachi_property"]
    assert isinstance(get_domain("karachi_property").service("zoning", None), ZoningService)
    body = client().get("/api/v1/domains").json()
    assert body["domains"][0]["capabilities"] == ["zoning_lookup"]


def test_options_come_from_the_dataset_and_every_example_runs():
    with client() as http:
        options = http.get("/api/v1/karachi/zoning/options").json()
        assert len(options["roads"]) == options["coverage"]["roads"] == 26
        assert {item["value"] for item in options["authorities"]} == {
            "sbca", "cantonment", "dha", "site", "other_agency", "unknown",
        }  # fmt: skip
        outcomes = {
            example["id"]: http.post(LOOKUP, json=example["request"]).json()["outcome"]
            for example in options["examples"]
        }
    assert outcomes == {
        "commercial-200": "RULE_FOUND",
        "house-250": "RULE_FOUND",
        "house-height-240": "SOURCE_CONFLICT",
        "old-city-shop": "RULE_FOUND",
        "industrial-800": "SOURCE_CONFLICT",
        "amenity-shops": "RULE_FOUND",
        "tariq-road": "RULE_FOUND",
        "dha-commercial": "OUTSIDE_COVERAGE",
    }


def test_lookup_returns_decimals_as_text_and_is_not_cached():
    response = client().post(
        LOOKUP,
        json={
            "investigation": "building_limits",
            "authority": "sbca",
            "special_area": "none",
            "classification": "commercial",
            "plot_area": 1800,
            "plot_area_unit": "sq_ft",
        },
    )
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json()["normalized_inputs"]["plot_area_sq_yd"] == "200"


def test_ready_with_a_dataset_and_unknown_routes():
    with client() as http:
        assert http.get("/api/v1/ready").json() == {"status": "ok"}
        for old in ("investigate", "verify", "mode", "presentation/art11"):
            assert http.get(f"/api/v1/{old}").status_code == 404
        assert http.get(LOOKUP).json()["error"]["code"] == "METHOD_NOT_ALLOWED"


def test_records_can_be_read_by_id():
    with client() as http:
        rule = http.get("/api/v1/karachi/zoning/rules/kbtpr-18-4.1.1")
        assert rule.json()["citation"]["pdf_page"] == 250
        source = http.get("/api/v1/karachi/zoning/sources/kbtpr-2002-sbca-scan").json()
        assert source["page_count"] == 390 and 344 in source["verified_pages"]
        for path in ("rules/nope", "sources/nope", "rules/BAD%20ID"):
            missing = http.get(f"/api/v1/karachi/zoning/{path}")
            assert missing.status_code == 404
            assert missing.json()["error"]["code"] == "NOT_FOUND"


def test_new_areas_and_plot_types_reach_the_options():
    options = client().get("/api/v1/karachi/zoning/options").json()
    assert [item["value"] for item in options["special_areas"]] == [
        "none", "old_city", "clifton_high_density", "other_high_density", "katchi_abadi", "unknown",
    ]  # fmt: skip
    assert [item["value"] for item in options["old_city_zones"]] == [*"ABCDE", "unknown"]
    assert "residential_cum_commercial" in {c["value"] for c in options["classifications"]}


def test_sources_overview_is_counted_from_the_dataset():
    response = client().get("/api/v1/karachi/zoning/sources")
    body, data = response.json(), dataset()
    totals = body["totals"]
    assert totals["rules_in_use"] == len(data.live_rules)
    assert totals["rules_in_use"] + totals["rules_replaced"] == len(data.rules)
    assert totals["unresolved_conflicts"] == len(body["open_questions"]) > 0
    documents = [d for instrument in body["instruments"] for d in instrument["documents"]]
    assert totals["source_documents"] == len(documents) == len(data.documents)
    assert sum(d["rules_in_use"] for d in documents) == len(data.live_rules)
    missing = [item for item in body["searches"] if item["outcome"] == "UNAVAILABLE"]
    assert totals["documents_not_found"] == len(missing) > 0
    for word in ("score", "accuracy", "trust", "samples/", "research/", "D:\\"):
        assert word not in response.text


def test_a_replaced_rule_says_so():
    path = "/api/v1/karachi/zoning/rules/"
    with client() as http:
        old = http.get(path + "kbtpr-25-3.1-121-299").json()
        new = http.get(path + "kbtpr-2023-25-3.1-121-299").json()
    assert "January 2023" in old["replaced_by"] and new["replaced_by"] is None
    assert {note["status"] for note in new["conditions"]} == {"NOT_EVALUATED"}


@pytest.mark.parametrize(
    "body", [{}, {"investigation": "road", "cnic": "secret-text"}, {"investigation": "x"}, []]
)
def test_invalid_input_is_not_echoed(body):
    response = client().post(LOOKUP, json=body)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_INPUT"
    assert "secret-text" not in response.text


@pytest.mark.parametrize(
    "error", [ZoningDataUnavailable(), OperationalError("select private", {}, Exception("dsn"))]
)
def test_missing_data_is_a_clear_503(error):
    def broken():
        raise error

    http = client(broken)
    assert http.get("/api/v1/health").status_code == 200
    assert http.get("/api/v1/ready").status_code == 503
    response = http.get("/api/v1/karachi/zoning/options")
    assert response.status_code == 503
    assert "zoning_db.py import" in response.json()["error"]["message"]
    assert "private" not in response.text


def test_lookup_text_is_never_logged(caplog):
    with caplog.at_level(logging.DEBUG):
        client().post(
            LOOKUP,
            json={"investigation": "road", "authority": "sbca", "road_name": "Private Lane 77"},
        )
    assert "Private Lane 77" not in caplog.text


def test_limit_refuses_then_recovers():
    now = [0.0]
    limit = LookupLimit(limit=2, window=60, clock=lambda: now[0])
    limit.take()
    limit.take()
    with pytest.raises(HTTPException) as refused:
        limit.take()
    assert refused.value.status_code == 429 and refused.value.headers["Retry-After"] == "60"
    now[0] = 60
    limit.take()


def test_limit_reaches_the_client_as_429(monkeypatch):
    monkeypatch.setattr("app.api.domain_routes.LookupLimit.take", _refuse)
    response = client().post(LOOKUP, json={"investigation": "road"})
    assert response.status_code == 429
    assert response.headers["retry-after"] == "7"
    assert "Too many checks" in response.json()["error"]["message"]


def _refuse(_self):
    raise HTTPException(429, detail="ZONING_RATE_LIMIT", headers={"Retry-After": "7"})


def test_openapi_lists_the_public_routes():
    schema = client().get("/openapi.json").json()
    assert set(schema["paths"]) == {
        "/api/v1/health",
        "/api/v1/ready",
        "/api/v1/domains",
        "/api/v1/karachi/zoning/options",
        "/api/v1/karachi/zoning/lookup",
        "/api/v1/karachi/zoning/rules/{rule_id}",
        "/api/v1/karachi/zoning/sources",
        "/api/v1/karachi/zoning/sources/{source_id}",
    }
    assert "OUTSIDE_COVERAGE" in json.dumps(schema["components"]["schemas"]["Outcome"])

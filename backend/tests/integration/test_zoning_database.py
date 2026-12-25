"""Migrations 0005 and 0006, the importer and the repository on real PostgreSQL."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.domains.karachi_property.schemas import LookupRequest
from app.domains.karachi_property.zoning.evaluator import evaluate
from app.domains.karachi_property.zoning.importer import (
    DatasetError,
    import_dataset,
    load_dataset,
)
from app.domains.karachi_property.zoning.repository import (
    ZoningDataUnavailable,
    load_active_dataset,
)
from app.domains.karachi_property.zoning.service import EXAMPLES, ZoningService
from app.main import create_app
from tests.integration.database_support import disposable_database, migrate
from tests.zoning_support import DATA, dataset, write_dataset

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]


@pytest.fixture
def database():
    with disposable_database() as (engine, target):
        yield engine, target


def tables(engine):
    with engine.connect() as connection:
        return set(
            connection.execute(
                text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")
            ).scalars()
        )


def test_migration_adds_only_new_tables_and_reverses(database):
    engine, target = database
    after = tables(engine)
    import_dataset(engine, load_dataset(DATA))
    migrate(target, "0004_workflow_runs", down=True)
    before = tables(engine)
    added = after - before
    assert before < after
    assert len([t for t in added if not t.startswith("corpus_")]) == 11
    assert {"runs", "sections", "documents"} <= before
    migrate(target)
    assert tables(engine) == after


def test_import_is_idempotent_and_the_database_gives_the_same_answers(database):
    engine, _target = database
    with engine.connect() as connection, pytest.raises(ZoningDataUnavailable):
        load_active_dataset(connection)
    loaded = load_dataset(DATA)
    assert import_dataset(engine, loaded)["status"] == "imported"
    assert import_dataset(engine, loaded)["status"] == "unchanged"
    with engine.connect() as connection:
        assert connection.execute(text("SELECT count(*) FROM zoning_datasets")).scalar_one() == 1
        assert connection.execute(text("SELECT count(*) FROM zoning_roads")).scalar_one() == 26
        stored = load_active_dataset(connection)
    assert {rule.id: rule for rule in stored.rules} == {rule.id: rule for rule in dataset().rules}
    assert stored.roads == dataset().roads
    service = ZoningService(engine)
    for _id, _label, request in EXAMPLES:
        body = LookupRequest(**request)
        assert service.lookup(body).outcome == evaluate(body, dataset()).outcome
    with TestClient(create_app(zoning_factory=lambda: service)) as http:
        options = http.get("/api/v1/karachi/zoning/options").json()
        assert options["dataset_version"] == stored.version


def _search_record(files):
    records = files["sources.json"]["acquisitions"]
    return next(r for r in records if r["document_id"] == "kbtpr-2002-sbca-scan")


def test_a_blocking_finding_stops_activation(database, tmp_path):
    engine, _target = database
    import_dataset(engine, load_dataset(DATA))

    def drop_a_row(files):
        rules = files["rules.json"]
        rules[:] = [rule for rule in rules if rule["id"] != "kbtpr-2023-25-2.1-200-299"]

    result = import_dataset(
        engine, load_dataset(write_dataset(tmp_path, drop_a_row, version="test-gap"))
    )
    assert result["active"] is False and any("missing-range" in f for f in result["blocking"])
    assert ZoningService(engine).dataset().version == dataset().version


def test_the_phase_1a_snapshot_survives_the_new_migration(database):
    """A database that already holds the older format keeps it, and can move forward."""
    engine, target = database
    migrate(target, "0005_karachi_zoning", down=True)
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO zoning_datasets (version,domain,content_sha256,manifest,changes,"
                "date_checked,active) VALUES ('old','karachi_property',:h,'{}','{}',"
                "'2026-12-25',true)"
            ),
            {"h": "a" * 64},
        )
    migrate(target)
    result = import_dataset(engine, load_dataset(DATA))
    assert result["active"] and result["changes"]["previous_version"] == "old"
    with engine.connect() as connection:
        versions = connection.execute(text("SELECT version,active FROM zoning_datasets")).all()
    assert sorted(map(tuple, versions)) == [(dataset().version, True), ("old", False)]


def test_changed_source_needs_a_new_version_and_reports_the_difference(database, tmp_path):
    engine, _target = database
    first = load_dataset(DATA)
    import_dataset(engine, first)

    def change(files):
        for record in (files["sources.json"]["documents"][0], _search_record(files)):
            record["sha256"] = "a" * 64
        files["rules.json"][0]["title"] = "Changed"
        del files["roads.json"][25]

    with pytest.raises(DatasetError, match="new version"):
        import_dataset(engine, load_dataset(write_dataset(tmp_path, change)))
    second = load_dataset(write_dataset(tmp_path, change, version="test-2"))
    changes = import_dataset(engine, second)["changes"]
    assert changes["previous_version"] == first.dataset.version
    assert changes["documents_changed"] == ["kbtpr-2002-sbca-scan"]
    assert changes["zoning_rules"]["changed"] == [first.dataset.rules[0].id]
    assert changes["zoning_roads"]["removed"] == ["kbtpr-18-13.1-road-26"]
    service = ZoningService(engine)
    assert service.dataset().version == "test-2"
    # The first snapshot is kept, and going back to it only moves the active mark.
    assert import_dataset(engine, first)["status"] == "unchanged"
    assert service.dataset().version == first.dataset.version


def test_quarantined_records_are_stored_and_block_activation(database, tmp_path):
    engine, _target = database

    def change(files):
        files["rules.json"][0]["far_value"] = "7"

    loaded = load_dataset(write_dataset(tmp_path, change, version="test-bad"))
    result = import_dataset(engine, loaded)
    assert result["quarantined"] == 1 and result["active"] is False
    with engine.connect() as connection:
        assert connection.execute(text("SELECT record_id FROM zoning_quarantine")).scalars().all()
        with pytest.raises(ZoningDataUnavailable):
            load_active_dataset(connection)
    assert import_dataset(engine, loaded, allow_quarantine=True)["active"] is True


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE zoning_rules SET title='x'",
        "DELETE FROM zoning_roads",
        "INSERT INTO zoning_roads SELECT * FROM zoning_roads",
        "INSERT INTO regulatory_pages SELECT dataset_version,document_id,0,'1',verified_on,"
        "verification_method FROM regulatory_pages LIMIT 1",
        "INSERT INTO regulatory_notices SELECT dataset_version,'x','PRESS_REPORT',true,event_date,"
        "investigations,headline,body,url,publisher,date_checked FROM regulatory_notices LIMIT 1",
        "INSERT INTO zoning_datasets SELECT 'other',domain,content_sha256,manifest,changes,"
        "date_checked,imported_at,true FROM zoning_datasets",
    ],
)
def test_constraints_reject_bad_or_changed_rows(database, statement):
    engine, _target = database
    import_dataset(engine, load_dataset(DATA))
    with pytest.raises(DBAPIError), engine.begin() as connection:
        connection.execute(text(statement))

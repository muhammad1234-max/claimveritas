"""Real PostgreSQL constraints in disposable schemas; public data is never reset."""

import copy
from contextlib import contextmanager
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import DBAPIError

from app.core.config import Settings
from app.ingestion.embeddings import load_pin, prepare_embeddings
from app.ingestion.snapshot import load_snapshot
from app.ingestion.storage import import_snapshot, insert_rows, source_records, verify_database
from tests.g2_support import ROOT, FakeEncoder

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]


def migrate(engine, schema, revision="head", *, down=False):
    config = Config(str(ROOT / "backend/alembic.ini"))
    with engine.begin() as connection:
        config.attributes.update(connection=connection, version_table_schema=schema)
        (command.downgrade if down else command.upgrade)(config, revision)


@contextmanager
def isolated_database():
    url = make_url(Settings(_env_file=ROOT / ".env").database_url.get_secret_value())
    if url.host not in ("127.0.0.1", "localhost", "::1"):
        raise RuntimeError("Integration tests require an explicitly local database.")
    schema = "cv_g2_test_" + uuid4().hex
    admin = create_engine(url, connect_args={"connect_timeout": 5}, hide_parameters=True)
    with admin.begin() as connection:
        connection.execute(text(f"CREATE SCHEMA {schema}"))
    engine = create_engine(
        url,
        connect_args={"connect_timeout": 5, "options": f"-csearch_path={schema},public"},
        hide_parameters=True,
    )
    try:
        migrate(engine, schema)
        yield engine, schema
    finally:
        engine.dispose()
        # Only this invocation's UUID schema; never DROP DATABASE/public/volume.
        with admin.begin() as connection:
            connection.execute(text(f"DROP SCHEMA {schema} CASCADE"))
        admin.dispose()


@pytest.fixture(scope="module")
def corpus():
    snapshot = load_snapshot(ROOT / "data")
    # Explicit synthetic profile prevents these test vectors being confused with real output.
    pin = dict(load_pin(ROOT / "data/embedding_model.json"), test_only="synthetic-unit-encoder")
    bundle = prepare_embeddings(snapshot["sections"], FakeEncoder())
    return snapshot, pin, bundle


@pytest.fixture(scope="module")
def populated(corpus):
    with isolated_database() as (engine, schema):
        result = import_snapshot(engine, *corpus)
        assert result["state"]["sections"] == 347
        yield engine, schema


def test_clean_migration_empty_downgrade_and_upgrade():
    with isolated_database() as (engine, schema):
        with engine.connect() as connection:
            assert connection.execute(
                text("SELECT version_num FROM alembic_version")
            ).scalar_one() == ("0004_workflow_runs")
            assert (
                connection.execute(
                    text("SELECT '[1,0,0]'::vector <=> '[0,1,0]'::vector")
                ).scalar_one()
                == 1
            )
        migrate(engine, schema, "0001_vector_extension", down=True)
        with engine.connect() as connection:
            assert (
                connection.execute(
                    text("SELECT count(*) FROM information_schema.tables WHERE table_schema=:s"),
                    {"s": schema},
                ).scalar_one()
                == 1
            )
        migrate(engine, schema)


def test_full_import_idempotency_and_exact_integrity(populated, corpus):
    engine, _ = populated
    result = import_snapshot(engine, *corpus)
    assert set(result["inserted"].values()) == {0}
    with engine.connect() as connection:
        result = verify_database(connection, corpus[0], corpus[1])
        assert result["sections"] == result["section_embeddings"] == 347
        assert result["resolved_references"] == 124
        assert result["verified_references"] == 12
        assert result["unreviewed_references"] == 112
        assert result["reference_diagnostics"] == 57
        assert (
            connection.execute(text("SELECT count(*) FROM sections WHERE raw_text=''")).scalar_one()
            == 0
        )
        assert (
            connection.execute(
                text("SELECT min(vector_dims(embedding)) FROM section_embeddings")
            ).scalar_one()
            == 384
        )
        assert (
            connection.execute(
                text(
                    "SELECT count(*) FROM sections WHERE search_vector @@ "
                    "phraseto_tsquery('english','quality management system')"
                )
            ).scalar_one()
            > 0
        )


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE sections SET raw_text=raw_text",
        "DELETE FROM sections",
        "UPDATE section_references SET classification='verified',verified=true WHERE NOT verified",
        "UPDATE reference_diagnostics SET verified=true",
        "UPDATE section_embeddings SET embedding=embedding",
    ],
)
def test_pinned_records_cannot_be_mutated(populated, sql):
    with pytest.raises(DBAPIError, match="Pinned corpus is immutable"):
        with populated[0].begin() as connection:
            connection.execute(text(sql))


def test_diagnostics_cannot_acquire_targets_or_verification(populated, corpus):
    diagnostic = source_records(corpus[0])["reference_diagnostics"][0]
    with pytest.raises(DBAPIError):
        with populated[0].begin() as connection:
            insert_rows(
                connection, "reference_diagnostics", [dict(diagnostic, id="a" * 64, verified=True)]
            )
    with populated[0].connect() as connection:
        columns = (
            connection.execute(
                text(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_schema=current_schema() "
                    "AND table_name='reference_diagnostics'"
                )
            )
            .scalars()
            .all()
        )
        assert "to_section_id" not in columns
        assert (
            connection.execute(
                text(
                    "SELECT count(*) FROM verified_section_references "
                    "WHERE NOT verified OR classification <> 'verified'"
                )
            ).scalar_one()
            == 0
        )


@pytest.mark.parametrize(
    "change",
    [
        {"to_section_id": "missing", "target_label": "missing"},
        {"mention": "not the source substring"},
        {"classification": "verified", "verified": False},
        {"classification": "verified", "verified": True, "review_metadata": {}},
    ],
)
def test_invalid_reference_rows_rejected(populated, corpus, change):
    reference = source_records(corpus[0])["section_references"][0]
    with pytest.raises(DBAPIError):
        with populated[0].begin() as connection:
            insert_rows(connection, "section_references", [dict(reference, id="b" * 64, **change)])


def test_invalid_vector_dimensions_rejected(populated):
    with pytest.raises(DBAPIError):
        with populated[0].begin() as connection:
            connection.execute(text("SELECT '[1,2]'::vector(384)"))


def test_source_hash_stable_id_and_span_constraints(populated, corpus):
    original = source_records(corpus[0])["sections"][0]
    for change in [
        {
            "id": original["document_id"] + ":TEST_ROOT",
            "canonical_label": "TEST_ROOT",
            "source_order": 9999,
            "root_id": original["id"],
            "root_start": 1,
            "root_end": len(original["raw_text"]) + 1,
        },
        {
            "id": original["document_id"] + ":TEST_ROOT",
            "canonical_label": "TEST_ROOT",
            "source_order": 9999,
            "raw_sha256": "0" * 64,
        },
        {"id": "unstable-id", "canonical_label": "TEST_ROOT", "source_order": 9999},
    ]:
        with pytest.raises(DBAPIError):
            with populated[0].begin() as connection:
                insert_rows(connection, "sections", [dict(original, **change)])
                connection.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))


def test_embedding_chunk_source_hash_constraint(populated, corpus):
    from app.ingestion.storage import embedding_records

    original = embedding_records(corpus[2], corpus[1])["embedding_chunks"][0]
    bad = dict(original, ordinal=9999, raw_sha256="0" * 64)
    with pytest.raises(DBAPIError):
        with populated[0].begin() as connection:
            insert_rows(connection, "embedding_chunks", [bad])


def test_atomic_rollback_and_unrelated_data_preserved(populated, corpus):
    engine, _ = populated
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE unrelated_sentinel (value text PRIMARY KEY)"))
        connection.execute(text("INSERT INTO unrelated_sentinel VALUES ('preserve')"))
    modified = copy.deepcopy(corpus[0])
    modified["manifest"]["document_version"] += "-invalid-test"
    modified["manifest"]["celex"] += "-invalid-test"
    # Documents would insert, then invalid source section IDs must abort the whole transaction.
    with pytest.raises(DBAPIError):
        import_snapshot(engine, modified, corpus[1], corpus[2])
    with engine.connect() as connection:
        assert connection.execute(text("SELECT count(*) FROM documents")).scalar_one() == 1
        assert (
            connection.execute(text("SELECT value FROM unrelated_sentinel")).scalar_one()
            == "preserve"
        )
        verify_database(connection, corpus[0], corpus[1])


def test_profile_conflict_and_populated_downgrade_fail_closed(populated, corpus):
    engine, schema = populated
    changed = dict(corpus[1], revision="0" * 40)
    with pytest.raises(ValueError, match="differs"):
        import_snapshot(engine, corpus[0], changed, corpus[2])
    with pytest.raises(RuntimeError, match="Refusing populated"):
        migrate(engine, schema, "0001_vector_extension", down=True)
    with engine.connect() as connection:
        verify_database(connection, corpus[0], corpus[1])

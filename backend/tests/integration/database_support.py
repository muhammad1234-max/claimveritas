"""A disposable PostgreSQL database for each test. No existing database is read or changed."""

from contextlib import contextmanager
from uuid import uuid4

from alembic import command
from alembic.config import Config
from sqlalchemy import text

from app.core.database import DatabaseTarget, database_engine, database_target
from tests.zoning_support import ROOT


def migrate(target, revision="head", *, down=False):
    config = Config(str(ROOT / "backend/alembic.ini"))
    config.attributes["target"] = target
    (command.downgrade if down else command.upgrade)(config, revision)


@contextmanager
def disposable_database():
    server = database_target({"CLAIMVERITAS_ENV": "test"})
    name = f"cv_{uuid4().hex}_test"
    admin = database_engine(
        DatabaseTarget("test", server.url.set(database="postgres")), isolation_level="AUTOCOMMIT"
    )
    with admin.connect() as connection:
        connection.execute(text(f"CREATE DATABASE {name}"))
    target = DatabaseTarget("test", server.url.set(database=name))
    engine = database_engine(target)
    try:
        migrate(target)
        yield engine, target
    finally:
        engine.dispose()
        # Only the database that this call created.
        with admin.connect() as connection:
            connection.execute(text(f"DROP DATABASE {name} WITH (FORCE)"))
        admin.dispose()

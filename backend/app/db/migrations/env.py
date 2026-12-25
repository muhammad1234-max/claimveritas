"""Alembic configuration. A hosted database needs `-x target=<environment>` as well."""

from alembic import context
from sqlalchemy import pool

from app.core.database import confirm_change, database_engine, database_target


def run(**options) -> None:
    context.configure(**options)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations() -> None:
    if context.is_offline_mode():
        # Prints SQL only, so no database is chosen.
        run(dialect_name="postgresql", literal_binds=True, dialect_opts={"paramstyle": "named"})
        return
    target = context.config.attributes.get("target")
    if target is None:
        target = database_target()
        confirm_change(target, context.get_x_argument(as_dictionary=True).get("target"))
    engine = database_engine(target, poolclass=pool.NullPool)
    with engine.connect() as connection:
        run(connection=connection)
    engine.dispose()


run_migrations()

"""Alembic configuration for extension and immutable corpus migrations."""

from pathlib import Path

from alembic import context
from sqlalchemy import create_engine, pool

from app.core.config import Settings


def run_migrations() -> None:
    supplied = context.config.attributes.get("connection")
    if supplied is not None:
        context.configure(
            connection=supplied,
            version_table_schema=context.config.attributes.get("version_table_schema"),
        )
        with context.begin_transaction():
            context.run_migrations()
        return
    # Local ini lives in backend/; Compose supplies DATABASE_URL through environment.
    env_file = Path(context.config.config_file_name).resolve().parent.parent / ".env"
    url = Settings(_env_file=env_file).database_url.get_secret_value()
    if context.is_offline_mode():
        context.configure(url=url, literal_binds=True, dialect_opts={"paramstyle": "named"})
        with context.begin_transaction():
            context.run_migrations()
    else:
        engine = create_engine(
            url, poolclass=pool.NullPool, connect_args={"connect_timeout": 5}, hide_parameters=True
        )
        with engine.connect() as connection:
            context.configure(connection=connection)
            with context.begin_transaction():
                context.run_migrations()
        engine.dispose()


run_migrations()

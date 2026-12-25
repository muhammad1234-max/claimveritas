"""Choose the database explicitly, and refuse an unintended one before connecting.

`CLAIMVERITAS_ENV` picks the environment. It is read from the process environment only, never
from `.env`, and it defaults to `local`. Each environment reads one variable of its own:

  local       LOCAL_DATABASE_URL     has a default, may come from .env, development targets only
  test        TEST_DATABASE_URL      has a default, may come from .env, loopback `*_test` only
  staging     STAGING_DATABASE_URL   process environment only, required
  production  DATABASE_URL           process environment only, required

So a hosted `DATABASE_URL` in `.env` is never used by accident, and a hosted service never
falls back to a local database. Error messages never contain a URL.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field

from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Engine, make_url
from sqlalchemy.exc import ArgumentError

from app.core.config import Settings

ENVIRONMENT_VARIABLE = "CLAIMVERITAS_ENV"
LOOPBACK = frozenset({("127.0.0.1", 5432), ("localhost", 5432), ("::1", 5432)})
# `db` is the PostgreSQL service in compose.yaml. The port is part of the target, because a
# loopback address on another port can be a tunnel to a hosted database.
TARGETS = {"local": LOOPBACK | {("db", 5432)}, "test": LOOPBACK}
HOSTED = {"staging": "STAGING_DATABASE_URL", "production": "DATABASE_URL"}
# Everything else is refused. libpq lets `host`, `hostaddr`, `port`, `service` and others in the
# query string replace the address that was checked.
QUERY_KEYS = {
    "application_name", "channel_binding", "connect_timeout", "options", "sslcert", "sslkey",
    "sslmode", "sslrootcert",
}  # fmt: skip
# libpq reads these even when the URL names a host.
REDIRECTING_VARIABLES = ("PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE")


class DatabaseConfigError(RuntimeError):
    """The database is missing, unsafe or not the one this environment allows."""


@dataclass(frozen=True)
class DatabaseTarget:
    environment: str
    url: URL = field(repr=False)

    @property
    def hosted(self) -> bool:
        return self.environment in HOSTED

    def __str__(self) -> str:
        if self.hosted:
            return f"the {self.environment} database"
        return f"the {self.environment} database {self.url.database} on {self.url.host}"


def database_target(
    environ: Mapping[str, str] | None = None, settings: Settings | None = None
) -> DatabaseTarget:
    """Resolve and check the database for the selected environment. Never connects."""
    environ = os.environ if environ is None else environ
    environment = environ.get(ENVIRONMENT_VARIABLE, "").strip() or "local"
    if environment in HOSTED:
        name = HOSTED[environment]
        value = environ.get(name, "").strip()
        if not value:
            raise DatabaseConfigError(
                f"{ENVIRONMENT_VARIABLE} is {environment}, but {name} is not set in the process "
                "environment. There is no fallback."
            )
    elif environment in TARGETS:
        name = f"{environment.upper()}_DATABASE_URL"
        value = getattr(settings or Settings(), name.lower()).get_secret_value()
    else:
        raise DatabaseConfigError(
            f"{ENVIRONMENT_VARIABLE} must be local, test, staging or production."
        )
    return DatabaseTarget(environment, _checked(environment, name, value, environ))


def _checked(environment: str, name: str, value: str, environ: Mapping[str, str]) -> URL:
    try:
        url = make_url(value)
    except (ArgumentError, ValueError):
        raise DatabaseConfigError(f"{name} is not a valid database URL.") from None
    if url.drivername in ("postgres", "postgresql"):
        url = url.set(drivername="postgresql+psycopg")
    if url.drivername != "postgresql+psycopg":
        raise DatabaseConfigError(f"{name} must be a PostgreSQL URL.")
    if not url.host or not url.database or "," in url.host:
        raise DatabaseConfigError(f"{name} must name one host and one database.")
    if set(url.query) - QUERY_KEYS:
        raise DatabaseConfigError(f"{name} has a query parameter that is not allowed.")
    if any(environ.get(key) for key in REDIRECTING_VARIABLES):
        raise DatabaseConfigError(
            f"Unset {', '.join(REDIRECTING_VARIABLES)}. They can redirect the connection."
        )
    if environment in TARGETS:
        if (url.host.lower(), url.port or 5432) not in TARGETS[environment]:
            raise DatabaseConfigError(
                f"{name} does not point to an allowed {environment} database. "
                f"Nothing was contacted. Use the PostgreSQL service in compose.yaml, or set "
                f"{ENVIRONMENT_VARIABLE} if you mean to use a hosted environment."
            )
        if environment == "test" and not url.database.endswith("_test"):
            raise DatabaseConfigError(f"{name} must name a database that ends in _test.")
        # libpq uses PGPORT when the URL has no port, so state the one that was checked.
        url = url.set(port=5432)
    return url


def confirm_change(target: DatabaseTarget, confirmed: str | None) -> None:
    """A command that writes to a hosted database must name that environment as well."""
    if confirmed and confirmed != target.environment:
        raise DatabaseConfigError(
            f"The command names {confirmed}, but {ENVIRONMENT_VARIABLE} selects "
            f"{target.environment}. Nothing was changed."
        )
    if target.hosted and not confirmed:
        raise DatabaseConfigError(
            f"This would change {target}. Name {target.environment} in the command to confirm. "
            "Nothing was changed."
        )


def database_engine(target: DatabaseTarget | None = None, **options) -> Engine:
    """The only place in the application that creates an engine."""
    target = target or database_target()
    return create_engine(
        target.url, connect_args={"connect_timeout": 5}, hide_parameters=True, **options
    )

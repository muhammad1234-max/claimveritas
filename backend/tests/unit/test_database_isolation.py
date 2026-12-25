"""An unintended database is refused before any connection. Nothing here opens a socket."""

import re
import subprocess
import sys
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

from app.core import database
from app.core.config import Settings
from app.core.database import DatabaseConfigError, DatabaseTarget, confirm_change, database_target
from tests.zoning_support import ROOT

SECRET = "s3cret-value"
REMOTE = f"postgresql://owner:{SECRET}@ep-example.eu-central-1.aws.neon.test/live"


def settings(**values):
    return Settings(_env_file=None, **values)


@pytest.fixture(autouse=True)
def no_engine(monkeypatch):
    """Fail the test if anything gets as far as creating an engine."""

    def refuse(*_args, **_options):
        raise AssertionError("an engine was created")

    monkeypatch.setattr(database, "create_engine", refuse)
    for name in ("CLAIMVERITAS_ENV", "DATABASE_URL", "STAGING_DATABASE_URL", "LOCAL_DATABASE_URL",
                 "TEST_DATABASE_URL", *database.REDIRECTING_VARIABLES):  # fmt: skip
        monkeypatch.delenv(name, raising=False)


def test_the_default_is_the_local_database():
    target = database_target({}, settings())
    assert (target.environment, target.url.host, target.url.port) == ("local", "127.0.0.1", 5432)
    assert not target.hosted


def test_a_hosted_url_in_dotenv_or_the_environment_is_ignored_locally(tmp_path):
    dotenv = tmp_path / ".env"
    dotenv.write_text(f"DATABASE_URL={REMOTE}\nCLAIMVERITAS_ENV=production\n", encoding="utf-8")
    target = database_target({"DATABASE_URL": REMOTE}, Settings(_env_file=dotenv))
    assert target.environment == "local" and target.url.host == "127.0.0.1"


@pytest.mark.parametrize(
    "url",
    [
        REMOTE,
        "postgresql://u:p@localhost.evil.test/claimveritas",
        "postgresql://u:p@127.0.0.1:6543/claimveritas",  # may be a tunnel
        "postgresql://u:p@127.0.0.1,remote.test/claimveritas",
        "postgresql://u:p@127.0.0.1/claimveritas?host=remote.test",
        "postgresql://u:p@127.0.0.1/claimveritas?hostaddr=203.0.113.9",
        "postgresql://u:p@127.0.0.1/claimveritas?service=live",
        "postgresql:///claimveritas",
        "sqlite:///local.db",
        "not a url",
        "",
    ],
)
@pytest.mark.parametrize("environment", ["local", "test"])
def test_development_refuses_every_other_address(environment, url):
    chosen = settings(local_database_url=url, test_database_url=url)
    with pytest.raises(DatabaseConfigError) as refused:
        database_target({"CLAIMVERITAS_ENV": environment}, chosen)
    assert SECRET not in str(refused.value) and "remote.test" not in str(refused.value)


@pytest.mark.parametrize("name", database.REDIRECTING_VARIABLES)
def test_libpq_variables_cannot_redirect_the_connection(name):
    with pytest.raises(DatabaseConfigError, match="Unset"):
        database_target({name: "203.0.113.9"}, settings())


def test_the_compose_service_is_local_but_not_a_test_target():
    url = "postgresql://u:p@db:5432/claimveritas_test"
    chosen = settings(local_database_url=url, test_database_url=url)
    assert database_target({}, chosen).url.host == "db"
    with pytest.raises(DatabaseConfigError):
        database_target({"CLAIMVERITAS_ENV": "test"}, chosen)


def test_tests_need_a_database_named_for_tests():
    chosen = settings(test_database_url="postgresql://u:p@127.0.0.1/claimveritas")
    with pytest.raises(DatabaseConfigError, match="_test"):
        database_target({"CLAIMVERITAS_ENV": "test"}, chosen)


@pytest.mark.parametrize(
    "environment,name", [("staging", "STAGING_DATABASE_URL"), ("production", "DATABASE_URL")]
)
def test_hosted_environments_need_their_own_variable(environment, name):
    with pytest.raises(DatabaseConfigError, match="no fallback"):
        database_target({"CLAIMVERITAS_ENV": environment}, settings())
    other = {"STAGING_DATABASE_URL", "DATABASE_URL"} - {name}
    with pytest.raises(DatabaseConfigError, match=name):
        database_target({"CLAIMVERITAS_ENV": environment, other.pop(): REMOTE}, settings())
    target = database_target({"CLAIMVERITAS_ENV": environment, name: REMOTE}, settings())
    assert target.hosted and target.url.drivername == "postgresql+psycopg"
    for text in (str(target), repr(target)):
        assert SECRET not in text and "neon" not in text


def test_an_unknown_environment_is_an_error():
    with pytest.raises(DatabaseConfigError, match="must be local"):
        database_target({"CLAIMVERITAS_ENV": "prod"}, settings())


def test_changing_a_hosted_database_needs_its_name_in_the_command():
    hosted = DatabaseTarget("production", database.make_url(REMOTE))
    for confirmed in (None, "staging", "local"):
        with pytest.raises(DatabaseConfigError, match="Nothing was changed"):
            confirm_change(hosted, confirmed)
    confirm_change(hosted, "production")
    local = database_target({}, settings())
    confirm_change(local, None)
    with pytest.raises(DatabaseConfigError):
        confirm_change(local, "production")


def test_migrations_refuse_a_remote_or_unconfirmed_target(monkeypatch):
    config = Config(str(ROOT / "backend/alembic.ini"))
    monkeypatch.setenv("LOCAL_DATABASE_URL", REMOTE)
    with pytest.raises(DatabaseConfigError, match="Nothing was contacted"):
        command.upgrade(config, "head")
    monkeypatch.setenv("CLAIMVERITAS_ENV", "production")
    monkeypatch.setenv("DATABASE_URL", REMOTE)
    with pytest.raises(DatabaseConfigError, match="Nothing was changed"):
        command.upgrade(config, "head")


@pytest.mark.parametrize(
    "values",
    [
        {"LOCAL_DATABASE_URL": REMOTE},
        {"CLAIMVERITAS_ENV": "production", "DATABASE_URL": REMOTE},
        {"CLAIMVERITAS_ENV": "production"},
    ],
)
def test_the_import_command_refuses_and_prints_no_secret(monkeypatch, values):
    for name, value in values.items():
        monkeypatch.setenv(name, value)
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/zoning_db.py"), "import"],
        capture_output=True, text=True, timeout=60, check=False,
    )  # fmt: skip
    output = result.stdout + result.stderr
    assert result.returncode == 1 and "Traceback" not in output
    assert SECRET not in output and "neon" not in output


def test_engines_are_created_in_one_place_only():
    folders = [ROOT / "backend/app", ROOT / "backend/tests", ROOT / "scripts"]
    pattern = re.compile(
        r"\b(create_engine|create_async_engine|engine_from_config|psycopg\.connect)\("
    )
    found = {
        path.relative_to(ROOT).as_posix()
        for folder in folders
        for path in Path(folder).rglob("*.py")
        if pattern.search(path.read_text(encoding="utf-8"))
    }
    assert found == {"backend/app/core/database.py"}

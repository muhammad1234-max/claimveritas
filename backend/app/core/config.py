"""Settings. The service needs a database and nothing else: no API key and no model."""

from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

CONFIG_ROOT = Path(__file__).resolve().parents[3]
if not (CONFIG_ROOT / "data").is_dir():
    CONFIG_ROOT = Path(__file__).resolve().parents[2]
_LOCAL = "postgresql+psycopg://claimveritas:local-demo-only@127.0.0.1:5432/claimveritas"


class Settings(BaseSettings):
    """Development settings. Hosted database URLs are deliberately not read here, because this
    class reads `.env`. See `database.py`."""

    model_config = SettingsConfigDict(env_file=CONFIG_ROOT / ".env", extra="ignore", frozen=True)

    local_database_url: SecretStr = SecretStr(_LOCAL)
    test_database_url: SecretStr = SecretStr(f"{_LOCAL}_test")

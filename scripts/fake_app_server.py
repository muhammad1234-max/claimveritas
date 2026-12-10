"""Explicit offline-only HTTP verification harness, never a hosted enablement path."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

import uvicorn  # noqa: E402
from app.api.application import ApplicationService, HostedService  # noqa: E402
from app.core.config import Settings  # noqa: E402
from app.core.openai_offline import FakeOpenAIHTTPS  # noqa: E402
from app.main import create_app  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from tests.application_support import Responder, session  # noqa: E402

if __name__ == "__main__":
    os.environ["LIVE_LLM_ENABLED"] = "false"
    os.environ["LOCAL_REVIEW_ENABLED"] = "true"
    engine = create_engine(
        Settings().database_url.get_secret_value(),
        hide_parameters=True,
        connect_args={"connect_timeout": 5},
    )
    store = session(max_runs=2)
    hosted = HostedService(engine, store=store, fake=FakeOpenAIHTTPS(Responder(), timeout_limit=45))
    service = ApplicationService(engine, hosted=hosted)
    uvicorn.run(create_app(lambda: service), host="127.0.0.1", port=8001, access_log=False)

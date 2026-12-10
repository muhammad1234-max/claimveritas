"""Read-only local dependencies for scripted offline workflow scenarios."""

from contextlib import contextmanager
from pathlib import Path

from pydantic import Field
from sqlalchemy import create_engine, text

from app.core.config import Settings
from app.core.model import MockModelClient
from app.ingestion.embeddings import FastEmbedCPU, load_pin
from app.ingestion.snapshot import load_snapshot
from app.retrieval.repository import CorpusRepository
from app.retrieval.service import RetrievalService
from app.verification.service import QuoteVerifier
from app.workflow.schemas import StrictModel, Text
from app.workflow.tools import CorpusTools


class Scenario(StrictModel):
    input_text: Text
    responses: list[dict] = Field(min_length=1, max_length=26)


@contextmanager
def local_dependencies(root: Path, scenario: Scenario):
    settings = Settings(_env_file=root / ".env")
    with corpus_dependencies(root, settings.database_url.get_secret_value()) as tools:
        yield MockModelClient(scenario.responses), tools


@contextmanager
def corpus_dependencies(root: Path, database_url: str):
    """Shared G5 CLI / G7 API dependency path, always read-only and cached CPU."""
    snapshot = load_snapshot(root / "data")
    pin = load_pin(root / "data/embedding_model.json")
    encoder = FastEmbedCPU(root / ".cache/fastembed", pin)
    db = create_engine(
        database_url,
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
    )
    try:
        with db.connect().execution_options(isolation_level="REPEATABLE READ") as connection:
            with connection.begin():
                connection.execute(text("SET TRANSACTION READ ONLY"))
                connection.execute(text("SET LOCAL statement_timeout='5s'"))
                repository = CorpusRepository(connection, snapshot, pin)
                tools = CorpusTools(
                    RetrievalService(repository, encoder),
                    QuoteVerifier(connection, snapshot),
                )
                yield tools
    finally:
        db.dispose()

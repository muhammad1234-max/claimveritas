"""Fresh G7 schema and actual pinned CPU ingestion in a disposable local schema."""

import pytest

from app.ingestion.embeddings import FastEmbedCPU, load_pin, prepare_embeddings
from app.ingestion.snapshot import load_snapshot
from app.ingestion.storage import import_snapshot
from tests.g2_support import ROOT
from tests.integration.test_corpus_database import isolated_database

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


def test_fresh_migrations_actual_cpu_import_and_repeat():
    snapshot = load_snapshot(ROOT / "data")
    pin = load_pin(ROOT / "data/embedding_model.json")
    encoder = FastEmbedCPU(ROOT / ".cache/fastembed", pin)
    bundle = prepare_embeddings(snapshot["sections"], encoder)
    with isolated_database() as (engine, _):
        first = import_snapshot(engine, snapshot, pin, bundle)
        assert first["state"]["sections"] == 347
        assert first["state"]["embedding_chunks"] == 375
        second = import_snapshot(engine, snapshot, pin, bundle)
        assert second["state"] == first["state"]
        assert all(value == 0 for value in second["inserted"].values())

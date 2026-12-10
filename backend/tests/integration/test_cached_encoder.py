"""Real cached model inference with all sockets disabled by pytest-socket."""

import math

import pytest

from app.ingestion.embeddings import FastEmbedCPU, chunk_spans, load_pin, prepare_embeddings
from app.ingestion.snapshot import load_snapshot
from tests.g2_support import ROOT

pytestmark = pytest.mark.model


def test_real_cpu_model_is_offline_bounded_and_384_dimensional(monkeypatch):
    monkeypatch.setenv("HF_HUB_OFFLINE", "1")
    pin = load_pin(ROOT / "data/embedding_model.json")
    encoder = FastEmbedCPU(ROOT / ".cache/fastembed", pin)
    assert encoder.model.model.model.get_providers() == ["CPUExecutionProvider"]
    sections = load_snapshot(ROOT / "data")["sections"]
    plans = [chunk_spans(s["raw_text"], encoder.tokenizer) for s in sections]
    assert sum(map(len, plans)) == 375
    assert max(c["token_count"] for spans in plans for c in spans) == 479
    assert all(
        spans[0]["start"] == 0 and spans[-1]["end"] == len(s["raw_text"])
        for spans, s in zip(plans, sections, strict=True)
    )
    bundle = prepare_embeddings(sections[:2], encoder)
    for row in bundle["sections"] + bundle["chunks"]:
        vector = row["embedding"]
        assert len(vector) == 384
        assert math.fsum(v * v for v in vector) == pytest.approx(1, abs=1e-5)
    assert len(encoder.query_vector("technical documentation")) == 384

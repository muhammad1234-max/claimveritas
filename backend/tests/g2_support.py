"""Synthetic encoder for isolated tests; never persisted as production embeddings."""

import re
from pathlib import Path
from types import SimpleNamespace

from app.ingestion.embeddings import digest

ROOT = Path(__file__).resolve().parents[2]


class WordTokenizer:
    def encode(self, raw, *, add_special_tokens=False):
        spans = [m.span() for m in re.finditer(r"\S+", raw)]
        return SimpleNamespace(ids=list(range(len(spans))), offsets=spans)


class FakeEncoder:
    tokenizer = WordTokenizer()

    def embed(self, texts):
        vectors = []
        for raw in texts:
            vector = [0.0] * 384
            vector[int(digest(raw.encode())[:8], 16) % 384] = 1.0
            vectors.append(vector)
        return vectors

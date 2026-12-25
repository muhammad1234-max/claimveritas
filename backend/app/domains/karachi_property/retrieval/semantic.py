"""Nearest chunks by meaning, from the stored vectors.

Vectors have length one, so the inner product is the cosine. It says how close two texts are for
the model. It is not a probability, and it is never a measure of legal certainty.
"""

import re

from sqlalchemy import text
from sqlalchemy.engine import Connection

from ..legal_corpus.sources import CorpusError


def vector_search(
    connection: Connection,
    dataset: str,
    chunking: str,
    profile: str,
    dimensions: int,
    vector,
    limit: int,
    *,
    exact: bool = False,
    ef_search: int = 200,
) -> list[tuple[int, float]]:
    """The nearest chunks that may be candidates. `exact` reads every vector and is the baseline."""
    if not re.fullmatch(r"[0-9a-f]{64}", profile):
        raise CorpusError("The embedding profile is not valid")
    if len(vector) != dimensions:
        raise CorpusError(f"The index holds vectors of {dimensions} numbers, not {len(vector)}")
    size = int(dimensions)
    # Some near vectors belong to texts that may not be shown, so more than `limit` are read.
    wanted = min(limit * 3, 1000)
    connection.execute(text("SET LOCAL jit=off"))
    if exact:
        connection.execute(text("SET LOCAL enable_indexscan=off"))
    else:
        connection.execute(
            text("SELECT set_config('hnsw.ef_search', :n, true)"),
            {"n": str(min(1000, max(int(ef_search), wanted)))},
        )
    order = f"(embedding::vector({size})) <#> CAST(:v AS vector({size}))"
    rows = connection.execute(
        text(f"""
WITH near AS MATERIALIZED (
 SELECT input_sha256, {order} AS distance FROM corpus_embeddings
 WHERE profile='{profile}' ORDER BY {order} LIMIT :w)
SELECT c.id, -near.distance FROM near
 JOIN corpus_chunks c ON c.input_sha256=near.input_sha256 AND c.chunking=:c
 JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d
 JOIN corpus_provisions p ON p.revision=c.revision AND p.id=c.unit_id AND p.candidate
ORDER BY near.distance, c.id LIMIT :n"""),
        {
            "v": "[" + ",".join(f"{x:.7g}" for x in vector) + "]",
            "w": wanted,
            "c": chunking,
            "d": dataset,
            "n": limit,
        },
    ).all()
    connection.execute(text("RESET enable_indexscan"))
    return [(int(row[0]), float(row[1])) for row in rows]

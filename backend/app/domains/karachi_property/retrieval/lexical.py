"""Word search: BM25 over the same words that PostgreSQL indexes, and PostgreSQL's own ranking.

BM25 runs in this process. PostgreSQL has no BM25 of its own, and `ts_rank_cd` uses neither
document frequency nor length in that way, so the two are kept apart and compared. PostgreSQL
splits and stems the words for both, so they always agree on what a word is.
"""

from pathlib import Path

import numpy
from sqlalchemy import text
from sqlalchemy.engine import Connection

ROOT = Path(__file__).resolve().parents[5]
CACHE = ROOT / "data" / "raw" / "legal_corpus" / "lexical"  # Private and ignored by Git.
FORMAT = 1


class Bm25:
    """Postings in flat arrays. A search touches only the rows of the words in the query."""

    def __init__(self, chunk_ids, words, starts, rows, body, title):
        self.chunk_ids = chunk_ids  # Sorted, so equal scores always come out in one order.
        self.place = {word: n for n, word in enumerate(words)}
        self.words, self.starts, self.rows = words, starts, rows
        self.body, self.title = body, title
        self.lengths = numpy.bincount(rows, weights=body, minlength=len(chunk_ids))
        self.title_lengths = numpy.bincount(rows, weights=title, minlength=len(chunk_ids))

    @classmethod
    def load(cls, connection: Connection, dataset: str, chunking: str, cache: Path | None = CACHE):
        file = cache / f"{dataset[:16]}-{chunking[:16]}-{FORMAT}.npz" if cache else None
        if file and file.exists():
            with numpy.load(file, allow_pickle=False) as data:
                arrays = ("chunk_ids", "starts", "rows", "body", "title")
                index = cls(**{k: data[k] for k in arrays}, words=[str(w) for w in data["words"]])
            if index.matches(connection, dataset, chunking):
                return index
        index = cls.build(connection, dataset, chunking)
        if file:
            cache.mkdir(parents=True, exist_ok=True)
            partial = file.with_suffix(".tmp.npz")
            numpy.savez(
                partial,
                chunk_ids=index.chunk_ids,
                words=numpy.array(index.words),
                starts=index.starts,
                rows=index.rows,
                body=index.body,
                title=index.title,
            )
            partial.replace(file)
        return index

    def matches(self, connection, dataset, chunking) -> bool:
        """Chunk ids change when a corpus is imported again, so an old cache must not be used."""
        row = connection.execute(
            text(
                "SELECT count(*), coalesce(min(c.id),0), coalesce(max(c.id),0) "
                "FROM corpus_chunks c "
                "JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d "
                "WHERE c.chunking=:c"
            ),
            {"d": dataset, "c": chunking},
        ).one()
        ids = self.chunk_ids
        return len(ids) > 0 and tuple(row) == (len(ids), int(ids[0]), int(ids[-1]))

    @classmethod
    def build(cls, connection: Connection, dataset: str, chunking: str):
        keys = {"d": dataset, "c": chunking}
        ids = numpy.array(
            connection.execute(
                text(
                    "SELECT c.id FROM corpus_chunks c JOIN corpus_dataset_documents d "
                    "ON d.revision=c.revision AND d.dataset=:d WHERE c.chunking=:c ORDER BY c.id"
                ),
                keys,
            )
            .scalars()
            .all(),
            dtype=numpy.int64,
        )
        words: list[str] = []
        starts, rows, body, title = [0], [], [], []
        result = connection.execution_options(stream_results=True).execute(
            text("""
SELECT w.lexeme, array_agg(c.id ORDER BY c.id),
 array_agg(coalesce(cardinality(array_positions(w.weights,'A')),0) ORDER BY c.id),
 array_agg(coalesce(cardinality(array_positions(w.weights,'B')),0) ORDER BY c.id)
FROM corpus_chunks c JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d,
 LATERAL unnest(c.lexemes) w WHERE c.chunking=:c GROUP BY w.lexeme ORDER BY w.lexeme"""),
            keys,
        )
        for word, chunks, in_body, in_title in result:
            words.append(word)
            rows.append(numpy.searchsorted(ids, chunks))
            body.append(in_body)
            title.append(in_title)
            starts.append(starts[-1] + len(chunks))
        flat = (lambda parts, kind: numpy.concatenate(parts).astype(kind)) if rows else (
            lambda parts, kind: numpy.zeros(0, kind)
        )  # fmt: skip
        return cls(
            ids,
            words,
            numpy.array(starts, dtype=numpy.int64),
            flat(rows, numpy.int32),
            flat(body, numpy.float32),
            flat(title, numpy.float32),
        )

    def scores(self, words, *, k1=1.2, b=0.75, title_weight=0.5, allowed=None):
        """The BM25 score of every chunk for a set of stems."""
        total = len(self.chunk_ids)
        scores = numpy.zeros(total, dtype=numpy.float64)
        if not total:
            return scores
        lengths = self.lengths + title_weight * self.title_lengths
        norm = k1 * (1 - b + b * lengths / max(lengths.mean(), 1e-9))
        for word in sorted(set(words)):
            at = self.place.get(word)
            if at is None:
                continue
            part = slice(self.starts[at], self.starts[at + 1])
            rows = self.rows[part]
            count = self.body[part] + title_weight * self.title[part]
            rarity = numpy.log(1 + (total - len(rows) + 0.5) / (len(rows) + 0.5))
            scores[rows] += rarity * count * (k1 + 1) / (count + norm[rows])
        if allowed is not None:
            scores[~allowed] = 0
        return scores

    def search(self, words, limit, **settings) -> list[tuple[int, float]]:
        """The best chunks for a set of stems. Ties go to the lower chunk id."""
        scores = self.scores(words, **settings)
        order = numpy.argsort(-scores, kind="stable")[:limit]
        return [(int(self.chunk_ids[i]), float(scores[i])) for i in order if scores[i] > 0]


def stems(connection: Connection, words: str) -> list[str]:
    """Split and stem as the index does."""
    return list(
        connection.execute(
            text("SELECT tsvector_to_array(to_tsvector('english', :q))"), {"q": words}
        ).scalar_one()
    )


def postgres_search(
    connection: Connection, dataset: str, chunking: str, words: list[str], limit: int
) -> list[tuple[int, float]]:
    """PostgreSQL full text search: any word may match, ranked by `ts_rank_cd`. Not BM25."""
    if not words:
        return []
    query = " | ".join("'" + w.replace("\\", "").replace("'", "''") + "'" for w in sorted(words))
    return [
        (int(row[0]), float(row[1]))
        for row in connection.execute(
            text("""
SELECT c.id, ts_rank_cd(c.lexemes, q, 1) AS score FROM corpus_chunks c
 JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d
 JOIN corpus_provisions p ON p.revision=c.revision AND p.id=c.unit_id AND p.candidate,
 to_tsquery('simple', :q) q
WHERE c.chunking=:c AND c.lexemes @@ q ORDER BY score DESC, c.id LIMIT :n"""),
            {"d": dataset, "c": chunking, "q": query, "n": limit},
        )
    ]


def phrase_search(
    connection: Connection, dataset: str, chunking: str, phrase: str, limit: int
) -> list[tuple[int, float]]:
    """Words that stand next to each other, for text the user put in quotation marks."""
    return [
        (int(row[0]), float(row[1]))
        for row in connection.execute(
            text("""
SELECT c.id, ts_rank_cd(c.lexemes, q, 1) AS score FROM corpus_chunks c
 JOIN corpus_dataset_documents d ON d.revision=c.revision AND d.dataset=:d
 JOIN corpus_provisions p ON p.revision=c.revision AND p.id=c.unit_id AND p.candidate,
 phraseto_tsquery('english', :q) q
WHERE c.chunking=:c AND c.lexemes @@ q ORDER BY score DESC, c.id LIMIT :n"""),
            {"d": dataset, "c": chunking, "q": phrase, "n": limit},
        )
    ]

"""Parameterized PostgreSQL search; no writes, arbitrary SQL or new schema."""

from sqlalchemy import text

from app.ingestion.embeddings import profile_id, vector_literal
from app.ingestion.storage import source_records, verify_database
from app.retrieval.ranking import bounded, identifier_labels, validate_query


class CorpusRepository:
    def __init__(self, connection, snapshot: dict, pin: dict):
        self.connection = connection
        self.document_id = snapshot["manifest"]["document_version"]
        self.profile_id = profile_id(pin)
        self.state = verify_database(connection, snapshot, pin)
        self.sections = {
            row["id"]: dict(row)
            for row in connection.execute(
                text(
                    "SELECT id,document_id,canonical_label,parent_id,root_id,kind,source_order,"
                    "raw_text,raw_sha256,root_start,root_end,source_url,source_anchor,"
                    "source_locator "
                    'FROM sections WHERE document_id=:doc ORDER BY id COLLATE "C"'
                ),
                {"doc": self.document_id},
            ).mappings()
        }
        self.audited = {
            r["id"]: r for r in source_records(snapshot)["section_references"] if r["verified"]
        }
        self.edges = [
            dict(r)
            for r in connection.execute(
                text(
                    "SELECT * FROM verified_section_references WHERE document_id=:doc ORDER BY id"
                ),
                {"doc": self.document_id},
            ).mappings()
        ]
        if {r["id"] for r in self.edges} != set(self.audited):
            raise ValueError("Verified view differs from frozen occurrence allowlist.")
        self.source = {
            k: snapshot["manifest"][k]
            for k in [
                "celex",
                "title",
                "edition_type",
                "publication_date",
                "language",
                "raw_sha256",
            ]
        }
        self.source.update(document_version=self.document_id, embedding_profile_id=self.profile_id)

    def lexical_search(self, query: str, limit: int = 20, *, ids=None) -> list[dict]:
        query = validate_query(query)
        bounded(limit, 347, "Lexical limit")
        rows = self.connection.execute(
            text("""
            WITH q AS (SELECT websearch_to_tsquery('english',:query) AS terms)
            SELECT s.id AS section_id, ts_rank_cd(s.search_vector,q.terms)::float8 AS score,
                   s.canonical_label = ANY(CAST(:labels AS text[])) AS identifier_match
            FROM sections s CROSS JOIN q
            WHERE s.document_id=:doc
              AND (:all_ids OR s.id = ANY(CAST(:ids AS text[])))
              AND (s.search_vector @@ q.terms
                   OR s.canonical_label = ANY(CAST(:labels AS text[])))
            ORDER BY identifier_match DESC,score DESC,s.id COLLATE "C" LIMIT :limit
        """),
            {
                "query": query,
                "doc": self.document_id,
                "labels": identifier_labels(query),
                "all_ids": ids is None,
                "ids": list(ids or []),
                "limit": limit,
            },
        ).mappings()
        return [dict(r, rank=i) for i, r in enumerate(rows, 1)]

    def semantic_search(
        self, vector, limit: int = 20, *, minimum: float = 0.35, ids=None
    ) -> list[dict]:
        bounded(limit, 347, "Semantic limit")
        if not -1 <= minimum <= 1:
            raise ValueError("Cosine minimum must be between -1 and 1.")
        rows = self.connection.execute(
            text("""
            WITH distances AS (
                SELECT c.*, c.embedding <=> CAST(:vector AS vector(384)) AS distance
                FROM embedding_chunks c JOIN sections s ON s.id=c.section_id
                WHERE s.document_id=:doc AND c.profile_id=:profile
                  AND c.source_sha256=s.raw_sha256
                  AND (:all_ids OR s.id = ANY(CAST(:ids AS text[])))
            ), best AS (
                SELECT *,row_number() OVER(PARTITION BY section_id ORDER BY distance,ordinal) AS n
                FROM distances
            )
            SELECT section_id,1-distance AS score,ordinal,start_offset,end_offset,raw_sha256
            FROM best WHERE n=1 AND 1-distance >= :minimum
            ORDER BY distance,section_id COLLATE "C" LIMIT :limit
        """),
            {
                "doc": self.document_id,
                "profile": self.profile_id,
                "vector": vector_literal(vector),
                "minimum": minimum,
                "all_ids": ids is None,
                "ids": list(ids or []),
                "limit": limit,
            },
        ).mappings()
        return [
            {
                "section_id": r["section_id"],
                "rank": i,
                "score": r["score"],
                "chunk": {
                    "ordinal": r["ordinal"],
                    "start": r["start_offset"],
                    "end": r["end_offset"],
                    "raw_sha256": r["raw_sha256"],
                },
            }
            for i, r in enumerate(rows, 1)
        ]

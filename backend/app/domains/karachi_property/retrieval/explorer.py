"""What the local explorer page needs: one search, one provision, and the state of the index."""

from sqlalchemy import text
from sqlalchemy.engine import Engine

from .evidence import PackageBuilder
from .search import RetrievalConfig, open_retriever, with_changes


class Explorer:
    def __init__(self, engine: Engine, base: RetrievalConfig | None = None, retriever=None):
        self.builder = PackageBuilder(retriever or open_retriever(engine, reranker=True))
        self.base = base or RetrievalConfig()

    def status(self) -> dict:
        retriever = self.builder.retriever
        return {
            "dataset_version": retriever.run["version"],
            "dataset": retriever.run["dataset"],
            "embedding_model": retriever.run["model"],
            "meaning_search": retriever.can_search_meaning() or "ready",
            "reranking_model": retriever.reranker.name if retriever.reranker else None,
            "provisions": len(retriever.catalogue.units),
            "chunks": len(retriever.catalogue.chunk_ids),
        }

    def search(self, query: str, changes: dict) -> dict:
        package = self.builder.build(query, with_changes(self.base, changes))
        return package.model_dump(mode="json")

    def inspect(self, provision_id: str) -> dict | None:
        """The parent text, clauses, chunks and notes of one provision that a search found."""
        catalogue = self.builder.catalogue
        n = catalogue.row.get(provision_id)
        if n is None or not catalogue.units[n].user_evidence:
            return None
        unit = catalogue.units[n]
        with self.builder.retriever.engine.connect() as connection:
            row = connection.execute(
                text(
                    "SELECT raw_text, start_offset, pdf_page, end_page, heading, path, text_status "
                    "FROM corpus_provisions WHERE revision=:r AND id=:i"
                ),
                {"r": unit.revision, "i": unit.id},
            ).one()
            chunks = connection.execute(
                text("""
SELECT id, provision_id, start_offset, end_offset, token_count FROM corpus_chunks
WHERE revision=:r AND unit_id=:i AND chunking=:c ORDER BY ordinal LIMIT 60"""),
                {"r": unit.revision, "i": unit.id, "c": self.builder.retriever.run["chunking"]},
            ).all()
            notes = connection.execute(
                text("""
SELECT start_offset, end_offset, relation, label FROM corpus_notes WHERE revision=:r
 AND start_offset >= :a AND start_offset < :b ORDER BY start_offset LIMIT 60"""),
                {
                    "r": unit.revision,
                    "a": row.start_offset,
                    "b": row.start_offset + len(row.raw_text),
                },
            ).all()
        limit = 12000
        return {
            "provision_id": unit.id,
            "heading": row.heading,
            "hierarchy": list(row.path),
            "text": row.raw_text[:limit],
            "shortened": len(row.raw_text) > limit,
            "start": row.start_offset,
            "pdf_page": row.pdf_page,
            "end_page": row.end_page,
            "text_status": row.text_status,
            "clauses": catalogue.members[n][1:61],
            "chunks": [
                {
                    "id": c.id,
                    "provision_id": c.provision_id,
                    "start": c.start_offset,
                    "end": c.end_offset,
                    "tokens": c.token_count,
                }
                for c in chunks
            ],
            "notes": [
                {
                    "start": x.start_offset,
                    "end": x.end_offset,
                    "relation": x.relation,
                    "label": x.label,
                }
                for x in notes
            ],
        }

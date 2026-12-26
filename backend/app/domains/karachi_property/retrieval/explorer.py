"""What the local explorer page needs: one search, one provision, and the state of the index."""

from sqlalchemy import text
from sqlalchemy.engine import Engine

from . import vocabulary
from .general import GeneralConfig, GeneralRetriever, open_general, recommended
from .planner import open_planner
from .search import RetrievalConfig, SearchResult, with_changes
from .sufficiency import ResearchBuilder, assess

# The systems that the page can put side by side.
SYSTEMS = {
    "phase_2a": "Phase 2A baseline",
    "improved": "Improved search",
    "signals": "Improved search without the reranker",
    "laws_in_parallel": "Improved search with the best laws in parallel",
    "planner": "Improved search with a language model plan",
}


class Explorer:
    def __init__(self, engine: Engine, base: RetrievalConfig | None = None, retriever=None):
        self.builder = ResearchBuilder(
            retriever or open_general(engine, reranker=True, planner=open_planner())
        )
        self.base = base or RetrievalConfig()

    def configuration(self, system: str, changes: dict) -> RetrievalConfig:
        """The page may change how much is read. It cannot change the weights."""
        if system == "phase_2a":
            return with_changes(self.base, changes)
        kept = {k: v for k, v in changes.items() if k != "rerank"}
        config = with_changes(recommended(), kept)
        special = {
            "signals": {"rerank": False},
            "laws_in_parallel": {"hierarchy": "parallel"},
            "planner": {"planner": True},
        }
        return with_changes(config, special.get(system, {}))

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
            "systems": SYSTEMS,
            "planner": "ready" if getattr(retriever, "planner", None) else "off",
        }

    def search(self, query: str, changes: dict) -> dict:
        changes = dict(changes)
        system = changes.pop("system", "phase_2a")
        config = self.configuration(system, changes)
        found = self.builder.retriever.search(query, config)
        package = self.builder.package(found)
        assessment = research = None
        if isinstance(config, GeneralConfig):
            package, said = self.builder.join(found, package, assess(found, package))
            assessment = said.model_dump(mode="json")
            research = _research(self.builder.retriever, found)
        return {
            **package.model_dump(mode="json"),
            "system": system,
            "system_name": SYSTEMS[system],
            "assessment": assessment,
            "research": research,
        }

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


def _research(retriever: GeneralRetriever, found: SearchResult) -> dict:
    """How the search read the question and how the first candidates were put in order."""
    facts, analysis = found.facts, found.analysis
    rows = retriever.catalogue.instruments
    return {
        "searched_words": {name or "question": texts for name, texts in facts["variants"].items()},
        "dictionary": [
            list(pair)
            for pair in vocabulary.look_up(
                analysis.normalized, analysis.language, retriever.english
            )
        ],
        "jurisdiction": facts["area"].as_dict(),
        "excluded_laws": [
            {"title": rows[x.instrument]["title"], "basis": x.basis, "source": x.source}
            for x in facts["excluded"]
        ],
        "laws": [
            {"title": rows[retriever.laws[n]]["title"], "score": round(score, 3)}
            for n, score in facts.get("laws", [])[:10]
        ],
        "plan": facts["plan"].as_dict() if facts["plan"] else None,
        "candidates": [
            {
                "key": c.key,
                "before_reranking": c.fused_rank,
                "place": c.rank,
                "score": round(c.score, 3),
                "reranker": c.rerank_score,
                "ranks": c.ranks,
            }
            for c in found.candidates[:20]
        ],
    }

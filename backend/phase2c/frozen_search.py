"""The recommended Phase 2B search, called as the local page calls it, with passive measuring."""

import time
from dataclasses import asdict


class FrozenSearch:
    """Runs the same four steps as `Explorer.search` for the system named `improved`.

    The steps are repeated here only because the page throws away the ranking below its first ten
    results and the first coverage status. Nothing is searched twice.
    """

    def __init__(self, engine, baseline: dict | None = None):
        from sqlalchemy import event

        from app.domains.karachi_property.retrieval.general import open_general, recommended
        from app.domains.karachi_property.retrieval.search import RetrievalConfig
        from app.domains.karachi_property.retrieval.sufficiency import ResearchBuilder

        started = time.perf_counter()
        self.builder = ResearchBuilder(open_general(engine, reranker=True, planner=None))
        self.retriever = self.builder.retriever
        self.open_seconds = round(time.perf_counter() - started, 2)
        self.baseline = baseline is not None
        self.config = RetrievalConfig(**baseline) if self.baseline else recommended()
        self.spent = {"embedding_ms": 0.0, "database_ms": 0.0}
        embed = self.retriever.embedder.queries

        def timed(texts):
            at = time.perf_counter()
            try:
                return embed(texts)
            finally:
                self.spent["embedding_ms"] += (time.perf_counter() - at) * 1000

        self.retriever.embedder.queries = timed

        @event.listens_for(engine, "before_cursor_execute")
        def begin(connection, *_):
            connection.info["phase2c"] = time.perf_counter()

        @event.listens_for(engine, "after_cursor_execute")
        def end(connection, *_):
            at = connection.info.pop("phase2c", None)
            if at is not None:
                self.spent["database_ms"] += (time.perf_counter() - at) * 1000

    def identity(self) -> dict:
        return self.retriever.configuration(self.config)

    def __call__(self, question: str) -> tuple[dict, dict]:
        from app.domains.karachi_property.retrieval.sufficiency import assess

        self.spent.update(embedding_ms=0.0, database_ms=0.0)
        found = self.retriever.search(question, self.config)
        package = self.builder.package(found)
        before = package.coverage_status.status.value
        said = None
        if not self.baseline:
            package, said = self.builder.join(found, package, assess(found, package))
        return self.outcome(found, package, said, before), self.trace(found, package)

    def outcome(self, found, package, said, before) -> dict:
        units, laws = self.retriever.catalogue.units, self.retriever.catalogue.instruments
        analysis, facts = found.analysis, found.facts
        area = facts["area"].as_dict() if facts else None
        shown = sorted(
            [*package.primary_provisions, *package.judicial_material],
            key=lambda p: p.retrieval.rank or 999,
        )
        every = [*shown, *package.exceptions, *package.definitions, *package.related_provisions]
        parts = {p.provision_id: p for p in every}.values()
        words = sum(len(s.text) for p in parts for s in p.segments)
        ranked = []
        for c in found.candidates:
            unit = units[c.unit]
            law = laws[unit.instrument]
            ranked.append({
                "rank": c.rank, "key": c.key, "provision_id": unit.id, "law": unit.instrument,
                "role": law["role"], "territory": law["territory"],
                "applicability": law["applicability"], "score": round(c.score, 6),
                "rank_before_reranking": c.fused_rank, "exact": c.exact,
            })  # fmt: skip
        return {
            "language": analysis.language,
            "intent": None,  # The search has no such decision.
            "domains": dict(analysis.domains),
            "historical_year": analysis.historical_year,
            "jurisdiction": area,
            "laws_left_out": sorted({x.instrument for x in facts["excluded"]}) if facts else [],
            "ranked": ranked,
            "shown": [p.citation_key for p in shown],
            "added": {
                "exceptions": [p.citation_key for p in package.exceptions],
                "definitions": [p.citation_key for p in package.definitions],
                "related": [p.citation_key for p in package.related_provisions],
                "amendments": [
                    {"law": a.amending_instrument, "target": a.target_provision}
                    for a in package.amendments
                ],
            },
            "evidence_assessment": said.evidence_assessment.value if said else None,
            "retrieval_status": said.retrieval_status.value if said else None,
            "jurisdiction_matters": said.jurisdiction_matters if said else None,
            "version_status": said.version_status.value if said else None,
            "quotation_status": said.quotation_status.value if said else None,
            "reason_codes": said.reason_codes if said else [],
            "missing_facts": len(said.missing_facts) if said else None,
            "warnings": len(said.warnings) if said else None,
            "coverage_before_assessment": before,
            "coverage_status": package.coverage_status.status.value,
            "notices": len(found.notices),
            "citations": {
                "checked": len(package.citation_records),
                "valid": sum(c.valid for c in package.citation_records),
                "quotable": sum(c.may_be_quoted for c in package.citation_records),
            },
            "first_five": [
                {
                    "key": p.citation_key, "text_class": p.text_class,
                    "text_status": p.text_status, "copies_differ": p.copies_differ,
                    "changes_missing": p.amendment.chain_complete is False,
                    "url": p.url, "pdf_page": p.pdf_page,
                }
                for p in shown[:5]
            ],
            "context": {"provisions": len(parts), "characters": words},
            "timing": {
                **package.timing, **{k: round(v, 1) for k, v in self.spent.items()}
            },
        }  # fmt: skip

    def trace(self, found, package) -> dict:
        units = self.retriever.catalogue.units
        channels = {}
        for name, hits in found.channels.items():
            keys = [units[self.retriever.catalogue.unit_for_chunk(c)].key for c, _ in hits if c]
            channels[name] = list(dict.fromkeys(keys))[:50]
        laws = self.retriever.laws if found.facts else []
        return {
            "words_searched": found.facts.get("variants", {}) if found.facts else {},
            "channels": channels,
            "laws": [laws[n] for n, _ in found.facts.get("laws", [])] if found.facts else [],
            "candidates": [
                {
                    "key": c.key, "before": c.fused_rank, "after": c.rank, "ranks": c.ranks,
                    "parts": c.adjustments, "reranker": c.rerank_score,
                }
                for c in found.candidates
            ],
            "missing": package.missing_information,
        }  # fmt: skip


def settings_of(search: FrozenSearch) -> dict:
    return {k: list(v) if isinstance(v, tuple) else v for k, v in asdict(search.config).items()}

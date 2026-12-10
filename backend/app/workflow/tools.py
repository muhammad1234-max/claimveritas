"""Adapters reuse G3/G4 contracts; database transactions are owned by the caller."""

from app.retrieval.service import RetrievalService
from app.verification.service import QuoteVerifier


class CorpusTools:
    def __init__(self, retrieval: RetrievalService, verifier: QuoteVerifier):
        self.retrieval = retrieval
        self.verifier = verifier
        self.source = retrieval.repository.source

    def retrieve(self, query: str) -> dict:
        return self.retrieval.search(query, limit=5, candidate_limit=20, follow=False)

    def follow(self, query: str, seeds: list[str]) -> dict:
        if not seeds:
            return {"results": [], "diagnostics": {}}
        return self.retrieval.follow_references(
            query,
            seeds,
            max_depth=2,
            max_additional=10,
        )

    def verify(self, hit: dict, span: dict) -> dict:
        return self.verifier.verify_hit(hit, span)

    def serialize(self, citation: dict) -> dict:
        return self.verifier.serialize(citation)

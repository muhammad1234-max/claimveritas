"""G3 library interface for later tools; retrieved source text is not a verified quote."""

import time

from app.retrieval.ranking import bounded, identifier_labels, rrf, validate_query
from app.retrieval.traversal import traverse


class RetrievalService:
    def __init__(self, repository, encoder=None):
        self.repository = repository
        self.encoder = encoder

    def _vector(self, query):
        if self.encoder is None:
            raise ValueError("Cached local encoder required for semantic search.")
        return self.encoder.query_vector(query)

    def _present(self, hit):
        return dict(hit, section=self.repository.sections[hit["section_id"]])

    def search(
        self,
        query: str,
        *,
        limit: int = 5,
        candidate_limit: int = 20,
        mode: str = "hybrid",
        minimum: float = 0.35,
        follow: bool = True,
    ) -> dict:
        query = validate_query(query)
        bounded(limit, 20, "Result limit")
        bounded(candidate_limit, 20, "Candidate limit")
        if mode not in {"lexical", "semantic", "hybrid"}:
            raise ValueError("Unknown retrieval mode.")
        if limit > candidate_limit:
            raise ValueError("Result limit cannot exceed candidate limit.")
        if not -1 <= minimum <= 1:
            raise ValueError("Cosine minimum must be between -1 and 1.")
        started = time.perf_counter()
        lexical = (
            self.repository.lexical_search(query, candidate_limit) if mode != "semantic" else []
        )
        vector = self._vector(query) if mode != "lexical" else None
        semantic = (
            self.repository.semantic_search(vector, candidate_limit, minimum=minimum)
            if (vector is not None)
            else []
        )
        candidates = rrf(lexical, semantic)
        initial = [
            dict(r, origin="initial_search", hop_depth=0, path=[]) for r in candidates[:limit]
        ]
        label_set = {s["canonical_label"] for s in self.repository.sections.values()}
        diagnostics = {
            "empty_lexical_hits": mode != "semantic" and not lexical,
            "dense_only": bool(semantic) and not lexical,
            "empty_results": not candidates,
            "duplicate_method_hits": len(lexical) + len(semantic) - len(candidates),
            "explicit_outside_subset": [
                label for label in identifier_labels(query) if label not in label_set
            ],
            "coverage_warning": "Relevance is not proof of coverage, entailment or applicability.",
        }
        overlaps = []
        for i, first in enumerate(initial):
            a = self.repository.sections[first["section_id"]]
            for second in initial[i + 1 :]:
                b = self.repository.sections[second["section_id"]]
                if a["root_id"] == b["root_id"] and max(a["root_start"], b["root_start"]) < min(
                    a["root_end"], b["root_end"]
                ):
                    overlaps.append([a["id"], b["id"]])
        diagnostics["overlapping_initial_sections"] = overlaps
        linked = {"results": [], "diagnostics": {}}
        if follow and initial:
            linked = self.follow_references(
                query, [r["section_id"] for r in initial], vector=vector, minimum=minimum
            )
        return {
            "source": self.repository.source,
            "query": query,
            "mode": mode,
            "rrf_k": 60,
            "cosine_minimum": minimum,
            "lexical": [self._present(r) for r in lexical],
            "semantic": [self._present(r) for r in semantic],
            "candidates": [self._present(r) for r in candidates],
            "results": [self._present(r) for r in initial],
            "references": linked,
            "diagnostics": diagnostics,
            "duration_seconds": time.perf_counter() - started,
        }

    def follow_references(
        self,
        query: str,
        seeds: list[str],
        *,
        vector=None,
        max_depth=2,
        max_additional=10,
        minimum=0.35,
    ) -> dict:
        query = validate_query(query)
        repo = self.repository
        targets = sorted({r["to_section_id"] for r in repo.edges})
        lexical = repo.lexical_search(query, 347, ids=targets)
        semantic = repo.semantic_search(
            vector if vector is not None else self._vector(query), 347, ids=targets, minimum=-1
        )
        scores = {r["section_id"]: {"cosine": r["score"], "chunk": r["chunk"]} for r in semantic}
        for row in lexical:
            scores.setdefault(row["section_id"], {}).update(
                lexical=row["score"], identifier_match=row["identifier_match"]
            )
        result = traverse(
            repo.sections,
            repo.edges,
            repo.audited,
            seeds,
            scores,
            max_depth=max_depth,
            max_additional=max_additional,
            minimum=minimum,
        )
        result["results"] = [self._present(r) for r in result["results"]]
        for hit in result["results"]:
            if "chunk" in scores[hit["section_id"]]:
                hit["chunk"] = scores[hit["section_id"]]["chunk"]
        result["excluded_unreviewed_occurrences"] = repo.state["unreviewed_references"]
        result["excluded_unresolved_diagnostics"] = repo.state["reference_diagnostics"]
        return result

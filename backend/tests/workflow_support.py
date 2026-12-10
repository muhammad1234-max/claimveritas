"""Synthetic offline tools using G4 source-slice logic and explicitly scripted assessments."""

import copy
import hashlib
import time
from contextlib import contextmanager
from datetime import date

from app.core.model import MockModelClient
from app.verification.service import QuoteVerifier

TEXT = "A documented assessment is required."
CLAIM = "A documented assessment is required."
DOC = "synthetic-workflow-v1"
SID = DOC + ":SECTION_A"


def decomposition(*claims):
    cursor = 0
    spans = []
    for claim in claims:
        spans.append({"text": claim, "start": cursor, "end": cursor + len(claim)})
        cursor += len(claim) + 1
    return {"claims": spans, "ambiguous": False}


def selection(sid=SID):
    return {"spans": [{"section_id": sid, "start": 0, "end": len(TEXT)}]}


def assessment(conclusion="supports", confidence="adequate"):
    relation = conclusion if conclusion in {"supports", "contradicts"} else "context"
    return {
        "conclusion": conclusion,
        "confidence": confidence,
        "judgments": [
            {
                "evidence_id": "e1",
                "relation": relation,
                "explanation": "Scripted relation to e1 for a routing test.",
            }
        ],
    }


class SyntheticTools:
    def __init__(self):
        digest = hashlib.sha256(TEXT.encode()).hexdigest()
        self.source = {"document_version": DOC, "raw_sha256": digest}
        self.row = {
            "id": SID,
            "document_id": DOC,
            "canonical_label": "SECTION_A",
            "raw_text": TEXT,
            "raw_sha256": digest,
            "corpus_sha256": digest,
            "root_id": SID,
            "root_start": 0,
            "source_url": "https://example.invalid/fixture",
            "source_anchor": "fixture",
            "source_locator": [],
            "celex": "synthetic",
            "edition_type": "synthetic",
            "language": "eng",
            "publication_date": date(2026, 11, 18),
        }
        self.hit = {
            "section_id": SID,
            "section": self.row,
            "rank": 1,
            "ranks": {"lexical": 1},
            "scores": {"lexical": 1.0},
            "rrf_score": 1 / 61,
            "origin": "initial_search",
            "hop_depth": 0,
            "path": [],
        }
        self.searches = []
        self.follow_calls = []
        self.empty = False
        self.reject = False
        self.stale = False
        self.failure = None

    def retrieve(self, query):
        self.searches.append(query)
        if self.failure == "retrieve":
            raise RuntimeError("SECRET-TEST-DO-NOT-LOG")
        return {
            "source": self.source,
            "results": [] if self.empty else [copy.deepcopy(self.hit)],
            "diagnostics": {"empty_results": self.empty},
        }

    def follow(self, query, seeds):
        self.follow_calls.append((query, seeds))
        if self.failure == "follow":
            raise TimeoutError("SECRET-TEST-DO-NOT-LOG")
        return {"results": [], "diagnostics": {}}

    def verify(self, hit, span):
        if self.failure == "verify":
            raise RuntimeError("SECRET-TEST-DO-NOT-LOG")
        if self.reject or hit["section_id"] != SID:
            return {"verified": False, "reason": "source_mismatch"}
        return QuoteVerifier._verify(self.row, span)

    def serialize(self, citation):
        if self.failure == "serialize":
            raise RuntimeError("SECRET-TEST-DO-NOT-LOG")
        proof = QuoteVerifier._verify(
            self.row, {key: citation[key] for key in ("start", "end", "quote")}
        )
        if self.stale or proof != citation:
            return {"verified": False, "reason": "stale_citation"}
        return proof


@contextmanager
def successful_factory():
    yield MockModelClient([decomposition(CLAIM), selection(), assessment()]), SyntheticTools()


class BlockedTools(SyntheticTools):
    def retrieve(self, query):
        time.sleep(60)
        return super().retrieve(query)


@contextmanager
def blocked_factory():
    yield MockModelClient([decomposition(CLAIM)]), BlockedTools()


@contextmanager
def failed_factory():
    raise RuntimeError("SECRET-TEST-DO-NOT-LOG")
    yield  # pragma: no cover

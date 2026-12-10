"""Exercise G3 → G4 with authentic DB rows and stored hashes, using local CPU only."""

import copy
import json

import pytest
from sqlalchemy import text

from app.ingestion.embeddings import FastEmbedCPU, load_pin
from app.ingestion.snapshot import load_snapshot
from app.retrieval.service import RetrievalService
from app.verification.service import QuoteVerifier
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]


@pytest.fixture(scope="module")
def corpus():
    with repository() as repo:
        yield repo, QuoteVerifier(repo.connection, load_snapshot(ROOT / "data"))


def test_every_section_round_trips_original_text_and_root_offsets(corpus):
    repo, verifier = corpus
    assert len(repo.sections) == 347
    for sid, section in repo.sections.items():
        raw = section["raw_text"]
        result = verifier.verify_quote(sid, {"start": 0, "end": len(raw)})
        assert result["verified"] is True and result["quote"] == raw
        root = repo.sections[result["root_id"]]["raw_text"]
        assert root[result["root_start"] : result["root_end"]] == result["quote"]
        assert result["source_url"] == section["source_url"]
        assert result["canonical_section_id"] == sid
        assert verifier.serialize(json.loads(json.dumps(result))) == result


def test_overlapping_provisions_and_section_boundaries(corpus):
    repo, verifier = corpus
    sid = repo.document_id + ":ART_11_P1"
    section = repo.sections[sid]
    parent = section["parent_id"]
    phrase = "shall be drawn up before that system is placed on the market"
    child_proof = verifier.verify_quote(sid, phrase)
    parent_proof = verifier.verify_quote(parent, phrase)
    assert (child_proof["canonical_section_id"], parent_proof["canonical_section_id"]) == (
        sid,
        parent,
    )
    assert child_proof["root_start"] == parent_proof["root_start"]
    assert child_proof["start"] != parent_proof["start"]
    boundary = section["root_end"]
    overrun = repo.sections[parent]["raw_text"][boundary - 35 : boundary + 80]
    assert verifier.verify_quote(sid, overrun)["reason"] == "text_mismatch"
    assert (
        verifier.verify_quote(repo.document_id + ":ANNEX_IV", phrase)["reason"] == "text_mismatch"
    )


def test_database_disagreement_with_pinned_edition_fails_closed(corpus):
    repo, _ = corpus
    snapshot = load_snapshot(ROOT / "data")
    snapshot["manifest_sha256"] = "0" * 64  # Simulate an outdated pin in this caller only.
    verifier = QuoteVerifier(repo.connection, snapshot)
    assert verifier.verify_quote(repo.document_id + ":ART_11_P1", {"start": 30, "end": 40}) == {
        "verified": False,
        "reason": "source_mismatch",
    }


def test_normalized_quote_wrong_article_and_unknown_source(corpus):
    repo, verifier = corpus
    proposed = "The technical documentation of a high-risk AI system shall be drawn up"
    sid = repo.document_id + ":ART_11_P1"
    result = verifier.verify_quote(sid, proposed)
    assert result["verified"] and "\u00a0" in result["quote"]
    assert result["quote"] == repo.sections[sid]["raw_text"][result["start"] : result["end"]]
    assert (
        verifier.verify_quote(repo.document_id + ":ART_17", proposed)["reason"] == "text_mismatch"
    )
    for bad in [None, [], "ART_11_P1", "wrong-edition:ART_11_P1", sid + "' OR 1=1"]:
        assert verifier.verify_quote(bad, proposed) == {
            "verified": False,
            "reason": "unknown_section",
        }


def test_tampering_and_edition_invalidation_at_display_boundary(corpus):
    repo, verifier = corpus
    sid = repo.document_id + ":ART_11_P1"
    phrase = "technical documentation"
    start = repo.sections[sid]["raw_text"].index(phrase)
    result = verifier.verify_quote(sid, {"start": start, "end": start + len(phrase)})
    assert result["verified"]
    for changes in [
        {"quote": "X" * len(result["quote"])},
        {"start": result["start"] + 1},
        {"canonical_section_id": repo.document_id + ":ART_11"},
        {"source_url": "evil"},
        {"document_version": "other"},
        {"corpus_sha256": "0" * 64},
        {"section_sha256": "1" * 64},
        {"celex": "other"},
        {"root_end": 10},
        {"source_locator": [*result["source_locator"], 999]},
        {"root_start": float(result["root_start"])},
        {"verified": False},
        {"extra": "injected"},
    ]:
        assert verifier.serialize(dict(result, **changes)) == {
            "verified": False,
            "reason": "stale_citation",
        }


def test_retrieved_hit_binding_and_cross_chunk_span(corpus):
    repo, verifier = corpus
    sid, boundary = repo.connection.execute(
        text(
            "SELECT section_id,start_offset FROM embedding_chunks "
            "WHERE ordinal=1 ORDER BY section_id LIMIT 1"
        )
    ).one()
    hit = RetrievalService(repo).search(
        repo.sections[sid]["canonical_label"], mode="lexical", follow=False
    )["lexical"][0]
    result = verifier.verify_hit(hit, {"start": boundary - 12, "end": boundary + 12})
    assert result["canonical_section_id"] == sid
    assert result["quote"] == repo.sections[sid]["raw_text"][boundary - 12 : boundary + 12]
    for change in [
        {"id": repo.document_id + ":ART_16"},
        {"raw_text": "fabricated"},
        {"source_url": "other"},
        {"document_id": "other"},
    ]:
        forged = copy.deepcopy(hit)
        forged["section"].update(change)
        assert verifier.verify_hit(forged, result["quote"])["reason"] == "source_mismatch"
    assert (
        verifier.verify_hit(dict(hit, section_id=repo.document_id + ":ART_16"), result["quote"])[
            "reason"
        ]
        == "source_mismatch"
    )


@pytest.mark.model
def test_real_reference_hop_to_verified_citation(corpus):
    repo, verifier = corpus
    encoder = FastEmbedCPU(ROOT / ".cache/fastembed", load_pin(ROOT / "data/embedding_model.json"))
    search = RetrievalService(repo, encoder).search(
        "technical documentation prepared before placing a system on the market"
    )
    for ranking in ("semantic", "results"):
        initial = search[ranking][0]
        raw = repo.sections[initial["section_id"]]["raw_text"]
        assert verifier.verify_hit(initial, {"start": 0, "end": len(raw)})["quote"] == raw
    hit = next(
        r for r in search["references"]["results"] if r["section"]["canonical_label"] == "ART_9"
    )
    assert hit["hop_depth"] == 2
    result = verifier.verify_hit(hit, "Risk management system")
    assert result["canonical_section_id"] == hit["section_id"]
    assert verifier.serialize(result)["quote"] == "Risk management system"

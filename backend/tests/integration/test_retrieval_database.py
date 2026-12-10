"""Read-only tests of the verified development corpus; never rewrite its embeddings."""

import json
from contextlib import contextmanager

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.core.config import Settings
from app.ingestion.embeddings import FastEmbedCPU, digest, load_pin
from app.ingestion.snapshot import load_snapshot
from app.ingestion.storage import source_records
from app.retrieval.repository import CorpusRepository
from app.retrieval.service import RetrievalService
from app.retrieval.traversal import traverse
from tests.g2_support import ROOT

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]


@contextmanager
def repository():
    url = make_url(Settings(_env_file=ROOT / ".env").database_url.get_secret_value())
    if url.host not in {"127.0.0.1", "localhost", "::1"}:
        raise ValueError("Only the local development corpus may be used by these tests.")
    engine = create_engine(url, connect_args={"connect_timeout": 5}, hide_parameters=True)
    try:
        with engine.connect().execution_options(isolation_level="REPEATABLE READ") as connection:
            with connection.begin():
                connection.execute(text("SET TRANSACTION READ ONLY"))
                connection.execute(text("SET LOCAL statement_timeout='5s'"))
                yield CorpusRepository(
                    connection,
                    load_snapshot(ROOT / "data"),
                    load_pin(ROOT / "data/embedding_model.json"),
                )
    finally:
        engine.dispose()


def labels(repo, hits):
    return [repo.sections[r["section_id"]]["canonical_label"] for r in hits]


def test_lexical_legal_terms_identifiers_and_parameterization():
    with repository() as repo:
        assert "ART_17" in labels(repo, repo.lexical_search('"quality management system"', 5))
        for query in ["ART_6_P2", "Article 6(2)", repo.document_id + ":ART_6_P2"]:
            assert labels(repo, repo.lexical_search(query, 1)) == ["ART_6_P2"]
        assert repo.lexical_search("the and or") == []
        assert repo.lexical_search("zzzxxyyunknown") == []
        repo.lexical_search("'); DROP TABLE sections; --")
        assert repo.connection.execute(text("SELECT count(*) FROM sections")).scalar_one() == 347


def test_semantic_uses_long_section_chunks_and_keeps_original_offsets():
    with repository() as repo:
        row = (
            repo.connection.execute(
                text(
                    "SELECT section_id,embedding::text AS vector,ordinal "
                    "FROM embedding_chunks WHERE ordinal>0 "
                    "ORDER BY ordinal DESC,section_id LIMIT 1"
                )
            )
            .mappings()
            .one()
        )
        hits = repo.semantic_search(json.loads(row["vector"]), 20, minimum=0.9)
        assert len({r["section_id"] for r in hits}) == len(hits)
        hit = next(r for r in hits if r["section_id"] == row["section_id"])
        assert hit["score"] == pytest.approx(1, abs=1e-6)
        assert hit["chunk"]["ordinal"] == row["ordinal"]
        chunk = hit["chunk"]
        raw = repo.sections[hit["section_id"]]["raw_text"]
        assert digest(raw[chunk["start"] : chunk["end"]].encode()) == chunk["raw_sha256"]
        assert repo.semantic_search(json.loads(row["vector"]), ids=[]) == []


def test_trusted_view_matches_only_frozen_audit():
    with repository() as repo:
        assert len(repo.edges) == len(repo.audited) == 12
        assert all(e == repo.audited[e["id"]] for e in repo.edges)
        records = source_records(load_snapshot(ROOT / "data"))
        all_rows = records["section_references"] + records["reference_diagnostics"]
        scores = {sid: {"cosine": 0.8} for sid in repo.sections}
        seeds = [repo.document_id + ":ART_43_P2"]
        result = traverse(repo.sections, all_rows, repo.audited, seeds, scores)
        expected = traverse(repo.sections, repo.edges, repo.audited, seeds, scores)
        assert result["results"] == expected["results"]
        assert result["diagnostics"]["invalid_or_unreviewed_edges"] == 169
        assert (
            repo.connection.execute(
                text("SELECT count(*) FROM section_references WHERE NOT verified")
            ).scalar_one()
            == 112
        )
        assert (
            repo.connection.execute(text("SELECT count(*) FROM reference_diagnostics")).scalar_one()
            == 57
        )


@pytest.mark.model
def test_real_hybrid_known_provisions_determinism_and_two_hop_path():
    encoder = FastEmbedCPU(ROOT / ".cache/fastembed", load_pin(ROOT / "data/embedding_model.json"))
    with repository() as repo:
        service = RetrievalService(repo, encoder)
        first = service.search("quality management system", follow=False)
        second = service.search("quality management system", follow=False)
        for key in ["lexical", "semantic", "candidates", "results", "diagnostics"]:
            assert first[key] == second[key]
        assert "ART_17" in labels(repo, first["results"])
        assert len(first["results"]) == 5 and len(first["candidates"]) <= 40
        technical = service.search(
            "technical documentation prepared before placing a system on the market", follow=False
        )
        assert {"ART_11", "ART_11_P1", "ANNEX_IV"} & set(labels(repo, technical["results"]))
        # Development case: checking technical-documentation requirements needs the
        # risk-management provision explicitly named by Annex IV item 5.
        expanded = service.search(
            "technical documentation prepared before placing a system on the market"
        )
        assert "ART_9" not in labels(repo, expanded["results"])
        risk = next(
            r
            for r in expanded["references"]["results"]
            if r["section"]["canonical_label"] == "ART_9"
        )
        assert risk["hop_depth"] == 2
        assert [r["target_label"] for r in risk["path"] if r["kind"] == "reference"] == [
            "ANNEX_IV",
            "ART_9",
        ]
        assert first["diagnostics"]["overlapping_initial_sections"]
        linked = service.follow_references(
            "quality management system internal control conformity assessment",
            [repo.document_id + ":ART_43_P2"],
        )
        target = next(r for r in linked["results"] if r["section_id"].endswith(":ART_17"))
        assert target["hop_depth"] == 2
        assert target["rank"] == 2
        chunk = target["chunk"]
        raw = target["section"]["raw_text"]
        assert digest(raw[chunk["start"] : chunk["end"]].encode()) == chunk["raw_sha256"]
        assert [s["kind"] for s in target["path"]] == ["reference", "containment", "reference"]
        assert all(
            s["reference_id"] in repo.audited
            for r in linked["results"]
            for s in r["path"]
            if s["kind"] == "reference"
        )
        assert all(
            s[k] in repo.sections
            for r in linked["results"]
            for s in r["path"]
            for k in ["from_section_id", "to_section_id"]
        )
        assert (
            service.follow_references("risk management", [repo.document_id + ":ANNEX_IV_ITEM_2"])[
                "results"
            ]
            == []
        )
        empty = service.search("zzzxxyyunknown", minimum=1, follow=False)
        assert empty["results"] == [] and empty["diagnostics"]["empty_results"]
        excluded = service.search("Article 99", mode="lexical", follow=False)
        assert excluded["diagnostics"]["explicit_outside_subset"] == ["ART_99"]
        json.dumps(first)


@pytest.mark.model
def test_independent_modes_dense_only_and_actual_reference_cycle():
    encoder = FastEmbedCPU(ROOT / ".cache/fastembed", load_pin(ROOT / "data/embedding_model.json"))
    with repository() as repo:
        service = RetrievalService(repo, encoder)
        lexical = service.search("quality management system", mode="lexical", follow=False)
        assert lexical["semantic"] == [] and lexical["lexical"]
        dense = service.search("zzzxxyyunknown", mode="semantic", minimum=-1, follow=False)
        assert dense["lexical"] == [] and dense["diagnostics"]["dense_only"]
        assert len(dense["semantic"]) == 20
        cycle = service.follow_references(
            "high-risk systems Article 6 Annex III", [repo.document_id + ":ART_6_P2"], minimum=-1
        )
        assert labels(repo, cycle["results"]) == ["ANNEX_III"]
        assert cycle["diagnostics"]["cycles_or_duplicate_targets"] >= 1
        assert cycle["excluded_unreviewed_occurrences"] == 112
        assert cycle["excluded_unresolved_diagnostics"] == 57

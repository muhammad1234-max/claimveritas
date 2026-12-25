"""Migration 0007, the index and the search on real PostgreSQL with pgvector, without a model."""

import json

import numpy
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.domains.karachi_property.legal_corpus.sources import CorpusError
from app.domains.karachi_property.retrieval import graph, store
from app.domains.karachi_property.retrieval.evidence import PackageBuilder
from app.domains.karachi_property.retrieval.models import ModelUnavailable
from app.domains.karachi_property.retrieval.search import RetrievalConfig
from tests.integration.database_support import disposable_database, migrate
from tests.retrieval_support import (
    LAWS,
    WordEmbedder,
    WordReranker,
    build_index,
    corpus,
    retriever,
)

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]
QUESTION = "Can the landlord evict the tenant from the premises?"


def scalar(engine, query, **values):
    with engine.connect() as connection:
        return connection.execute(text(query), values).scalar()


@pytest.fixture(scope="module")
def ready(tmp_path_factory):
    """One finished index for the tests that only read."""
    with disposable_database() as (engine, _target):
        embedder = WordEmbedder()
        build_index(engine, tmp_path_factory.mktemp("corpus"), embedder)
        yield engine, retriever(engine, embedder, WordReranker())


@pytest.fixture(scope="module")
def builder(ready):
    return PackageBuilder(ready[1])


@pytest.fixture
def database():
    with disposable_database() as (engine, target):
        yield engine, target


def test_the_migration_adds_only_corpus_tables_and_reverses(database):
    engine, target = database
    count = "SELECT count(*) FROM information_schema.tables WHERE table_name LIKE 'corpus\\_%'"
    others = (
        "SELECT count(*) FROM information_schema.tables WHERE table_schema='public' "
        "AND table_name NOT LIKE 'corpus\\_%'"
    )
    before = scalar(engine, others)
    assert scalar(engine, count) == 15
    migrate(target, "0006_zoning_coverage", down=True)
    assert scalar(engine, count) == 0 and scalar(engine, others) == before
    migrate(target)
    assert scalar(engine, count) == 15


def test_import_chunks_and_vectors_are_not_made_twice(database, tmp_path):
    engine, _target = database
    embedder = WordEmbedder()
    made, chunking, profile = build_index(engine, tmp_path, embedder)
    calls = embedder.calls
    assert store.import_corpus(engine, made)["status"] == "unchanged"
    again = store.embed_chunks(engine, embedder, chunking)
    assert again["vectors_written"] == 0 and embedder.calls == calls
    # A new version with one changed law keeps the rows of the others.
    changed = dict(LAWS) | {
        "test-sale": ([*LAWS["test-sale"][0][:-1], "4. Savings.\u2014 Changed words. " * 9],
                      *LAWS["test-sale"][1:])
    }  # fmt: skip
    result = store.import_corpus(engine, corpus(tmp_path / "second", "2", changed))
    assert result["documents_written"] == 1 and result["documents_reused"] == 3
    # The finished index still answers from the old version.
    with engine.connect() as connection:
        assert store.active_run(connection)["version"] == "1"


def test_a_failed_build_leaves_the_index_in_use(database, tmp_path):
    engine, _target = database
    _made, chunking, profile = build_index(engine, tmp_path, WordEmbedder())
    with engine.connect() as connection:
        good = store.active_run(connection)["id"]
    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE corpus_embeddings DISABLE TRIGGER USER"))
        connection.execute(
            text("DELETE FROM corpus_embeddings WHERE input_sha256 IN "
                 "(SELECT input_sha256 FROM corpus_embeddings LIMIT 1)")
        )  # fmt: skip
    result = store.activate(engine, chunking, profile, {})
    assert not result["active"] and result["problems"]["chunks_without_a_vector"] == 1
    with engine.connect() as connection:
        assert store.active_run(connection)["id"] == good


def test_vectors_of_two_models_are_never_mixed(ready):
    engine, _search = ready
    with pytest.raises(CorpusError, match="not the one that built"):
        retriever(engine, WordEmbedder("test/other"))
    with engine.connect() as connection, pytest.raises(DBAPIError):
        profile = connection.execute(text("SELECT id FROM corpus_embedding_profiles")).scalar()
        connection.execute(
            text("INSERT INTO corpus_embeddings VALUES (:p,:i,'[1,2,3]')"),
            {"p": profile, "i": "0" * 64},
        )


def test_source_text_cannot_be_changed(ready):
    engine, _search = ready
    with engine.connect() as connection, pytest.raises(DBAPIError):
        connection.execute(text("UPDATE corpus_provisions SET raw_text='other words'"))


def test_page_positions_match_the_stored_text(ready):
    """A page break has two characters. An older import counted one, and later pages moved."""
    engine, _search = ready
    assert (
        scalar(
            engine,
            """
SELECT count(*) FROM corpus_provisions p JOIN corpus_pages g
 ON g.revision=p.revision AND g.page=p.pdf_page
WHERE p.pdf_page=p.end_page
 AND substr(g.raw_text, p.start_offset-g.start_offset+1, length(p.raw_text)) <> p.raw_text""",
        )
        == 0
    )  # noqa: E501
    assert scalar(engine, "SELECT max(pdf_page) FROM corpus_provisions") >= 5


@pytest.mark.parametrize("mode", ["exact", "lexical", "semantic", "hybrid"])
def test_every_mode_finds_the_section(ready, mode):
    _engine, search = ready
    asked = "Section 3 Test Premises Ordinance" if mode == "exact" else QUESTION
    found = search.search(asked, RetrievalConfig(mode=mode)).candidates
    assert "test-rent:s3" in [c.key for c in found[:2]]
    assert [c.key for c in found] == [
        c.key for c in search.search(asked, RetrievalConfig(mode=mode)).candidates
    ]


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("Section 3 Test Premises Ordinance", "test-rent:s3"),
        ("Section 3 Test Sale Act", "test-sale:s3"),
        ("Section 3-A Test Sale Act", "test-sale:s3-A"),
        ("Test Sale Act 1985 section 2", "test-sale:s2"),
    ],
)
def test_the_same_number_in_two_laws_is_not_confused(ready, query, expected):
    engine, _search = ready
    first = retriever(engine).search(query).candidates[0]  # No model at all.
    assert first.key == expected and first.exact == "INSTRUMENT_AND_NUMBER"


def test_a_number_that_does_not_exist_is_not_replaced(ready):
    result = ready[1].search("Section 30 Test Sale Act")
    assert not any(c.exact for c in result.candidates)


def test_without_a_model_word_search_still_works(ready):
    engine, _search = ready
    search = retriever(engine)
    result = search.search(QUESTION, RetrievalConfig(rerank=True))
    assert result.candidates and len(result.notices) == 2
    with pytest.raises(ModelUnavailable):
        search.search(QUESTION, RetrievalConfig(mode="semantic"))


def test_a_model_that_fails_does_not_stop_the_search(ready):
    engine, _search = ready

    class Broken(WordEmbedder):
        def queries(self, texts):
            raise MemoryError

    result = retriever(engine, Broken()).search(QUESTION)
    assert result.candidates and "MemoryError" in result.notices[0]


def test_approximate_and_exact_vector_search_agree(ready):
    search = ready[1]
    lists = [
        search.search(QUESTION, RetrievalConfig(mode="semantic", exact_vectors=x)).channels
        for x in (True, False)
    ]
    assert [c for c, _ in lists[0]["semantic"]] == [c for c, _ in lists[1]["semantic"]]


def test_each_candidate_keeps_how_it_was_found(ready):
    top = ready[1].search(QUESTION).candidates[0]
    assert set(top.ranks) == set(top.scores) >= {"lexical", "semantic"}
    keys = [c.key for c in ready[1].search(QUESTION).candidates]
    assert len(keys) == len(set(keys))  # Long sections have many chunks and one place.


def test_reranking_changes_only_the_order_inside_the_pool(ready):
    plain = ready[1].search(QUESTION, RetrievalConfig(rerank_pool=5))
    again = ready[1].search(QUESTION, RetrievalConfig(rerank=True, rerank_pool=5))
    assert {c.key for c in plain.candidates} == {c.key for c in again.candidates}
    assert all(c.rerank_score is not None for c in again.candidates[:5])
    assert [c.key for c in plain.candidates[5:]] == [c.key for c in again.candidates[5:]]


def test_references_are_followed_with_their_words_and_never_in_a_circle(ready):
    engine, search = ready
    rows = search.catalogue
    seed = rows.by_key["test-rent:s3"][0]
    with engine.connect() as connection:
        for hops in (1, 2):  # Sections 3 and 5 name each other.
            found, _ = graph.expand(connection, rows, search.run["dataset"], [seed], hops=hops)
            assert [rows.units[r.unit].key for r in found] == ["test-rent:s5"]
            assert found[0].relations == {"SUBJECT_TO", "REFERENCES"}
            assert {s.verification for p in found[0].paths for s in p} == {"MACHINE_EXTRACTED"}
        nothing, _ = graph.expand(connection, rows, search.run["dataset"], [seed], limit=0)
        both = [seed, rows.by_key["test-rent:s5"][0]]
        found, between = graph.expand(connection, rows, search.run["dataset"], both)
        loose = graph.unresolved(connection, rows, search.run["dataset"], both)
    assert nothing == [] and found == [] and set(between) == set(both)
    assert [r["reference_text"] for r in loose] == ["notice as required"]


def test_the_package_holds_source_words_and_every_limit(builder):
    package = builder.build("Section 3 Test Premises Ordinance")
    first = package.primary_provisions[0]
    assert first.provision_id == "test-rent:s3" and first.text_class == "EXACT_SOURCE_TEXT"
    assert all(first.citation.checks.values())
    assert first.segments[0].text.startswith("3. Eviction of tenant")
    assert first.url.endswith(f"#page={first.pdf_page}")
    assert first.amendment.recorded_changes == 1
    assert package.amendments[0].amending_instrument == "test-rent-am"
    assert package.amendments[0].verification == "MACHINE_EXTRACTED"
    shown = {p.provision_id for p in package.primary_provisions} | {
        p.provision_id for p in package.exceptions
    }
    assert "test-rent:s5" in shown
    assert "answer" not in json.dumps(package.model_dump(mode="json")).split('"disclaimer"')[0]
    assert {c.provision_id for c in package.citation_records} >= shown


def test_a_scan_is_marked_and_a_historical_law_is_kept(builder):
    package = builder.build("Test Port Rules rule 2")
    scan = next(p for p in package.primary_provisions if p.provision_id == "test-port:r2")
    assert not scan.eligibility["quotable"] and scan.text_class != "EXACT_SOURCE_TEXT"
    assert scan.amendment.applicability == "HISTORICAL"
    assert any("historical" in w for w in scan.warnings)


def test_changed_source_text_is_never_shown(builder, monkeypatch):
    from app.domains.karachi_property.retrieval import evidence

    real = evidence.Source.__init__

    def damaged(self, *args):
        real(self, *args)
        for name, row in self.rows.items():
            self.rows[name] = dict(row) | {"raw_text": row["raw_text"].replace("Eviction", "Gift")}

    monkeypatch.setattr(evidence.Source, "__init__", damaged)
    package = builder.build("Section 3 Test Premises Ordinance")
    first = package.primary_provisions[0]
    assert not first.citation.valid and first.segments == []
    assert first.text_class == "NOT_SHOWN" and not first.eligibility["quotable"]
    assert not package.citation_records[0].may_be_quoted


def test_prune_keeps_the_index_in_use(database, tmp_path):
    engine, _target = database
    embedder = WordEmbedder()
    made, first, _profile = build_index(engine, tmp_path, embedder)
    build_index(engine, tmp_path, embedder, strategy="leaf")
    store.prune(engine)
    assert scalar(engine, "SELECT count(*) FROM corpus_chunkings") == 1
    assert scalar(engine, "SELECT count(*) FROM corpus_chunks WHERE chunking=:c", c=first) == 0
    assert retriever(engine, embedder).search(QUESTION).candidates
    assert numpy.isfinite(scalar(engine, "SELECT count(*) FROM corpus_embeddings"))

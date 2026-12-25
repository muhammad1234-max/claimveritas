"""Chunking, eligibility, query analysis and coverage. No database and no model."""

import pytest

from app.domains.karachi_property.legal_corpus.sources import CorpusError
from app.domains.karachi_property.retrieval.chunking import ChunkConfig, DocumentChunker
from app.domains.karachi_property.retrieval.coverage import CoverageStatus, decide
from app.domains.karachi_property.retrieval.eligibility import citation_key
from app.domains.karachi_property.retrieval.evaluation import bank_question, ranking_metrics
from app.domains.karachi_property.retrieval.models import ModelUnavailable, checked, spec
from app.domains.karachi_property.retrieval.query import TitleBook, analyse
from app.domains.karachi_property.retrieval.search import Candidate, RetrievalConfig
from tests.retrieval_support import corpus, count

ROWS = [
    dict(id="srpo-1979", title="Sindh Rented Premises Ordinance", year=1979, type="ORDINANCE",
         role="PRINCIPAL"),
    dict(id="specific-relief-1877", title="Specific Relief Act", year=1877, type="ACT",
         role="PRINCIPAL"),
    dict(id="tpa-1882", title="Transfer of Property Act", year=1882, type="ACT",
         role="PRINCIPAL"),
    dict(id="registration-1908", title="Registration Act", year=1908, type="ACT",
         role="PRINCIPAL"),
    dict(id="kbtpr-2002", title="Karachi Building and Town Planning Regulations", year=2002,
         type="REGULATIONS", role="PRINCIPAL"),
    dict(id="illegal-dispossession-2005", title="Illegal Dispossession Act", year=2005, type="ACT",
         role="PRINCIPAL"),
]  # fmt: skip
TITLES = TitleBook(ROWS)


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    return corpus(tmp_path_factory.mktemp("corpus"))


def build(made, document, **config):
    chunker = DocumentChunker(made, document, ChunkConfig(**config), count)
    return chunker.build(), chunker


@pytest.mark.parametrize("strategy", ["packed", "leaf"])
def test_chunks_cover_the_law_keep_their_offsets_and_stay_below_the_limit(made, strategy):
    chunks, chunker = build(made, "test-rent", max_tokens=80, strategy=strategy)
    text = made.text("test-rent")
    assert not chunker.failures
    assert all(c.token_count <= 80 for c in chunks)
    for chunk in chunks:
        parent = made.provisions[chunk.unit_id]
        assert parent.start <= chunk.start < chunk.end <= parent.end
        assert text[chunk.start : chunk.end].split()[0] in chunk.text
        assert "Test Premises Ordinance" in chunk.prefix
    # Section 3 is long. Its parts belong to one parent and no word is lost.
    long = [c for c in chunks if c.unit_id == "test-rent:s3"]
    assert len(long) > 3
    assert all(f"Condition {n} " in " ".join(c.text for c in long) for n in range(60))


def test_a_chunk_never_joins_two_sections(made):
    chunks, _ = build(made, "test-sale")
    assert {c.unit_id for c in chunks} == {f"test-sale:s{n}" for n in ("1", "2", "3", "3-A", "4")}
    assert len({c.unit_id for c in chunks if "Part performance" in c.text}) == 1


def test_chunking_has_an_identity_for_each_configuration():
    assert ChunkConfig().identity == ChunkConfig().identity
    assert len({ChunkConfig(max_tokens=n).identity for n in (256, 384, 512)}) == 3


def test_a_scan_may_be_context_but_never_a_quotation(made):
    scan = made.eligibility["test-port:r2"]
    typed = made.eligibility["test-rent:s4"]
    assert scan.indexable and not scan.quotable and not scan.numerical
    assert typed.quotable and typed.numerical and typed.candidate


def test_copies_of_one_provision_share_a_key(made):
    assert citation_key(made, made.provisions["test-sale:s3-A"]) == "test-sale:s3-A"


@pytest.mark.parametrize(
    ("query", "instrument", "number"),
    [
        ("Section 15 Sindh Rented Premises Ordinance", "srpo-1979", "15"),
        ("Specific Relief Act section 9", "specific-relief-1877", "9"),
        ("Registration Act 1908 section 17", "registration-1908", "17"),
        ("KBTPR regulation 25-3.1", "kbtpr-2002", "25-3.1"),
        ("Transfer of Property Act section 54", "tpa-1882", "54"),
        ("s. 53-A TPA", "tpa-1882", "53-A"),
    ],
)
def test_citations_are_read_exactly(query, instrument, number):
    found = analyse(query, TITLES)
    assert [i.id for i in found.instruments] == [instrument]
    assert [i.number.upper() for i in found.identifiers] == [number]


def test_a_law_can_be_named_without_a_section():
    found = analyse("Illegal Dispossession Act 2005", TITLES)
    assert [i.id for i in found.instruments] == ["illegal-dispossession-2005"]
    assert not found.identifiers
    assert found.historical_year is None  # The year belongs to the title.


@pytest.mark.parametrize(
    ("query", "language"),
    [
        ("Can I be removed from a rented shop?", "en"),
        ("Makan malik kiraya kitna barha sakta hai?", "roman-ur"),
        ("کیا مالک مکان کرایہ دار کو نکال سکتا ہے؟", "ur"),
    ],
)
def test_the_original_question_is_kept_and_only_expanded_beside_it(query, language):
    found = analyse(query, TITLES)
    assert found.query == query and found.language == language
    assert "rent" in found.expansion.lower()


def test_a_place_is_taken_only_from_the_question():
    assert not analyse("Can I build a third floor?", TITLES).territories
    clifton = analyse("Which land use rules apply to a plot in Clifton?", TITLES)
    assert clifton.jurisdiction_note


def candidate(key="a:s1", **ranks):
    return Candidate(key, 0, 0, ranks=ranks)


def status_of(query, items, *, allowed=True, conflicts=(), meaning=True):
    return decide(
        analyse(query, TITLES), items, evidence_allowed=lambda c: allowed,
        conflicts=list(conflicts), meaning_searched=meaning,
    )[0]  # fmt: skip


def test_coverage_is_decided_by_fixed_rules():
    both = [candidate(lexical=1, semantic=2)]
    question = "Can the landlord evict a tenant who does not pay rent?"
    assert status_of(question, both) == CoverageStatus.RELEVANT_EVIDENCE_FOUND
    assert status_of(question, [candidate(lexical=1)]) == CoverageStatus.PARTIAL_EVIDENCE_FOUND
    assert status_of(question, []) == CoverageStatus.INSUFFICIENT_EVIDENCE
    assert status_of(question, both, allowed=False) == CoverageStatus.INSUFFICIENT_EVIDENCE
    assert status_of(question, both, conflicts=["x"]) == CoverageStatus.CONFLICTING_SOURCES
    assert status_of("Will I win my eviction case?", both) in {
        CoverageStatus.OUTSIDE_CORPUS_COVERAGE,
        CoverageStatus.INSUFFICIENT_EVIDENCE,
    }
    assert status_of("What does section 15 say?", both) == CoverageStatus.CLARIFICATION_NEEDED
    assert status_of("Best biryani recipe", both) == CoverageStatus.OUTSIDE_CORPUS_COVERAGE


def test_a_missing_number_is_never_replaced_by_a_similar_one():
    question = "Section 99 Sindh Rented Premises Ordinance"
    assert status_of(question, [candidate(lexical=1, semantic=1)]) == (
        CoverageStatus.PARTIAL_EVIDENCE_FOUND
    )


def test_ranking_metrics():
    found = ranking_metrics(["x:s1", "a:s1", "b:s2"], [["a:s1", "a:s9"], ["b:s2"]], ["x:s1"])
    assert found["first"] == 2 and found["mrr"] == 0.5
    assert found["provision_hit1"] == 0 and found["provision_hit5"] == 1
    assert found["recall5"] == 1 and found["instrument_hit1"] == 0
    assert found["precision5"] == 0.6
    perfect = ranking_metrics(["a:s1", "b:s2"], [["a:s1"], ["b:s2"]], [])
    assert perfect["ndcg10"] == 1
    nothing = ranking_metrics([], [["a:s1"]], [])
    assert nothing["mrr"] == nothing["ndcg10"] == nothing["recall10"] == 0


def test_bank_labels_name_provisions_and_not_copies():
    found = bank_question(
        dict(id="Q1", language="en", category="RENT", question="?", coverage="PARTIALLY_SUPPORTED",
             candidate_provisions=["srpo-1979--sja:s15", "srpo-1979:s15", "tpa-1882:s54~2"])
    )  # fmt: skip
    assert found["evidence_groups"] == [["srpo-1979:s15"], ["tpa-1882:s54"]]


@pytest.mark.parametrize(
    "changes",
    [{"mode": "magic"}, {"reference_hops": 3}, {"reference_limit": 13}, {"top_k": 0},
     {"rerank_pool": 51}],
)  # fmt: skip
def test_limits_of_the_configuration(changes):
    with pytest.raises(CorpusError):
        RetrievalConfig(**changes)


def test_vectors_are_checked(tmp_path):
    import numpy

    assert numpy.allclose(numpy.linalg.norm(checked(numpy.ones((2, 4)), 4), axis=1), 1)
    with pytest.raises(CorpusError):
        checked(numpy.ones((2, 5)), 4)
    with pytest.raises(CorpusError):
        checked(numpy.full((1, 4), numpy.nan), 4)


def test_a_missing_model_is_reported_and_not_downloaded(tmp_path):
    from app.domains.karachi_property.retrieval.models import LocalEmbedder

    with pytest.raises(ModelUnavailable):
        LocalEmbedder(spec("multilingual-e5-small"), cache=tmp_path).queries(["rent"])
    assert not list(tmp_path.iterdir())

"""The Phase 2B search on a small made-up corpus in a disposable database, without a real model."""

import json
from dataclasses import asdict

import numpy
import pytest

from app.domains.karachi_property.legal_corpus.sources import CorpusError
from app.domains.karachi_property.retrieval import general, planner, sufficiency
from app.domains.karachi_property.retrieval.explorer import SYSTEMS, Explorer
from app.domains.karachi_property.retrieval.general import CHANNELS, GeneralConfig, GeneralRetriever
from app.domains.karachi_property.retrieval.search import RetrievalConfig
from tests.integration.database_support import disposable_database
from tests.retrieval_support import WordEmbedder, WordReranker, build_index, retriever

pytestmark = [pytest.mark.database, pytest.mark.allow_hosts(["127.0.0.1", "::1"])]
QUESTION = "Can the landlord evict the tenant from the premises?"
CONFIG = GeneralConfig(topic_list="full")


@pytest.fixture(scope="module")
def ready(tmp_path_factory):
    with disposable_database() as (engine, _target):
        embedder, folder = WordEmbedder(), tmp_path_factory.mktemp("corpus")
        build_index(engine, folder, embedder)
        search = GeneralRetriever(
            engine, embedder, WordReranker(), cache=None, vectors=folder / "vectors"
        )
        yield engine, search, folder


def keys(found):
    return [c.key for c in found.candidates]


def test_the_phase_2a_search_is_unchanged_in_the_new_class(ready):
    engine, search, _folder = ready
    old = retriever(engine, WordEmbedder(), WordReranker())
    for config in (RetrievalConfig(), RetrievalConfig(rerank=True), RetrievalConfig(mode="exact")):
        for question in (QUESTION, "Section 3 Test Sale Act", "deposit rent"):
            first, second = old.search(question, config), search.search(question, config)
            assert [asdict(c) for c in first.candidates] == [asdict(c) for c in second.candidates]
    assert RetrievalConfig().identity[:16] == "332b9e7b88bbd58b"


@pytest.mark.parametrize("fusion", general.FUSIONS)
@pytest.mark.parametrize("hierarchy", general.HIERARCHIES)
def test_every_design_finds_the_section_in_a_fixed_order(ready, fusion, hierarchy):
    config = GeneralConfig(topic_list="full", fusion=fusion, hierarchy=hierarchy, preserve=1)
    first, second = ready[1].search(QUESTION, config), ready[1].search(QUESTION, config)
    assert "test-rent:s3" in keys(first)[:3]
    assert keys(first) == keys(second) and len(set(keys(first))) == len(first.candidates)


def test_a_named_section_always_comes_first(ready):
    for name in ("s1", "s3", "s3-A"):
        found = ready[1].search(f"Section {name[1:]} Test Sale Act", CONFIG)
        assert found.candidates[0].key == f"test-sale:{name}" and found.candidates[0].exact


def test_the_contributions_add_up_to_the_score(ready):
    found = ready[1].search(QUESTION, CONFIG)
    for item in found.candidates[:5]:
        assert sum(item.adjustments.values()) == pytest.approx(item.score, abs=0.05)
        assert set(item.ranks) <= set(CHANNELS)


def test_words_and_vectors_equal_the_slow_path(ready):
    """The array search gives the scores that the database gives."""
    engine, search, folder = ready
    assert len(list((folder / "vectors").glob("*.npz"))) == 1
    again = GeneralRetriever(engine, WordEmbedder(), cache=None, vectors=folder / "vectors")
    assert numpy.array_equal(again.vectors, search.vectors)
    config = RetrievalConfig(mode="semantic", expansion=False)
    slow = search.search(QUESTION, config).channels["semantic"][:5]
    scores = search.vectors @ numpy.asarray(search._vector(QUESTION))
    for chunk, score in slow:
        at = numpy.searchsorted(search.catalogue.chunk_ids, chunk)
        assert scores[at] == pytest.approx(score, abs=1e-3)


def test_only_the_best_laws_remain_when_laws_come_first(ready):
    one = GeneralConfig(topic_list="full", hierarchy="instrument-first", instruments=1)
    assert len({k.split(":")[0] for k in keys(ready[1].search(QUESTION, one))}) == 1
    both = ready[1].search(QUESTION, GeneralConfig(topic_list="full", hierarchy="parallel"))
    assert len({k.split(":")[0] for k in keys(both)}) > 1


def test_a_strong_match_of_one_channel_reaches_the_pool(ready):
    config = GeneralConfig(topic_list="full", rerank=False)
    config = config.with_weights({"semantic": 1.0, "referred_to": 50.0, "lexical": 0.001})
    plain = ready[1].search("deposit of two months", config)
    first = next(c.key for c in plain.candidates if c.ranks.get("lexical") == 1)
    from dataclasses import replace

    kept = replace(config, preserve=1, rerank_pool=2)
    assert first in keys(ready[1].search("deposit of two months", kept))[:2]


def test_a_limit_for_one_law_spreads_the_first_results(ready):
    from dataclasses import replace

    found = ready[1].search(QUESTION, replace(CONFIG, most_per_law=1, rerank=False))
    laws = [k.split(":")[0] for k in keys(found)]
    assert len(set(laws[:2])) == 2


def test_a_law_for_another_area_is_left_out_unless_it_is_named(ready):
    search = ready[1]
    question = "What rent does a tenant pay for a port plot"
    port = {c.key for c in search.search(question, CONFIG).candidates if "test-port" in c.key}
    known = search.search(question, CONFIG, established=("KDA_AREA",))
    assert not any("test-port" in k for k in keys(known))
    if port:
        assert any(x.instrument == "test-port" for x in known.facts["excluded"])


def test_word_search_still_works_without_a_model(ready):
    engine, _search, _folder = ready
    poor = GeneralRetriever(engine, cache=None, vectors=None)
    found = poor.search(QUESTION, CONFIG)
    assert "test-rent:s3" in keys(found)[:3] and len(found.notices) == 2
    assert not any(c.startswith("semantic") for c in found.channels)


PLAN = {
    "language": "en", "normalized_question": QUESTION, "english_search": QUESTION,
    "domains": ["tenancy"], "issues": [], "facts": [], "authorities_mentioned": [],
    "missing_facts": [], "clarification_questions": [],
    "search_queries": ["notice of eviction", "notice of eviction order", "fair rent"],
    "legal_identifiers_mentioned": [],
}  # fmt: skip


def planned(engine, replies):
    made = planner.Planner(planner.FixtureProvider(replies), cache=None)
    return GeneralRetriever(engine, WordEmbedder(), cache=None, vectors=None, planner=made)


def test_paraphrases_of_a_plan_share_one_channel(ready):
    config = GeneralConfig(topic_list="full", planner=True, rerank=False)
    found = planned(ready[0], {QUESTION: PLAN}).search(QUESTION, config)
    assert len(found.facts["variants"]["plan"]) == 4
    assert set(found.channels) <= set(CHANNELS)
    more = PLAN | {"search_queries": [*PLAN["search_queries"], "notice of eviction"]}
    again = planned(ready[0], {QUESTION: more}).search(QUESTION, config)
    assert {c.key: c.score for c in found.candidates} == {c.key: c.score for c in again.candidates}


@pytest.mark.parametrize("replies", [{}, {QUESTION: "broken"}])
def test_without_a_valid_plan_the_result_is_the_same_as_without_a_planner(ready, replies):
    config = GeneralConfig(topic_list="full", planner=True, rerank=False)
    failed = planned(ready[0], replies).search(QUESTION, config)
    plain = ready[1].search(QUESTION, GeneralConfig(topic_list="full", rerank=False))
    assert keys(failed) == keys(plain) and "without one" in failed.notices[0]


def test_every_citation_is_checked_and_no_answer_is_allowed(ready):
    builder = sufficiency.ResearchBuilder(ready[1])
    for question in (QUESTION, "Section 3 Test Premises Ordinance", "port plot rent"):
        package, said = builder.research(question, CONFIG)
        everything = [*package.primary_provisions, *package.related_provisions,
                      *package.exceptions, *package.definitions]  # fmt: skip
        assert everything and all(p.citation.valid for p in everything)
        assert said.answer_generation_allowed is False and said.reason_codes
    assert package.amendments == [] or package.amendments[0].amending_instrument == "test-rent-am"


def test_the_change_of_a_provision_is_found_from_the_provision(ready):
    package, _said = sufficiency.ResearchBuilder(ready[1]).research(QUESTION, CONFIG)
    assert any(a.target_provision == "test-rent:s3" for a in package.amendments)
    limits = [p.citation_key for p in package.exceptions]
    shown = [p.citation_key for p in package.primary_provisions]
    assert "test-rent:s5" in limits + shown


def test_neighbours_are_labelled_and_stay_in_the_same_law(ready):
    from dataclasses import replace

    builder = sufficiency.ResearchBuilder(ready[1])
    question = "Section 3 Test Sale Act"

    def beside(reach):
        package, _ = builder.research(question, replace(CONFIG, neighbours=reach, top_k=1))
        return {
            p.citation_key: p
            for p in package.related_provisions
            if p.retrieval.origin == "NEXT_TO_A_RESULT"
        }

    assert beside(0) == {}
    found = beside(1)
    assert set(found) == {"test-sale:s2", "test-sale:s3-A"}
    assert all("did not choose" in p.retrieval.why and p.citation.valid for p in found.values())


def test_the_explorer_runs_every_system_and_shows_its_settings(ready, monkeypatch):
    monkeypatch.setattr("app.domains.karachi_property.retrieval.explorer.recommended",
                        lambda: CONFIG)  # fmt: skip
    explorer = Explorer(ready[0], retriever=ready[1])
    assert explorer.status()["planner"] == "off"
    for system in SYSTEMS:
        found = explorer.search(QUESTION, {"system": system, "top_k": 5})
        json.dumps(found)
        assert found["system"] == system and found["retrieval_configuration"]["top_k"] == 5
        assert (found["assessment"] is None) == (system == "phase_2a")
        if system != "phase_2a":
            assert found["research"]["laws"] and found["research"]["candidates"]
            assert found["assessment"]["answer_generation_allowed"] is False


def test_wrong_settings_are_refused():
    for changes in ({"fusion": "x"}, {"hierarchy": "x"}, {"topic_list": "x"}, {"preserve": 9},
                    {"weights": (("secret", 1.0),)}):  # fmt: skip
        with pytest.raises(CorpusError):
            GeneralConfig(**changes)

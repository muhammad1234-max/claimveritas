"""Phase 2B: the statements about evidence are separate, strict, and never allow an answer."""

from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.domains.karachi_property.retrieval import jurisdiction, sufficiency
from app.domains.karachi_property.retrieval.query import analyse
from app.domains.karachi_property.retrieval.search import Candidate, RetrievalConfig, SearchResult
from app.domains.karachi_property.retrieval.sufficiency import FEATURES, Assessment, Evidence

TITLES = SimpleNamespace(find=lambda text, about: [], byid={})
CHECK = {
    "bias": 0.0,
    "mean": dict.fromkeys(FEATURES, 0.0),
    "spread": dict.fromkeys(FEATURES, 1.0),
    "weights": {"model_best": 1.0},
    "likely": 0.9,
    "possible": 0.5,
}


def result(question, score=None, exact=None, count=3):
    found = [
        Candidate(
            f"a:s{n}", n, n, score=5.0 - n, ranks={"semantic": n + 1, "lexical": 40},
            scores={"semantic": 0.8}, rerank_score=None if score is None else score - n,
            exact=exact if n == 0 else None, rank=n + 1,
        )
        for n in range(count)
    ]  # fmt: skip
    facts = {"area": jurisdiction.resolve(question)}
    return SearchResult(analyse(question, TITLES), RetrievalConfig(), found, {}, {}, [], facts)


@pytest.mark.parametrize(
    ("question", "score", "expected", "code"),
    [
        ("Who repairs the roof of a rented flat?", 5, Evidence.LIKELY_RELEVANT, "STRONG_MATCH"),
        ("Who repairs the roof of a rented flat?", 1, Evidence.POSSIBLY_RELEVANT, "MATCH_NOT"),
        ("Who repairs the roof of a rented flat?", -3, Evidence.INSUFFICIENT, "WEAK_MATCH"),
        ("Will I win my rent case?", 9, Evidence.OUTSIDE_COLLECTION, "PREDICTION"),
        ("What is my plot worth next year?", 9, Evidence.OUTSIDE_COLLECTION, "MARKET_PRICE"),
        ("Rent law for my shop in Lahore", 9, Evidence.OUTSIDE_COLLECTION, "PLACE_OUTSIDE"),
        ("What does section 15 say?", 9, Evidence.POSSIBLY_RELEVANT, "NUMBER_WITHOUT_LAW"),
        ("Who repairs a rented flat?", None, Evidence.POSSIBLY_RELEVANT, "RERANKER_DID_NOT_RUN"),
    ],
)
def test_the_first_rule_that_fits_decides(question, score, expected, code):
    found, codes = sufficiency.judge(result(question, score), CHECK)
    assert found == expected and any(c.startswith(code) or code in c for c in codes)


def test_a_named_provision_and_an_empty_result():
    named, _ = sufficiency.judge(result("Section 3 Rent Act", -9, exact="NUMBER"), CHECK)
    assert named == Evidence.NAMED_BY_THE_QUESTION
    empty, codes = sufficiency.judge(result("anything", 1, count=0), CHECK)
    assert empty == Evidence.INSUFFICIENT and codes == ["NOTHING_FOUND"]


def test_agreement_of_two_searches_alone_is_not_enough():
    """The mistake of Phase 2A: two kinds of search agree on something that does not fit."""
    weak = result("Who repairs the roof of a rented flat?", -3)
    weak.candidates[0].ranks = {"semantic": 1, "lexical": 1}
    assert sufficiency.judge(weak, CHECK)[0] == Evidence.INSUFFICIENT


def test_paraphrases_do_not_raise_the_agreement():
    one = result("roof", 1)
    one.candidates[0].ranks = {"semantic": 1, "semantic_plan": 1, "semantic_general": 2}
    two = result("roof", 1)
    two.candidates[0].ranks = {"semantic": 1}
    assert sufficiency.features(one)["agreement"] == sufficiency.features(two)["agreement"]


def test_an_assessment_can_never_allow_an_answer():
    base = dict(
        retrieval_status="CANDIDATES_FOUND", evidence_assessment="LIKELY_RELEVANT",
        jurisdiction_status="UNKNOWN", jurisdiction_matters=False,
        version_status="CURRENT_VERSION_NOT_CONFIRMED",
        quotation_status="WORDS_MATCH_THE_STORED_SOURCE", missing_facts=[], warnings=[],
        reason_codes=[],
    )  # fmt: skip
    assert Assessment(**base).answer_generation_allowed is False
    with pytest.raises(ValidationError):
        Assessment(**base, answer_generation_allowed=True)
    assert not any("confidence" in name for name in Assessment.model_fields)


def test_missing_facts_leave_out_what_the_question_gives():
    unknown = jurisdiction.resolve("Can I add a floor?")
    asked = sufficiency.missing_facts("Can I add a floor?", ["A"], unknown)
    assert any("Area" in x for x in asked) and any("Plot size" in x for x in asked)
    question = "SBCA approved the plan of my 240 yard plot. Can I add a floor?"
    known = jurisdiction.resolve(question)
    assert sufficiency.missing_facts(question, ["A"], known) == []


def test_the_frozen_check_is_complete():
    check = sufficiency.fitted()
    if check is None:
        pytest.skip("The evidence check is not fitted yet")
    assert set(check["weights"]) == set(FEATURES)
    assert 0 < check["possible"] <= check["likely"] <= 1

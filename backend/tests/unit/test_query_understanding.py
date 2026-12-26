"""Phase 2B: the area, the dictionary, the topic list and the optional plan. No model is used."""

import json
import re

import httpx
import pytest

from app.domains.karachi_property.retrieval import (
    glossary,
    jurisdiction,
    planner,
    representation,
    terminology,
    vocabulary,
)
from app.domains.karachi_property.retrieval.jurisdiction import Status
from app.domains.karachi_property.retrieval.query import language_of, simplify

ENGLISH = frozenset({"valid", "sale", "deed", "plot", "possession", "register"})


def law(name="some-law", territory="SINDH", domains=("A",), role="PRINCIPAL"):
    return {"id": name, "territory": territory, "domains": list(domains), "role": role}


# Area


@pytest.mark.parametrize(
    ("question", "status", "area"),
    [
        ("SBCA sealed my shop", Status.DECLARED, "SBCA_AREA"),
        ("My DHA plot has no lease", Status.DECLARED, "DHA_KARACHI"),
        ("Cantonment Board Clifton refused my plan", Status.DECLARED, "CLIFTON_CANTONMENT"),
        ("Must I tell SBCA or the KDA?", Status.MULTIPLE, "KDA_AREA"),
        ("I rent a flat in Clifton", Status.MULTIPLE, None),
        ("Can I add a floor?", Status.UNKNOWN, None),
    ],
)
def test_the_area_comes_only_from_the_words_of_the_user(question, status, area):
    found = jurisdiction.resolve(question)
    assert found.status == status
    assert (area in found.areas) if area else not found.areas


def test_a_neighbourhood_never_excludes_a_law():
    found = jurisdiction.resolve("I want to build in Clifton")
    assert found.candidates and not found.known
    for territory in ("CANTONMENTS", "DHA_KARACHI", "KDA_AREA", "SINDH"):
        assert jurisdiction.exclusion(found, law(territory=territory)) is None
    assert jurisdiction.questions(found, {"A"})


def test_a_known_area_excludes_only_laws_recorded_for_another_area():
    found = jurisdiction.resolve("My house is in Clifton Cantonment")
    assert jurisdiction.exclusion(found, law(territory="KDA_AREA"))
    assert jurisdiction.exclusion(found, law("condominium-2014")).source == "condominium-2014:s1"
    assert jurisdiction.exclusion(found, law(territory="SINDH")) is None
    assert jurisdiction.exclusion(found, law(territory="CANTONMENTS")) is None
    # The rent ordinance is doubtful there. It moves down and stays visible.
    assert jurisdiction.exclusion(found, law("srpo-1979", domains=("C",))) is None
    assert jurisdiction.factor(found, law("srpo-1979", domains=("C",)), frozenset()) < 1


def test_a_checked_record_wins_over_the_question():
    found = jurisdiction.resolve("My plot in Clifton", ("KDA_AREA",))
    assert found.status == Status.ESTABLISHED and found.areas == ("KDA_AREA",)
    assert not jurisdiction.questions(found, {"A"})
    with pytest.raises(ValueError, match="Unknown area"):
        jurisdiction.resolve("My plot", ("ATLANTIS",))


# Dictionary


@pytest.mark.parametrize(
    "spelling", ["qabza", "kabza", "qabzaa", "kabzaa"],
)  # fmt: skip
def test_spellings_of_one_word_share_their_meaning(spelling):
    said = f"mere plot par {spelling} ho gaya hai"
    assert vocabulary.is_roman_urdu(simplify(said))
    assert "possession" in vocabulary.restate(simplify(said), "roman-ur", ENGLISH)


@pytest.mark.parametrize(
    ("question", "word"),
    [
        ("Makaan maalik kirayadar ko nikal raha hai", "tenant"),
        ("ghar khali karwana hai", "vacate"),
        ("wirasat mein hissa nahi mila", "inheritance"),
        ("tameer baghair naqsha ke", "without"),
        ("کرایہ دار گھر خالی نہیں کر رہا", "tenant"),
    ],
)
def test_urdu_questions_get_english_words(question, word):
    language = "ur" if language_of(question) == "ur" else "roman-ur"
    assert word in vocabulary.restate(simplify(question), language, ENGLISH)


def test_an_english_word_is_not_read_as_urdu():
    assert not vocabulary.is_roman_urdu("is the sale deed valid")
    assert "mother" not in vocabulary.restate("is the sale deed valid", "roman-ur", ENGLISH)


def test_numbers_and_negation_stay_in_the_restated_question():
    said = vocabulary.restate(simplify("240 gaz plot, naqsha pass nahi hua"), "roman-ur", ENGLISH)
    assert "240" in said and re.search(r"\bnot?\b|without|refus", said)


# Topic list


def test_alternatives_split_only_at_the_top_level():
    assert terminology.alternatives(r"(?:\ba(?:b|c)\b|[|x]|d\|e)") == [
        r"\ba(?:b|c)\b", "[|x]", r"d\|e",
    ]  # fmt: skip
    for concept in glossary.CONCEPTS:
        for part in terminology.alternatives(concept.said.pattern):
            re.compile(part)


def test_a_pattern_for_one_question_is_not_used_for_that_question():
    alone = "the landlord must leave the flat by friday"
    assert "landlord" not in {c.name for c in terminology.unseen(alone, []) if c.said.search(alone)}
    shared = terminology.unseen(alone, ["my landlord raised the rent"])
    assert any(c.name == "landlord" and c.said.search(alone) for c in shared)


def test_the_cleaned_list_only_loses_patterns_marked_by_the_audit():
    audit = json.loads(terminology.AUDIT.read_text(encoding="utf-8"))
    dropped = [r for r in audit["patterns"] if not r["kept_in_cleaned_list"]]
    assert dropped and all(r["class"] == "BENCHMARK_SPECIFIC" for r in dropped)
    assert all(r["development_questions"] == 1 for r in dropped)
    assert len(terminology.cleaned()) <= len(glossary.CONCEPTS)
    assert terminology.concepts("none") == ()


# Wording of the index


def test_context_lines_come_only_from_recorded_facts():
    facts = representation.Facts(
        "Test Act", 1990, "SECTION", "7~2", "Penalty . . . . . . 12", ("Chapter II",),
        amends=("Older Act, provision 3",), period="Six months",
    )  # fmt: skip
    said = representation.embedding_input(facts, "Whoever builds")
    assert "Law: Test Act, 1990" in said and "Section 7: Penalty\n" in said
    assert "Changes: Older Act, provision 3" in said and "Time limit: Six months" in said
    assert said.endswith("Text: Whoever builds")


def test_table_rows_keep_the_printed_words():
    page = "Table 3: Plot sizes\nArea Height Floors\n120 45 G+2\n240 60 G+3\nNo numbers here"
    rows = representation.table_rows(page)
    assert [r.row for r in rows] == ["120 45 G+2", "240 60 G+3"]
    assert rows[0].caption == "Table 3: Plot sizes" and "not confirmed" in rows[0].note
    text = representation.table_inputs(representation.Facts("Rules"), rows)
    assert len(text) == 1 and "120 45 G+2; 240 60 G+3" in text[0]
    assert representation.table_rows("The table was moved.") == []


# Plan

QUESTION = "SBCA did not approve my 240 yard plan. Can I appeal?"
PLAN = {
    "language": "en",
    "normalized_question": QUESTION,
    "english_search": "SBCA did not approve a 240 yard building plan, appeal",
    "domains": ["building"],
    "issues": ["appeal against refusal of approval"],
    "facts": [{"field": "plan_not_approved", "value": True, "source_text": "did not approve"}],
    "authorities_mentioned": ["SBCA"],
    "missing_facts": ["date of the refusal"],
    "clarification_questions": ["When did you get the refusal?"],
    "search_queries": ["appeal against order of the authority", "refusal of approval of plan"],
    "legal_identifiers_mentioned": [],
}


def plan(**changes):
    fixtures = planner.FixtureProvider({QUESTION: PLAN | changes})
    return planner.Planner(fixtures, cache=None).plan(QUESTION)


def test_a_supported_plan_passes_and_is_marked_as_a_fixture():
    found = plan()
    assert found.refused == () and found.question == QUESTION
    assert not found.genuine and found.as_dict()["original_question"] == QUESTION


@pytest.mark.parametrize(
    ("changes", "word"),
    [
        ({"search_queries": ["appeal within 30 days"]}, "number"),
        ({"search_queries": ["section 16 appeal"]}, "number"),
        ({"search_queries": ["Sindh Buildings Control Ordinance appeal"]}, "law"),
        ({"search_queries": ["appeal to the KDA"]}, "authority"),
        ({"issues": ["you should appeal"]}, "advice"),
        ({"english_search": "SBCA approved a 240 yard plan, appeal"}, "negation"),
        ({"english_search": "SBCA did not approve a plan"}, "number"),
        ({"facts": [{"field": "city", "value": "Karachi", "source_text": "in Karachi"}]}, "not in"),
        ({"facts": [{"field": "plan_approved", "value": True, "source_text": "did not approve"}]},
         "negation"),
        ({"clarification_questions": ["What is your CNIC?"]}, "private"),
        ({"authorities_mentioned": ["Cantonment Board"]}, "not in"),
    ],
)  # fmt: skip
def test_invented_content_is_taken_out(changes, word):
    found = plan(**changes)
    assert len(found.refused) == 1 and word in found.refused[0]
    name = next(iter(changes))
    kept = getattr(found.plan, name)
    assert kept == (QUESTION if name == "english_search" else [])


@pytest.mark.parametrize(
    "reply",
    ["not json", "{}", json.dumps(PLAN | {"answer": "Yes"}),
     json.dumps(PLAN | {"search_queries": ["a b"] * 5})],
)  # fmt: skip
def test_a_reply_outside_the_schema_gives_no_plan(reply):
    made = planner.Planner(planner.FixtureProvider({QUESTION: reply}), cache=None)
    assert made.plan(QUESTION) is None and "schema" in made.failures[0]


SETTINGS = {
    "CLAIMVERITAS_PLANNER": "1",
    "CLAIMVERITAS_PLANNER_BASE_URL": "https://provider.example/v1",
    "CLAIMVERITAS_PLANNER_MODEL": "a-model",
    "CLAIMVERITAS_PLANNER_API_KEY": "secret-value",
}


def test_the_planner_is_off_by_default_and_ignores_other_keys():
    assert planner.open_planner({}) is None
    assert planner.open_planner({"GROQ_API_KEY": "x", "OPENAI_API_KEY": "y"}) is None
    assert planner.open_planner(SETTINGS | {"CLAIMVERITAS_PLANNER": "0"}) is None
    assert "secret-value" not in repr(planner.PlannerSettings.read(SETTINGS))


@pytest.mark.parametrize("failure", ["status", "timeout", "shape", "limit"])
def test_a_provider_failure_gives_no_plan_and_no_secret(failure, tmp_path):
    asked = []

    def answer(request):
        asked.append(request)
        if failure == "timeout":
            raise httpx.ReadTimeout("slow")
        if failure == "status":
            return httpx.Response(429, text="secret-value")
        return httpx.Response(200, json={"choices": []})

    changes = {"CLAIMVERITAS_PLANNER_MAX_REQUESTS": "0"} if failure == "limit" else {}
    settings = planner.PlannerSettings.read(SETTINGS | changes)
    provider = planner.ChatProvider(settings, httpx.Client(transport=httpx.MockTransport(answer)))
    made = planner.Planner(provider, cache=tmp_path)
    assert made.plan(QUESTION) is None
    assert len(asked) == (0 if failure == "limit" else 1)  # No retries.
    assert "secret-value" not in made.failures[0] and not list(tmp_path.iterdir())


def test_a_good_reply_is_kept_and_asked_only_once(tmp_path):
    sent = []

    def answer(request):
        sent.append(json.loads(request.content))
        return httpx.Response(200, json={
            "choices": [{"message": {"content": json.dumps(PLAN)}}],
            "usage": {"total_tokens": 700}})  # fmt: skip

    provider = planner.ChatProvider(
        planner.PlannerSettings.read(SETTINGS),
        httpx.Client(transport=httpx.MockTransport(answer)),
    )
    made = planner.Planner(provider, cache=tmp_path)
    first, second = made.plan(QUESTION), made.plan(QUESTION)
    assert (first.tokens, first.cached, second.cached) == (700, False, True)
    assert len(sent) == 1 and sent[0]["max_completion_tokens"] == 900
    schema = sent[0]["response_format"]["json_schema"]["schema"]
    assert schema["additionalProperties"] is False and set(schema["required"]) == set(PLAN)

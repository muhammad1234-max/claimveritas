"""The stored dataset itself: registries, public index, question bank and manifest."""

import hashlib
import re
from collections import Counter

import pytest

from app.domains.karachi_property.legal_corpus import amendments, citations, validation
from app.domains.karachi_property.legal_corpus.provenance import Corpus
from app.domains.karachi_property.legal_corpus.schemas import DOMAINS
from app.domains.karachi_property.legal_corpus.sources import DATA, RAW, read_json, rows_of

HAS_TEXT = (RAW / "text").exists()


@pytest.fixture(scope="module")
def corpus():
    return Corpus()


@pytest.fixture(scope="module")
def questions():
    return read_json(DATA / "coverage" / "question_bank.json")["questions"]


def test_the_manifest_lists_every_file_with_its_real_fingerprint():
    listed = read_json(DATA / "dataset_manifest.json")["files"]
    files = {p.relative_to(DATA).as_posix() for p in DATA.rglob("*.json")} - {
        "dataset_manifest.json"
    }
    assert set(listed) == files
    for name, digest in listed.items():
        raw = (DATA / name).read_bytes().replace(b"\r\n", b"\n")
        assert hashlib.sha256(raw).hexdigest() == digest, name


def test_every_domain_and_document_is_covered_by_the_registry(corpus):
    assert {d for i in corpus.instruments.values() for d in i.domains} == set(DOMAINS)
    assert set(corpus.manifest) == set(corpus.sources)
    for source in corpus.sources.values():
        assert corpus.manifest[source.id]["url"] == source.url


def test_nothing_is_called_confirmed_or_checked_without_a_record(corpus):
    assert not [i for i in corpus.instruments if corpus.applicability(i) == "CONFIRMED"]
    stored = {p.text_status.value for p in corpus.provisions.values()}
    assert not stored & {"VISUALLY_VERIFIED", "MANUALLY_TRANSCRIBED"}
    for name, row in corpus.verified.items():
        assert row["text_sha256"] == corpus.provisions[name].text_sha256


def test_laws_from_elsewhere_are_never_offered_for_karachi(corpus):
    foreign = [i for i in corpus.instruments.values() if i.territory == "NOT_KARACHI"]
    assert len(foreign) >= 4
    assert {i.ai_use.value for i in foreign} == {"REFERENCE_ONLY"}


def test_provision_ids_and_parents_are_consistent(corpus):
    assert sum(len(rows) for rows in corpus.by_document.values()) == len(corpus.provisions)
    for item in corpus.provisions.values():
        assert item.id.startswith(item.document_id + ":")
        if item.parent_id:
            assert citations.valid_hierarchy(corpus, item), item.id


def test_every_resolved_reference_points_to_a_real_provision(corpus):
    edges = rows_of(read_json(DATA / "references" / "cross_references.json"))
    assert len(edges) > 5000
    for edge in edges:
        if edge["target_provision"]:
            assert (
                corpus.provisions[edge["target_provision"]].instrument_id
                == (edge["target_instrument"])
            )
        if edge["resolution"] == "RESOLVED":
            assert edge["target_instrument"]


def test_amendments_point_to_the_law_they_change(corpus):
    operations = rows_of(read_json(DATA / "amendments" / "operations.json"))
    for row in operations:
        law = corpus.instruments[row["amending_instrument"]]
        assert law.role == "AMENDING" and law.amends == row["target_instrument"]
    # A principal text and its amendments stay separate instruments.
    assert corpus.instruments["srpo-1979"].amends is None


def test_no_personal_details_are_in_the_published_files():
    for path in DATA.rglob("*.json"):
        found = validation.personal_data(path.read_text(encoding="utf-8"))
        assert not set(found) - {"email"}, path.name
        assert not found, path.name


def test_the_question_bank_meets_its_minimums(corpus, questions):
    minimum = dict(
        BUILD=25, ZONE=20, RENT=30, SALE=25, TITLE=15, INHERIT=15, DISPUTE=20, BUILDER=15
    ) | dict(COOP=10, CONSUMER=10, SPECIAL=10, TAX=5)
    counts = Counter(q["category"] for q in questions)
    assert len(questions) >= 200
    assert all(counts[name] >= least for name, least in minimum.items())
    plain = [re.sub(r"\W+", " ", q["question"].lower()).strip() for q in questions]
    assert len(set(plain)) == len(plain)
    assert 0.1 < sum(q["held_out"] for q in questions) / len(questions) < 0.3
    for question in questions:
        assert set(question["candidate_provisions"]) <= corpus.provisions.keys()
        assert set(question["instruments"]) <= corpus.instruments.keys()


def test_every_category_has_clarification_rules(corpus, questions):
    rows = read_json(DATA / "coverage" / "clarification_matrix.json")["categories"]
    assert {r["category"] for r in rows} == {q["category"] for q in questions}
    for row in rows:
        assert row["required"] and row["ask_when"] and row["abstain_when"]
        assert any("CNIC" in x for x in row["do_not_request"])
        assert set(row["source_provisions"]) <= corpus.provisions.keys()


def test_the_rent_law_is_split_as_printed(corpus):
    heads = {p.number for p in corpus.by_document["srpo-1979--sja"] if p.parent_id is None}
    assert {"15", "16", "21"} <= heads
    status = corpus.records["land-revenue-1967"]["current_applicability"]
    assert status == "AMENDMENT_CHAIN_INCOMPLETE"


@pytest.mark.skipif(not HAS_TEXT, reason="The downloaded documents are not on this computer")
def test_real_quotations_can_be_found_and_checked(corpus):
    for name, words in {
        "srpo-1979--sja:s15": "seeks to evict the tenant",
        "tpa-1882:s54": "transfer of ownership in exchange for a price",
        "constitution-1973:art24": "No person shall be deprived of his property",
        "fcc-c-p-l-a-815-k-of-2016:para16": "recalled",
    }.items():
        citation = citations.cite(corpus, name, words)
        assert citations.verify(corpus, citation)["valid"], name


@pytest.mark.skipif(not HAS_TEXT, reason="The downloaded documents are not on this computer")
def test_an_amendment_missing_from_the_copy_is_seen(corpus):
    text = corpus.text("land-revenue-1967")
    held = [
        i.number
        for i in corpus.instruments.values()
        if i.amends == "land-revenue-1967" and i.number and i.territory == "SINDH"
    ]
    assert held
    assert not all(amendments.reflected(text, number) for number in held)


def test_every_time_limit_in_the_limitation_act_was_read():
    rows = rows_of(read_json(DATA / "tables" / "limitation_periods.json"))
    limits = {row["article"]: row["period"] for row in rows}
    assert len(limits) == len(rows) > 180
    assert all(limits.values())
    assert limits["113"] == "Three years"
    assert limits["142"] == "Twelve years"
    # The omitted article on adverse possession must not come back.
    assert "144" not in limits

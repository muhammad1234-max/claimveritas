"""Exact citations. Each test changes one thing and expects the matching check to fail."""

import pytest

from app.domains.karachi_property.legal_corpus import citations, validation
from app.domains.karachi_property.legal_corpus.sources import CorpusError
from tests.legal_corpus_support import LAW, build_corpus

QUOTE = "The rent shall not rise by more than ten per cent in a year on the existing rent"


@pytest.fixture
def corpus(tmp_path):
    return build_corpus(tmp_path)


def test_a_quotation_over_a_page_break_passes_all_ten_checks(corpus):
    citation = citations.cite(corpus, "test-law:s3", QUOTE)
    result = citations.verify(corpus, citation)
    assert result["valid"] and len(result["checks"]) == 10
    assert citation.pdf_page == 3


@pytest.mark.parametrize(
    "wrong",
    [
        "The rent shall not rise by more than fifteen per cent",
        "the rent shall not rise by more than ten per cent",
        "The rent may not rise",
        "x",
    ],
)
def test_changed_words_are_refused(corpus, wrong):
    with pytest.raises(CorpusError):
        citations.cite(corpus, "test-law:s3", wrong)


def test_words_from_another_section_are_refused(corpus):
    with pytest.raises(CorpusError, match="not in that provision"):
        citations.cite(corpus, "test-law:s4", QUOTE)
    with pytest.raises(CorpusError, match="no provision"):
        citations.cite(corpus, "test-law:s99", QUOTE)


@pytest.mark.parametrize(
    ("change", "check"),
    [
        ({"start": 0, "end": 40}, "quote_at_offsets"),
        ({"quote_sha256": "0" * 64}, "quote_not_modified"),
        ({"pdf_page": 1}, "quote_on_recorded_page"),
        ({"document_sha256": "1" * 64}, "version_exists"),
        ({"document_id": "other-law"}, "document_exists"),
        ({"provision_id": "test-law:s99"}, "provision_exists"),
        ({"provision_id": "test-law:s4"}, "quote_at_offsets"),
        ({"text_status": "VISUALLY_VERIFIED"}, "text_quality_is_labelled"),
    ],
)
def test_a_tampered_citation_fails_the_matching_check(corpus, change, check):
    value = citations.cite(corpus, "test-law:s3", QUOTE).model_dump(mode="json") | change
    result = citations.verify(corpus, value)
    assert not result["valid"]
    assert result["checks"][check] is False


def test_a_changed_file_fails_the_fingerprint(corpus):
    citation = citations.cite(corpus, "test-law:s3", QUOTE)
    (corpus.raw / "documents" / "test-law.pdf").write_bytes(b"%PDF changed")
    assert citations.verify(corpus, citation)["checks"]["fingerprint_matches"] is False
    assert validation.check(corpus)["problems"]


def test_an_incomplete_record_is_not_valid(corpus):
    assert citations.verify(corpus, {"provision_id": "test-law:s3"})["valid"] is False


def test_the_label_names_the_law_section_and_page_and_carries_the_limits(corpus):
    shown = citations.format_citation(corpus, citations.cite(corpus, "test-law:s2.b", "tenant"))
    assert shown["label"].startswith("Test Premises Ordinance, 1990, Section 2, clause (b)")
    assert shown["label"].endswith("PDF page 2")
    assert shown["url"].endswith("#page=2")
    assert shown["jurisdiction"] == "SINDH"
    assert shown["applicability"] == "CURRENT_UNCONFIRMED"


def test_scanned_and_unofficial_text_is_marked(tmp_path):
    corpus = build_corpus(tmp_path, method="ocr", source={"authority_class": "SECONDARY"})
    shown = citations.format_citation(corpus, citations.cite(corpus, "test-law:s4", "Repeal"))
    assert shown["text_status"] == "OCR_UNVERIFIED"
    assert len(shown["warnings"]) == 2
    item = corpus.provisions["test-law:s4"]
    assert validation.ai_use(corpus, item, item.text_status) == "REFERENCE_ONLY"


def test_good_text_does_not_lift_a_legal_limit(tmp_path):
    corpus = build_corpus(tmp_path, ai_use="HISTORICAL_ONLY")
    item = corpus.provisions["test-law:s4"]
    assert validation.ai_use(corpus, item, item.text_status) == "HISTORICAL_ONLY"


def test_an_editors_note_inside_a_section_blocks_exact_quotation(corpus):
    item = corpus.provisions["test-law:s3"]
    assert validation.ai_use(corpus, item, item.text_status) == "QUALIFIED_RETRIEVAL"
    clean = corpus.provisions["test-law:s4"]
    assert validation.ai_use(corpus, clean, clean.text_status) == "EXACT_QUOTATION"


def test_a_clean_corpus_has_no_problems(corpus):
    assert validation.check(corpus)["problems"] == []


def test_personal_details_are_found():
    text = "Mr A, CNIC 42101-1234567-1, phone 0300-1234567, a.b@mail.com"
    assert validation.personal_data(text) == ["cnic", "email", "phone"]
    assert validation.personal_data(LAW[1]) == []

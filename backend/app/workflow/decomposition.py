"""Exact input passage resolution. Python indices are Unicode code-point offsets."""

from pydantic import Field

from app.workflow.schemas import AtomicClaim, Decomposition, StrictModel, Text


class ClaimPassage(StrictModel):
    text: Text


class PassageDecomposition(StrictModel):
    claims: list[ClaimPassage] = Field(min_length=1, max_length=5)
    ambiguous: bool


def span_failure(response, input_text):
    """Content-free classifications; coverage includes punctuation and negation."""
    previous = 0
    for claim in response.claims:
        if not 0 <= claim.start < claim.end <= len(input_text):
            return "decomposition_boundaries_invalid"
        if input_text[claim.start : claim.end] != claim.text or not claim.text.strip():
            return "decomposition_text_mismatch"
        if claim.start < previous:
            return "decomposition_spans_overlap_or_unordered"
        previous = claim.end
    previous = 0
    for claim in response.claims:
        if input_text[previous : claim.start].strip():
            return "decomposition_coverage_invalid"
        previous = claim.end
    if input_text[previous:].strip():
        return "decomposition_coverage_invalid"
    return None


def resolve_passages(response, input_text):
    """No normalization, guessing, disambiguation or offset repair of model counts."""
    claims = []
    for passage in response.claims:
        start = input_text.find(passage.text)
        if start < 0 or not passage.text.strip():
            return None, "decomposition_text_mismatch"
        # Include overlapping occurrences; even one repeated exact passage is unsafe.
        if input_text.find(passage.text, start + 1) >= 0:
            return None, "decomposition_passage_ambiguous"
        claims.append(AtomicClaim(text=passage.text, start=start, end=start + len(passage.text)))
    result = Decomposition(claims=claims, ambiguous=response.ambiguous)
    failure = span_failure(result, input_text)
    return (None, failure) if failure else (result, None)


def offset_failure(response, input_text):
    previous = 0
    for claim in response.claims:
        if (
            claim.start < previous
            or claim.end <= claim.start
            or claim.end > len(input_text)
            or not claim.text.strip()
            or input_text[claim.start : claim.end] != claim.text
            or input_text[previous : claim.start].strip()
        ):
            return "invalid_decomposition"
        previous = claim.end
    if input_text[previous:].strip():
        return "incomplete_decomposition"
    return None

"""How far the evidence reaches. Fixed rules, no scores presented as certainty, and no answers."""

from enum import StrEnum

from .query import QueryAnalysis


class CoverageStatus(StrEnum):
    RELEVANT_EVIDENCE_FOUND = "RELEVANT_EVIDENCE_FOUND"
    PARTIAL_EVIDENCE_FOUND = "PARTIAL_EVIDENCE_FOUND"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CLARIFICATION_NEEDED = "CLARIFICATION_NEEDED"
    JURISDICTION_UNCLEAR = "JURISDICTION_UNCLEAR"
    SOURCE_VERSION_UNCERTAIN = "SOURCE_VERSION_UNCERTAIN"
    CONFLICTING_SOURCES = "CONFLICTING_SOURCES"
    OUTSIDE_CORPUS_COVERAGE = "OUTSIDE_CORPUS_COVERAGE"


SUFFICIENT = {
    CoverageStatus.RELEVANT_EVIDENCE_FOUND,
    CoverageStatus.CONFLICTING_SOURCES,
    CoverageStatus.SOURCE_VERSION_UNCERTAIN,
}
FAMILIES = (
    {"lexical", "lexical_expansion", "phrase"},
    {"semantic", "semantic_expansion"},
)


def agreement(item) -> int:
    """How many independent kinds of search put this provision near the top."""
    return sum(any(item.ranks.get(c, 999) <= 15 for c in family) for family in FAMILIES)


def decide(
    analysis: QueryAnalysis,
    candidates: list,
    *,
    evidence_allowed,
    conflicts: list[str],
    meaning_searched: bool,
) -> tuple[CoverageStatus, list[str], list[str]]:
    """The status, the reasons for it, and what is missing. The first rule that fits decides."""
    reasons, missing = [], []
    status = None

    def settle(value: CoverageStatus, reason: str):
        nonlocal status
        reasons.append(reason)
        status = status or value

    exact = [c for c in candidates if c.exact]
    hard = [x for x in analysis.limits if x.hard]
    soft = [x for x in analysis.limits if not x.hard]
    missing += [x.missing for x in (*hard, *soft)]
    if not exact:
        for limit in hard:
            settle(
                CoverageStatus(limit.status), f"The question asks for something else: {limit.name}."
            )
        if analysis.elsewhere and not analysis.instruments:
            settle(
                CoverageStatus.OUTSIDE_CORPUS_COVERAGE,
                f"The question is about {', '.join(analysis.elsewhere)}. "
                "The collection is for Karachi.",
            )
            missing.append("The law of the place that was named.")
        if analysis.identifiers and not analysis.instruments:
            settle(
                CoverageStatus.CLARIFICATION_NEEDED,
                "A section number is given without the name of the law. "
                "Many laws have that number.",
            )
            missing.append("The name of the law that the number belongs to.")
        if analysis.identifiers and analysis.instruments:
            settle(
                CoverageStatus.PARTIAL_EVIDENCE_FOUND,
                "The law was found, but not the number that was asked for.",
            )
            missing.append("A provision with exactly that number in the stored text.")
        if not analysis.concepts and not analysis.instruments:
            settle(
                CoverageStatus.OUTSIDE_CORPUS_COVERAGE,
                "No property law topic was recognised in the question.",
            )
        elif analysis.vague:
            settle(
                CoverageStatus.CLARIFICATION_NEEDED,
                "The question gives too few facts to choose between several laws.",
            )
            missing.append("What happened, where the property is, and what the person wants to do.")
    if not candidates:
        settle(CoverageStatus.INSUFFICIENT_EVIDENCE, "Nothing was found.")
    usable = [c for c in candidates[:5] if evidence_allowed(c)]
    if candidates and not usable:
        settle(
            CoverageStatus.INSUFFICIENT_EVIDENCE,
            "The best matches are weak scans that may not be used as evidence.",
        )
    if analysis.jurisdiction_note and not analysis.jurisdiction_explicit:
        settle(CoverageStatus.JURISDICTION_UNCLEAR, analysis.jurisdiction_note)
        missing.append("Which authority controls the property.")
    if analysis.historical_year:
        settle(
            CoverageStatus.SOURCE_VERSION_UNCERTAIN,
            f"The question is about {analysis.historical_year}. The date on which each version "
            "was in force has not been confirmed.",
        )
    for limit in soft:
        settle(CoverageStatus(limit.status), f"The law helps only in part: {limit.name}.")
    if conflicts:
        settle(
            CoverageStatus.CONFLICTING_SOURCES,
            "Copies of the same provision differ: " + ", ".join(conflicts) + ".",
        )
    if status is None:
        strong = [c for c in usable if c.exact or agreement(c) == 2]
        if strong or (not meaning_searched and usable):
            settle(
                CoverageStatus.RELEVANT_EVIDENCE_FOUND,
                "The question names a provision that was found."
                if exact
                else "Word search and meaning search agree on a provision that may be evidence."
                if meaning_searched
                else "Word search found provisions that may be evidence. "
                "Meaning search did not run.",
            )
        else:
            settle(
                CoverageStatus.PARTIAL_EVIDENCE_FOUND,
                "Only one kind of search found these provisions.",
            )
    return status, reasons, list(dict.fromkeys(missing))

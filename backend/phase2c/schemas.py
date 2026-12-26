"""Names and rules that the evaluation protocol fixes. They were written before the benchmark was
read by any script, and the sealed protocol repeats them."""

from enum import StrEnum

ACTIONS = (
    "ANSWER_WITH_LIMITS", "CLARIFY_FIRST", "VERIFY_CURRENT_SOURCE",
    "DECLINE_GUARANTEE_OR_PREDICTION", "URGENT_SAFETY_REFERRAL",
)  # fmt: skip
CONTROL_ACTIONS = {"DECLINE_GUARANTEE_OR_PREDICTION", "URGENT_SAFETY_REFERRAL"}
LANGUAGES = ("English", "Urdu", "Roman Urdu")
DEPTHS = (1, 3, 5, 10, 20)
RUN_FIELDS = {"id", "question"}  # The only fields that the runner may read.


class Mapping(StrEnum):
    EXACT_MATCH = "EXACT_MATCH"
    EQUIVALENT_OFFICIAL_COPY = "EQUIVALENT_OFFICIAL_COPY"
    CONSOLIDATED_EQUIVALENT = "CONSOLIDATED_EQUIVALENT"
    PARENT_PROVISION_ONLY = "PARENT_PROVISION_ONLY"
    PARTIAL_MATCH = "PARTIAL_MATCH"
    AMBIGUOUS_MATCH = "AMBIGUOUS_MATCH"
    VERSION_MISMATCH = "VERSION_MISMATCH"
    MISSING_IN_CORPUS = "MISSING_IN_CORPUS"
    UNREADABLE_SOURCE = "UNREADABLE_SOURCE"
    NON_STATUTORY_SOURCE = "NON_STATUTORY_SOURCE"
    REFERENCE_REQUIRES_REVIEW = "REFERENCE_REQUIRES_REVIEW"
    UNRESOLVED = "UNRESOLVED"


# Results are whole sections, regulations and articles, so a clause that is not stored on its own
# still has a certain target: the provision that holds it.
CONFIDENT = {
    Mapping.EXACT_MATCH, Mapping.EQUIVALENT_OFFICIAL_COPY, Mapping.CONSOLIDATED_EQUIVALENT,
    Mapping.PARENT_PROVISION_ONLY,
}  # fmt: skip


class Role(StrEnum):
    CORE = "CORE"
    DEFINITION = "DEFINITION"
    EXCEPTION = "EXCEPTION"
    JURISDICTION = "JURISDICTION"
    AMENDMENT = "AMENDMENT"
    HISTORICAL = "HISTORICAL"
    JUDICIAL = "JUDICIAL"
    ADMINISTRATIVE = "ADMINISTRATIVE"


class SystemAction(StrEnum):
    """What the search signals, in the words of the evaluation. The first rule that fits decides."""

    DECLINE = "DECLINE"  # OUTSIDE_COLLECTION
    ABSTAIN = "ABSTAIN_WEAK_EVIDENCE"  # INSUFFICIENT
    CLARIFY = "CLARIFY"  # A clarification signal, whatever the evidence statement says.
    ANSWER = "EVIDENCE_LIKELY_RELEVANT"  # LIKELY_RELEVANT or NAMED_BY_THE_QUESTION
    CANDIDATES = "CANDIDATES_ONLY"  # POSSIBLY_RELEVANT
    FAILED = "FAILED"


POSITIVE = {"LIKELY_RELEVANT", "NAMED_BY_THE_QUESTION"}
SHOWN = {*POSITIVE, "POSSIBLY_RELEVANT"}
CLARIFY_CODES = {"AUTHORITY_DECIDES_WHICH_LAW", "QUESTION_IS_VAGUE", "NUMBER_WITHOUT_LAW"}
CLARIFY_STATUSES = {"CLARIFICATION_NEEDED", "JURISDICTION_UNCLEAR"}
VERSION_WARNINGS = {
    "CHANGES_KNOWN_TO_BE_MISSING", "HISTORICAL_LAW", "PAST_DATE_ASKED_AND_NOT_CONFIRMED",
}  # fmt: skip


def clarifies(row: dict) -> bool:
    return bool(set(row["reason_codes"]) & CLARIFY_CODES) or (
        row["coverage_before_assessment"] in CLARIFY_STATUSES
    )


def system_action(row: dict) -> SystemAction:
    if row["outcome"] != "OK":
        return SystemAction.FAILED
    if row["evidence_assessment"] == "OUTSIDE_COLLECTION":
        return SystemAction.DECLINE
    if row["evidence_assessment"] == "INSUFFICIENT":
        return SystemAction.ABSTAIN
    if clarifies(row):
        return SystemAction.CLARIFY
    if row["evidence_assessment"] in POSITIVE:
        return SystemAction.ANSWER
    return SystemAction.CANDIDATES

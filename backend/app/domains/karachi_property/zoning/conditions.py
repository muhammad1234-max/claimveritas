"""Check printed conditions against the answers given.

Only the exact parts recorded in the dataset are compared: a number, or a declared choice.
Text from the source is never parsed or run.
"""

from collections.abc import Mapping
from decimal import Decimal
from typing import Literal

from app.domains.karachi_property.zoning.records import NumberCheck, SourceNote

ConditionStatus = Literal[
    "SATISFIED",
    "NOT_SATISFIED",
    "NOT_EVALUATED",
    "MORE_INFORMATION_REQUIRED",
    "AUTHORITY_CONFIRMATION_REQUIRED",
]
# An answer that is None is unknown. An unknown answer never counts as yes or no.
Answers = Mapping[str, Decimal | str | None]


def _holds(check, value) -> bool:
    if isinstance(check, NumberCheck):
        return not (
            (check.minimum is not None and value < check.minimum)
            or (check.above is not None and value <= check.above)
            or (check.maximum is not None and value > check.maximum)
            or (check.below is not None and value >= check.below)
        )
    return value in check.values


def evaluate_note(note: SourceNote, answers: Answers | None) -> tuple[ConditionStatus, list[str]]:
    """The status of one condition, and the unknown answers that would settle it."""
    if answers is None or note.evaluation in ("LEGAL_INTERPRETATION", "REFERENCE_ONLY"):
        return "NOT_EVALUATED", []
    unknown = []
    for check in note.checks:
        value = answers.get(check.input)
        if value is None:
            unknown.append(check.input)
        elif not _holds(check, value):
            return "NOT_SATISFIED", []
    if unknown:
        return "MORE_INFORMATION_REQUIRED", unknown
    if note.evaluation == "NEEDS_OFFICIAL_RECORD":
        return "AUTHORITY_CONFIRMATION_REQUIRED", []
    return "SATISFIED", []

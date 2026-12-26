"""Judge every mapped pinpoint against the stored text of the law."""

import re

from . import reference_lineage as lineage

CLASSES = {
    "A": "CORRECT_EXACT_PROVISION", "B": "CORRECT_EQUIVALENT_OFFICIAL_COPY",
    "C": "CORRECT_EQUIVALENT_REPRODUCTION", "D": "CORRECT_CONSOLIDATED_PROVISION",
    "E": "PARENT_CONTAINING_REQUIRED_TEXT", "F": "PARENT_NOT_CONTAINING_REQUIRED_TEXT",
    "G": "NEIGHBOURING_PROVISION", "H": "WRONG_INSTRUMENT", "I": "WRONG_JURISDICTION",
    "J": "WRONG_OR_HISTORICAL_VERSION", "K": "PROVISION_MISSING_FROM_CORPUS",
    "L": "HELD_BUT_NOT_INDEXED", "M": "HELD_BUT_EXCLUDED", "N": "WEAK_OCR",
    "O": "ADMINISTRATIVE_REFERENCE", "P": "JUDICIAL_REFERENCE",
    "Q": "REQUIRES_LEGAL_REVIEW"}  # fmt: skip


def plain(text: str) -> str:
    return " ".join(text.split())


def hollow(text: str) -> bool:
    """Only a number, a heading or the asterisks of a deleted rule."""
    words = re.sub(r"[*\d.\-\[\]():\s]", "", plain(text).split("Clause")[0])
    return "* *" in text and len(words) < 40


def shell(row: dict, corpus) -> bool:
    """A heading whose rule is stored in the parts below it."""
    return len(plain(row["text"])) < 130 and len(corpus.inside(row["key"])) > 1


def locate(entry, point, names, located) -> tuple[list[str], str, str]:
    """(accepted keys, how, reason) by the identity of the cited provision."""
    for x in located["named_place"]:
        if (x["title"], x["pinpoint"]) == (entry.title, entry.pinpoint):
            return x["keys"], "NAMED_PLACE:" + x["class"], x["why"]
    if found := lineage.resolve(point, names):
        return found, "DIRECT", ""
    for x in located["held_inside"]:
        if x["law"] in point.laws and x["unit"] == point.unit:
            return x["keys"], "HELD_INSIDE", x["why"]
    for x in located["parent_without_the_text"]:
        if x["law"] in point.laws and x["unit"] == point.unit:
            return x["keys"], "PARENT_ONLY", x["why"]
    return [], "NOT_HELD", ""


def classify(entry, point, how: str, row: dict | None, copies: int) -> str:
    if how.startswith("NAMED_PLACE:"):
        return how[-1]
    if how == "HELD_INSIDE":
        return "E"
    if how == "PARENT_ONLY":
        return "Q"
    if how == "NOT_HELD":
        return {"JUDGMENT": "P", "OFFICE": "O", "GAZETTE": "Q"}.get(point.via, "K") if (
            not point.unit) else "K"  # fmt: skip
    if hollow(row["text"]):
        return "J"
    if point.via == "JUDGMENT":
        return "C"
    if copies > 1:
        return "D"
    if "private reprint" in " ".join(entry.notes) or "reproduced" in " ".join(entry.notes):
        return "C"
    if "copy" in " ".join(entry.notes):
        return "B"
    return "A"


def confidence(kind: str, row: dict | None, edition: bool) -> str:
    if kind in "KLMPOQHIJFG" or row is None:
        return "NONE" if kind in "KLMPO" else "LOW"
    if row["text_status"] == "REQUIRES_REVIEW" or edition or kind == "E":
        return "MEDIUM"
    return "HIGH"

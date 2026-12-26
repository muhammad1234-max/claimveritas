"""Which required points each scoring profile gives to each question."""

import re
from dataclasses import dataclass

from . import evidence_groups
from .independent_metrics import covers

CONFIDENT = {"EXACT_MATCH", "EQUIVALENT_OFFICIAL_COPY", "CONSOLIDATED_EQUIVALENT",
             "PARENT_PROVISION_ONLY"}  # fmt: skip
STEPS = ("DROPPED_NUMBER", "TEXT_INSIDE_ANOTHER_UNIT", "CITED_THROUGH_A_JUDGMENT",
         "STORED_UNDER_ANOTHER_NAME", "SAME_PROVISION_TWICE")  # fmt: skip
HEADING_STEP = "HEADING_WORD_MISREAD"


def control(action: str) -> bool:
    return action.startswith(("DECLINE", "URGENT"))


def policy_role(row: dict, laws: dict, heading: str) -> str:
    """The role rule of the original protocol, for pinpoints that it never judged."""
    law = laws.get(row["accepted"][0].split(":")[0], {}) if row["accepted"] else {}
    named = {"JUDGMENT": "JUDICIAL", "GUIDANCE": "ADMINISTRATIVE", "AMENDING": "AMENDMENT"}
    if law.get("role") in named:
        return named[law["role"]]
    for words, role in (
        (r"\bdefinitions?\b", "DEFINITION"),
        (r"\bextent\b|short title", "JURISDICTION"),
        (r"exempt|\bsavings?\b|except", "EXCEPTION"),
    ):
        if re.search(words, heading, re.I):
            return role
    return "CORE"


def step_of(row: dict) -> str | None:
    """The defect that kept this pinpoint out of the first key."""
    if not row["accepted"] or row["original_accepted"]:
        return None
    if row["via"] == "JUDGMENT":
        return "CITED_THROUGH_A_JUDGMENT" if row["unit"] else None
    if row["how"] == "HELD_INSIDE":
        return "TEXT_INSIDE_ANOTHER_UNIT"
    if row["how"].startswith("NAMED_PLACE"):
        return "STORED_UNDER_ANOTHER_NAME"
    return "DROPPED_NUMBER"


def original_groups(rows: list[dict]) -> list[list[str]]:
    found = {}
    for r in rows:
        if r["original_role"] == "CORE" and r["original_status"] in CONFIDENT:
            found.setdefault(tuple(sorted(r["original_accepted"])), None)
    return [list(k) for k in found]


def merged(groups: list[list[str]]) -> list[list[str]]:
    """Two copies of one provision are one point."""
    out: list[list[str]] = []
    for g in groups:
        same = next((x for x in out if set(x) & set(g)), None)
        if same is None:
            out.append(list(g))
        else:
            same += [k for k in g if k not in same]
    return out


def corrected_groups(rows: list[dict], steps, misread=frozenset()) -> list[list[str]]:
    """The first policy, with only the named defects repaired."""
    found = {tuple(g): None for g in original_groups(rows)}
    for r in rows:
        if r["step"] in steps and r["policy_role"] == "CORE":
            found.setdefault(tuple(sorted(r["accepted"])), None)
        if HEADING_STEP in steps and r["original_accepted"] and (
            r["accepted"][0] in misread and r["original_role"] != "CORE"
        ):  # fmt: skip
            found.setdefault(tuple(sorted(r["original_accepted"])), None)
    groups = [list(k) for k in found]
    return merged(groups) if "SAME_PROVISION_TWICE" in steps else groups


def every_reference(rows: list[dict]) -> list[list[str]]:
    return merged([sorted(r["accepted"]) for r in rows if r["accepted"]])


def high_confidence(rows: list[dict], groups: list[list[str]]) -> list[list[str]]:
    sure = {k for r in rows if r["confidence"] == "HIGH" for k in r["accepted"]}
    return [g for g in groups if any(k in sure for k in g)]


@dataclass(frozen=True)
class Core:
    held: list[list[str]]
    direct: list[list[str]]
    all: int


def core(rows: list[dict]) -> Core:
    """Required points of the retrospective role layer."""
    groups = evidence_groups.groups([dict(r) for r in rows])
    return Core([g["accepted"] for g in groups if g["held"]],
                [g["accepted"] for g in groups if g["held"] and g["direct"]],
                len(groups))  # fmt: skip


def inside_corpus(accepted: list[str], keys) -> bool:
    return any(covers(a, k) for a in accepted for k in keys)

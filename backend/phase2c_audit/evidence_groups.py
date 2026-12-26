"""Roles of the cited provisions. They are retrospective and provisional, and no lawyer made them.

The annotation file is written from the question, the criteria, the references and the text of the
law. This module joins it with the lineage. It never opens a prediction, a score or a failure file.
"""

import re

ROLES = {"D": "CORE_DIRECT", "P": "CORE_COMPLEMENTARY", "C": "CONDITIONAL", "X": "EXCEPTION",
         "F": "DEFINITION", "R": "PROCEDURAL", "J": "JURISDICTION", "A": "AMENDMENT",
         "H": "HISTORICAL", "T": "JUDICIAL_INTERPRETATION", "G": "ADMINISTRATIVE_GUIDANCE",
         "E": "ALTERNATIVE_REPRODUCTION", "B": "BACKGROUND",
         "U": "UNRESOLVED_ROLE"}  # fmt: skip
NEED = {"!": "REQUIRED", "?": "OPTIONAL", "~": "UNRESOLVED"}
TOKEN = re.compile(r"([DPCXFRJAHTGEBU])([!?~])(?:=(\d))?(\*)?")


def read(text: str) -> dict[str, list[list[dict]]]:
    """question -> one list for each reference -> one role for each pinpoint."""
    found = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        number, *tokens = line.split()
        rows = []
        for token in tokens:
            parts = []
            for part in token.split("+"):
                m = TOKEN.fullmatch(part)
                if not m:
                    raise ValueError(f"Unknown role in {number}")
                parts.append({"role": ROLES[m[1]], "need": NEED[m[2]], "any_of": m[3],
                              "lawyer": bool(m[4])})  # fmt: skip
            rows.append(parts)
        if number in found:
            raise ValueError(f"{number} is annotated twice")
        found[number] = rows
    return found


def spread(roles: list[dict], count: int) -> list[dict]:
    """One role can stand for every pinpoint of a reference."""
    if len(roles) == 1:
        return roles * count
    if len(roles) != count:
        raise ValueError("The roles do not fit the pinpoints")
    return roles


def groups(parts: list[dict]) -> list[dict]:
    """The required legal points of one question.

    Two references to one provision, or to two copies of it, are one group. Provisions that are
    alternatives are one group as well. A group without a stored text stays, marked as not held.
    """
    found: list[dict] = []
    for p in parts:
        if p["need"] != "REQUIRED":
            continue
        name = f"any-{p['any_of']}" if p["any_of"] else None
        same = next((g for g in found if (name and g["any_of"] == name) or (
            p["accepted"] and set(p["accepted"]) & set(g["accepted"]))), None)  # fmt: skip
        if same:
            same["accepted"] += [k for k in p["accepted"] if k not in same["accepted"]]
            same["members"].append(p["ref"])
            same["roles"] = list(dict.fromkeys([*same["roles"], p["role"]]))
        else:
            found.append({"any_of": name, "accepted": list(p["accepted"]), "members": [p["ref"]],
                          "roles": [p["role"]]})  # fmt: skip
    for g in found:
        g["held"] = bool(g["accepted"])
        g["direct"] = "CORE_DIRECT" in g["roles"]
    return found

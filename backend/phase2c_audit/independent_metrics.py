"""Rank measures over sealed lists. This module knows nothing of the first scorer.

A group is one required legal point, a list of interchangeable identifiers. Ranks start at 1.
A sealed list has 20 places, so a later place counts as not found, also for the reciprocal rank.
"""

from . import statistics

CUTS = (1, 3, 5, 10, 20)
LAST = 20


def covers(accepted: str, key: str) -> bool:
    """The provision itself, a part inside it, or any place of a file cited as a whole."""
    if accepted.endswith(":*"):
        return key.startswith(accepted[:-1])
    return key == accepted or key.startswith(accepted + ".")


def once(keys: list[str]) -> list[str]:
    seen, out = set(), []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


def place(keys: list[str], accepted: list[str]) -> int | None:
    for n, key in enumerate(keys[:LAST], 1):
        if any(covers(a, key) for a in accepted):
            return n
    return None


def law_of(key: str) -> str:
    return key.split(":", 1)[0]


def question(keys: list[str], groups: list[list[str]], every: int | None = None) -> dict:
    """`every` is the number of required points with those that the corpus does not hold."""
    keys = once(keys)
    places = [place(keys, g) for g in groups]
    laws = {law_of(a) for g in groups for a in g}
    law = next((n for n, k in enumerate(keys[:LAST], 1) if law_of(k) in laws), None)
    first = min([p for p in places if p], default=None)
    total = every if every is not None else len(groups)
    out = {"first": first, "law_first": law, "places": places, "groups": len(groups),
           "groups_with_missing_law": total}  # fmt: skip
    for cut in CUTS:
        found = sum(1 for p in places if p and p <= cut)
        out[f"found@{cut}"] = found
        out[f"hit@{cut}"] = found > 0
        out[f"law_hit@{cut}"] = law is not None and law <= cut
        out[f"recall@{cut}"] = found / len(groups) if groups else 0.0
        out[f"complete@{cut}"] = bool(groups) and found == len(groups)
        out[f"whole_recall@{cut}"] = found / total if total else 0.0
        out[f"whole_complete@{cut}"] = bool(total) and found == total
    return out


def total(rows: list[dict]) -> dict:
    """The denominator is the number of rows. The caller explains who is in and who is out."""
    out = {"questions": len(rows)}
    for cut in CUTS:
        out[f"hit@{cut}"] = statistics.of(r[f"hit@{cut}"] for r in rows)
        out[f"instrument_hit@{cut}"] = statistics.of(r[f"law_hit@{cut}"] for r in rows)
    for cut in (5, 10, 20):
        out[f"recall@{cut}"] = statistics.mean([r[f"recall@{cut}"] for r in rows])
        out[f"micro_recall@{cut}"] = statistics.share(
            sum(r[f"found@{cut}"] for r in rows), sum(r["groups"] for r in rows))  # fmt: skip
        out[f"complete@{cut}"] = statistics.of(r[f"complete@{cut}"] for r in rows)
        out[f"whole_complete@{cut}"] = statistics.of(r[f"whole_complete@{cut}"] for r in rows)
    out["mrr"] = statistics.mean([1 / r["first"] if r["first"] else 0.0 for r in rows])
    out["instrument_mrr"] = statistics.mean(
        [1 / r["law_first"] if r["law_first"] else 0.0 for r in rows])  # fmt: skip
    out["right_instrument_wrong_provision@5"] = statistics.of(
        r["law_hit@5"] and not r["hit@5"] for r in rows)  # fmt: skip
    return out

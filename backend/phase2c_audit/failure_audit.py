"""Where the cited provision was lost, from the recorded places of the sealed trace.

The trace keeps 20 places of each search, and the search itself used 50. A provision that is in no
recorded place can still have been at places 21 to 50. The audit cannot tell, and says so.
"""

from collections import Counter

from .independent_metrics import covers, law_of
from .reference_lineage import unit_name

RECORDED = 20
RERANKED = 10  # Only the first ten joined results are ordered again.
STAGES = {
    "NOT_IN_A_RECORDED_PLACE": "No search shows it in its 20 recorded places",
    "FOUND_BUT_NOT_KEPT": "One search recorded it, and joining left it out of the 20 candidates",
    "KEPT_OUTSIDE_THE_RERANKED_TEN": "Joining put it at 11 to 20, and only ten are ordered again",
    "KEPT_AT_6_TO_10": "Joining put it at 6 to 10, and the reranker did not lift it into five",
    "MOVED_OUT_BY_THE_RERANKER": "Joining had it in the first five, and the reranker moved it out",
}


def best(keys, accepted) -> int | None:
    return next((n for n, k in enumerate(keys, 1) if any(covers(a, k) for a in accepted)), None)


def places(accepted: list[str], trace: dict, ranked: list[str]) -> dict:
    channels = {name: p for name, keys in trace["channels"].items()
                if (p := best(keys, accepted))}  # fmt: skip
    joined = [c["before"] for c in trace["candidates"]
              if any(covers(a, c["key"]) for a in accepted)]  # fmt: skip
    return {"channels": channels, "best_single": min(channels.values(), default=None),
            "joined": min(joined, default=None), "final": best(ranked, accepted)}  # fmt: skip


def stage(p: dict) -> str:
    """One stage for each miss. It names the last step that still had the provision."""
    if p["joined"] is None:
        return "NOT_IN_A_RECORDED_PLACE" if p["best_single"] is None else "FOUND_BUT_NOT_KEPT"
    if p["joined"] <= 5:
        return "MOVED_OUT_BY_THE_RERANKER"
    return "KEPT_AT_6_TO_10" if p["joined"] <= RERANKED else "KEPT_OUTSIDE_THE_RERANKED_TEN"


def neighbour(accepted: list[str], keys: list[str]) -> bool:
    """Same law, and the number just before or after. Only plain numbers can be compared."""

    def number(key):
        name = unit_name(key.split(":", 1)[1]).lstrip("sartg")
        return int(name) if name.isdigit() else None

    return any(law_of(a) == law_of(k) and number(a) and number(k)
               and abs(number(a) - number(k)) == 1 for a in accepted for k in keys)  # fmt: skip


def union(trace: dict, prefix: str = "") -> set[str]:
    return {k for name, keys in trace["channels"].items() if name.startswith(prefix)
            for k in keys}  # fmt: skip


def ceilings(ids: list[str], groups: dict, traces: dict, ranked: dict) -> dict:
    """What a perfect order could reach with only the provisions that each step really had."""

    def reach(keys, i, cut):
        """Required points that fit in `cut` places when the best provisions come first."""
        return min(cut, sum(best(keys, g) is not None for g in groups[i]))

    views = {
        "lexical_recorded": lambda i: union(traces[i], "lexical"),
        "semantic_recorded": lambda i: union(traces[i], "semantic"),
        "all_searches_recorded": lambda i: union(traces[i]),
        "first_ten_joined": lambda i: {c["key"] for c in traces[i]["candidates"]
                                       if c["before"] <= RERANKED},
        "all_twenty_candidates": lambda i: set(ranked[i]),
        "candidates_and_recorded": lambda i: union(traces[i]) | set(ranked[i]),
    }  # fmt: skip
    from .statistics import mean, of

    out = {}
    for name, keys in views.items():
        found = {i: reach(keys(i), i, 99) for i in ids}
        out[name] = {
            "best_possible_hit@5": of(found[i] > 0 for i in ids),
            "best_possible_group_coverage@5": mean(
                [reach(keys(i), i, 5) / len(groups[i]) for i in ids]),
            "best_possible_group_coverage@10": mean(
                [reach(keys(i), i, 10) / len(groups[i]) for i in ids]),
            "best_possible_complete@10": of(
                reach(keys(i), i, 10) == len(groups[i]) for i in ids),
        }  # fmt: skip
    before = {i: [c["key"] for c in sorted(traces[i]["candidates"], key=lambda c: c["before"])]
              for i in ids}  # fmt: skip
    flat = {i: [a for g in groups[i] for a in g] for i in ids}
    out["order_before_the_reranker_hit@5"] = of(
        (best(before[i], flat[i]) or 99) <= 5 for i in ids)  # fmt: skip
    out["order_after_the_reranker_hit@5"] = of(
        (best(ranked[i], flat[i]) or 99) <= 5 for i in ids)  # fmt: skip
    for cut in (5, 20):
        out[f"single_searches_hit@{cut}"] = {
            name: of((best(traces[i]["channels"].get(name, []), flat[i]) or 99) <= cut
                     for i in ids)
            for name in ("lexical", "semantic", "lexical_general", "semantic_general",
                         "lexical_expansion", "semantic_expansion")
        }  # fmt: skip
    return out


def needed(target: float, questions: int, reachable: int) -> int:
    """Questions that better candidates must add before a perfect order could meet the target."""
    wanted = -(-round(target * questions * 1000) // 1000)
    return max(0, wanted - reachable)


def concentration(ranked: dict[str, list[str]], wanted: Counter, cuts=(5, 10, 12, 20)) -> dict:
    seen = Counter(k for keys in ranked.values() for k in keys[:5])
    whole = sum(seen.values())
    order = seen.most_common()
    return {
        "places": whole, "distinct": len(seen),
        "share_of_the_most_repeated": {n: sum(c for _, c in order[:n]) / whole for n in cuts},
        "key_share_of_the_same_provisions": {
            n: sum(wanted[k] for k, _ in order[:n]) / (sum(wanted.values()) or 1) for n in cuts},
        "seen_once": sum(c == 1 for c in seen.values()),
    }  # fmt: skip

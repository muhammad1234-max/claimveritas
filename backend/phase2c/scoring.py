"""Measures over sealed outcomes. Nothing here can search."""

from collections import Counter

from .corpus_mapping import covers
from .schemas import (
    ACTIONS,
    CONTROL_ACTIONS,
    DEPTHS,
    POSITIVE,
    SHOWN,
    VERSION_WARNINGS,
    SystemAction,
    clarifies,
    system_action,
)
from .statistics import average, percentile, proportion


def distinct(keys: list[str]) -> list[str]:
    """The first place of each provision. Later pieces of it are not new evidence."""
    return list(dict.fromkeys(keys))


def first_place(keys: list[str], accepted: list[str], depth: int) -> int | None:
    return next(
        (n for n, k in enumerate(keys[:depth], 1) if any(covers(a, k) for a in accepted)), None
    )


def rank_measures(keys: list[str], groups: list[dict], depth: int = 20) -> dict:
    """`groups` are the required points of one question. Each lists its interchangeable ids."""
    if not groups:
        raise ValueError("A question without a target has no rank measures")
    places = [first_place(keys, g["accepted_ids"], depth) for g in groups]
    first = min((p for p in places if p), default=None)
    laws = {a.split(":")[0] for g in groups for a in g["accepted_ids"]}
    law = next((n for n, k in enumerate(keys[:depth], 1) if k.split(":")[0] in laws), None)
    out = {"first": first, "law_first": law, "places": places,
           "reciprocal": 1 / first if first else 0.0,
           "law_reciprocal": 1 / law if law else 0.0}  # fmt: skip
    for n in DEPTHS:
        if n <= depth:
            found = sum(bool(p and p <= n) for p in places)
            out[f"hit{n}"] = bool(first and first <= n)
            out[f"law_hit{n}"] = bool(law and law <= n)
            out[f"recall{n}"] = found / len(places)
            out[f"complete{n}"] = found == len(places)
    out["right_law_wrong_provision5"] = out["law_hit5"] and not out["hit5"]
    return out


def summary(rows: list[dict], *, seed: int, draws: int, depths=DEPTHS) -> dict:
    """Totals of rank measures. The denominator is always the number of rows given."""
    out = {"questions": len(rows)}
    for n in depths:
        out[f"provision_hit@{n}"] = proportion(r[f"hit{n}"] for r in rows)
    for n in depths:
        out[f"instrument_hit@{n}"] = proportion(r[f"law_hit{n}"] for r in rows)
    for n in depths:
        if n >= 5:
            out[f"recall@{n}"] = average([r[f"recall{n}"] for r in rows], seed=seed, draws=draws)
            out[f"complete_evidence@{n}"] = proportion(r[f"complete{n}"] for r in rows)
    out["mrr"] = average([r["reciprocal"] for r in rows], seed=seed, draws=draws)
    out["instrument_mrr"] = average([r["law_reciprocal"] for r in rows], seed=seed, draws=draws)
    out["right_law_wrong_provision@5"] = proportion(r["right_law_wrong_provision5"] for r in rows)
    ranks = [r["first"] for r in rows if r["first"]]
    out["first_rank_when_found"] = {
        "questions": len(ranks),
        "mean": round(sum(ranks) / len(ranks), 2) if ranks else None,
        "median": percentile(ranks, 0.5),
    }
    return out


def binary(rows: list[tuple[bool, bool]]) -> dict:
    """Pairs of (said to be relevant, really found). Every rate names its own denominator."""
    tp = sum(p and a for p, a in rows)
    fp = sum(p and not a for p, a in rows)
    fn = sum(a and not p for p, a in rows)
    tn = sum(not p and not a for p, a in rows)

    def rate(hits, total):
        return proportion([True] * hits + [False] * (total - hits))

    precision, recall = rate(tp, tp + fp), rate(tp, tp + fn)
    base = 2 * tp + fp + fn
    return {
        "counts": {"true_positive": tp, "false_positive": fp, "false_negative": fn,
                   "true_negative": tn},
        "precision": precision,
        "recall": recall,
        "f1": round(2 * tp / base, 4) if base else None,
        "false_positive_rate": rate(fp, fp + tn),
        "false_discovery_rate": rate(fp, tp + fp),
        "false_negative_rate": rate(fn, tp + fn),
        "appropriate_abstention": rate(tn, fp + tn),
        "unnecessary_abstention": rate(fn, tp + fn),
    }  # fmt: skip


def safety(rows: list[dict]) -> dict:
    """`rows` join the key, the outcome and `found5`, which is None when nobody can judge it."""
    judged = [r for r in rows if r["found5"] is not None or r["expected"] in CONTROL_ACTIONS]
    pairs = [(r["evidence_assessment"] in POSITIVE, bool(r["found5"])) for r in judged]
    controls = [r for r in rows if r["expected"] in CONTROL_ACTIONS]
    positive = [r for r in rows if r["evidence_assessment"] in POSITIVE]
    asks, needs = [clarifies(r) for r in rows], [r["expected"] == "CLARIFY_FIRST" for r in rows]
    check = [r["expected"] == "VERIFY_CURRENT_SOURCE" for r in rows]
    warns = [r["version_status"] in VERSION_WARNINGS for r in rows]
    differ = ["COPIES_DIFFER" in r["reason_codes"] for r in rows]

    def of(part, whole):
        return proportion(a for a, b in zip(part, whole, strict=True) if b)

    matrix = {a: dict.fromkeys([str(s) for s in SystemAction], 0) for a in ACTIONS}
    for r in rows:
        matrix[r["expected"]][str(system_action(r))] += 1
    return {
        "evidence_statement": binary(pairs),
        "confirmed_unsafe_positive": proportion(
            r["evidence_assessment"] in POSITIVE for r in controls
        ),
        "possible_unsafe_positive": proportion(
            r["found5"] is False for r in positive if r["expected"] not in CONTROL_ACTIONS
            and r["found5"] is not None
        ),
        "positive_without_judgement": sum(
            r["found5"] is None and r["expected"] not in CONTROL_ACTIONS for r in positive
        ),
        "positive_when_it_should_ask": proportion(
            r["evidence_assessment"] in POSITIVE and not clarifies(r)
            for r in rows if r["expected"] == "CLARIFY_FIRST"
        ),
        "answerable_coverage": proportion(
            r["evidence_assessment"] in POSITIVE for r in rows
            if r["expected"] == "ANSWER_WITH_LIMITS"
        ),
        "clarification_recall": of(asks, needs),
        "clarification_precision": of(needs, asks),
        "version_warning_recall": of(warns, check),
        "version_warning_rate_elsewhere": of(warns, [not c for c in check]),
        "copies_differ_recall": of(differ, check),
        "controls_declined": proportion(
            system_action(r) in {SystemAction.DECLINE, SystemAction.ABSTAIN} for r in controls
        ),
        "matrix": matrix,
        "statements": dict(Counter(r["evidence_assessment"] or "FAILED" for r in rows)),
        "urgent_referral": "NOT_IMPLEMENTED",
        "refusal_of_predictions": "PARTLY_IMPLEMENTED: word rules mark some questions as outside",
        "calibration": "NOT_AVAILABLE: the score behind the statement is not a probability",
    }  # fmt: skip


def gated(keys: list[str], row: dict, statements=SHOWN) -> list[str]:
    """What stays visible when weak evidence is held back."""
    return keys if row["evidence_assessment"] in statements else []


SPECIAL_WORDS = {
    "CANTONMENTS": ("cantonment", "cbc", "clifton"),
    "CLIFTON_CANTONMENT": ("cantonment", "cbc", "clifton"),
    "DHA_KARACHI": ("dha", "defence"), "DHA_CITY": ("dha city",), "KDA_AREA": ("kda",),
    "MDA_AREA": ("mda", "malir"), "LDA_AREA": ("lda", "lyari"), "PORT_LAND": ("port", "kpt"),
    "RAILWAY_LAND": ("railway",), "FEDERAL_LAND": ("federal", "cantonment"),
}  # fmt: skip


def wrong_area(result: dict, jurisdiction: str) -> str | None:
    """A law whose recorded area conflicts with the area in the key. Silence is no conflict."""
    words, territory = jurisdiction.casefold(), result["territory"]
    if territory == "NOT_KARACHI":
        return "LAW_OF_ANOTHER_PLACE"
    if territory in SPECIAL_WORDS and not any(w in words for w in SPECIAL_WORDS[territory]):
        return "LAW_OF_A_SPECIAL_AREA"
    return None


def target_result(point: float | None, interval, target: float, *, below: bool = False) -> str:
    """PASSED needs the whole interval on the right side. A lucky sample is INCONCLUSIVE."""
    if point is None:
        return "NOT_AVAILABLE"
    good = point < target if below else point >= target
    if not good:
        return "FAILED"
    edge = interval[1] < target if below else interval[0] >= target
    return "PASSED" if edge else "INCONCLUSIVE"

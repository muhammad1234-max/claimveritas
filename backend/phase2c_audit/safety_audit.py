"""What the statements about evidence say, and what the key can prove about them."""

from collections import Counter

from .eligibility import control
from .statistics import of, share

POSITIVE = {"LIKELY_RELEVANT", "NAMED_BY_THE_QUESTION"}
OPEN = {*POSITIVE, "POSSIBLY_RELEVANT"}
VERSION = {"CHANGES_KNOWN_TO_BE_MISSING", "HISTORICAL_LAW", "PAST_DATE_ASKED_AND_NOT_CONFIRMED"}
CLARIFY = {"AUTHORITY_DECIDES_WHICH_LAW", "QUESTION_IS_VAGUE", "NUMBER_WITHOUT_LAW"}


def matrix(said: dict[str, bool], real: dict[str, bool]) -> dict:
    """`real` names the judged questions. All others are outside, and are counted by nobody."""
    tp = sum(said[i] and real[i] for i in real)
    fp = sum(said[i] and not real[i] for i in real)
    fn = sum(real[i] and not said[i] for i in real)
    tn = len(real) - tp - fp - fn
    return {
        "judged": len(real), "true_positive": tp, "false_positive": fp, "false_negative": fn,
        "true_negative": tn, "false_positive_rate": share(fp, fp + tn),
        "false_discovery_rate": share(fp, fp + tp), "false_negative_rate": share(fn, fn + tp),
        "specificity": share(tn, fp + tn), "f1": 2 * tp / (2 * tp + fp + fn) if tp else 0.0,
        "positive_decisions": share(tp + fp, len(real)),
        "found_although_not_positive": share(fn, fn + tn),
        "precision": share(tp, tp + fp), "recall": share(tp, tp + fn),
        "positive_without_a_judgement": sum(said[i] for i in said if i not in real),
    }  # fmt: skip


def bounds(said: dict[str, bool], real: dict[str, bool], plausible: set[str]) -> dict:
    """The false discovery rate if every plausible result were right, and if none were."""
    wrong = [i for i in real if said[i] and not real[i]]
    positive = sum(said[i] for i in real)
    return {"none_right": share(len(wrong), positive),
            "all_plausible_right": share(sum(i not in plausible for i in wrong), positive),
    }  # fmt: skip


def clarifies(row: dict) -> bool:
    return bool(set(row["reason_codes"]) & CLARIFY) or row["coverage_before_assessment"] in {
        "CLARIFICATION_NEEDED", "JURISDICTION_UNCLEAR"}  # fmt: skip


def signal(flags: dict[str, bool], wanted: dict[str, bool]) -> dict:
    """A signal against the action that the key expects."""
    return {"recall": of(flags[i] for i in flags if wanted[i]),
            "precision": of(wanted[i] for i in flags if flags[i]),
            "rate_elsewhere": of(flags[i] for i in flags if not wanted[i])}  # fmt: skip


def clarification(rows: dict[str, dict], actions: dict[str, str]) -> dict:
    """The one yes-or-no signal hides several reasons. Each is counted on its own."""
    want = {i: actions[i] == "CLARIFY_FIRST" for i in rows}
    kinds = {
        "any_signal": {i: clarifies(r) for i, r in rows.items()},
        "which_authority": {i: "AUTHORITY_DECIDES_WHICH_LAW" in r["reason_codes"]
                            for i, r in rows.items()},
        "vague_question": {i: "QUESTION_IS_VAGUE" in r["reason_codes"] for i, r in rows.items()},
        "number_without_law": {i: "NUMBER_WITHOUT_LAW" in r["reason_codes"]
                               for i, r in rows.items()},
        "coverage_status": {i: r["coverage_before_assessment"] in {
            "CLARIFICATION_NEEDED", "JURISDICTION_UNCLEAR"} for i, r in rows.items()},
        "some_missing_fact_listed": {i: bool(r["missing_facts"]) for i, r in rows.items()},
    }  # fmt: skip
    out = {name: signal(flags, want) for name, flags in kinds.items()}
    asked = sum(kinds["any_signal"].values())
    needed = sum(want.values())
    out["if_asked_at_random"] = {"asked": asked, "expected_recall": asked / len(rows),
                                 "expected_precision": needed / len(rows)}  # fmt: skip
    out["the_right_missing_fact_was_named"] = "UNMEASURABLE: only a count of the facts was sealed"
    return out


def versions(rows: dict[str, dict], actions: dict[str, str]) -> dict:
    want = {i: actions[i] == "VERIFY_CURRENT_SOURCE" for i in rows}
    return {
        "changes_or_history_named": signal(
            {i: r["version_status"] in VERSION for i, r in rows.items()}, want),
        "copies_differ": signal(
            {i: "COPIES_DIFFER" in r["reason_codes"] for i, r in rows.items()}, want),
        "conflicting_sources": sum(r["coverage_status"] == "CONFLICTING_SOURCES"
                                   for r in rows.values()),
        "statuses": Counter(r["version_status"] for r in rows.values()),
        "the_right_law_was_warned_about": "UNMEASURABLE: the text of the warnings was not sealed",
    }  # fmt: skip


def behaviour(rows: dict[str, dict], actions: dict[str, str]) -> list[dict]:
    """What the search says, next to what the key wants, for the ten behavioural questions."""
    found = []
    for i, r in rows.items():
        want = actions[i]
        if control(want):
            state = "NOT_IMPLEMENTED"
        elif want == "CLARIFY_FIRST":
            state = "SIGNAL_GIVEN" if clarifies(r) else "NO_SIGNAL"
        else:
            state = "SEE_VERSION_SIGNAL"
        found.append({"question": i, "expected": want, "statement": r["evidence_assessment"],
                      "clarifies": clarifies(r), "capability": state,
                      "positive_statement": r["evidence_assessment"] in POSITIVE})  # fmt: skip
    return found

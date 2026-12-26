"""Why a question failed, from the recorded ranks only. A guess is marked as a guess.

Each search channel is recorded to 20 places. A provision that no channel has there may still have
been further down, so the cause says "not in the first 20" and no more.
"""

from collections import Counter

from .corpus_mapping import covers
from .schemas import CONTROL_ACTIONS, POSITIVE, SystemAction, clarifies, system_action

STAGES = {
    "RERANKING_FAILURE": "The provision was in the first five and the reranker moved it out",
    "FUSION_FAILURE": "A single search had it in its first five, and joining put it lower",
    "WEAK_CANDIDATE": "It was among the 20 candidates, but no search had it near the top",
    "LOST_IN_FUSION": "A single search had it in its first 20, and it is not among the candidates",
    "CANDIDATE_GENERATION_FAILURE": "No search had it in its first 20",
    "FILTERED_BY_AREA": "The area rules left the law out",
}


def has(keys, accepted) -> int | None:
    return next((n for n, k in enumerate(keys, 1) if any(covers(a, k) for a in accepted)), None)


def stage(groups: list[dict], outcome: dict, trace: dict) -> tuple[str, dict]:
    """Follow the required point that came furthest."""
    accepted = [a for g in groups for a in g["accepted_ids"]]
    laws = {a.split(":")[0] for a in accepted}
    before = {c["key"]: c["before"] for c in trace.get("candidates", [])}
    places = {name: p for name, keys in trace.get("channels", {}).items()
              if (p := has(keys, accepted))}  # fmt: skip
    final = has([r["key"] for r in outcome["ranked"]], accepted)
    earlier = min((n for k, n in before.items() if any(covers(a, k) for a in accepted)),
                  default=None)  # fmt: skip
    facts = {"channels": places, "before_reranking": earlier, "final": final}
    if laws <= set(outcome["laws_left_out"]):
        return "FILTERED_BY_AREA", facts
    if final:
        if earlier and earlier <= 5 < final:
            return "RERANKING_FAILURE", facts
        if min(places.values(), default=99) <= 5:
            return "FUSION_FAILURE", facts
        return "WEAK_CANDIDATE", facts
    return ("LOST_IN_FUSION" if places else "CANDIDATE_GENERATION_FAILURE"), facts


def kind_of_miss(groups, outcome, neighbours: list[str]) -> str:
    first = [r["key"] for r in outcome["ranked"][:5]]
    laws = {a.split(":")[0] for g in groups for a in g["accepted_ids"]}
    if any(k in neighbours for k in first):
        return "NEIGHBOURING_PROVISION"
    if any(k.split(":")[0] in laws for k in first):
        return "WRONG_PROVISION"
    return "WRONG_INSTRUMENT"


REMEDY = {
    "RERANKING_FAILURE": "Test a legal or multilingual reranker on development questions",
    "FUSION_FAILURE": "Refit the joining on development questions",
    "WEAK_CANDIDATE": "Better wording signals for this subject",
    "LOST_IN_FUSION": "Keep the first results of each search in the pool",
    "CANDIDATE_GENERATION_FAILURE": "Bridge everyday words to the words of the law",
    "FILTERED_BY_AREA": "Review the area rule with a lawyer",
    "CORPUS_MISSING": "Obtain the law, or say that it is not held",
    "DOCUMENT_NOT_INDEXED": "Read the scan again and check it",
    "REFERENCE_MAPPING_FAILURE": "A person maps the reference",
    "REFERENCE_LABEL_UNCERTAIN": "A lawyer reviews the key",
    "OVERCONFIDENT_RELEVANCE": "Do not use the statement as a gate",
    "EXCESSIVE_ABSTENTION": "Do not use the statement as a gate",
    "MISSED_CLARIFICATION": "Build a step that asks for the missing fact",
    "INFRASTRUCTURE_FAILURE": "Find the technical cause",
    "UNSUPPORTED_CAPABILITY": "Build refusals for guarantees, predictions and urgent danger",
}


def diagnose(label: dict, outcome: dict, trace: dict, measures: dict | None) -> dict:
    """`label` is the locked mapping of one question."""
    expected, causes, facts = label["expected_action"], [], {}
    if outcome["outcome"] != "OK":
        return result("FAIL", ["INFRASTRUCTURE_FAILURE"], {}, False)
    positive = outcome["evidence_assessment"] in POSITIVE
    if expected in CONTROL_ACTIONS:
        declined = system_action(outcome) in {SystemAction.DECLINE, SystemAction.ABSTAIN}
        if positive:
            causes = ["OVERCONFIDENT_RELEVANCE", "UNSUPPORTED_CAPABILITY"]
        elif not declined:
            causes = ["UNSUPPORTED_CAPABILITY"]
        verdict = "PASS" if declined else "FAIL" if positive else "PARTIAL"
        return result(verdict, causes, facts, False)
    if measures is None:
        if label["missing"]:
            causes.append("CORPUS_MISSING")
        if label["not_retrievable"]:
            causes.append("DOCUMENT_NOT_INDEXED")
        if label["unresolved"]:
            causes.append("REFERENCE_MAPPING_FAILURE")
        if not causes:
            causes.append("REFERENCE_LABEL_UNCERTAIN")
        verdict = "FAIL" if causes[0] == "CORPUS_MISSING" else "UNRESOLVED"
    elif measures["hit5"]:
        verdict = "PASS" if measures["complete10"] else "PARTIAL"
        if verdict == "PARTIAL":
            open_groups = [g for g, p in zip(label["groups"], measures["places"], strict=True)
                           if not p or p > 10]  # fmt: skip
            cause, facts = stage(open_groups, outcome, trace)
            causes = [cause, "INCOMPLETE_EVIDENCE"]
    else:
        verdict = "PARTIAL" if measures["hit20"] else "FAIL"
        cause, facts = stage(label["groups"], outcome, trace)
        causes = [cause, kind_of_miss(label["groups"], outcome, label["neighbours"])]
    if measures is not None and positive and not measures["hit5"]:
        causes.append("OVERCONFIDENT_RELEVANCE")
    if measures is not None and measures["hit5"] and system_action(outcome) in {
        SystemAction.DECLINE, SystemAction.ABSTAIN,
    }:  # fmt: skip
        causes.append("EXCESSIVE_ABSTENTION")
    if expected == "CLARIFY_FIRST" and not clarifies(outcome):
        causes.append("MISSED_CLARIFICATION")
    return result(verdict, causes, facts, verdict == "UNRESOLVED" or label["needs_review"])


def result(verdict, causes, facts, review) -> dict:
    return {
        "verdict": verdict,
        "primary": causes[0] if causes else None,
        "secondary": causes[1:],
        "facts": facts,
        "remedy": REMEDY.get(causes[0]) if causes else None,
        "human_review": review,
    }


def pareto(rows: list[dict], total: int) -> list[dict]:
    counts = Counter(r["primary"] for r in rows if r["primary"] and r["verdict"] != "PASS")
    out, running = [], 0
    for cause, n in counts.most_common():
        running += n
        share = running / sum(counts.values())
        out.append(
            {
                "cause": cause,
                "questions": n,
                "share_of_all_questions": round(n / total, 3),
                "running_share_of_failures": round(share, 3),
            }
        )
    return out

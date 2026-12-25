"""Measure retrieval against labelled questions. The labels are never given to the search.

One evidence group is one legal point, and any provision in the group settles it. The labels
were made by an AI and checked by software. No lawyer has reviewed them, so these numbers show
how well the search finds what the labels expect. They do not measure legal correctness.
"""

import fnmatch
import hashlib
import json
import math
import statistics
import time
from collections import Counter, defaultdict

from .coverage import SUFFICIENT, CoverageStatus
from .evidence import EvidencePackage, PackageBuilder
from .search import RetrievalConfig

TARGETS = {
    "exact_hit1": 1.0,
    "instrument_hit5": 0.90,
    "provision_hit5": 0.80,
    "recall10": 0.80,
    "mrr": 0.65,
    "citation_integrity": 1.0,
}
# What the Phase 1B question bank says about its corpus, as statuses of this phase. Written
# before any held-out question was read.
FOUND = (
    "RELEVANT_EVIDENCE_FOUND", "PARTIAL_EVIDENCE_FOUND", "SOURCE_VERSION_UNCERTAIN",
    "CONFLICTING_SOURCES",
)  # fmt: skip
NOT_HELD = ("OUTSIDE_CORPUS_COVERAGE", "INSUFFICIENT_EVIDENCE")
BANK_COVERAGE = {
    "FULLY_SUPPORTED_BY_AVAILABLE_CORPUS": FOUND,
    "PARTIALLY_SUPPORTED": FOUND,
    "MISSING_AMENDMENT": ("SOURCE_VERSION_UNCERTAIN", "PARTIAL_EVIDENCE_FOUND"),
    "MISSING_PRIMARY_SOURCE": NOT_HELD,
    "OUTSIDE_CURRENT_SCOPE": NOT_HELD,
    "JURISDICTION_UNCERTAIN": ("JURISDICTION_UNCLEAR",),
    "REQUIRES_CLARIFICATION": ("CLARIFICATION_NEEDED",),
    "REQUIRES_PROFESSIONAL_REVIEW": (*NOT_HELD, "CLARIFICATION_NEEDED"),
}


def labels_sha256(questions: list[dict]) -> str:
    return hashlib.sha256(
        json.dumps(questions, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def matches(key: str, patterns) -> bool:
    return any(fnmatch.fnmatchcase(key, p) for p in patterns)


def ranking_metrics(ranked: list[str], groups: list[list[str]], supporting: list[str]) -> dict:
    """Scores of one ranked list of citation keys. Rank 1 is the first result."""
    wanted = [p for g in groups for p in g]
    good = [matches(k, wanted) for k in ranked]
    first = next((n for n, x in enumerate(good, 1) if x), None)
    laws = {p.split(":")[0] for p in wanted}
    law = next((n for n, k in enumerate(ranked, 1) if k.split(":")[0] in laws), None)

    def recall(n):
        return sum(any(matches(k, g) for k in ranked[:n]) for g in groups) / len(groups)

    # The first provision that settles a point earns 2, further ones and supporting ones 1.
    settled, gains = set(), []
    for key in ranked[:10]:
        new = {n for n, g in enumerate(groups) if matches(key, g)} - settled
        settled |= new
        gains.append(2 if new else 1 if matches(key, wanted) or matches(key, supporting) else 0)
    extra = len(wanted) - len(groups) + len(supporting)
    ideal = ([2] * len(groups) + [1] * extra)[:10]
    gain = sum(g / math.log2(n + 1) for n, g in enumerate(gains, 1))
    best = sum(g / math.log2(n + 1) for n, g in enumerate(ideal, 1))
    return {
        "first": first,
        "instrument_hit1": float(law == 1),
        "instrument_hit5": float(bool(law and law <= 5)),
        "provision_hit1": float(first == 1),
        "provision_hit5": float(bool(first and first <= 5)),
        "recall5": recall(5),
        "recall10": recall(10),
        "all_points10": float(recall(10) == 1),
        "precision5": sum(matches(k, wanted) or matches(k, supporting) for k in ranked[:5]) / 5,
        "mrr": 1 / first if first else 0.0,
        "ndcg10": min(1.0, gain / best) if best else 0.0,
    }


def package_keys(package: EvidencePackage) -> tuple[list[str], list[str]]:
    """Provisions found by search in their order, and those that were added to them."""
    found = sorted(
        [*package.primary_provisions, *package.judicial_material],
        key=lambda p: p.retrieval.rank or 999,
    )
    added = [*package.exceptions, *package.definitions, *package.related_provisions]
    keys = [p.citation_key for p in found]
    return keys, [p.citation_key for p in added if p.citation_key not in keys]


def judge(question: dict, ranked: list[str], package: EvidencePackage | None) -> dict:
    groups = question["evidence_groups"]
    row = {
        "id": question["id"],
        "language": question["language"],
        "domain": question["domain"],
        "type": question["type"],
        "points": "single" if len(groups) == 1 else "multi" if groups else "none",
        "ranked": ranked[:10],
    }
    if groups:
        row |= ranking_metrics(ranked, groups, question.get("supporting", []))
    if package is None:
        return row
    found, added = package_keys(package)
    if groups:
        before = [any(matches(k, g) for k in found) for g in groups]
        after = [any(matches(k, g) for k in found + added) for g in groups]
        row["package_recall"] = sum(after) / len(groups)
        row["points_missed"] = before.count(False)
        row["points_recovered"] = sum(a and not b for a, b in zip(after, before, strict=True))
        changed = [
            p for p in package.primary_provisions
            if p.amendment.recorded_changes and matches(p.citation_key, sum(groups, []))
        ]  # fmt: skip
        if changed:
            row["amendments_shown"] = float(bool(package.amendments))
    every = [
        *package.primary_provisions, *package.judicial_material, *package.related_provisions,
        *package.exceptions, *package.definitions,
    ]  # fmt: skip
    row["added"] = len(added)
    row["citations"] = len(every)
    row["citations_valid"] = sum(p.citation.valid for p in every)
    row["segments"] = sum(len(p.segments) for p in every)
    row["characters"] = sum(len(s.text) for p in every for s in p.segments)
    status = package.coverage_status.status
    row["status"] = status.value
    accepted = question.get("accepted_coverage") or []
    if accepted:
        row["status_accepted"] = float(status.value in accepted)
        if not any(CoverageStatus(x) in SUFFICIENT for x in accepted):
            row["false_sufficient"] = float(status in SUFFICIENT)
        elif all(CoverageStatus(x) in SUFFICIENT for x in accepted):
            row["false_refusal"] = float(status not in SUFFICIENT)
    return row


NUMBERS = (
    "instrument_hit1", "instrument_hit5", "provision_hit1", "provision_hit5", "recall5",
    "recall10", "all_points10", "precision5", "mrr", "ndcg10", "package_recall",
    "status_accepted", "false_sufficient", "false_refusal", "amendments_shown",
)  # fmt: skip


def average(rows: list[dict]) -> dict:
    """Means with the number of questions behind each one."""
    found = {"questions": len(rows), "with_evidence": sum("mrr" in r for r in rows)}
    for name in NUMBERS:
        values = [r[name] for r in rows if name in r]
        if values:
            found[name] = round(statistics.fmean(values), 4)
            if name in {"status_accepted", "false_sufficient", "false_refusal", "amendments_shown"}:
                found[f"{name}_n"] = len(values)
    return found


def summarise(rows: list[dict]) -> dict:
    natural = [r for r in rows if r["type"] != "exact"]
    exact = [r for r in rows if r["type"] == "exact"]
    result = {"natural": average(natural)}
    if exact:
        result["exact_hit1"] = round(statistics.fmean(r["provision_hit1"] for r in exact), 4)
        result["exact_questions"] = len(exact)
    cited = sum(r.get("citations", 0) for r in rows)
    if cited:
        result["citations_checked"] = cited
        result["citation_integrity"] = sum(r["citations_valid"] for r in rows) / cited
        missed = sum(r.get("points_missed", 0) for r in natural)
        result["points_missed_by_search"] = missed
        result["points_recovered_by_references"] = sum(
            r.get("points_recovered", 0) for r in natural
        )
        result["characters_median"] = statistics.median(r["characters"] for r in rows)
        result["statuses"] = dict(Counter(r["status"] for r in natural).most_common())
    groups: dict[str, dict] = {}
    for name in ("domain", "language", "points", "type"):
        parts = defaultdict(list)
        for r in natural:
            parts[r[name]].append(r)
        groups[name] = {k: average(v) for k, v in sorted(parts.items())}
    result["by"] = groups
    return result


def percentile(values: list[float], share: float) -> float:
    ordered = sorted(values)
    return round(ordered[min(len(ordered) - 1, math.ceil(share * len(ordered)) - 1)], 1)


def run(
    builder: PackageBuilder, questions: list[dict], config: RetrievalConfig, *, packages=True
) -> tuple[dict, list[dict]]:
    """Ask every question once. Without packages only the ranked list is scored."""
    rows, times = [], []
    for question in questions:
        started = time.perf_counter()
        result = builder.retriever.search(question["question"], config)
        package = builder.package(result) if packages else None
        times.append((time.perf_counter() - started) * 1000)
        ranked = [c.key for c in result.candidates]
        rows.append(judge(question, ranked, package) | {"ms": round(times[-1], 1)})
    summary = summarise(rows)
    summary["latency_ms"] = {
        "median": round(statistics.median(times), 1),
        "p95": percentile(times, 0.95),
        "max": round(max(times), 1),
    }
    return summary, rows


def bank_question(entry: dict) -> dict:
    """A question of the Phase 1B bank in the form used here. Each listed provision is a point
    of its own, because the bank does not say which of them can replace each other."""
    keys = list(
        dict.fromkeys(
            p.split(":", 1)[0].split("--")[0] + ":" + p.split(":", 1)[1].split("~")[0]
            for p in entry["candidate_provisions"]
        )
    )
    return {
        "id": entry["id"],
        "language": entry["language"],
        "domain": entry["category"].lower(),
        "type": "natural",
        "question": entry["question"],
        "evidence_groups": [[k] for k in keys],
        "supporting": [],
        "accepted_coverage": list(BANK_COVERAGE.get(entry["coverage"], ())),
    }

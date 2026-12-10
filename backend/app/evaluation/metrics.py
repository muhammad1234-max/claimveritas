"""Case-level metrics. Failures stay in denominators; missing measurements stay unknown."""

import math
from collections import Counter
from decimal import Decimal

VERDICTS = ("SUPPORTED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE", "NEEDS_REVIEW")


def tool_outcomes(events):
    """One outcome per started invocation, including post-return validation failures."""
    names = {"hybrid_search", "verified_references", "verify_quote", "serialize_quote"}
    outcomes, latest, contexts = [], {}, {}
    for event in events:
        operation = event["operation"]
        # A tool's return can be rejected by its node after the initial 'ok' event.
        invalid = {
            "invalid_retrieval": "hybrid_search",
            "invalid_traversal": "verified_references",
            "invalid_citation": "verify_quote",
            "unverifiable_quote": "verify_quote",
            "invalid_serialized_citation": "serialize_quote",
            "stale_citation": "serialize_quote",
        }.get(event.get("code"))
        if event.get("code") == "invalid_tool_output":
            candidate = {
                "retrieve": "hybrid_search",
                "follow_references": "verified_references",
                "select_and_verify_spans": "verify_quote",
                "finalize": "serialize_quote",
            }.get(event.get("node"))
            context = tuple(event.get(k) for k in ("node", "claim_index", "retry_count"))
            if candidate in contexts and contexts[candidate] == context:
                invalid = candidate
        if event["status"] in {"error", "rejected"} and invalid in latest:
            outcomes[latest[invalid]] = False
        if operation not in names:
            continue
        if event["status"] == "started":
            latest[operation] = len(outcomes)
            contexts[operation] = tuple(
                event.get(k) for k in ("node", "claim_index", "retry_count")
            )
            outcomes.append(False)
        elif operation in latest:
            outcomes[latest[operation]] = event["status"] == "ok"
    return outcomes


def ratio(numerator, denominator):
    return dict(
        count=numerator,
        total=denominator,
        percent=100 * numerator / denominator if denominator else None,
    )


def wilson(successes, total):
    """Descriptive 95% Wilson interval; purposive samples are not population estimates."""
    if not total:
        return None
    z, p = 1.959963984540054, successes / total
    center = (p + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total**2)) / (1 + z * z / total)
    return dict(low_percent=100 * max(0, center - half), high_percent=100 * min(1, center + half))


def checked_usage(value):
    if value is None:
        return None
    if not isinstance(value, dict) or any(
        type(value.get(k)) is not int or value[k] < 0 for k in ("input_tokens", "output_tokens")
    ):
        raise ValueError("Invalid provider token measurements")
    total = value["input_tokens"] + value["output_tokens"]
    if "total_tokens" in value and (
        type(value["total_tokens"]) is not int or value["total_tokens"] != total
    ):
        raise ValueError("Inconsistent provider token totals")
    reason = value.get("reasoning_tokens")
    if reason is not None and (
        type(reason) is not int or not 0 <= reason <= value["output_tokens"]
    ):
        raise ValueError("Invalid reasoning usage")
    return dict(value, total_tokens=total)


def _path_in(expected, actual):
    return bool(expected) and any(
        actual[i : i + len(expected)] == expected for i in range(len(actual) - len(expected) + 1)
    )


def summarize(
    cases,
    records,
    *,
    labelled=False,
    input_usd_per_million=None,
    output_usd_per_million=None,
    _category_breakdown=True,
):
    ids = [c["id"] for c in cases]
    if len(set(ids)) != len(ids) or len({r["id"] for r in records}) != len(records):
        raise ValueError("Duplicate case identifiers")
    if set(r["id"] for r in records) - set(ids):
        raise ValueError("Unknown case result")
    by_id = {r["id"]: r for r in records}
    rows = [by_id.get(i, dict(id=i, status="missing")) for i in ids]
    matrix = {v: {p: 0 for p in (*VERDICTS, "FAILED")} for v in VERDICTS}
    correct = hits = eligible = insufficient = recalled = matched_ids = gold_ids = 0
    recalls, buckets, multi = [], {}, []
    for case, row in zip(cases, rows, strict=True):
        prediction = row.get("verdict") if row.get("status") == "completed" else "FAILED"
        if prediction not in VERDICTS:
            prediction = "FAILED"
        bucket = buckets.setdefault(case.get("bucket", "unspecified"), [])
        bucket.append((case, row, prediction))
        if labelled:
            gold = case["gold_verdict"]
            if gold not in VERDICTS:
                raise ValueError("Unlabelled case cannot be scored")
            matrix[gold][prediction] += 1
            correct += gold == prediction
            evidence = set(case["gold_sections"])
            if evidence:
                eligible += 1
                found = len(evidence & set(row.get("initial_top5", [])[:5]))
                hits += bool(found)
                matched_ids += found
                gold_ids += len(evidence)
                recalls.append(found / len(evidence))
            if gold == "INSUFFICIENT_EVIDENCE":
                insufficient += 1
                recalled += prediction == gold
            if case.get("requires_cross_reference"):
                groups = case.get("gold_evidence_groups", [])
                emitted = [e for e in row.get("evidence", []) if e.get("verified") is True]
                coverage = len(groups) >= 2 and all(
                    any(
                        e["section_id"] in g["section_ids"]
                        and e["relation"] == g["relation"]
                        and e.get("assessed") is True
                        for e in emitted
                    )
                    for g in groups
                )
                path = any(
                    _path_in(case.get("required_reference_ids", []), e.get("reference_ids", []))
                    for e in emitted
                )
                multi.append(prediction == gold and coverage and path)
    latencies = [r["latency_seconds"] for r in rows if "latency_seconds" in r]
    if any(type(t) not in (int, float) or not math.isfinite(t) or t < 0 for t in latencies):
        raise ValueError("Invalid measured latency")
    latencies.sort()
    quotes = [q for r in rows for q in r.get("quote_checks", [])]
    tools = [t for r in rows for t in r.get("tool_checks", [])]
    if any(type(v) is not bool for v in quotes + tools):
        raise ValueError("Quote/tool checks must be explicit booleans")
    usage = [checked_usage(r.get("provider_usage")) for r in rows]
    complete_usage = bool(usage) and all(u is not None for u in usage)
    known = [
        u if u is not None else checked_usage(r.get("known_provider_usage"))
        for r, u in zip(rows, usage, strict=True)
    ]
    known = [u for u in known if u is not None]
    totals = {
        k: sum(u[k] for u in known) for k in ("input_tokens", "output_tokens", "total_tokens")
    }
    totals["reasoning_tokens_known"] = sum(u.get("reasoning_tokens") or 0 for u in known)
    cost = known_cost = None
    if input_usd_per_million is not None and output_usd_per_million is not None:
        rates = [Decimal(str(v)) for v in (input_usd_per_million, output_usd_per_million)]
        if any(not v.is_finite() or v < 0 for v in rates):
            raise ValueError("Invalid token prices")
        known_cost = float(
            (totals["input_tokens"] * rates[0] + totals["output_tokens"] * rates[1]) / 1_000_000
        )
        cost = known_cost if complete_usage else None
    per_category = {}
    if _category_breakdown:
        for name, entries in buckets.items():
            detail = summarize(
                [c for c, _, _ in entries],
                [r for _, r, _ in entries],
                labelled=labelled,
                input_usd_per_million=input_usd_per_million,
                output_usd_per_million=output_usd_per_million,
                _category_breakdown=False,
            )
            per_category[name] = {
                k: v
                for k, v in detail.items()
                if k not in {"per_category", "provider_usage", "confusion_matrix"}
            }
    completed = [r for r in rows if r.get("status") == "completed"]
    decisive = [r for r in completed if r.get("verdict") in {"SUPPORTED", "CONTRADICTED"}]
    requests = [r.get("dispatch_count") for r in rows]
    if any(n is not None and (type(n) is not int or n < 0) for n in requests):
        raise ValueError("Invalid dispatch accounting")
    return dict(
        cases=len(cases),
        status_counts=dict(Counter(r["status"] for r in rows)),
        accuracy=ratio(correct, len(cases)) if labelled else None,
        accuracy_wilson_95=wilson(correct, len(cases)) if labelled else None,
        confusion_matrix=matrix if labelled else None,
        retrieval_at_5=ratio(hits, eligible) if labelled else None,
        retrieval_recall_at_5=dict(
            micro=ratio(matched_ids, gold_ids),
            macro_percent=100 * sum(recalls) / len(recalls) if recalls else None,
        )
        if labelled
        else None,
        retrieval_excluded=len(cases) - eligible if labelled else None,
        insufficient_recall=ratio(recalled, insufficient) if labelled else None,
        quote_integrity=ratio(sum(q is True for q in quotes), len(quotes)),
        quote_measurement_cases=sum("quote_checks" in r for r in rows),
        tool_success=ratio(sum(t is True for t in tools), len(tools)),
        tool_measurement_cases=sum("tool_checks" in r for r in rows),
        review_rate=ratio(sum(r.get("needs_review") is True for r in rows), len(rows)),
        needs_review_predictions=ratio(
            sum(r.get("verdict") == "NEEDS_REVIEW" for r in completed), len(rows)
        ),
        abstention_rate=ratio(
            sum(r.get("verdict") in {"NEEDS_REVIEW", "INSUFFICIENT_EVIDENCE"} for r in completed),
            len(rows),
        ),
        decisive_coverage=ratio(len(decisive), len(rows)),
        selective_accuracy=ratio(
            sum(
                r["verdict"] == next(c["gold_verdict"] for c in cases if c["id"] == r["id"])
                for r in decisive
            ),
            len(decisive),
        )
        if labelled
        else None,
        per_category=per_category,
        multi_hop_evidence_success=ratio(sum(multi), len(multi)) if labelled else None,
        provider_failures=sum(r.get("provider_failure") is True for r in rows),
        budget_stops=sum(r.get("budget_stop") is True for r in rows),
        authorization_or_budget_stops=sum(
            r.get("authorization_or_budget_stop") is True for r in rows
        ),
        retrieval_measurement_cases=sum(
            r.get("retrieval_measurement_available", "initial_top5" in r) is True for r in rows
        ),
        failure_reason_counts=dict(
            Counter(code for r in rows for code in set(r.get("failure_reasons", [])))
        ),
        provider_requests_known=sum(n for n in requests if n is not None),
        provider_request_count_complete=bool(rows) and all(n is not None for n in requests),
        latency=dict(
            measured=len(latencies),
            missing=len(rows) - len(latencies),
            p50=latencies[math.ceil(0.5 * len(latencies)) - 1] if latencies else None,
            p95=latencies[math.ceil(0.95 * len(latencies)) - 1] if latencies else None,
        ),
        provider_usage_complete=complete_usage,
        provider_usage=usage,
        usage_unknown_cases=sum(u is None for u in usage),
        known_token_totals=totals,
        reasoning_usage_complete=complete_usage
        and all(u.get("reasoning_tokens") is not None for u in usage),
        known_usage_cost_component_usd=known_cost,
        estimated_cost_usd=cost,
    )

"""Read-only normalization of saved runs. Never invokes a model or trusts quote flags."""

from typing import get_args
from uuid import UUID

from app.core.model_diagnostics import FailureCategory
from app.evaluation.benchmark import digest
from app.evaluation.metrics import VERDICTS, checked_usage, tool_outcomes
from app.ingestion.storage import source_records
from app.workflow.decomposition import offset_failure
from app.workflow.schemas import Assessment, Decomposition

SAFE_ERRORS = set(get_args(FailureCategory)) | {
    "ambiguous_decomposition",
    "invalid_decomposition",
    "incomplete_decomposition",
    "invalid_retrieval",
    "invalid_traversal",
    "invalid_selection",
    "invalid_reformulation",
    "unverifiable_quote",
    "invalid_citation",
    "invalid_assessment_citations",
    "inconsistent_assessment",
    "model_output_invalid",
    "model_failure",
    "model_timeout",
    "workflow_failure",
    "worker_failure",
    "deadline",
    "model_output_budget",
    "model_token_budget",
    "model_input_budget",
    "model_call_budget",
    "tool_budget",
    "step_budget",
    "insufficient_context",
    "invalid_tool_output",
    "invalid_serialized_citation",
    "stale_citation",
    "citation_invalid",
    "case_input_mismatch",
    "malformed_prediction",
    "unsupported_atomic_aggregation",
    "incomplete_run",
    "audit_inconsistent",
}
BUDGET_ERRORS = {
    "model_token_budget",
    "model_input_budget",
    "model_call_budget",
    "tool_budget",
    "step_budget",
    "insufficient_context",
}


def model_input(case):
    """The sole benchmark-to-application projection: reference answers never cross."""
    return {"text": case["claim"]}


def reference_ids(path, target, seeds, nodes, trusted):
    if not path:
        return []
    current = path[0].get("from_section_id")
    if current not in seeds:
        raise ValueError("Path does not start at a retrieved seed")
    ids = []
    for step in path:
        to = step.get("to_section_id")
        if step.get("from_section_id") != current or to not in nodes:
            raise ValueError("Disconnected retrieval path")
        if step.get("kind") == "containment":
            if nodes[to]["parent_id"] != current:
                raise ValueError("Invalid containment")
        elif step.get("kind") == "reference":
            rid = step.get("reference_id")
            expected = trusted.get(rid)
            if expected is None or any(step.get(k) != v for k, v in expected.items()):
                raise ValueError("Reference is absent from exact audited allowlist")
            ids.append(rid)
        else:
            raise ValueError("Invalid retrieval step")
        current = to
    if current != target or not 1 <= len(ids) <= 2 or len(set(ids)) != len(ids):
        raise ValueError("Invalid reference endpoint/depth")
    return ids


def normalize(case, payload, snapshot, verify_quote, *, ledger=None, retrieval_probe=None):
    sections = {s["id"]: s for s in snapshot["sections"]}
    records = source_records(snapshot)
    trusted = {r["id"]: r for r in records["section_references"] if r["verified"]}
    nodes = {r["id"]: r for r in records["sections"]}
    reasons, quotes, evidence, atomic_top5 = [], [], [], []
    try:
        run_id = str(UUID(payload.get("run_id")))
    except (ValueError, TypeError, AttributeError):
        run_id = None
        reasons.append("malformed_prediction")
    row = dict(
        id=case["id"],
        status="failed",
        persisted_status=payload.get("status")
        if payload.get("status") in {"completed", "failed", "running"}
        else "unknown",
        needs_review=False,
        quote_checks=quotes,
        evidence=evidence,
        initial_top5=[],
        atomic_initial_top5=atomic_top5,
        provider_usage=None,
        known_provider_usage=None,
        source_run_id=run_id,
        source_result_sha256=digest(payload),
        execution_mode=payload.get("assessment_mode")
        if payload.get("assessment_mode") in {"hosted", "mock"}
        else "unknown",
    )
    if payload.get("input_text") != case["claim"] or (
        payload.get("document_version") != snapshot["manifest"]["document_version"]
        or payload.get("corpus_sha256") != snapshot["manifest"]["raw_sha256"]
    ):
        raise ValueError("Saved result does not match benchmark input/source")
    atoms = payload.get("atomic_results", [])
    if payload.get("status") != "completed":
        reasons.append("incomplete_run")
    if (
        not isinstance(atoms, list)
        or len(atoms) > 5
        or (not atoms and payload.get("status") == "completed")
    ):
        raise ValueError("Malformed atomic results")
    row["needs_review"] = any(a.get("needs_review") is True for a in atoms)
    audits, mappings, predictions = [], [], []
    for atom in atoms:
        meta = atom.get("workflow_metadata", {})
        for code in [*payload.get("errors", []), *meta.get("errors", [])]:
            if code != "uncertain_or_conflicting":
                reasons.append(code if code in SAFE_ERRORS else "workflow_failure")
        mappings.append(meta.get("claim"))
        predictions.append(atom.get("machine_verdict"))
        attempts = meta.get("attempts", [])
        observed = [h["section_id"] for h in attempts[0]["initial"]][:5] if attempts else []
        if any(sid not in sections for sid in observed):
            reasons.append("invalid_retrieval")
        atomic_top5.append([sid for sid in observed if sid in sections])
        if "provider_audit" in meta:
            audits.append(meta["provider_audit"])
        assessment = None
        if meta.get("assessment") is not None:
            try:
                assessment = Assessment.model_validate(meta["assessment"])
            except ValueError:
                reasons.append("malformed_prediction")
        judgments = {j.evidence_id: j.relation for j in assessment.judgments} if assessment else {}
        for ordinal, e in enumerate(atom.get("evidence", []), 1):
            good = False
            try:
                raw = sections[e["canonical_section_id"]]["raw_text"]
                good = (
                    e.get("verified") is True
                    and type(e["start"]) is int
                    and type(e["end"]) is int
                    and 0 <= e["start"] < e["end"] <= len(raw)
                    and raw[e["start"] : e["end"]] == e["quote"]
                    and verify_quote(e) is True
                )
            except Exception:
                pass  # No rejected quote or raw exception enters the scoring record.
            quotes.append(good)
            seeds = {h["section_id"] for attempt in attempts for h in attempt.get("initial", [])}
            try:
                path_ids = reference_ids(
                    e.get("retrieval_metadata", {}).get("path", []),
                    e.get("canonical_section_id"),
                    seeds,
                    nodes,
                    trusted,
                )
            except (ValueError, TypeError, KeyError):
                path_ids = []
                reasons.append("invalid_traversal")
            role = e.get("role")
            evidence.append(
                dict(
                    section_id=e.get("canonical_section_id")
                    if e.get("canonical_section_id") in sections
                    else None,
                    relation=role if role in {"supports", "contradicts", "context"} else None,
                    verified=good,
                    assessed=judgments.get(f"e{ordinal}") == role,
                    reference_ids=path_ids,
                )
            )
        if atom.get("machine_verdict") in {"SUPPORTED", "CONTRADICTED"} and not atom.get(
            "evidence"
        ):
            reasons.append("citation_invalid")
        if assessment is not None and (
            set(judgments) != {f"e{i}" for i in range(1, len(atom.get("evidence", [])) + 1)}
            or any(
                judgments.get(f"e{i}") != e.get("role")
                for i, e in enumerate(atom.get("evidence", []), 1)
            )
        ):
            reasons.append("malformed_prediction")
    if False in quotes:
        reasons.append("citation_invalid")
    try:
        d = Decomposition.model_validate(dict(claims=mappings, ambiguous=False))
        if offset_failure(d, case["claim"]):
            reasons.append("invalid_decomposition")
    except ValueError:
        reasons.append("invalid_decomposition")
    if len(atoms) > 1 and case.get("logical_form") != "conjunction":
        reasons.append("unsupported_atomic_aggregation")
    if any(p not in VERDICTS for p in predictions):
        reasons.append("malformed_prediction")
    # Original target uses initial top five for the original, unsplit case input.
    if retrieval_probe is not None:
        ids = retrieval_probe.get("initial_top5", [])
        if (
            retrieval_probe.get("query") != case["claim"]
            or retrieval_probe.get("source_sha256") != snapshot["manifest"]["raw_sha256"]
            or len(ids) > 5
            or len(set(ids)) != len(ids)
            or any(sid not in sections for sid in ids)
        ):
            raise ValueError("Retrieval probe query/source/ranking mismatch")
        row["initial_top5"] = retrieval_probe["initial_top5"][:5]
    elif len(atoms) == 1 and mappings[0] and mappings[0].get("text") == case["claim"]:
        row["initial_top5"] = atomic_top5[0]
    row["retrieval_measurement_available"] = retrieval_probe is not None or len(atoms) == 1
    if payload.get("trace") is not None:
        row["tool_checks"] = tool_outcomes(payload["trace"])
    if "duration_ms" in payload:
        row["latency_seconds"] = payload["duration_ms"] / 1000
    calls = []
    if audits:
        if len(audits) != len(atoms) or any(a != audits[0] for a in audits):
            reasons.append("audit_inconsistent")
        else:
            # G5 persists the same run-level audit in each atomic result: count it once.
            calls = audits[0].get("calls", [])
            if payload.get("assessment_mode") == "hosted" and (
                audits[0].get("provider") != "openai"
                or audits[0].get("execution_mode") != "hosted"
                or payload.get("model_id") != "openai:gpt-6.1-sol"
            ):
                reasons.append("provider_model_mismatch")
    elif ledger is not None:
        # Interrupted workers can have durable, charged requests but no finalized
        # atomic results. Preserve those failures and their known usage.
        calls = ledger.get("calls", [])
    if payload.get("assessment_mode") == "hosted" and (
        not audits or (ledger is not None and ledger.get("slots_consumed") != len(calls))
    ):
        reasons.append("audit_inconsistent")
    known, unknown = [], 0
    for call in calls:
        try:
            u = checked_usage(call.get("usage"))
        except ValueError:
            u = None
            reasons.append("provider_usage_invalid")
        if u is None:
            unknown += 1
        else:
            known.append(u)
        if call.get("status") != "validated" or call.get("http_status") != 200:
            code = (call.get("diagnostics") or {}).get("failure_category")
            reasons.append(code if code in SAFE_ERRORS else "provider_http_failure")
    if unknown:
        reasons.append("provider_usage_invalid")
    if known or (ledger is not None and ledger.get("slots_consumed") == 0):
        totals = {
            k: sum(u[k] for u in known) for k in ("input_tokens", "output_tokens", "total_tokens")
        }
        totals["reasoning_tokens"] = (
            sum(u.get("reasoning_tokens") or 0 for u in known)
            if all(u.get("reasoning_tokens") is not None for u in known)
            else None
        )
        row["known_provider_usage"] = totals
        if not unknown:
            row["provider_usage"] = totals
    row["dispatch_count"] = ledger["slots_consumed"] if ledger is not None else len(calls) or None
    if not reasons:
        row["status"] = "completed"
        row["verdict"] = (
            "NEEDS_REVIEW"
            if "NEEDS_REVIEW" in predictions
            else "CONTRADICTED"
            if "CONTRADICTED" in predictions
            else "INSUFFICIENT_EVIDENCE"
            if "INSUFFICIENT_EVIDENCE" in predictions
            else "SUPPORTED"
        )
    row["failure_reasons"] = sorted(set(reasons))
    row["provider_failure"] = any(c.startswith(("provider_", "structured_")) for c in reasons)
    row["budget_stop"] = bool(set(reasons) & BUDGET_ERRORS)
    row["authorization_or_budget_stop"] = "request_authorization_or_budget_failure" in reasons
    return row

"""Sequential benchmark client of the normal API. Reference answers never enter requests.

Preparation is offline. Execution requires the same owner-approved session as the
web application, plus validated frozen protocol-bound references. Claims once admitted to a
batch are never POSTed again, even after interruption or failure.
"""

import json
import time
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
from uuid import uuid4

from app.core.budget import BudgetDenied
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.groq_workflow_guard import digest as policy_digest
from app.core.groq_workflow_guard import read_record
from app.core.model_diagnostics import ModelDiagnostics
from app.core.openai_offline import OpenAICall
from app.core.openai_session import (
    CASE_FAILURES,
    BenchmarkSessionPolicy,
    CapacitySessionPolicy,
    contained_decomposition,
    make_policy,
    prepare,
)
from app.evaluation.annotations import validate_frozen
from app.evaluation.benchmark import digest
from app.evaluation.records import model_input, normalize
from app.ingestion.snapshot import load_snapshot


class LocalAPI:
    def __init__(self, base="http://127.0.0.1:8000"):
        parts = urlparse(base)
        if (
            parts.scheme != "http"
            or parts.hostname not in {"localhost", "127.0.0.1", "::1"}
            or parts.path not in {"", "/"}
            or parts.username
            or parts.password
            or parts.query
            or parts.fragment
        ):
            raise ValueError("Only the local application is supported")
        self.base = base.rstrip("/")

    def __call__(self, method, path, body=None):
        wire = json.dumps(body).encode() if body is not None else None
        request = Request(
            self.base + "/api/v1/" + path,
            data=wire,
            method=method,
            headers={"Content-Type": "application/json"},
        )

        # No retry and no redirect to a provider. The API owns all provider access.
        class NoRedirect(HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                raise BudgetDenied("Local API redirects are forbidden")

        with build_opener(ProxyHandler({}), NoRedirect()).open(request, timeout=120) as response:
            raw = response.read(2000001)
        if len(raw) > 2000000:
            raise ValueError("Application response too large")
        return json.loads(raw)


def prepare_batch(
    root,
    dataset,
    ids,
    *,
    max_micro_usd,
    max_run_micro_usd,
    max_requests,
    max_tokens,
    max_run_tokens,
    mode="hosted",
    benchmark_cohort_id=None,
    case_failure_policy=None,
):
    snapshot = load_snapshot(root / "data")
    if mode == "hosted":
        validate_frozen(dataset, snapshot)
    cases = {c["id"]: c for c in dataset["cases"]}
    if not ids or len(ids) > 20 or len(set(ids)) != len(ids) or set(ids) - set(cases):
        raise ValueError("Select distinct existing benchmark IDs")
    batch = dict(
        dataset_sha256=digest(dataset),
        cases=[
            dict(id=i, run_id=str(uuid4()), claim_sha256=policy_digest(cases[i]["claim"]))
            for i in ids
        ],
    )
    recovery = {}
    if benchmark_cohort_id is not None or case_failure_policy is not None:
        recovery = dict(
            benchmark_cohort_id=benchmark_cohort_id, case_failure_policy=case_failure_policy
        )
    policy = make_policy(
        root,
        **recovery,
        mode=mode,
        max_runs=len(ids),
        max_requests=max_requests,
        max_run_requests=min(26, max_requests),
        max_micro_usd=max_micro_usd,
        max_run_micro_usd=max_run_micro_usd,
        max_tokens=max_tokens,
        max_run_tokens=max_run_tokens,
        dataset_sha256=digest(dataset),
        batch_manifest_sha256=policy_digest(batch),
        allowed_claim_hashes=[policy_digest(cases[i]["claim"]) for i in ids],
    )
    directory = prepare(root, policy)
    _write_exclusive(directory / "benchmark.json", batch)
    return policy


def contained_case_failure(store, result, receipt):
    """Continue only explicitly allowed terminal failures with reconciled durable usage."""
    terminal = (
        {"completed", "failed"} if isinstance(store.policy, CapacitySessionPolicy) else {"failed"}
    )
    if not isinstance(store.policy, BenchmarkSessionPolicy) or result.get("status") not in terminal:
        return False
    run_id = result.get("run_id")
    local = store.accounting(run_id)
    ledger = receipt.get("ledger", {})
    if (
        not receipt.get("execution_finished")
        or not receipt.get("ready_for_next")
        or local["unknown_usage_requests"]
        or local["outstanding_micro_usd"]
        or any(ledger.get(k) != v for k, v in local.items())
        or (local["slots_consumed"] != 1 and not isinstance(store.policy, CapacitySessionPolicy))
    ):
        return False
    entries = [e for e in store.entries() if e["run_id"] == run_id]
    if isinstance(store.policy, CapacitySessionPolicy):
        calls = [OpenAICall.model_validate(e["outcome"]) for e in entries]
        codes = set(result.get("errors", []))
        for atom in result.get("atomic_results", []):
            codes.update(atom.get("workflow_metadata", {}).get("errors", []))
        codes.discard("uncertain_or_conflicting")
        return (
            bool(codes)
            and codes <= CASE_FAILURES
            and ledger.get("calls") == [c.model_dump(mode="json") for c in calls]
            and all(
                c.http_status == 200
                and c.usage is not None
                and (
                    c.status == "validated"
                    or contained_decomposition(
                        store.policy, c.operation, c.diagnostics or ModelDiagnostics(), c.usage
                    )
                )
                for c in calls
            )
            and not (store.directory / "stopped.json").exists()
        )
    call = OpenAICall.model_validate(entries[0]["outcome"])
    if ledger.get("calls") != [call.model_dump(mode="json")]:
        return False
    diag = call.diagnostics or ModelDiagnostics()
    codes = set(result.get("errors", []))
    expected = diag.failure_category
    ambiguous = (
        call.status == "validated"
        and diag.ambiguous is True
        and diag.offsets_verified is True
        and diag.provider_completion_status == "completed"
        and codes == {"ambiguous_decomposition"}
    )
    rejected = (
        call.status == "failed"
        and codes == {expected}
        and contained_decomposition(store.policy, call.operation, diag, call.usage)
    )
    return (
        call.http_status == 200
        and call.operation == "Decomposition"
        and call.usage is not None
        and (ambiguous or rejected)
        and not (store.directory / "stopped.json").exists()
    )


def execute_batch(
    root, dataset, store, api, probe, quote_check, *, sleep=time.sleep, clock=time.monotonic
):
    """Read-back after interruption is allowed; redispatch of a claimed case is not."""
    snapshot = load_snapshot(root / "data")
    fake = store.policy.mode == "offline_fake_application"
    if not fake:
        validate_frozen(dataset, snapshot)
    batch = read_record(store.directory / "benchmark.json")
    if (
        digest(dataset) != store.policy.dataset_sha256
        or policy_digest(batch) != store.policy.batch_manifest_sha256
    ):
        raise BudgetDenied("Benchmark dataset/manifest mismatch")
    mode = api("GET", "mode")
    if mode["inference_mode"] != "openai" or (mode["transport"] == "fake_https") != fake:
        raise BudgetDenied("Application mode does not match benchmark")
    cases = {c["id"]: c for c in dataset["cases"]}
    output = store.directory / "benchmark-records"
    output.mkdir(exist_ok=True)
    index = []
    for entry in batch["cases"]:
        case, run_id = cases[entry["id"]], entry["run_id"]
        if policy_digest(case["claim"]) != entry["claim_sha256"]:
            raise BudgetDenied("Changed benchmark claim")
        result_file = output / (case["id"] + ".json")
        if result_file.exists():
            saved = read_large(result_file)
            if saved["result"]["run_id"] != run_id:
                raise BudgetDenied("Changed saved benchmark result")
            index.append(
                dict(
                    id=case["id"],
                    run_id=run_id,
                    path=str(result_file.resolve()),
                    retrieval_probe=saved["retrieval_probe"],
                )
            )
            continue
        namespace = "offline-fake-" + store.session_id if fake else "hosted"
        if isinstance(store.policy, BenchmarkSessionPolicy):
            namespace += "/cohort-" + store.policy.benchmark_cohort_id
        guard = (
            root
            / "artifacts/benchmark-dispatch"
            / namespace
            / digest(dataset)
            / (case["id"] + ".json")
        )
        existing = read_record(guard) if guard.exists() else None
        if existing and existing != dict(session_id=store.session_id, run_id=run_id):
            raise BudgetDenied(
                "Case already dispatched in a different allocation; no automatic rerun"
            )
        if existing is None:
            store.verify()
            retrieval = probe(case["claim"])
            _write_exclusive(output / (case["id"] + "-probe.json"), retrieval)
            _write_exclusive(guard, dict(session_id=store.session_id, run_id=run_id))
            try:
                result = api(
                    "POST",
                    "verify",
                    dict(**model_input(case), request_id=run_id, inference_mode="openai"),
                )
            except Exception:
                _write_exclusive(
                    output / (case["id"] + "-client-failure.json"),
                    dict(error="submission_unknown_do_not_redispatch", run_id=run_id),
                )
                raise BudgetDenied("Submission interrupted; read back only") from None
        else:
            # The durable dispatch claim may precede HTTP admission. Never POST
            # again: a missing run is an explicit incomplete record, not a retry.
            result = api("GET", "runs/" + run_id)
        end = clock() + 330
        while result["status"] == "running":
            if clock() >= end:
                raise BudgetDenied("Benchmark polling deadline; no redispatch")
            sleep(1)
            result = api("GET", "runs/" + run_id)
        independent = api("GET", "runs/" + run_id)
        if independent != result or result["input_text"] != case["claim"]:
            raise BudgetDenied("Saved-result read-back mismatch")
        receipt = api("GET", f"runs/{run_id}/accounting")
        while not receipt.get("ready_for_next", False):
            if clock() >= end:
                raise BudgetDenied("Worker finalization deadline; no redispatch")
            sleep(1)
            receipt = api("GET", f"runs/{run_id}/accounting")
        retrieval = read_record(output / (case["id"] + "-probe.json"))
        row = normalize(
            case, result, snapshot, quote_check, ledger=receipt["ledger"], retrieval_probe=retrieval
        )
        may_continue = row["status"] != "completed" and contained_case_failure(
            store, result, receipt
        )
        saved = dict(
            result=result,
            receipt=receipt,
            retrieval_probe=retrieval,
            scoring_record=row,
            readback_verified=True,
            mode="offline_fake" if fake else "hosted",
        )
        if isinstance(store.policy, BenchmarkSessionPolicy):
            saved["failure_disposition"] = (
                (
                    "contained_case_no_retry"
                    if isinstance(store.policy, CapacitySessionPolicy)
                    else "contained_decomposition_no_retry"
                )
                if may_continue
                else "none"
                if row["status"] == "completed"
                else "session_stop"
            )
            saved["benchmark_cohort_id"] = store.policy.benchmark_cohort_id
        _write_exclusive(result_file, saved)
        index.append(
            dict(
                id=case["id"],
                run_id=run_id,
                path=str(result_file.resolve()),
                retrieval_probe=retrieval,
            )
        )
        # Persist all failures. Only the explicitly bound v2 policy can continue,
        # after independently checking the terminal run and durable usage ledger.
        if (store.directory / "stopped.json").exists():
            break
        if row["status"] != "completed" and not may_continue:
            store.stop("case_failure_not_contained")
            break
    return index


def read_large(path):
    raw = Path(path).read_bytes()
    if len(raw) > 2000000:
        raise BudgetDenied("Oversized benchmark result")
    return json.loads(raw)

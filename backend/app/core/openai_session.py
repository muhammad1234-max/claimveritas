"""Shared durable admission/accounting for local web and benchmark execution.

Preparation never authorizes dispatch. Historical experiment directories are not
read or changed. Integer financial units are millionths of USD.
"""

import os
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Literal
from uuid import UUID, uuid4

from pydantic import Field, model_validator

from app.core.budget import BudgetDenied
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.groq_workflow_guard import digest, read_record
from app.workflow.schemas import StrictModel

INPUT_CAPS = dict(Decomposition=4096, Selection=24064, Assessment=7168, Reformulation=4096)


class SessionPolicy(StrictModel):
    version: Literal[1] = 1
    session_id: str
    mode: Literal["hosted", "offline_fake_application"]
    provider: Literal["openai"] = "openai"
    model: Literal["gpt-6.1-sol"] = "gpt-6.1-sol"
    reasoning_effort: Literal["low"] = "low"
    max_runs: int = Field(ge=1, le=20)
    max_requests: int = Field(ge=1, le=520)
    max_run_requests: int = Field(default=26, ge=1, le=26)
    max_micro_usd: int = Field(ge=1, le=5000000)
    max_run_micro_usd: int = Field(ge=1, le=5000000)
    max_tokens: int = Field(ge=1, le=1350000)
    max_run_tokens: int = Field(ge=1, le=1350000)
    max_output_tokens: Literal[1024] = 1024
    http_seconds: Literal[45] = 45
    worker_seconds: Literal[300] = 300
    http_retries: Literal[0] = 0
    concurrency: Literal[1] = 1
    max_reformulations: Literal[1] = 1
    # Reserve at the highest published short-context input/cache-write rate.
    reserve_input_rate: Literal[5] = 5
    output_rate: Literal[10] = 10
    standard_input_rate: Literal[2] = 2
    pricing_checked_on: Literal["2026-12-03"] = "2026-12-03"
    pacing: Literal["rolling_65_second_admission"] = "rolling_65_second_admission"
    allowed_claim_hashes: list[str] | None = None
    dataset_sha256: str | None = None
    batch_manifest_sha256: str | None = None
    bindings: dict[str, str]
    source_sha256: str

    @model_validator(mode="after")
    def bounds(self):
        UUID(self.session_id)
        if not self.bindings or any(
            Path(n).is_absolute() or ".." in Path(n).parts for n in self.bindings
        ):
            raise ValueError("Relative code bindings required")
        if self.max_run_micro_usd > self.max_micro_usd or self.max_run_tokens > self.max_tokens:
            raise ValueError("Run allowance exceeds session")
        if self.max_run_requests > self.max_requests:
            raise ValueError("Run requests exceed session")
        return self


class BenchmarkSessionPolicy(SessionPolicy):
    """Explicit new evaluation cohort; never reinterpret historical v1 manifests."""

    version: Literal[2] = 2
    benchmark_cohort_id: str
    case_failure_policy: Literal["continue_contained_decomposition_only_v1"]
    pricing_checked_on: Literal["2026-12-05"] = "2026-12-05"

    @model_validator(mode="after")
    def benchmark_bounds(self):
        UUID(self.benchmark_cohort_id)
        if not self.dataset_sha256 or not self.batch_manifest_sha256:
            raise ValueError("Version 2 requires a benchmark dataset and batch")
        return self


class CapacitySessionPolicy(BenchmarkSessionPolicy):
    version: Literal[3] = 3
    case_failure_policy: Literal["continue_accounted_case_failures_v1"]
    input_allocation_ceiling: Literal[57952] = 57952


class CaseAdmissionDenied(BudgetDenied):
    """An exhausted case allowance with no new provider reservation."""


def input_cap(policy, operation):
    return (
        policy.input_allocation_ceiling
        if isinstance(policy, CapacitySessionPolicy)
        else INPUT_CAPS[operation]
    )


def parse_policy(value):
    cls = {2: BenchmarkSessionPolicy, 3: CapacitySessionPolicy}.get(
        value.get("version"), SessionPolicy
    )
    return cls.model_validate(value)


# A narrow allowlist: only decomposition output validation, never provider,
# accounting, credential, timeout, context, citation or budget failures.
CONTAINED_DECOMPOSITION_FAILURES = frozenset(
    {
        "structured_output_invalid_json",
        "structured_schema_invalid",
        "structured_pydantic_invalid",
        "decomposition_boundaries_invalid",
        "decomposition_text_mismatch",
        "decomposition_spans_overlap_or_unordered",
        "decomposition_passage_ambiguous",
        "decomposition_coverage_invalid",
    }
)


CASE_FAILURES = CONTAINED_DECOMPOSITION_FAILURES | {
    "case_admission_denied",
    "ambiguous_decomposition",
    "invalid_selection",
    "invalid_reformulation",
    "invalid_assessment_citations",
    "inconsistent_assessment",
    "tool_budget",
    "step_budget",
    "model_output_budget",
    "model_input_budget",
    "model_token_budget",
    "model_call_budget",
}


def contained_decomposition(policy, operation, diagnostic, usage):
    return (
        isinstance(policy, BenchmarkSessionPolicy)
        and (operation == "Decomposition" or isinstance(policy, CapacitySessionPolicy))
        and diagnostic.failure_category in CONTAINED_DECOMPOSITION_FAILURES
        and diagnostic.provider_completion_status == "completed"
        and usage is not None
    )


class OwnerApproval(StrictModel):
    manifest_sha256: str
    approved_at: float = Field(ge=0, allow_inf_nan=False)
    expires_at: float = Field(ge=0, allow_inf_nan=False)
    owner_authorized: Literal[True]
    credit_is_confirmed_minimum_not_exact_balance: Literal[True]
    available_credit_usd: float = Field(gt=0, le=100, allow_inf_nan=False)
    available_tokens_today: int = Field(gt=0, le=1350000)
    available_requests_today: int = Field(gt=0, le=100000)
    tpm: int = Field(gt=0, le=1000000)
    rpm: int = Field(gt=0, le=5000)
    tpd: int = Field(gt=0, le=1350000)
    split_limits_status: Literal["owner_confirmed_not_shown", "confirmed"]
    input_tpm: int | None = Field(default=None, gt=0)
    output_tpm: int | None = Field(default=None, gt=0)
    model_access_confirmed: Literal[True]
    published_pricing_confirmed: Literal[True]
    no_other_intentional_account_requests: Literal[True]


class ProjectLock:
    """One project worker across processes; OS releases locks after interruption."""

    def __init__(self, root):
        path = Path(root) / "artifacts/openai-sessions/active.lock"
        path.parent.mkdir(parents=True, exist_ok=True)
        self.handle = path.open("a+b")
        if path.stat().st_size == 0:
            self.handle.write(b"0")
            self.handle.flush()
        self.handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(self.handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(self.handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.handle.close()
            raise BudgetDenied("Project already has an active hosted workflow") from None

    def close(self):
        if not self.handle.closed:
            if os.name == "nt":
                import msvcrt

                self.handle.seek(0)
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(self.handle.fileno(), fcntl.LOCK_UN)
            self.handle.close()


def make_policy(root, **limits):
    root = Path(root)
    from app.ingestion.snapshot import load_snapshot

    files = sorted((root / "backend/app").rglob("*.py"))
    cls = BenchmarkSessionPolicy if "benchmark_cohort_id" in limits else SessionPolicy
    if limits.get("case_failure_policy") == "continue_accounted_case_failures_v1":
        cls = CapacitySessionPolicy
    return cls(
        session_id=str(uuid4()),
        bindings={
            str(p.relative_to(root)).replace("\\", "/"): digest(p.read_text(encoding="utf-8"))
            for p in files
        },
        source_sha256=load_snapshot(root / "data")["manifest"]["raw_sha256"],
        **limits,
    )


def prepare(root, policy):
    policy = parse_policy(policy.model_dump())
    directory = Path(root) / "artifacts/openai-sessions" / policy.session_id
    _write_exclusive(directory / "manifest.json", policy.model_dump(mode="json"))
    _write_exclusive(
        directory / "authorization-required.json",
        dict(manifest_sha256=digest(policy.model_dump(mode="json")), permission_to_dispatch=False),
    )
    return directory


class SessionStore:
    def __init__(self, root, session_id):
        self.root = Path(root)
        self.session_id = str(UUID(str(session_id)))
        self.directory = self.root / "artifacts/openai-sessions" / self.session_id
        self.policy = parse_policy(read_record(self.directory / "manifest.json"))
        if self.policy.session_id != self.session_id:
            raise BudgetDenied("Session identity mismatch")
        self.manifest_digest = digest(self.policy.model_dump(mode="json"))

    def verify(self, *, now=None):
        now = time.time() if now is None else now
        if self.policy != parse_policy(read_record(self.directory / "manifest.json")):
            raise BudgetDenied("Changed session policy")
        for name, expected in self.policy.bindings.items():
            path = self.root / name
            if not path.is_file() and name.startswith("backend/"):
                # Production image copies backend/app to /app/app.
                path = self.root / name.removeprefix("backend/")
            if digest(path.read_text(encoding="utf-8")) != expected:
                raise BudgetDenied("Changed session code binding")
        from app.ingestion.snapshot import load_snapshot

        if load_snapshot(self.root / "data")["manifest"]["raw_sha256"] != self.policy.source_sha256:
            raise BudgetDenied("Changed session source")
        approval = OwnerApproval.model_validate(read_record(self.directory / "owner-approval.json"))
        if (
            approval.manifest_sha256 != self.manifest_digest
            or not approval.approved_at <= now <= approval.expires_at <= approval.approved_at + 7200
            or int(approval.available_credit_usd * 1000000) < self.policy.max_micro_usd
            or self.policy.max_tokens
            > int(min(approval.available_tokens_today, approval.tpd) * 0.9)
            or self.policy.max_requests > int(approval.available_requests_today * 0.9)
            or (
                approval.split_limits_status == "confirmed"
                and (approval.input_tpm is None or approval.output_tpm is None)
            )
        ):
            raise BudgetDenied("Fresh owner credit/quota/model/pricing authorization required")
        if (self.directory / "stopped.json").exists():
            raise BudgetDenied("Session stopped; no automatic recovery or replacement")
        return approval

    def run_directory(self, run_id):
        return self.directory / "runs" / str(UUID(str(run_id)))

    def admit(self, run_id, claim):
        self.verify()
        if (
            self.policy.allowed_claim_hashes is not None
            and digest(claim) not in self.policy.allowed_claim_hashes
        ):
            raise BudgetDenied("Claim is outside the approved session")
        runs = list((self.directory / "runs").glob("*/admitted.json"))
        if (
            any(not p.with_name("finished.json").exists() for p in runs)
            or self.accounting()["unknown_usage_requests"]
        ):
            raise BudgetDenied("Previous execution unfinished; no resumption or redispatch")
        if len(runs) >= self.policy.max_runs:
            raise BudgetDenied("Session run allowance exhausted")
        _write_exclusive(
            self.run_directory(run_id) / "admitted.json",
            dict(
                manifest_sha256=self.manifest_digest,
                claim_sha256=digest(claim),
                admitted_at=time.time(),
            ),
        )

    def entries(self):
        from app.core.openai_offline import OpenAICall, validated_usage

        rows = []
        paths = sorted(self.directory.glob("requests/*-reservation.json"))
        if len(paths) > self.policy.max_requests:
            raise BudgetDenied("Journal exceeds authorized requests")
        if len(list(self.directory.glob("requests/*-outcome.json"))) > len(paths):
            raise BudgetDenied("Orphaned journal outcome")
        for number, path in enumerate(paths, 1):
            if path.name != f"{number:04d}-reservation.json":
                raise BudgetDenied("Noncontiguous request journal")
            row = read_record(path)
            if (
                row.get("manifest_sha256") != self.manifest_digest
                or row.get("operation") not in INPUT_CAPS
                or type(row.get("input_bound")) is not int
                or not 0 < row["input_bound"] <= input_cap(self.policy, row["operation"])
                or row.get("reserved_micro_usd") != row["input_bound"] * 5 + 10240
            ):
                raise BudgetDenied("Invalid request reservation")
            admission = read_record(self.run_directory(row["run_id"]) / "admitted.json")
            if admission.get("manifest_sha256") != self.manifest_digest:
                raise BudgetDenied("Invalid run binding")
            outcome = path.with_name(path.name.replace("-reservation", "-outcome"))
            row["outcome"] = read_record(outcome) if outcome.exists() else None
            if row["outcome"] is not None:
                call = OpenAICall.model_validate(row["outcome"])
                if (
                    call.operation != row["operation"]
                    or call.input_bound != row["input_bound"]
                    or call.reserved_micro_usd != row["reserved_micro_usd"]
                ):
                    raise BudgetDenied("Outcome/reservation mismatch")
                if call.usage is not None:
                    validated_usage(
                        {
                            "usage": call.usage.model_dump(
                                exclude={"reasoning_tokens", "cached_input_tokens"}
                            )
                        },
                        row["input_bound"],
                    )
                    if (
                        call.accounted_micro_usd
                        != call.usage.input_tokens * 5 + call.usage.output_tokens * 10
                    ):
                        raise BudgetDenied("Invalid accounted cost")
            rows.append(row)
        return rows

    def accounting(self, run_id=None):
        rows = self.entries()
        if run_id is not None:
            rows = [r for r in rows if r["run_id"] == str(run_id)]
        actual = standard = outstanding = tokens = 0
        unknown = 0
        for row in rows:
            usage = (row["outcome"] or {}).get("usage")
            if usage is None:
                outstanding += row["reserved_micro_usd"]
                tokens += row["input_bound"] + 1024
                unknown += 1
            else:
                actual += usage["input_tokens"] * 5 + usage["output_tokens"] * 10
                standard += usage["input_tokens"] * 2 + usage["output_tokens"] * 10
                tokens += usage["total_tokens"]
        return dict(
            slots_consumed=len(rows),
            conservative_usage_micro_usd=actual,
            standard_estimated_micro_usd=standard,
            outstanding_micro_usd=outstanding,
            committed_micro_usd=actual + outstanding,
            tokens_used_or_reserved=tokens,
            unknown_usage_requests=unknown,
        )

    def reserve(self, run_id, operation, body_digest, bound, *, now=None, measurement=None):
        now = time.time() if now is None else now
        approval = self.verify(now=now)
        worker = read_record(self.run_directory(run_id) / "worker-claimed.json")
        if worker.get("manifest_sha256") != self.manifest_digest:
            raise BudgetDenied("Durable worker admission required")
        if operation not in INPUT_CAPS or type(bound) is not int or bound <= 0:
            raise BudgetDenied("Invalid request allocation")
        session, run = self.accounting(), self.accounting(run_id)
        if session["unknown_usage_requests"]:
            raise BudgetDenied("Prior request usage is unknown")
        charge, tokens = bound * 5 + 1024 * 10, bound + 1024
        for state, dollars, token_cap, count_cap in (
            (session, self.policy.max_micro_usd, self.policy.max_tokens, self.policy.max_requests),
            (
                run,
                self.policy.max_run_micro_usd,
                self.policy.max_run_tokens,
                self.policy.max_run_requests,
            ),
        ):
            if (
                state["slots_consumed"] >= count_cap
                or state["committed_micro_usd"] + charge > dollars
                or state["tokens_used_or_reserved"] + tokens > token_cap
            ):
                if state is run and isinstance(self.policy, CapacitySessionPolicy):
                    raise CaseAdmissionDenied("Case financial/request/token allowance exhausted")
                raise BudgetDenied("Financial/request/token allowance exhausted")
        if bound > input_cap(self.policy, operation):
            if isinstance(self.policy, CapacitySessionPolicy):
                raise CaseAdmissionDenied("Required context exceeds case capacity")
            raise BudgetDenied("Required context exceeds stage ceiling")
        # Hold the full reservation through response completion plus 65 seconds.
        recent = [
            r
            for r in self.entries()
            if now - (r["reserved_at"] + (r["outcome"] or {}).get("latency_ms", 0) / 1000) < 65
        ]
        header_records = sorted(self.directory.glob("requests/*-rate-limits.json"))
        if header_records:
            headers = read_record(header_records[-1])
            if (
                headers.get("remaining-requests", 1) < 1
                or headers.get("remaining-tokens", tokens) < tokens
                or headers.get("limit-requests", approval.rpm) < len(recent) + 1
                or headers.get("limit-tokens", approval.tpm)
                < sum(r["input_bound"] + 1024 for r in recent) + tokens
            ):
                raise BudgetDenied("Provider-reported rate allowance insufficient")
        if (
            len(recent) + 1 > max(1, int(approval.rpm * 0.9))
            or sum(r["input_bound"] + 1024 for r in recent) + tokens > int(approval.tpm * 0.9)
            or (
                approval.input_tpm is not None
                and sum(r["input_bound"] for r in recent) + bound > int(approval.input_tpm * 0.9)
            )
            or (
                approval.output_tpm is not None
                and (len(recent) + 1) * 1024 > int(approval.output_tpm * 0.9)
            )
        ):
            raise BudgetDenied("Rolling rate allowance insufficient; no dispatch")
        number = session["slots_consumed"] + 1
        row = dict(
            run_id=str(run_id),
            operation=operation,
            input_bound=bound,
            reserved_micro_usd=charge,
            payload_sha256=body_digest,
            reserved_at=now,
            manifest_sha256=self.manifest_digest,
        )
        if measurement is not None:
            row["measurement"] = measurement
        _write_exclusive(self.directory / f"requests/{number:04d}-reservation.json", row)
        return number, charge

    def outcome(self, number, record):
        _write_exclusive(self.directory / f"requests/{number:04d}-outcome.json", record)

    def stop(self, category):
        if not (self.directory / "stopped.json").exists():
            _write_exclusive(self.directory / "stopped.json", dict(category=category))


@contextmanager
def project_lock(root):
    lock = ProjectLock(root)
    try:
        yield lock
    finally:
        lock.close()

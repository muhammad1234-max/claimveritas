"""Offline arithmetic/prompt capture only. No allocation, grant or hosted call."""

import math

from app.evaluation.benchmark import digest

TARGETS = dict(
    verdict_accuracy_percent=70,
    retrieval_case_hit_at_5_percent=75,
    insufficient_recall_percent=80,
    quote_integrity_percent=100,
    tool_success_percent=90,
)
# Reading-risk estimates, not inferred decomposition outputs or human annotations.
READING_RISKS = {
    "CV-02": (2, "Continuous/iterative/lifecycle qualifications may be split; review granularity."),
    "CV-03": (3, "Training, validation and testing are separately checkable dataset requirements."),
    "CV-05": (3, "Accuracy, robustness and cybersecurity are separately checkable dimensions."),
    "CV-10": (2, "One-time process and ending before deployment are separate assertions."),
}


def envelope(atoms, reformulations=0):
    if type(atoms) is not int or not 1 <= atoms <= 5:
        raise ValueError("Plan 1-5 atoms, without implying model decomposition")
    if type(reformulations) is not int or reformulations not in (0, 1):
        raise ValueError("At most one query reformulation per atom")
    inputs = 2048 + atoms * ((24064 + 7168) * (1 + reformulations) + 2048 * reformulations)
    requests = 1 + atoms * (2 + 3 * reformulations)
    outputs = requests * 1024
    return dict(
        planning_atoms=atoms,
        max_reformulations_per_atom=reformulations,
        requests=requests,
        input_allocation_units=inputs,
        completion_cap_tokens=outputs,
        conservative_micro_usd=inputs * 5 + outputs * 10,
        standard_uncached_micro_usd=inputs * 2 + outputs * 10,
        proposed_worker_seconds=requests * 45 + (requests - 1) * 65 + 95,
    )


def reformulation_wire(claim):
    """Measure the normal G5 reformulation prompt, with an in-memory response only."""
    import json

    from app.core.openai_preparation import request_body
    from app.workflow.nodes import Nodes
    from app.workflow.schemas import AtomicClaim, Limits, Reformulation, State

    class Recorder:
        body = None

        def complete(self, *, prompt, response_schema):
            self.body = request_body(
                prompt, response_schema, "gpt-6.1-sol", 1024, reasoning_effort="low"
            )
            self.body.update(service_tier="default", stream=False)
            return Reformulation(query="Synthetic alternative query for wire measurement only")

    recorder = Recorder()
    state = State(
        input_text=claim,
        phase="reformulate",
        claims=[AtomicClaim(text=claim, start=0, end=len(claim))],
        queries=[claim],
    )
    Nodes(recorder, None, Limits()).reformulate(state)
    size = len(json.dumps(recorder.body, ensure_ascii=False, separators=(",", ":")).encode())
    if size + 512 > 2048:
        raise ValueError("Normal reformulation context does not fit proposed planning ceiling")
    return dict(wire_bytes=size, input_byte_framing_bound=size + 512, input_ceiling=2048)


def plan(dataset):
    cases = []
    for c in dataset["cases"]:
        atoms, reason = READING_RISKS.get(
            c["id"], (1, "Single-assertion reading estimate; actual decomposition unmeasured.")
        )
        cases.append(
            dict(
                id=c["id"],
                bucket=c["bucket"],
                claim_sha256=digest(c["claim"]),
                human_gold_ready=c.get("annotation_status") == "human_adjudicated_v2",
                validated_references_ready=c.get("annotation_status")
                in {
                    "human_adjudicated_v2",
                    "ai_assisted_human_validated_not_independent_human_gold",
                    "ai_annotated_exploratory_not_human_validated",
                },
                reference_provenance=c.get("annotation_status"),
                reading_estimate=envelope(atoms),
                mvp_reading_estimate=envelope(atoms, 1),
                reformulation_measurement=reformulation_wire(c["claim"]),
                hard_five_atom_envelope=envelope(5),
                hard_five_atom_mvp_envelope=envelope(5, 1),
                decomposition_risk=reason,
                multi_hop_qualification="human_necessity_review_required"
                if c["bucket"] == "multi_hop"
                else "not_in_multihop_selection_bucket",
                compatible_with_three_request_profile=atoms == 1,
            )
        )
    mvp_units = sum(
        c["mvp_reading_estimate"]["input_allocation_units"]
        + c["mvp_reading_estimate"]["completion_cap_tokens"]
        for c in cases
    )
    result = dict(
        mode="offline_planning_not_authorization",
        current_execution_policy=dict(
            runner="scripts/benchmark_run.py; normal API and G5 workflow",
            worker_seconds=300,
            http_seconds=45,
            max_requests_per_run=26,
            fixed_response_spacing_seconds=0,
            rolling_rate_window_seconds=65,
            input_ceiling_units=dict(
                Decomposition=4096, Selection=24064, Assessment=7168, Reformulation=4096
            ),
            per_request_dynamic_reservation=True,
            settle_to_known_conservative_usage=True,
            proposed_smoke_micro_usd=200000,
            proposed_first_batch_micro_usd=1000000,
            proposed_overall_micro_usd=3200000,
            available_balance="fresh_owner_confirmation_required",
        ),
        legacy_envelopes=(
            "historical theoretical diagnostic comparisons; "
            "not required upfront reservations or current worker deadlines"
        ),
        permission_to_dispatch=False,
        dataset_sha256=digest(dataset),
        source_sha256=dataset["source_sha256"],
        document_id=dataset["document_id"],
        targets=TARGETS,
        provider="openai",
        model="gpt-6.1-sol",
        reasoning_effort="low",
        max_completion_tokens_per_call=1024,
        pricing=dict(
            checked_on="2026-12-02",
            source="https://developers.openai.com/api/docs/pricing",
            standard_input_usd_per_million=2,
            standard_output_usd_per_million=10,
            conservative_input_usd_per_million=5,
            conservative_output_usd_per_million=10,
        ),
        http_seconds=45,
        response_end_spacing_seconds=65,
        concurrency=1,
        http_retries=0,
        proposed_query_reformulations=1,
        no_reform_scenario="diagnostic_comparison_only_not_the_silent_final_MVP_policy",
        configured_limits=dict(tpm=1000000, rpm=5000, tpd=1350000),
        remaining_credit_and_daily_headroom="fresh_owner_confirmation_required",
        separate_limits_and_rpd="not_shown_not_unlimited",
        cases=cases,
        estimated_reading_envelope=dict(
            requests=sum(c["reading_estimate"]["requests"] for c in cases),
            conservative_micro_usd=sum(
                c["reading_estimate"]["conservative_micro_usd"] for c in cases
            ),
            standard_uncached_micro_usd=sum(
                c["reading_estimate"]["standard_uncached_micro_usd"] for c in cases
            ),
        ),
        mvp_reading_envelope=dict(
            requests=sum(c["mvp_reading_estimate"]["requests"] for c in cases),
            conservative_micro_usd=sum(
                c["mvp_reading_estimate"]["conservative_micro_usd"] for c in cases
            ),
            standard_uncached_micro_usd=sum(
                c["mvp_reading_estimate"]["standard_uncached_micro_usd"] for c in cases
            ),
            input_allocation_units=sum(
                c["mvp_reading_estimate"]["input_allocation_units"] for c in cases
            ),
            completion_cap_tokens=sum(
                c["mvp_reading_estimate"]["completion_cap_tokens"] for c in cases
            ),
            conservative_planning_units=mvp_units,
            minimum_planning_days_at_90_percent_configured_tpd=math.ceil(
                mvp_units / (1350000 * 0.9)
            ),
        ),
        universal_five_atom_envelope=dict(
            requests=20 * envelope(5)["requests"],
            conservative_micro_usd=20 * envelope(5)["conservative_micro_usd"],
            standard_uncached_micro_usd=20 * envelope(5)["standard_uncached_micro_usd"],
        ),
        proposed_first_batch=["CV-01", "CV-08", "CV-16"],
        first_batch_conservative_micro_usd=3 * envelope(1)["conservative_micro_usd"],
        first_batch_mvp_conservative_micro_usd=3 * envelope(1, 1)["conservative_micro_usd"],
        first_batch_mvp_max_requests=3 * envelope(1, 1)["requests"],
        first_batch_mvp_planning_units=3
        * (envelope(1, 1)["input_allocation_units"] + envelope(1, 1)["completion_cap_tokens"]),
        blockers=[
            "complete_approved_protocol_reviews_and_actual_human_source_validation",
            "qualify_five_genuine_multihop_cases_without_silent_rewriting",
            "general_benchmark_case_runner_implemented_offline_but_live_authorization_pending",
            "multi_atomic_request_and_worker_budgets_need_separate_review",
            "fresh_credit_quota_and_exact_single_use_owner_authorization",
        ],
    )
    if dataset.get("annotation_protocol") == "dual-model-ai-exploratory-v1":
        from pathlib import Path

        from app.evaluation.annotations import validate_frozen
        from app.ingestion.snapshot import load_snapshot

        validate_frozen(dataset, load_snapshot(Path(__file__).resolve().parents[3] / "data"))
        result["reference_provenance"] = dataset["reference_provenance"]
        result["human_validated"] = False
        result["current_execution_policy"].update(
            proposed_smoke_micro_usd=0, proposed_overall_micro_usd=3000000
        )
        for key in list(result):
            if key.startswith("first_batch_"):
                result.pop(key)
        result["proposed_first_batch"] = ["CV-01", "CV-07", "CV-14", "CV-16"]
        result["first_batch_limits"] = dict(
            requests=104, micro_usd=1000000, token_allocation=200000
        )
        result["blockers"] = ["fresh_credit_quota_and_digest_bound_execution_authorization"]
        for row in result["cases"]:
            if row["bucket"] == "multi_hop":
                row["multi_hop_qualification"] = "source_grounded_ai_qualified_not_human_validated"
    return result

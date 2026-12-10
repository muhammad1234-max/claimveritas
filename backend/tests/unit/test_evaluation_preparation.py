"""Known synthetic outcomes and human-protocol gates; zero hosted requests."""

from copy import deepcopy

import pytest

from app.evaluation.annotations import (
    disagreements,
    freeze_reviewed,
    template,
    validate_frozen,
)
from app.evaluation.benchmark import digest
from app.evaluation.metrics import summarize, tool_outcomes
from app.evaluation.planning import envelope, plan
from app.evaluation.records import model_input, normalize, reference_ids
from app.ingestion.storage import source_records
from tests.evaluation_support import candidates, prediction, snapshot, synthetic_forms


@pytest.fixture(scope="module")
def source():
    return snapshot()


def test_blank_independent_forms_do_not_expose_proposed_labels():
    d = candidates()
    f = template(d, "reviewer_a")
    assert f["annotator"] is None and f["human_authored"] is None
    assert all(r["verdict"] is None and not r["source_evidence"] for r in f["cases"])
    assert all("bucket" not in r and "proposed_verdict" not in r for r in f["cases"])
    assert model_input(dict(d["cases"][0], gold_verdict="SECRET-GOLD")) == {
        "text": d["cases"][0]["claim"]
    }


def test_synthetic_freeze_preserves_original_and_revalidates(source):
    d = candidates()
    before = digest(d)
    forms = synthetic_forms(d, source)
    frozen = freeze_reviewed(d, *forms, source)
    assert digest(d) == before and frozen["candidate_dataset"] == d
    assert validate_frozen(frozen, source) == frozen
    assert [c["id"] for c in frozen["cases"]] == [c["id"] for c in d["cases"]]
    assert all(c["gold_evidence_groups"] for c in frozen["cases"][:15])


@pytest.mark.parametrize(
    "fault",
    [
        "blank",
        "identity",
        "machine",
        "independence",
        "time",
        "span",
        "path",
        "multihop",
        "bucket",
        "adjudication",
        "version",
    ],
)
def test_incomplete_or_invalid_human_freeze_is_blocked(source, fault):
    d = candidates()
    forms = synthetic_forms(d, source)
    if fault == "blank":
        forms[0] = template(d, "reviewer_a")
    elif fault == "identity":
        forms[1]["annotator"] = forms[0]["annotator"].upper()
    elif fault == "machine":
        forms[0]["no_model_generated_gold"] = False
    elif fault == "independence":
        forms[1]["completed_independently"] = False
    elif fault == "time":
        forms[2]["completed_at"] = "2026-01-01T00:00:00Z"
    elif fault == "span":
        forms[0]["cases"][0]["source_evidence"][0]["end"] = 999999
    elif fault == "path":
        forms[2]["cases"][10]["reference_ids"] = ["unreviewed-edge"]
    elif fault == "multihop":
        for f in forms:
            r = f["cases"][10]
            r.update(requires_cross_reference=False, genuine_multi_hop=False, reference_ids=[])
    elif fault == "bucket":
        for f in forms:
            r = f["cases"][0]
            r["verdict"] = "INSUFFICIENT_EVIDENCE"
            r["evidence_groups"] = []
    elif fault == "adjudication":
        forms[2]["cases"][0]["adjudication_note"] = ""
    else:
        forms[0]["dataset_sha256"] = "wrong"
    with pytest.raises(ValueError):
        freeze_reviewed(d, *forms, source)


def test_disagreement_requires_explicit_resolution(source):
    d = candidates()
    forms = synthetic_forms(d, source)
    forms[1]["cases"][0]["logical_form"] = "conjunction"
    assert "logical_form" in disagreements(*forms[:2])["CV-01"]
    with pytest.raises(ValueError):
        freeze_reviewed(d, *forms, source)
    forms[2]["cases"][0]["adjudication_action"] = "resolve_disagreement"
    assert freeze_reviewed(d, *forms, source)["status"] == "frozen"


def test_mutated_gold_or_legacy_frozen_cannot_score(source):
    d = candidates()
    f = freeze_reviewed(d, *synthetic_forms(d, source), source)
    f["cases"][0]["gold_verdict"] = "NEEDS_REVIEW"
    with pytest.raises(ValueError):
        validate_frozen(f, source)
    with pytest.raises(ValueError):
        validate_frozen(dict(d, status="frozen"), source)


def test_known_twenty_case_metrics_and_failure_denominators():
    cases = []
    rows = []
    for i in range(1, 21):
        gold = (
            "SUPPORTED"
            if i <= 6 or 11 <= i <= 15
            else "CONTRADICTED"
            if i <= 10
            else "INSUFFICIENT_EVIDENCE"
        )
        bucket = (
            "supported"
            if i <= 6
            else "contradicted"
            if i <= 10
            else "multi_hop"
            if i <= 15
            else "insufficient"
        )
        cases.append(
            dict(
                id=str(i),
                bucket=bucket,
                gold_verdict=gold,
                gold_sections=[str(i)] if i <= 15 else [],
            )
        )
        if i == 20:
            continue
        row = dict(
            id=str(i),
            status="failed" if i == 7 else "completed",
            verdict=gold,
            initial_top5=[] if i in (1, 7) else [str(i)],
            quote_checks=[True],
            tool_checks=[True, False],
            latency_seconds=i,
            needs_review=i in (7, 16),
            provider_failure=i == 7,
        )
        if i == 1:
            row["verdict"] = "CONTRADICTED"
        if i == 16:
            row["verdict"] = "NEEDS_REVIEW"
        rows.append(row)
    m = summarize(cases, rows, labelled=True)
    assert m["accuracy"] == dict(count=16, total=20, percent=80)
    assert m["retrieval_at_5"]["count"] == 13 and m["retrieval_at_5"]["total"] == 15
    assert m["insufficient_recall"]["count"] == 3 and m["insufficient_recall"]["total"] == 5
    assert m["confusion_matrix"]["CONTRADICTED"]["FAILED"] == 1
    assert m["confusion_matrix"]["INSUFFICIENT_EVIDENCE"]["FAILED"] == 1
    assert m["per_category"]["supported"]["accuracy"]["count"] == 5
    assert m["provider_failures"] == 1 and m["needs_review_predictions"]["count"] == 1
    assert m["review_rate"]["count"] == 2 and m["abstention_rate"]["count"] == 4
    assert m["quote_measurement_cases"] == 19 and m["quote_integrity"]["percent"] == 100
    assert m["tool_success"]["percent"] == 50 and m["latency"]["p95"] == 19
    assert m["accuracy_wilson_95"]["low_percent"] < 80 < m["accuracy_wilson_95"]["high_percent"]


def test_identifier_recall_is_not_case_hit_rate():
    cases = [
        dict(id="a", gold_verdict="SUPPORTED", gold_sections=["x", "y"]),
        dict(id="b", gold_verdict="SUPPORTED", gold_sections=["z"]),
    ]
    rows = [dict(id="a", status="completed", verdict="SUPPORTED", initial_top5=["x"])]
    m = summarize(cases, rows, labelled=True)
    assert m["retrieval_at_5"]["percent"] == 50
    assert m["retrieval_recall_at_5"]["macro_percent"] == 25
    assert m["retrieval_recall_at_5"]["micro"]["percent"] == pytest.approx(100 / 3)


def test_traversal_alone_is_not_multihop_evidence_success():
    c = dict(
        id="a",
        gold_verdict="SUPPORTED",
        gold_sections=["s", "t"],
        requires_cross_reference=True,
        gold_evidence_groups=[
            dict(section_ids=["s"], relation="context"),
            dict(section_ids=["t"], relation="supports"),
        ],
        required_reference_ids=["r"],
    )
    row = dict(id="a", status="completed", verdict="SUPPORTED", traversed_reference_ids=["r"])
    assert summarize([c], [row], labelled=True)["multi_hop_evidence_success"]["count"] == 0
    row["evidence"] = [
        dict(section_id="s", relation="context", verified=True, assessed=True, reference_ids=[]),
        dict(
            section_id="t", relation="supports", verified=True, assessed=True, reference_ids=["r"]
        ),
    ]
    assert summarize([c], [row], labelled=True)["multi_hop_evidence_success"]["count"] == 1


def test_partial_usage_cost_and_post_return_tool_failure():
    rows = [
        dict(
            id="a",
            status="failed",
            known_provider_usage=dict(input_tokens=100, output_tokens=20, reasoning_tokens=10),
        )
    ]
    m = summarize([dict(id="a")], rows, input_usd_per_million=2, output_usd_per_million=10)
    assert m["estimated_cost_usd"] is None and m["usage_unknown_cases"] == 1
    assert m["known_usage_cost_component_usd"] == pytest.approx(0.0004)
    assert m["known_token_totals"]["total_tokens"] == 120
    assert tool_outcomes(
        [
            dict(operation="serialize_quote", status="started"),
            dict(operation="serialize_quote", status="ok"),
            dict(operation="finalize", status="error", code="stale_citation"),
        ]
    ) == [False]


@pytest.mark.parametrize(
    "usage",
    [
        dict(input_tokens=-1, output_tokens=0),
        dict(input_tokens=True, output_tokens=0),
        dict(input_tokens=1, output_tokens=1, total_tokens=3),
        dict(input_tokens=1, output_tokens=1, reasoning_tokens=2),
    ],
)
def test_bad_usage_is_not_costed(usage):
    with pytest.raises(ValueError):
        summarize([dict(id="a")], [dict(id="a", status="failed", provider_usage=usage)])


def test_normalize_saved_predictions_keeps_usage_and_no_reference_leak(source):
    p = prediction(source)
    case = dict(id="synthetic", claim=p["input_text"], logical_form="single")
    r = normalize(case, p, source, lambda e: True)
    assert r["status"] == "completed" and r["provider_usage"]["input_tokens"] == 300
    assert (
        r["provider_usage"]["output_tokens"] == 60 and r["provider_usage"]["reasoning_tokens"] == 15
    )
    assert r["quote_checks"] == [True] and "quote" not in str(r["evidence"])


@pytest.mark.parametrize(
    "fault", ["quote", "provenance", "unknown_usage", "provider", "budget", "incomplete", "offset"]
)
def test_normalizer_failure_accounting(source, fault):
    p = prediction(source)
    a = p["atomic_results"][0]
    m = a["workflow_metadata"]

    def verify(e):
        return fault != "provenance"

    if fault == "quote":
        a["evidence"][0]["quote"] = "REJECTED-PRIVATE-TEXT"
    elif fault == "unknown_usage":
        m["provider_audit"]["calls"][1]["usage"] = None
    elif fault == "provider":
        m["provider_audit"]["calls"][1].update(status="failed", http_status=429)
    elif fault == "budget":
        m["errors"] = ["model_input_budget"]
    elif fault == "incomplete":
        p["status"] = "running"
    elif fault == "offset":
        m["claim"]["end"] -= 1
    r = normalize(dict(id="x", claim=p["input_text"]), p, source, verify)
    assert r["status"] == "failed"
    assert "REJECTED-PRIVATE-TEXT" not in str(r)
    if fault == "budget":
        assert r["budget_stop"]
    if fault in {"provider", "unknown_usage"}:
        assert r["provider_failure"]
    if fault == "unknown_usage":
        assert r["provider_usage"] is None and r["known_provider_usage"]["input_tokens"] == 200


def test_multi_atomic_audit_is_not_counted_twice(source):
    claim = "First requirement. Second requirement."
    p = prediction(source, claim)
    a = p["atomic_results"][0]
    b = deepcopy(a)
    cut = claim.index("Second")
    a["workflow_metadata"]["claim"].update(text=claim[:cut].rstrip(), end=len(claim[:cut].rstrip()))
    b["workflow_metadata"]["claim"].update(text=claim[cut:], start=cut)
    p["atomic_results"].append(b)
    case = dict(id="x", claim=claim, logical_form="conjunction")
    r = normalize(case, p, source, lambda e: True)
    assert r["status"] == "completed" and r["provider_usage"]["input_tokens"] == 300
    assert not r["retrieval_measurement_available"]
    b["workflow_metadata"]["provider_audit"]["calls"][0]["usage"]["input_tokens"] += 1
    assert normalize(case, p, source, lambda e: True)["status"] == "failed"


def test_planning_is_not_an_authorization():
    p = plan(candidates())
    assert p["permission_to_dispatch"] is False
    assert p["estimated_reading_envelope"]["requests"] == 72
    assert p["estimated_reading_envelope"]["conservative_micro_usd"] == 5002240
    assert p["first_batch_conservative_micro_usd"] == 591360
    assert envelope(2)["requests"] == 5 and envelope(2)["proposed_worker_seconds"] == 580
    assert envelope(5)["conservative_micro_usd"] == 903680
    assert p["mvp_reading_envelope"]["requests"] == 150
    assert p["mvp_reading_envelope"]["conservative_micro_usd"] == 10127360
    assert p["mvp_reading_envelope"]["conservative_planning_units"] == 1871872
    assert p["mvp_reading_envelope"]["minimum_planning_days_at_90_percent_configured_tpd"] == 2
    assert p["first_batch_mvp_conservative_micro_usd"] == 1182720
    assert envelope(1, 1)["proposed_worker_seconds"] == 690


@pytest.mark.parametrize("fault", [None, "unreviewed", "endpoint", "seed", "changed_metadata"])
def test_reference_scoring_requires_exact_audited_path(source, fault):
    records = source_records(source)
    nodes = {s["id"]: s for s in records["sections"]}
    trusted = {r["id"]: r for r in records["section_references"] if r["verified"]}
    edge = deepcopy(next(iter(trusted.values())))
    seed = edge["from_section_id"]
    target = edge["to_section_id"]
    if fault == "unreviewed":
        edge = deepcopy(next(r for r in records["section_references"] if not r["verified"]))
        seed = edge["from_section_id"]
        target = edge["to_section_id"]
    path = [dict(edge, kind="reference", reference_id=edge["id"])]
    if fault == "endpoint":
        target = seed
    elif fault == "seed":
        seed = target
    elif fault == "changed_metadata":
        path[0]["review_metadata"] = {}
    if fault:
        with pytest.raises(ValueError):
            reference_ids(path, target, {seed}, nodes, trusted)
    else:
        assert reference_ids(path, target, {seed}, nodes, trusted) == [edge["id"]]


def test_wrong_source_probe_and_true_no_dispatch_accounting(source):
    p = prediction(source)
    case = dict(id="x", claim=p["input_text"])
    with pytest.raises(ValueError):
        normalize(
            case,
            p,
            source,
            lambda e: True,
            retrieval_probe=dict(query=p["input_text"], initial_top5=[]),
        )
    p["status"] = "failed"
    p["atomic_results"][0]["workflow_metadata"]["errors"] = ["model_input_budget"]
    p["atomic_results"][0]["workflow_metadata"]["provider_audit"]["calls"] = []
    r = normalize(case, p, source, lambda e: True, ledger=dict(slots_consumed=0))
    assert r["provider_usage"]["total_tokens"] == 0 and r["dispatch_count"] == 0
    assert r["budget_stop"] and r["status"] == "failed"


@pytest.mark.parametrize("invalid", [False, True])
def test_reformulation_strict_responses_contract_uses_fake_https_only(invalid):
    import json

    from app.core.openai_offline import FakeOpenAIHTTPS, validated_output
    from app.core.openai_preparation import request_body
    from app.workflow.schemas import Reformulation

    def respond(body):
        assert body["reasoning"] == {"effort": "low"} and body["text"]["format"]["strict"] is True
        value = {"query": "Synthetic alternate regulatory query"}
        if invalid:
            value["extra"] = "REJECTED-PRIVATE-CONTENT"
        return 200, dict(
            status="completed",
            model="gpt-6.1-sol",
            service_tier="default",
            output=[
                dict(
                    type="message",
                    role="assistant",
                    content=[dict(type="output_text", text=json.dumps(value))],
                )
            ],
        )

    fake = FakeOpenAIHTTPS(respond, timeout_limit=45)
    body = request_body(
        "Synthetic bounded reformulation task",
        Reformulation,
        "gpt-6.1-sol",
        1024,
        reasoning_effort="low",
    )
    status, data = fake(body, timeout=45, retries=0)
    if invalid:
        with pytest.raises(ValueError):
            validated_output(status, data, Reformulation)
    else:
        assert (
            validated_output(status, data, Reformulation).query
            == "Synthetic alternate regulatory query"
        )
    assert len(fake.wires) == 1


def test_rejected_metadata_is_not_exported_as_free_text(source):
    p = prediction(source)
    marker = "REJECTED-PRIVATE-METADATA"
    p["run_id"] = marker
    p["atomic_results"][0]["evidence"][0]["canonical_section_id"] = marker
    p["atomic_results"][0]["evidence"][0]["role"] = marker
    p["atomic_results"][0]["workflow_metadata"]["attempts"][0]["initial"][0]["section_id"] = marker
    r = normalize(dict(id="x", claim=p["input_text"]), p, source, lambda e: True)
    assert r["status"] == "failed" and marker not in str(r)


def test_post_return_tool_schema_error_does_not_charge_an_earlier_claim():
    context = dict(node="select_and_verify_spans", claim_index=0, retry_count=0)
    events = [
        dict(context, operation="verify_quote", status="started"),
        dict(context, operation="verify_quote", status="ok"),
        dict(
            context, operation="select_and_verify_spans", status="error", code="invalid_tool_output"
        ),
    ]
    assert tool_outcomes(events) == [False]
    events[-1]["claim_index"] = 1
    assert tool_outcomes(events) == [True]

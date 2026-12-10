"""Lossless legal context and scoped three-request routing; no real HTTPS."""

import copy
import json

import pytest

from app.core.budget import BudgetDenied
from app.core.groq_tokens import ContextBudgetExceeded, GroqTokenCounter
from app.core.groq_workflow_guard import (
    TokenWorkflowPlan,
    WorkflowJournal,
    consume_authorization,
    prepare_allocation,
    quota_blockers,
)
from app.workflow.graph import run_workflow
from app.workflow.groq_optimized import (
    OptimizedGroqModel,
    coverage,
    optimized_limits,
    pack_selection,
)
from app.workflow.schemas import Assessment, Decomposition, Selection
from tests.g2_support import ROOT
from tests.groq_https_support import HTTPSScenario
from tests.groq_support import reply
from tests.unit.test_groq_workflow_guard import OPTIONS, Clock, body, quota
from tests.workflow_support import CLAIM, DOC, SID, SyntheticTools


def sections_and_windows():
    raw = "A rule. Except where the complete condition applies. A final qualification."
    root = {
        "id": "v:ART_1",
        "raw_text": raw,
        "root_start": 0,
        "root_label": "ART_1",
        "canonical_label": "ART_1",
        "document_version": "v",
    }
    child = dict(
        root, id="v:ART_1_P1", root_start=8, canonical_label="ART_1_P1", raw_text=raw[8:50]
    )
    sections = {s["id"]: s for s in (root, child)}
    windows = [
        {
            "section_id": s["id"],
            "start": 0,
            "end": len(s["raw_text"]),
            "text": s["raw_text"],
            "section_length": len(s["raw_text"]),
            "origin": "initial_search",
            "path": [],
        }
        for s in (root, child)
    ]
    return sections, windows


def test_dedup_preserves_every_condition_character_alias_and_offsets():
    sections, windows = sections_and_windows()
    before = copy.deepcopy(windows)
    packed, audit = pack_selection({"claim": "A rule", "windows": windows}, sections)
    assert windows == before
    assert len(packed["windows"]) == 1
    assert packed["windows"][0]["text"] == windows[0]["text"]
    assert coverage(windows, sections) == coverage(packed["windows"], sections)
    alias = packed["aliases"][0]
    parent = packed["windows"][0]
    assert (
        parent["text"][alias["delta"] + alias["start"] : alias["delta"] + alias["end"]]
        == windows[1]["text"]
    )
    assert audit.aliased_section_ids == ["v:ART_1_P1"]


def test_identical_text_from_different_root_is_not_deduplicated():
    sections, windows = sections_and_windows()
    other = dict(sections["v:ART_1"], id="v:ART_2", root_label="ART_2", canonical_label="ART_2")
    sections[other["id"]] = other
    windows.append(dict(windows[0], section_id=other["id"]))
    packed, _ = pack_selection({"windows": windows}, sections)
    assert len(packed["windows"]) == 2


@pytest.mark.parametrize("corruption", ["text", "offset", "root_offset"])
def test_source_or_hierarchy_drift_fails_without_truncation(corruption):
    sections, windows = sections_and_windows()
    if corruption == "text":
        windows[1]["text"] += " fabricated"
    elif corruption == "offset":
        windows[1]["end"] += 1
    else:
        sections["v:ART_1_P1"]["root_start"] += 1
    with pytest.raises(ContextBudgetExceeded):
        pack_selection({"windows": windows}, sections)


def test_partial_overlap_and_original_partial_window_are_retained_and_reported():
    sections, windows = sections_and_windows()
    root = windows[0]
    a = dict(root, end=30, text=root["text"][:30])
    b = dict(root, start=20, end=60, text=root["text"][20:60])
    packed, audit = pack_selection({"windows": [a, b]}, sections)
    assert len(packed["windows"]) == 2
    assert audit.partial_section_ids == ["v:ART_1", "v:ART_1"]
    assert coverage([a, b], sections) == coverage(packed["windows"], sections)


@pytest.fixture(scope="module")
def counter():
    return GroqTokenCounter(ROOT / ".cache/groq/o200k_base.tiktoken")


@pytest.mark.model
def test_tokenizer_matches_official_harmony_ordinary_encoding(counter, monkeypatch):
    import tiktoken
    import tiktoken_ext.openai_public as official

    monkeypatch.setattr(
        official, "load_tiktoken_bpe", lambda *a, **k: counter.encoder._mergeable_ranks
    )
    reference = tiktoken.Encoding(**official.o200k_harmony())
    for sample in (
        "hello world",
        "Article 11(1) — high-risk\u00a0AI",
        "é 中文 😀",
        "<|start|>assistant<|message|>",
    ):
        assert counter.encoder.encode_ordinary(sample) == reference.encode_ordinary(sample)
    measurement = counter.measure(body())
    assert measurement["estimated_input_tokens"] == measurement["serialized_ordinary_tokens"] + 512
    assert measurement["wire_bytes"] != measurement["serialized_ordinary_tokens"]


def test_missing_or_corrupt_vocabulary_never_downloads(tmp_path):
    with pytest.raises(BudgetDenied):
        GroqTokenCounter(tmp_path / "missing")
    (tmp_path / "corrupt").write_bytes(b"fixture private")
    with pytest.raises(BudgetDenied):
        GroqTokenCounter(tmp_path / "corrupt")


def synthetic_sections(tools):
    return {SID: dict(tools.row, root_label="SECTION_A", document_version=DOC)}


@pytest.mark.model
@pytest.mark.parametrize(
    "scenario,expected",
    [
        ("supported", "SUPPORTED"),
        ("contradicted", "CONTRADICTED"),
        ("review", "NEEDS_REVIEW"),
        ("insufficient", "INSUFFICIENT_EVIDENCE"),
    ],
)
def test_three_request_routing_without_reformulation(counter, scenario, expected):
    tools, server = SyntheticTools(), HTTPSScenario(scenario)
    model = OptimizedGroqModel(server, sections=synthetic_sections(tools), counter=counter)
    result = run_workflow(CLAIM, model, tools, limits=optimized_limits())
    atomic = result["atomic_results"][0]
    assert result["status"] == "completed" and atomic["machine_verdict"] == expected
    assert atomic["retry_count"] == 0 and len(tools.searches) == 1
    assert [r["operation"] for r in server.requests] == ["Decomposition", "Selection", "Assessment"]
    for evidence in atomic["evidence"]:
        assert tools.serialize(evidence["citation"]) == evidence["citation"]


@pytest.mark.model
def test_empty_evidence_uses_only_two_calls_and_rejected_quotes_route_review(counter):
    tools, server = SyntheticTools(), HTTPSScenario("retry_success")
    model = OptimizedGroqModel(server, sections=synthetic_sections(tools), counter=counter)
    result = run_workflow(CLAIM, model, tools, limits=optimized_limits())
    assert result["atomic_results"][0]["machine_verdict"] == "INSUFFICIENT_EVIDENCE"
    assert len(server.requests) == 2
    tools = SyntheticTools()
    tools.reject = True
    model = OptimizedGroqModel(HTTPSScenario(), sections=synthetic_sections(tools), counter=counter)
    result = run_workflow(CLAIM, model, tools, limits=optimized_limits())
    assert result["atomic_results"][0]["machine_verdict"] == "NEEDS_REVIEW"
    assert not result["atomic_results"][0]["evidence"]


@pytest.mark.model
@pytest.mark.parametrize("status", [400, 401, 429, 500])
def test_failure_stops_without_reformulation_or_fallback(counter, status):
    tools, server = SyntheticTools(), HTTPSScenario(fail_operation="Selection", status=status)
    model = OptimizedGroqModel(server, sections=synthetic_sections(tools), counter=counter)
    result = run_workflow(CLAIM, model, tools, limits=optimized_limits())
    assert result["atomic_results"][0]["machine_verdict"] == "NEEDS_REVIEW"
    assert len(server.requests) == 2
    assert "fixture-secret" not in json.dumps(result)


@pytest.mark.model
def test_required_context_over_budget_routes_explicit_review_before_http(counter, monkeypatch):
    tools, server = SyntheticTools(), HTTPSScenario()
    model = OptimizedGroqModel(server, sections=synthetic_sections(tools), counter=counter)
    original = counter.measure

    def oversized(body):
        measured = original(body)
        if body["response_format"]["json_schema"]["name"] == "Selection":
            measured["estimated_input_tokens"] = 6000
        return measured

    monkeypatch.setattr(counter, "measure", oversized)
    result = run_workflow(CLAIM, model, tools, limits=optimized_limits())
    atomic = result["atomic_results"][0]
    assert (
        atomic["machine_verdict"] == "NEEDS_REVIEW" and "insufficient_context" in atomic["errors"]
    )
    assert len(server.requests) == 1 and not atomic["evidence"]


def token_plan():
    import hashlib

    return TokenWorkflowPlan(
        claim_sha256=hashlib.sha256(CLAIM.encode()).hexdigest(),
        source_sha256="a" * 64,
        bindings={"code": "b" * 64},
        quota=quota(),
    ).model_dump(mode="json")


@pytest.mark.model
def test_token_journal_independent_estimates_spacing_and_three_slots(counter, tmp_path):
    plan = token_plan()
    clock = Clock()
    prepare_allocation(tmp_path, plan)
    consume_authorization(tmp_path, plan, scope="offline-test")
    ledger = WorkflowJournal(
        tmp_path, plan, scope="offline-test", token_counter=counter, clock=clock, monotonic=clock
    )
    for schema in (Decomposition, Selection, Assessment):
        ledger.exchange(lambda *a, **k: reply({}), body(schema), **OPTIONS)
        ledger.validate_last(True)
        clock.advance(65)
    report = ledger.snapshot()
    assert report["slots_consumed"] == 3
    for record in report["requests"]:
        assert (
            record["reservation"]["estimated_input_tokens"] != record["reservation"]["input_units"]
        )
        assert record["reservation"]["tokenizer_sha256"] == counter.sha256
    with pytest.raises(BudgetDenied):
        ledger.exchange(lambda *a, **k: pytest.fail("Fourth request"), body(), **OPTIONS)


def test_split_quotas_and_unknown_account_remain_blocked():
    plan = token_plan()
    plan["quota"]["split_status"] = "unknown"
    assert "separate_limits_unconfirmed" in quota_blockers(plan)
    plan["quota"] = quota(split_status="separate", input_tpm=6000, output_tpm=1024).model_dump(
        mode="json"
    )
    assert "input_minute_limit_too_low" in quota_blockers(plan)
    assert "output_minute_limit_too_low" in quota_blockers(plan)


@pytest.mark.model
def test_malformed_outputs_and_multi_claim_decomposition_stop(counter):
    from tests.workflow_support import decomposition

    tools = SyntheticTools()
    server = HTTPSScenario(responses=[decomposition(CLAIM), {"spans": "malformed"}])
    model = OptimizedGroqModel(server, sections=synthetic_sections(tools), counter=counter)
    result = run_workflow(CLAIM, model, tools, limits=optimized_limits())
    assert result["atomic_results"][0]["machine_verdict"] == "NEEDS_REVIEW"
    assert len(server.requests) == 2 and not result["atomic_results"][0]["evidence"]
    server = HTTPSScenario(responses=[decomposition(CLAIM, CLAIM)])
    model = OptimizedGroqModel(server, sections=synthetic_sections(tools), counter=counter)
    result = run_workflow(CLAIM + "\n" + CLAIM, model, tools, limits=optimized_limits())
    assert result["status"] == "failed" and len(server.requests) == 1


@pytest.mark.model
@pytest.mark.parametrize("case", ["spacing", "overestimate", "missing_usage"])
def test_token_journal_failures_leave_consumed_slots_and_stop(counter, tmp_path, monkeypatch, case):
    plan, clock = token_plan(), Clock()
    prepare_allocation(tmp_path, plan)
    consume_authorization(tmp_path, plan, scope="offline-test")
    ledger = WorkflowJournal(
        tmp_path, plan, scope="offline-test", token_counter=counter, clock=clock, monotonic=clock
    )
    if case == "missing_usage":
        with pytest.raises(BudgetDenied):
            ledger.exchange(lambda *a, **k: reply({}, usage=None), body(), **OPTIONS)
        assert ledger.snapshot()["slots_consumed"] == 1
    elif case == "overestimate":
        original = counter.measure
        monkeypatch.setattr(
            counter, "measure", lambda b: dict(original(b), estimated_input_tokens=6000)
        )
        with pytest.raises(ContextBudgetExceeded):
            ledger.exchange(
                lambda *a, **k: pytest.fail("Token overflow dispatched"), body(), **OPTIONS
            )
        assert ledger.snapshot()["slots_consumed"] == 0
    else:
        ledger.exchange(lambda *a, **k: reply({}), body(), **OPTIONS)
        ledger.validate_last(True)
        with pytest.raises(BudgetDenied, match="inter-request"):
            ledger.exchange(lambda *a, **k: pytest.fail("No spacing"), body(Selection), **OPTIONS)
    assert ledger.snapshot()["stopped"]

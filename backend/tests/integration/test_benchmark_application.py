"""The general runner exercises normal API, graph, cached G3, G4 and saved PG results."""

import json
from contextlib import ExitStack
from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.application import ApplicationService, HostedService
from app.core.budget import BudgetDenied
from app.core.openai_offline import FakeOpenAIHTTPS
from app.core.openai_session import SessionStore
from app.evaluation.runner import execute_batch, prepare_batch
from app.workflow.offline import corpus_dependencies
from tests.application_support import Responder, authorize_fake
from tests.evaluation_support import candidates
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository
from tests.integration.test_workflow_api import execute_inline

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


@pytest.mark.parametrize(
    "scenario",
    [
        "supported",
        "rate_limit",
        "two_cases",
        "contained_then_success",
        "admission_then_success",
        "selection_then_success",
        "assessment_then_success",
        "ambiguous_then_success",
        "missing_usage_stop",
        "incomplete_stop",
    ],
)
def test_general_batch_uses_normal_service_and_read_only_scorer(scenario):
    dataset = candidates()
    recovery = scenario.endswith("then_success") or scenario.endswith("_stop")
    two_cases = scenario == "two_cases" or recovery
    options = (
        dict(
            benchmark_cohort_id=str(uuid4()),
            case_failure_policy="continue_accounted_case_failures_v1",
        )
        if recovery
        else {}
    )
    policy = prepare_batch(
        ROOT,
        dataset,
        ["CV-11", "CV-01"] if two_cases else ["CV-11"],
        **options,
        mode="offline_fake_application",
        max_micro_usd=600000,
        max_run_micro_usd=300000,
        max_requests=52,
        max_tokens=200000,
        max_run_tokens=100000,
    )
    store = SessionStore(ROOT, policy.session_id)
    authorize_fake(store)
    responder = Responder("benchmark" if two_cases else scenario)
    first = True

    def respond(body):
        nonlocal first
        status, envelope = responder(body)
        if (
            scenario in {"selection_then_success", "assessment_then_success"}
            and first
            and body["text"]["format"]["name"]
            == ("Selection" if scenario == "selection_then_success" else "Assessment")
        ):
            first = False
            envelope["output"][0]["content"][0]["text"] = '{"spans":"malformed"}'
        elif (
            recovery
            and first
            and scenario
            not in {"selection_then_success", "assessment_then_success", "admission_then_success"}
        ):
            first = False
            if scenario == "missing_usage_stop":
                envelope.pop("usage")
            elif scenario == "incomplete_stop":
                envelope["status"] = "incomplete"
            else:
                value = json.loads(envelope["output"][0]["content"][0]["text"])
                if scenario == "contained_then_success":
                    value["claims"][0]["text"] = "PRIVATE FABRICATED DEVELOPMENT PASSAGE"
                else:
                    value["ambiguous"] = True
                envelope["output"][0]["content"][0]["text"] = json.dumps(value)
        return status, envelope

    fake = FakeOpenAIHTTPS(respond, timeout_limit=45)
    if scenario == "admission_then_success":
        from app.core.openai_session import CaseAdmissionDenied

        original_reserve = SessionStore.reserve

        def deny_first_selection(self, run_id, operation, *args, **kwargs):
            nonlocal first
            if operation == "Selection" and first:
                first = False
                raise CaseAdmissionDenied("Synthetic context exceeds capacity")
            return original_reserve(self, run_id, operation, *args, **kwargs)

    with ExitStack() as stack, repository() as repo:
        if scenario == "admission_then_success":
            stack.enter_context(patch.object(SessionStore, "reserve", deny_first_selection))
        hosted = HostedService(
            repo.connection.engine, store=store, fake=fake, executor=execute_inline
        )
        service = ApplicationService(repo.connection.engine, hosted=hosted)
        with (
            corpus_dependencies(
                ROOT, repo.connection.engine.url.render_as_string(hide_password=False)
            ) as tools,
            TestClient(create_app(lambda: service)) as client,
        ):

            def api(method, path, body=None):
                response = client.request(method, "/api/v1/" + path, json=body)
                assert response.status_code in (200, 202), response.text
                return response.json()

            def probe(claim):
                found = tools.retrieve(claim)
                return dict(
                    query=claim,
                    source_sha256=policy.source_sha256,
                    initial_top5=[r["section_id"] for r in found["results"]],
                )

            def quote(e):
                return (
                    tools.serialize(dict(e["source_provenance"], quote=e["quote"])).get("verified")
                    is True
                )

            index = execute_batch(ROOT, dataset, store, api, probe, quote)
            assert len(index) == (2 if two_cases and not scenario.endswith("_stop") else 1)
            saved = json.loads(open(index[0]["path"], encoding="utf-8").read())
            assert saved["readback_verified"]
            assert saved["scoring_record"]["status"] == (
                "failed" if scenario == "rate_limit" or recovery else "completed"
            ), saved["scoring_record"]
            assert saved["scoring_record"]["dispatch_count"] == (
                3
                if scenario == "assessment_then_success"
                else 2
                if scenario == "selection_then_success"
                else 1
                if recovery
                else min(3, len(fake.wires))
            )
            if scenario == "two_cases":
                assert len(fake.wires) == 6
                assert store.accounting()["slots_consumed"] == 6
                assert store.accounting()["outstanding_micro_usd"] == 0
            if scenario.endswith("then_success"):
                assert len(fake.wires) == (
                    6
                    if scenario == "assessment_then_success"
                    else 5
                    if scenario == "selection_then_success"
                    else 4
                )  # failed case once, then three normal stages
                second = json.loads(open(index[1]["path"], encoding="utf-8").read())
                assert second["scoring_record"]["status"] == "completed"
                assert not (store.directory / "stopped.json").exists()
                assert "PRIVATE" not in json.dumps(saved)
            if scenario.endswith("_stop"):
                assert len(fake.wires) == 1 and (store.directory / "stopped.json").exists()
            assert saved["scoring_record"]["initial_top5"]
            before = len(fake.wires)
            if scenario.endswith("_stop"):
                with pytest.raises(BudgetDenied):
                    execute_batch(ROOT, dataset, store, api, probe, quote)
            else:
                assert execute_batch(ROOT, dataset, store, api, probe, quote) == index
            assert len(fake.wires) == before
            assert not any(
                b"gold_verdict" in wire or b"candidate_sections" in wire for wire in fake.wires
            )


from app.main import create_app  # noqa: E402

"""Synthetic session authorization is accepted only with the socket-free fake mode."""

import json
import time
from uuid import uuid4

from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.openai_session import SessionStore, make_policy, prepare
from tests.g2_support import ROOT

CLAIM = (
    "The technical documentation of a high-risk AI system shall be drawn up before that "
    "system is placed on the market or put into service."
)


def session(root=ROOT, **overrides):
    values = dict(
        mode="offline_fake_application",
        max_runs=2,
        max_requests=52,
        max_run_requests=26,
        max_micro_usd=1000000,
        max_run_micro_usd=500000,
        max_tokens=200000,
        max_run_tokens=100000,
    )
    values.update(overrides)
    policy = make_policy(root, **values)
    prepare(root, policy)
    store = SessionStore(root, policy.session_id)
    authorize_fake(store)
    return store


def authorize_fake(store):
    assert store.policy.mode == "offline_fake_application"
    directory = store.directory
    _write_exclusive(
        directory / "owner-approval.json",
        dict(
            manifest_sha256=store.manifest_digest,
            approved_at=time.time() - 1,
            expires_at=time.time() + 3600,
            owner_authorized=True,
            credit_is_confirmed_minimum_not_exact_balance=True,
            available_credit_usd=5.0,
            available_tokens_today=1000000,
            available_requests_today=10000,
            tpm=1000000,
            rpm=5000,
            tpd=1350000,
            split_limits_status="owner_confirmed_not_shown",
            model_access_confirmed=True,
            published_pricing_confirmed=True,
            no_other_intentional_account_requests=True,
        ),
    )


def admitted_client(store):
    from app.core.openai_offline import FakeOpenAIHTTPS
    from app.workflow.openai_application import ApplicationClient

    run_id = uuid4()
    store.admit(run_id, CLAIM)
    return ApplicationClient(
        store.root,
        store.session_id,
        run_id,
        CLAIM,
        fake=FakeOpenAIHTTPS(Responder(), timeout_limit=45),
    )


class Responder:
    def __init__(self, scenario="supported"):
        self.scenario, self.selection_count = scenario, 0

    def __call__(self, body):
        name = body["text"]["format"]["name"]
        assert body["text"]["format"]["strict"] is True
        assert body["max_output_tokens"] == 1024 and body["reasoning"]["effort"] == "low"
        payload = json.loads(body["input"].rpartition("\n")[2])
        if name == "PassageDecomposition":
            claim = payload["input"]
            parts = claim.split("\n")
            start, atoms = 0, []
            for part in parts:
                atoms.append(dict(text=part))
                start += len(part) + 1
            value = dict(claims=atoms, ambiguous=False)
        elif name == "Selection":
            self.selection_count += 1
            if self.scenario == "rate_limit":
                return 429, {"error": {"message": "PRIVATE rejected data"}}
            if self.scenario == "timeout":
                raise TimeoutError("PRIVATE rejected data")
            spans = []
            for window in payload["windows"]:
                start = window["text"].find("The technical documentation of a")
                if start >= 0:
                    spans = [
                        dict(
                            section_id=window["section_id"],
                            start=window["start"] + start,
                            end=window["start"] + window["text"].index(".", start) + 1,
                        )
                    ]
                    break
            if not spans and self.scenario == "benchmark":
                window = payload["windows"][0]
                end = min(len(window["text"]), 200)
                spans = [
                    dict(
                        section_id=window["section_id"],
                        start=window["start"],
                        end=window["start"] + end,
                    )
                ]
            assert spans
            value = dict(spans=spans)
        elif name == "Reformulation":
            value = dict(query="Article 11 technical documentation before market placement")
        else:
            insufficient = (
                self.scenario == "insufficient"
                or self.scenario == "reformulation"
                and self.selection_count == 1
            )
            value = dict(
                conclusion="insufficient" if insufficient else "supports",
                confidence="adequate",
                judgments=[
                    dict(
                        evidence_id=e["evidence_id"],
                        relation="context" if insufficient else "supports",
                        explanation="Synthetic provider response for offline engineering tests.",
                    )
                    for e in payload["evidence"]
                ],
            )
        response = dict(
            status="completed",
            model="gpt-6.1-sol",
            service_tier="default",
            usage=dict(
                input_tokens=100,
                output_tokens=40,
                total_tokens=140,
                output_tokens_details=dict(reasoning_tokens=20),
            ),
            output=[
                dict(
                    type="message",
                    role="assistant",
                    content=[dict(type="output_text", text=json.dumps(value))],
                )
            ],
        )
        if name == "Selection" and self.scenario == "missing_usage":
            response.pop("usage")
        if name == "Selection" and self.scenario == "invalid_output":
            response["output"][0]["content"][0]["text"] = '{"PRIVATE":"rejected data"}'
        return 200, response

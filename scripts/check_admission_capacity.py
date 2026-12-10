"""Offline claim-only admission probe through G3, G4 and normal LangGraph.

Synthetic outputs exercise capacity and reformulation. They measure no verdict accuracy.
The input file must be a JSON list containing only id and claim.
"""

import argparse
import json
import sys
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import Settings  # noqa: E402
from app.core.groq_diagnostic_trial import _write_exclusive  # noqa: E402
from app.core.openai_offline import FakeOpenAIHTTPS  # noqa: E402
from app.core.openai_session import SessionStore, make_policy, prepare  # noqa: E402
from app.ingestion.snapshot import load_snapshot  # noqa: E402
from app.workflow.graph import run_workflow  # noqa: E402
from app.workflow.offline import corpus_dependencies  # noqa: E402
from app.workflow.openai_application import ApplicationClient, ApplicationModel  # noqa: E402
from app.workflow.schemas import Limits  # noqa: E402
from tests.application_support import authorize_fake  # noqa: E402


class CapacityResponder:
    def __init__(self):
        self.assessments = 0

    def __call__(self, body):
        name = body["text"]["format"]["name"]
        payload = json.loads(body["input"].rpartition("\n")[2])
        if name == "PassageDecomposition":
            value = dict(claims=[dict(text=payload["input"])], ambiguous=False)
        elif name == "Selection":
            window = payload["windows"][0]
            value = dict(
                spans=[
                    dict(
                        section_id=window["section_id"],
                        start=window["start"],
                        end=window["start"] + min(200, len(window["text"])),
                    )
                ]
            )
        elif name == "Reformulation":
            value = dict(query=payload["claim"] + " definitions conditions exceptions")
        else:
            self.assessments += 1
            insufficient = self.assessments == 1
            value = dict(
                conclusion="insufficient" if insufficient else "supports",
                confidence="adequate",
                judgments=[
                    dict(
                        evidence_id=e["evidence_id"],
                        relation="context" if insufficient else "supports",
                        explanation="Synthetic capacity test.",
                    )
                    for e in payload["evidence"]
                ],
            )
        return 200, dict(
            status="completed",
            model="gpt-6.1-sol",
            service_tier="default",
            usage=dict(input_tokens=100, output_tokens=40, total_tokens=140),
            output=[
                dict(
                    type="message",
                    role="assistant",
                    content=[
                        dict(type="output_text", text=json.dumps(value)),
                    ],
                )
            ],
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claims", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    claims = json.loads(args.claims.read_text(encoding="utf8"))
    if any(set(c) != {"id", "claim"} for c in claims):
        raise ValueError("Supply only claim IDs and text")
    policy = make_policy(
        ROOT,
        mode="offline_fake_application",
        benchmark_cohort_id=str(uuid4()),
        case_failure_policy="continue_accounted_case_failures_v1",
        dataset_sha256="a" * 64,
        batch_manifest_sha256="b" * 64,
        max_runs=20,
        max_requests=520,
        max_run_requests=26,
        max_micro_usd=3000000,
        max_run_micro_usd=300000,
        max_tokens=600000,
        max_run_tokens=100000,
    )
    prepare(ROOT, policy)
    store = SessionStore(ROOT, policy.session_id)
    authorize_fake(store)
    sections = load_snapshot(ROOT / "data")["sections"]
    rows = []
    with corpus_dependencies(
        ROOT, Settings(_env_file=ROOT / ".env").database_url.get_secret_value()
    ) as tools:
        for case in claims:
            run_id = uuid4()
            store.admit(run_id, case["claim"])
            fake = FakeOpenAIHTTPS(CapacityResponder(), timeout_limit=45)
            client = ApplicationClient(ROOT, store.session_id, run_id, case["claim"], fake=fake)
            result = run_workflow(
                case["claim"],
                ApplicationModel(client, sections),
                tools,
                limits=Limits(timeout_seconds=300, max_output_tokens=8192),
            )
            errors = sorted({e for r in result["atomic_results"] for e in r["errors"]})
            _write_exclusive(store.run_directory(run_id) / "finished.json", {"offline_probe": True})
            rows.append(
                dict(
                    id=case["id"],
                    errors=errors,
                    fake_requests=len(fake.wires),
                    measurements=client.measurements,
                )
            )
            print(
                json.dumps(dict(id=case["id"], errors=errors, fake_requests=len(fake.wires))),
                flush=True,
            )
    store.stop("offline_capacity_probe_finished")
    _write_exclusive(
        args.output,
        dict(
            mode="offline_simulation_no_benchmark_predictions",
            session_id=store.session_id,
            rows=rows,
        ),
    )


if __name__ == "__main__":
    main()

"""Scoped trial failures remain precise after real PostgreSQL save/read-back."""

import json

import pytest

from app.core import openai_workflow_trial as admission
from app.core.openai_offline import FakeOpenAIHTTPS
from app.ingestion.snapshot import load_snapshot
from app.verification.service import QuoteVerifier
from app.workflow.groq_cli_model import VirtualClock
from app.workflow.openai_workflow_trial import execute, read
from tests.g2_support import ROOT
from tests.integration.test_retrieval_database import repository
from tests.integration.test_workflow_api import execute_inline
from tests.unit.test_openai_decomposition_diagnostics import PRIVATE, reply

pytestmark = [
    pytest.mark.database,
    pytest.mark.model,
    pytest.mark.allow_hosts(["127.0.0.1", "::1"]),
]


@pytest.mark.parametrize(
    "fault,category",
    [
        ("two", "trial_multiple_atomic_claims"),
        ("ambiguous", "trial_ambiguous_decomposition"),
        ("pydantic", "structured_pydantic_invalid"),
        ("offset", "decomposition_offsets_invalid"),
        ("incomplete", "provider_response_incomplete"),
        ("refusal", "provider_refusal"),
        ("missing_output", "structured_output_missing"),
    ],
)
def test_saved_failure_keeps_validation_stage_and_profile_distinction(tmp_path, fault, category):
    directory = tmp_path / admission.ALLOCATION
    admission.prepare(ROOT, directory, mode="offline_fake")
    fake = FakeOpenAIHTTPS(reply(fault), timeout_limit=45)
    with repository() as repo:
        db = repo.connection.engine
        report = execute(
            ROOT,
            directory,
            engine=db,
            executor=execute_inline,
            fake=fake,
            clock=VirtualClock(),
        )
        saved = report["result"]
        assert saved["status"] == "failed" and report["receipt"]["readback_verified"]
        atomic = saved["atomic_results"][0]
        assert atomic["machine_verdict"] == "NEEDS_REVIEW" and not atomic["evidence"]
        metadata = atomic["workflow_metadata"]
        assert metadata["errors"] == [category]
        diagnostic = metadata["provider_audit"]["calls"][0]["diagnostics"]
        assert diagnostic["failure_category"] == category
        if fault == "two":
            assert diagnostic["stage"] == "trial_profile"
            assert diagnostic["schema_accepted"] and diagnostic["pydantic_accepted"]
            assert diagnostic["atomic_claim_count"] == 2 and diagnostic["offsets_verified"]
            assert diagnostic["profile_violation"] == "multiple_atomic_claims"
        assert PRIVATE not in json.dumps(saved)
        assert read(ROOT, directory, engine=db)["result"] == saved
        assert len(fake.wires) == 1
        assert not report["receipt"]["resumable"]
        with pytest.raises(FileExistsError):
            execute(
                ROOT, directory, engine=db, executor=execute_inline, fake=fake, clock=VirtualClock()
            )
        assert len(fake.wires) == 1


def test_recommended_single_obligation_is_grounded_in_frozen_article_11():
    with repository() as repo:
        section = repo.sections["EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1"]
        raw = section["raw_text"]
        start = raw.index("The technical documentation")
        end = raw.index(".", start) + 1
        quote = raw[start:end]
        proposed_claim = quote.split(" and shall be kept")[0].replace("\u00a0", " ") + "."
        assert proposed_claim == (
            "The technical documentation of a high-risk AI system shall be drawn up before "
            "that system is placed on the market or put into service."
        )
        verified = QuoteVerifier(repo.connection, load_snapshot(ROOT / "data")).verify_quote(
            section["id"], {"start": start, "end": end}
        )
        assert (start, end) == (30, 193)
        assert verified["verified"] and verified["quote"] == raw[start:end]
        assert "and shall be kept up-to date." in verified["quote"]

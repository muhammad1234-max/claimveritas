"""New allocation preparation is immutable and does not grant execution."""

from copy import deepcopy
from uuid import uuid4

import pytest

from app.core import openai_single_obligation_trial as single
from app.core import openai_workflow_trial as base
from app.core.budget import BudgetDenied
from tests.g2_support import ROOT


def evidence():
    # Synthetic preparation metadata for contract tests, never live readiness evidence.
    tables = {t: {"rows": 347 if t == "sections" else 1, "sha256": "0" * 64} for t in single.TABLES}
    return dict(
        mode="offline_fake",
        claim=single.CLAIM,
        run_id=str(uuid4()),
        result_sha256="0" * 64,
        readback_verified=True,
        stages_validated=True,
        verified_quote_count=1,
        measurements=[
            dict(
                operation=op,
                wire_bytes=1000,
                input_byte_framing_bound=1512,
                proxy_input_tokens=800,
                tokenizer="pinned_o200k_ordinary_proxy_not_verified_GPT6_tokenizer",
            )
            for op in base.CAPS
        ],
        frozen_database={**tables, "migration": "0004"},
    )


def test_separate_claim_manifest_and_no_approval(tmp_path):
    directory = tmp_path / single.ALLOCATION
    m = single.prepare(ROOT, directory, mode="offline_fake")
    assert m["claim"] == single.CLAIM and m["verified_checkpoint"] == single.VERIFIED_CHECKPOINT
    assert m["allocation_id"] != base.ALLOCATION
    assert base.verify(ROOT, directory) == m
    assert not (directory / "owner-approval.json").exists()
    assert not (directory / "authorization-consumed.json").exists()
    with pytest.raises(FileExistsError):
        single.prepare(ROOT, directory, mode="offline_fake")


def test_hosted_preparation_needs_committed_code_and_measured_evidence(tmp_path, monkeypatch):
    directory = tmp_path / single.ALLOCATION
    with pytest.raises(BudgetDenied):
        single.prepare(ROOT, directory)
    assert not directory.exists()
    proof = evidence()
    monkeypatch.setattr(single, "check_commit", lambda *args: None)
    m = single.prepare(ROOT, directory, code_commit="1" * 40, evidence=proof)
    assert m["preparation_evidence_sha256"] == base.digest(proof)
    assert m["frozen_database_sha256"] == base.digest(proof["frozen_database"])
    assert base.verify(ROOT, directory) == m
    with pytest.raises(FileNotFoundError):
        base.consume(ROOT, directory)
    assert not (directory / "authorization-consumed.json").exists()


@pytest.mark.parametrize("fault", ["claim", "stage_order", "bound", "count", "inventory"])
def test_bad_preparation_cannot_create_hosted_manifest(tmp_path, monkeypatch, fault):
    proof = deepcopy(evidence())
    if fault == "claim":
        proof["claim"] += " Extra duty."
    elif fault == "stage_order":
        proof["measurements"].reverse()
    elif fault == "bound":
        proof["measurements"][0]["input_byte_framing_bound"] += 1
    elif fault == "count":
        proof["frozen_database"]["sections"]["rows"] = 346
    else:
        del proof["frozen_database"]["sections"]
    monkeypatch.setattr(single, "check_commit", lambda *args: None)
    with pytest.raises(ValueError):
        single.prepare(ROOT, tmp_path / single.ALLOCATION, code_commit="1" * 40, evidence=proof)
    assert not (tmp_path / single.ALLOCATION).exists()


def test_evidence_tamper_invalidates_prepared_manifest(tmp_path):
    directory = tmp_path / single.ALLOCATION
    single.prepare(ROOT, directory, mode="offline_fake", evidence=evidence())
    proof_file = directory / "preparation-evidence.json"
    proof = base.read_record(proof_file)
    proof["verified_quote_count"] += 1
    import json

    proof_file.write_text(json.dumps(proof))
    with pytest.raises(BudgetDenied):
        base.verify(ROOT, directory)


def test_code_commit_must_be_approved_descendant_and_unchanged(monkeypatch):
    from types import SimpleNamespace

    calls = []

    def git(args, **kwargs):
        calls.append(args)
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(single.subprocess, "run", git)
    single.check_commit(ROOT, "1" * 40, ["backend/app/workflow/nodes.py"])
    assert len(calls) == 3
    assert calls[0][1:3] == ["merge-base", "--is-ancestor"]
    assert calls[-1][1:3] == ["diff", "--quiet"]
    monkeypatch.setattr(single.subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=1))
    with pytest.raises(BudgetDenied):
        single.check_commit(ROOT, "1" * 40, [])

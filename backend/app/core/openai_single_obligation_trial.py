"""Separate Article 11 allocation profile. Preparation cannot authorize dispatch."""

import re
import subprocess
from typing import Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.core import openai_workflow_trial as base
from app.core.budget import BudgetDenied
from app.core.groq_diagnostic_trial import _write_exclusive
from app.core.openai_diagnostic import read_record
from app.core.openai_offline import CAPS
from app.workflow.schemas import StrictModel

ALLOCATION = "openai-art11-single-obligation-v1"
DIRECTORY = "artifacts/openai-workflow/" + ALLOCATION
VERIFIED_CHECKPOINT = "92c6bae9f72a3511431bae83461f2dae86ab3661"
CLAIM = (
    "The technical documentation of a high-risk AI system shall be drawn up before that "
    "system is placed on the market or put into service."
)
HASH = r"^[0-9a-f]{64}$"
TABLES = {
    "documents",
    "sections",
    "section_references",
    "reference_diagnostics",
    "embedding_profiles",
    "section_embeddings",
    "embedding_chunks",
}


class Measurement(StrictModel):
    operation: Literal["Decomposition", "Selection", "Assessment"]
    wire_bytes: int = Field(ge=1)
    input_byte_framing_bound: int = Field(ge=513)
    proxy_input_tokens: int = Field(ge=1)
    tokenizer: Literal["pinned_o200k_ordinary_proxy_not_verified_GPT6_tokenizer"]


class TableFingerprint(StrictModel):
    rows: int = Field(ge=0)
    sha256: str = Field(pattern=HASH)


class PreparationEvidence(StrictModel):
    mode: Literal["offline_fake"] = "offline_fake"
    claim: Literal[CLAIM] = CLAIM
    run_id: str
    result_sha256: str = Field(pattern=HASH)
    readback_verified: Literal[True]
    stages_validated: Literal[True]
    verified_quote_count: int = Field(ge=1)
    measurements: list[Measurement] = Field(min_length=3, max_length=3)
    frozen_database: dict[str, TableFingerprint | str]

    @model_validator(mode="after")
    def complete_and_bounded(self):
        if str(UUID(self.run_id)) != self.run_id:
            raise ValueError("Noncanonical preparation UUID")
        if set(self.frozen_database) != TABLES | {"migration"}:
            raise ValueError("Incomplete frozen database inventory")
        if not isinstance(self.frozen_database["migration"], str):
            raise ValueError("Migration identity required")
        if any(not isinstance(self.frozen_database[t], TableFingerprint) for t in TABLES):
            raise ValueError("Frozen table hashes required")
        if self.frozen_database["sections"].rows != 347:
            raise ValueError("Frozen section count changed")
        if [m.operation for m in self.measurements] != list(CAPS):
            raise ValueError("All three measured stages required in order")
        if any(
            m.input_byte_framing_bound != m.wire_bytes + 512
            or m.input_byte_framing_bound > CAPS[m.operation]
            for m in self.measurements
        ):
            raise ValueError("Measured input outside stage allocation")
        return self


class Manifest(base.Manifest):
    version: Literal[2] = 2
    allocation_id: Literal[ALLOCATION] = ALLOCATION
    claim: Literal[CLAIM] = CLAIM
    verified_checkpoint: Literal[VERIFIED_CHECKPOINT] = VERIFIED_CHECKPOINT
    implementation_commit: str | None = Field(default=None, pattern=r"^[0-9a-f]{40}$")
    preparation_evidence_sha256: str | None = Field(default=None, pattern=HASH)
    frozen_database_sha256: str | None = Field(default=None, pattern=HASH)


def current_commit(root):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()


def check_commit(root, commit, files):
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise BudgetDenied("Verified implementation commit required")
    for args in (
        ["merge-base", "--is-ancestor", VERIFIED_CHECKPOINT, commit],
        ["merge-base", "--is-ancestor", commit, "HEAD"],
        ["diff", "--quiet", commit, "--", *files],
    ):
        if subprocess.run(
            ["git", *args], cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        ).returncode:
            raise BudgetDenied("Implementation checkpoint/code binding changed")


def make_manifest(root, *, mode, code_commit=None, evidence=None):
    value = base.make_manifest(root, mode=mode)
    proof = PreparationEvidence.model_validate(evidence) if evidence is not None else None
    if mode == "hosted":
        if proof is None:
            raise BudgetDenied("Fresh three-stage offline preparation evidence required")
        check_commit(root, code_commit, list(value["bindings"]))
    value.update(
        version=2,
        allocation_id=ALLOCATION,
        claim=CLAIM,
        implementation_commit=code_commit,
        preparation_evidence_sha256=base.digest(proof.model_dump(mode="json")) if proof else None,
        frozen_database_sha256=base.digest(proof.model_dump(mode="json")["frozen_database"])
        if proof
        else None,
    )
    return Manifest.model_validate(value).model_dump(mode="json")


def prepare(root, directory, *, mode="hosted", code_commit=None, evidence=None):
    if directory.name != ALLOCATION:
        raise BudgetDenied("Separate single-obligation allocation required")
    manifest = make_manifest(root, mode=mode, code_commit=code_commit, evidence=evidence)
    directory.mkdir(parents=True, exist_ok=False)
    if evidence is not None:
        _write_exclusive(
            directory / "preparation-evidence.json",
            PreparationEvidence.model_validate(evidence).model_dump(mode="json"),
        )
    _write_exclusive(directory / "manifest.json", manifest)
    _write_exclusive(
        directory / "authorization-required.json",
        {
            "manifest_sha256": base.digest(manifest),
            "permission_to_dispatch": False,
        },
    )
    return manifest


def verify(root, directory):
    manifest = Manifest.model_validate(read_record(directory / "manifest.json")).model_dump(
        mode="json"
    )
    if directory.name != ALLOCATION or str(UUID(manifest["run_id"])) != manifest["run_id"]:
        raise BudgetDenied("Single-obligation allocation/UUID mismatch")
    proof_file = directory / "preparation-evidence.json"
    proof = read_record(proof_file) if proof_file.exists() else None
    rebuilt = make_manifest(
        root, mode=manifest["mode"], code_commit=manifest["implementation_commit"], evidence=proof
    )
    rebuilt["run_id"] = manifest["run_id"]
    if rebuilt != manifest or read_record(directory / "authorization-required.json") != {
        "manifest_sha256": base.digest(manifest),
        "permission_to_dispatch": False,
    }:
        raise BudgetDenied("Single-obligation manifest/code/source/evidence changed")
    return manifest

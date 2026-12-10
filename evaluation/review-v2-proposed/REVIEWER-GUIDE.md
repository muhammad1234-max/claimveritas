# Independent reviewer guide

Review all 20 claims in **your own form**, independently. The owner assigns two
reviewers and a separate adjudicator; no identity or judgment has been supplied.
Do not consult the other review, proposed answers, model results or the owner's
qualification report before sealing your first review. Do not use an LLM to label
or write your rationale. Ask the owner for clarification without discussing labels.

## Source and scope

Use the original **English Official Journal, 12 July 2024**, document
`EU_2024_1689_OJ_2024_07_12_EN`. The index contains **347 sections** from 15 articles
and five annexes, not the whole regulation. The archival XHTML contains additional
material: do not turn an out-of-subset provision into in-corpus evidence. Record
any coverage limitation. Do not use current consolidated text or web summaries.

The source manifest pins raw SHA-256
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
The helper validates the complete local snapshot before showing text. It browses
source material only; it does not rank evidence or supply proposed answers.

From the project root in PowerShell, use the following commands. In a standalone
blind packet with Python 3.11–3.13 installed, substitute `python` for the project's
`.\backend\.venv\Scripts\python.exe` for `sections` and `source` commands.

```powershell
# Neutral full index, or a literal keyword of your own choosing:
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py sections
$term = Read-Host 'Source term to find'
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py sections --contains $term
$sectionId = Read-Host 'Paste the full stable section ID from the index'
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py source $sectionId

# Find offsets for source words you independently selected; returns ORIGINAL text:
$words = Read-Host 'Enter a source quotation to locate'
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py source $sectionId --text $words

# Verify explicit offsets against the original section, without editing the source:
$start = [int](Read-Host 'Inclusive start offset')
$end = [int](Read-Host 'Exclusive end offset')
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py source $sectionId --start $start --end $end
```

Offsets are **Python Unicode code points**, zero-based, end-exclusive, relative
to the exact chosen section. They include indentation, newlines and NBSP. Never
copy offsets from a parent, child, rendered webpage or JavaScript UTF-16 index.
The helper returns JSON: `\n` and `\u00a0` represent actual source characters.
Use the returned original slice, not the escaped JSON spelling, as your quotation.
Repeated text is rejected as ambiguous: read the full section and specify the
intended occurrence's offsets. Never edit punctuation, fill gaps or add ellipses.
The local-file helper uses G4 matching; final application citations still undergo
the existing stored-database G4/provenance checks.

## Make each judgment

Read the **whole relevant provision**, its surrounding qualifications, definitions
and exceptions. Decide whether the evidence applies to the actor, system, timing
and scope actually asserted. Exact source words alone do not prove entailment.

- `SUPPORTED`: the in-scope source supports the complete asserted proposition,
  including material qualifications.
- `CONTRADICTED`: the source establishes an incompatible proposition under the
  same scope. Missing coverage, uncertainty or absence of a rule is not contradiction.
- `INSUFFICIENT_EVIDENCE`: the frozen subset cannot establish support or
  contradiction. Record terms searched, provisions inspected and missing coverage;
  this does not mean the assertion is false in the full Act or in the real world.
- `NEEDS_REVIEW`: an unresolved ambiguity/conflict prevents a defensible judgment.
  Explain the issue; do not force another verdict to satisfy an intended category.

For a compound claim, preserve its exact wording. Set `logical_form` to `conjunction`
only when it asserts jointly required propositions; otherwise `single`. For a
conjunction, all components must be supported for SUPPORTED; an established false
component can contradict the conjunction. Explain uncertainty and mixed evidence.
If the form cannot faithfully express a disjunction, conditional or ambiguity,
flag that limitation in `note` for adjudication rather than rewriting the input.

## Complete the existing JSON fields

Keep every ID/claim, checksum, protocol, role and field name unchanged. Save UTF-8
JSON, with `true`/`false`/`null` (not quoted) and no comments or trailing commas.

| Field | What you supply independently |
|---|---|
| `verdict`, `logical_form` | Judgment and `single` or `conjunction` as above. |
| `source_evidence` | Inspected spans: objects with `section_id`, integer `start`, integer `end`, and `relation` (`supports`, `contradicts` or `context`). No invented quotation field. |
| `evidence_groups` | Each group is one **required component**, with `section_ids` and `relation`. IDs inside one group are interchangeable acceptable locations for that component, not separate jointly required premises. Use separate groups for separately required premises, and inspected same-relation spans for every ID. Prefer precise canonical IDs; do not pad with ancestor/descendant duplicates. |
| `requires_cross_reference`, `genuine_multi_hop` | True only if combined provisions are necessary. Explain why neither alone establishes the full assertion; a pointer lookup or a traversed edge is not enough. |
| `reference_ids` | Necessary directed occurrence IDs from the common audited allowlist, in path order, at most two hops. Only downward containment may connect consecutive edges. Do not invent/reverse/add edges. Single-provision judgments use `false`, `false`, `[]`. |
| `why_single_provision_insufficient` | Necessity explanation for cross-reference judgments; otherwise leave empty. |
| `note` | Rationale, qualifications, coverage/search scope and suitability concerns. Flag vague, duplicate, single-provision or out-of-subset cases without guessing their intended categories. |
| `adjudication_action`, `adjudication_note` | Reviewers leave `null` and empty. Only the adjudicator completes them later. |

Decisive support/contradiction needs a matching required evidence group.
INSUFFICIENT_EVIDENCE uses an empty `evidence_groups` array; inspected context spans
and a full search-scope note may still be recorded. Never invent a gold section for
an absent rule. Genuine multi-hop needs at least two independently required provision
groups, inspected origin/target spans, an audited path and a necessity rationale.

Only after completing the work, enter your **actual** name and timezone-bearing ISO
`completed_at` time. Set `human_authored`, `no_model_generated_gold` and
`original_corpus_reviewed` to `true` only if truthful. Reviewers set
`completed_independently` to `true`; the informed adjudicator uses `false`. Do not
pre-fill attestations or sign on someone else's behalf.

## Save and validate

Reviewer A edits `evaluation/review-v2-proposed/reviewer_a.json`; reviewer B independently
edits `evaluation/review-v2-proposed/reviewer_b.json`. In a blind packet only your own file
is supplied. A JSON syntax check is available without access to candidate answers:

```powershell
python -m json.tool evaluation/review-v2-proposed/reviewer_a.json > $null
# Reviewer B uses reviewer_b.json instead.
```

On the full project machine, the following check validates your completed form
without printing proposed labels or changing it (B uses `reviewer_b`/`reviewer_b.json`):

```powershell
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py --dataset <owner-supplied-versioned-dataset> check reviewer_a evaluation/review-v2-proposed/reviewer_a.json
```

`--blank` is **only** a structural template check, never completed-review validation.
Do not add it to approve a completed form. Full validation and compare/freeze run
on the owner's project; blind packets intentionally omit the private candidate
answer file and evaluation/model outputs. Seal and deliver your independent file
before seeing the other review or adjudicator's materials. Technical validation
cannot authenticate independence or legal correctness; the humans remain responsible.

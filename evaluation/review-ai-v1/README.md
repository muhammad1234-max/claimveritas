# Two AI candidates + actual owner validation

Protocol `ai-assisted-human-validated-v1`, authorized as an alternative methodology
on 4 December 2026. This is **not independently human-generated gold**. The older
two-human-reviewer protocol/forms remain unchanged and available.

## What is prepared, and what is not

Proposed candidate version: `evaluation/proposals/candidates-mh-v2.proposed.json`,
canonical SHA `2093c4b759c135f7e5b3421807f5b862d44f84c839f735c6c71e25f49727fccf`.
All twenty exact claims and original 6/4/5/5 selection buckets are preserved.
The five changed claims still require owner adoption and source-based qualification.
No actual AI review or human approval has been generated. All judgment/identity/
approval fields remain null. The packet manifest records preparation, not execution.

1. **AI A:** start a new conversation. Use `ai_reviewer_a-prompt.txt` and only
   `artifacts/ai-review-v1/ai_reviewer_a-blind.zip`.
2. **AI B:** use a different model family where available, in a separate fresh
   conversation. Use `ai_reviewer_b-prompt.txt` and only its B ZIP. A different
   provider/model name does not by itself mean a different family. If the same
   family is all that is practical, record it honestly; the comparison discloses it.
3. Do **not** use the existing ClaimVeritas development conversation as either
   blind reviewer. It has seen candidate labels, analysis and application results.
   Neither reviewer receives the other output, buckets, proposed evidence, this
   owner guide, qualification report or ClaimVeritas predictions.
4. Use existing manual AI conversations if suitable. These files authorize **no
   paid reviewer API request**. Record actual model/provider/family/context identity
   and time; don't guess an unavailable model ID or fabricate independence.

Each ZIP contains `claims.json` (IDs/text only), its own blank JSON form, `PROMPT.txt`,
`source-root-provisions.md` (all twenty complete root provisions, no truncation),
`section-index.json` (347 canonical IDs and root offsets), common twelve audited
references and the original source/snapshot/read-only helper. If the AI cannot
unzip, extract locally and attach these six top-level files separately; give it
the original `data/parsed/sections.json` too when exact descendant text is needed.
If it cannot access the full required source, stop; do not let it answer from memory.
The archival XHTML contains additional out-of-subset text, which is not eligible.

## Save and mechanically check the two AI submissions

From the project root in PowerShell:

```powershell
$python = '.\backend\.venv\Scripts\python.exe'
New-Item -ItemType Directory -Path artifacts/ai-review-v1/submissions
```

Save each actual response unchanged as `ai_reviewer_a.raw.json` or
`ai_reviewer_b.raw.json` in that directory. Keep the original responses and actual
prompts/transcript privately; exclude credentials and hidden reasoning. If you
add follow-up instructions, archive those too and supply the actual prompt record
instead of pretending the prepared prompt was the complete conversation.

The AI chooses verdicts, relationships and exact passages. It should leave unknown
offsets null rather than inventing numbers. The importer uses G4 matching to
calculate original code-point offsets and rejects unmatched/ambiguous passages;
provided offsets must match the quote. It does not infer or repair judgments.
Actual identity/blindness/source-supply metadata must be truthfully completed by
the operator if the model cannot know it. Do not fill human declarations in AI files.

```powershell
& $python scripts/ai_review.py import --role ai_reviewer_a --form artifacts/ai-review-v1/submissions/ai_reviewer_a.raw.json --prompt evaluation/review-ai-v1/ai_reviewer_a-prompt.txt --output artifacts/ai-review-v1/submissions/ai_reviewer_a.checked.json
& $python scripts/ai_review.py import --role ai_reviewer_b --form artifacts/ai-review-v1/submissions/ai_reviewer_b.raw.json --prompt evaluation/review-ai-v1/ai_reviewer_b-prompt.txt --output artifacts/ai-review-v1/submissions/ai_reviewer_b.checked.json
& $python scripts/ai_review.py compare --reviews artifacts/ai-review-v1/submissions/ai_reviewer_a.checked.json artifacts/ai-review-v1/submissions/ai_reviewer_b.checked.json --output artifacts/ai-review-v1/comparison
```

All outputs are exclusive-create. Keep failed original submissions; use newly named
files after an explicit correction, not silent replacement or fabricated results.
Incomplete/invalid submissions stop before comparison/freezing. No API or DB opens.

## Actual owner adjudication — all twenty cases

Open `artifacts/ai-review-v1/comparison/comparison.md`. It lists disagreements first,
then uncertainty, both AI verdicts/structured judgments and source-extracted exact
passages with IDs, offsets, hashes and official locations. Agreement is not approval.
The nearby `owner_adjudicator.json` is blank except case texts and exact AI form hashes.

For **each** case:

1. Inspect the full source provision(s), qualifications and the shown original span.
   `python -S scripts/annotation_review.py source <full-section-ID>` is read-only.
2. Decide the final verdict/logical form and required evidence groups yourself.
   You may accept, change or reject both AI proposals. Record your explanation.
   Copy only the fields you actually validated into your owner case; normalized
   evidence contains `section_id`, `start`, `end`, `relation`, with no quote field.
3. Verify each selected source slice with the existing source helper. For a
   multi-hop judgment require at least two separately necessary provision groups,
   an audited directed path and an explanation of why neither provision alone
   suffices. Traversing a reference or reading a pointer is not enough.
4. Set `human_approved=true` and `source_inspected=true` **only after doing this**.
   Choose `accept_agreement` if the structured judgments agree and you preserve
   them; `resolve_disagreement` for differences; `correct_agreement` if correcting
   an agreement. Give an `adjudication_note` for every case, including agreements.
   Record unresolved issues in `uncertainty`/`note`; do not force a decisive answer.
5. After all twenty, enter your actual `human_adjudicator` name and timezone-bearing
   `completed_at` (PowerShell `Get-Date -Format o`). Keep the reviewed-form hashes.

Copy `owner-dataset-approval.template.json` to an ignored local approval file.
Only after deciding to adopt **this exact candidate version**, personally enter
your name, `approved=true`, and actual `approved_at`. This is dataset adoption,
**not** spending approval. Do not edit the judged candidate file. If any wording,
category or metadata must change, preserve the finding, obtain material-revision
approval, version it and obtain fresh/reconfirmed AI judgments and human validation.

```powershell
& $python scripts/ai_review.py check --role owner_adjudicator --form artifacts/ai-review-v1/comparison/owner_adjudicator.json --output artifacts/ai-review-v1/owner-check.json
& $python scripts/ai_review.py freeze --reviews artifacts/ai-review-v1/submissions/ai_reviewer_a.checked.json artifacts/ai-review-v1/submissions/ai_reviewer_b.checked.json --owner-form artifacts/ai-review-v1/comparison/owner_adjudicator.json --dataset-approval artifacts/ai-review-v1/owner-dataset-approval.json --output evaluation/frozen-ai-v1.json
& $python scripts/ai_review.py validate --dataset evaluation/frozen-ai-v1.json --output artifacts/ai-review-v1/freeze-check.json
```

Blank forms/approval templates deliberately fail. A category inconsistent with the
actual final judgment, or a multi-hop case lacking necessity, blocks freezing;
request a versioned correction rather than manufacturing the expected label.
Freezing recomputes all sources, review hashes, approvals and derived references.
It stores both AI originals in normalized form, exact owner judgments, candidate
version/checksum and the explicit AI-assisted provenance/limitations.

## Later paid benchmark — no authorization now

After owner adoption and successful freeze validation, prepare a small batch with
the existing `scripts/benchmark_run.py --dataset evaluation/frozen-ai-v1.json`.
Use its normal OpenAI application, zero HTTP retries, concurrency one, request/
token/financial limits and separate fresh digest-bound spending approval. Start
with a representative up-to-$1.00 batch within a proposed up-to-$3.00 evaluation
allowance, subject to fresh available credit/rate/model/pricing confirmation.
No new live manifest or execution grant is made by annotation preparation.

Only claim text reaches the evaluated model; freeze production prompts/model/
retrieval/policy before execution. Retain failures and do not selectively rerun or
tune on final references. Existing scorer exports all original metrics and states
`ai_assisted_human_validated_not_independent_human_gold`, not independent-human gold.
Disclose shared-model/correlated errors, one-owner adjudication, dataset development
exposure, overlapping topics/easy negatives and the small twenty-case sample.


Hash convention: dataset, prompt text, normalized review and original parsed-review
fingerprints use the project's canonical JSON SHA-256 function. They identify
content, not whitespace formatting of the raw JSON file. ZIP hashes are byte-level
SHA-256. Preserve the raw files separately; do not claim canonical digests authenticate
vendor identity, actual context isolation or a human's inspection.

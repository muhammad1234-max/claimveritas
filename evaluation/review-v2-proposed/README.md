# Proposed-version independent review — owner handoff

On 3 December 2026 the owner authorized **fresh blind forms for human review** of
the separate proposal. This is not adoption, completed annotation, a final freeze
or paid execution authorization. Original `evaluation/review-v2/` materials remain
untouched. No reviewer identity, declaration, verdict or evidence has been filled.

Candidate digest (canonical evaluation JSON):
`2093c4b759c135f7e5b3421807f5b862d44f84c839f735c6c71e25f49727fccf`.
Source SHA: `8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.

- Reviewer A: `reviewer_a.json`, or the separate local ZIP
  `artifacts/final-review-v2-proposed/reviewer-a-blind.zip`.
- Reviewer B: `reviewer_b.json`, or the separate local ZIP
  `artifacts/final-review-v2-proposed/reviewer-b-blind.zip`.
- Adjudicator: `adjudicator.json`, after both independent forms are sealed.
- Neutral reviewer instructions: `REVIEWER-GUIDE.md`.

Each ZIP contains only its own blank form, the neutral guide, full frozen source,
common audited allowlist and minimal read-only source helper. It contains no
candidate/proposal JSON, predicted labels, proposed evidence, qualification report,
peer form, model result, key or environment file. Both extracted ZIPs passed the
standard-library-only `python -S scripts/annotation_review.py sections` check and
listed all 347 sections. All three forms passed blank-template validation; completed
form validation/freeze rejects them. Completed human judgments remain **zero**.
Exact archive/entry hashes are in the local packet manifest.

The owner keeps the qualification report and proposal separate from blind packets.
Actual humans must judge suitability/necessity, not merely the mechanical path.
No one signs another review. The team must not edit IDs, wording or metadata after
review: keep the exact candidate digest. If any content changes, create a new version
and obtain fresh independent judgments/reconfirmation under the established policy.
Adoption after qualification is a separate owner decision; do not silently overwrite
the original candidates or reuse old signed forms with a new checksum.

Exact owner-machine commands, from the repository root (not inside a blind packet):

```powershell
$python = '.\backend\.venv\Scripts\python.exe'
$dataset = 'evaluation/proposals/candidates-mh-v2.proposed.json'
& $python scripts/annotation_review.py --dataset $dataset check reviewer_a evaluation/review-v2-proposed/reviewer_a.json
& $python scripts/annotation_review.py --dataset $dataset check reviewer_b evaluation/review-v2-proposed/reviewer_b.json
& $python scripts/evaluate.py compare --dataset $dataset --annotations evaluation/review-v2-proposed/reviewer_a.json evaluation/review-v2-proposed/reviewer_b.json evaluation/review-v2-proposed/adjudicator.json --output artifacts/proposed-v2-comparison.json
& $python scripts/annotation_review.py --dataset $dataset check adjudicator evaluation/review-v2-proposed/adjudicator.json
# Only after genuine completed judgments, adjudication, qualification and owner adoption:
& $python scripts/evaluate.py freeze --dataset $dataset --annotations evaluation/review-v2-proposed/reviewer_a.json evaluation/review-v2-proposed/reviewer_b.json evaluation/review-v2-proposed/adjudicator.json --output evaluation/frozen-proposed-v2.json
& $python scripts/evaluate.py validate --dataset evaluation/frozen-proposed-v2.json
```

Current blank forms deliberately fail the completed commands above. `--blank`
checks template readiness only. The final runner still refuses an unfrozen dataset.

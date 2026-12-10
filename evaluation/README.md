# Benchmark preparation

**Current protocol (2 December):** use the blank forms in `review-v2/`, not the
unchanged legacy forms. See [the current annotation/scoring/budget guide](../docs/g8-benchmark-preparation.md).
All 20 gold labels remain missing. No final frozen benchmark or live benchmark
runner/allocation exists. The cost plan is planning only, permission_to_dispatch=false.

For human handoff, give each reviewer only their own blank form, the
[blind reviewer guide](review-v2/REVIEWER-GUIDE.md) and neutral full source material.
The [owner's handoff checklist](../docs/g8-annotation-handoff.md) contains exact
validation/compare/freeze commands and packet paths. Keep the separate
[multi-hop qualification/draft report](../docs/g8-multihop-qualification.md) out of
blind packets until independent reviews are sealed. No proposed revision is active.

`candidates.json` contains twenty **machine-proposed, unverified** cases in the
proposal's 6 supported / 4 contradicted / 5 multi-hop / 5 insufficient buckets.
Proposed verdicts are suggestions, not human gold. Every positive/negative candidate
has original-text source slices. Absence of an answer needs independent inspection
of the entire subset. Multi-hop is a selection flag, not a verdict. Some targets
can also be retrieved directly: annotators must decide whether following the named
dependency is necessary for interpreting the claim. Do not claim five proven
reasoning-dependent cases before that review.

Process (no review has been completed): the owner assigns two independent people to
`review-v2/reviewer_a.json` and `review-v2/reviewer_b.json`, and a distinct adjudicator
to `review-v2/adjudicator.json`. No identity is assigned by this preparation. Forms omit
proposed labels/evidence to reduce anchoring. Inspect original stored text and the
official source. Supply name/date, verdict, exact section IDs, source rationale,
cross-reference flag and audited occurrence IDs if applicable for every case.
Use occurrence IDs from `review-v2/audited-references.json`, with a maximum of
two reference hops and downward containment between successive occurrences.
The adjudicator records why each disagreement was resolved; both original forms
are retained in the frozen artifact. Names are declarations, not authenticated identities.

The candidate author had access to G7 development probes. Several legal topics
overlap those probes. These are draft candidates, not an independently held-out
benchmark. Human reviewers must flag unsuitable cases for an explicit owner-approved
versioned revision, preserving originals and bucket counts. Do not silently rewrite
cases or force false gold labels to fit their intended buckets.
All prompts and model behavior remain unchanged during these offline runs.
Use `scripts/fixtures/` and the G7 smoke script for development; do not tune using
the benchmark. Record every later prompt change and exploratory rerun.

From the repository root in PowerShell:

```powershell
.\backend\.venv\Scripts\python.exe scripts/evaluate.py validate
# After all three actual human forms are complete; creates a new file exclusively:
.\backend\.venv\Scripts\python.exe scripts/evaluate.py compare --annotations evaluation/review-v2/reviewer_a.json evaluation/review-v2/reviewer_b.json evaluation/review-v2/adjudicator.json --output artifacts/review-comparison.json
.\backend\.venv\Scripts\python.exe scripts/evaluate.py freeze --annotations evaluation/review-v2/reviewer_a.json evaluation/review-v2/reviewer_b.json evaluation/review-v2/adjudicator.json --output evaluation/frozen-v2.json
# Actual cached CPU corpus tools + fixed insufficient mock; unique output directory:
.\backend\.venv\Scripts\python.exe scripts/evaluate.py offline --output artifacts/my-offline-run
```

Freeze preserves annotations and adds a canonical SHA-256. It does not certify the
labels' legal correctness. No frozen final dataset is claimed in G8-A. The offline
runner exports per-case JSON, CSV and Markdown/JSON summaries, including every
failure. Draft runs suppress accuracy, confusion matrix, retrieval@5 and recall.
With an adjudicated frozen input those calculations are available, but remain
**mock-derived** when using the offline command. There is no live command.

Accuracy uses all twenty cases; failed/missing predictions occupy a FAILED column.
Retrieval@5 uses exact canonical IDs in the first initial search, separately from
traversal/retry and model decisions; no automatic ancestor/descendant substitution.
Its denominator is cases with gold evidence, including failed retrievals as misses.
Insufficient recall includes every gold insufficient case. Quote integrity is exact
original slice equality divided by all emitted evidence quotes; no quotes is N/A.
Tool success counts each started source-tool invocation once, treating rejection,
error and unfinished calls as unsuccessful. Review rate uses all cases, with status
counts alongside it. Latency uses wall time including failures; p50/p95 use nearest
rank and report measured/missing counts. Cost stays unknown without complete actual
provider usage and explicit prices. The cost calculator assumes uncached standard
text input/output; it is an estimate, not a provider invoice or spend guard.

The v2 scorer additionally reports conventional exact-ID macro/micro recall,
per-bucket metrics, selective accuracy/coverage, valid abstentions, provider and
budget failures, partial known usage, descriptive Wilson intervals and multi-hop
evidence/assessment coverage. The original >=75% retrieval target remains case
hit@5, separately named from identifier recall. Missing telemetry stays visible.

Read-only final scoring, only after human gold and separately authorized execution:

```powershell
.\backend\.venv\Scripts\python.exe scripts/evaluate.py score --dataset evaluation/frozen-v2.json --records artifacts/saved-run-index.json --output artifacts/new-scoring-output
```

The index is an array of `{id, path, run_id}` entries pointing to saved run JSON
and receipts. Exact input/source binding and local PostgreSQL/G4 validation are
mandatory. No provider is invoked. Outputs are JSON/CSV and JSON/Markdown summary,
with source/model/code/record hashes. There is no live benchmark command. The old
mock command is engineering only; do not execute a final benchmark or claim real
accuracy from scripted assessments.

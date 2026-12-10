# Final human benchmark decisions

**Current selected method, 4 December 2026:** exploratory AI-only references are
adopted/frozen with explicit non-human-validated provenance. Original human methods
and their unmet criteria remain historical, not falsely fulfilled. No more READ
attestations or human annotation cycle is required for this selected exploratory
benchmark. Three exact unapproved manifests and current commands are in
`docs/g8-exploratory-execution.md` (from docs: `g8-exploratory-execution.md`).
Paid execution/results are still pending. Earlier human-freeze or draft-manifest
instructions below are preserved checkpoint context, superseded for this study.

**Latest status, 4 December 2026:** both actual v3 AI review bundles are now
consolidated (34 historical + six fresh judgments); no more reviewer generation
is currently needed. Open `artifacts/ai-review-v3-consolidated/owner-review-all-20.html`
or `docs/g8-v3-final-owner-review.md`, inspect/settle twenty cases, adopt the exact
v3 candidate and validate/freeze. See `g8-v3-consolidation.md`. Original human-only
instructions below are historical, not the current staffing requirement. No READ
approval or reference freeze has been fabricated.

**Current owner-approved alternative, 4 December 2026:** teammates are unavailable.
Use `evaluation/review-ai-v1/README.md` for two blind AI candidates and actual owner
inspection/approval of all twenty cases. This replaces the staffing requirement
for the alternative only; original human forms/instructions below remain historical
and usable. No human-authorship declarations may be fabricated. Candidate adoption,
source qualification, reference freeze and separate spending approval remain required.

The owner approved preparing fresh blind forms for proposed v2 on 3 December.
This is not adoption or completed annotation. No human labels were supplied. The
original candidates and all three `evaluation/review-v2/` forms remain unchanged.

The separate `evaluation/proposals/candidates-mh-v2.proposed.json` is an **unapproved
engineering proposal**, not an evaluation set or human gold. It preserves all
twenty IDs and the 6/4/5/5 selection buckets. Only CV-11–15 wording/evidence hints
change; the changed cases have no proposed verdict, gold or signed annotation.
Parent checksum and exact old/new wording are recorded. No model prompt uses it.

Read `docs/g8-multihop-qualification.md` privately before deciding whether to adopt
this version. The proposed tasks require combining documentation timing/content,
documentation/risk lifecycle, scoped conformity/QMS content, recruitment/profiling
classification, and scoped conformity/documentation examination respectively.
They are stronger than pointer lookups, but genuine necessity and legal correctness
still require independent humans. CV-12 may need only one reference hop from Annex
IV to Article 9; two reference hops are not required to call a task multi-provision.
CV-13 and CV-15 overlap in topic. A correct audited path alone proves no entailment.

The shortest team action sequence is:

1. **Owner/adjudicator:** assign the actual two independent reviewers and third
   adjudicator; distribute the already prepared proposed-v2 A/B blind packets
   separately. Review the exact proposed digest for qualification, without treating
   it as adopted gold. Keep proposed answers, engineering reports and peer forms out.
2. **Reviewer A and reviewer B, independently:** use only the blind form, neutral
   source index and frozen source. Complete all twenty judgments, original spans,
   evidence groups, applicability/compound-claim notes and necessity tests. Do not
   share proposed evidence, this report, predictions or each other's answers.
3. **Adjudicator:** validate both forms, compare disagreements, review the original
   source and complete all twenty adjudications, preserving both original forms.
4. **Owner and team:** after qualification, explicitly adopt or reject the exact
   proposed version. Adoption approval belongs in a separate record, not edits to
   the judged candidate JSON. If copying identical content to an approved filename,
   verify the canonical digest is unchanged; no new blank forms are needed solely
   for a filename change. Changed wording/evidence metadata requires a new version,
   fresh independent judgments/reconfirmation and adjudication under the protocol.
   Do not rebind signed forms automatically. Validate/freeze a new final checksum,
   then request a separately authorized small paid batch. The hosted runner refuses
   unfrozen human gold. Current $3.00 / first $1.00 evaluation figures are proposals.

Run from the repository root in PowerShell. For the current untouched version:

```powershell
$python = '.\backend\.venv\Scripts\python.exe'
& $python scripts/annotation_review.py sections --contains 'technical documentation'
& $python scripts/annotation_review.py source 'EU_2024_1689_OJ_2024_07_12_EN:ART_11_P1'
# Reviewers determine their own original offsets, then check them with --start/--end.
& $python scripts/annotation_review.py check reviewer_a evaluation/review-v2/reviewer_a.json
& $python scripts/annotation_review.py check reviewer_b evaluation/review-v2/reviewer_b.json
& $python scripts/evaluate.py compare --annotations evaluation/review-v2/reviewer_a.json evaluation/review-v2/reviewer_b.json evaluation/review-v2/adjudicator.json --output artifacts/review-comparison.json
& $python scripts/annotation_review.py check adjudicator evaluation/review-v2/adjudicator.json
& $python scripts/evaluate.py freeze --annotations evaluation/review-v2/reviewer_a.json evaluation/review-v2/reviewer_b.json evaluation/review-v2/adjudicator.json --output evaluation/frozen-v2.json
& $python scripts/evaluate.py validate --dataset evaluation/frozen-v2.json
```

Blank forms deliberately fail completed-form validation. `--blank` checks only
structural readiness and must never be reported as completed annotation. Full
instructions: `evaluation/review-v2/REVIEWER-GUIDE.md`.

For an explicitly approved revision, pass `--dataset evaluation/<approved-file>.json`
to **every** command and create a fresh package with
`scripts/evaluate.py annotations --dataset ... --output evaluation/<new-review-dir>`.
Only the individual reviewer JSON and neutral corpus belong in each blind packet;
do not distribute the candidate JSON or engineering qualification material.

Before freezing: 40 real independent judgments; 20 adjudications; distinct actual
reviewers; complete authorship/independence declarations entered by those people;
every cited slice checked; contradictions have positive contrary evidence; no
absence claim inferred from missing retrieval; every multi-hop case passes both
origin-only and target-only sufficiency tests and uses only existing audited paths.
An unsuitable bucket blocks freezing; it is not permission to relabel silently.


## Owner-approved fresh proposed-version forms

Use `evaluation/review-v2-proposed/README.md` for the exact proposed-version
validation/compare/freeze commands, and its neutral `REVIEWER-GUIDE.md` for each
reviewer. New separate A/B ZIPs are under `artifacts/final-review-v2-proposed/`.
Both were checked standalone with Python `-S`, list all 347 sections and contain
only their own blank form, common source/allowlist and neutral helper/instructions.
No candidate answers, peer form, predictions or environment file are included.
All three new templates validate as blank; completed validation/freeze rejects them.
Candidate digest: `2093c4b759c135f7e5b3421807f5b862d44f84c839f735c6c71e25f49727fccf`.
Forty independent judgments/twenty adjudications and a later adoption decision
remain required. Do not distribute this owner report inside blind packets.

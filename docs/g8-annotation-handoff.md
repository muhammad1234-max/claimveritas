# G8 annotation handoff — owner checklist, 2 December 2026

Offline follow-up to accepted benchmark methodology `0d02bae`, on
`codex/g8-benchmark-preparation`. This is preparation, not completed annotation,
a candidate revision, a benchmark result or permission to dispatch a request.

## Materials and separation

- **Blind reviewer guide:** `evaluation/review-v2/REVIEWER-GUIDE.md`.
- **Reviewer A:** `evaluation/review-v2/reviewer_a.json`.
- **Reviewer B:** `evaluation/review-v2/reviewer_b.json`.
- **Adjudicator:** `evaluation/review-v2/adjudicator.json`, released for informed
  adjudication after both independent reviews are sealed.
- **Common neutral material:** the complete frozen source, neutral index/browser
  and all twelve existing audited occurrences. No case-specific evidence hints.
- **Owner/adjudicator only:** `docs/g8-multihop-qualification.md`, including
  unverified draft proposal `MH-draft-2026-12-02-v1`. Keep this report and proposed
  candidate answers/model outputs out of blind packets and provider prompts.

Separate distributable ZIPs are prepared under ignored `artifacts/annotation-handoff/`;
`packet-manifest.json` records their SHA-256 hashes, exact allowlisted entries and
the unchanged source/form pins. Each archive contains **only its own blank form**,
the common guide, complete neutral source and the minimal read-only source helper.
No `candidates.json`, proposed label/span, qualification report, prediction, other
reviewer's form, provider log, environment file or credential is included.
The source helper's `sections`/`source` operations run on standard Python without
the private candidate dataset. Completed-form validation runs on the full project.

| Packet | SHA-256 | Entries |
|---|---|---:|
| `artifacts/annotation-handoff/reviewer-a.zip` | `40aaa2776dc9936b58f9a452d28451345bd10da63edaeb1003d40661c3ba47ef` | 19 |
| `artifacts/annotation-handoff/reviewer-b.zip` | `fb01588077f8f386bcbcf44f414f86333b327d349056546c019914f148f2f060` | 19 |

These archives are local handoff artifacts, not redundant committed source copies.
The tracked guide/helper and original pinned files remain the authoritative inputs.

The owner must distribute the packets separately and keep the wider repository's
candidate/proposal materials private until independent review is sealed. This is
a procedural blind design, not access-control software. Prior access/exposure must
be disclosed; a reviewer who already saw proposed answers should not claim blindness.
Assign real people; no reviewer identity, timestamp, authorship declaration or
judgment has been entered by Codex. Do not send the whole repository as a blind packet.

## Exact local workflow

Run the following in PowerShell from:
`C:\Projects\ClaimVeritas`.
None of these commands calls a provider or executes the benchmark.

### 1. Owner: verify the untouched packets

```powershell
.\backend\.venv\Scripts\python.exe scripts/evaluate.py validate
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py check reviewer_a evaluation/review-v2/reviewer_a.json --blank
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py check reviewer_b evaluation/review-v2/reviewer_b.json --blank
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py check adjudicator evaluation/review-v2/adjudicator.json --blank
```

This proves structural template/source binding **only**. `--blank` must never be
used to approve human completion. It rejects changed templates, including added hints.

### 2. Reviewer A: independent review

Read the blind guide and independently inspect every case/source. If working on
the project machine, edit only this form; a packet recipient edits the same relative
path in their own extracted folder. Preserve UTF-8 and the exact claim/checksum fields.

```powershell
notepad.exe evaluation/review-v2/reviewer_a.json
python -m json.tool evaluation/review-v2/reviewer_a.json > $null
# Full project: complete-review check, with no --blank flag:
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py check reviewer_a evaluation/review-v2/reviewer_a.json
```

Deliver/seal the original independently completed file. Do not look at B's form,
the owner's qualification report, candidate hints or predictions first. On a packet
machine without the full project, submit after JSON syntax checking and have the
owner run the complete-review check before comparison; errors do not authorize
the owner to fill missing judgments or attestations.

### 3. Reviewer B: separate independent review

```powershell
notepad.exe evaluation/review-v2/reviewer_b.json
python -m json.tool evaluation/review-v2/reviewer_b.json > $null
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py check reviewer_b evaluation/review-v2/reviewer_b.json
```

B follows the same source/independence rules without A's responses. Both reviewers
must truthfully complete all twenty judgments and personal declarations themselves.

### 4. Adjudicator: compare, resolve and document

First archive the exact received independent files with SHA-256 hashes and restricted
access; do not overwrite them with a consensus copy. Keep any correction as a new
human-authored revision with an explicit history. The comparison command validates
both complete reviews, requires distinct declared names and retains their original
contents and disagreements. The third file may still be the pending blank adjudicator
form; comparison does not certify adjudication. Output is created exclusively.

```powershell
.\backend\.venv\Scripts\python.exe scripts/evaluate.py compare --annotations evaluation/review-v2/reviewer_a.json evaluation/review-v2/reviewer_b.json evaluation/review-v2/adjudicator.json --output artifacts/independent-review-comparison-v1.json
notepad.exe evaluation/review-v2/adjudicator.json
.\backend\.venv\Scripts\python.exe scripts/annotation_review.py check adjudicator evaluation/review-v2/adjudicator.json
```

The adjudicator reads both reviews and the source, records a final judgment and
rationale on every case, and uses `accept_agreement`, `resolve_disagreement` or
`correct_agreement` as appropriate. `accept_agreement` cannot conceal changed evidence.
Only use `correct_agreement` to correct an actual agreement, rather than hiding an
unresolved disagreement; note any changed verdict, evidence or necessity explicitly.
Use a later actual completion time, distinct name and `completed_independently=false`.
An individual-form check does not validate cross-review identity/timing, adjudication
actions or bucket suitability: final freeze performs those cross-form checks.

### 5. Owner: validate and freeze a qualified final version

**Currently blocked.** Blank judgments, unsuitable category truth or unqualified
multi-hop cases must remain blockers. Never alter human truth to fit a bucket.
Do not run these as a claim that the current file is ready; after actual completion
and qualification, create a previously nonexistent frozen file:

```powershell
.\backend\.venv\Scripts\python.exe scripts/evaluate.py freeze --annotations evaluation/review-v2/reviewer_a.json evaluation/review-v2/reviewer_b.json evaluation/review-v2/adjudicator.json --output evaluation/frozen-v2.json
.\backend\.venv\Scripts\python.exe scripts/evaluate.py validate --dataset evaluation/frozen-v2.json
```

Freeze retains both independent forms, adjudication, disagreements, original dataset
and a new canonical checksum. Existing output is never overwritten. If the owner
approves revised candidates, use the **new version's dataset and fresh form paths**
with `--dataset`, `--annotations` and a new output filename; the current digest-bound
forms cannot silently become judgments of changed claims. See the qualification
report's versioning policy. No paid execution follows automatically from freezing.

## Readiness and remaining human decisions

- [x] Existing twenty claim strings, 6/4/5/5 buckets, original annotations and
  source identifiers remain unchanged; blank packets contain no candidate answers.
- [x] Blind guide, original-text offset helper and exact local commands prepared.
- [x] Separate per-case multi-hop inspection and clearly unverified alternatives;
  no proposed revision activated or independently reviewed edge added.
- [ ] Owner decides whether to retain or approve a separate revision of CV-11–15.
- [ ] Assign two independent reviewers and a distinct adjudicator; disclose exposure.
- [ ] Complete forty independent judgments and twenty adjudications; document
  required groups, conjunctive semantics, scope/absence searches and genuine necessity.
- [ ] Resolve any unsuitable case/category without rewriting originals or forcing gold.
- [ ] Validate/freeze the correct approved version and record its new checksum.

## Next offline engineering steps — proposals only

1. Build a general bounded arbitrary-case runner around existing G5/G3/G4/persistence,
   replacing the literal Article-11-only experiment assumption. Do not implement it
   by weakening normal decomposition or copying any reference answer into prompts.
2. Bind a future experiment to the approved frozen checksum, code/source/model/prompt
   versions, per-case independent allocation and owner authorization. Do not reuse
   historical trial grants or authorize dispatch through the annotation tools.
3. Support actual multi-atomic results (up to five), the chosen one-reformulation MVP
   policy, independently bounded/accounted calls and interruption-safe stop behavior.
   Preserve zero HTTP retries, concurrency one and no fallback/paid tools.
4. Measure actual contexts, configure reviewed token/cost/worker ceilings and capture
   the original-input initial retrieval probe for multi-atomic scoring. Fail closed
   on missing usage, provider/quotation/schema/budget/deadline failure; save partial
   traces without raw rejected output. Never omit necessary legal context to fit.
5. Fake-test success, compound claims, insufficient/conflicting evidence, audited
   multi-hop coverage, G4 rejection, persistence/read-back, pacing and duplicate
   dispatch prevention. Verify frozen/history hashes again before any live proposal.
6. Preregister the final policy and obtain fresh credit/quota evidence and separate
   spending approval for a small qualified batch. No runner or live allocation is
   created in this handoff phase. G8 remains PARTIAL; G9 is not started.

## Verification record

Actual final checks:

- **78 focused tests passed**, zero skips/failures, 17.48 s: annotation helper,
  existing evaluation gates/metrics and read-only PostgreSQL/G4 saved-run checks.
  Includes 16 new helper cases. No completed real form is synthesized or saved.
- All three real files match their exact blank v2 templates. Individual completed
  review checks reject all three. Real compare/freeze invocations reject incomplete
  files and create no output. Existing tests also exercise malformed spans, missing
  declarations, wrong versions, invalid audited paths and missing adjudication.
- Both nineteen-entry ZIPs were extracted to new local directories and independently
  browsed using standard Python with **no private candidate file or installed app
  dependencies**. All 347 source IDs and complete section access passed. Every
  packaged input matches the original file hash; own form only, no answer/proposal files.
- All five exact original claim strings, five reported original spans and both
  connected two-hop chains were checked against the frozen data. The entire existing
  twelve-occurrence allowlist and every original evaluation JSON remain unchanged.
- Ruff lint/format across **153 Python files** and deterministic snapshot validation
  pass. The preceding
  `0d02bae` full default regression remains 603 passed / 133 opt-in skips; it is
  **not claimed as rerun here**. No shared application contract, metric, prompt,
  retrieval, quotation-verification, provider or frontend implementation changed.
- **612 protected files** and all seven frozen full-row database fingerprints/
  migration match the baseline. Historical 598 runs, 555 atomic results, 708 evidence
  spans and 52 reviewer decisions match exactly. README/tmp remain untouched.

Scoped credential checks across eight changed files and all 38 packaged entries
found **zero actual credential matches**; changed-file secret-signature checks
also found zero. Both packets passed neutral index/full-source checks under
`python -S`, with installed site packages disabled. Main live inference remains
false. No completed human form or human-authorship declaration is generated.
No new provider request, benchmark allocation, execution grant, push/CI change or
G9 work. Commit only the verified guide/helper/tests/documentation locally, preserve
README/tmp and historical artifacts, then stop for owner and human-reviewer decisions.

# Actual AI review import — owner adjudication pending

4 December 2026. Accepted parent `fd7ea9d`, branch `codex/g8-ai-assisted-evaluation`.
Both actual submissions were found in `ReviewJsonAI/`. Neither original was edited.
This is an offline import/comparison, not final human approval or benchmark scoring.

## Owner entry points

- **Full readable table, both explanations, exact passages and complete expandable
  source context:** `artifacts/ai-review-import-v1/owner-adjudication.html`.
- Markdown alternative: `artifacts/ai-review-import-v1/owner-adjudication.md`.
- Blank shorthand sheet/instructions: `artifacts/ai-review-import-v1/DECISIONS.txt`.
- Existing canonical comparison: `artifacts/ai-review-import-v1/comparison/`.
- Detailed repair lineage: `artifacts/ai-review-import-v1/mechanical-repairs.json`.
- Received byte hashes/model declarations: `artifacts/ai-review-import-v1/raw-inventory.json`.

The report is entirely local, with no scripts/iframes or inference controls. Its
20 case articles contain 64 source-extracted quote blocks and complete root-context
panels; context is not silently added to either review's evidence groups. An in-app
browser preview was blocked because `file:` is disallowed; no workaround was used
and visual rendering is not claimed. Structural/content validation passed.

## Actual import results

| Check | AI A | AI B |
|---|---|---|
| Received unique IDs / exact unchanged claims | 20 / 20 | 20 / 20 |
| Dataset/source checksum | Match proposed-v2 / frozen original | Match proposed-v2 / frozen original |
| Imported after documented mechanical repairs | 20 | 20 |
| Exact original source spans verified | 39 | 25 |
| Declared provider / model / family | OpenAI / GPT-6.2 / GPT-6 | Google / Gemini / Gemini |
| Distinct declared context IDs | claimveritas-ai-reviewer-a-001 | claimveritas-ai-reviewer-b-001 |
| Submitted completion timestamp | 2026-12-04T15:38:57+05:00 | 2026-12-04T15:44:00+05:00 |

Both declare separate contexts, no peer/application predictions and supplied frozen
sources. Those declarations are preserved as supplied, not independently proved.
Model variants are not precise API identities; confirm the displayed labels/exact
version if available, or record that it was not exposed. A shares the evaluated
GPT-6 family; B reports a different family. Shared data/errors remain possible.

The original prompt fields were null as the import protocol expects. The import
used the prepared role-specific prompt files as the available basis and calculated
canonical hashes. The actual complete conversations/prompts were not supplied;
the owner must confirm unchanged use or provide the actual record before freezing.
This caveat is recorded, not replaced with a fictional provenance statement.

Raw byte SHA-256:

- A: `695b5ab16bfdf1a9e43d0d923509a099cdaf715bdcb179f22185179a9e3567aa`.
- B: `0a3a677b2606f867daa3f0756ce88e10ee252218f94f4c9a3a4b0e70a13d4601`.

The preserved raw copies, mechanically repaired derivatives and checked imports
are separate files. Checked A canonical hash:
`cdf4b954004356780461bc6981b4a060dc7f1e019828b1f1c350f502fd704d70`;
checked B: `20f4aeeae915740b8e4600a5ec4aee39fa2cf03c61f2b001193eead6185bda3c`.
The pending owner form binds these exact checked forms. All its approvals,
inspection flags, owner identity and completion time remain blank.

## Initial errors and mechanical repairs

The initial standard imports correctly stopped on nonconforming evidence-group
arrays (A) and exact-quotation mismatch (B). No failed import was called successful.
There are 77 logged field operations, with all original verdicts, notes, uncertainty,
necessity opinions and declarations unchanged:

1. **46 evidence-group wrappers:** both reviewers used arrays of IDs instead of
   `{section_ids, relation}` objects. The relation was copied only when all cited
   reviewer-labelled spans unambiguously declared the same relation. Membership,
   alternatives and required-premise grouping were preserved. A affected cases:
   CV-01,02,04–16; B: CV-01–15.
2. **25 B quotation restorations (CV-01–15):** the reviewer used normalized
   whitespace/quotation typography. Every selected passage matched uniquely under
   existing G4 harmless-normalization rules; the derivative contains the original
   source slice. No fuzzy/semantic match, fabricated text or new passage was used.
3. **B CV-06, Article 16(c):** start offset 103 was corrected mechanically to 65,
   end 237 unchanged, using the same uniquely selected quotation.
4. **B CV-13:** five occurrences of a duplicated document-prefix token (two span
   IDs and three group IDs) were repaired. The provision suffixes stayed ART_43_P2,
   ANNEX_VI_ITEM_2 and ART_17_P1_POINT_K; the selected quotes verified there.

No unknown passage, missing substantive judgment or unresolved source-span error
remains after these logged repairs. Future corrections must preserve this lineage.

## Candidate dissent versus final-reference validation

A CV-14 explicitly asserts necessary cross-provision reasoning but rejects
**audited graph** qualification (`requires_cross_reference=true`,
`genuine_multi_hop=false`, no path), with a substantive sibling-provision rationale.
The first implementation incorrectly required AI candidates to meet final positive
qualification, preventing this honest dissent from being imported unchanged.

Narrow correction: AI-candidate validation can retain this negative opinion with
its verified separate-premise evidence and explicit rationale, without inventing a
path. Unknown/unreviewed references and invalid source/group checks still fail.
Original human and final owner-reference validation do not enable the exception.
An unqualified multi-hop final case still cannot freeze. Regression tests cover
both candidate preservation and final rejection. Production G3/G4/API/prompts,
scoring equations, trust allowlist and corpus are untouched.

## Comparison and required owner decisions

- Verdict agreement **18/20**; disagreements **CV-03 and CV-16**. This is reviewer
  agreement, not application accuracy.
- Exact span-selection differences: **11 cases**; source-ID-set differences: **9**.
- Required evidence-group differences: **CV-03, CV-14, CV-16**.
- Logical-form differences: **CV-03, CV-10, CV-14**.
- Multi-hop qualification/path disagreement: **CV-14**.
- Identical compared structured fields: **8/20**. All twenty still need human review.

CV-03: A NEEDS_REVIEW versus B SUPPORTED; inspect the Article 10(1) trailing
qualification, supplied Article 10(6)/definition context and exact categorical claim.
CV-16: A CONTRADICTED based on worldwide scope versus B INSUFFICIENT_EVIDENCE for
the unsupported tax obligation; distinguish positive contrary scope evidence from
absence of a tax provision. Do not select a convenient label to fit a bucket.

Both reviewers qualify CV-11/12/13/15. Review required versus merely contextual
premises (especially CV-12), complete qualifications and overlap between CV-13/15.
For CV-14, A rejects an eligible audited link from the decisive Article 6(3)
passage; B uses Article 6(2)→Annex III with Article 6(3) as additional context.
The owner must decide whether that root/context treatment qualifies; no sibling
reference edge can be inferred or added. The full source is provided in the report.

The intended 6/4/5/5 buckets remain provisional. Choosing A for CV-03, CV-14 or
CV-16 conflicts with the current bucket/qualification requirements and needs an
honest resolution or separately approved material version. Original/proposed-v2
candidates remain byte-identical. No revised claim or final verdict was adopted.

## Owner shorthand — decisions are not yet supplied

Reply in chat with case IDs, for example `CV-xx READ A` or `CV-xx READ B`.
`READ` explicitly attests actual inspection of passages and complete relevant
context; A/B adopts that review's complete structured judgment, not just a verdict.
`CV-xx READ CORRECT <verdict> — use A/B evidence; specify changes and rationale`
records an explicit correction; missing choices will not be guessed.
`CV-xx HOLD — reason` or `REJECT` approves nothing and requests clarification/revision.
Examples are syntax only, not suggested decisions. Respond in batches if useful.

Before freeze, confirm actual prompts, separate blind/source-supplied contexts and
model identity precision, approve all twenty cases and adopt the exact candidate
checksum (or request a versioned revision). Only then mechanically populate the
existing owner form, validate and freeze with explicit AI-assisted provenance.

`next-benchmark-plan.json` is planning-only: proposed first cases CV-01/CV-07/CV-17,
up to $1.00 initial batch, up to $3.00 total evaluation, normal existing runner,
zero HTTP retries/concurrency one/current request/token/deadline controls. Selection
is conditional on final frozen labels. No allocation/grant or permission to dispatch.
Fresh account/model/pricing/headroom confirmation and separate spending approval
remain required. No provider request, human decision, freeze, push or CI change.


## Verification record

Focused evaluation/runner/quotation tests passed **152 cases in 26.53 seconds**,
including the two added candidate-negative/final-strict regressions. Ruff lint and
format checks pass. Original submissions still match their saved byte hashes.
Actual owner form remains twenty blank judgments with null inspection/approval
flags; no final reference or adopted dataset was generated. Full regression was
not repeated because production application/retrieval/quotation code is unchanged.
External generation token usage/cost for the received reviews was not supplied and
is unknown; the zero provider-call count refers to this offline import operation.


Final preservation comparison passed: all seven frozen tables, all pre-existing
historical rows and protected artifact files match the pre-import baseline.
Counts remain 705 runs / 668 atomic results / 796 evidence spans / 89 reviews;
migration 0004. A proposed status insert into the archived reviewer README was
caught by the preservation check and removed; that guide was restored byte-for-byte.
Current status belongs in this new report/roadmap, not rewritten packet history.
Saved real web result and historical presentation endpoint both returned HTTP 200;
mode remains mock. Working-tree credential scan: 332 files, zero matching findings.

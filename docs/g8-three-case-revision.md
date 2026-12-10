# G8 three-case revision preparation

4 December 2026. Parent checkpoint `2d2a7b3`, branch
`codex/g8-ai-assisted-evaluation`. Offline data/documentation changes only.

The owner accepted A's old CV-03 NEEDS_REVIEW, CV-16 CONTRADICTED and CV-14
SUPPORTED/non-qualified-multi-hop interpretations **as AI recommendations**.
No independent source inspection, READ declaration, final reference approval or
adoption of new wording was asserted. The limited acceptance is recorded separately
in `evaluation/review-ai-v3-delta/owner-recommendation-acceptance.json`. The old
cases, both raw/checked reviews, disagreements and owner form remain unchanged.

## New candidate version

`evaluation/proposals/candidates-revision-v3.proposed.json` has canonical SHA-256
`2087dc155f92c8830c10a7d3499814918d7a022e5f0bf4d7e2ff84d228fc5b10`.
Use that full 64-character value and the machine-readable packet manifest. The
parent is proposed-v2, canonical SHA
`2093c4b759c135f7e5b3421807f5b862d44f84c839f735c6c71e25f49727fccf`.

Only the following three candidates change. Other seventeen complete case objects
are identical; all twenty retain their intended 6/4/5/5 **selection** structure.
No proposed answer or evidence from an old changed case is carried onto new text.

| Case | Exact new draft | Why |
|---|---|---|
| CV-03 | Whenever training, validation or testing data sets are used to develop a high-risk AI system using techniques that train AI models with data, those data sets must meet the quality criteria in Article 10(2) to (5). | Preserve both data-training applicability and Article 10(1)'s “whenever such data sets are used” qualification. No claim that all three datasets are always mandatory. |
| CV-14 | For high-risk AI systems listed in point 1 of Annex III, where harmonised standards do not exist and common specifications are not available, the required conformity assessment procedure includes periodic audits by the notified body to check that the provider maintains and applies its quality management system. | Combine the Article 43(1) mandatory procedural trigger with Annex VII item 5.3's audit duty. Both groups must be independently qualified as necessary. |
| CV-16 | The Act specifies a minimum score of 95 out of 100 on a benchmark named 'RegulaBench' for high-risk AI systems subject to Article 15. | Scoped, specific unsupported requirement rather than a worldwide-scope assertion contradicted by Article 2. Artificial negative; fresh reviewers may dissent. |

Engineering recommendations are provisionally SUPPORTED / SUPPORTED with two
necessary groups / INSUFFICIENT_EVIDENCE respectively. They are **not** the new AI
reviewers' findings or final gold. No answer is placed in either blind packet.

CV-14's existing audited occurrence is
`4778069883d5557c7f60305da93e4879df54db76ab17c68f3c3d64c32af56e2a`:
ART_43_P1 → ANNEX_VII, with downward containment to ANNEX_VII_ITEM_5_3.
Article 43(1) alone lacks the audit obligation; Annex VII alone lacks the specific
absence-of-standards/common-specifications trigger. The occurrence is the earlier
Annex VII mention in the same **complete** Article 43(1) paragraph; this does not
independently audit its later repeated mention. That granularity/necessity concern
is explicitly exposed for fresh review. No unreviewed edge or inferred sibling
relationship is added. The twelve-occurrence allowlist is unchanged.

CV-16's named benchmark has zero literal matches in the 347 stored sections.
Article 15's complete accuracy/benchmark context is supplied to the owner. Literal
absence alone does not establish a negative legal rule, contradiction, or absence
from out-of-subset law. This easy artificial negative and overlap among the other
multi-hop topics limit benchmark difficulty/generalization. No new corpus is added.

## Handoff and retained review provenance

- Two blind source ZIPs, three claims per reviewer:
  `artifacts/ai-review-v3-delta/ai_reviewer_a-three-case-blind.zip` and B equivalent.
- Copyable prompts/blank fragments/source and dataset bindings:
  `evaluation/review-ai-v3-delta/`. All actual new reviewer metadata remains null.
- Explicit 17-case-per-role carry-forward hashes and unchanged claim/source
  bindings: `carry-forward-manifest.json`, plus original-header historical views
  in the artifact directory. No fictional fresh twenty-case review is created.
- Simplified all-case owner sheet: `docs/g8-proposed-v3-owner-review.md`, or local
  `artifacts/ai-review-v3-delta/owner-review-all-20.html` with full root contexts.
- Six new judgments and actual owner inspection/approval of all twenty are still
  pending. A/B agreements are not automatically approved. CV-10's logical-form
  difference and other evidence-selection differences remain visible.

See `evaluation/review-ai-v3-delta/README.md` for extraction, source-helper commands,
output paths and decision shorthand. Give AI reviewers only their own ZIP and
prompt, never this report or owner recommendations. Prefer different model families.

The existing strict full-form importer intentionally rejects partial fragments
and old forms rebound to v3. No false timestamp/context/checksum was manufactured
to bypass it. Mixed-context consolidation needs a minimal lineage-aware validation
adaptation before freeze; that future step is explicitly not claimed implemented
by this data-only handoff. The original review hashes/metadata will remain evidence.

## Verification

One-off reproducible preparation/QA scripts are saved locally under
`artifacts/ai-review-v3-delta/prepare.py` and `verify.py`; they reuse existing source,
G4, draft validation and annotation routines, with no application change.

- Six focused artifact check groups passed: exact three changes, 34 inherited
  review rows/metadata/hash bindings, two isolated three-case packets, untouched
  source content, incomplete-form rejection, owner no-approval state and audited
  directed path/downward containment.
- Each extracted packet's existing `python -S scripts/annotation_review.py sections`
  independently returned all 347 canonical sections. No installed libraries,
  network, provider or database access is needed by that source browser.
- All forty displayed source blocks pass deterministic G4 offsets; twenty exact
  claims appear once each in the owner sheet. HTML has no scripts, iframes or forms.
  Structural/content validation only; visual browser rendering is not claimed.
- Existing focused AI protocol, evaluation, evaluation-preparation, benchmark-runner
  and G4 quotation tests: **136 passed in 23.25 seconds**. No full-suite repeat;
  accepted comprehensive 786-pass baseline remains historical evidence.
- Working-tree credential scan: 347 files, zero findings. Staged scan: 18 intended
  files, zero findings. All 44 decompressed reviewer-packet members have no local
  credential values or key signatures. Main local live flag is false. The unrelated
  README prefix matches its preserved bytes; its project body matches HEAD.
- Read-only preservation comparison passed against `artifacts/final-mvp-v3-before.json`:
  seven frozen tables unchanged, historical row hashes preserved, all prior
  protected source/artifact/evaluation files unchanged. Database remains 705 runs,
  668 atomic results, 796 spans, 89 reviews; migration `0004_workflow_runs`.
  The initial restricted localhost connection failed with permission denied;
  the same read-only comparison then passed with local-network permission.

No new provider request, paid allocation/grant, freeze, GitHub push or CI change.
Unrelated README prefix, ReviewJsonAI inputs and temporary work remain untouched.
The successful live web/presentation results are preserved; hosted mode is not
enabled. Credential scan and final Git staging results are recorded with the
completion verification.

## Shortest remaining route

Receive two actual three-case responses → source-check and consolidate with the
17 retained pairs and explicit lineage → owner inspects/settles every case and
adopts exact revised dataset → validate/freeze AI-assisted human-validated reference
set → fresh credit/pricing/model/quota confirmation and separate small-batch
execution authorization → run/score all twenty without selective reruns.
First up to $1.00 and total up to $3.00 remain proposals, not permission to spend.

# Three-case AI review handoff — proposed v3

4 December 2026. Preparation only; no reviewer response, source-inspection
attestation, final dataset adoption, frozen reference or paid authorization.

## What changed

Full twenty-case candidate file:
`evaluation/proposals/candidates-revision-v3.proposed.json`.
Canonical dataset SHA-256:
`2087dc155f92c8830c10a7d3499814918d7a022e5f0bf4d7e2ff84d228fc5b10`.
Parent proposed-v2 SHA-256:
`2093c4b759c135f7e5b3421807f5b862d44f84c839f735c6c71e25f49727fccf`.

Only CV-03, CV-14 and CV-16 are revised. All other seventeen candidate objects,
not just their claims, are identical. The 6/4/5/5 **selection buckets** remain;
they are not adopted reference verdicts. Fresh findings may disqualify a case.

The owner's three accepted recommendations concerned the **old wording**.
`owner-recommendation-acceptance.json` records that limited instruction, expressly
without READ/source-inspection or final-reference approval. Neither old review is
relabelled as a review of new wording. All owner form approvals remain null.

## Give each AI only its own ZIP

Use two fresh, separate conversations, preferably different model families.
Do not give either reviewer this directory, the owner sheet, the proposal file,
engineering notes, old reviews, project chat, or the other reviewer's packet.

From `C:\Projects\ClaimVeritas`:

```powershell
Expand-Archive -LiteralPath 'artifacts\ai-review-v3-delta\ai_reviewer_a-three-case-blind.zip' -DestinationPath 'tmp\ai-v3-a'
Expand-Archive -LiteralPath 'artifacts\ai-review-v3-delta\ai_reviewer_b-three-case-blind.zip' -DestinationPath 'tmp\ai-v3-b'
```

Choose unused extraction destinations; do not overwrite an existing conversation
packet. Give reviewer A only its ZIP/files and A's `PROMPT.txt`; give B only its
own files/prompt. Copyable prompts are also in this folder as
`ai_reviewer_a-prompt.txt` and `ai_reviewer_b-prompt.txt`. Upload the complete source
material, not only the three claim strings. Each packet has:

- `claims.json`: exactly CV-03/CV-14/CV-16, no labels or evidence hints.
- Its own blank three-case JSON form, with the **full v3 dataset checksum**.
- All twenty complete frozen root provisions, all 347 canonical section IDs,
  parsed source, original XHTML/provenance and the unchanged twelve audited paths.
- Existing read-only source and G4 span helper. No peer judgment or owner advice.

Inside either extracted folder, these existing helpers use Python standard library:

```powershell
python -S scripts/annotation_review.py sections
python -S scripts/annotation_review.py sections --contains 'your search phrase'
python -S scripts/annotation_review.py source 'EU_2024_1689_OJ_2024_07_12_EN:YOUR_SECTION_ID'
python -S scripts/annotation_review.py source 'EU_2024_1689_OJ_2024_07_12_EN:YOUR_SECTION_ID' --text 'passage independently selected by the reviewer'
```

The last command returns exact original text and Unicode code-point offsets.
Reviewers may leave offsets null for mechanical source matching at import. They
must supply their own verdict, complete selected quote, relationships, groups,
necessity reasoning and uncertainty. Metadata must describe the **actual new**
model/context and supplied sources. Never copy old declarations into a new form.
No paid reviewer call is authorized. Use existing conversations/accounts only
within their applicable limits, or obtain separate paid authorization.

Save the two actual submissions unchanged, for example:

```text
ReviewJsonAI/v3/ai_reviewer_a.json
ReviewJsonAI/v3/ai_reviewer_b.json
```

## Reusing the seventeen historical reviews honestly

`carry-forward-manifest.json` binds each retained case to its exact unchanged
claim, source, original checked review, original row hash and raw submission hash.
The local `artifacts/ai-review-v3-delta/ai_reviewer_*-historical-17.json` files retain
the original seventeen rows and **original header**, including old dataset/context
and time. They are historical views, not new full v3 reviews. No content was
re-decided. Six new AI case judgments, rather than forty, remain necessary.

The existing `ai_review.py import/compare/freeze` CLI deliberately requires complete
twenty-case forms. It rejects these partial fragments and rejects old full forms
against the v3 checksum. Do not work around that by changing old checksums or
claiming all twenty were judged in the fresh context. Once actual fragments are
received, source-check them and consolidate with the explicit carry-forward
lineage. A small lineage-aware import/validation adaptation will be needed before
the existing full-form freeze can consume that mixed-context package; it is **not
implemented or claimed complete in this data-only preparation**. There is no reason
to repeat the unchanged seventeen judgments. No validation/authorship check was
weakened here.

## Owner's one review sheet

Open `artifacts/ai-review-v3-delta/owner-review-all-20.html` in a local browser or
read `docs/g8-proposed-v3-owner-review.md`. It contains all twenty exact claims,
existing AI recommendations and disagreements, forty original source blocks and
plain-English concerns. The HTML also includes complete expandable source context.
Changed cases come first; fresh A/B judgments remain explicitly PENDING.

`CV-XX ADVICE A/B` accepts a recommendation only. `CV-XX HOLD — reason` approves
nothing. Only **after actually inspecting** the passages and complete relevant
context use `CV-XX READ A/B`, selecting the full structured judgment, or
`CV-XX READ CORRECT — verdict; evidence/groups; reason`. These are syntax examples,
not completed decisions. Every final case needs actual owner inspection/approval;
agreement between models does not replace it. Material adoption is a separate
decision, bound to the exact candidate checksum. Do not approve new wording based
on an old review of different wording.

## Shortest remaining path

1. Obtain just the two independent three-case responses with honest new metadata.
2. Mechanically validate their source spans; preserve the 34 unchanged historical
   judgments with explicit batch/context lineage and compare the six new judgments.
3. Owner inspects/settles all twenty final references, including each multi-hop
   premise, and explicitly adopts the candidate version. Resolve any new dissent;
   never force a label to fill a selection bucket.
4. Validate and freeze with provenance
   `ai_assisted_human_validated_not_independent_human_gold`.
5. Fresh credit, model/pricing/quota confirmation and a separate execution approval
   for a small batch, then the remaining cases with the existing runner/scorer.
   First up to $1.00 / total up to $3.00 remain proposals only.

Original reviewers' actual prepared-prompt use, source supply, context separation
and precise model versions still need operator confirmation where not recorded.
The original accepted models were reported as OpenAI GPT-6.2 and Google Gemini;
those labels are not authenticated API model versions. Shared-family/model-data
bias and one-owner validation remain limitations. Nothing here changes production
prompts, retrieval, G4, model configuration, source, embeddings or historical runs.

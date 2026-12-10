# Frozen exploratory AI references — v1

Owner-selected methodology, 4 December 2026. This is **not human-validated gold**.
Original independent-human-v2 and ai-assisted-human-validated-v1 protocols, forms,
reviews, old disagreements and source snapshots are preserved unchanged.

- Protocol: `dual-model-ai-exploratory-v1`.
- Provenance: `ai_annotated_exploratory_not_human_validated`.
- Adopted exact candidate: proposed-v3, SHA
  `2087dc155f92c8830c10a7d3499814918d7a022e5f0bf4d7e2ff84d228fc5b10`.
- Frozen references: `evaluation/frozen-ai-exploratory-v1.json`.
- Benchmark checksum: `2f702fc238a068539d5d65eab9419b53e93d876be24b2f15c4eec4e8c4789c53`.
- Whole frozen-payload digest, including its benchmark checksum:
  `cfa7903fc8f57cfddf1d6e4621ab2b10e0e4eecc125541c5f6117c835908048b`.
  The existing session policy binds this whole-payload value as `dataset_sha256`.

## Reference construction

Retain all forty judgments with original dataset/model/context/time/hash lineage:
34 historical on seventeen unchanged cases, six fresh on CV-03/14/16. The two AI
tracks agree on all twenty verdicts; their 69 G4-checked source spans remain in
the embedded original reviews. Distinct families are **reported**, not authenticated:
A GPT-6.2 throughout; B Gemini historically, Claude on the three revised cases.

The current coding assistant performed source-grounded adjudication, **not a third
independent review**. Exact runtime model identity is not exposed and is recorded
as such. No human identity, READ, source inspection or per-case human approval is
invented. `owner-method-adoption.json` records only the owner's actual instruction
adopting this method/candidate, not a spending grant.

`ai-source-adjudication.json` and `adjudication-decisions.json` document every final
selection. Default: retain A's verified spans/groups with B's disagreements and
uncertainty preserved. Do not union extra gold IDs or select evidence from model
predictions. No benchmark prediction was generated/consulted during adjudication.

- **CV-10:** conjunction: “one-time” and “ends before deployment” are distinct
  assertions, both positively contradicted by Article 9(2)'s continuous lifecycle.
- **CV-12:** Article 11 is contextual, because Annex IV's introduction itself
  identifies Article 11 documentation. Preserve the Article 11 passage as context;
  add the exact Annex IV introduction as context. Necessary groups stay the specific
  Annex IV item 5 and Article 9(2), connected by the existing audited one-hop
  occurrence. Neither establishes the full documentation/lifecycle proposition
  alone. Original three-group/two-hop proposals remain in both review batches.
- **CV-11/13/14/15:** retain the distinct necessary groups and audited paths after
  origin-only/target-only source analysis. CV-14 uses the audited earlier Annex VII
  mention within the same complete Article 43(1) paragraph; no new edge is promoted.

The dataset retains the 6/4/5/5 selection structure and all exact v3 claims. Final
labels: eleven SUPPORTED, four CONTRADICTED, five INSUFFICIENT_EVIDENCE. These are
exploratory AI reference labels, not independent legal truth. Multi-hop qualification
is AI source analysis, not human legal review. No reference change is justified by
an anticipated score; changes after freeze would require a new version and disclosure.

## Validation and limitations

```powershell
.\backend\.venv\Scripts\python.exe scripts/evaluate.py validate --dataset evaluation/frozen-ai-exploratory-v1.json
```

Frozen validation reconstructs all labels from original reviews, explicit AI
adjudication and exact method adoption. Original text/offsets, groups, twelve-edge
allowlist, direction, containment and two-hop bounds remain strict. Original human
protocol validators cannot accept this dataset as human gold. The scorer's legacy
`accuracy` number is explicitly labelled **verdict agreement with AI references**.
No equations/denominators or production prompts/retrieval/G4 are tuned.
Legacy `gold_verdict`/`gold_sections` names remain for scorer compatibility; here
they mean AI reference labels/identifiers, not gold-standard human authorship.

Limitations: correlated/shared-family/training-data bias; coding-assistant exposure;
unauthenticated context/model declarations; one source subset; artificial negatives;
overlapping topics; twenty-case purposive sample. Original independent-human gold
and later actual-owner-source-validation requirements are **unmet**, explicitly
replaced for this exploratory study. Academic/supervisor acceptance is not claimed.

`batch-manifests.json` lists three prepared, unapproved execution manifests. All have
zero request slots consumed and no owner grant. Reference adoption does not spend
credits or enable hosted mode. See `docs/g8-exploratory-execution.md` for the next
separate execution approval and exact bounded commands.

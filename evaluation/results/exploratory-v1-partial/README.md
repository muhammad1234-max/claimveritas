# Actual partial execution — not a completed benchmark

5 December 2026. Evaluated code: `92c499c`. Frozen references:
`evaluation/frozen-ai-exploratory-v1.json`, provenance
`ai_annotated_exploratory_not_human_validated`.

**Two cases attempted, one valid completion, one safety failure, eighteen not
executed.** CV-01 returned SUPPORTED and one G4-verified Article 12 quotation.
CV-07's decomposition returned HTTP 200 but failed original input text/offset
validation. It produced no valid assessed verdict. All execution stopped as
authorized; no failed case was retried and batches 2/3 were never started.

All three grants are closed/nonresumable, main mode is mock, and no contingency
was used. Actual provider accounting: four requests, 1,853 input + 428 output =
2,281 tokens; 239 reasoning tokens are included in output. Standard estimate
$0.007986; conservative usage settlement $0.013545; outstanding/unknown usage zero.
Neither number is a queried invoice or remaining account balance.

`all-20-case-status.json/csv` includes every reference ID and explicitly labels
unexecuted cases; it does not fabricate eighteen provider results. `cases.json/csv`
contains only the two actual scored attempts. `actual-request-receipts.json`
contains sanitized allowlisted usage/latency/diagnostics, not raw rejected output.
Account readiness/grant files, private raw runs/journals and database backup remain
under ignored `artifacts/`, excluded from Git.

`summary.json` is the **unchanged existing scorer**. It retains the frozen twenty-case
denominator: agreement 1/20 (5%), hit@5 2/15 (13.33%), micro recall 2/22 (9.09%),
macro recall 13.33%, insufficient recall 0/5, multi-hop coverage 0/5. Missing cases
are penalized but are **not observed wrong answers**. Both attempted input probes
hit expected evidence; CV-07's probe ran before its workflow decomposition failure.
No insufficient or multi-hop case was executed, so their targets are unmeasured.
Quotation integrity 1/1 and tool success 4/4 are tiny observed samples, not a
completed twenty-case claim. There are nineteen FAILED matrix cells: eighteen
unexecuted plus one actual failure. Safe review routing occurred once; no valid
completed model abstention was produced.

The scorer's usage_unknown_cases=18 and estimated_cost_usd=null reflect missing
twenty-case coverage, not unknown accounting on the four dispatched calls.
`execution-summary.json` reconciles that distinction with known actual receipts.

`report.html` and three SVGs are presentation-ready **PARTIAL / SAFETY STOP**
diagnostics. Captions were added without altering numeric scores. Never present
them as completed benchmark accuracy or human-validated legal accuracy. See
`docs/g8-real-benchmark-partial.md` for target comparisons and remaining uncertainty.

Reproduce read-only charts from these saved numbers, without inference:

```powershell
.\backend\.venv\Scripts\python.exe scripts/render_evaluation.py --dataset evaluation/frozen-ai-exploratory-v1.json --scores evaluation/results/exploratory-v1-partial --output artifacts/reproduced-partial-score
```

Use an unused output directory. The standard renderer states partial coverage;
the committed standalone SVGs also have prominent post-export stop captions.
Frozen references, evaluated production prompts/model/retrieval/G4 and original
reviews were not changed. Any next live execution requires a new owner decision;
these stopped allocations must never be reset or silently replaced.

# Evaluation strategy

> **Update, 2026-12-25.** Users are the general public, there is no legal reviewer, and zoning law is part of the goal. Where this report mentions organisations, a lawyer's sign-off or a review team, follow `13_ZONING_AND_LAND_USE_LAW.md` and `SUPERVISOR_REPORT.md` instead.

No benchmark has been run. This is the plan. Ten example cases are in `sample_evaluation_cases.json`.

## Target set: 120 claims

| Category | Claims |
|---|---:|
| Supported | 20 |
| Direct contradiction, general | 8 |
| Wrong floor count | 8 |
| Wrong plot | 8 |
| Wrong unit size or price | 12 |
| Wrong location | 6 |
| Wrong developer | 6 |
| Same or similar project names | 8 |
| Ambiguous identity | 6 |
| Missing approval, evidence unavailable | 10 |
| Outside jurisdiction | 6 |
| Historical claims and later revisions | 6 |
| Several documents needed | 6 |
| Misleading advertisement text | 4 |
| OCR damage | 3 |
| Conflicts inside or between official records | 3 |

At least 40 percent must be cases where the right answer is to abstain or flag. Otherwise the system is rewarded for guessing.

## Where claims come from

- True statements taken from human-verified fields.
- **Synthetic alterations** of one field at a time, stored with `origin: synthetic`. Use an invented firm name when testing a wrong developer. Never publish these as claims made by a real developer.
- Real advertisements only with permission or with names removed, and never described as wrongdoing.

## Preventing leakage

- Split by **site**, not by claim. All names, revisions and phases on one plot go to one side. Globe Residency-V and Naya Nazimabad Apartment-8 must stay together.
- Keep a builder's near-identical phases together.
- Proposed split: 40 development, 80 held out. Freeze by hash before tuning. The six projects used as sample records and the 12 used for OCR scoring are development only.
- Prompts and rules may use only development projects. Log each held-out run.

## Labels

Two people label each case without seeing the system output. A third settles differences. Legal claims need a Pakistani lawyer. **Labels made by an AI, including mine in this phase, are drafts and not legal ground truth.**

Format: `case_id, site_group, split, origin, claim, claim_type, as_of, expected_verdict, expected_flags, evidence[{sha256, page, quote, bbox}], rationale, annotators, agreement, legal_review`.

## Metrics

| Area | Metric | First gate |
|---|---|---|
| OCR | Character error rate on 20 transcribed pages | Report only |
| Fields | Exact match, wrong value and missing, by field | Wrong value at most 1 percent after cross-check |
| Tables | Row exact match, total check | Report, then set |
| Matching | Precision and recall on 200 pairs | Precision at least 0.99 for automatic links |
| Retrieval | Recall at 5 and 10 | Report, then set |
| Citations | Quote found exactly in source | 100 percent, enforced by code |
| Verdict | Accuracy, macro F1, per class | Report with counts and intervals |
| Abstention | Recall on insufficient evidence | At least 0.95 |
| **Harm** | **False accusation rate:** supported or unknown claims marked contradicted | 0 in the held-out set, with the count shown |
| Operations | Review rate, latency, model calls and tokens per case | Within free quota |

Gates are proposals. With 80 held-out cases, zero errors still allows a true error rate of about 4 percent (rule of three), so do not advertise a percentage.

Evaluate the **live free configuration**. The current published scores come from a different provider.

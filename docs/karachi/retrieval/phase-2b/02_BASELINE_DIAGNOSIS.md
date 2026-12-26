# Where Phase 2A loses the right provision

## The baseline is the one that was reported

The Phase 2A search was run again on the same corpus, index, questions and labels. All 220 development questions gave the same provisions in the same order and the same status, and the check of the index found no problem. Its files and results were not changed.

But the reported 80% (provision in the first five) is not what a new question gets. The list of legal terms was written after reading the development questions. Measured [as unseen](09_BENCHMARK_METHOD.md):

| Phase 2A | Law in first 5 | Provision in first 5 | Points in first 10 | MRR |
|---|---|---|---|---|
| As reported, development | 94.0% | 80.2% | 88.8% | 0.661 |
| With the cleaned list (33 patterns out) | 91.0% | 73.7% | 84.0% | 0.626 |
| **As unseen** | **70.7%** | **46.7%** | **56.2%** | **0.370** |
| Without the list | 64.7% | 45.5% | 51.8% | 0.346 |
| Held-out questions in Phase 2A | | 45% | | |

So one hand-written list explains 33 points on development questions. This was the main cause of the poor held-out result.

## The list of terms

97 topics with 391 patterns. Every pattern was classified by a program, and the result is in [terminology_audit.json](../../../../data/karachi/retrieval/terminology_audit.json).

| Class | Patterns |
|---|---|
| General legal terms | 160 |
| Everyday words | 65 |
| Urdu | 53 |
| Fits one development question only and no law text | 33 |
| Roman Urdu | 31 |
| Broad word patterns | 30 |
| Abbreviations | 19 |

151 patterns fit exactly one development question, and 154 fit none. The cleaned list leaves out the 33 of the fourth class. The law words of 58 topics contain a phrase that stands in a law. The others were written freely.

## Stage by stage

183 legal points in 167 questions, Phase 2A as unseen:

| What happened | Points | Share |
|---|---|---|
| In the first five | 80 | 44% |
| Sixth to tenth | 19 | 10% |
| **No search had it in its first fifty** | **51** | **28%** |
| A search had it, and another provision of the same law came higher | 17 | 9% |
| A search had it, and joining placed it below ten | 16 | 9% |
| Not in the corpus, or not allowed as a result | 0 | |

| Points found among the first | 10 | 20 | 50 | 100 |
|---|---|---|---|---|
| All searches together | 60.7% | 66.1% | 72.1% | 72.1% |
| Words | 35.5% | | 47.5% | |
| Meaning | 43.2% | | 54.6% | |

**The ceiling.** Each search keeps 50 provisions, so a perfect ranking could reach 72%. More than half of what is missing from the first ten was never found, and no ranking can repair that. This is why Phase 2B starts with better search words.

**By language.** No search found 48% of the points for Roman Urdu and 55% for Urdu, but 22% for English. The laws are in English, and the small embedding model connects the languages only loosely.

**By subject.** The largest losses are possession and disputes (4 of 20 found), title and records (3 of 12) and special areas (1 of 10). Tenancy is best with 22 of 36.

## References and amendments

Of the 84 points missed by the first ten, following references brought back 5. The reasons:

* A reference helps only if the provision at its other end was found. When the first results come from the wrong law, their references stay in the wrong law.
* Only 9,020 of 19,416 recorded references could be tied to a provision in Phase 2A.
* Two steps with 200 provisions would reach 13 of the 66 points that an early version of Phase 2B missed, but with 160 extra provisions for each question. That is noise.

Two changes follow from this. How often other provisions refer to a provision is now a signal, and the neighbours of the first three results are added for reading. See [the page on laws first](03_HIERARCHY_AND_WORDING.md).

Details for each question are in [diagnosis.json](../../../../data/karachi/retrieval/results/phase-2b/diagnosis.json).

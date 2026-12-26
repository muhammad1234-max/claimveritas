# What a result says about itself

Phase 2A said `RELEVANT_EVIDENCE_FOUND` when two kinds of search agreed. That is wrong for half of the questions: two searches can agree on a provision that does not fit. Phase 2B replaces this one word by separate statements.

| Statement | Values |
|---|---|
| `retrieval_status` | Candidates found, or nothing found |
| `evidence_assessment` | `NAMED_BY_THE_QUESTION`, `LIKELY_RELEVANT`, `POSSIBLY_RELEVANT`, `INSUFFICIENT`, `OUTSIDE_COLLECTION` |
| `jurisdiction_status` | See [area rules](05_JURISDICTION.md), and whether the area matters for these results |
| `version_status` | Whether the shown text is known to be current. Usually it is not confirmed |
| `quotation_status` | Whether the words match the stored source, or come from an unchecked scan |
| `answer_generation_allowed` | Always `false`. The type accepts no other value |
| `missing_facts`, `warnings`, `reason_codes` | What to ask, what to watch, and which rule decided |

There is no percentage and no confidence number. `LIKELY_RELEVANT` means that a passage probably deals with the question. It does not mean that the law is complete, current or applies to the person.

## The rule

1. A question for a prediction, a price or a place outside Karachi is outside the collection.
2. A provision that the question names is shown as named.
3. Six facts about the results give one value: the best and the first score of the reranker, the lead over the next results, the closeness of meaning, the agreement of the searches, and whether the topic is known. Two limits turn the value into likely, possible or insufficient.
4. If the reranker did not run, the result is at most possible.

The value was fitted on development questions as unseen and on 20 made-up questions that the laws cannot answer. The reranker carries most of the weight and agreement little (0.18 of about 1.9), so the old rule was not only too generous. It looked at the wrong thing.

## Measured

"Right" means that a labelled provision is in the first five. 188 development questions, each judged by a rule that was fitted without its group.

| | Phase 2A | Phase 2B |
|---|---|---|
| Said to be relevant | 148 (79%) | 89 (47%) |
| Of these wrong | **50%** (42 to 58) | **16%** (9 to 24) |
| Right evidence that is held back as only possible or less | 5% | 28% |
| Right evidence called insufficient | | 13% |
| 21 questions without an answer in the laws, called relevant | 1 | 1 |
| 20 new hard questions without an answer, called relevant | 9 | 1 |

By language, 2B: English 12 wrong of 76, Roman Urdu 1 of 8, Urdu 1 of 5. The last two are too few to say anything.

## It does not hold on the old held-out questions

After freezing, both systems ran once on the 43 old held-out questions:

| | Phase 2A | Phase 2B |
|---|---|---|
| Said to be relevant | 36 | 22 |
| Of these wrong | 61% (44 to 78) | **59%** (36 to 77) |
| The same, only questions with a labelled provision | 15 of 29 | 7 of 16 |
| 12 questions without a labelled provision, called relevant | 7 | 6 |
| Right evidence held back | 0% | 47% |

**So the gain on development questions did not carry over.** The check says relevant less often, but when it says so it is not clearly more often right. Some of this comes from the labels: these are the older, narrower labels of Phase 1B, and six of the twelve questions without a provision are not marked as unsupported. That does not explain all of it. `LIKELY_RELEVANT` must be read as "worth opening" and never as a gate for an answer. The rule was not changed after this result.

**The target of less than 5% is not reached.** A stricter limit does not get there:

| Precision wanted while fitting | Said to be relevant | Of these wrong | Right evidence held back |
|---|---|---|---|
| 0.80 | 104 | 17% | 17% |
| **0.85, chosen** | 89 | 16% | 28% |
| 0.90 | 45 | 16% | 63% |
| 0.95 | 12 | 25% | 91% |

A stricter limit only throws away right results. With 0.80 more is kept, but four of the 20 new questions without an answer were then called relevant instead of one. More labelled questions are needed, not a stricter rule. The limit was chosen by looking at this table, so the 16% may be slightly too good.

Some of the "wrong" cases can be right: a provision that nobody labelled counts as wrong. A lawyer should read the 14 cases.

**Recognising questions outside the laws** is still weak. The fixed rules caught 15 of 21 in the development set, but only 5 of 40 new ones. They were written with the first group in view. Most of the others are stopped by the value of the results.

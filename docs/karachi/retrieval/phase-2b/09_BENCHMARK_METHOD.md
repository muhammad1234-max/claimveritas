# How the benchmark works, and what it cannot show

## Parts

| Part | Questions | Use |
|---|---|---|
| Development | 220: 32 exact lookups, 188 natural, 167 with labels | Every choice |
| Calibration | The same natural questions in folds, and 20 questions that the collection cannot support | The evidence check |
| Diagnostic | 43 from the Phase 1B bank, 31 with labels | Once, after freezing. **Not fresh**: Phase 2A already used it |
| Blind | 0 | Waits for independent people. See [12](12_QUESTION_COLLECTION.md) |

All labels were made by an AI. No lawyer has reviewed them. The numbers show agreement with the labels, not legal correctness. No label was changed in this phase.

## Folds

Questions that share an expected provision always stay in one group: 96 groups, the largest with 14 questions. Five folds are made from whole groups. The weights used for a question never saw its group.

## "As unseen"

The topic list of Phase 2A was written after reading the development questions, so results with it are too good. An "as unseen" result removes, for each question, every pattern that fits only this question or its group. What stays would have been in the list anyway.

There is a check on this idea. Phase 2A scored 80% (first five) on development questions and 45% on 31 held-out questions. As unseen it scores 47% on development questions. So "as unseen" predicts new questions much better than the plain number. It is still an estimate: the law words of a topic were also written by someone who had seen the questions.

## What counts as right

One evidence group is one legal point, and any provision in it settles the point. *Provision hit at 5* asks whether any labelled provision is in the first five. *Recall at 10* counts legal points in the first ten. *Candidate recall* counts points anywhere among the first 20, 50 or 100. Intervals are 95% bootstrap intervals over questions.

With 167 questions a difference below about 6 points in hit at 5 can be chance.

## Rules that were kept

No question, id or expected provision is an input of the search. There is no table from question to section. Settings with several choices were compared on development questions only, and all comparisons are kept, also those that did not help. The diagnostic set gives totals only: no question, id or failure is printed or stored.

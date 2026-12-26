# What still goes wrong

183 legal points in 167 development questions, as unseen:

| What happened | Phase 2A | Phase 2B |
|---|---|---|
| In the first five | 80 (44%) | 105 (57%) |
| Sixth to tenth | 19 | 11 |
| No search had it in its first fifty | 51 | 30 |
| Right law, another provision came higher | 17 | 16 |
| A search had it, joining placed it below ten | 16 | 21 |
| Points that any search had in its first 50 (the ceiling) | 72% | 83% |
| Missed by the ranked results shown, but brought in by references or neighbours | 5 of 84 | 7 of 67 |

On the old held-out questions a right provision is in the first five for 17 of 31, so 14 still fail.

**The evidence check is the most serious failure.** On those questions it was wrong in 59% of the cases where it said likely relevant. See [evidence](07_EVIDENCE_SUFFICIENCY.md).

## Why the remaining points are lost

**Words are far apart.** "They sealed my shop" and the text of a law on sealing share few words, and the small model does not connect them. The dictionary and the topic list repair this only where somebody has thought of the word. This is the largest group.

**The neighbour comes first.** The right law is there, but a similar section stands higher. The neighbours of the first three results are now added for reading, which helps a reader and does not change the score.

**Tables.** Floors, setbacks and fees stand in tables of scanned regulations. A row has few words and many numbers. The new wording for table rows did not help enough to embed again.

**The area is not known.** Many people do not know if their land belongs to a cantonment, DHA or SBCA. The result asks, and shows laws of several areas until then.

**Subjects.** Title and records, sale and registration, and special areas stay weak. They also have few questions, so their numbers move a lot.

**A provincial law can come first for a cantonment.** The source registry records the Sindh Building Control Ordinance for all of Sindh, so the area rules do not leave it out for a cantonment. In [demonstration 9](14_DEMONSTRATIONS.md) it stands above the Cantonments Act. A lawyer has to say where it applies.

**Topics that the old list knew.** On development questions with the whole old list, Phase 2B finds 11 that Phase 2A missed and loses 19 that Phase 2A found. Phase 2A was fitted to exactly these questions, so this was expected, but some of the 19 are real losses.

## The labels are part of the uncertainty

An expected provision is what an AI thought was right. Sometimes the first result also answers the question, but nobody labelled it. This makes the search look worse, and the opposite can happen too. No label was changed in this phase, even where a label looked wrong.

## Things that were tried and did not help

* Choosing the best laws first
* New wording of the index
* Words taken from the nearest passages of the laws
* The reranker over 20 instead of 10 candidates
* A fixed number of provisions for each law
* Keeping the first two results of every search

All are measured and can be run again. See [ranking](06_RANKING_EXPERIMENTS.md) and [laws first](03_HIERARCHY_AND_WORDING.md).

## Limits that did not change

No lawyer has checked the corpus, the labels or the results. Many regulations come from unchecked scans. The Finance Act, 2026 cannot be searched. No provision is confirmed as current law.

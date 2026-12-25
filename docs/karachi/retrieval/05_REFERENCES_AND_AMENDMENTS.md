# References, changes and dates

## References

The search starts from the first 5 provisions that are not judgments and follows only `RESOLVED` references. It adds at most 12 provisions.

| Relation | Weight | Example of the words |
|---|---|---|
| Exception | 5.0 | "nothing in section 4 shall apply" |
| Overrides | 4.5 | "notwithstanding anything in section 7" |
| Subject to | 4.0 | "subject to section 5" |
| Requires a procedure | 3.0 | "in accordance with section 14" |
| Defines | 3.0 | "as defined in section 2" |
| Implements | 2.0 | "under section 21" |
| Mentions | 1.0 | "section 9" |

A reference that points to the found provision counts 0.6 of one that leaves it, and a second step counts 0.4. The weights are a judgement, not a measurement.

Each added provision keeps the whole path: source, target, relation, direction, exact words, page, how it was resolved, and that software read it. Weak scans and provisions for other territories are never added. An unresolved reference appears in its own list and is never shown as verified.

## Changes to a law

The package shows for each provision:

- the recorded changes in held amending laws, with their words, page and printed date;
- known amending laws that the stored copy does not mention;
- whether the chain of changes is known to be incomplete.

Nothing is applied to the text. The search does not say when a change took effect and never says that a text is in force today. When stored copies of one provision differ, both are named and the status becomes `CONFLICTING_SOURCES` if it is the first result.

Amending laws rank lower, because the changed law is usually wanted. When a question asks about a change, they do not. Historical laws rank lower unless the question names a past year. Then they rank higher, and the status is `SOURCE_VERSION_UNCERTAIN`.

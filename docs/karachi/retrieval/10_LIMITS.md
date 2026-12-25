# Limits and what can go wrong

## The law itself

- No lawyer has reviewed the corpus, the question labels or the results.
- No provision is confirmed as current law. The package says so each time.
- The Finance Act, 2026 cannot be read by the search. Tax and stamp rates must be checked elsewhere.
- Building sizes, setbacks and fees come mostly from scans that nobody has compared with the page. They are shown, but cannot be quoted.
- Older Supreme Court judgments are missing.
- Inheritance shares under personal law are mostly not written in statutes, so the status is partial.

## The search

- The list of legal terms carries much of the quality. A question in words that the list does not know depends on the small model, which is weaker, above all in Urdu.
- A question about one law can bring a similar provision of another law or area to the top. The area is shown with each result.
- References help only where Phase 1B resolved them. 9,261 of 19,416 name no held provision.
- The status is a rule about the search. `RELEVANT_EVIDENCE_FOUND` does not mean that the evidence is complete or that it fits the case.

## The measurements

- The labels were written by an AI and checked by software. They show whether the search finds what the labels expect, not whether the law is right.
- The term list and the limits rules were written after reading the development questions. Development results are therefore too good. The held-out result is the one to believe, and it rests on few questions.
- The held-out questions come from the same author as the development questions. Real users will write differently.
- Times were measured on one old laptop with one user.

## Running it

- Text and vectors of the corpus stay on this computer. Nothing about them is in Git.
- The word lists are held in the memory of each server process.
- A new dataset needs a new import, build and check. The old index answers until then.

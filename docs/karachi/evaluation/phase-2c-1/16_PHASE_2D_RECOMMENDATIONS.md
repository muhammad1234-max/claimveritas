# Advice for Phase 2D

> The answer key was written by an AI and no lawyer has checked it. The evidence roles of this audit were made by an AI as well. All rates show agreement with the key and not legal correctness. Ranges are 95% intervals.

Nothing here has been started. The 150 questions are development questions from now on.

## Order of work

1. **First: record more and choose the section inside the law.** Keep all 50 places of each search in the trace. Then test a search in two steps, first the law and then its sections, with a limit on the advantage of long sections. 47 of 82 misses had a right law in the first five and a wrong section. This is the largest measured group, and the work needs no outside service.
2. **Second: joining and reranking.** Let the reranker see all 20 candidates and keep the best results of each search. Up to 39 misses are within reach, and this cannot reach 80% alone.
3. **Third: question rewriting by a language model, as an experiment.** The added vocabulary was the strongest single search, so better legal words are a sound idea. No test shows yet that a model does this well. Compare it with the present word list and set the stop rule first.

This differs from the Phase 2C advice, which put rewriting first. That advice rested on 43 candidate failures, and this number is only an upper value.

## Not now

- **Translation:** Urdu and Roman Urdu did not do worse than English.
- **More law:** 128 of 140 questions have every required point in the corpus. Repair the unclear 2023 amendment scan when time allows.
- **Answer writing and public use:** not before a new test passes.

## Also needed

- Set the limit of the "relevant" statement for each language.
- Replace the authority signal by a question about the fact that is missing.
- Store the text of missing facts and warnings, so that a test can judge them.

## The next test

- At least 150 questions **written by people**, some of them from real residents, with nobody on the project reading them first.
- Answers checked by a lawyer, with a role for each provision: required, one of several, or optional.
- At least 73 cases where the search must stay silent. With no error in 73, the upper end of the interval is just under 5%.
- Every rule and the scoring code sealed before the questions arrive.
- The same scenarios in all three languages, if languages are to be compared.

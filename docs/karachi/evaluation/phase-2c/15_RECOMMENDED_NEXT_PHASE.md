# Advice for the next phase

Nothing here has been started.

**Goal: repair how the search finds provisions, before any answer-writing model.** Work in this order, because each step has the evidence of this test:

1. **Everyday words to legal words** (43 of 82 misses). Let a small language model rewrite the question into legal terms, and compare it with the present word list. This needs a decision from Threems on sending development questions to a free service, or a model that runs on this computer.
2. **Provisions that come up for everything** (12 provisions fill 37.6% of the first places). Test lower priors, and split very long sections into their parts.
3. **Search in two steps.** The right law is in the first ten for 83.0%. Choose laws first and then search inside them.
4. **Joining** (18 misses). Keep the best results of each single search in the list for the reranker.
5. **Complete evidence.** Return the group of provisions that belong together, such as the rule, its exception and the procedure.

Do not add more law first, and do not repair the evidence statement before the search itself is better.

## Tests

- These 150 questions can become development questions now. They cannot give an independent result again.
- The next blind set should have at least 150 questions **written by people** and answers checked by a lawyer. For the claim of fewer than 5% false statements, it needs at least 73 cases where the search should stay silent.
- Ask a lawyer first to check the 114 questions on the review list, above all which cited provisions are necessary and which are extra.
- Set a stop rule before the work begins, for example: no model trial until a blind set has the lower end of the interval above 60%, and no public trial below 80%.

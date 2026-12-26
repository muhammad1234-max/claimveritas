# Evaluation protocol

The complete protocol is [evaluation_protocol.json](evaluation_protocol.json). It was sealed before the mapping and before the run. The main rules:

- One official run of the frozen Phase 2B settings `67a7efd076d70437`, shuffled with a fixed seed, 60 seconds for each question, no second try.
- A result counts when it is a cited provision or a numbered part of it. A neighbour, a similar text or the same number in another law does not count.
- Every cited main provision is required. The key does not say which are alternatives, so complete evidence and recall are strict.
- A target is passed only if the whole 95% interval meets it.
- The Phase 2A settings were run on the same questions after the official results were sealed, for one comparison.

| Population | Questions |
|---|---|
| A. All | 150 |
| B. Can be answered with limits | 80 |
| C. Has a cited provision that the search can return (main measure) | 135 |
| D. As C, with every reference to law mapped | 126 |
| E. Should ask first | 52 |
| F. Should check the current source | 12 |
| G. Should decline or refer | 6 |
| H. Has an uncertain mapping | 8 |
| I. Cites something that is not held | 4 |
| End to end | 138 |

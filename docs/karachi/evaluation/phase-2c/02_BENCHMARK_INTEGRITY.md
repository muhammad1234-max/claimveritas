# Integrity of the benchmark

> The answer key is a draft written by an AI. No lawyer has reviewed it. All numbers show agreement with that key and not legal correctness. Ranges are 95% intervals.

| Check | Result |
|---|---|
| Questions | 150, with 50 in each language, no format problem |
| Search committed before the files arrived | Yes, about seven hours earlier (commit `4c8e19b1`) |
| Order | Freeze, protocol, mapping, run, seal, scoring |
| Data that the search received | Question text only |
| Private folder during the run | Closed by access rights and by a guard in the program |
| Attempts to read other private files or to use the network during the run | 0 |
| Outcomes | 150 answered, 0 errors, 0 timeouts, 0 interruptions |
| Frozen files after the run | Unchanged |
| Older questions with the same words | 0 |
| Older questions close in meaning | 8 pairs, 4 questions |

Without the 4 close questions the main result is 37.9% (50/132), 30.1% to 46.4%.

## Limits of the isolation

- The questions file, with topic and draft issue, was displayed to the assistant that built this evaluation, before the protocol was written. It was also displayed to the assistant that coordinates the project. The key was not displayed to either before the results were sealed.
- The search could not be shaped by this, because it was committed earlier and ran from a hashed copy. The evaluation tools were written after the questions had been displayed.
- Law names and section numbers of the key were listed without question numbers to build the mapping.
- Both files were uploaded to the private project chat, so they are not only on the local disk.
- The key is AI-made, and an AI also wrote the search. They may share the same mistakes.
- **These 150 questions are now used.** Later results on them are not independent.

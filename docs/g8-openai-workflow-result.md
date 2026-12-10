# First complete OpenAI workflow attempt — stopped at decomposition, 2 December 2026

Owner explicitly authorized one live execution of allocation
`openai-art11-workflow-v2`, UUID `5ebad174-3844-44e3-bee1-ccbf48f2fce7`,
manifest SHA-256 `a7ea30fb1608ad8fed2bdb34219b2c114f76402351f3315e53cfd2448ed4a892`.
Verified code checkpoint `edee5ba`. No implementation, prompt, schema, model,
deadline, pacing or financial limit was changed for execution.

## Preflight and authorization

Identity/digest, code/request/source bindings, hosted mode, ignored local key,
offline main flag, unused allocation and run UUID passed. Docker was initially
stopped; started the existing Desktop engine and database without pulling images
or deleting volumes, then verified PostgreSQL, cached CPU embeddings, G3/G4
dependencies and all seven frozen database fingerprints before admission.

Owner freshly confirmed sufficient credit, daily headroom, model access, unchanged
pricing and no other intentional account requests. Exact remaining balances were
not supplied. The grant records confirmed minimums ($0.20, 40,392 daily tokens,
four requests), not invented exact balances. `owner-confirmation.json` states
these semantics and the confirmation recording time. Approval is bound to the
exact manifest and consumed before DB admission/worker startup.

## Actual outcome

**The complete experiment failed safely; all three stages did not complete.**
One decomposition request was sent. HTTP succeeded, but the client did not accept
the returned decomposition. No later request or local evidence stage occurred.

| Stage | HTTP | Input | Output | Reasoning (included in output) | Cached input | Request latency |
|---|---:|---:|---:|---:|---:|---:|
| Decomposition | 200 | 191 | 393 | 319 | 0 | 11,125 ms |
| Evidence selection | Not sent | — | — | — | — | — |
| Assessment | Not sent | — | — | — | — | — |

Provider totals are internally consistent: 191 + 393 = **584 tokens**. Reasoning
is not added again. Total persisted run duration **16,015 ms**, including local
startup/finalization. Hosted provenance is recorded correctly, without serialized
`mock_scenario`. No hidden reasoning content, raw response, failed output or
authorization headers were saved or displayed.

The recorded workflow error is **`model_output_invalid`**; request outcome status
is failed and a terminal stop record exists. Usage validation completed, so the
rejection occurred in response/output validation or the subsequent one-unambiguous-
claim profile check. The audit collapses these failures into a generic category;
it cannot establish whether schema/Pydantic, response envelope/model/tier, multiple
claims or ambiguity caused the rejection. Multiple atomic claims under the normal
G5 prompt are possible, but **not confirmed**. Do not present a hypothesis as a
diagnosis. Rejected output was not retained, and no additional API retrieval was
attempted. This limits diagnosis and needs separate offline review before another
live experiment; no fix or new trial was attempted here.

## Retrieval, citations and verdict

G3 hybrid retrieval and audited traversal were **not reached**: no tool calls or
retrieval attempts are recorded. G4 quotation verification, evidence selection
and assessment were **not reached**. No evidence or supporting citations exist.

The database's **NEEDS_REVIEW** is deterministic failure routing, not a model's
legal assessment. The fallback claim text/offsets in failed-run metadata describe
the original user input and must not be mistaken for accepted model decomposition.
There is no model verdict about the Article 11 claim.

## Cost, constraints and persistence

Estimated standard uncached cost: **$0.004312** (191 × $2/M + 393 × $10/M).
Conservative recorded cost: **$0.004885** (input $5/M, output $10/M), below the
approved **$0.20** total allocation. The first request reserved $0.018685; an
allocation/reservation is not an invoice. These estimates use provider token
counts, not the proxy estimate, and do not constitute a billing receipt.
[Published pricing](https://developers.openai.com/api/docs/pricing).

Input 191 < 1,689 reserved byte/framing bound < 2,048 ceiling; output 393 < 1,024.
Request 11.125 s < 45 s and run 16.015 s < 360 s. Exactly **one request**, zero HTTP
or graph retries, no fallback. With only one response there was no second dispatch
and no 65-second spacing interval to exercise. Remaining request slots are not
permission to resume: the allocation stays consumed/nonresumable.

PostgreSQL contains one failed run and one fallback atomic result, with zero
evidence rows. The execution result, saved receipt and read-only retrieval agree.
Both live read-back checks pass; the stored status is failed, not a successful
three-stage verification. No source/corpus, embedding or reference row was changed.

All seven frozen table hashes/migration match pre-run. Manifest/code/source bindings,
all 82 historical artifact/README hashes and both preserved v1 draft hashes match.
Credential scan of 12 local allocation/output files found no actual key value.
Main application live flag remains false, README/tmp preserved. No Groq calls,
additional OpenAI requests, benchmark, GitHub push, CI change or G9 work occurred.

Stop for owner review. The original allocation/approval/results are retained;
do not reset, retry, switch models or create an automatic replacement experiment.

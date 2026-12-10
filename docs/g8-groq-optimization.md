# G8 offline Groq context and token optimization

**Subsequent scoped-runner preparation:** The new [host CLI](g8-scoped-cli-trial.md)
provides admitted execution, response-end pacing, explicit CLI hosted labels and
shared persistence without web timeouts. The optimization comparison below remains
the historical measurement checkpoint. Current account base caps are confirmed;
split/headroom facts and separate live authorization are still missing.

29 November 2026. Starting checkpoint `d9e44f9`, branch
`codex/groq-error-diagnostics`. **Offline only; live gate remains BLOCKED.**
The owner approved optimization/testing, not inference, benchmark execution, CI,
pushes, account changes or G9. Main service remains mock-only. Historical trial
allocations are immutable and are not a source of new authorization.

## Prompt diagnosis

Measured the actual production HTTPS JSON through a fake connection, using the
original Article 11 diagnostic claim and actual G3/G4 tools. No complete prompt,
authorization header, credential or raw provider body was logged/saved. The
selection request is **24,145 wire bytes**, or **24,657 byte/framing allocation
units**. It contains 22,336 prompt characters, of which 19,757 are source text;
instructions are 430 characters and response-format/schema JSON 480 characters.
There are 11 windows: five initial hits and six audited reference additions.

| Offered source | Characters | Original window scope |
|---|---:|---|
| ART_11 | 2,168 | Complete article |
| ART_11_P2 | 396 | Complete paragraph; duplicated inside ART_11 |
| ART_11_P1 | 1,184 | Complete paragraph; duplicated inside ART_11 |
| ART_14_P3_POINT_A | 401 | Complete indexed point |
| ART_16_POINT_F | 404 | Complete indexed point |
| ANNEX_IV | 3,000 | Existing partial root window |
| ART_43 | 3,000 | Existing partial root window |
| ART_9 | 3,000 | Existing partial root window |
| ANNEX_VII | 3,000 | Existing partial root window |
| ANNEX_VI | 1,139 | Complete annex |
| ANNEX_III_ITEM_1 | 2,065 | Complete indexed item |

Hierarchy overlap repeats **1,580 source characters**. Unique original root
coverage is 18,177 characters. Original metadata is roughly 129–140 JSON bytes per
window, plus punctuation/envelope; most size comes from distinct regulatory text.
G8-B3 already removed repeated full search paths from provider selection prompts;
there is no hidden large path field still to remove. The original top-five plus
audited two-hop retrieval is intentionally broader than a single sentence match.
Full articles are sent only where the existing window contains them; four long
roots were already partial windows. Instructions/schema are not the main cause.

## Lossless optimization and integrity

The scoped `OptimizedGroqModel` reuses the existing provider serializer, fake HTTPS
transport, strict schemas and original Pydantic models. No new network sender is
selected. The main factory/default profile are unchanged.

Selection packing validates every window against its frozen section and root
coordinate mapping. It removes text only if another offered window contains the
**same exact root interval and characters**, including all conditions, definitions,
exceptions, Unicode and whitespace. Different roots, partial overlap and uncertain
containment are retained. The largest containing window is chosen deterministically,
with original order breaking ties. No score threshold, sentence cutoff, prefix
truncation, invented summary or legal relevance guess is used.

The two Article 11 paragraph texts become aliases of the full article. Their
canonical IDs and original section offsets remain in the payload; `delta` maps an
alias offset to its container offset by addition. G5 still validates selections
against its **original** offered-window map, including these paragraphs, then G4
checks the original stored section. All source text available before packing stays
available afterward. A root-interval union digest checks exact coverage equality.
IDs, source offsets, direction/reference occurrence IDs and paths are never inferred.

Prompt JSON is compacted. Audited links are deduplicated into
`[reference_id, from_label, to_label]`, with an explicit column list and document
edition. Full hit scores, paths, edges, original candidates and provenance remain
in graph attempts and PostgreSQL metadata. Assessment shares edition/hash/language/
document URL once, while preserving every quote, section ID/label, verified flag
and start/end. Full G4 citation hashes, anchors, root offsets and URLs remain in
graph/storage and are revalidated on finalization/reload. Provider explanations are
still distinct from source quotations; fake judgments remain labelled mock.

Packing reduces **11 windows to nine** and **19,757 source characters to 18,177**,
without losing any unique original character. This modest reduction is intentional:
removing more distinct legal text without a justified context policy would reduce
evidence coverage. Audit metadata reports all four inherited partial-root windows.
Completeness here means **the original offered context is preserved**, not that
entire statutes, referenced articles or all possible applicability issues are known.
The full Article 11 and all its paragraphs/qualifications are retained for this probe.

If required context exceeds the scoped token or wire cap, the adapter raises a
specific context-budget failure **before HTTP dispatch**; the graph returns
`NEEDS_REVIEW` with `insufficient_context` and no partially accepted citations.
It does not shorten a quote, discard a required passage, enlarge a budget or try a
different provider. Missing evidence can also yield `INSUFFICIENT_EVIDENCE`.

## Matched tokenizer and paired measurements

OpenAI's [GPT-OSS reference tokenizer](https://github.com/openai/gpt-oss/blob/main/gpt_oss/tokenizer.py)
uses Harmony with the ordinary o200k_base BPE ranks/pattern. The scoped counter
uses pinned **tiktoken 0.14.0**, ordinary-token encoding, and the public vocabulary
whose [official checksum](https://github.com/openai/tiktoken/blob/main/tiktoken_ext/openai_public.py) is
`446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d`.
Tests compare ordinary encoding against the installed official Harmony constructor,
including Unicode and special-token-like source strings. Source strings are never
interpreted as privileged chat control tokens by the estimator.

Downloaded only **3,613,922 bytes of public tokenizer vocabulary**, checksum-verified
and cached under ignored `.cache/groq/`. This is not model/embedding weights or an
OpenAI inference/API request. Runtime/tests have no automatic download fallback;
missing/corrupt data blocks estimation. Added only tiktoken and its regex dependency
to the lock; existing package versions, BGE tokenizer and embeddings are unchanged.
A project-local ignored uv 0.13.7 tool cache was used because host uv was unavailable.

The estimate counts **ordinary tokens in the entire serialized request JSON**,
including escaped prompt, schema and envelope, then adds **512 framing tokens**.
Wire bytes and byte/framing units are reported separately. This is a matched local
estimate with generous framing, **not** a proven exact Groq server admission count
or actual usage. Cached tokens are not assumed. Provider-reported usage, if a
future authorized request supplies it, is recorded separately; absent/inconsistent
usage or usage exceeding its reservation stops further calls. Hidden reasoning is
not logged. Completion caps include reasoning and final output together, rather
than reserving an additional unbounded reasoning allowance.

Paired comparison replays the **same valid structured outputs** before/after,
including the same two original G4 citations. It does not compare different mock
span selections or attribute quote changes to metadata savings.

| Stage | Wire bytes before → after | Byte/framing units before → after | Ordinary tokens before → after | Estimated input incl. 512 before → after |
|---|---:|---:|---:|---:|
| Decomposition | 1,241 → 1,240 | 1,753 → 1,752 | 317 → 316 | 829 → 828 |
| Selection | 24,145 → 23,153 | 24,657 → 23,665 | 4,555 → 4,441 | 5,067 → 4,953 |
| Assessment | 4,157 → 3,155 | 4,669 → 3,667 | 1,249 → 831 | 1,761 → 1,343 |

Estimated input total: **7,657 → 7,124**. With 1,024 completion tokens reserved
for each of three requests: **10,729 → 10,196**. These are fixture-dependent
estimates, not expected actual real-model usage or measurements of verdict accuracy.
Real span selection/assessment length can differ. No actual provider tokens were
used in this phase. Selection wire savings are only 4.1%; token savings are 2.5%.
Assessment input estimate decreases 23.7%; source evidence is not shortened.

## Three-request feasibility and final candidate limits

**The actual backend graph can take three model calls**: decomposition → unchanged
G3 retrieval/audited traversal → selection → mandatory G4 → assessment → final G4
serialization/persistence. A new internal `Limits.max_reformulations` defaults to
one, preserving the normal application. The scoped diagnostic sets it to zero,
allows one atomic claim and three calls maximum, and routes insufficient evidence
to abstention without a fourth reformulation call. Empty selections require only
two calls, since assessment is then deterministic. Conflict/uncertainty, malformed
output and failed G4 still route to review; no result is forced to fit three calls.

| Candidate constraint | Value |
|---|---:|
| Provider/model/effort | GroqCloud / openai/gpt-oss-120b / low |
| Output schema | Original strict JSON schemas and Pydantic validation |
| Input estimate ceilings: D / S / A | **1,024 / 5,632 / 2,048** tokens |
| Completion ceiling | **1,024 each**, 3,072 total, including reasoning |
| Whole experiment estimate ceiling | **11,776** input + max-completion tokens |
| Wire cap per call | Existing 28,160 bytes; separate from token limits |
| HTTP retries / concurrency | **0 / 1** |
| Query reformulations | **0** for this diagnostic only |
| Minimum request spacing | **65 seconds** before each next first attempt |
| HTTP timeout / worker deadline | **15 / 240 seconds** |
| Effective shared TPM allowance | **7,200**, 90% of a confirmed 8,000 TPM |

New version-2 plans explicitly bind all three stage caps, tokenizer digest/profile,
context policy, code/lock/schema/source hashes, serial spacing and resource limits.
The existing version-1 six-slot/byte-bound profile is preserved, not silently
reinterpreted. No historical plan/guard/result was updated. Each new version-2
request records estimated tokens **and** byte allocation, payload digest, operation,
actual usage if provided, sanitized outcome and validation. Slots are fsynced before
transport and never refunded. Three-slot, per-stage, total, minute, separate-input/
output and daily caps are enforced independently of graph/client limits.

**Do not send all three requests in one minute:** 10,196 estimated tokens exceeds
8,000, and the declared maximum is larger. Tests use **virtual** 65-second spacing,
so the planned requests occupy different windows without real waiting or network.
The journal rejects early calls; it does not automatically wait/retry/resume after
rejection. A future authorized live scheduler must implement planned first-attempt
spacing before dispatch, while still stopping immediately on 429 or any failure.

Three HTTP ceilings plus two 65-second gaps total **175 seconds**, leaving up to
65 seconds within the worker allowance for tools/other work. This is a resource
budget, not a latency guarantee; parent termination cleanup is additional. The
existing frontend proxy/browser limits are 120/125 seconds, so this conservative
schedule is **not yet a demonstrated frontend live path**. Scoped hosted labels,
admission, scheduling and whole-request timeout/polling behavior remain separate
preflight work. No frontend timeout or application-wide live switch was changed.

## Account checks and authorization

[Groq's official rate limits](https://console.groq.com/docs/rate-limits) list the
base 120B limits supplied by the owner: 30 RPM, 1,000 RPD, 8,000 TPM, 200,000 TPD.
They apply organization-wide and the console is authoritative. Owner previously
said the console was not checked; that status is not changed by offline tests.
Confirm model access, Free-plan/no paid overage, daily remaining tokens/requests,
absence of competing organization traffic, and whether TPM has a separate input/
output breakdown. No account/API probe was performed to obtain these values.

The version-2 quota proof retains 10% headroom, including split caps and daily
availability. A full plan needs at least **6,258 input TPM** and **1,138 output TPM**
if split limits apply (ceilings divided by 0.9), plus at least **13,085 remaining
daily tokens** and four remaining daily requests. Unknown/insufficient values block
authorization. An OTPM cap of exactly 1,024 is insufficient for this 1,024-output
profile with headroom. Do not assume failed requests are free or reset a quota.

From the project directory, offline commands only:

```powershell
.\backend\.venv\Scripts\python.exe scripts/prepare_groq_tokenizer.py
.\backend\.venv\Scripts\python.exe scripts/groq_optimized_preflight.py --quota-file docs/groq-free-quota.example.json
```

The first explicitly prepares/checks public static tokenizer data. The second
uses fake HTTPS and local source/CPU retrieval; it deliberately returns a blocked
report/nonzero exit. It has no execute/authorize flag and creates no allocation.
Main API/UI remain mock-only. Resolve account and scoped-hosted preflight gates,
then obtain **separate explicit execution approval** and create a new allocation.
No historical execute command or consumed grant may be reused.

## Verification and quality limits

Focused regression: **99 passed in 55.60 s**, including packing/root-offset
integrity, official tokenizer equivalence, all verdict routes, zero-reformulation
abstention, empty evidence, invalid output, multi-claim rejection, context overflow,
provider 400/401/429/500, unknown usage, spacing and three-slot admission, actual
corpus G3/G4, preserved audited reference restrictions, API persistence/reload,
estimated-vs-scripted usage and append-only reviewer history. Earlier focused run
passed 88 tests before additional cases. The first broader focused run had **94
passes and one failure**: reviewer writes correctly returned 403 because the test
had not enabled the existing local-review flag. Corrected the test fixture only;
no production review setting/guard was loosened. Ruff formatting findings were
corrected. These failures are not counted as passing acceptance checks.

An early packing experiment added verbose reference metadata and made selection
slightly larger (24,151 bytes / 5,279 estimated input tokens); it was rejected as
an optimization. Compact directed-link tuples now retain the same audited relation
identities with the smaller measured payload above. Initial standalone probes chose
different second spans after deduplication; the final paired comparison fixes the
same structured outputs so citation/text changes cannot masquerade as savings.

Quality limits: original G5 windows remain bounded; four long roots are partial,
and necessary context might lie outside them. No absence-based legal conclusion
is justified by that missing text. Three-call mode sacrifices reformulation recall;
an over-cap assessment, invalid selection, missing qualification or unknown usage
must abstain/review. Alias understanding and entailment accuracy are unmeasured
until separately authorized hosted testing and human annotation. A 1,024-provider-
token completion is also subject to the original 1,024-byte graph-output limit;
valid but oversized structured output still fails safely. No benchmark labels or
real-model accuracy claims were produced.

Final full regression: **543 passed, no skips, in 307.28 s (5:07)**:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m pytest --run-db --run-model -x
```

This includes all 516 prior regressions and 27 new cases. Ruff lint/format (117
Python files), OpenAPI consistency, frozen snapshot, ESLint, TypeScript and both
frontend render scripts passed. Backend image rebuilt using the frozen dependency
lock, then restarted with unchanged offline settings. PostgreSQL 17.10 / pgvector
0.8.2 / migration `0004_workflow_runs`, DB inventory, FastAPI health and existing
frontend smoke all passed. No persistent volumes were deleted or frontend timeout
raised. Normal backend startup does not require/tokenize/fetch the GPT-OSS cache.

All seven frozen full-row database fingerprints match before/after: one document,
347 sections and section embeddings, 375 384-dimensional chunks, one profile,
124 resolved references (12 trusted / 112 unreviewed), 57 diagnostics. Frozen
manifest/source/parsed files, original embeddings and G3/G4 implementations have
no diff. Tests append UUID run/review records without modifying existing machine
results; this is not a claim that application run/review table counts are frozen.
All eight historical allocation/guard/result hashes and unrelated README match;
tmp was not modified or staged. Scoped scan of **22 changed/new files** found zero
local-key or credential-signature matches. Local key availability was checked only
as a boolean; no key was displayed or committed. Main live flag remains false and
no new live authorization exists. The optimizer is verified on the host; its
ignored vocabulary is not mounted into the normal backend container. A future
scoped hosted instance must explicitly provide that verified cache, alongside its
other admission prerequisites, rather than downloading it during inference.

Result: **offline optimization verified, live preflight BLOCKED**. No new live
allocation was created/consumed and no hosted request was sent. No benchmark,
paid API/service/tier change, push/CI or G9 work occurred. Separate execution
authorization is still required after account and scoped-hosted gates pass.

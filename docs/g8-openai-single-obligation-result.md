# First successful complete OpenAI workflow — 2 December 2026

**This exact, single-use experiment succeeded.** All three model stages passed;
G3/audited traversal, G4, assessment/verdict, PostgreSQL persistence and independent
saved-result/citation read-back were verified. Success is not inferred solely from
the run's completed status. This one case does not establish benchmark accuracy.

## Identity and admission

- Branch: `codex/g8-openai-art11-single-obligation`, execution HEAD `a5f394f`.
- Verified implementation: `7f05bf05683b838d4b27c990481d4388baaca1db`.
- Allocation: `openai-art11-single-obligation-v1`.
- Run UUID: `a93313c1-0a16-48d2-ab8a-f2850d89b7a6`.
- Immutable manifest SHA-256:
  `eacffa0b039267b2936dd082ad56e73269bcf8302126a6e6d73460121dbac5fb`.
- OpenAI Responses API, `gpt-6.1-sol`, low reasoning, strict JSON Schema,
  Pydantic, default service tier; no tools, streaming, fallback or HTTP retries.

Owner explicitly authorized this exact UUID/digest and freshly confirmed at least
$0.20 credit, 40,392 daily tokens and four requests, continued model access,
unchanged pricing, sufficient applicable limits and no other intentional requests.
The grant records confirmed minimums, not exact dashboard balances; its companion
record states that semantics. No account/credential/model probe was sent.

Manifest/code/source/evidence bindings and commit ancestry passed; all seven frozen
table fingerprints matched; unused UUID, PostgreSQL and cached CPU tools passed.
The ignored key was available, main live flag false. Digest-bound owner approval
was recorded once, consumed before worker startup/first dispatch; each request
had its own durable reservation. Historical allocations were not reused.

Exact input and accepted decomposition, Python offsets **[0:134]**, one claim,
ambiguous=false, complete input slice verified:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service.

Normal G5 instructions were used, without forced one-claim copying or replay of
an earlier diagnostic. All response completion statuses were completed;
schema/Pydantic acceptance true, failure categories null, profile violation null.

## Provider results and accounting

| Stage | HTTP | Input | Output | Reasoning included in output | Cached input | Latency |
|---|---:|---:|---:|---:|---:|---:|
| Decomposition | 200 | 184 | 231 | 175 | 0 | 8.203 s |
| Evidence selection | 200 | 2,555 | 242 | 158 | 0 | 9.922 s |
| Assessment | 200 | 830 | 123 | 0 | 0 | 6.453 s |
| **Total** | | **3,569** | **596** | **333** | **0** | **24.578 s** |

Total provider-reported tokens **4,165**. Reasoning tokens are already part of
output and are not added again. No hidden reasoning content is retained.

Estimated standard uncached cost at the approved $2/M input and $10/M output:
**$0.013098**. Conservative recorded accounting at $5/M input and $10/M output:
**$0.023805**. These use actual usage, not proxy estimates; they are estimates,
not an account invoice. Durable per-request reservations were $0.018540,
$0.085360 and $0.033160, totaling **$0.137060**, within the $0.20 allocation.
No remaining credit balance is inferred from these calculations.

Actual wire bytes / byte-framing input bounds: **1,148/1,660**, **14,512/15,024**,
**4,072/4,584**. Assessment was larger than the offline fixture because the model
selected two full paragraphs; it still fit the 7,168 input ceiling. All actual
usage stayed within reservations and every completion remained below 1,024.

## Retrieval, traversal and quotation integrity

G3 returned five initial sections, in fused order:

1. `ART_11`
2. `ART_14_P3_POINT_A`
3. `ART_6_P1`
4. `ART_11_P2`
5. `ART_11_P1`

Audited paths reached Annex IV from Article 11(1), Annex I from Article 6(1)(a),
and Article 9 through Annex IV item 5 at two reference hops. Three distinct
reviewed occurrence IDs were used, all members of the frozen 12-occurrence
allowlist. 112 unreviewed candidates and 57 unresolved diagnostics stayed
excluded. One cycle/duplicate target was detected and safely excluded.

Selection chose two spans in `EU_2024_1689_OJ_2024_07_12_EN:ART_11`:

| Evidence | Exact offsets, start inclusive/end exclusive | Length | Assessment role |
|---|---|---:|---|
| e1: complete paragraph 1 | [146:1330] | 1,184 | supports |
| e2: complete paragraph 2 | [1352:1748] | 396 | context |

G4 accepted **2/2**. Both quotations exactly equal raw_text[start:end], preserve
original indentation/line breaks/NBSP and source provenance, and passed final
serialization, database persistence/read-back and an independent SQL/G4 check.
The source edition is original English Official Journal, 12 July 2024; CELEX
32024R1689, document `EU_2024_1689_OJ_2024_07_12_EN`, source SHA-256
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
Article 11 section SHA-256 is
`32bf2638ea11846fc5f1f56172cba0e07ca1b0dfde4ec21c083f255f6e98fb05`.

The exact original quote files preserve every character and whitespace byte:

- [e1 original UTF-8 text](../artifacts/openai-single-obligation-live-quote-1.txt)
- [e2 original UTF-8 text](../artifacts/openai-single-obligation-live-quote-2.txt)
- [Official Article 11](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng#art_11)

The full paragraph 1 quotation includes the update obligation and SME provisions;
it is not silently replaced by the narrower user claim. Final citations are direct
Article 11 spans. Traversed annexes/Article 9 were retrieved/offered context, not
additional cited support or proof of multi-hop entailment accuracy.

## Assessment and deterministic outcome

The validated assessment returned conclusion **supports**, confidence **adequate**,
e1 relation supports and e2 relation context. Its short, model-generated explanation
says paragraph 1 directly imposes the timing requirement, while the SME simplified
documentation option and paragraph 2's combined-documentation provision do not
provide a timing exception. This explanation is an assessment, not a quotation or
an independently validated legal interpretation.

Deterministic routing produced **SUPPORTED**, needs_review=false, retry_count=0.
No model/schema/profile/provider error, quotation rejection or fallback occurred.
The trace shows eight graph steps, six validated tool calls and three model calls,
including two verify_quote and two final serialize_quote calls. The whole verdict
pipeline is verified for this execution, without claiming general model accuracy.

## Persistence, constraints and preservation

PostgreSQL added one completed run, one atomic result and two evidence spans;
zero review decisions. Execution result and independent saved-run retrieval match
exactly, including provenance, assessment and provider accounting. The approved
run UUID identifies the persisted result. Full run duration: **167.211 s**.

- Exactly **three** requests; zero retries, zero reformulations, concurrency one.
- Response-end to next reservation gaps: **65.006649 s** and **65.000273 s**.
- Each request <45 s; isolated worker <360 s; no token/dollar ceiling increase.
- All seven frozen table hashes/counts and migration match pre-run.
- All **576** historical source/artifact/README/tmp file hashes match.
- Full-row hashes of all pre-existing **597 runs, 554 atomic results, 706 evidence
  spans and 52 reviews** match. Only the authorized run/result/evidence were added.
- Credential scan of 17 allocation/live-output JSON files found no actual local
  key values. Exact source quote text files contain only verified corpus text.
- Main application live inference stays disabled; no mock scenario leaks into
  hosted output. The allocation is consumed and permanently nonresumable; unused
  capacity is not permission for a new request. No fourth reservation exists.

No benchmark, extra experiment/provider request, Groq call, paid upgrade, GitHub
push, CI change, code fix or G9 work. No new test suite was needed for unchanged
implementation; post-run checks were read-only integrity/citation/accounting checks.
G8 evaluation remains partial, with benchmark annotations/metrics still outstanding.

Local ignored records: allocation directory under artifacts/openai-workflow/,
`openai-single-obligation-live-execution.json`, `...-live-readback.json`,
`...-live-before.json`, `...-live-verification.json` and exact quote files.
Stop after this authorized experiment for owner review.

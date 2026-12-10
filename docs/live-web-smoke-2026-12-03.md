# Authorized normal-web OpenAI smoke — actual result

3 December 2026. **Succeeded**, including all three model stages, G4, PostgreSQL
and independent saved-result read-back. This is one development engineering case,
not a benchmark score or proof of general legal accuracy. No application code,
prompt, schema, immutable manifest, model or limit was changed for execution.

## Authorization and preflight

- Branch/checkpoint: `codex/final-mvp-completion`, accepted `f53679e` / `ee5a3f1`.
- Session: `19df691d-8b64-4b87-b664-b4da6e0f1806`.
- Manifest SHA-256: `829b299aff94c963db68fedd6606065234f477bbeb5cb4b8f7d23fdffc2bec76`.
- Owner explicitly authorized one execution, at most six requests and $0.20, after
  confirming sufficient credit, model access, applicable limits and daily headroom,
  with no other intentional account requests. The recorded $0.20 / 66,667 daily
  tokens / eight requests are **confirmed minimums**, not an invented exact balance.
  Owner-reported applicable limits remain 1,000,000 TPM / 5,000 RPM / 1,350,000 TPD;
  separate limits were reported not shown.
- Exact manifest, all Python code bindings, frozen corpus/history, local credential
  availability and the actual Docker backend's source/configuration/readiness passed
  before submission. No credential/model-access probe request was sent.
- Current official [model compatibility](https://developers.openai.com/api/docs/models/gpt-6.1-sol)
  and [pricing](https://developers.openai.com/api/docs/pricing) were rechecked:
  Responses supports low reasoning; standard $2/M input and $10/M output. The
  manifest's conservative reservation remains $5/M input and $10/M output.
- Strict schemas/Pydantic, 1,024 completion tokens including reasoning, 45-second
  HTTP / 300-second worker deadlines, zero HTTP retries/fallback, concurrency one,
  normal G5 reformulation bounds and rolling rate admission remained unchanged.

Exact user input:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service.

This development input is distinct from the official quotation, which retains
original whitespace, punctuation, qualifications and Unicode characters.

## Observed application execution

The ordinary `http://127.0.0.1:3000/` form displayed **OpenAI / gpt-6.1-sol / low /
bounded owner-authorized session**, with no mock scenario selector. The claim was
filled and **Check claim clicked once**. A new saved-run URL and disabled loading
button appeared; normal polling then rendered the genuine hosted result. This did
not use the historical viewer, a CLI experiment, fake HTTPS or replayed output.

- New run: `844229a8-a284-49f2-a5c0-1eff9e1ff0f8`.
- Atomic result: `e697a2ea-645c-42ae-9ef9-d0cbd705300f`.
- Provider identity: `openai:gpt-6.1-sol`, `assessment_mode=hosted`, no public
  `mock_scenario` field. One valid unambiguous atom; original input offsets [0,134).
- Start/end: `2026-12-03T17:55:02.179409Z` / `2026-12-03T17:55:29.657358Z`.
- Saved duration: **27.477 seconds** (frontend 27.48 s); provider call latencies
  total **20.269 seconds**. No forced fixed 65-second gaps in this policy.
- Final **SUPPORTED**, adequate assessment confidence, no review requested,
  no workflow errors, zero query reformulations. A reviewer interface remains
  available; no new human decision was fabricated or submitted for this result.

| Stage | HTTP | Input | Output | Reasoning (included in output) | API latency | Standard estimate |
|---|---:|---:|---:|---:|---:|---:|
| Decomposition | 200 | 184 | 219 | 163 | 8.504 s | $0.002558 |
| Selection | 200 | 2,555 | 225 | 176 | 8.270 s | $0.007360 |
| Assessment | 200 | 674 | 74 | 0 | 3.496 s | $0.002088 |
| Total | 3 requests | 3,413 | 518 | 339 | 20.269 s | **$0.012006** |

Actual provider total **3,931 tokens**, zero cached-input tokens. All responses
reported completed status and passed strict schema/Pydantic validation;
decomposition offset validation passed. Reasoning counts do not expose hidden
reasoning and are not charged a second time. Conservative settled usage is
**$0.022245**, outstanding reservation **$0**, unknown usage **0**. These usage-derived
costs are estimates, not an invoice or a newly queried account balance.

Serialized wire sizes / byte-plus-framing input allocations were respectively
1,148 / 1,660, 14,512 / 15,024 and 3,402 / 3,914. They are not actual token counts.
All were below unchanged stage ceilings. Every request had a durable reservation
before dispatch and a validated outcome. Three slots were consumed within the six
request/$0.20/60,000-unit bounds; unused capacity does not authorize another run.

## Retrieval, references and quotation integrity

G3 initial hybrid top five: **ART_11**, ART_14_P3_POINT_A, ART_6_P1, ART_11_P2,
ART_11_P1. ART_11 ranked first by RRF (0.0305503731; lexical rank 4, semantic rank 7).

Audited traversal added Annex IV from Article 11(1), Annex I from Article 6(1)(a),
and Article 9 through Article 11(1) → Annex IV item 5 → Article 9 (two references,
with explicit containment steps). All path IDs were independently compared with
the twelve audited snapshot occurrences. All 112 unreviewed and 57 unresolved/
external diagnostics remained excluded. The claim was answered directly by
Article 11; traversal here is **not** a demonstration of necessary multi-hop reasoning.

Selection produced **one** supporting span: `EU_2024_1689_OJ_2024_07_12_EN:ART_11`,
offsets **[146,1330)**, **1,184 Unicode code points**, comprising the complete first
paragraph and its qualifications. G4 verified it before assessment/finalization.
Independent verification fetched PostgreSQL original text, compared the exact
slice with the displayed/API quotation, reran G4 serialization and checked the
section hash `32bf2638ea11846fc5f1f56172cba0e07ca1b0dfde4ec21c083f255f6e98fb05`.
The edition remains original English OJ, 12 July 2024, corpus SHA
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.
The full official text is linked at
[Article 11](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng#art_11).

## Persistence, closure and preserved state

Direct API and frontend-proxy GETs returned identical saved records after restoring
mock-only Docker. PostgreSQL run/atomic/evidence rows, trace, source hashes and
provider audit matched the saved response/ledger. Evidence-only GET also matched.
A browser reload retained SUPPORTED, the exact quotation and **OpenAI hosted**
result provenance while clearly showing **offline mock** for new submissions.

The single session's `stopped.json` records
`owner_authorized_single_web_smoke_finished`. One admission/worker and three request
outcomes remain durable; its grant is retained as history, not deleted or reused.
The main backend is back to mock mode, live=false, with no OpenAI key or session ID
in its running configuration. The ignored root credential was not changed.
No further live request, automatic retry, fallback or benchmark was performed.

All seven frozen table fingerprints, every pre-experiment historical row and all
protected historical files match the fresh baseline. Exactly one run, one atomic
result and one evidence span were appended: now 705 / 668 / 796, with 89 reviews
unchanged; migration 0004 and corpus/vector counts unchanged. Original candidate
datasets, reviewer forms and old consumed allocations remain intact.

No implementation changes required repeating the 786-test comprehensive suite.
Read-only DB/source/citation/API/accounting checks, browser reload and mock-only
Docker operational smoke provide this experiment's additional verification.
No P0 or provider error was observed. An inspection helper initially looked for
IDs directly in extraction records; it was corrected to use canonical storage
records, and the independent allowlist comparison passed. This did not change
source data, runtime code, paths or inference. Loading copy still says “Checking
the local source…” during hosted execution; the separate hosted banner remains
visible. No hidden reasoning, raw rejected output or credential is recorded.

## Local evidence and remaining work

Ignored `artifacts/final-mvp-web-smoke/` contains saved-run/accounting/independent
verification JSON, browser snapshots and actual JPEGs:
`01-hosted-ready`, `02-submitted-loading`, `03-hosted-result`,
`04-verified-citation`, `05-execution-trace`, `06-saved-result-after-shutdown`,
`07-verdict-evidence`. These are genuine browser captures, not reconstructed screens.
Fresh preservation baseline: `artifacts/final-mvp-web-smoke-before.json`.
The pre-existing `/presentation` result remains untouched and available.

A new ignored PostgreSQL custom-format backup includes the completed web run:
`artifacts/final-mvp-web-smoke/postgres-after-smoke.dump`, **2,268,967 bytes**, SHA-256
`da05a49c9b18741189dbb0a8384dd738fe8574171b2765f666bd46e4917a2bb3`.
Its dump command completed successfully and the archive signature was checked.
**This new dump has not been restored**; the earlier separate isolated restore
test remains the restoration evidence. The previous backup was not overwritten.

The normal result view shows provider provenance, call count and duration; detailed
token/cost accounting is available through its sanitized accounting endpoint and
this report, rather than a dedicated normal-UI billing panel. This single live
case did not exercise compound decomposition or query reformulation; their
accepted offline coverage is not presented as additional live-model evidence.

Human benchmark qualification/adjudication/freeze and final real twenty-case
evaluation are still open, as are independent teammate setup, final measured
report/recording and release sign-off. See `final-annotation-actions.md` for the
three-person checklist. The subsequent **$3.00 evaluation allowance** and initial
**$1.00 batch** remain **proposals only**; this consumed smoke authorizes neither.
No GitHub push, CI modification, new service, recharge or destructive cleanup.

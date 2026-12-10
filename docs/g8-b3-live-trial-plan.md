# Proposed single Groq end-to-end trial

**Current controlled execution path:** [Scoped CLI preparation](g8-scoped-cli-trial.md)
reuses the actual backend workflow/storage independently of frontend deadlines.
It supplies the previously missing scoped admission, honest CLI mode labels and
pacer; the normal web app remains mock-only. No live request is authorized. The
owner confirmed the four base account caps; split/headroom checks remain open.

**Latest offline optimization:** [Current report](g8-groq-optimization.md) provides
paired token measurements and a separate three-slot/zero-reformulation candidate.
It preserves all original offered legal text coverage; the earlier byte allowance
and six-slot proposals below are historical. Three requests are feasible in the
backend fake workflow, but minute-window pacing, account confirmation and scoped
hosted UI/admission/timeout handling are not yet a live execution authorization.

**Superseding preflight, 29 November:** The journal and guarded worker are now
implemented offline; the original resource proposal below remains historical and
is **not Free-plan dispatch approval**. Conservative candidate guard: six slots,
6,144 input allocation units / 1,024 completion tokens each, 43,008 combined units,
15-second HTTP / 240-second isolated-worker cap. No automatic pacing/retry. Current
selection context (24,657 units), unknown console limits and missing matched-token
admission proof block execution. No application/browser timeouts were changed.
Read [current safeguards and blockers](g8-workflow-safeguards.md) before using any
resource values below. No new live grant exists; hosted labels/admission remain open.

29 November 2026. **Design only: not authorized, not allocated, no live request.**
G8-B3 validates the workflow using fake HTTPS. Approval for the three historical
single-decomposition trials does not authorize this experiment. Main application
and Docker remain offline; no public live endpoint is supplied by this preparation.

## Exact input and expected path

Test one public EU AI Act claim:

> The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service and shall be kept up-to-date.

UTF-8 SHA-256:
`7d807b126106887bc5e4b45ed262a52777f82c11d840ed3f05a83aebdfc33664`.
This is a development probe for Article 11, not an annotated benchmark case or
a claim that applicability/entailment has already been established by a real LLM.
Use the frozen original English OJ edition, source SHA-256
`8f0b656302f9864cc87e040c371f209a9d65ae1a6cecc25ca5eb737e872d721a`.

Expected route: existing Next.js form/proxy → FastAPI run reservation → isolated
LangGraph → Groq decomposition → unchanged G3 hybrid search/audited traversal →
Groq **offset-only span selection** → deterministic G4 → Groq assessment → final
G4 serialization → PostgreSQL result → API reload/evidence route → frontend.
Selection is an existing fourth model contract, not an omitted deterministic step.
Article 11 evidence should be inspectable; reference additions need not determine
the verdict. G3 remains top-five plus bounded audited additions, at most two hops.

If evidence is insufficient, permit one reformulation and one more retrieval/
selection/assessment attempt. Do not force support, manufacture evidence or retry
HTTP failures. If decomposition produces more than one atomic claim, the future
single-claim admission gate must stop before further provider calls.

## Concrete resource proposal

| Limit | Proposed ceiling |
|---|---|
| Provider/model | GroqCloud `openai/gpt-oss-120b`, low effort |
| Output format | Existing strict JSON schemas and original Pydantic contracts |
| Normal direct-success path | 3 requests: Decomposition, Selection, Assessment |
| Worst single-claim path | **6 requests**: D, S, A, Reformulation, S, A |
| HTTP retries/provider fallback | **0 / none** |
| Concurrency | One run and one provider request at a time |
| Provider input bound per request | **28,672** UTF-8 byte/framing allocation units |
| Serialized request-body cap | **28,160 bytes**, including schema/envelope |
| Completion cap per request | **1,024 provider tokens** |
| Provider reservation per request | At most **29,696** input + completion units |
| Provider total reservation | At most **178,176** across six requests |
| Graph reservation limits | 32,768 per call / 196,608 total, separately enforced |
| Graph steps/tools | 40 / 64 |
| HTTP deadline | **15 seconds** each, zero retries |
| Hard isolated-worker deadline | **90 seconds** including tools/model work |
| Whole HTTP proposal | 110-second request deadline, then fail/read existing run |
| Existing frontend proxy/browser | 120 / 125 seconds; do not raise these limits |

Provider allocation counts are conservative byte-based bounds, not actual input
tokens, billing or verified quota availability. The existing graph also caps
serialized structured response **bytes** at 1,024; this is an additional local
limit, distinct from the provider token cap. Oversized but valid output fails
safely rather than weakening the original contract.

Measured offline direct-path input bounds after metadata compaction are 1,753,
24,657 and 4,669 respectively (wire bytes 1,241 / 24,145 / 4,157). They reserve
34,151 combined input/max-output units for that **scripted** path. A real model's
selection, tokens, assessment and number of calls may differ. No claims about
real-model verdict accuracy follow from those fixtures.

All offered source windows, quotations, offsets, IDs and citation provenance are
preserved in provider context. Repeated selection search paths and assessment
rank/score/path metadata are omitted only from the model prompt; full metadata
remains in graph state and persisted results. No source text is truncated by the
provider adapter. Existing G5 bounded windows can still omit context outside the
offered spans. If a payload exceeds either guard, stop; do not silently reduce
evidence, increase limits, change schema/model or fall back to best effort.

## Rate limits and no-cost gate

[Groq's rate-limit documentation](https://console.groq.com/docs/rate-limits) lists
120B base free limits of 30 RPM, 1,000 RPD, 8,000 TPM and 200,000 TPD. Limits are
organization-wide and account exceptions/separate input-output caps can apply;
the account console is authoritative. These figures were checked on 29 November,
not established for this account by a new API call. The three old trial records
are not current quota/account-state measurements.

**Remaining pre-dispatch gate:** owner confirms current account model permissions,
free/credit allowance and no automatic paid overage in the console. Confirm the
current limits permit this public-input experiment; do not upgrade a tier. The
large conservative input ceiling is not a promise that all six calls fit 8K TPM.
If allowance is insufficient or unknown, leave the trial unexecuted. A 429 stops
the experiment; preserve safe rate metadata/retry-after for review, with no automatic
retry, sleep/resume or second run. Reserved units must not be called billed tokens.

## New authorization and durable accounting

No grant exists yet. A proposed ID such as `groq-e2e-art11-low-v1` must be a **new**
allocation, separate from all three consumed trial directories. Bind approval to
one request UUID/claim hash, verified code revision, source/model-cache/profile
hashes, all four schema hashes, context-policy version, six-call caps and deadline.
Keep credentials in ignored local configuration; no secrets in grants, prompts,
HTTP logs, frontend values or Git.

Before any network use, create/flush/fsync an exclusive run reservation. Before
each request, durably consume a numbered slot containing only operation, payload
digest, allocation bounds, grant/run identifiers and timestamp. Save a bounded
allowlisted outcome afterward: HTTP/category, provider/model identity, actual
usage if returned and latency. Unknown usage remains unknown, including crashes.
Do not refund, reset, recycle or automatically repeat a slot. An interrupted grant
cannot be resumed merely because its result is absent. A further live run requires
new approval/allocation. Per-process CallBudget alone is insufficient for live use.

On timeout/process death, terminate the worker, retain reservations and mark
pending accounting unknown. Reuse the existing API run ID for GET/recovery; never
re-submit to redispatch. Persist failure/review with no unchecked partial evidence.
The existing running-row expiration is a recovery mechanism, not permission to
call the provider again. Finalization/read paths still require G4 and trusted paths.

## Live-mode admission and result labels before execution

Current production service, API response and UI are deliberately mock-only.
G8-B3 fake results remain assessment_mode=mock and preserve the existing model ID;
candidate Groq identity/operations are stored in validated provider_audit metadata.
This is not a live endpoint or complete hosted-mode admission implementation.

After explicit approval, implement and offline-test a **one-shot loopback-only
service instance**, using the existing form/routes/service/G3/G4 code and accepting
only the grant's claim/request UUID. Inject a scoped worker configuration, leaving
the main application's `.env`, Compose live flag and normal service mock-only.
Use a separate local backend/frontend-proxy target for the admitted run; stop that
instance after the attempt. No generalized live toggle or new multi-user system.

The future admitted instance must bound readiness/finalization as well as the
worker: use finite connection/statement/lock timeouts and an outer 110-second
request deadline. A database write that cannot finish in its allowance must roll
back, then recover the already reserved run as failed/unknown. The ordinary
service's existing 90-second workflow boundary alone does not bound every parent
database operation. Do not claim the proposed whole-request cap is already live.

Before dispatch, extend the hosted result contract/persistence/read provenance
allowlists and generated frontend types/labels for this admitted instance. Current
mock-only contracts must not be bypassed or lie about hosted execution. Tests must
prove the live model identity/mode survives storage/reload and every displayed
quote still passes G4; explanations must be labelled model assessments, not source
quotations. Do not expose hidden reasoning. The deterministic quote-verified mark
proves an exact source span, not entailment, legal advice or compliance certification.

The durable per-request journal and hosted-mode admission/labels are **required
offline preflight work before any future live request**, not already implemented
by the G8-B3 fake adapter. If any gate fails, dispatch nothing and report the blocker.
This document requests no automatic execution; stop for a separate explicit approval.

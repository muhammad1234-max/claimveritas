"use client";
import { FormEvent, useEffect, useRef, useState } from "react";
import type { components } from "@/lib/api.generated";
type Run = components["schemas"]["RunResponse"];
type HistoricalRun = components["schemas"]["ScopedResponse"];
type Result = components["schemas"]["AtomicResult"];
type InferenceMode = {
  inference_mode: "mock" | "openai";
  transport: "scripted" | "live" | "fake_https";
  admission_ready: boolean;
};
const verdicts = [
  "SUPPORTED",
  "CONTRADICTED",
  "INSUFFICIENT_EVIDENCE",
  "NEEDS_REVIEW",
] as const;
const examples = [
  {
    text: "Technical documentation must be prepared before market placement.",
    scenario: "supported",
  },
  {
    text: "Technical documentation may always be prepared after market placement.",
    scenario: "contradicted",
  },
  {
    text: "technical documentation prepared before placing a system on the market",
    scenario: "linked",
  },
  {
    text: "The requirements have uncertain applicability to my system.",
    scenario: "review",
  },
  {
    text: "The corpus establishes a worldwide tax rate.",
    scenario: "insufficient",
  },
] as const;
type Scenario = NonNullable<
  components["schemas"]["VerifyRequest"]["mock_scenario"]
>;

function rememberRun(id: string) {
  const url = new URL(window.location.href);
  url.searchParams.set("run", id);
  window.history.replaceState(null, "", url);
}

export function parseRun(value: unknown): Run {
  return parseDisplayRun(value, false) as Run;
}
export function parseHistoricalRun(value: unknown): HistoricalRun {
  return parseDisplayRun(value, true) as HistoricalRun;
}
function parseDisplayRun(value: unknown, historical: boolean): Run | HistoricalRun {
  const run = value as Run | HistoricalRun;
  if (
    !run ||
    typeof run.run_id !== "string" ||
    !(historical
      ? ["openai:gpt-6.1-sol"]
      : [
          "offline-g6-fixture",
          "offline-scripted-mock",
          "offline-openai-application-gpt-6.1-sol",
          "openai:gpt-6.1-sol",
        ]
    ).includes(run.model_id) ||
    (historical
      ? run.assessment_mode !== "hosted" ||
        run.run_id !== "a93313c1-0a16-48d2-ab8a-f2850d89b7a6" ||
        run.status !== "completed"
      : run.model_id === "openai:gpt-6.1-sol"
        ? run.assessment_mode !== "hosted"
        : run.assessment_mode !== undefined && run.assessment_mode !== "mock") ||
    !["running", "completed", "failed"].includes(run.status) ||
    typeof run.document_version !== "string" ||
    !/^[a-f0-9]{64}$/.test(run.corpus_sha256) ||
    (run.trace !== undefined &&
      (!Array.isArray(run.trace) ||
        run.trace.length > 5000 ||
        run.trace.some(
          (event) =>
            !event ||
            typeof event.node !== "string" ||
            typeof event.operation !== "string" ||
            typeof event.status !== "string",
        ))) ||
    !Array.isArray(run.atomic_results) ||
    (run.status === "completed" && !run.atomic_results.length) ||
    run.atomic_results.length > 5
  )
    throw new Error("Invalid API result.");
  for (const result of run.atomic_results) {
    if (
      !verdicts.includes(result.machine_verdict) ||
      typeof result.result_id !== "string" ||
      !Number.isInteger(result.retry_count) ||
      result.retry_count < 0 ||
      result.retry_count > 1 ||
      typeof result.atomic_claim !== "string" ||
      typeof result.reasoning !== "string" ||
      !Array.isArray(result.evidence) ||
      !Array.isArray(result.review_history)
    )
      throw new Error("Invalid claim response.");
    for (const e of result.evidence) {
      if (
        e.verified !== true ||
        e.document_version !== run.document_version ||
        typeof e.quote !== "string" ||
        !e.quote.trim() ||
        !Number.isInteger(e.start) ||
        !Number.isInteger(e.end) ||
        e.start < 0 ||
        e.end - e.start !== Array.from(e.quote).length ||
        !e.canonical_section_id.startsWith(run.document_version + ":") ||
        !Array.isArray(e.retrieval_path) ||
        e.retrieval_path.length > 128 ||
        e.retrieval_path.filter((p) => (p.kind ?? "reference") === "reference")
          .length > 2 ||
        !e.source_url.startsWith(
          "https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng#",
        )
      )
        throw new Error("Invalid evidence response.");
      let previousTarget: string | undefined;
      for (const step of e.retrieval_path) {
        if (
          !step ||
          !["reference", "containment"].includes(step.kind ?? "reference") ||
          step.verified !== true ||
          typeof step.from_section_id !== "string" ||
          typeof step.to_section_id !== "string" ||
          !step.from_section_id.startsWith(run.document_version + ":") ||
          !step.to_section_id.startsWith(run.document_version + ":") ||
          (previousTarget !== undefined &&
            step.from_section_id !== previousTarget)
        )
          throw new Error("Invalid retrieval path.");
        previousTarget = step.to_section_id;
      }
      if (
        previousTarget !== undefined &&
        previousTarget !== e.canonical_section_id
      )
        throw new Error("Incorrect evidence attribution.");
    }
  }
  return run;
}
export async function api(path: string, body?: unknown, timeoutMs = 125000): Promise<unknown> {
  const response = await fetch("/api/v1/" + path, {
    method: body === undefined ? "GET" : "POST",
    headers: { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal: AbortSignal.timeout(timeoutMs),
    cache: "no-store",
  });
  if (!response.ok) {
    let message =
      response.status === 404
        ? "Result not found."
        : "Request failed. Check the local services and retry.";
    try {
      const problem = await response.json();
      if (
        typeof problem?.error?.message === "string" &&
        problem.error.message.length <= 600
      )
        message = problem.error.message;
    } catch {
      /* A non-JSON failure retains the safe fallback. */
    }
    throw new Error(message);
  }
  return response.json();
}

export async function waitForRun(
  initial: Run,
  observe: (run: Run) => void,
  options = { milliseconds: 345000, interval: 1500 },
) {
  let current = initial;
  const deadline = Date.now() + options.milliseconds;
  while (current.status === "running") {
    if (Date.now() >= deadline)
      throw new Error("Polling deadline reached. Load the saved run; do not resubmit.");
    await new Promise((resolve) => setTimeout(resolve, options.interval));
    const remaining = deadline - Date.now();
    if (remaining <= 0)
      throw new Error("Polling deadline reached. Load the saved run; do not resubmit.");
    current = parseRun(await api(
      "runs/" + encodeURIComponent(current.run_id), undefined, Math.min(15000, remaining),
    ));
    observe(current);
  }
  return current;
}
function Review({
  result,
  refresh,
}: {
  result: Result;
  refresh: () => Promise<void>;
}) {
  const [verdict, setVerdict] = useState(
    result.review_decision?.final_verdict ?? result.machine_verdict,
  );
  const [note, setNote] = useState("");
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  async function save(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    try {
      await api(`results/${result.result_id}/reviews`, {
        final_verdict: verdict,
        note,
      });
      await refresh();
      setStatus("Review saved.");
      setNote("");
    } catch {
      setStatus("Review failed. Check whether reviewer writes are enabled.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <details>
      <summary>
        Local reviewer decision · {(result.review_history ?? []).length} saved
      </summary>
      <p>Original suggestion · {result.machine_verdict}</p>
      <form onSubmit={save}>
        <label>
          Reviewer verdict
          <select
            value={verdict}
            onChange={(e) => setVerdict(e.target.value as typeof verdict)}
          >
            {verdicts.map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
        </label>
        <label>
          Note
          <textarea
            value={note}
            onChange={(e) => setNote(e.target.value)}
            maxLength={1000}
            rows={3}
          />
        </label>
        <button disabled={busy}>{busy ? "Saving…" : "Save review"}</button>
        <p role="status">{status}</p>
      </form>
      {(result.review_history ?? []).map((r) => (
        <p key={r.review_id}>
          {r.final_verdict} · {r.note || "No note"} · {r.created_at}
        </p>
      ))}
    </details>
  );
}
function assessmentConfidence(result: Result): string {
  const assessment = result.workflow_metadata?.assessment;
  if (assessment && typeof assessment === "object" && "confidence" in assessment &&
      ["adequate", "uncertain"].includes(String(assessment.confidence)))
    return String(assessment.confidence);
  return "not recorded";
}
export function ResultCards({
  run,
  refresh,
  readOnly = false,
}: {
  run: Pick<Run, "atomic_results" | "assessment_mode">;
  refresh: () => Promise<void>;
  readOnly?: boolean;
}) {
  return (
    <section aria-label="Claim results">
      {run.atomic_results.map((result) => (
        <article key={result.result_id}>
          <span className={`badge ${result.machine_verdict.toLowerCase()}`}>
            {result.machine_verdict.replaceAll("_", " ")}
          </span>
          <h2>{result.atomic_claim}</h2>
          <p className="metadata">Assessment confidence · {assessmentConfidence(result)} · Review requested · {result.needs_review ? "yes" : "no"}</p>
          {(readOnly || run.assessment_mode === "hosted") &&
            <p className="metadata">Model assessment explanation · not a source quotation</p>}
          <p>{result.reasoning}</p>
          {result.needs_review && <p>Human review requested</p>}
          {!result.evidence.length && <p>No verified evidence available.</p>}
          {result.evidence
            .filter((e) => e.verified === true)
            .map((e, i) => (
              <section className="evidence" key={i}>
                <strong>{e.canonical_section_id.split(":").at(-1)}</strong>
                <p className="metadata">Quotation checked against source</p>
                <blockquote>{e.quote}</blockquote>
                <a href={e.source_url} target="_blank" rel="noreferrer">
                  Open official source ↗
                </a>
                <details>
                  <summary>Citation details</summary>
                  <p className="metadata">
                    {e.document_version} · offsets [{e.start}, {e.end}) ·{" "}
                    {e.retrieval_method}
                  </p>
                  {e.retrieval_path.length ? (
                    e.retrieval_path.map((p, n) => (
                      <p key={n}>
                        {p.kind ?? "reference"} · {p.from_section_id} →{" "}
                        {p.to_section_id}
                        {p.reference_id && (
                          <span className="metadata">
                            {" "}
                            · occurrence {p.reference_id}
                          </span>
                        )}
                      </p>
                    ))
                  ) : (
                    <p>Initial retrieval result.</p>
                  )}
                  <button
                    onClick={() =>
                      navigator.clipboard.writeText(
                        `${e.canonical_section_id} ${e.source_url}`,
                      )
                    }
                  >
                    Copy citation
                  </button>
                </details>
              </section>
            ))}
          {readOnly ? (
            <p className="metadata">Historical record · reviewer editing is unavailable in this view.</p>
          ) : (
            <Review result={result} refresh={refresh} />
          )}
          <p className="metadata">Retrieval retries · {result.retry_count}/1</p>
        </article>
      ))}
    </section>
  );
}
export function ResultArea({
  busy,
  error,
  run,
  refresh,
}: {
  busy: boolean;
  error: string;
  run: Run | null;
  refresh: () => Promise<void>;
}) {
  return (
    <section aria-live="polite" aria-busy={busy}>
      {error && (
        <p role="alert" className="error">
          {error}
        </p>
      )}
      {busy ? (
        <p role="status">Checking the local source…</p>
      ) : run ? (
        <>
          <p className="metadata">
            {run.assessment_mode === "hosted" ? "OpenAI hosted assessment · gpt-6.1-sol" : run.model_id === "offline-openai-application-gpt-6.1-sol" ? "OFFLINE FAKE OpenAI protocol assessment" : `Offline mock assessment · ${run.mock_scenario}`} · saved run{" "}
            {run.run_id}
          </p>
          <p className="metadata">
            Run {run.status} · {(run.duration_ms / 1000).toFixed(2)} s ·{" "}
            {run.usage?.model_calls ?? 0} {run.assessment_mode === "hosted" ? "hosted" : "mock"} model calls
          </p>
          {run.status === "running" && (
            <p role="status">
              Processing continues. Load this saved run again shortly.
            </p>
          )}
          {run.status === "failed" && (
            <p role="alert">
              The workflow stopped safely. Check local services.
              {run.errors?.join(", ")}
            </p>
          )}
          <ResultCards run={run} refresh={refresh} />
          <details>
            <summary>Execution trace</summary>
            {(run.trace ?? []).map((event, i) => (
              <p className="metadata" key={i}>
                {String(event.node)} · {String(event.operation)} ·{" "}
                {String(event.status)}· claim {Number(event.claim_index) + 1} ·
                retry {String(event.retry_count)}
              </p>
            ))}
          </details>
        </>
      ) : (
        <div className="empty">
          <h2>Evidence starts with a claim.</h2>
          <p>
            Submit a statement to inspect source quotations and record a review.
          </p>
        </div>
      )}
    </section>
  );
}

export function Workspace({ initialRunId = "" }: { initialRunId?: string }) {
  const [text, setText] = useState("");
  const [run, setRun] = useState<Run | null>(null);
  const [busy, setBusy] = useState(Boolean(initialRunId));
  const [error, setError] = useState("");
  const [savedId, setSavedId] = useState(initialRunId);
  const [scenario, setScenario] = useState<Scenario>("insufficient");
  const [mode, setMode] = useState<InferenceMode | null>(null);
  const lastRequest = useRef({ key: "", id: "" });
  const [readiness, setReadiness] = useState("Checking local dependencies…");
  useEffect(() => {
    let active = true;
    api("mode")
      .then((value) => {
        const m = value as InferenceMode;
        if (!m || !["mock", "openai"].includes(m.inference_mode) ||
          typeof m.admission_ready !== "boolean" ||
          !["scripted", "live", "fake_https"].includes(m.transport))
          throw new Error("Invalid inference mode.");
        if (active) setMode(m);
      })
      .catch(() => {
        if (active) setError("Cannot confirm inference mode. Submission remains disabled.");
      });
    api("ready")
      .then(() => {
        if (active) setReadiness("Local corpus and CPU cache ready.");
      })
      .catch((error) => {
        if (active)
          setReadiness(
            error instanceof Error
              ? error.message
              : "Local services unavailable. Start Docker and check readiness.",
          );
      });
    return () => {
      active = false;
    };
  }, []);
  useEffect(() => {
    const id = initialRunId;
    if (!id) return;
    let active = true;
    api("runs/" + encodeURIComponent(id))
      .then((data) => {
        const loaded = parseRun(data);
        if (active) setRun(loaded);
      })
      .catch(() => {
        if (active) setError("Cannot load that saved result.");
      })
      .finally(() => {
        if (active) setBusy(false);
      });
    return () => {
      active = false;
    };
  }, [initialRunId]);
  async function load() {
    const loaded = parseRun(await api("runs/" + encodeURIComponent(savedId)));
    setRun(loaded);
    rememberRun(loaded.run_id);
  }
  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    if (
      !text.trim() ||
      Array.from(text).length > 1500 ||
      (mode?.inference_mode !== "openai" && text.split("\n").filter((s) => s.trim()).length > 5)
    ) {
      setError("Enter up to five nonempty lines and 1,500 characters.");
      return;
    }
    setBusy(true);
    setRun(null);
    try {
      if (!mode || !mode.admission_ready) throw new Error("Hosted session requires fresh local owner authorization.");
      const key = JSON.stringify([text, scenario, mode.inference_mode]);
      if (lastRequest.current.key !== key)
        lastRequest.current = { key, id: crypto.randomUUID() };
      setSavedId(lastRequest.current.id);
      rememberRun(lastRequest.current.id);
      const data = parseRun(
        await api("verify", {
          text,
          mock_scenario: scenario,
          inference_mode: mode.inference_mode,
          request_id: lastRequest.current.id,
        }),
      );
      setRun(data);
      setSavedId(data.run_id);
      await waitForRun(data, setRun);
    } catch (error) {
      setError(
        (error instanceof Error
          ? error.message
          : "Submission failed or timed out.") +
          " Load the saved run ID to check progress before retrying.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="workspace">
      <section className="input-panel">
        <p className="notice" role="status">{!mode ? "Confirming inference mode…" : mode.inference_mode === "mock" ? "Offline mock mode · scripted assessments, real source checks" : mode.transport === "fake_https" ? "OFFLINE FAKE OpenAI protocol · no real AI inference" : "OpenAI · gpt-6.1-sol · low reasoning · bounded owner-authorized session"}
        {mode?.inference_mode === "openai" && !mode.admission_ready && " · Admission blocked"}</p>
        <p role="status" className="metadata">
          {readiness}
        </p>
        <form onSubmit={submit}>
          <label htmlFor="claim">What would you like to check?</label>
          <textarea
            id="claim"
            rows={6}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Enter a regulatory claim. The workflow can decompose up to five atomic claims."
            aria-describedby="limits"
          />
          <p id="limits" className="metadata">
            {Array.from(text).length}/1,500 characters · up to five claims
          </p>
          <button disabled={busy || !text.trim() || !mode?.admission_ready}>
            {busy ? "Checking source…" : "Check claim"}
          </button>
          {mode?.inference_mode !== "openai" && <label>
            Offline mock assessment scenario
            <select
              value={scenario}
              onChange={(e) => setScenario(e.target.value as Scenario)}
            >
              <option value="insufficient">Insufficient evidence</option>
              <option value="supported">Controlled support</option>
              <option value="contradicted">Controlled contradiction</option>
              <option value="review">Conflicting / needs review</option>
              <option value="linked">Support with a referenced section</option>
              <option value="retry_success">One retry then support</option>
              <option value="retry_abstain">One retry then insufficient</option>
            </select>
          </label>}
        </form>
        {mode?.inference_mode !== "openai" && <details>
          <summary>Try an offline example</summary>
          {examples.map((e) => (
            <button
              className="example"
              key={e.text}
              onClick={() => {
                setText(e.text);
                setScenario(e.scenario);
              }}
            >
              {e.text}
            </button>
          ))}
          <button
            className="example"
            onClick={() =>
              setText(
                examples
                  .slice(0, 2)
                  .map((e) => e.text)
                  .join("\n"),
              )
            }
          >
            Try multiple claims
          </button>
        </details>}
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            setBusy(true);
            setError("");
            try {
              await load();
            } catch {
              setError("Cannot load that saved result.");
            } finally {
              setBusy(false);
            }
          }}
        >
          <label>
            Saved run ID
            <input
              value={savedId}
              onChange={(e) => setSavedId(e.target.value)}
            />
          </label>
          <button disabled={busy || !savedId}>Load saved result</button>
        </form>
      </section>
      <ResultArea busy={busy} error={error} run={run} refresh={load} />
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import type { components } from "@/lib/api.generated";
import { api, parseHistoricalRun, ResultCards } from "./workspace";

type Record = components["schemas"]["PresentationResponse"];

export function parseHistoricalRecord(value: unknown): Record {
  const record = value as Record;
  if (!record || record.kind !== "historical_live_read_only")
    throw new Error("Invalid historical record.");
  parseHistoricalRun(record.run);
  if (!Array.isArray(record.stages) || record.stages.length !== 3 ||
      record.stages.map(s => s.operation).join(",") !== "Decomposition,Selection,Assessment")
    throw new Error("Incomplete historical stages.");
  for (const stage of record.stages) {
    if (stage.http_status !== 200 ||
        ![stage.input_tokens, stage.output_tokens].every(n => Number.isSafeInteger(n) && n >= 0) ||
        (stage.reasoning_tokens !== null && stage.reasoning_tokens !== undefined &&
          (!Number.isSafeInteger(stage.reasoning_tokens) || stage.reasoning_tokens < 0 || stage.reasoning_tokens > stage.output_tokens)) ||
        !Number.isFinite(stage.latency_ms) || stage.latency_ms < 0)
      throw new Error("Invalid historical usage.");
  }
  const input = record.stages.reduce((n, s) => n + s.input_tokens, 0);
  const output = record.stages.reduce((n, s) => n + s.output_tokens, 0);
  const reasoning = record.stages.every(s => s.reasoning_tokens !== null && s.reasoning_tokens !== undefined)
    ? record.stages.reduce((n, s) => n + s.reasoning_tokens!, 0) : null;
  if (record.input_tokens !== input || record.output_tokens !== output ||
      record.total_tokens !== input + output || record.reasoning_tokens !== reasoning ||
      record.standard_estimated_micro_usd !== input * 2 + output * 10 || !Array.isArray(record.retrieval))
    throw new Error("Inconsistent historical accounting.");
  for (const hit of record.retrieval) {
    if (!hit || typeof hit.section_id !== "string" ||
        !hit.section_id.startsWith(record.run.document_version + ":") ||
        !["initial_search", "reference_hop"].includes(hit.origin) || !Array.isArray(hit.path) ||
        hit.path.filter(p => p.kind === "reference").length > 2 ||
        hit.path.some(p => p.verified !== true))
      throw new Error("Invalid historical path.");
  }
  return record;
}

export function HistoricalContent({ record }: { record: Record }) {
  return <>
    <p className="notice"><strong>Authentic historical live inference · read-only</strong><br />
      Loaded from the original PostgreSQL record. Opening this page sends no model request.
      The workspace displays its own active inference mode. One successful case does not measure benchmark accuracy.</p>
    <p className="metadata">Saved run {record.run.run_id} · {record.run.model_id} · recorded {record.run.completed_at} · {(record.run.duration_ms / 1000).toFixed(3)} s total, including deliberate pacing.</p>
    <section className="notice" aria-label="Actual provider accounting">
      <strong>{record.total_tokens.toLocaleString()} actual tokens · ${(record.standard_estimated_micro_usd / 1000000).toFixed(6)} estimated standard cost</strong>
      <p>{record.input_tokens.toLocaleString()} input / {record.output_tokens} output · {record.reasoning_tokens ?? "unknown"} reasoning tokens included in output · 3 recorded requests · zero retries.</p>
      <div className="table-scroll"><table>
        <caption>Provider-reported usage from the saved execution</caption>
        <thead><tr><th>Stage</th><th>HTTP</th><th>Input</th><th>Output</th><th>Reasoning</th><th>API latency</th></tr></thead>
        <tbody>{record.stages.map(s => <tr key={s.operation}><td>{s.operation}</td><td>{s.http_status}</td><td>{s.input_tokens}</td><td>{s.output_tokens}</td><td>{s.reasoning_tokens ?? "unknown"}</td><td>{(s.latency_ms / 1000).toFixed(3)} s</td></tr>)}</tbody>
      </table></div>
      <p className="metadata">Historical standard uncached estimate: $2/M input, $10/M output. Not an invoice or current credit balance. Hidden reasoning content is not displayed.</p>
    </section>
    <ResultCards run={record.run} readOnly refresh={async () => {}} />
    <details>
      <summary>Initial retrieval and audited reference paths</summary>
      <p>Retrieved context is distinct from selected quotation support. Traversal alone does not prove multi-hop reasoning.</p>
      {record.retrieval.map((hit, i) => <section className="evidence" key={i}><strong>{hit.section_id.split(":").at(-1)}</strong><p className="metadata">{hit.origin}</p>{hit.path.map((p, n) => <p className="metadata" key={n}>{p.kind} · {p.from_section_id.split(":").at(-1)} → {p.to_section_id.split(":").at(-1)}{p.reference_id ? ` · audited occurrence ${p.reference_id}` : ""}</p>)}</section>)}
    </details>
    <details><summary>Saved execution trace</summary>{(record.run.trace ?? []).map((e, i) => <p className="metadata" key={i}>{String(e.node)} · {String(e.operation)} · {String(e.status)}</p>)}</details>
  </>;
}

export function HistoricalResult() {
  const [record, setRecord] = useState<Record | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    api("presentation/art11").then(parseHistoricalRecord).then(data => {
      if (active) setRecord(data);
    }).catch(() => {
      if (active) setError("The verified historical result is unavailable. Check PostgreSQL and the saved-run backup; no new inference was attempted.");
    });
    return () => { active = false; };
  }, []);
  return <section aria-live="polite" aria-busy={!record && !error}>
    {error ? <p role="alert" className="error">{error}</p> : record ? <HistoricalContent record={record} /> : <p role="status">Loading and rechecking the saved source quotations…</p>}
  </section>;
}

"use client";

import { useState } from "react";
import { matchCase } from "./logic";
import { Metric, SectionTitle, Verdict, label, money, percent, type SystemProps } from "./showcase";
import styles from "./showcase.module.css";

export function Evaluation({ data, chooseCase, navigate }: SystemProps) {
  const [query, setQuery] = useState("");
  const [verdict, setVerdict] = useState("all");
  const [category, setCategory] = useState("all");
  const s = data.summary;
  const visible = data.cases.filter(c => matchCase(c, query, verdict, category));
  const columns = ["SUPPORTED", "CONTRADICTED", "INSUFFICIENT_EVIDENCE", "NEEDS_REVIEW", "FAILED"];
  const abbreviations = ["S", "C", "IE", "NR", "F"];
  const targets = [
    ["Verdict agreement", percent(s.accuracy), "≥70%", true],
    ["Retrieval case hit@5", percent(s.retrieval_at_5), "≥75%", true],
    ["Insufficient-evidence recall", percent(s.insufficient_recall), "≥80%", false],
    ["Quotation integrity", percent(s.quote_integrity), "100%", true],
    ["Tool execution success", percent(s.tool_success), "≥90%", true],
  ] as const;
  return <div className={styles.enter}><SectionTitle kicker="FINAL REAL-MODEL BENCHMARK · ADMISSION-V3" title="Measured performance. Every case included." text="Twenty real OpenAI runs scored against frozen, source-grounded AI annotations. References were not independently human-validated. All measurements below come from the final scorer artifacts." />
    <div className={styles.metrics4}>
      <Metric title="Completed cases" value="20 / 20" note="Zero execution failures · 64 provider calls" />
      <Metric title="Reference agreement" value={percent(s.accuracy)} note="15 / 20 · AI-annotated exploratory references" />
      <Metric title="Retrieval hit@5" value={percent(s.retrieval_at_5)} note="15 / 15 eligible cases · ≥75% target" />
      <Metric title="Quotation integrity" value={percent(s.quote_integrity)} note="30 / 30 exact-source rechecks" />
      <Metric title="Insufficient recall" value={percent(s.insufficient_recall)} note="2 / 5 · 80% target not achieved" tone="warning" />
      <Metric title="Strict multi-hop" value="0 / 5" note="Necessary groups + exact IDs + audited paths" tone="warning" />
      <Metric title="Tool success" value={percent(s.tool_success)} note="106 / 106 recorded tool calls" />
      <Metric title="Estimated API cost" value={money(s.estimated_cost_usd)} note="Usage-derived standard rate · not a billing receipt" />
    </div>
    <div className={styles.grid2}>
      <div className={styles.card}><h2>Confusion matrix</h2><p className={styles.muted}>Rows: AI reference · columns: model prediction</p><div className={styles.tableWrap}><table className={styles.matrix}><thead><tr><th scope="col">Reference ↓</th>{columns.map((v,i) => <th scope="col" key={v} aria-label={label(v)}><abbr title={label(v)}>{abbreviations[i]}</abbr></th>)}</tr></thead><tbody>{Object.entries(s.confusion_matrix).map(([r, values]) => <tr key={r}><th scope="row">{label(r)}</th>{columns.map(c => <td key={c} style={{backgroundColor:"rgba(64, 210, 193, "+(values[c] ? .1+.5*values[c]/9 : .015)+")"}}>{values[c]}</td>)}</tr>)}</tbody></table></div><p className={styles.muted}>S supported · C contradicted · IE insufficient · NR review · F failed</p></div>
      <div className={styles.card}><h2>Agreement by selection category</h2><p className={styles.muted}>Selection buckets are distinct from final reference verdicts.</p>{Object.entries(s.per_category).map(([name,c]) => <div className={styles.categoryRow} key={name}><div><span>{label(name)}</span><strong>{c.accuracy.count} / {c.cases}</strong></div><div className={styles.bar}><span style={{width:(c.accuracy.percent ?? 0)+"%"}} /></div></div>)}<p className={styles.muted}>Overall Wilson 95% interval: {s.accuracy_wilson_95.low_percent.toFixed(1)}–{s.accuracy_wilson_95.high_percent.toFixed(1)}%. Small category samples limit generalization.</p></div>
    </div>
    <div className={styles.metrics4}>
      <Metric title="Macro recall@5" value={s.retrieval_recall_at_5.macro_percent.toFixed(1)+"%"} note="Mean per-case gold-ID recall · 15 eligible cases" />
      <Metric title="Micro recall@5" value={percent(s.retrieval_recall_at_5.micro)} note="17 / 22 gold section identifiers retrieved" />
      <Metric title="Median / p95 latency" value={s.latency.p50.toFixed(3)+"s"} note={"p95 "+s.latency.p95.toFixed(3)+"s · 20 measured cases"} />
      <Metric title="Tokens consumed" value={s.known_token_totals.total_tokens.toLocaleString("en-US")} note="57,258 input + 6,631 output · reasoning included" />
    </div>
    <div className={styles.grid2}>
      <div className={styles.card}><h2>Original proposal targets</h2><table><thead><tr><th>Metric</th><th>Measured</th><th>Target</th><th>Outcome</th></tr></thead><tbody>{targets.map(([name,actual,target,met]) => <tr key={name}><th scope="row">{name}</th><td>{actual}</td><td>{target}</td><td className={met ? styles.pass : styles.warning}>{met ? "Met" : "Unmet"}</td></tr>)}</tbody></table><p className={styles.muted}>Agreement against AI references replaces an independently human-labelled accuracy estimate. That original methodological requirement remains unmet.</p></div>
      <div className={styles.card}><h2>Abstention, failure and usage</h2><dl className={styles.statsList}><dt>NEEDS_REVIEW</dt><dd>3 / 20 · {percent(s.review_rate)}</dd><dt>Review + insufficient abstentions</dt><dd>5 / 20 · {percent(s.abstention_rate)}</dd><dt>Provider failures / unknown usage</dt><dd>0 / 0</dd><dt>Reasoning tokens</dt><dd>{s.known_token_totals.reasoning_tokens_known.toLocaleString("en-US")} · included in output</dd><dt>HTTP retries / fallback</dt><dd>0 / none</dd></dl><p className={styles.muted}>No hidden reasoning content is shown. The frozen strict multi-hop result remains 0/5 even where parent quotations overlap child provisions.</p></div>
    </div>
    <div className={styles.caseBrowser}><div className={styles.cardHeading}><div><p className={styles.overline}>CASE EXPLORER</p><h2>All twenty outcomes</h2></div><span className={styles.muted}>Open any case to inspect original evidence</span></div>
      <div className={styles.filters}><label>Search cases<input type="search" placeholder="Case ID or claim text" value={query} onChange={e => setQuery(e.target.value)} /></label><label>Model verdict<select value={verdict} onChange={e => setVerdict(e.target.value)}><option value="all">All verdicts</option>{columns.slice(0,4).map(v => <option key={v} value={v}>{label(v)}</option>)}</select></label><label>Selection category<select value={category} onChange={e => setCategory(e.target.value)}><option value="all">All categories</option>{Object.keys(s.per_category).map(v => <option key={v} value={v}>{label(v)}</option>)}</select></label></div>
      <p role="status" className={styles.muted}>{visible.length} / 20 cases · headline metrics always retain the full sample</p>
      <div className={styles.tableWrap}><table className={styles.caseTable}><thead><tr><th>Case / original claim</th><th>AI reference</th><th>Model result</th><th>Calls / latency</th><th>Inspect</th></tr></thead><tbody>{visible.map(c => <tr key={c.id}><td><strong>{c.id}</strong><small>{label(c.category)}</small><p>{c.claim}</p></td><td><Verdict value={c.reference} /></td><td><Verdict value={c.prediction} /></td><td>{c.requests} calls<small>{c.latency_seconds?.toFixed(3)}s</small></td><td><button onClick={() => {chooseCase(c.id);navigate("demo");}}>Open ↗</button></td></tr>)}</tbody></table></div>
      {!visible.length && <div className={styles.empty}>No matching cases. Clear the search or filters.</div>}
    </div>
    <details className={styles.card}><summary>Methodology, usage by stage and snapshot provenance</summary><p>Verdict agreement includes all 20 cases. Retrieval metrics exclude the five insufficient-evidence cases without positive gold targets. Hit@5 requires any gold identifier; recall measures the fraction of gold identifiers. Quotation integrity counts checked saved spans; tool success counts recorded tool outcomes. Abstention includes NEEDS_REVIEW and INSUFFICIENT_EVIDENCE. No failed case was excluded; the final run had none.</p><div className={styles.tableWrap}><table><thead><tr><th>Stage</th><th>Requests</th><th>Input</th><th>Output</th><th>Reasoning</th></tr></thead><tbody>{Object.entries(data.stage_usage).map(([name,v]) => <tr key={name}><th>{name}</th><td>{v.requests}</td><td>{v.input_tokens.toLocaleString("en-US")}</td><td>{v.output_tokens.toLocaleString("en-US")}</td><td>{v.reasoning_tokens}</td></tr>)}</tbody></table></div><p className={styles.muted}>Cost uses the recorded evaluation rates: $2/M input and $10/M output. It describes this historical execution, not a current price guarantee.</p><code className={styles.file}>Reference provenance: {s.reference_provenance}</code><code className={styles.file}>Frozen references SHA-256: {s.benchmark_sha256}</code><code className={styles.file}>Source SHA-256: {s.source_sha256}</code>{Object.entries(data.source_files).map(([name,hash]) => <code className={styles.file} key={name}>{name}: {hash}</code>)}</details>
  </div>;
}

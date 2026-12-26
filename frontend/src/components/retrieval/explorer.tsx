"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { defaults, openProvision, search, split, type Mode, type Package, type Parent, type Provision, type Research, type Settings, type System } from "@/lib/retrieval";
import styles from "./retrieval.module.css";

const modes: [Mode, string][] = [["hybrid", "Words and meaning"], ["lexical", "Words only"], ["semantic", "Meaning only"], ["exact", "Exact section lookup"]];
const systems: [System, string][] = [
  ["improved", "Improved search"], ["phase_2a", "Phase 2A baseline"], ["signals", "Improved, no reranker"], ["laws_in_parallel", "Improved, best laws in parallel"],
  ["planner", "Improved, with language model plan"],
];
const isSystem = (value: string): value is System => systems.some(([k]) => k === value);
const channels: Record<string, string> = {
  lexical: "Words", phrase: "Quoted phrase", lexical_expansion: "Legal words", semantic: "Meaning", semantic_expansion: "Meaning of legal words",
  lexical_general: "Dictionary words", semantic_general: "Meaning of dictionary words", lexical_plan: "Words of the plan", semantic_plan: "Meaning of the plan",
};
const sections: [keyof Package, string][] = [
  ["primary_provisions", "Provisions found by search"], ["judicial_material", "Court decisions found by search"],
  ["exceptions", "Exceptions and limits, from references"], ["definitions", "Definitions"], ["related_provisions", "Other provisions, from references"],
];
const examples = ["Can I be removed from a rented shop?", "Section 15 Sindh Rented Premises Ordinance", "Someone has taken possession of my plot.", "Builder ne possession nahi di ab kya karun?"];
type Result = { settings: Settings; data: Package };

export function RetrievalExplorer() {
  const [query, setQuery] = useState("");
  const [settings, setSettings] = useState(defaults);
  const [compareWith, setCompareWith] = useState<Mode | System | "">("");
  const [results, setResults] = useState<Result[]>([]);
  const [status, setStatus] = useState<"idle" | "loading" | "done" | "error">("idle");
  const [message, setMessage] = useState("");
  const request = useRef<AbortController>(null);
  const output = useRef<HTMLHeadingElement>(null);
  useEffect(() => () => request.current?.abort(), []);
  useEffect(() => { if (status === "done") output.current?.focus(); }, [status, results]);

  async function run(text: string) {
    if (!text.trim()) return;
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    setQuery(text);
    setStatus("loading");
    try {
      const plans = [settings, ...(compareWith ? [isSystem(compareWith) ? { ...settings, system: compareWith } : { ...settings, mode: compareWith, rerank: false }] : [])];
      const found: Result[] = [];
      for (const plan of plans) found.push({ settings: plan, data: await search(text, plan, controller.signal) });
      setResults(found);
      setStatus("done");
    } catch (error) {
      if (controller.signal.aborted) return;
      setMessage(error instanceof Error ? error.message : "The search did not work.");
      setStatus("error");
    }
  }
  const change = (next: Partial<Settings>) => setSettings(old => ({ ...old, ...next }));
  const submit = (event: FormEvent) => { event.preventDefault(); void run(query); };

  return (
    <main id="main-content" tabIndex={-1} className={"wrap " + styles.page}>
      <h1>Retrieval explorer</h1>
      <p className={styles.lead}>Local tool for developers. It shows which provisions a search finds and why. It gives no legal answer.</p>
      <form onSubmit={submit} className={styles.form}>
        <label htmlFor="query">Question or citation</label>
        <textarea id="query" dir="auto" rows={2} maxLength={1000} value={query} onChange={e => setQuery(e.target.value)} />
        <div className={styles.row}>
          <Choice label="Search by" value={settings.mode} set={v => change({ mode: v as Mode })} options={modes} />
          <Choice label="Compare with" value={compareWith} set={v => setCompareWith(v as Mode | System | "")} options={[["", "Nothing"], ...modes, ...systems]} />
          <Choice label="System" value={settings.system} set={v => change({ system: v as System })} options={systems} />
          <Count label="Results" value={settings.top_k} min={1} max={20} set={v => change({ top_k: v })} />
          <Count label="Word candidates" value={settings.lexical_limit} min={5} max={100} set={v => change({ lexical_limit: v })} />
          <Count label="Meaning candidates" value={settings.semantic_limit} min={5} max={100} set={v => change({ semantic_limit: v })} />
        </div>
        <div className={styles.row}>
          <Check label="Rerank (baseline only)" value={settings.rerank} set={v => change({ rerank: v })} />
          <Check label="Follow references" value={settings.references} set={v => change({ references: v })} />
          <Check label="Two reference steps" value={settings.reference_hops === 2} set={v => change({ reference_hops: v ? 2 : 1 })} />
          <button type="submit" disabled={status === "loading" || !query.trim()}>{status === "loading" ? "Searching…" : "Search"}</button>
        </div>
      </form>
      {status === "idle" && (
        <ul className={styles.examples}>
          {examples.map(x => <li key={x}><button type="button" onClick={() => void run(x)}>{x}</button></li>)}
        </ul>
      )}
      <p role="status" className={styles.status}>{status === "loading" ? "Searching. The first search loads the models." : ""}</p>
      {status === "error" && <p role="alert" className={styles.error}>{message}</p>}
      {results.length > 0 && status !== "error" && (
        <section aria-labelledby="results" aria-busy={status === "loading"}>
          <h2 id="results" ref={output} tabIndex={-1}>Results for “{results[0].data.query}”</h2>
          {results.length === 2 && <Comparison results={results} />}
          <div className={results.length === 2 ? styles.pair : undefined}>
            {results.map((r, n) => <Column key={n} result={r} titled={results.length === 2} />)}
          </div>
        </section>
      )}
    </main>
  );
}

function Choice({ label, value, set, options }: { label: string; value: string; set: (v: string) => void; options: [string, string][] }) {
  return <label>{label}<select value={value} onChange={e => set(e.target.value)}>{options.map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>;
}
function Count({ label, value, min, max, set }: { label: string; value: number; min: number; max: number; set: (v: number) => void }) {
  return <label>{label}<input type="number" min={min} max={max} required value={value || ""} onChange={e => set(Number(e.target.value))} /></label>;
}
function Check({ label, value, set }: { label: string; value: boolean; set: (v: boolean) => void }) {
  return <label className={styles.check}><input type="checkbox" checked={value} onChange={e => set(e.target.checked)} />{label}</label>;
}

function Comparison({ results }: { results: Result[] }) {
  const lists = results.map(r => new Map([...r.data.primary_provisions, ...r.data.judicial_material].map(p => [p.citation_key, p])));
  const place = (key: string) => Math.min(...lists.map(m => m.get(key)?.retrieval.rank ?? 99));
  const keys = [...new Set(lists.flatMap(m => [...m.keys()]))].sort((a, b) => place(a) - place(b));
  return (
    <div className={styles.scroll}>
      <table>
        <caption>Place of each provision in both searches</caption>
        <thead><tr><th scope="col">Provision</th>{results.map((r, n) => <th scope="col" key={n}>{title(r)}</th>)}</tr></thead>
        <tbody>{keys.map(k => (
          <tr key={k}><th scope="row">{(lists[0].get(k) ?? lists[1].get(k))!.label}</th>{lists.map((m, n) => <td key={n}>{m.get(k)?.retrieval.rank ?? "not found"}</td>)}</tr>
        ))}</tbody>
      </table>
    </div>
  );
}
const title = ({ settings, data }: Result) => settings.mode === "hybrid" ? data.system_name : `${data.system_name}, ${modes.find(([k]) => k === settings.mode)![1].toLowerCase()}`;

function Column({ result, titled }: { result: Result; titled: boolean }) {
  const { data } = result;
  const c = data.coverage_status;
  return (
    <div className={styles.column}>
      {titled && <h3 className={styles.mode}>{title(result)}</h3>}
      {data.assessment && <Statements data={data} />}
      {data.research && <Reading research={data.research} />}
      <div className={styles.coverage}>
        {!data.assessment && <p><strong>{plain(c.status)}</strong></p>}
        <ul>{[...c.reasons, ...c.warnings].map(x => <li key={x}>{x}</li>)}</ul>
        {data.missing_information.length > 0 && <><p>Missing</p><ul>{data.missing_information.map(x => <li key={x}>{x}</li>)}</ul></>}
        <p className={styles.small}>{c.note} {data.disclaimer}</p>
      </div>
      {sections.map(([key, title]) => {
        const list = data[key] as Provision[];
        return list.length > 0 && <section key={key}><h3>{title}</h3><ol className={styles.list}>{list.map(p => <Card key={p.provision_id} p={p} adds={data.system !== "phase_2a"} />)}</ol></section>;
      })}
      {data.amendments.length > 0 && (
        <details><summary>Recorded changes to these provisions ({data.amendments.length})</summary>
          <p className={styles.small}>Read by software and not checked by a lawyer. Dates are the printed dates. They do not say when a change took effect.</p>
          <ul>{data.amendments.map(a => <li key={a.id}>{plain(a.relation)} {a.target_provision}: “{a.words}” <a href={a.url} target="_blank" rel="noreferrer">{a.amending_title}, page {a.pdf_page}</a>{a.printed_date && `, ${a.printed_date}`}</li>)}</ul>
        </details>
      )}
      {data.unresolved_references.length > 0 && (
        <details><summary>References that could not be followed ({data.unresolved_references.length})</summary>
          <ul>{data.unresolved_references.map((r, n) => <li key={n}><code>{r.source_id}</code> “{r.reference_text}” ({plain(r.resolution)})</li>)}</ul>
        </details>
      )}
      <details><summary>Limits of the sources</summary><ul>{data.source_limitations.map(x => <li key={x}>{x}</li>)}</ul></details>
      <details><summary>Time and settings</summary>
        <dl className={styles.facts}>{Object.entries(data.timing).map(([k, v]) => <div key={k}><dt>{plain(k.replace("_ms", ""))}</dt><dd>{v} ms</dd></div>)}</dl>
        <pre className={styles.json}>{JSON.stringify({ analysis: data.query_analysis, configuration: data.retrieval_configuration }, null, 1)}</pre>
      </details>
    </div>
  );
}

function Statements({ data }: { data: Package }) {
  const a = data.assessment!;
  const rows: [string, string][] = [
    ["Search", a.retrieval_status], ["Evidence", a.evidence_assessment], ["Area", a.jurisdiction_status], ["Version", a.version_status], ["Quotation", a.quotation_status],
  ];
  return (
    <section className={styles.coverage} aria-label="What this result supports">
      <dl className={styles.facts}>{rows.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{plain(v)}</dd></div>)}<div><dt>Written answer allowed</dt><dd>{a.answer_generation_allowed ? "Yes" : "No"}</dd></div></dl>
      {a.missing_facts.length > 0 && <><p>Facts that may change the result</p><ul>{a.missing_facts.map(x => <li key={x}>{x}</li>)}</ul></>}
      <p className={styles.small}>Reasons: {a.reason_codes.map(plain).join(", ")}</p>
    </section>
  );
}

function Reading({ research: r }: { research: Research }) {
  const area = r.jurisdiction;
  return (
    <details><summary>How the question was read</summary>
      <dl className={styles.facts}>
        {Object.entries(r.searched_words).map(([k, v]) => <div key={k}><dt>{plain(k)}</dt><dd dir="auto">{v.join(" | ")}</dd></div>)}
        <div><dt>Area</dt><dd>{plain(area.status)}{area.authorities.length > 0 && `: ${area.authorities.join(", ")}`}{area.places.length > 0 && `. Place named: ${area.places.join(", ")}`}</dd></div>
      </dl>
      {r.dictionary.length > 0 && <p className={styles.small}>Dictionary: {r.dictionary.map(([a, b]) => `${a} = ${b}`).join("; ")}</p>}
      {r.excluded_laws.length > 0 && <><p>Laws left out because of the area</p><ul>{r.excluded_laws.map(x => <li key={x.title}>{x.title}. {x.basis}</li>)}</ul></>}
      <p>Best laws</p><ol>{r.laws.map(x => <li key={x.title}>{x.title} ({x.score})</li>)}</ol>
      {r.plan && <><p>{r.plan.genuine_model_output ? "Plan of the language model" : "Test plan, not from a model"}</p><pre className={styles.json}>{JSON.stringify(r.plan, null, 1)}</pre></>}
      <div className={styles.scroll}>
        <table>
          <caption>First candidates before and after the reranker</caption>
          <thead><tr>{["Provision", "Before", "After", "Joined score", "Reranker", "Channels"].map(x => <th scope="col" key={x}>{x}</th>)}</tr></thead>
          <tbody>{r.candidates.map(c => (
            <tr key={c.key}><th scope="row"><code>{c.key}</code></th><td>{c.before_reranking}</td><td>{c.place}</td><td>{c.score}</td><td>{c.reranker ?? "not read"}</td>
              <td>{Object.entries(c.ranks).map(([k, v]) => `${channels[k] ?? k} ${v}`).join(", ")}</td></tr>
          ))}</tbody>
        </table>
      </div>
    </details>
  );
}

const plain = (value: string) => { const x = value.replaceAll("_", " ").toLowerCase(); return x[0].toUpperCase() + x.slice(1); };

function badges(p: Provision): [string, string][] {
  const found: [string, string][] = [];
  if (p.text_class === "EXACT_SOURCE_TEXT") found.push(["Exact source text", styles.good]);
  if (p.text_class === "SCANNED_TEXT_UNCHECKED") found.push(["Scanned text, not checked", styles.warn]);
  if (p.text_class === "NOT_SHOWN") found.push(["Text not shown", styles.bad]);
  if (p.amendment.applicability === "HISTORICAL") found.push(["Historical", styles.warn]);
  if (p.amendment.chain_complete === false) found.push(["Changes may be missing", styles.warn]);
  if (p.copies_differ) found.push(["Stored copies differ", styles.warn]);
  if (!p.citation.valid) found.push(["Citation check failed", styles.bad]);
  return found;
}

function Card({ p, adds }: { p: Provision; adds: boolean }) {
  const [parent, setParent] = useState<Parent | string | null>(null);
  const r = p.retrieval;
  async function open() {
    if (parent && typeof parent !== "string") return;
    try { setParent(await openProvision(p.provision_id, AbortSignal.timeout(20000))); } catch (e) { setParent(e instanceof Error ? e.message : "Not available."); }
  }
  return (
    <li className={styles.card}>
      <h4>{r.rank && <span className={styles.rank}>{r.rank}</span>}{p.label}</h4>
      {p.heading && <p className={styles.heading}>{p.heading}</p>}
      <ul className={styles.badges}>{badges(p).map(([text, kind]) => <li key={text} className={kind}>{text}</li>)}</ul>
      <p className={styles.why}>{r.why}</p>
      <div className={styles.text} dir="auto" tabIndex={0} role="group" aria-label={"Text of " + p.label}>
        {p.segments.length === 0 && <p>The text may not be shown.</p>}
        {p.segments.map(s => {
          const [a, b, c] = split(s.text, s.start, p.matching_chunk);
          return <p key={s.start}>{a}{b && <mark>{b}</mark>}{c}</p>;
        })}
      </div>
      {p.text_shortened && <p className={styles.small}>Only the part around the match is shown.</p>}
      <p className={styles.source}><a href={p.url} target="_blank" rel="noreferrer">{p.publisher}, page {p.pdf_page}</a> <code>{p.provision_id}</code></p>
      {p.warnings.length > 0 && <ul className={styles.warnings}>{p.warnings.map(w => <li key={w}>{w}</li>)}</ul>}
      <details><summary>Why it was found</summary>
        <dl className={styles.facts}>
          {Object.entries(r.channel_ranks).map(([k, v]) => <div key={k}><dt>{channels[k] ?? k}</dt><dd>place {v}, score {r.channel_scores[k]}</dd></div>)}
          {r.score !== null && <div><dt>Joined score</dt><dd>{r.score}</dd></div>}
          {r.rerank_score !== null && <div><dt>Reranker score</dt><dd>{r.rerank_score} (was place {r.fused_rank})</dd></div>}
          {Object.entries(r.adjustments).map(([k, v]) => <div key={k}><dt>{plain(k)}</dt><dd>{adds ? (v > 0 ? "+" : "") : "× "}{Number(v.toFixed(2))}</dd></div>)}
          {p.matching_chunk && <div><dt>Matching chunk</dt><dd>{p.matching_chunk.chunk_id}, {p.matching_chunk.tokens} tokens</dd></div>}
        </dl>
        {r.reference_paths.map((path, n) => (
          <ol key={n} className={styles.path}>{path.steps.map((s, m) => <li key={m}><code>{s.source_id}</code> {plain(s.relation).toLowerCase()} <code>{s.target_id}</code>: “{s.reference_text}” ({plain(s.verification).toLowerCase()})</li>)}</ol>
        ))}
        <p className={styles.small}>Scores show closeness for the search. They are not legal certainty.</p>
      </details>
      <details onToggle={e => { if (e.currentTarget.open) void open(); }}><summary>Whole provision and its chunks</summary>
        {parent === null ? <p>Loading…</p> : typeof parent === "string" ? <p>{parent}</p> : (
          <>
            <p className={styles.small}>{parent.hierarchy.join(" › ")} Pages {parent.pdf_page} to {parent.end_page}. {plain(parent.text_status)}.</p>
            <div className={styles.text} dir="auto" tabIndex={0} role="group" aria-label={"Whole text of " + p.label}>{(() => { const [a, b, c] = split(parent.text, parent.start, p.matching_chunk); return <p>{a}{b && <mark>{b}</mark>}{c}</p>; })()}</div>
            {parent.shortened && <p className={styles.small}>The text goes on in the source.</p>}
            <p className={styles.small}>{parent.chunks.length} chunks: {parent.chunks.map(c => `${c.id} (${c.tokens} tokens)`).join(", ")}</p>
          </>
        )}
      </details>
      <details><summary>Citation and use checks</summary>
        <ul>{Object.entries({ ...p.citation.checks, ...p.eligibility }).map(([k, v]) => <li key={k}>{plain(k)}: {v ? "yes" : "no"}</li>)}</ul>
        <p className={styles.small}>{p.amendment.note} Recorded changes: {p.amendment.recorded_changes}. Other copies: {p.other_copies.join(", ") || "none"}.</p>
      </details>
    </li>
  );
}

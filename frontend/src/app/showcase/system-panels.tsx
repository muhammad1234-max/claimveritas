"use client";

import { useEffect, useState } from "react";
import { stages } from "./content";
import { exactSpan, fusedContribution } from "./logic";
import { CaseSelect, SectionTitle, Verdict, shortId, type PanelProps, type SystemProps } from "./showcase";
import styles from "./showcase.module.css";

export { Investigation as Demo } from "./investigation";

export function Workflow({ data, selected, chooseCase }: SystemProps) {
  const trace = data.runs[selected].trace;
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const event = trace[index];
  useEffect(() => {
    if (!playing || index >= trace.length - 1) return;
    const timer = setTimeout(() => setIndex(i => i + 1), 1100);
    return () => clearTimeout(timer);
  }, [playing, index, trace.length]);
  const effectivePlaying = playing && index < trace.length - 1;
  return <div className={styles.enter}><SectionTitle kicker="BOUNDED AGENTIC WORKFLOW" title="Follow the decisions, one event at a time." text="The routing diagram is explanatory. The player below replays authentic saved tool and graph events, without executing tools or synthesizing a trace." />
    <CaseSelect cases={data.cases} value={selected} onChange={chooseCase} />
    <div className={styles.flowGrid}>{stages.map((stage, n) => <button key={stage.id} aria-pressed={event?.node === stage.id} data-conditional={["reformulate", "mark_review"].includes(stage.id)} onClick={() => { const i = trace.findIndex(e => e.node === stage.id); if (i >= 0) { setIndex(i); setPlaying(false); } }}><span>0{n+1}</span><strong>{stage.title}</strong><small>{stage.detail}</small><em>{trace.some(e => e.node === stage.id) ? "Recorded in this run" : "Not visited in this run"}</em></button>)}</div>
    <p className={styles.muted}>Main path: decompose → retrieve → references → select/G4 → assess → decide → finalize. Conditional branches: one reformulation, or review. Persistence follows graph finalization.</p>
    <div className={styles.tracePanel}><div className={styles.cardHeading}><span className={styles.overline}>RECORDED EVENT {index+1} / {trace.length}</span><Verdict value={event?.status ?? null} /></div>
      {event && <><h2>{event.node} <span className={styles.muted}>/ {event.operation}</span></h2><p className={styles.muted}>{event.timestamp} · atomic claim {event.claim_index === null ? "—" : (event.claim_index ?? 0)+1} · reformulations {event.retry_count}</p>
        <details><summary>Recorded source identifiers and paths</summary><pre>{JSON.stringify({section_ids:event.section_ids, paths:event.paths}, null, 2)}</pre></details></>}
      <label className={styles.rangeLabel}>Execution event<input type="range" min="0" max={trace.length-1} value={index} onChange={e => {setIndex(Number(e.target.value)); setPlaying(false);}} /></label>
      <div className={styles.actions}><button disabled={index === 0} onClick={() => {setIndex(i => i-1);setPlaying(false);}}>← Event</button><button className={styles.primary} onClick={() => {if (index === trace.length-1) setIndex(0);setPlaying(!effectivePlaying);}}>{effectivePlaying ? "Pause replay" : "Play recorded trace"}</button><button disabled={index === trace.length-1} onClick={() => {setIndex(i => i+1);setPlaying(false);}}>Event →</button></div>
    </div>
  </div>;
}

export function Retrieval({ data, selected, chooseCase }: SystemProps) {
  const hits = data.retrieval[selected];
  return <div className={styles.enter}><SectionTitle kicker="HYBRID EVIDENCE DISCOVERY" title="Two signals. One ranked evidence list." text="PostgreSQL lexical search and local semantic search contribute ranking positions to Reciprocal Rank Fusion. These are the actual initial top-five records for the first atom." />
    <div className={styles.grid3}><div className={styles.card}><span className={styles.overline}>LEXICAL</span><h2>Words + legal identifiers</h2><p>PostgreSQL full-text search, ts_rank_cd and explicit identifier matching. Strong exact terminology signals.</p></div><div className={styles.card}><span className={styles.overline}>SEMANTIC</span><h2>Meaning in vector space</h2><p>384D FastEmbed vectors. Cosine similarity = 1 − distance. The best matching chunk represents each section.</p></div><div className={styles.card}><span className={styles.overline}>FUSION · k = 60</span><h2>Σ 1 / (60 + rank)</h2><p>Deduplicated section results; stable ID tie-breaking. Ranking scores are not probabilities.</p></div></div>
    <CaseSelect cases={data.cases} value={selected} onChange={chooseCase} />
    <div className={styles.tableWrap}><table><caption>Recorded initial fused rankings · {selected}</caption><thead><tr><th>Rank / section</th><th>Lexical rank</th><th>Semantic rank</th><th>Cosine similarity</th><th>RRF score</th></tr></thead><tbody>{hits.map(hit => <tr key={hit.section_id}><th scope="row"><span className={styles.rank}>{hit.rank}</span><code>{shortId(hit.section_id)}</code></th><td>{hit.ranks.lexical ?? "—"}</td><td>{hit.ranks.semantic ?? "—"}</td><td>{hit.scores.semantic?.toFixed(4) ?? "—"}</td><td><strong>{hit.rrf_score.toFixed(8)}</strong><div className={styles.bar}><span style={{width:100*hit.rrf_score/Math.max(...hits.map(h => h.rrf_score))+"%"}} /></div></td></tr>)}</tbody></table></div>
    <div className={styles.grid2}>{hits.slice(0,2).map(h => <details className={styles.card} key={h.section_id}><summary>{shortId(h.section_id)} · score calculation and chunk</summary><p>Recorded ranks contribute {fusedContribution(h.ranks.lexical,h.ranks.semantic).toFixed(8)}.</p><p>Matching chunk offsets: {h.chunk ? "["+h.chunk.start+", "+h.chunk.end+")" : "No chunk metadata in this record"}.</p><code className={styles.file}>{h.section_id}</code></details>)}</div>
    <div className={styles.callout}>Only recorded top-five fused candidates are shown. A dash means that ranking signal was absent. Full source text remains stored; the matched chunk is a retrieval aid. Audited reference expansion follows this initial ranking and is visible in saved citations and the trace.</div>
  </div>;
}

export function Citations({ data }: PanelProps) {
  const evidence = data.runs["CV-01"].atomic_results[0].evidence[0];
  const source = data.sources[evidence.canonical_section_id];
  const [proposed, setProposed] = useState(evidence.quote);
  const result = exactSpan(source.text, proposed);
  return <div className={styles.enter}><SectionTitle kicker="DETERMINISTIC TRUST BOUNDARY" title="A quotation must exist in its source." text="Try a local exact-match illustration against an unchanged frozen section. Production G4 also supports carefully defined whitespace and quotation-mark normalization with original-position mappings." />
    <div className={styles.grid2}><div className={styles.card}><p className={styles.overline}>PROPOSED QUOTATION</p><label className={styles.searchLabel}>Edit the proposed text<textarea rows={9} value={proposed} onChange={e => setProposed(e.target.value)} /></label><div className={styles.actions}><button onClick={() => setProposed(evidence.quote)}>Restore original</button><button onClick={() => setProposed(evidence.quote + " This system is automatically certified compliant.")}>Alter quotation</button></div></div>
    <div className={styles.card} aria-live="polite"><p className={styles.overline}>LOCAL EXACT-MATCH RESULT</p><Verdict value={result ? "VERIFIED" : "REJECTED"} /><h2>{result ? "Found in the specified source" : "No exact source slice"}</h2>{result ? <><p>Unicode character offsets <code>[{result.start}, {result.end})</code></p><blockquote>{result.quote}</blockquote><p className={styles.muted}>Displayed text equals the original source slice. Repeated matches use the first occurrence in this illustration.</p></> : <p>The candidate is empty or does not occur exactly in this source. No substitute quotation is returned.</p>}</div></div>
    <details className={styles.card}><summary>Inspect complete frozen source context · {shortId(evidence.canonical_section_id)}</summary><code className={styles.file}>{evidence.canonical_section_id}</code><p className={styles.muted}>{evidence.document_version} · SHA-256 {source.sha256}</p><blockquote>{source.text}</blockquote><a href={evidence.source_url} target="_blank" rel="noreferrer">Official source ↗</a></details>
    <div className={styles.callout}>This browser illustration cannot approve an application citation. The production Python G4 verifier checks the specified stored section, original offsets and provenance, then rechecks citations on save/read. Textual fidelity does not establish legal entailment or correct interpretation.</div>
  </div>;
}

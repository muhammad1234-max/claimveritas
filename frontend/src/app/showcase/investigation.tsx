"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { CitationLab, EvidencePanel } from "./evidence-panels";
import { Rankings, ReferenceGraph } from "./investigation-graph";
import { Replay } from "./investigation-replay";
import { metadata, replayFrames, sourceSlice } from "./investigation-data";
import { Verdict, money, type SystemProps } from "./showcase";
import styles from "./investigation.module.css";

const scenarios = [
  ["CV-01","Direct support"], ["CV-07","Contradiction"], ["CV-12","Audited reference"],
  ["CV-17","Evidence limit"], ["CV-13","Needs review"],
] as const;
const tabs = [["evidence","Evidence & findings"],["replay","Investigation replay"],["graph","Retrieval & references"],["lab","Citation laboratory"]] as const;
type Tab = typeof tabs[number][0];

export function Investigation(props: SystemProps) {
  const [focus, setFocus] = useState(false);
  return <InvestigationCase key={props.selected} {...props} focus={focus} setFocus={setFocus} />;
}

function InvestigationCase({ data, selected, chooseCase, present, isFullscreen, focus, setFocus }: SystemProps & {
  focus: boolean; setFocus: (change: (previous: boolean) => boolean) => void;
}) {
  const run = data.runs[selected];
  const item = data.cases.find(c => c.id === selected)!;
  const [atomIndex, setAtomIndex] = useState(0);
  const [tab, setTab] = useState<Tab>("evidence");
  const [index, setIndex] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [attemptIndex, setAttemptIndex] = useState(0);
  const atom = run.atomic_results[atomIndex] ?? run.atomic_results[0];
  const meta = metadata(atom);
  const reviews = atom.review_history ?? [];
  const frames = useMemo(() => replayFrames(run), [run]);
  const current = frames[index];
  const isPlaying = playing && index < frames.length-1;
  const guided = tab === "replay";
  const revealVerdict = !guided || current.kind === "verdict" || current.kind === "final";
  const revealChecks = !guided || ["checks","assessment","verdict","final"].includes(current.kind);
  const verified = atom.evidence.filter(e => e.verified && data.sources[e.canonical_section_id] &&
    sourceSlice(data.sources[e.canonical_section_id].text,e.quote,e.start,e.end)).length;
  useEffect(() => {
    if (!isPlaying || !guided) return;
    const timer = setTimeout(() => setIndex(i => Math.min(i+1,frames.length-1)),2400);
    return () => clearTimeout(timer);
  }, [isPlaying, guided, index, frames.length]);
  function selectStage(i:number) { setIndex(i); setPlaying(false); }
  function changeTab(value: Tab) { setTab(value); setPlaying(false); }
  function begin() { setTab("replay");setIndex(0);setPlaying(false); }
  const attempt = meta.attempts[attemptIndex] ?? meta.attempts[0];
  return <div className={styles.investigation} data-investigation-focus={focus}>
    <div className={styles.investigationHeading}><div><p className={styles.kicker}>CLAIMVERITAS / INVESTIGATION DESK</p><h1>Follow the evidence.</h1></div><div className={styles.archiveLabel}><i /> Authentic recorded OpenAI execution<span>Read-only playback · no live inference</span></div><div className={styles.viewControls}><button onClick={() => setFocus(f => !f)}>{focus ? "Exit focus view" : "Focus view"}</button>{present && <button onClick={present}>{isFullscreen ? "Exit full screen" : "Full screen"}</button>}</div></div>
    <div className={styles.scenarioBar}><div className={styles.scenarios} aria-label="Authentic investigation scenarios">{scenarios.map(([id,title]) => <button key={id} aria-pressed={selected === id} onClick={() => chooseCase(id)}><small>{id}</small>{title}</button>)}</div><label className={styles.allCases}>All 20 saved cases<select aria-label="Recorded case" value={selected} onChange={e => chooseCase(e.target.value)}>{data.cases.map(c => <option key={c.id} value={c.id}>{c.id+" · "+(c.prediction ?? "Unavailable").replaceAll("_"," ")}</option>)}</select></label></div>
    <div className={styles.investigationHero}><div className={styles.claimPanel}><div className={styles.panelTitle}><span className={styles.kicker}>SUBMITTED CLAIM · {selected}</span><span>Original user assertion</span></div><p className={styles.submittedClaim}>{run.input_text}</p><div className={styles.runFacts}><span>{run.model_id} · low reasoning</span><span>{item.latency_seconds?.toFixed(3)}s recorded run</span><span>{run.atomic_results.length} atomic {run.atomic_results.length === 1 ? "claim" : "claims"}</span></div></div>
      <div className={styles.verdictPanel} data-verdict={revealVerdict ? atom.machine_verdict : "pending"}><span className={styles.kicker}>MACHINE VERDICT</span>{revealVerdict ? <><Verdict value={atom.machine_verdict} /><p>{atom.needs_review ? "Human review requested" : "No human-review flag set"}</p></> : <><h2>Follow the investigation</h2><p>The saved verdict is revealed at the recorded decision stage.</p></>}
        <div className={styles.quoteStatus}><span>{revealChecks ? atom.evidence.length ? verified === atom.evidence.length ? "✓ Source-span integrity" : "Source-span integrity warning" : "No accepted quotation" : "Source checks appear later"}</span><strong>{revealChecks && atom.evidence.length ? verified+" / "+atom.evidence.length+" exact archive spans" : "Separate from verdict correctness"}</strong></div>
      </div></div>
    <div className={styles.commandBar}><div className={styles.tabs} role="tablist" aria-label="Investigation workspace">{tabs.map(([id,title],i) => <button key={id} id={"investigation-tab-"+id} role="tab" tabIndex={tab === id ? 0 : -1} aria-selected={tab === id} aria-controls="investigation-panel" onClick={() => changeTab(id)} onKeyDown={e => {if (!["ArrowLeft","ArrowRight","Home","End"].includes(e.key)) return;e.preventDefault();e.stopPropagation();const n = e.key === "Home" ? 0 : e.key === "End" ? tabs.length-1 : (i+(e.key === "ArrowRight" ? 1 : tabs.length-1))%tabs.length;changeTab(tabs[n][0]);document.getElementById("investigation-tab-"+tabs[n][0])?.focus();}}>{title}</button>)}</div><button className={styles.guidedButton} onClick={begin}>↺ Guided investigation</button><Link className={styles.fullResult} href={"/?run="+run.run_id}>Open Full Result ↗</Link></div>
    {run.atomic_results.length > 1 && <label className={styles.atomSelect}>Atomic result<select value={atomIndex} onChange={e => {setAtomIndex(Number(e.target.value));setAttemptIndex(0);}}>{run.atomic_results.map((a,i) => <option key={a.result_id} value={i}>Atom {i+1} · {a.machine_verdict.replaceAll("_"," ")}</option>)}</select></label>}
    <div id="investigation-panel" role="tabpanel" aria-labelledby={"investigation-tab-"+tab} className={styles.tabPanel}>
      {tab === "evidence" && <div className={styles.caseGrid}><EvidencePanel key={atom.result_id} data={data} atom={atom} /><aside className={styles.resultSummary}><span className={styles.kicker}>WHAT THE AGENT ESTABLISHED</span><h2>The recorded assessment</h2>
        <p className={styles.modelLabel}>Persisted model explanation · not a source quotation</p><p className={styles.explanation}>{atom.reasoning}</p>
        <dl><dt>Assessment conclusion</dt><dd>{meta.assessment?.conclusion ?? "Not retained"}</dd><dt>Recorded confidence</dt><dd>{meta.assessment?.confidence ?? "Not retained"}</dd><dt>Evidence-driven reformulation</dt><dd>{atom.retry_count} / 1</dd><dt>Reviewer state</dt><dd>{reviews.length ? reviews.length+" saved decision(s)" : atom.needs_review ? "Requested · no decision saved" : "No decision saved"}</dd></dl>
        {atom.review_decision && <div className={styles.finding}><strong>Saved reviewer decision: {atom.review_decision.final_verdict}</strong><p>{atom.review_decision.note}</p></div>}
        <div className={styles.interpretation}><strong>Archive status · presentation explanation</strong><p>{!atom.evidence.length ? "No accepted source span was retained. The evidence limitation must not be presented as proof that the assertion is false." : atom.needs_review ? "The recorded evidence did not support a decisive machine verdict under the workflow’s review policy. Inspect the individual findings before a human decision." : "The cited passages and recorded model findings explain this machine verdict within the indexed source. Exact quotations do not establish legal truth."}</p></div>
      </aside></div>}
      {tab === "replay" && <Replay data={data} run={run} frames={frames} index={index} playing={isPlaying} select={selectStage} toggle={() => {if(index === frames.length-1)setIndex(0);setPlaying(!isPlaying);}} />}
      {tab === "graph" && <div key={atom.result_id}><div className={styles.panelTitle}><div><span className={styles.kicker}>RECORDED EVIDENCE DISCOVERY</span><h2>From ranked candidates to cited sources</h2></div>{meta.attempts.length > 1 && <label>Recorded attempt<select value={attemptIndex} onChange={e => setAttemptIndex(Number(e.target.value))}>{meta.attempts.map((a,i) => <option key={i} value={i}>{a.retry_count === 0 ? "Initial query" : "Reformulated query"}</option>)}</select></label>}</div><p className={styles.query}>Query: {attempt.query}</p><Rankings attempt={attempt} /><ReferenceGraph key={atom.result_id+":"+attemptIndex} data={data} atom={atom} attempt={attempt} /></div>}
      {tab === "lab" && <CitationLab key={atom.result_id} data={data} evidence={atom.evidence[0]} />}
    </div>
    <div className={styles.investigationFooter}><span>Run <code>{run.run_id}</code></span><span>{item.requests} actual calls · {(item.known_input+item.known_output).toLocaleString("en-US")} tokens · {money(item.known_standard_usd)} historical estimate</span><p>Verified quotation ≠ correct legal interpretation. Research decision support; not legal advice or compliance certification. Benchmark strict multi-hop coverage: 0/5.</p></div>
  </div>;
}

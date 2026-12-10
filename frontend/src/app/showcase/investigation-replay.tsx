"use client";

import { EvidencePanel } from "./evidence-panels";
import { Rankings, ReferenceGraph } from "./investigation-graph";
import { metadata, type ReplayFrame, type Run } from "./investigation-data";
import { Verdict } from "./showcase";
import type { ShowcaseData } from "./types";
import styles from "./investigation.module.css";

export function Replay({ data, run, frames, index, playing, select, toggle }: {
  data: ShowcaseData; run: Run; frames: ReplayFrame[]; index: number; playing: boolean;
  select: (i:number) => void; toggle: () => void;
}) {
  const frame = frames[index];
  const atom = run.atomic_results[frame.atom] ?? run.atomic_results[0];
  const meta = metadata(atom);
  const attempt = meta.attempts.find(a => a.retry_count === frame.retry) ?? meta.attempts[0];
  const retainedAttempt = frame.retry === atom.retry_count;
  return <div className={styles.replay}>
    <div className={styles.replayHeader}><div><span className={styles.kicker}>AUTHENTIC RECORDED EXECUTION</span><h2>{frame.title}</h2></div><span>Stage {index+1} / {frames.length}</span></div>
    <div className={styles.replayControls}><button onClick={() => select(0)}>↺ Restart</button><button disabled={index === 0} onClick={() => select(index-1)}>← Previous stage</button><button className={styles.playButton} onClick={toggle}>{playing ? "Pause replay" : "Play investigation"}</button><button disabled={index === frames.length-1} onClick={() => select(index+1)}>Next stage →</button></div>
    <div className={styles.stageRail} aria-label="Recorded investigation stages">{frames.map((f,i) => <button key={i} aria-current={index === i ? "step" : undefined} onClick={() => select(i)}><span>{String(i+1).padStart(2,"0")}</span>{f.title}{f.retry > 0 && <small>Reformulated attempt</small>}</button>)}</div>
    <p className={styles.recordStamp}>{frame.event ? "Recorded event #"+frame.event.sequence+" · "+frame.event.timestamp+" · "+frame.event.operation+" · "+frame.event.status : "Original saved input · "+run.started_at}</p>
    <div className={styles.replayArtifact}>
      {frame.kind === "input" && <div className={styles.surface}><span className={styles.kicker}>ORIGINAL USER INPUT</span><p className={styles.replayClaim}>{run.input_text}</p><p>Claim text is the investigated assertion. It is not an official source quotation.</p></div>}
      {frame.kind === "decompose" && <div className={styles.surface}><h3>{run.atomic_results.length} retained atomic {run.atomic_results.length === 1 ? "claim" : "claims"}</h3>{run.atomic_results.map((a,i) => <div key={a.result_id} className={styles.atomicPassage}><span>Atom {i+1} · original input [{metadata(a).claim.start}, {metadata(a).claim.end})</span><p>{a.atomic_claim}</p></div>)}</div>}
      {frame.kind === "retrieve" && <><p className={styles.query}>Recorded query: {attempt.query}</p><Rankings attempt={attempt} /></>}
      {frame.kind === "references" && <ReferenceGraph key={frame.atom+":"+frame.retry} data={data} atom={atom} attempt={attempt} revealSelection={false} />}
      {(frame.kind === "selection" || frame.kind === "checks") && (retainedAttempt ? <><p className={styles.notice}>{frame.kind === "selection" ? "These are the accepted selected spans retained in the saved result. Raw rejected model proposals are not retained. Their saved verification status reflects the completed run." : "The completed selection-and-verification event is recorded. Each span below is also checked against its exact original archive offsets before this page displays it."}</p><EvidencePanel key={atom.result_id} data={data} atom={atom} /></> : <p className={styles.notice}>This earlier attempt completed at the recorded timestamp. Per-attempt proposed spans were not retained. Final-attempt quotations are not attributed to this earlier event.</p>)}
      {frame.kind === "assessment" && (retainedAttempt ? <div className={styles.surface}><span className={styles.kicker}>RETAINED ASSESSMENT</span><h3>Conclusion: {meta.assessment?.conclusion ?? "not retained"}</h3><p>Recorded confidence: {meta.assessment?.confidence ?? "not retained"}</p>{meta.assessment?.judgments.length ? meta.assessment.judgments.map(j => <div key={j.evidence_id} className={styles.finding}><strong>{j.evidence_id.toUpperCase()} · {j.relation}</strong><p>{j.explanation}</p></div>) : <p>No evidence-specific model judgment was retained. Empty evidence can follow deterministic insufficient-evidence routing; an assessment-node event alone does not establish a hosted assessment call.</p>}</div> : <p className={styles.notice}>Earlier-attempt assessment content is not retained in this result. The completion event is authentic; the final assessment is not substituted for it.</p>)}
      {frame.kind === "reformulate" && <div className={styles.surface}><h3>One bounded evidence-driven reformulation</h3><p>The next retrieval attempt’s saved query:</p><p className={styles.replayClaim}>{meta.attempts.find(a => a.retry_count > frame.retry)?.query ?? meta.attempts.find(a => a.retry_count === frame.retry && a.retry_count > 0)?.query ?? "Query not retained for this event."}</p><p>This graph action is distinct from an HTTP retry. No request is dispatched during replay.</p></div>}
      {frame.kind === "verdict" && (retainedAttempt ? <div className={styles.surface}><span className={styles.kicker}>FINAL RETAINED ATOMIC DECISION</span><Verdict value={atom.machine_verdict} /><p className={styles.replayClaim}>{atom.reasoning}</p><p>{atom.needs_review ? "Human review was requested." : "No human-review flag was set."} Original machine verdict is preserved.</p></div> : <p className={styles.notice}>The earlier decision led to another bounded attempt. Its transient verdict is not retained as the final machine verdict.</p>)}
      {frame.kind === "final" && <div className={styles.surface}><span className={styles.kicker}>ARCHIVED PERSISTED RESULT</span><h3>Completed and saved</h3>{run.atomic_results.map(a => <div key={a.result_id} className={styles.finalAtom}><Verdict value={a.machine_verdict} /><p>{a.atomic_claim}</p></div>)}<code>Run {run.run_id}</code><p>Saved completion: {run.completed_at}. Open Full Result for database-backed read-back and existing reviewer controls.</p></div>}
    </div>
    <p className={styles.small}>Stage order and timestamps are recorded. Playback pacing is explanatory presentation timing. Hybrid retrieval is one recorded operation; separate lexical/semantic tool events are not invented.</p>
  </div>;
}

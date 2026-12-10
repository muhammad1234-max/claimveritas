"use client";

import { useEffect, useRef, useState } from "react";
import { exactSpan } from "./logic";
import { metadata, sectionLabel, sourceSlice, type Atom, type Evidence } from "./investigation-data";
import type { ShowcaseData } from "./types";
import styles from "./investigation.module.css";

export function SourceViewer({ data, sectionId, evidence, localMatch, initialOpen = false }: {
  data: ShowcaseData; sectionId: string; evidence?: Evidence;
  localMatch?: { quote: string; start: number; end: number };
  initialOpen?: boolean;
}) {
  const [open, setOpen] = useState(initialOpen);
  const area = useRef<HTMLDivElement>(null);
  const mark = useRef<HTMLElement>(null);
  const source = data.sources[sectionId];
  const span = localMatch ?? (evidence?.verified ? evidence : undefined);
  const parts = source && span ? sourceSlice(source.text, span.quote, span.start, span.end) : null;
  useEffect(() => {
    if (open && area.current && mark.current) {
      const top = mark.current.getBoundingClientRect().top - area.current.getBoundingClientRect().top;
      area.current.scrollTop = Math.max(0, area.current.scrollTop + top - 65);
    }
  }, [open, sectionId, span?.start]);
  if (!source) return <p>Original context is unavailable in this archive.</p>;
  return <div className={styles.sourceViewer}>
    <button aria-expanded={open} onClick={() => setOpen(o => !o)}>
      {open ? "Close source viewer" : "Inspect original source"} <span>{parts ? "↗ exact span highlighted" : "↗ frozen context"}</span>
    </button>
    {open && <div className={styles.sourceBody}>
      <div className={styles.sourceHeading}><strong>{sectionLabel(sectionId)}</strong><a href={source.source_url} target="_blank" rel="noreferrer">Official legal source ↗</a></div>
      <p>Original stored section · Unicode code points · {parts ? localMatch ? "client-side candidate match only; not a G4 decision" : "highlight is the saved G4 quotation" : "context only; no accepted quotation marked"}</p>
      <p>Layout whitespace is compacted visually. Original characters, copied quotations and Unicode offsets are unchanged.</p>
      <div ref={area} className={styles.sourceText} tabIndex={0} aria-label="Original source text">
        {parts ? <>{parts.before}<mark ref={mark}>{parts.selected}</mark>{parts.after}</> : source.text}
      </div>
      <details><summary>Source identity and edition</summary><code>{sectionId}</code><code>{source.document_version}</code><code>SHA-256 {source.sha256}</code></details>
    </div>}
  </div>;
}

export function EvidenceCard({ data, atom, index }: {
  data: ShowcaseData; atom: Atom; index: number;
}) {
  const evidence = atom.evidence[index];
  const [copyStatus, setCopyStatus] = useState("");
  if (!evidence) return null;
  const source = data.sources[evidence.canonical_section_id];
  const parts = source && evidence.verified
    ? sourceSlice(source.text, evidence.quote, evidence.start, evidence.end) : null;
  if (!parts) return <p role="alert" className={styles.notice}>Citation withheld: the specified original span failed the local archive integrity check.</p>;
  const judgment = metadata(atom).assessment?.judgments.find(j => j.evidence_id === "e" + (index + 1));
  async function copy() {
    try {
      await navigator.clipboard.writeText(evidence.quote);
      setCopyStatus("Exact original quotation copied.");
    } catch { setCopyStatus("Clipboard unavailable. Select the original quotation to copy it."); }
  }
  return <article className={styles.evidenceCard}>
    <div className={styles.evidenceHeader}><div><span className={styles.kicker}>SELECTED EVIDENCE · E{index+1}</span><h2>{sectionLabel(evidence.canonical_section_id)}</h2></div><span className={styles.relationship} data-role={evidence.role}>{evidence.role === "context" ? "Contextual" : evidence.role}</span></div>
    <div className={styles.verifiedLine}><span>✓ G4 verified source span</span><code>[{evidence.start}, {evidence.end})</code><a href={evidence.source_url} target="_blank" rel="noreferrer">Official source ↗</a></div>
    <blockquote className={styles.quotation} data-citation={evidence.canonical_section_id}>{parts.selected}</blockquote>
    {judgment && <div className={styles.finding}><span className={styles.kicker}>RECORDED MODEL FINDING FOR THIS PASSAGE</span><p>{judgment.explanation}</p></div>}
    <div className={styles.citationActions}><button onClick={copy}>Copy exact quotation</button><span>{evidence.retrieval_method === "reference_hop" ? "Reached through a recorded audited path" : "Selected from initial hybrid retrieval"}</span></div>
    {copyStatus && <p role="status">{copyStatus}</p>}
    <SourceViewer key={evidence.canonical_section_id + ":" + evidence.start} data={data} sectionId={evidence.canonical_section_id} evidence={evidence} />
    <details className={styles.technical}><summary>Citation provenance and recorded path</summary>
      <dl><dt>Canonical section ID</dt><dd><code>{evidence.canonical_section_id}</code></dd><dt>Edition</dt><dd>{evidence.document_version}</dd><dt>Unicode span</dt><dd>[{evidence.start}, {evidence.end}) · end exclusive</dd><dt>Retrieval origin</dt><dd>{evidence.retrieval_method}</dd><dt>Evidence relationship</dt><dd>{evidence.role} · recorded model assessment</dd></dl>
      {evidence.retrieval_path.length ? <ol className={styles.pathList}>{evidence.retrieval_path.map((step, i) => <li key={i}><strong>{sectionLabel(step.from_section_id)} → {sectionLabel(step.to_section_id)}</strong><span>{step.kind === "containment" ? "Structural containment" : "Audited reference"} · {step.reference_label}</span>{step.reference_id && <code>Occurrence {step.reference_id}</code>}</li>)}</ol> : <p>Initial retrieval result; no traversal path attributed to this citation.</p>}
    </details>
  </article>;
}

export function EvidencePanel({ data, atom }: { data: ShowcaseData; atom: Atom }) {
  const [selected, setSelected] = useState(0);
  if (!atom.evidence.length) return <div className={styles.noEvidence}>
    <span className={styles.kicker}>EVIDENCE LIMITATION</span><h2>No accepted source quotation</h2>
    <p>This saved result contains no verified evidence span for the investigated assertion. The absence of accepted evidence does not establish that the assertion is false.</p>
    <p>Inspect the recorded retrieval and reformulation in the replay. The system’s assessment remains separate from the local source-span check.</p>
  </div>;
  return <div><div className={styles.panelTitle}><div><span className={styles.kicker}>THE EVIDENCE FILE</span><h2>What the system cited</h2></div><span>{atom.evidence.length} accepted {atom.evidence.length === 1 ? "span" : "spans"}</span></div>
    {atom.evidence.length > 1 && <div className={styles.evidencePicker} aria-label="Selected evidence passages">{atom.evidence.map((e,i) => <button key={i} aria-pressed={selected === i} onClick={() => setSelected(i)}><small>E{i+1}</small><strong>{sectionLabel(e.canonical_section_id)}</strong><span>{e.role}</span></button>)}</div>}
    <EvidenceCard key={selected} data={data} atom={atom} index={selected} />
  </div>;
}

export function CitationLab({ data, evidence }: { data: ShowcaseData; evidence?: Evidence }) {
  const [candidate, setCandidate] = useState(evidence?.quote ?? "");
  const source = evidence && data.sources[evidence.canonical_section_id];
  if (!evidence || !source) return <div className={styles.noEvidence}><h2>No accepted quotation to test in this scenario</h2><p>Choose a case with saved evidence. No source passage is substituted for an insufficient-evidence result.</p></div>;
  const result = exactSpan(source.text, candidate);
  const parts = result ? sourceSlice(source.text, result.quote, result.start, result.end) : null;
  return <div><div className={styles.panelTitle}><div><span className={styles.kicker}>OFFLINE CITATION LABORATORY</span><h2>Change the words. Inspect the boundary.</h2></div><span>Client-side exact substring check</span></div>
    <p className={styles.notice}>This local illustration uses the selected frozen section. It does not execute Python G4, its normalization rules or full provenance checks. Production citations still require G4.</p>
    <div className={styles.labGrid}><div className={styles.surface}><label>Candidate quotation<textarea rows={9} value={candidate} onChange={e => setCandidate(e.target.value)} /></label><div className={styles.controlRow}><button onClick={() => setCandidate(evidence.quote)}>Restore saved quotation</button><button onClick={() => setCandidate(evidence.quote + " This guarantees automatic legal certification.")}>Alter candidate</button></div></div>
      <div className={styles.surface} aria-live="polite"><span className={styles.integrity} data-pass={Boolean(parts)}>{parts ? "EXACT MATCH" : "REJECTED"}</span><h2>{parts ? "Original source slice found" : "No exact matching source span"}</h2><p>{parts && result ? "Unicode offsets ["+result.start+", "+result.end+"). First exact occurrence is used." : "Empty or altered candidates return no verified source quotation."}</p><p className={styles.labSource}>{sectionLabel(evidence.canonical_section_id)}</p>{parts && <blockquote className={styles.quotation}>{parts.selected}</blockquote>}</div></div>
    <SourceViewer key={evidence.canonical_section_id + (result?.start ?? "invalid") + candidate} data={data} sectionId={evidence.canonical_section_id} localMatch={result ?? undefined} initialOpen />
  </div>;
}

"use client";

import { useId, useState } from "react";
import { SourceViewer } from "./evidence-panels";
import { investigationGraph, sectionLabel, type Atom, type Attempt } from "./investigation-data";
import type { ShowcaseData } from "./types";
import styles from "./investigation.module.css";

export function Rankings({ attempt }: { attempt: Attempt }) {
  return <div className={styles.rankingPanel}>
    <div className={styles.signalHeaders}><span>LEXICAL <small>PostgreSQL ts_rank_cd + legal identifiers</small></span><b>+</b><span>SEMANTIC <small>384D local vectors · cosine similarity</small></span><b>→</b><span>FUSION <small>RRF · k = 60</small></span></div>
    <div className={styles.tableScroll}><table><caption>Actual recorded top-five fused candidates. Signal ranks are retained contributors, not complete standalone search lists.</caption><thead><tr><th>Rank / section</th><th>Lexical rank</th><th>Semantic rank</th><th>Cosine</th><th>RRF</th></tr></thead><tbody>{attempt.initial.map(hit => <tr key={hit.section_id}><th scope="row"><b>#{hit.rank}</b> {sectionLabel(hit.section_id)}</th><td>{hit.ranks?.lexical ?? "—"}</td><td>{hit.ranks?.semantic ?? "—"}</td><td>{hit.scores?.semantic?.toFixed(4) ?? "—"}</td><td>{hit.rrf_score?.toFixed(6) ?? "—"}</td></tr>)}</tbody></table></div>
    <p className={styles.small}>A dash indicates no recorded contribution from that signal. Relevance scores do not prove applicability or entailment.</p>
  </div>;
}

export function ReferenceGraph({ data, atom, attempt, revealSelection = true }: {
  data: ShowcaseData; atom: Atom; attempt: Attempt; revealSelection?: boolean;
}) {
  const graph = investigationGraph(atom, attempt);
  const [selected, setSelected] = useState(graph.nodes[0]?.id ?? "");
  const marker = useId();
  const node = graph.nodes.find(n => n.id === selected) ?? graph.nodes[0];
  const groups = [
    graph.nodes.filter(n => n.initial),
    graph.nodes.filter(n => !n.initial && !n.traversed),
    graph.nodes.filter(n => !n.initial && n.traversed),
  ];
  const coordinates = new Map<string, {x:number;y:number}>();
  groups.forEach((group, lane) => group.forEach((n,i) => coordinates.set(n.id,{x:lane*280+20,y:i*88+46})));
  const height = Math.max(220, Math.max(...groups.map(g => g.length))*88+50);
  const evidence = revealSelection ? atom.evidence.filter(e => e.canonical_section_id === node?.id) : [];
  return <div className={styles.graphArea}>
    <div className={styles.graphLegend}><span>○ Initially retrieved</span><span>◇ Traversed result</span><span>● Selected evidence</span><span>— Audited reference</span><span>┄ Structural containment</span></div>
    <div className={styles.graphCanvas}><svg viewBox={"0 0 840 "+height} role="group" aria-label="Recorded retrieval and audited reference graph">
      <defs><marker id={marker} markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7" fill="#71bdae" /></marker></defs>
      {["INITIAL TOP FIVE","PATH INTERMEDIATES","REFERENCE RESULTS"].map((title,i) => <text key={title} x={i*280+22} y="20" className={styles.laneLabel}>{title}</text>)}
      {graph.edges.map((e,i) => {
        const from = coordinates.get(e.from_section_id)!;
        const to = coordinates.get(e.to_section_id)!;
        const forward = to.x > from.x;
        const x1 = from.x+(forward ? 220 : 0), x2 = to.x+(forward ? 0 : 220);
        return <path key={i} d={"M"+x1+" "+(from.y+29)+" C"+(x1+(forward ? 40 : -35))+" "+(from.y+29)+","+(x2+(forward ? -40 : 35))+" "+(to.y+29)+","+x2+" "+(to.y+29)} className={styles.graphEdge} data-kind={e.kind} markerEnd={"url(#"+marker+")"}><title>{e.kind+": "+sectionLabel(e.from_section_id)+" → "+sectionLabel(e.to_section_id)}</title></path>;
      })}
      {graph.nodes.map(n => {
        const p = coordinates.get(n.id)!;
        return <g key={n.id} role="button" tabIndex={0} aria-label={sectionLabel(n.id) + (revealSelection && n.selected ? " · selected evidence" : "")} aria-pressed={node?.id === n.id} className={styles.graphNode} data-cited={revealSelection && n.selected} onClick={() => setSelected(n.id)} onKeyDown={e => {if (e.key === "Enter" || e.key === " ") {e.preventDefault();setSelected(n.id);}}}>
          <rect x={p.x} y={p.y} width="220" height="60" rx="8" />
          <text x={p.x+14} y={p.y+25}>{n.id.split(":").at(-1)}</text>
          <text x={p.x+14} y={p.y+44} className={styles.nodeDetail}>{n.initial ? "initial" : n.traversed ? "traversed" : "path intermediate"}{revealSelection ? n.selected ? " · cited" : " · not cited by exact ID" : ""}</text>
        </g>;
      })}
    </svg></div>
    {node && <div className={styles.nodeInspector} aria-live="polite"><div><span className={styles.kicker}>SELECTED GRAPH NODE</span><h3>{sectionLabel(node.id)}</h3><p>{node.initial ? "Initially retrieved" : node.traversed ? "Recorded traversal result" : "Recorded path intermediate"}{revealSelection ? node.selected ? " · used in final citation set" : " · no final citation uses this exact section ID" : " · final selection is revealed later"}</p></div><SourceViewer key={node.id} data={data} sectionId={node.id} evidence={evidence[0]} />{evidence.map((e,i) => <p className={styles.small} key={i}>Accepted span [{e.start}, {e.end}) · {e.role}</p>)}</div>}
    <details className={styles.graphPaths}><summary>{graph.edges.filter(e => e.kind === "reference").length} recorded audited reference {graph.edges.filter(e => e.kind === "reference").length === 1 ? "edge" : "edges"} · inspect direction and occurrences</summary>
      {graph.edges.length ? graph.edges.map((e,i) => <div key={i}><strong>{sectionLabel(e.from_section_id)} → {sectionLabel(e.to_section_id)}</strong><p>{e.kind === "reference" ? "Audited reference occurrence" : "Structural containment, not a reference hop"}</p>{e.reference_id || e.id ? <code>{e.reference_id ?? e.id}</code> : null}</div>) : <p>No reference or containment edge was recorded for this attempt.</p>}
    </details>
    <p className={styles.notice}>Edges come from this attempt’s recorded paths. Traversal is not evidence of successful multi-hop reasoning. The final benchmark’s strict necessary-evidence coverage remains 0/5.</p>
  </div>;
}

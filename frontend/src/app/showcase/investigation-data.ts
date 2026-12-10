import type { ShowcaseData, TraceEvent } from "./types";

export type Run = ShowcaseData["runs"][string];
export type Atom = Run["atomic_results"][number];
export type Evidence = Atom["evidence"][number];
export type PathStep = {
  from_section_id: string;
  to_section_id: string;
  kind: "reference" | "containment";
  verified?: boolean;
  reference_id?: string | null;
  id?: string;
  mention?: string;
};
export type RecordedHit = {
  section_id: string;
  rank: number;
  ranks?: { lexical?: number; semantic?: number };
  scores?: { lexical?: number; semantic?: number };
  rrf_score?: number;
  path: PathStep[];
  origin: string;
  hop_depth: number;
};
export type Attempt = {
  query: string;
  retry_count: number;
  initial: RecordedHit[];
  references: { results: RecordedHit[]; trusted_occurrences: number };
};
export type Meta = {
  claim: { start: number; end: number; text: string };
  attempts: Attempt[];
  assessment: {
    conclusion: string;
    confidence: string;
    judgments: { evidence_id: string; relation: string; explanation: string }[];
  } | null;
  reason: string;
};

// This archive is generated from validated public RunResponse contracts.
// Tests check these retained metadata shapes against every exported result.
export function metadata(atom: Atom): Meta {
  return atom.workflow_metadata as unknown as Meta;
}

export function sectionLabel(id: string) {
  const label = id.split(":").at(-1) ?? id;
  return label.replace(/^ART_(\d+)/, "Article $1")
    .replace(/^ANNEX_([IVX]+)/, "Annex $1")
    .replace(/_P(\d+)/g, " · paragraph $1")
    .replace(/_POINT_/g, " · point ").replace(/_ITEM_/g, " · item ")
    .replaceAll("_", " ");
}

/** Match the specified original offsets; never search another occurrence. */
export function sourceSlice(source: string, quote: string, start: number, end: number) {
  const chars = Array.from(source);
  if (!quote || !Number.isInteger(start) || !Number.isInteger(end) ||
    start < 0 || end <= start || end > chars.length) return null;
  if (chars.slice(start, end).join("") !== quote) return null;
  return {
    before: chars.slice(0, start).join(""),
    selected: chars.slice(start, end).join(""),
    after: chars.slice(end).join(""),
  };
}

export function investigationGraph(atom: Atom, attempt: Attempt) {
  const nodes = new Map<string, { id: string; initial: boolean; traversed: boolean; selected: boolean }>();
  const add = (id: string) => {
    if (!nodes.has(id)) nodes.set(id, { id, initial: false, traversed: false, selected: false });
    return nodes.get(id)!;
  };
  for (const hit of attempt.initial) add(hit.section_id).initial = true;
  const edges = new Map<string, PathStep>();
  for (const hit of attempt.references.results) {
    if (hit.path.some(edge => edge.kind === "reference" && edge.verified !== true)) continue;
    add(hit.section_id).traversed = true;
    for (const edge of hit.path) {
      add(edge.from_section_id); add(edge.to_section_id);
      // Only actual recorded containment steps and explicitly audited edges.
      if (edge.kind === "reference" && edge.verified !== true) continue;
      const key = [edge.from_section_id, edge.to_section_id, edge.kind, edge.reference_id ?? edge.id ?? ""].join("|");
      edges.set(key, edge);
    }
  }
  for (const e of atom.evidence) {
    // Retained evidence belongs to the final attempt, not an earlier retry.
    if (attempt === metadata(atom).attempts.at(-1)) add(e.canonical_section_id).selected = true;
  }
  return { nodes: [...nodes.values()], edges: [...edges.values()] };
}

export type ReplayFrame = {
  kind: "input" | "decompose" | "retrieve" | "references" | "selection" | "checks" | "assessment" | "reformulate" | "verdict" | "final";
  title: string;
  event?: TraceEvent;
  atom: number;
  retry: number;
};

/** Frames follow real completion-event order; missing stages are not invented. */
export function replayFrames(run: Run): ReplayFrame[] {
  const frames: ReplayFrame[] = [{ kind: "input", title: "Submitted claim", atom: 0, retry: 0 }];
  for (const event of run.trace) {
    if (event.status !== "ok") continue;
    let kind: ReplayFrame["kind"] | undefined;
    let title = "";
    if (event.operation === "decompose") { kind = "decompose"; title = "Atomic decomposition"; }
    if (event.operation === "retrieved_sections") { kind = "retrieve"; title = "Hybrid retrieval + fused ranks"; }
    if (event.operation === "linked_sections") { kind = "references"; title = "Audited reference traversal"; }
    if (event.operation === "Selection") { kind = "selection"; title = "Model evidence selection"; }
    if (event.operation === "select_and_verify_spans") { kind = "checks"; title = "Deterministic quotation checks"; }
    if (event.operation === "assess_evidence") { kind = "assessment"; title = "Evidence assessment / routing"; }
    if (event.operation === "reformulate") { kind = "reformulate"; title = "Bounded query reformulation"; }
    if (event.operation === "decide") { kind = "verdict"; title = "Deterministic verdict routing"; }
    if (event.operation === "finalize") { kind = "final"; title = "Finalized saved result"; }
    if (kind) frames.push({ kind, title, event, atom: event.claim_index ?? 0, retry: event.retry_count });
  }
  return frames;
}

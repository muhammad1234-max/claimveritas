// Types of the local retrieval explorer. Its routes are not part of the public API contract.
export type Mode = "exact" | "lexical" | "semantic" | "hybrid";
export type System = "phase_2a" | "improved" | "signals" | "laws_in_parallel" | "planner";
export type Settings = {
  system: System; mode: Mode; top_k: number; lexical_limit: number; semantic_limit: number; rerank: boolean; references: boolean; reference_hops: number;
};
export type Segment = { start: number; end: number; pdf_page: number; text: string };
export type Step = { relation: string; direction: string; source_id: string; target_id: string; reference_text: string; pdf_page: number; verification: string };
export type Provision = {
  provision_id: string; citation_key: string; label: string; instrument_title: string; role: string; heading: string | null; hierarchy: string[];
  jurisdiction: string; text_class: "EXACT_SOURCE_TEXT" | "SCANNED_TEXT_UNCHECKED" | "NOT_SHOWN"; segments: Segment[]; text_shortened: boolean;
  pdf_page: number; url: string; publisher: string; other_copies: string[]; copies_differ: boolean; warnings: string[];
  amendment: { applicability: string; recorded_changes: number; chain_complete: boolean | null; note: string };
  eligibility: Record<string, boolean>;
  matching_chunk: { chunk_id: number; provision_id: string; start: number; end: number; tokens: number } | null;
  retrieval: {
    origin: string; rank: number | null; fused_rank: number | null; score: number | null; exact_match: string | null; channel_ranks: Record<string, number>;
    channel_scores: Record<string, number>; adjustments: Record<string, number>; rerank_score: number | null; hop: number | null;
    reference_paths: { hops: number; steps: Step[] }[]; why: string;
  };
  citation: { valid: boolean; checks: Record<string, boolean> };
};
export type Package = {
  query: string; query_analysis: Record<string, unknown>; retrieval_configuration: Record<string, unknown>;
  primary_provisions: Provision[]; judicial_material: Provision[]; exceptions: Provision[]; definitions: Provision[]; related_provisions: Provision[];
  amendments: { id: string; relation: string; target_provision: string | null; amending_title: string; printed_date: string | null; words: string; url: string; pdf_page: number }[];
  source_limitations: string[]; missing_information: string[];
  unresolved_references: { source_id: string; reference_text: string; resolution: string }[];
  coverage_status: { status: string; reasons: string[]; warnings: string[]; note: string };
  timing: Record<string, number>; disclaimer: string;
  system: System; system_name: string; assessment: Assessment | null; research: Research | null;
};
export type Assessment = {
  retrieval_status: string; evidence_assessment: string; jurisdiction_status: string; jurisdiction_matters: boolean; version_status: string;
  quotation_status: string; answer_generation_allowed: false; missing_facts: string[]; warnings: string[]; reason_codes: string[];
};
export type Research = {
  searched_words: Record<string, string[]>; dictionary: [string, string][];
  jurisdiction: { status: string; authorities: string[]; candidates: string[]; places: string[]; cooperative_society: boolean; basis: string[] };
  excluded_laws: { title: string; basis: string; source: string }[]; laws: { title: string; score: number }[];
  plan: Record<string, unknown> | null;
  candidates: { key: string; before_reranking: number; place: number; score: number; reranker: number | null; ranks: Record<string, number> }[];
};
export type Parent = {
  provision_id: string; text: string; shortened: boolean; start: number; pdf_page: number; end_page: number; hierarchy: string[]; text_status: string;
  clauses: string[]; chunks: { id: number; provision_id: string; start: number; end: number; tokens: number }[];
};

export const defaults: Settings = { system: "improved", mode: "hybrid", top_k: 10, lexical_limit: 50, semantic_limit: 50, rerank: false, references: true, reference_hops: 1 };

async function read<T>(response: Response): Promise<T> {
  const body = await response.json().catch(() => null);
  if (!response.ok) throw new Error(body?.error?.message ?? "The search did not work. Check that the local service is running.");
  return body as T;
}
export const search = (query: string, settings: Settings, signal: AbortSignal) =>
  fetch("/api/v1/dev/retrieval/search", {
    method: "POST", signal, headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query, ...settings }),
  }).then(read<Package>);
export const openProvision = (id: string, signal: AbortSignal) =>
  fetch("/api/v1/dev/retrieval/provisions/" + encodeURIComponent(id), { signal }).then(read<Parent>);

/** Marks one part of a text by its offsets. The text itself stays as it is. */
export function split(text: string, start: number, mark: { start: number; end: number } | null): [string, string, string] {
  if (!mark) return [text, "", ""];
  const a = Math.min(Math.max(mark.start - start, 0), text.length);
  const b = Math.min(Math.max(mark.end - start, a), text.length);
  return [text.slice(0, a), text.slice(a, b), text.slice(b)];
}

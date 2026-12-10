import type { components } from "@/lib/api.generated";

export type Ratio = { count: number; total: number; percent: number | null };
export type Case = {
  id: string; claim: string; category: string; reference: string;
  prediction: string | null; status: string; run_id: string;
  requests: number; known_input: number; known_output: number;
  reasoning: number | null; known_standard_usd: number; latency_seconds: number | null;
};
export type Hit = {
  section_id: string; rank: number; ranks: { lexical?: number; semantic?: number };
  scores: { lexical?: number; semantic?: number }; rrf_score: number;
  chunk?: { start: number; end: number; ordinal: number };
};
export type TraceEvent = {
  node: string; operation: string; status: string; timestamp: string;
  sequence: number; claim_index: number | null; retry_count: number;
  section_ids: string[]; paths: unknown[];
};
export type ShowcaseData = {
  evaluated_commit: string; execution_commit: string; model: string; reasoning_effort: string;
  summary: {
    status_counts: Record<string, number>; accuracy: Ratio; retrieval_at_5: Ratio;
    retrieval_recall_at_5: { micro: Ratio; macro_percent: number };
    insufficient_recall: Ratio; quote_integrity: Ratio; tool_success: Ratio;
    multi_hop_evidence_success: Ratio; review_rate: Ratio; abstention_rate: Ratio;
    accuracy_wilson_95: { low_percent: number; high_percent: number };
    latency: { p50: number; p95: number }; confusion_matrix: Record<string, Record<string, number>>;
    known_token_totals: { input_tokens: number; output_tokens: number; total_tokens: number; reasoning_tokens_known: number };
    per_category: Record<string, { cases: number; accuracy: Ratio }>;
    estimated_cost_usd: number; benchmark_sha256: string; source_sha256: string;
    reference_provenance: string;
  };
  cases: Case[];
  runs: Record<string, Omit<components["schemas"]["RunResponse"], "trace"> & {trace: TraceEvent[]}>;
  sources: Record<string, { text: string; sha256: string; source_url: string; document_version: string }>;
  retrieval: Record<string, Hit[]>;
  journey: { name: string; verdicts: number; cases: number }[];
  stage_usage: Record<string, { requests: number; input_tokens: number; output_tokens: number; reasoning_tokens: number; api_latency_ms: number }>;
  source_files: Record<string, string>;
};

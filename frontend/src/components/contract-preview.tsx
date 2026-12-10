import type { components } from "@/lib/api.generated";
import { previewQuote } from "@/lib/preview-quote";

type Run = components["schemas"]["RunResponse"];

export function ContractPreview({ run }: { run: Run }) {
  return <section aria-label="Synthetic API response">
    {run.atomic_results.map((result) => <article key={result.result_id}>
      <span className="badge">{result.machine_verdict}</span>
      <h2>{result.atomic_claim}</h2>
      <p>{result.reasoning}</p>
      {result.evidence.length === 0 && <p className="metadata">No evidence in this fixture.</p>}
      {result.evidence.map((span, index) => {
        const quote = previewQuote(run.document_version, run.corpus_sha256, span);
        if (quote === null) return null;
        return <div key={`${span.canonical_section_id}-${index}`}>
          <p className="metadata">Quotation checked against the synthetic source.</p>
          <blockquote>{quote}</blockquote>
          <p className="metadata">{span.canonical_section_id} · {span.document_version} · code-point offsets {span.start}–{span.end}</p>
        </div>;
      })}
      {result.needs_review && <p className="metadata">Human review requested.</p>}
      {result.review_decision && <p className="metadata">Synthetic review: {result.review_decision.final_verdict} — {result.review_decision.note}</p>}
    </article>)}
  </section>;
}

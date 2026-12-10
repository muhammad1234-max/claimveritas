import { createHash } from "node:crypto";
import source from "../../../contracts/fixtures/synthetic_source.json" with { type: "json" };
import type { components } from "./api.generated";

type Span = components["schemas"]["EvidenceSpan"];
const characters = Array.from(source.raw_text);
const corpusHash = createHash("sha256").update(source.raw_text, "utf8").digest("hex");

// The static preview has one authoritative source. Future DB runs use the backend serializer.
export function previewQuote(version: string, hash: string, span: Span): string | null {
  if (
    !span || span.verified !== true ||
    version !== source.document_version || version !== span.document_version ||
    hash !== corpusHash || span.canonical_section_id !== source.canonical_section_id ||
    span.source_url !== source.source_url ||
    !Number.isInteger(span.start) || !Number.isInteger(span.end) ||
    span.start < 0 || span.end <= span.start || span.end > characters.length
  ) return null;
  const original = characters.slice(span.start, span.end).join("");
  return original.trim() && original === span.quote ? original : null;
}

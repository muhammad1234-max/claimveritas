/** Presentation-only exact-match illustration over a pinned original text. */
export function exactSpan(source: string, proposed: string) {
  if (!proposed.trim()) return null;
  const offset = source.indexOf(proposed);
  if (offset < 0) return null;
  const start = Array.from(source.slice(0, offset)).length;
  const end = start + Array.from(proposed).length;
  const quote = Array.from(source).slice(start, end).join("");
  return quote === proposed ? { start, end, quote } : null;
}

export function fusedContribution(lexical?: number, semantic?: number) {
  return [lexical, semantic].reduce<number>((sum, rank) => sum + (rank ? 1 / (60 + rank) : 0), 0);
}

export function matchCase(
  item: { id: string; claim: string; category: string; prediction: string | null },
  query: string, verdict: string, category: string,
) {
  return (item.id + " " + item.claim).toLowerCase().includes(query.toLowerCase()) &&
    (!verdict || verdict === "all" || item.prediction === verdict) &&
    (!category || category === "all" || item.category === category);
}

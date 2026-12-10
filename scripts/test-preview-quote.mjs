import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire, registerHooks } from "node:module";
import fixture from "../contracts/fixtures/mock_run.json" with { type: "json" };
import source from "../contracts/fixtures/synthetic_source.json" with { type: "json" };

// Render the real Next server component with hostile props using the installed
// React and TypeScript. The test loader handles only this component and its alias.
const frontend = createRequire(new URL("../frontend/package.json", import.meta.url));
const ts = frontend("typescript");
const { createElement } = frontend("react");
const { renderToStaticMarkup } = frontend("react-dom/server");
const componentURL = new URL("../frontend/src/components/contract-preview.tsx", import.meta.url);
const guardURL = new URL("../frontend/src/lib/preview-quote.ts", import.meta.url);
registerHooks({
  resolve(specifier, context, next) {
    if (specifier === "@/lib/preview-quote" && context.parentURL === componentURL.href) {
      return { url: guardURL.href, format: "module-typescript", shortCircuit: true };
    }
    return next(specifier, context);
  },
  load(url, context, next) {
    if (url !== componentURL.href) return next(url, context);
    const { outputText } = ts.transpileModule(readFileSync(componentURL, "utf8"), {
      fileName: "contract-preview.tsx",
      compilerOptions: { jsx: ts.JsxEmit.ReactJSX, module: ts.ModuleKind.ESNext },
    });
    return { source: outputText, format: "module", shortCircuit: true };
  },
});
const { ContractPreview } = await import(componentURL.href);
const render = (run) => renderToStaticMarkup(createElement(ContractPreview, { run }));
const span = fixture.atomic_results[0].evidence[0];
const original = Array.from(source.raw_text).slice(span.start, span.end).join("");
const html = render(fixture);
assert.deepEqual([...html.matchAll(/<blockquote>(.*?)<\/blockquote>/gs)].map(m => m[1]), [original]);
const alterations = [
  { quote: "X".repeat(span.quote.length) }, { quote: "<script>bad()</script>" },
  { start: span.start - 1 }, { start: true }, { end: span.end + 1 },
  { source_url: "https://example.invalid/other" }, { canonical_section_id: "ART_11" },
  { document_version: "other" }, { verified: false },
];
for (const changes of alterations) {
  const run = structuredClone(fixture);
  Object.assign(run.atomic_results[0].evidence[0], changes);
  assert.ok(!render(run).includes("<blockquote"), JSON.stringify(changes));
}
for (const changes of [{ document_version: "other" }, { corpus_sha256: "0".repeat(64) }]) {
  assert.ok(!render({ ...fixture, ...changes }).includes("<blockquote"));
}
console.log("Preview render passed: one exact source quotation and 11 rejected variants.");

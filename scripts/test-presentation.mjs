import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire, registerHooks } from "node:module";

const require = createRequire(new URL("../frontend/package.json", import.meta.url));
const ts = require("typescript");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const workspaceUrl = new URL("../frontend/src/components/workspace.tsx", import.meta.url);
const historyUrl = new URL("../frontend/src/components/historical-result.tsx", import.meta.url);
registerHooks({
  resolve(specifier, context, next) {
    if (context.parentURL === historyUrl.href && specifier === "./workspace")
      return { url: workspaceUrl.href, shortCircuit: true };
    return next(specifier, context);
  },
  load(path, context, next) {
    if (![workspaceUrl.href, historyUrl.href].includes(path)) return next(path, context);
    return {
      source: ts.transpileModule(readFileSync(new URL(path), "utf8"), {
        compilerOptions: { jsx: ts.JsxEmit.ReactJSX, module: ts.ModuleKind.ESNext },
      }).outputText,
      format: "module",
      shortCircuit: true,
    };
  },
});
const { parseHistoricalRecord, HistoricalContent } = await import(historyUrl.href);
const { parseRun } = await import(workspaceUrl.href);
// Actual read-only export, not a synthetic hosted fixture or new database run.
const record = JSON.parse(readFileSync(new URL("../docs/presentation-assets/accepted-art11.json", import.meta.url), "utf8"));
assert.equal(parseHistoricalRecord(record), record);
assert.equal(parseRun(record.run).assessment_mode, "hosted");
assert.throws(() => parseRun({...record.run, assessment_mode:"mock"}), /Invalid API result/);
assert.equal(record.run.run_id, "a93313c1-0a16-48d2-ab8a-f2850d89b7a6");
const html = renderToStaticMarkup(React.createElement(HistoricalContent, { record }));
for (const text of ["Authentic historical live inference", "SUPPORTED", "$0.013098", "4,165", "audited occurrence", "original PostgreSQL record"])
  assert.ok(html.includes(text), text);
assert.ok(!html.includes("Save review") && !html.includes("Offline mock assessment ·"));
const sections = JSON.parse(readFileSync(new URL("../data/parsed/sections.json", import.meta.url), "utf8"));
for (const evidence of record.run.atomic_results[0].evidence) {
  const section = sections.find(s => s.id === evidence.canonical_section_id);
  assert.equal(Array.from(section.raw_text).slice(evidence.start, evidence.end).join(""), evidence.quote);
}
const corruptions = [
  r => { r.kind = "mock"; },
  r => { r.run.assessment_mode = "mock"; },
  r => { r.run.model_id = "other"; },
  r => { r.run.run_id = "00000000-0000-4000-8000-000000000000"; },
  r => { r.run.status = "failed"; },
  r => { r.run.atomic_results[0].evidence[0].verified = false; },
  r => { r.run.atomic_results[0].evidence[0].end++; },
  r => { r.run.atomic_results[0].evidence[0].source_url = "javascript:alert(1)"; },
  r => { r.stages.pop(); },
  r => { r.stages[0].http_status = 400; },
  r => { r.stages[0].input_tokens = null; },
  r => { r.stages[0].reasoning_tokens = 9999; },
  r => { r.total_tokens++; },
  r => { r.standard_estimated_micro_usd++; },
  r => { r.retrieval.find(h => h.path.length).path[0].verified = false; },
];
for (const alter of corruptions) {
  const invalid = structuredClone(record);
  alter(invalid);
  assert.throws(() => parseHistoricalRecord(invalid));
}
console.log(`Historical presentation rendering passed: actual export, exact quotes, read-only controls, normal-mode isolation and ${corruptions.length} invalid payloads.`);

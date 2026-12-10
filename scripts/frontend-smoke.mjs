import assert from "node:assert/strict";
const base = process.env.FRONTEND_URL ?? "http://127.0.0.1:3000";
const response = await fetch(base, { signal: AbortSignal.timeout(15000) });
assert.equal(response.status, 200);
const html = await response.text();
for (const text of ["Source-checked verification workspace", "What would you like to check?",
  "Evidence starts with a claim.", "Saved run ID", "Not legal advice"]) {
  assert.ok(html.includes(text), text);
}
assert.ok(html.includes('id="claim"'));
assert.ok(html.includes('aria-live="polite"'));
const mode = await (await fetch(base+"/api/v1/mode")).json();
assert.equal(mode.inference_mode,"mock");
assert.equal(mode.transport,"scripted");
console.log("G6 frontend HTTP smoke passed: labelled form, empty state, saved-run control and disclaimer.");

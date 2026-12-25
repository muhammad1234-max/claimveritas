// Render and request checks for the Karachi zoning page. No server or browser needed.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire, registerHooks } from "node:module";
const require = createRequire(new URL("../frontend/package.json", import.meta.url));
const ts = require("typescript");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const source = new URL("../frontend/src/", import.meta.url);
const files = { "@/lib/zoning": "lib/zoning.ts", "@/lib/strings": "lib/strings.ts", "./result": "components/zoning/result.tsx" };
registerHooks({
  resolve(path, context, next) {
    if (path === "next/link") return next("next/link.js", context);
    if (files[path]) return { url: new URL(files[path], source).href, shortCircuit: true };
    return next(path, context);
  },
  load(url, context, next) {
    if (url.endsWith(".module.css")) return { format: "module", source: "export default new Proxy({}, { get: (_, name) => name })", shortCircuit: true };
    if (!url.startsWith(source.href)) return next(url, context);
    return {
      format: "module", shortCircuit: true,
      source: ts.transpileModule(readFileSync(new URL(url), "utf8"), {
        fileName: url, compilerOptions: { jsx: ts.JsxEmit.ReactJSX, module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022 },
      }).outputText,
    };
  },
});
const { emptyForm, visibleFields, validate, buildRequest, formFromRequest, lookup, ZoningError } = await import(new URL("lib/zoning.ts", source).href);
const { ZoningExplorer } = await import(new URL("components/zoning/explorer.tsx", source).href);
const { ZoningResult } = await import(new URL("components/zoning/result.tsx", source).href);
const { SourcesView } = await import(new URL("components/zoning/sources.tsx", source).href);
const { strings } = await import(new URL("lib/strings.ts", source).href);
const { GET, POST } = await import(new URL("app/api/v1/[...path]/route.ts", source).href);
const house = { ...emptyForm, authority: "sbca", classification: "residential_house" };

// Only relevant questions are shown, and hidden answers are never sent.
assert.deepEqual([...visibleFields({ ...house, authority: "dha" })], ["investigation", "authority"]);
assert.ok(!visibleFields({ ...house, plot_area: "300" }).has("residential_category"));
assert.ok(visibleFields({ ...house, plot_area: "36,000", plot_area_unit: "sq_ft" }).has("residential_category"));
const shop = { ...house, investigation: "change_of_use", proposed_use: "commercial" };
assert.ok(visibleFields(shop).has("road_name") && !visibleFields(shop).has("plot_area"));
assert.ok(visibleFields({ ...shop, proposed_use: "clinic" }).has("plot_area"));
assert.deepEqual(buildRequest({ ...house, authority: "dha", plot_area: "250", road_name: "Old answer" }), { investigation: "building_limits", authority: "dha" });
assert.equal(buildRequest({ ...house, plot_area: " 1,200.50 " }).plot_area, "1200.50");
assert.equal(buildRequest({ ...house, plot_area: "" }).plot_area, undefined);
assert.equal(buildRequest({ ...emptyForm, investigation: "height", authority: "sbca" }).classification, "residential_house");

// Old City and optional questions appear only where they can change something.
const oldCity = { ...house, special_area: "old_city", old_city_zone: "C", road_width: "30" };
assert.ok(visibleFields(oldCity).has("old_city_zone") && visibleFields(oldCity).has("road_width"));
assert.ok(!visibleFields(house).has("old_city_zone") && !visibleFields(house).has("road_width"));
assert.equal(buildRequest(oldCity).old_city_zone, "C");
assert.equal(buildRequest({ ...oldCity, special_area: "none" }).old_city_zone, undefined);
const corner = { ...house, classification: "commercial", rear_street_width: "40", side_street_width: "12", road_width_unit: "m" };
assert.equal(buildRequest(corner).rear_street_width, undefined, "asked only when a street is behind");
assert.equal(buildRequest({ ...corner, rear_boundary: "public_street_or_open_space" }).rear_street_width, "40");
assert.equal(buildRequest(corner).road_width_unit, "m");
assert.ok(!visibleFields({ ...corner, special_area: "clifton_high_density" }).has("side_street_width"));
assert.ok(validate({ ...corner, side_street_width: "0" }).side_street_width);

for (const value of ["0", "-4", "abc", "1e3", "2.12345", "10000001"]) assert.ok(validate({ ...house, plot_area: value }).plot_area, value);
for (const value of ["", "200", "1,200.5"]) assert.deepEqual(validate({ ...house, plot_area: value }), {});

// The page renders with rules, and says so when they cannot be loaded.
const choice = [{ value: "unknown", label: "I don't know", help: null }];
const options = {
  investigations: [{ value: "building_limits", label: "Building limits", help: "Help" }], authorities: choice, special_areas: choice,
  classifications: choice, residential_categories: choice, proposed_uses: choice, old_city_zones: choice, rear_boundaries: choice, area_units: [{ value: "sq_yd", label: "sq yd" }], width_units: choice,
  roads: [], examples: [{ id: "a", label: "Example one", request: { investigation: "road", road_name: "Tariq Road", plot_area: null } }],
  coverage: { summary: "Covered text" }, document_version: "Copy", date_checked: "2026-12-25",
};
const render = (component, props) => renderToStaticMarkup(React.createElement(component, props));
const page = render(ZoningExplorer, { initialOptions: options });
for (const part of ["Example one", "Covered text", "not legal advice", "25 December 2026", "/karachi/sources", 'for="zoning-plot_area"', "Check the rules"]) assert.ok(page.includes(part), part);
assert.ok(render(ZoningExplorer, { initialOptions: null }).includes("The rules are not available right now"));
assert.equal(formFromRequest(options.examples[0].request).road_name, "Tariq Road");
assert.equal(formFromRequest(options.examples[0].request).plot_area, "");

// Every outcome has its own words, and a press report is labelled as one.
const citation = { source_id: "s", rule_id: "r", authority: "SBCA", instrument: "Regs", regulation: "25-3.1", printed_page: "342", pdf_page: 344, document_version: "v", file_last_modified: null, date_checked: "2026-12-25", page_url: "https://example.test/a.pdf#page=344", document_url: "https://example.test/a.pdf", document_bytes: 167495533, listing_url: null, document_sha256: "f".repeat(64) };
const rule = { id: "r", role: "APPLIES", regulation: "25-3.1", title: "Row", source_text: "Table row", plain_explanation: "Plain", values: [{ key: "floors", label: "Maximum floors", printed: "G+3", value: null, unit: null, note: null }], not_printed: ["footprint"], conditions: [{ regulation: "25-3.2(1)", text: "Rear text", printed_page: "343", pdf_page: 345, page_url: "https://example.test/a.pdf#page=345", source_id: "s", evaluation: "NEEDS_USER_INPUT", status: "MORE_INFORMATION_REQUIRED", missing: ["rear_boundary"] }], exceptions: [], conflicts: [], verification_status: "VERIFIED_TRANSCRIPTION", applicability_status: "x", amendment_note: null, citation };
const road = { id: "road-1", number: 1, printed_name: "Road One", printed_limits: null, floors_note: null, note: null, match: "CANDIDATE", verification_status: "VERIFIED_TRANSCRIPTION", amendment_note: null, citation };
const result = {
  outcome: "RULE_FOUND", headline: "Headline <b>", explanation: ["Why"], flags: ["CURRENT_STATUS_UNCONFIRMED"], original_inputs: { ...emptyForm, plot_area: "200", road_name: null, road_width: null, area_name: null },
  normalized_inputs: {}, matching_rules: [rule], roads: [road], calculation_steps: [{ kind: "CONVERSION", description: "1800 ÷ 9", result: "200 sq yd" }], missing_information: [{ field: "road_choice", question: "Which road?" }], optional_information: [{ field: "rear_boundary", question: "What is behind it?" }],
  source_limitations: ["Limit"], confirm_with_authority: ["Ask"], unresolved_notices: [{ kind: "PRESS_REPORT", operative: false, event_date: "2026-08-28", headline: "News", body: "Body", publisher: "Dawn", url: "https://example.test/n", date_checked: "2026-12-25" }],
  contacts: [{ name: "SBCA", contact: null, website: null }], next_action: "Next", date_checked: "2026-12-25", document_version: "v", dataset_version: "1",
};
const html = render(ZoningResult, { result, options, chooseRoad() {} });
for (const part of ["Printed rule found", "Headline &lt;b&gt;", "G+3", "#page=344", "Left blank in the table", "News report, not a rule", "Not confirmed as current law", "Which road?", "Needs more information", "What is behind it?", "a 167 MB file", "Use Road One", "None of these roads", "1800 ÷ 9 = <strong>200 sq yd"]) assert.ok(html.includes(part), part);
const names = ["RULE_FOUND", "MULTIPLE_RULES_FOUND", "MORE_INFORMATION_REQUIRED", "NO_MATCHING_RULE", "SOURCE_GAP", "SOURCE_CONFLICT", "OUTSIDE_JURISDICTION", "OUTSIDE_COVERAGE"]
  .map(outcome => render(ZoningResult, { result: { ...result, outcome }, options }).match(/class="outcome">([^<]+)/)[1]);
assert.equal(new Set(names).size, 8);

// The sources page shows the counts it is given and says when it has none.
const document = { source_id: "d", title: "Doc", label: "Gazette copy", reference: "No. 1", published_on: null, date_checked: "2026-12-25", rules_in_use: 7, status_note: "Note", source_url: "https://example.test/a.pdf", listing_url: null, byte_size: 2281759, page_count: 5, sha256: "f".repeat(64) };
const search = { title: "Lost notification", authority: "SMPA", reference: null, legal_status: "PRESS_ONLY", outcome: "UNAVAILABLE", publication_date: null, date_accessed: "2026-12-25", geographic_scope: "Karachi", uncertainty: "Not found", url: null };
const sources = {
  dataset_version: "9", date_checked: "2026-12-25", totals: Object.fromEntries(Object.keys(strings.sources.totals).map((name, index) => [name, 9001 + index])),
  instruments: [{ title: "Regs", authority: "SBCA", jurisdiction: "Karachi", documents: [document] }],
  open_questions: [{ id: "q", type: "UNIT_CONFLICT", explanation: "They disagree", printed_values: ["1100 sq yd", "460 m²"], regulation: "25-6", printed_page: "347", page_url: "https://example.test/a.pdf#page=349", next_step: "Ask" }],
  searches: [search, { ...search, title: "Draft plan", legal_status: "DRAFT", outcome: "OBTAINED", url: "https://example.test/draft" }],
  jurisdictions: [{ name: "DHA", covered: false, note: "No rules", website: null }], covered_areas: ["Old City"],
};
const sourcesPage = render(SourcesView, { data: sources });
for (const part of ["Gazette copy", "7 rules in use", "2.3 MB", "1100 sq yd · 460 m²", "Lost notification", "Known from news reports only", "Draft, never used as a rule", "Not covered", "Date not printed on the copy", ...Object.values(sources.totals).map(String)]) assert.ok(sourcesPage.includes(part), part);
assert.ok(render(SourcesView, { data: null }).includes("could not be loaded"));

// Text direction must stay free, and interface text must hold no printed figure from the rules.
const css = readFileSync(new URL("components/zoning/zoning.module.css", source), "utf8");
assert.ok(!/(?:padding|margin|border)-(?:left|right)\b|text-align: ?(?:left|right)|[^-]\b(?:left|right):/.test(css), "Use logical CSS properties");
assert.ok(!/\b1:\d|G\+\d/.test(readFileSync(new URL("lib/strings.ts", source), "utf8")));

const realFetch = globalThis.fetch;
try {
  // Failures become plain messages.
  for (const [status, words] of [[422, "not accepted"], [429, "Wait a minute"], [503, "try again"]]) {
    globalThis.fetch = async () => new Response("{}", { status });
    await assert.rejects(lookup({}), error => error instanceof ZoningError && error.message.includes(words));
  }
  globalThis.fetch = async () => { throw new TypeError("network"); };
  await assert.rejects(lookup({}), /could not be reached/);
  globalThis.fetch = async () => Response.json({ nope: true });
  await assert.rejects(lookup({}), /unreadable/);

  // The proxy allows only the public routes, with the right method, and forwards no cookie.
  const calls = [];
  globalThis.fetch = async (url, init) => { calls.push([url, init]); return Response.json({}); };
  const ask = (handler, method, path, origin) => handler(
    new Request("http://localhost:3000/api/v1/" + path, { method, headers: { cookie: "a=b", ...(origin && { origin }) }, body: method === "POST" ? "{}" : undefined }),
    { params: Promise.resolve({ path: path.split("/") }) },
  );
  for (const [handler, method, path, status, origin] of [
    [GET, "GET", "domains", 200], [GET, "GET", "karachi/zoning/options", 200], [GET, "GET", "karachi/zoning/rules/kbtpr-18-4.1.1", 200],
    [GET, "GET", "karachi/zoning/sources/abc", 200], [GET, "GET", "karachi/zoning/sources", 200], [POST, "POST", "karachi/zoning/lookup", 200, "http://localhost:3000"],
    [GET, "GET", "karachi/zoning/lookup", 405], [POST, "POST", "karachi/zoning/options", 405], [POST, "POST", "karachi/zoning/lookup", 403, "https://evil.test"],
    [GET, "GET", "karachi/zoning/rules/..", 404], [GET, "GET", "karachi/zoning/rules/a/b", 404], [GET, "GET", "karachi/other", 404], [GET, "GET", "health", 404], [GET, "GET", "investigate", 404], [GET, "GET", "ready", 200],
  ]) assert.equal((await ask(handler, method, path, origin)).status, status, method + " " + path);
  assert.equal(calls.length, 7);
  assert.ok(calls.every(([, init]) => !new Headers(init.headers).has("cookie")));
} finally {
  globalThis.fetch = realFetch;
}
console.log("Zoning page checks passed: questions, validation, rendering, sources page, text direction, outcomes, failures and proxy rules.");

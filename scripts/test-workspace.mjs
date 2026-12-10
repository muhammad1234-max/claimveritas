import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire, registerHooks } from "node:module";
import fixture from "../contracts/fixtures/mock_run.json" with { type: "json" };
const require = createRequire(
  new URL("../frontend/package.json", import.meta.url),
);
const ts = require("typescript");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const url = new URL(
  "../frontend/src/components/workspace.tsx",
  import.meta.url,
);
registerHooks({
  load(path, context, next) {
    if (path !== url.href) return next(path, context);
    return {
      source: ts.transpileModule(readFileSync(url, "utf8"), {
        fileName: "workspace.tsx",
        compilerOptions: {
          jsx: ts.JsxEmit.ReactJSX,
          module: ts.ModuleKind.ESNext,
        },
      }).outputText,
      format: "module",
      shortCircuit: true,
    };
  },
});
const { Workspace, ResultCards, ResultArea, parseRun, api, waitForRun } = await import(
  url.href
);
const run = structuredClone(fixture);
run.model_id = "offline-g6-fixture";
for (const item of run.atomic_results) {
  item.review_history = [];
  item.evidence = [];
}
parseRun(run);
const html = renderToStaticMarkup(
  React.createElement(ResultCards, { run, refresh: async () => {} }),
);
for (const verdict of [
  "SUPPORTED",
  "CONTRADICTED",
  "INSUFFICIENT EVIDENCE",
  "NEEDS REVIEW",
])
  assert.ok(html.includes(verdict), verdict);
assert.ok(html.includes("No verified evidence"));
assert.ok(html.includes("Local reviewer decision"));
const empty = renderToStaticMarkup(React.createElement(Workspace));
const restoring = renderToStaticMarkup(React.createElement(Workspace, {
  initialRunId: "22eca546-4af8-497f-b127-23cab65ddca2",
}));
assert.ok(restoring.includes('aria-busy="true"') &&
  restoring.includes("22eca546-4af8-497f-b127-23cab65ddca2"));
assert.ok(
  empty.includes('aria-live="polite"') &&
    empty.includes('aria-describedby="limits"'),
);
const span = {
  ...fixture.atomic_results[0].evidence[0],
  document_version: run.document_version,
};
for (const change of [
  { verified: false },
  { start: -1 },
  { quote: "" },
  { end: 999 },
  { document_version: "wrong" },
  { source_url: "javascript:alert(1)" },
]) {
  const bad = structuredClone(run);
  bad.atomic_results[0].evidence = [{ ...span, ...change }];
  assert.throws(() => parseRun(bad));
}
assert.throws(() => parseRun({}));
for (const status of ["running", "failed"]) {
  const terminal = {
    ...run,
    model_id: "offline-scripted-mock",
    status,
    atomic_results: [],
  };
  parseRun(terminal);
  const terminalHtml = renderToStaticMarkup(
    React.createElement(ResultArea, {
      busy: false,
      error: "",
      run: terminal,
      refresh: async () => {},
    }),
  );
  assert.ok(
    terminalHtml.includes(
      status === "running" ? "Processing continues" : "workflow stopped safely",
    ),
  );
}
for (const malformed of [
  { ...run, status: "unknown" },
  { ...run, trace: [null] },
  { ...run, corpus_sha256: "broken" },
])
  assert.throws(() => parseRun(malformed));
const loading = renderToStaticMarkup(
  React.createElement(ResultArea, {
    busy: true,
    error: "",
    run: null,
    refresh: async () => {},
  }),
);
assert.ok(
  loading.includes('role="status"') && loading.includes('aria-busy="true"'),
);
const failure = renderToStaticMarkup(
  React.createElement(ResultArea, {
    busy: false,
    error: "Connection failed.",
    run: null,
    refresh: async () => {},
  }),
);
assert.ok(
  failure.includes('role="alert"') && failure.includes("Connection failed."),
);
const originalFetch = globalThis.fetch;
try {
  for (const status of [404, 500, 503]) {
    globalThis.fetch = async () => new Response("{}", { status });
    await assert.rejects(api("runs/unknown"));
  }
  globalThis.fetch = async () =>
    Response.json(
      {
        error: {
          message: "Embedding cache unavailable. Restore the pinned cache.",
        },
      },
      { status: 503 },
    );
  await assert.rejects(api("ready"), /Embedding cache unavailable/);
  globalThis.fetch = async () => {
    throw new TypeError("Failed to fetch");
  };
  await assert.rejects(api("verify", { text: "test" }));
  const running={...run,status:"running",atomic_results:[]};
  const methods=[];
  globalThis.fetch=async (path,options)=>{
    methods.push(options.method);
    assert.ok(path.includes("runs/"));
    return Response.json(run);
  };
  assert.deepEqual(await waitForRun(running,()=>{},{milliseconds:1000,interval:0}),run);
  assert.deepEqual(methods,["GET"]);
  await assert.rejects(waitForRun(running,()=>{},{milliseconds:0,interval:0}),/do not resubmit/);
  assert.deepEqual(methods,["GET"]);
  const hosted={...run,model_id:"openai:gpt-6.1-sol",assessment_mode:"hosted"};
  parseRun(hosted);
  const hostedHtml=renderToStaticMarkup(React.createElement(ResultArea,{busy:false,error:"",run:hosted,refresh:async()=>{}}));
  assert.ok(hostedHtml.includes("OpenAI hosted assessment") && !hostedHtml.includes("Offline mock assessment"));
  globalThis.fetch = async () => {
    throw new DOMException("Timed out", "TimeoutError");
  };
  await assert.rejects(api("verify", { text: "test" }));
} finally {
  globalThis.fetch = originalFetch;
}
console.log(
  "Workspace render checks passed: verdicts, lifecycle states, review controls and invalid responses.",
);

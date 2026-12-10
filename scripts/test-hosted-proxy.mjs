import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire, registerHooks } from "node:module";
import { pathToFileURL } from "node:url";
const require = createRequire(new URL("../frontend/package.json", import.meta.url));
const ts = require("typescript"), React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const { NextRequest } = require("next/server");
const nextServerURL = pathToFileURL(require.resolve("next/server")).href;
const workspace = new URL("../frontend/src/components/workspace.tsx",import.meta.url);
const proxy = new URL("../frontend/src/app/api/v1/[...path]/route.ts",import.meta.url);
registerHooks({load(url,context,next) {
  if (![workspace.href,proxy.href].includes(url)) return next(url,context);
  return {source:ts.transpileModule(readFileSync(new URL(url),"utf8"),{compilerOptions:{jsx:ts.JsxEmit.ReactJSX,module:ts.ModuleKind.ESNext}}).outputText,format:"module",shortCircuit:true};
},resolve(specifier,context,next) {
  if (specifier==="next/server") return {url:nextServerURL,shortCircuit:true};
  return next(specifier,context);
}});
const routes = await import(proxy.href);
const {api,parseRun,waitForRun,ResultCards} = await import(workspace.href);
const nativeFetch = globalThis.fetch;
process.env.BACKEND_URL="http://127.0.0.1:8001";
// Invoke the actual Next server proxy, which contacts the real local FastAPI
// harness. Only its OpenAI HTTPS connection is synthetic.
globalThis.fetch = async (url, options={}) => {
  if (typeof url!=="string" || !url.startsWith("/api/v1/")) return nativeFetch(url,options);
  const path=url.slice("/api/v1/".length).split("/");
  const request=new NextRequest("http://localhost:3000"+url,options);
  return routes[options.method??"GET"](request,{params:Promise.resolve({path})});
};
const mode = await api("mode");
assert.equal(mode.transport,"fake_https");
const text="The technical documentation of a high-risk AI system shall be drawn up before that system is placed on the market or put into service.";
const request_id=crypto.randomUUID();
const initial=parseRun(await api("verify",{text,request_id,inference_mode:"openai"}));
const result=await waitForRun(initial,()=>{},{milliseconds:330000,interval:1500});
assert.equal(result.status,"completed");
assert.equal(result.assessment_mode,"mock");
assert.equal(result.atomic_results[0].machine_verdict,"SUPPORTED");
assert.ok(result.atomic_results[0].evidence.every(e=>e.verified));
const html=renderToStaticMarkup(React.createElement(ResultCards,{run:result,refresh:async()=>{}}));
assert.ok(html.includes("SUPPORTED") && html.includes("The technical documentation"));
const receipt=await api(`runs/${request_id}/accounting`);
assert.equal(receipt.ledger.slots_consumed,3);
assert.ok(receipt.provider_audit.calls.every(c=>c.status==="validated"));
await api(`results/${result.atomic_results[0].result_id}/reviews`,{final_verdict:"NEEDS_REVIEW",note:"Offline frontend-proxy integration test"});
const saved=parseRun(await api(`runs/${request_id}`));
assert.equal(saved.atomic_results[0].review_history.length,1);
const count=receipt.ledger.slots_consumed;
await api("verify",{text,request_id,inference_mode:"openai"});
assert.equal((await api(`runs/${request_id}/accounting`)).ledger.slots_consumed,count);
const rejected=await routes.POST(new NextRequest("http://localhost:3000/api/v1/verify",{method:"POST",headers:{Origin:"https://untrusted.example"},body:"{}"}),{params:Promise.resolve({path:["verify"]})});
assert.equal(rejected.status,403);
writeFileSync(new URL("../artifacts/final-mvp-proxy-result.json",import.meta.url),JSON.stringify({mode:"offline_fake",run_id:request_id,calls:count,readback:true,review_saved:true,measurements:receipt.provider_audit.measurements},null,2));
console.log("Actual frontend client → Next proxy → FastAPI → G5/G3/G4 → fake Responses → PostgreSQL/read-back/review passed; 3 fake requests, 0 hosted calls.");

// Quick HTTP check of a running frontend and backend. The browser test covers behaviour.
import assert from "node:assert/strict";
const base = process.env.FRONTEND_URL ?? "http://127.0.0.1:3000";
const get = (route, options = {}) => fetch(base + route, { signal: AbortSignal.timeout(15000), ...options });

const home = await get("/", { redirect: "manual" });
assert.equal(home.status, 307);
assert.equal(home.headers.get("location"), "/karachi/zoning");
const html = await (await get("/karachi/zoning")).text();
for (const text of ["Karachi plot", "Or start from an example", "not legal advice"]) assert.ok(html.includes(text), text);
const sources = await (await get("/karachi/sources")).text();
for (const text of ["Where these rules come from", "Open questions about the text", "Sindh Government Gazette"]) assert.ok(sources.includes(text), text);
assert.deepEqual(await (await get("/api/v1/ready")).json(), { status: "ok" });
for (const old of ["/workspace", "/showcase", "/presentation", "/api/v1/investigate"]) assert.equal((await get(old)).status, 404, old);
console.log("Frontend smoke passed: home page, zoning page, sources page, API and removed routes.");

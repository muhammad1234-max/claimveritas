// Browser checks for the local page /dev/retrieval, against a running frontend and backend that
// were started with CLAIMVERITAS_DEV_RETRIEVAL=1 and a finished search index.
//   node scripts/test-retrieval-e2e.mjs [screenshot folder]
// Screenshots show source text of the private corpus. Do not publish them.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { setTimeout as wait } from "node:timers/promises";

const base = process.env.FRONTEND_URL ?? "http://localhost:3000"; // The development server refuses its scripts to 127.0.0.1.
assert(["127.0.0.1", "localhost"].includes(new URL(base).hostname), "The explorer is local only");
const shots = process.argv[2];
if (shots) mkdirSync(shots, { recursive: true });
const browserPath = [
  process.env.CHROME_PATH,
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "/usr/bin/google-chrome", "/usr/bin/chromium", "/opt/pw-browsers/chromium",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
].find(path => path && existsSync(path));
if (!browserPath) throw new Error("Install Chrome or set CHROME_PATH.");
const profile = mkdtempSync(join(tmpdir(), "cv-retrieval-e2e-"));
const browser = spawn(browserPath, ["--headless=new", "--no-first-run", "--disable-gpu", "--remote-debugging-port=0", "--user-data-dir=" + profile, "about:blank"], { stdio: "ignore" });

async function until(check, message, limit = 60000) {
  const end = Date.now() + limit;
  for (;;) {
    const value = await check();
    if (value) return value;
    if (Date.now() > end) throw new Error("Timed out: " + message);
    await wait(100);
  }
}

let socket;
try {
  const portFile = join(profile, "DevToolsActivePort");
  const port = await until(() => existsSync(portFile) && readFileSync(portFile, "utf8").split("\n")[0], "browser start");
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: "PUT" })).json();
  socket = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { socket.onopen = resolve; socket.onerror = reject; });
  let id = 0;
  const pending = new Map(), problems = [];
  socket.onmessage = ({ data }) => {
    const message = JSON.parse(data);
    if (message.id) {
      const { resolve, reject } = pending.get(message.id);
      pending.delete(message.id);
      if (message.error) reject(new Error(message.error.message)); else resolve(message.result);
    } else if (message.method === "Runtime.exceptionThrown") problems.push(message.params.exceptionDetails.text);
    else if (message.method === "Runtime.consoleAPICalled" && message.params.type === "error") problems.push(JSON.stringify(message.params.args[0]));
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    pending.set(++id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params }));
  });
  const run = async expression => {
    const { result, exceptionDetails } = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (exceptionDetails) throw new Error(exceptionDetails.exception?.description ?? exceptionDetails.text);
    return result.value;
  };
  const text = () => run("document.querySelector('main').innerText");
  const size = (width, height) => send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: width < 700 });
  const shot = async name => {
    if (!shots) return;
    const { data } = await send("Page.captureScreenshot", { format: "png" });
    writeFileSync(join(shots, name + ".png"), Buffer.from(data, "base64"));
  };
  // React listens for native input events on the real value setter.
  const fill = (selector, value) => run(`(() => { const e = document.querySelector(${JSON.stringify(selector)});
    const p = e.tagName === "SELECT" ? HTMLSelectElement : e.tagName === "TEXTAREA" ? HTMLTextAreaElement : HTMLInputElement;
    Object.getOwnPropertyDescriptor(p.prototype, "value").set.call(e, ${JSON.stringify(value)});
    e.dispatchEvent(new Event(e.tagName === "SELECT" ? "change" : "input", { bubbles: true })); })()`);
  const search = async query => {
    // The page may still be starting. The button works only when React has seen the text.
    await until(async () => { await fill("#query", ""); await fill("#query", query); await wait(60); return run("!document.querySelector('form button[type=submit]').disabled"); }, "the search button");
    await run("document.querySelector('form button[type=submit]').click()");
    await until(() => run(`document.querySelector('#results')?.innerText.includes(${JSON.stringify(query)}) && document.querySelector('section[aria-busy]').getAttribute('aria-busy') === 'false'`), "results for " + query);
  };
  await send("Page.enable");
  await send("Runtime.enable");
  await size(1360, 900);
  await send("Page.navigate", { url: base + "/dev/retrieval" });
  await until(() => run("!!document.querySelector('#query')"), "the page");
  assert.match(await text(), /gives no legal answer/i);
  await wait(500);

  await search("Section 15 Sindh Rented Premises Ordinance");
  let page = await text();
  assert.match(page, /Sindh Rented Premises Ordinance, 1979, Section 15/);
  assert.match(page, /The question names this provision/);
  assert.match(page, /Exact source text/);
  assert.equal(await run("document.activeElement.id"), "results", "The focus moves to the results");
  assert(await run("[...document.querySelectorAll('a[href*=\"#page=\"]')].length > 0"), "Sources open at their page");
  await shot("1-exact");

  // The highlight only wraps words. The text of the page is the text of the source.
  const whole = "[...document.querySelectorAll('li details')].find(d => d.innerText.startsWith('Whole provision'))";
  await run(`${whole}.open = true`);
  await until(() => run(`/chunks: \\d+/.test(${whole}.textContent)`), "the whole provision");
  assert(await run("document.querySelectorAll('mark').length > 0"), "The matching part is marked");

  await search("KBTPR regulation 25-3.1");
  assert.match(await text(), /Scanned text, not checked/);

  await fill("form label:nth-child(2) select", "exact");
  await search("Can I be removed from a rented shop?");
  page = await text();
  assert.match(page, /Place of each provision in both searches/);
  assert.match(page, /why it was found/i);
  await shot("2-compare");

  await search("مالک مکان کرایہ دار کو کب نکال سکتا ہے؟");
  assert.match(await text(), /Rent/);
  await search("What will my plot be worth next year?");
  assert.doesNotMatch(await text(), /Relevant evidence found/i);

  await size(375, 812);
  await wait(300);
  assert(await run("document.documentElement.scrollWidth <= innerWidth"), "No sideways scrolling on a phone");
  await shot("3-phone");

  // The public site is unchanged: its pages load and do not link to this tool.
  for (const path of ["/karachi/zoning", "/karachi/sources"]) {
    const html = await (await fetch(base + path)).text();
    assert(!html.includes("/dev/retrieval"), path + " must not link to the explorer");
  }
  assert.equal((await fetch(base + "/api/v1/dev/retrieval/provisions/srpo-1979:s2~99")).status, 404);
  assert.deepEqual(problems, []);
  console.log("Retrieval explorer browser checks passed.");
} finally {
  socket?.close();
  browser.kill();
  await wait(300);
  try { rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { /* Windows may still hold a file. */ }
}

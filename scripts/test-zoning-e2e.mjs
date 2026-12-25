// Browser checks for /karachi/zoning and /karachi/sources against a running frontend and backend.
// Uses an installed Chrome or Edge through the DevTools protocol, so it adds no dependency.
//   node scripts/test-zoning-e2e.mjs [screenshot folder]
// FRONTEND_URL and CHROME_PATH override the defaults. Each screenshot carries a label that says
// which site it shows.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { setTimeout as wait } from "node:timers/promises";

const base = process.env.FRONTEND_URL ?? "http://127.0.0.1:3000";
const local = ["127.0.0.1", "localhost"].includes(new URL(base).hostname);
const label = local ? "LOCAL BUILD (not the live site)" : "SITE: " + new URL(base).host;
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

const profile = mkdtempSync(join(tmpdir(), "cv-zoning-e2e-"));
const browser = spawn(browserPath, ["--headless=new", "--no-first-run", "--disable-gpu", "--remote-debugging-port=0", "--user-data-dir=" + profile, "about:blank"], { stdio: "ignore" });

async function until(check, message, limit = 15000) {
  const end = Date.now() + limit;
  for (;;) {
    const value = await check();
    if (value) return value;
    if (Date.now() > end) throw new Error("Timed out: " + message);
    await wait(80);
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
  const pending = new Map();
  const problems = [];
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
  const openSources = async () => {
    await send("Page.navigate", { url: base + "/karachi/sources" });
    await until(() => run("location.pathname === '/karachi/sources' && document.readyState === 'complete' && Boolean(document.querySelector('main dl'))"), "sources page");
  };
  const open = async () => {
    await send("Page.navigate", { url: base + "/karachi/zoning" });
    await until(() => run("Boolean(document.querySelector('form')) && document.readyState === 'complete' && Object.keys(document.querySelector('form')).some(k => k.startsWith('__reactProps'))"), "page ready");
  };
  const choose = (field, value) => run(`(() => {
    const el = document.getElementById("zoning-${field}");
    if (!el) throw new Error("No visible field: ${field}");
    const type = el.tagName === "SELECT" ? HTMLSelectElement : HTMLInputElement;
    Object.getOwnPropertyDescriptor(type.prototype, "value").set.call(el, ${JSON.stringify(value)});
    el.dispatchEvent(new Event(el.tagName === "SELECT" ? "change" : "input", { bubbles: true }));
  })()`);
  const question = value => run(`document.querySelector("input[type=radio][value=${value}]").click()`);
  const press = label => run(`(() => {
    const button = [...document.querySelectorAll("main button")].find(b => b.textContent.trim() === ${JSON.stringify(label)});
    if (!button) throw new Error("No button: " + ${JSON.stringify(label)});
    button.click();
  })()`);
  const answer = async expected => {
    const heading = await until(() => run(`(() => { const h = document.querySelector("#zoning-answer"); return h && h.innerText.includes(${JSON.stringify(expected)}) && document.activeElement === h; })()`), expected);
    return heading && text();
  };
  const noOverflow = async name => assert.ok(await run("document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow: " + name);
  const shoot = async name => {
    await noOverflow(name);
    if (!shots) return;
    await run("scrollTo({ top: 0, behavior: 'instant' })");
    await run(`(() => { const tag = document.createElement("div"); tag.id = "shot-label"; tag.textContent = ${JSON.stringify(label)}; tag.style.cssText = "padding:6px 14px;background:#7a1fa2;color:#fff;font:600 14px system-ui"; document.body.prepend(tag); })()`);
    await wait(600);
    const { data } = await send("Page.captureScreenshot", { captureBeyondViewport: true, format: "png", clip: { x: 0, y: 0, width: await run("innerWidth"), height: Math.min(9000, await run("document.documentElement.scrollHeight")), scale: 1 } });
    writeFileSync(join(shots, `${local ? "local-build" : "site"}-${name}.png`), Buffer.from(data, "base64"));
    await run("document.getElementById('shot-label').remove()");
  };

  await send("Page.enable");
  await send("Runtime.enable");
  await send("Emulation.setEmulatedMedia", { features: [{ name: "prefers-reduced-motion", value: "reduce" }] });
  await size(1360, 900);
  await open();
  await shoot("desktop-start");

  // Success, through the real form.
  await choose("authority", "sbca");
  await choose("classification", "commercial");
  await choose("plot_area", "0");
  await choose("special_area", "none");
  await press("Check the rules");
  await until(async () => (await text()).includes("Enter a number above zero"), "inline error");
  assert.equal(await run("document.activeElement.id"), "zoning-plot_area");
  await choose("plot_area", "1,800");
  await choose("plot_area_unit", "sq_ft").catch(() => run(`(() => {
    const el = document.querySelector("select[aria-label='Plot size unit']");
    Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, "value").set.call(el, "sq_ft");
    el.dispatchEvent(new Event("change", { bubbles: true }));
  })()`));
  await press("Check the rules");
  let page = await answer("A printed rule was found for a commercial plot of 200 sq yd.");
  for (const part of ["G+4", "Ground floor plus 4 upper floors".toLowerCase(), "1800 sq ft ÷ 9", "Not confirmed as current law", "Left blank in the table"]) assert.ok(page.includes(part), part);
  await shoot("desktop-rule-found");

  // Opening a citation shows its record and an exact page link.
  await run("[...document.querySelectorAll('main summary')].find(s => s.textContent === 'Source details').click()");
  page = await text();
  for (const part of ["25-3.1", "Printed page", "352", "11 May 2023", "Sindh Building Control Authority"]) assert.ok(page.includes(part), part);
  assert.ok(await run("Boolean(document.querySelector('a[href=\"https://www.sbca.gos.pk/pdf/20230524.pdf#page=5\"]'))"));

  // Editing after an answer marks it as old, and Clear goes back to the start.
  await choose("plot_area", "900");
  await until(async () => (await text()).includes("This result is for your earlier answers"), "stale note");
  await press("Clear");
  await until(async () => (await text()).includes("Or start from an example"), "reset");

  // The 2023 table fills what used to be a gap. A size between two rows is still a gap.
  await press("Limits on a 250 sq yd house plot");
  page = await answer("A printed rule was found for a house plot of 250 sq yd.");
  assert.ok(page.includes("1:2") && page.includes("200-299"));
  assert.equal(await run("document.getElementById('zoning-plot_area').value"), "250");
  await choose("plot_area", "299.5");
  await press("Check the rules");
  page = await answer("The official copy prints no row for a house plot of 299.5 sq yd.");
  assert.ok(page.includes("No figure is estimated"));
  await shoot("desktop-source-gap");

  // Old City: the zone is asked for, and a wide road meets two printed texts.
  await press("Clear");
  await press("A shop plot in the Old City, zone C");
  page = await answer("Printed rules were found for a commercial plot of 200 sq yd in Old City zone C.");
  for (const part of ["1:7.00", "Ground floor 85%", "25-9.3.2", "25-9-C.1"]) assert.ok(page.includes(part), part);
  assert.ok(!page.includes("G+4"), "No general figure in the Old City");
  await shoot("desktop-old-city");
  await choose("road_width", "40");
  await press("Check the rules");
  await answer("Two printed texts set the open space");
  await shoot("desktop-old-city-wide-road");
  await choose("old_city_zone", "unknown");
  await press("Check the rules");
  page = await answer("More information is needed");
  assert.ok(page.includes("Which Old City zone"));

  // A printed exception is settled by an optional answer.
  await press("Clear");
  await press("Floors on a 200 sq yd commercial plot");
  page = await answer("A printed rule was found");
  assert.ok(page.includes("What is behind the plot?"));
  await run("document.querySelector('form details summary').click()");
  await choose("rear_boundary", "public_street_or_open_space");
  await until(() => run("Boolean(document.getElementById('zoning-rear_street_width'))"), "rear street field");
  await choose("rear_street_width", "40");
  await press("Check the rules");
  await until(async () => (await text()).includes("Your answers meet this printed condition (25-3.2(1))"), "satisfied condition");
  await shoot("desktop-condition-met");

  // Industrial sizes where the printed units disagree get no figure.
  await press("Clear");
  await press("An industrial plot where the units disagree");
  page = await answer("contradicts itself");
  assert.ok(page.includes("1100"));
  await shoot("desktop-industrial-conflict");

  // Conflicting source, both values kept.
  await press("Clear");
  await press("Height of a house on 240 sq yd");
  page = await answer("contradicts itself");
  assert.ok(page.includes("25 ft and 10.66 m"));
  const colours = await run("(() => { const q = document.querySelector('blockquote'); return [getComputedStyle(q).color, getComputedStyle(q.closest('main')).color]; })()");
  assert.equal(colours[0], colours[1], "The quotation must use the page's ink colour");
  await shoot("desktop-source-conflict");

  // Jurisdiction limit: no SBCA figures, and only the questions that matter.
  await press("Clear");
  await press("A commercial plot in DHA");
  page = await answer("This tool has no verified rules for DHA Karachi plots.");
  assert.ok(!page.includes("G+3"));
  assert.equal(await run("Boolean(document.getElementById('zoning-plot_area'))"), false);
  await shoot("desktop-dha");

  // An ambiguous road asks first, and the notice stays apart from the rule.
  await press("Clear");
  await question("road");
  await choose("authority", "sbca");
  await choose("road_name", "Khayaban");
  await press("Check the rules");
  await answer("Choose the road you mean.");
  await press("Use Khayaban-i-Saadi");
  page = await answer("Khayaban-i-Saadi is on the printed list of declared roads.");
  assert.ok(page.includes("News report, not a rule") && page.includes("does not approve any plot"));

  // Backend failure, then retry.
  await press("Clear");
  await run("window.realFetch = window.fetch; window.fetch = async () => new Response('{}', { status: 503 })");
  await press("Is Tariq Road on the list?");
  await until(async () => (await text()).includes("The check did not finish"), "error state");
  await shoot("desktop-error");
  await run("window.fetch = window.realFetch");
  await press("Try again");
  await answer("Tariq Road is on the printed list of declared roads.");

  for (const [name, width, height] of [["tablet", 820, 1180], ["mobile", 375, 812]]) {
    await size(width, height);
    await open();
    await shoot(name + "-start");
    await press("Shops on an amenity plot");
    await answer("does not allow an amenity plot");
    await shoot(name + "-answer");
  }
  // The sources page shows the API's own counts and no score.
  const totals = await run("fetch('/api/v1/karachi/zoning/sources').then(r => r.json()).then(r => r.totals)");
  for (const [name, width, height] of [["desktop", 1360, 900], ["mobile", 375, 812]]) {
    await size(width, height);
    await openSources();
    const shown = await run("[...document.querySelectorAll('main section dl')][0].innerText");
    for (const count of Object.values(totals)) assert.ok(shown.includes(String(count)), "count " + count);
    page = await text();
    for (const part of ["Open questions about the text", "Known from news reports only", "How to read an answer"]) assert.ok(page.includes(part), part);
    assert.ok(!/\d+ ?% (?:accura|trust|confiden)/i.test(page));
    await shoot(name + "-sources");
  }
  // Longer words and right-to-left text must not break the layout.
  for (const path of [open, openSources]) {
    await size(375, 812);
    await path();
    await run("document.documentElement.dir = 'rtl'");
    await noOverflow("right-to-left");
    await run("document.documentElement.dir = 'ltr'");
    await size(320, 700);
    await noOverflow("320 px");
  }

  assert.deepEqual(problems, []);
  console.log("Zoning browser checks passed: rule, citation, source gap, Old City, conditions, conflict, sources page, jurisdiction, road choice, error and retry, three sizes.");
} finally {
  socket?.close();
  const closed = new Promise(resolve => browser.once("exit", resolve));
  browser.kill();
  await Promise.race([closed, wait(5000)]);
  await wait(500);
  try { rmSync(profile, { recursive: true, force: true }); } catch { /* Windows can hold the profile briefly. */ }
}

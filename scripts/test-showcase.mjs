import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { createRequire, registerHooks } from "node:module";
import { createHash } from "node:crypto";

const require = createRequire(new URL("../frontend/package.json", import.meta.url));
const ts = require("typescript");
const React = require("react");
const { renderToStaticMarkup: render } = require("react-dom/server");
const base = new URL("../frontend/src/app/showcase/", import.meta.url);
registerHooks({
  resolve(specifier, context, next) {
    if (specifier === "next/link") return next("next/link.js", context);
    if (specifier.startsWith("@/")) {
      return {url:new URL("../frontend/src/" + specifier.slice(2) + ".tsx", import.meta.url).href,shortCircuit:true};
    }
    if (context.parentURL?.startsWith(base.href) && specifier.startsWith("./") && !specifier.endsWith(".css")) {
      return {url:new URL(specifier + (["./types","./logic","./content","./investigation-data"].includes(specifier) ? ".ts" : ".tsx"),context.parentURL).href,shortCircuit:true};
    }
    return next(specifier,context);
  },
  load(url, context, next) {
    if (url.endsWith(".module.css")) return {source:"export default new Proxy({}, {get: (_,key) => key});",format:"module",shortCircuit:true};
    if (!url.endsWith(".ts") && !url.endsWith(".tsx")) return next(url,context);
    return {source:ts.transpileModule(readFileSync(new URL(url),"utf8"),{compilerOptions:{jsx:ts.JsxEmit.ReactJSX,module:ts.ModuleKind.ESNext}}).outputText,format:"module",shortCircuit:true};
  },
});
const data = JSON.parse(readFileSync(new URL("snapshot.json",base),"utf8"));
const summary = JSON.parse(readFileSync(new URL("../evaluation/results/admission-v3/summary.json",import.meta.url),"utf8"));
const {parseRun} = await import(new URL("../frontend/src/components/workspace.tsx",import.meta.url).href);
const {exactSpan,matchCase,fusedContribution} = await import(new URL("logic.ts",base).href);
const {sourceSlice,metadata,investigationGraph,replayFrames} = await import(new URL("investigation-data.ts",base).href);
const {EvidenceCard,SourceViewer,CitationLab} = await import(new URL("evidence-panels.tsx",base).href);
const {Replay} = await import(new URL("investigation-replay.tsx",base).href);
const {architecture,questions,sections} = await import(new URL("content.ts",base).href);
const {Showcase} = await import(new URL("showcase.tsx",base).href);
const panels = {...await import(new URL("research-panels.tsx",base).href),...await import(new URL("system-panels.tsx",base).href),...await import(new URL("evaluation.tsx",base).href)};
const props = {data,selected:"CV-01",chooseCase:()=>{},navigate:()=>{}};
assert.equal(data.cases.length,20);
assert.equal(new Set(data.cases.map(c=>c.id)).size,20);
for (const [field,value] of Object.entries(data.summary)) assert.deepEqual(value,summary[field],field);
for (const [name,hash] of Object.entries(data.source_files)) {
  const original = readFileSync(new URL("../evaluation/results/admission-v3/"+name,import.meta.url));
  assert.equal(createHash("sha256").update(original).digest("hex"),hash);
}
let quotes = 0;
for (const c of data.cases) {
  const run = parseRun(data.runs[c.id]);
  assert.equal(run.run_id,c.run_id);
  assert.equal(run.assessment_mode,"hosted");
  assert.equal(run.model_id,"openai:gpt-6.1-sol");
  assert.equal(run.input_text,c.claim);
  assert.equal(run.status,"completed");
  for (const atom of run.atomic_results) for (const e of atom.evidence) {
    const source = data.sources[e.canonical_section_id];
    assert.equal(e.verified,true);
    assert.equal(Array.from(source.text).slice(e.start,e.end).join(""),e.quote);
    assert.ok(exactSpan(source.text,e.quote));
    assert.equal(exactSpan(source.text,e.quote+" Fabricated certification."),null);
    assert.match(e.source_url,/^https:\/\/eur-lex.europa.eu\//);
    quotes++;
  }
  for (const hit of data.retrieval[c.id]) assert.ok(Math.abs(hit.rrf_score-fusedContribution(hit.ranks.lexical,hit.ranks.semantic))<1e-12);
  assert.ok(run.trace.length>0);
  assert.ok(run.trace.every((e,i)=>e.sequence===i && typeof e.node==="string" && Array.isArray(e.paths)));
}
assert.equal(quotes,30);
assert.equal(data.cases.reduce((s,c)=>s+c.requests,0),64);
assert.equal(data.cases.reduce((s,c)=>s+c.known_input+c.known_output,0),63889);
assert.ok(Math.abs(data.cases.reduce((s,c)=>s+c.known_standard_usd,0)-.180826)<1e-10);
assert.equal(data.summary.quote_integrity.count,quotes);
assert.equal(Object.values(data.summary.confusion_matrix).flatMap(Object.values).reduce((a,b)=>a+b,0),20);
assert.deepEqual(data.journey.map(j=>j.verdicts),[1,9,20]);
assert.deepEqual(exactSpan("😀 A\u00a0“law”\ntext","“law”"),{start:4,end:9,quote:"“law”"});
assert.deepEqual(exactSpan("same same","same"),{start:0,end:4,quote:"same"});
assert.equal(exactSpan("text",""),null);
assert.equal(exactSpan("text","   "),null);
assert.equal(exactSpan("text","Text"),null);
assert.equal(exactSpan("law text","law  text"),null);
assert.equal(data.cases.filter(c=>matchCase(c,"","all","all")).length,20);
assert.equal(data.cases.filter(c=>matchCase(c,"cv-17","all","all")).length,1);
assert.equal(data.cases.filter(c=>matchCase(c,"","CONTRADICTED","all")).length,6);
assert.equal(data.cases.filter(c=>matchCase(c,"","all","multi_hop")).length,5);
for (const item of [...architecture.flatMap(a=>a.files),...questions.map(q=>q.file)]) assert.ok(existsSync(new URL("../"+item,import.meta.url)),item);
const html = render(React.createElement(Showcase,{data}));
for (const expected of ["ClaimVeritas","FAST-NUCES","Muhammad Abbas","Muhammad Sabeeh","Zaid bin Naveed","20 / 20","75%","100%","Skip to showcase content","Full screen"]) assert.ok(html.includes(expected),expected);
for (const [name,Panel] of Object.entries(panels)) {
  const output = render(React.createElement(Panel,props));
  assert.ok(output.length>300,name);
  assert.ok(!output.includes("C:\\Users") && !output.includes("gsk_") && !output.includes("sk-proj-"),name);
}
for (const id of ["CV-01","CV-07","CV-17","CV-13"]) {
  const output = render(React.createElement(panels.Demo,{...props,selected:id}));
  assert.ok(output.includes(data.cases.find(c=>c.id===id).prediction.replaceAll("_"," ")));
  assert.ok(output.includes("/?run="+data.runs[id].run_id));
  assert.ok(!output.includes("Save review") && !output.includes("Offline mock assessment"));
}
const evaluation = render(React.createElement(panels.Evaluation,props));
for (const item of data.cases) assert.ok(evaluation.includes(item.id));
for (const text of ["85.6%","77.3%","40%","0 / 5","25.371s","35.993s","63,889","0.180826","Unmet","not independently human-validated"]) assert.ok(evaluation.includes(text),text);
assert.equal(sections.length,10);
const frozenSections = JSON.parse(readFileSync(new URL("../data/parsed/sections.json",import.meta.url),"utf8"));
const audited = JSON.parse(readFileSync(new URL("../data/parsed/references.json",import.meta.url),"utf8")).filter(r=>r.verified);
let replayStages = 0, citedPaths = 0;
for (const [id,run] of Object.entries(data.runs)) {
  const demo = render(React.createElement(panels.Demo,{...props,selected:id}));
  for (const text of ["Follow the evidence.","MACHINE VERDICT","Recorded confidence","Open Full Result","Authentic recorded OpenAI execution","not a source quotation"]) assert.ok(demo.includes(text),id+text);
  for (const atom of run.atomic_results) {
    const meta = metadata(atom);
    assert.ok(meta.attempts.length>0 && meta.claim.text===atom.atomic_claim);
    for (const [i,e] of atom.evidence.entries()) {
      const parts = sourceSlice(data.sources[e.canonical_section_id].text,e.quote,e.start,e.end);
      assert.ok(parts);
      assert.equal(parts.before+parts.selected+parts.after,data.sources[e.canonical_section_id].text);
      const card = render(React.createElement(EvidenceCard,{data,atom,index:i}));
      assert.ok(card.includes("data-citation=") && card.includes(e.document_version));
      assert.ok(card.includes(e.role) && card.includes(e.source_url));
      const judgment = meta.assessment.judgments.find(j=>j.evidence_id==="e"+(i+1));
      assert.equal(judgment.relation,e.role);
      assert.ok(card.includes(judgment.explanation.replaceAll("&","&amp;").replaceAll("'","&#x27;").replaceAll('"',"&quot;")));
      const viewer = render(React.createElement(SourceViewer,{data,sectionId:e.canonical_section_id,evidence:e,initialOpen:true}));
      assert.ok(viewer.includes("<mark>") && viewer.includes("saved G4 quotation"));
      const damaged = structuredClone(atom); damaged.evidence[i].start++;
      const withheld = render(React.createElement(EvidenceCard,{data,atom:damaged,index:i}));
      assert.ok(withheld.includes("Citation withheld") && !withheld.includes("data-citation="));
      citedPaths += Boolean(e.retrieval_path.length);
    }
    for (const attempt of meta.attempts) {
      const graph = investigationGraph(atom,attempt);
      for (const node of graph.nodes) {
        const section = frozenSections.find(s=>s.id===node.id);
        assert.ok(section && data.sources[node.id]);
        assert.equal(data.sources[node.id].text,section.raw_text);
      }
      for (const edge of graph.edges.filter(e=>e.kind==="reference")) {
        assert.equal(edge.verified,true);
        assert.ok(audited.some(r=>r.from_section_id===edge.from_section_id && r.to_section_id===edge.to_section_id && r.start===edge.start_offset && r.end===edge.end_offset && r.mention===edge.mention));
      }
      for (const node of graph.nodes.filter(n=>n.selected)) assert.ok(atom.evidence.some(e=>e.canonical_section_id===node.id));
    }
  }
  const frames = replayFrames(run);
  assert.equal(frames[0].kind,"input");
  assert.equal(frames.at(-1).kind,"final");
  const sequences = frames.flatMap(f=>f.event ? [f.event.sequence] : []);
  assert.deepEqual(sequences,[...sequences].sort((a,b)=>a-b));
  for (let i=0;i<frames.length;i++) {
    const html = render(React.createElement(Replay,{data,run,frames,index:i,playing:false,select:()=>{},toggle:()=>{}}));
    assert.ok(html.includes(frames[i].title));
    if(frames[i].event) assert.ok(html.includes("Recorded event #"));
    replayStages++;
  }
}
assert.equal(citedPaths,4);
assert.equal(sourceSlice("same same","same",1,5),null);
assert.equal(sourceSlice("😀 law","law",2,5)?.selected,"law");
assert.equal(sourceSlice("text","text",0,5),null);
assert.equal(sourceSlice("text","text",-.5,3.5),null);
const atom = data.runs["CV-12"].atomic_results[0];
const invalidPath = structuredClone(metadata(atom).attempts[0]);
invalidPath.references.results[0].path.find(e=>e.kind==="reference").verified=false;
assert.equal(investigationGraph(atom,invalidPath).edges.length,0);
const local = render(React.createElement(CitationLab,{data,evidence:atom.evidence[1]}));
assert.ok(local.includes("Client-side exact substring check") && local.includes("not a G4 decision"));
assert.ok(render(React.createElement(panels.Demo,{...props,selected:"CV-17"})).includes("No accepted source quotation"));
console.log("Investigation checks passed: 20 scenarios, 30 evidence cards and withheld corruptions, exact Unicode highlighting, 4 cited paths within the audited allowlist, all "+replayStages+" recorded stage views, original source context and explicitly client-only laboratory.");
console.log("Showcase verification passed: 20 actual contracts, 30 exact quotations, all scorer fields/checksums/ranks, Unicode offsets, filters, 10 panels, four verdict archives and implementation references. No provider requests.");

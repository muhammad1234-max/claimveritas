// Rebuild with the bundled @oai/artifact-tool runtime. No inference or network calls.
import fs from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";
const ROOT = path.resolve(import.meta.dirname, "..");
const OUT = path.join(ROOT, "final-presentation");
const BUILD = path.join(ROOT, "tmp/final-presentation-build");
const modules = process.env.RUNTIME_NODE_MODULES;
const skill = process.env.PRESENTATIONS_SKILL_DIR;
if (!modules || !skill) throw Error("Set RUNTIME_NODE_MODULES and PRESENTATIONS_SKILL_DIR.");
const req = createRequire(path.join(modules,"runtime-entry.cjs"));
const { Presentation, PresentationFile } = await import(pathToFileURL(req.resolve("@oai/artifact-tool")).href);
const { makeSpeakerNotesParagraphs, applyPresentationChartFont } = await import(pathToFileURL(path.join(skill,"container_tools/artifact_tool_utils.mjs")).href);
const { defineLayoutSlot, fillLayoutSlot, addSlideNumber } = await import(pathToFileURL(path.join(skill,"container_tools/native_layout_slots.mjs")).href);
const facts = JSON.parse(await fs.readFile(path.join(OUT,"facts.json"),"utf8"));
const C = { bg:"#080F17", panel:"#10232D", panel2:"#142D35", line:"#29434F", white:"#EFF6F7", muted:"#A3B8C7", teal:"#63E3CA", cyan:"#83CFE8", amber:"#F0BE79", red:"#EEA4A4" };
const FONT = "Arial";
const W=1280,H=720;
export const fontPolicy = {basis:"design",families:[FONT]};
const p = Presentation.create({slideSize:{width:W,height:H}});
const master=p.masters.add("ClaimVeritas body");
const layout=p.layouts.add("ClaimVeritas technical");
layout.setParentLayoutId(master.id);
function rect(scope,x,y,w,h,fill=C.panel,border=C.line,name="Panel") {
  return scope.shapes.add({geometry:"rect",name,position:{left:x,top:y,width:w,height:h},fill,line:{style:"solid",fill:border,width:border==="none"?0:1}});
}
function t(scope,text,x,y,w,h,size=18,color=C.white,bold=false,name="Body",align="left") {
  const a=scope.shapes.add({geometry:"textbox",name,position:{left:x,top:y,width:w,height:h},fill:"none",line:{style:"solid",fill:"none",width:0}});
  a.text=text;a.text.style={typeface:FONT,fontSize:size+"pt",color,bold,insets:0,alignment:align,verticalAlignment:"top",autoFit:"none",wrap:"square"};
  return a;
}
function line(scope,x1,y1,x2,y2,color=C.line,width=1,dashed=false) {
  return scope.shapes.add({geometry:"line",name:"Diagram line",position:{left:Math.min(x1,x2),top:Math.min(y1,y2),width:Math.abs(x2-x1),height:Math.abs(y2-y1)},fill:"none",line:{style:dashed?"dashed":"solid",fill:color,width}});
}
const titleSlot=defineLayoutSlot(layout,{name:"Title",type:"title",index:0,position:{left:56,top:49,width:1168,height:68},style:{typeface:FONT,fontSize:"32pt",color:C.white,bold:true,insets:0}});
const subSlot=defineLayoutSlot(layout,{name:"Subtitle",type:"subtitle",index:1,position:{left:56,top:121,width:1168,height:57},style:{typeface:FONT,fontSize:"17pt",color:C.muted,insets:0}});
t(master,"CV",56,671,34,23,12,C.teal,true,"Brand");
t(master,"CLAIMVERITAS",103,674,210,20,9.5,C.muted,false,"Brand");
addSlideNumber(master,{position:{left:1170,top:671,width:54,height:25},style:{typeface:FONT,fontSize:"11pt",color:C.muted,alignment:"right",insets:0}});
const notes=[], sourceMap=[];
function slide(title,sub,script,sources,seconds=40,appendix=false) {
  const s=p.slides.add({layoutId:layout.id});s.background.fill=C.bg;
  fillLayoutSlot(s,titleSlot,title);fillLayoutSlot(s,subSlot,sub);
  s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:[(appendix?"Optional viva slide. ":"Suggested delivery: "+seconds+" seconds. ")+script],sources});
  notes.push({number:p.slides.items.length,title,script,sources,seconds:appendix?0:seconds,appendix});
  sourceMap.push({slide:p.slides.items.length,title,sources});
  return s;
}
function box(s,title,detail,x,y,w,h=94,accent=false) {
  const a=rect(s,x,y,w,h,accent?C.panel2:C.panel,accent?C.teal:C.line,title);
  t(s,title,x+16,y+12,w-32,30,15.5,accent?C.teal:C.white,true,"Panel heading");
  if(detail)t(s,detail,x+16,y+40,w-32,h-42,13.5,C.muted);
  return a;
}
function connect(s,a,b,from="right",to="left",dashed=false,color=C.teal) {
  return s.shapes.connect(a,b,{fromSide:from,toSide:to,kind:"elbow",line:{style:dashed?"dashed":"solid",fill:color,width:1.8},tail:{type:"triangle",width:"sm",length:"sm"}});
}
function pill(s,text,x,y,w,color=C.teal) {
  rect(s,x,y,w,38,C.panel,color);t(s,text,x+12,y+9,w-24,24,12,color,true,"Label");
}
function metric(s,value,label,x,y,w,h=110,color=C.teal,detail="") {
  rect(s,x,y,w,h,C.panel);
  t(s,value,x+20,y+15,w-40,53,32,color,true,"Metric value");
  t(s,label,x+20,y+69,w-40,28,14,C.white,false,"Metric label");
  if(detail)t(s,detail,x+20,y+102,w-40,h-106,11,C.muted);
}
function note(s,text,x=56,y=624,w=1168) { t(s,text,x,y,w,35,11,C.muted,false,"Source note"); }
function table(s,values,x,y,width,height,widths,font=16) {
  const tb=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width,height,values,columnWidths:widths});
  tb.borders.assign({style:"solid",fill:C.line,width:.6});
  for(let r=0;r<values.length;r++){
    tb.rows[r].height=height/values.length;
    for(let c=0;c<values[0].length;c++){
      const cell=tb.getCell(r,c);cell.fill=r===0?C.panel2:C.panel;
      cell.text.style={typeface:FONT,fontSize:font+"pt",color:r===0?C.teal:C.white,bold:r===0,verticalAlignment:"middle",insets:{left:14,right:14,top:10,bottom:10},alignment:c===0?"left":"right"};
    }
  }return tb;
}
async function img(s,file,x,y,w,h,alt) {
  const bytes=await fs.readFile(path.join(OUT,"assets",file));
  return s.images.add({blob:bytes,contentType:file.endsWith(".png")?"image/png":"image/jpeg",fit:"contain",alt,position:{left:x,top:y,width:w,height:h}});
}
function link(s,text,url,x,y,w=700) { const a=t(s,text,x,y,w,38,17,C.teal,true,"Demo link");a.hyperlink={uri:url,isExternal:true};return a; }
function chart(s,categories,values,x,y,w,h,max=20) {
  const ch=s.charts.add("bar",{position:{left:x,top:y,width:w,height:h},categories,series:[{name:"Completed verdicts",values,fill:C.teal,valuesFormatCode:"0"}],barOptions:{direction:"column",grouping:"clustered",gapWidth:100},hasLegend:false,chartFill:C.bg,plotAreaFill:C.bg,chartLine:{style:"solid",fill:"none",width:0},plotAreaLine:{style:"solid",fill:"none",width:0},xAxis:{textStyle:{typeface:FONT,fontSize:"14pt",color:C.muted},line:{style:"solid",fill:C.line,width:1}},yAxis:{min:0,max,majorUnit:5,textStyle:{typeface:FONT,fontSize:"12pt",color:C.muted},majorGridlines:{style:"solid",fill:C.line,width:.7},line:{style:"solid",fill:"none",width:0}},dataLabels:{showValue:true,position:"outEnd",numberFormatCode:"0",showSeriesName:false,showCategoryName:false,textStyle:{typeface:FONT,fontSize:"18pt",color:C.white,bold:true}}});
  applyPresentationChartFont(ch,{fontFamily:FONT});return ch;
}

// 01 / Cover. Intentionally restrained typography for a research presentation.
{
 const s=p.slides.add();s.background.fill=C.bg;
 rect(s,964,0,316,H,"#0D202A","none");
 line(s,964,0,964,H,C.teal,2);
 t(s,"FINAL AGENTIC AI SEMESTER PROJECT",64,62,840,32,13,C.teal,true,"Kicker");
 t(s,"ClaimVeritas",64,156,890,105,60,C.white,true,"Title");
 t(s,"An Agentic Claim Verification System\nwith Traceable Citations",68,280,850,94,25,C.white,false,"Subtitle");
 t(s,"From regulatory claims to verifiable evidence",68,411,830,42,20,C.teal,false,"Tagline");
 t(s,"Muhammad Abbas   23k0068\nMuhammad Sabeeh   23k0002\nZaid bin Naveed   23k0028",68,511,670,109,17,C.muted);
 t(s,"FAST-NUCES\nKarachi",997,480,240,88,25,C.white,true);
 t(s,"Course: Agentic AI",997,597,235,30,14,C.teal);
 t(s,"CV",1005,110,210,160,76,C.teal,true,"Brand");
 line(s,1008,287,1218,287,C.line,1);line(s,1008,310,1175,310,C.line,1);line(s,1008,333,1195,333,C.line,1);
 const script="Good morning. We are presenting ClaimVeritas, our Agentic AI semester project. We built it to make a regulatory answer inspectable: you can see the claim, the source passages and the steps behind the verdict. We will explain the bounded agent, show a genuine saved OpenAI investigation and report our complete twenty-case exploratory evaluation. We will also be explicit about what the quotation checker guarantees and where the model still falls short.";
 const sources=["docs/ClaimVeritas Revised Proposal.docx, cover and section 8.1","plan.md, project header and team responsibilities"];
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:["Suggested delivery: 25 seconds. "+script],sources});
 notes.push({number:1,title:"ClaimVeritas",script,sources,seconds:25,appendix:false});sourceMap.push({slide:1,title:"ClaimVeritas",sources});
}
// 02
{
 const s=slide("A regulatory answer needs inspectable evidence","A fluent response can overlook a qualification, a linked obligation or the boundary of the source",
 "Consider the claim on this slide. A system could answer confidently from general knowledge, but Article 12 gives us something testable: high-risk systems must technically allow automatic event recording. Our real CV-07 execution returned CONTRADICTED and showed the original passage. The harder problem is separating a genuine conflict from a detail the indexed source never specifies. That distinction drives our evidence checks and our later insufficient-evidence results.",
 ["docs/ClaimVeritas Revised Proposal.docx, sections 1.1 and 4.3","evaluation/results/admission-v3/saved-runs.json, CV-07","data/parsed/sections.json, ART_12"],40);
 pill(s,"ACTUAL BENCHMARK CLAIM / CV-07",56,197,386);
 t(s,"“High-risk AI systems are exempt\nfrom automatic event logging.”",56,268,645,130,29,C.white,true);
 pill(s,"Recorded verdict: CONTRADICTED",56,445,415,C.red);
 t(s,"Article 12 requires automatic recording\nof events over the system’s lifetime",56,514,665,80,18,C.muted);
 const issues=[["Long documents","Find the relevant obligation"],["Interconnected provisions","Read articles with their annexes"],["Hallucinated citations","Check the original text"],["Missing evidence","Separate absence from contradiction"]];
 issues.forEach(([a,b],i)=>{t(s,a,790,205+i*102,420,35,19,C.teal,true,"Panel heading");t(s,b,790,245+i*102,420,45,16.5,C.muted);});
}
// 03
{
 const s=slide("ClaimVeritas makes the evidence reviewable","One fixed EU AI Act corpus, four verdict states and a persistent human-review path",
 "A user submits a short assertion or paragraph. The agent decomposes it, searches the frozen corpus, follows permitted references and asks the model to select evidence. G4 checks the quotation against the original section before assessment. The interface keeps the machine verdict and a later reviewer decision separate. Our scope is deliberately limited to a selected original English edition of the EU AI Act. It is research decision support, not legal certification.",
 ["docs/final-report-draft.md, Objective and scope","backend/app/api/schemas.py","docs/corpus.md"],35);
 const a=box(s,"User claim","1–5 atomic claims",56,225,245,105);
 const b=box(s,"Agentic investigation","Search and inspect sources",361,225,260,105,true);
 const c=box(s,"Verified evidence","Exact original quotations",681,225,255,105,true);
 const d=box(s,"Reviewable verdict","Saved result and review",996,225,228,105);
 connect(s,a,b);connect(s,b,c);connect(s,c,d);
 [["SUPPORTED",C.teal],["CONTRADICTED",C.red],["INSUFFICIENT_EVIDENCE",C.cyan],["NEEDS_REVIEW",C.amber]].forEach(([v,color],i)=>{rect(s,56+i*300,408,268,62,C.panel,color);t(s,v.replaceAll("_"," "),69+i*300,v.length>20?417:425,242,51,v.length>20?14.5:15,color,true);});
 t(s,"347 stable sections",56,535,350,40,24,C.white,true);
 t(s,"15 selected articles and 5 annexes",56,580,470,35,16.5,C.muted);
 t(s,"Original English Official Journal edition",620,535,604,40,22,C.white,true);
 t(s,"Regulation (EU) 2024/1689, 12 July 2024",620,580,604,35,16.5,C.muted);
}
// 04
{
 const s=slide("Why an agentic workflow?","Evidence quality changes the next action, while the graph enforces the limits",
 "The upper lane is a simplified conventional RAG baseline. Our workflow adds explicit state and conditional decisions. It can split claims, inspect audited references and reformulate a query when evidence is inadequate. It can also abstain or request review. The model does not execute arbitrary code or run an open-ended loop. LangGraph chooses permitted transitions using validated outputs, while deterministic tools enforce quotation integrity and application limits.",
 ["docs/ClaimVeritas Revised Proposal.docx, section 5.3","backend/app/workflow/graph.py","backend/app/workflow/nodes.py"],45);
 t(s,"Illustrative conventional RAG",56,195,900,35,21,C.muted,true,"Panel heading");
 const one=[box(s,"Retrieve","Find similar text",56,245,300),box(s,"Generate","Answer from retrieved context",484,245,300),box(s,"Return","One response",912,245,312)];
 connect(s,one[0],one[1],"right","left",false,C.muted);connect(s,one[1],one[2],"right","left",false,C.muted);
 t(s,"ClaimVeritas",56,374,900,35,23,C.teal,true,"Panel heading");
 const names=[["Decompose","Track atomic claims"],["Retrieve + links","Inspect explicit references"],["Verify quotations","Enforce original spans"],["Assess + route","Reformulate or finish"]];
 const nodes=names.map(([a,b],i)=>box(s,a,b,56+i*300,429,268,100,true));
 nodes.slice(0,-1).forEach((n,i)=>connect(s,n,nodes[i+1]));
 t(s,"Stateful tools",56,573,260,32,18,C.white,true);
 t(s,"One reformulation per atom",356,573,300,32,17,C.white,true);
 t(s,"Bounded termination",685,573,270,32,18,C.white,true);
 t(s,"Human review",1000,573,225,32,18,C.white,true);
}
// 05
{
 const s=slide("System architecture","One production workflow connects language-model decisions to deterministic source tools",
 "Next.js submits through FastAPI and polls the saved run. The backend admits authorized hosted work and invokes the bounded graph. OpenAI handles structured language operations. Retrieval uses CPU FastEmbed and PostgreSQL with pgvector. Reference traversal and quotation verification read the same frozen source. The database also stores results and append-only reviewer decisions. The showcase is a read-only presentation layer over authentic records, and default new submissions remain clearly labelled mocks until hosted access is authorized.",
 ["docs/architecture.md","backend/app/api/application.py","backend/app/workflow/openai_application.py","docs/investigation-demo.md"],45);
 const ui=box(s,"Next.js","Claim, evidence and review",56,200,222,88);
 const api=box(s,"FastAPI","Validation, polling, save/review",330,200,236,88);
 const graph=box(s,"LangGraph","State, tools and conditional routing",620,200,302,88,true);
 const model=box(s,"OpenAI Responses","gpt-6.1-sol / low reasoning",980,200,244,88);
 connect(s,ui,api);connect(s,api,graph);connect(s,graph,model);
 const enc=box(s,"FastEmbed","Local CPU / 384 dimensions",56,379,222,90);
 const retr=box(s,"Hybrid retrieval","Lexical + cosine + RRF",330,379,270,90,true);
 const refs=box(s,"Audited references","12 occurrences / ≤2 hops",650,379,270,90,true);
 const g4=box(s,"G4 verifier","Original text and exact offsets",970,379,254,90,true);
 connect(s,enc,retr);connect(s,graph,retr,"bottom","top");connect(s,graph,refs,"bottom","top");connect(s,graph,g4,"bottom","top");
 const db=box(s,"PostgreSQL + pgvector","Frozen sources and vectors, persisted results, append-only reviewer decisions",330,551,894,75);
 connect(s,retr,db,"bottom","top");connect(s,refs,db,"bottom","top");connect(s,g4,db,"bottom","top");
 t(s,"Local Docker\nSame stored source",56,552,240,75,17,C.muted);
}
// 06
{
 const s=slide("The LangGraph workflow is bounded","Conditional search and review routing operate per atomic claim",
 "This is the actual node sequence, with span selection and G4 combined in one node. After assessment, deterministic routing either finishes, asks for review, or permits one evidence-driven reformulation. Finish-claim moves to the next atom or finalizes the run. Resource bounds can stop execution earlier. Empty accepted evidence can follow deterministic insufficient routing without an unnecessary hosted assessment. This conditional graph is the course project’s agentic mechanism.",
 ["backend/app/workflow/graph.py","backend/app/workflow/nodes.py","backend/app/workflow/schemas.py","docs/architecture.md"],50);
 const a=box(s,"Decompose","1–5 exact input passages",56,205,210);
 const b=box(s,"Retrieve","Initial fused top five",324,205,210);
 const c=box(s,"Follow references","Audited / max two hops",592,205,235);
 const d=box(s,"Select spans + G4","Only original source slices",895,205,329,94,true);
 connect(s,a,b);connect(s,b,c);connect(s,c,d);
 const e=box(s,"Assess evidence","Structured relation judgments",895,380,329);
 const f=box(s,"Decide","Verdict and next action",592,380,235,94,true);
 const g=box(s,"Finish claim","Continue next atom or finalize",324,380,210);
 const h=box(s,"Finalize + save","Recheck citations",56,380,210);
 connect(s,d,e,"bottom","top");connect(s,e,f,"left","right");connect(s,f,g,"left","right");connect(s,g,h,"left","right");connect(s,g,b,"top","bottom",true);
 t(s,"Next atom",450,321,142,28,12,C.muted);
 const re=box(s,"Reformulate once","Insufficient evidence only",592,548,295,72);
 const review=box(s,"Mark review","Uncertainty or conflict",958,548,266,72);
 connect(s,f,re,"bottom","top",true);connect(s,f,review,"bottom","top",true,C.amber);
 // Native editable connector chain routes the reformulation back to retrieval.
 connect(s,re,b,"left","bottom",true);
 connect(s,review,g,"left","bottom",true,C.amber);
 note(s,"At most 26 model calls and 80 graph steps per run; zero automatic HTTP retries. Failure and review routes terminate safely.");
}
// 07
{
 const s=slide("Hybrid retrieval and audited references","Actual initial CV-12 rankings illustrate how two search signals contribute",
 "Lexical retrieval uses PostgreSQL full-text ranking with legal-identifier handling. Semantic retrieval uses local vectors and cosine similarity. RRF combines ranking positions, which avoids directly comparing incompatible score scales. These are actual retained top-five contributors, not complete standalone search lists. Article 11 ranks first with lexical rank one and semantic rank five. The recorded reference expansion then reaches Annex IV through an audited occurrence. A traversed path still does not establish a correct multi-hop conclusion.",
 ["backend/app/retrieval/repository.py","backend/app/retrieval/ranking.py","evaluation/results/admission-v3/saved-runs.json, CV-12 initial and reference metadata"],45);
 const values=[["Section","Lexical","Semantic","RRF"],...facts.retrieval.slice(0,3).map(h=>[h.section_id.split(":").at(-1),h.ranks.lexical?.toString()??"—",h.ranks.semantic?.toString()??"—",h.rrf_score.toFixed(6)])];
 table(s,values,56,206,680,256,[245,125,140,170],16);
 t(s,"RRF(d) = Σ 1 / (60 + rankₘ(d))",784,214,440,60,22,C.teal,true);
 t(s,"Contributions depend on position\nin each available ranking",784,296,440,70,18,C.muted);
 t(s,"1/61 + 1/65 = 0.031778",784,397,440,50,22,C.white,true);
 const a=box(s,"Article 11","Initial retrieval",56,531,265,74);
 const b=box(s,"Article 11(1)","Structural containment",414,531,310,74);
 const c=box(s,"Annex IV","Audited reference target",825,531,399,74,true);
 connect(s,a,b);connect(s,b,c);
 note(s,"Default initial top five; max two legal-reference hops and ten added sections. PostgreSQL lexical ranking uses ts_rank_cd.");
}
// 08
{
 const s=slide("Citation integrity is a deterministic boundary","Original source identity and offsets remain separate from the model’s interpretation",
 "The model can propose evidence, but the application returns the actual stored source slice. This screenshot shows the accepted Annex IV passage highlighted inside its complete original section. Its Unicode interval is 13,105 to 13,187, with an exclusive end. G4 also supports narrowly defined whitespace and quotation-mark normalization with mappings back to original positions. We recheck citations on save and read. None of these checks proves that the model interpreted the law correctly.",
 ["backend/app/verification/quotes.py","backend/app/verification/service.py","evaluation/results/admission-v3/saved-runs.json, CV-12 e2","docs/showcase-assets/investigation-highlight-detail.jpg"],40);
 await img(s,"source-highlight-crop.png",56,200,725,410,"Actual browser source viewer, cropped to Annex IV context and the original highlighted quotation");
 t(s,"Exact Annex IV quotation",825,205,399,35,18,C.teal,true,"Panel heading");
 t(s,facts.runs["CV-12"].atomic_results[0].evidence[1].quote,825,254,399,145,19,C.white);
 t(s,"Unicode offsets [13105, 13187)",825,420,399,65,20,C.teal,true);
 t(s,"Original source slice matches",825,507,399,40,18,C.white,true,"Panel heading");
 link(s,"Open official Annex IV","https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng#anx_IV",825,560,399);
 note(s,"Actual browser capture. Source authenticity does not guarantee correct legal interpretation.");
}
// 09
{
 const s=slide("Inspect an authentic OpenAI investigation","Recorded inference, exact citations and the original model assessment stay visible together",
 "Let us move from architecture to the actual interface. This is CV-01, a genuine saved OpenAI run that returned SUPPORTED for automatic event logging. The evidence card shows Article 12, its original quotation and the model’s recorded finding. We can then switch to CV-12 to inspect an audited Annex IV path. The demonstration replays saved execution data and spends no API credits. The existing Full Result link performs database-backed read-back and exposes reviewer controls.",
 ["evaluation/results/admission-v3/saved-runs.json, CV-01","docs/investigation-demo.md","docs/showcase-assets/investigation-workspace.jpg"],30);
 await img(s,"investigation-projector-crop.png",56,192,900,420,"Actual CV-01 investigation workspace with claim, verdict, assessment and verified evidence");
 t(s,"SUPPORTED",1000,219,224,44,23,C.teal,true);
 t(s,"Article 12\nOriginal source span",1000,291,224,83,18,C.white,true);
 t(s,"Saved real execution\nNo live inference",1000,413,224,75,17,C.muted);
 link(s,"Open interactive demo","http://localhost:3000/showcase#demo",994,555,230);
 note(s,"Live demonstration: choose Focus view, inspect a source, then switch to the audited-reference scenario.");
}
// 10
{
 const s=slide("Evaluation uses frozen exploratory AI references","The application receives claim text only; reference answers remain outside inference",
 "The selection contains six supported, four contradicted, five multi-hop and five insufficient-evidence cases. Multi-hop is a selection category, not an extra verdict. The final references preserve two candidate review tracks, exact source spans and documented AI-assisted adjudication. The reported lineage is GPT-6.2 throughout, Gemini for seventeen second-track cases and Claude for three revisions. No independent human validation occurred. We froze those references before the evaluated execution and scored saved results deterministically.",
 ["evaluation/exploratory-v1/README.md","evaluation/frozen-ai-exploratory-v1.json, reviewer_comparison and lineage","evaluation/results/admission-v3/summary.json"],45);
 [["6","Supported"],["4","Contradicted"],["5","Multi-hop selection"],["5","Insufficient evidence"]].forEach(([v,n],i)=>metric(s,v,n,56+i*300,198,268,110));
 const review=box(s,"Two AI review tracks","Source-grounded candidate annotations",56,382,338,98);
 const freeze=box(s,"Validate and freeze","Source spans, groups and audited paths",469,382,338,98,true);
 const score=box(s,"Run and score","Normal application / deterministic scorer",882,382,342,98);
 connect(s,review,freeze);connect(s,freeze,score);
 t(s,"Reviewer A: reported GPT-6.2\nReviewer B: Gemini (17), Claude (3)",56,519,650,76,17,C.muted);
 t(s,"AI-annotated exploratory references\nwithout human validation",758,519,466,80,19,C.amber,true);
 note(s,"Reported model/context identities are not independently authenticated. Original independent-human gold requirements remain unmet.");
}
// 11
{
 const s=slide("Four of five primary numerical targets were met","Agreement is measured against the frozen AI references, not independent human legal judgments",
 "All twenty cases completed, with no execution failures. Fifteen verdicts agreed with the frozen AI annotations. Retrieval hit at five, quotation integrity and tool success also met their original numerical thresholds. Insufficient-evidence recall reached only forty percent, below the eighty-percent target. We retain all cases in the appropriate denominators and do not present this as seventy-five-percent legal accuracy. The source-verification guarantee and the model’s interpretation performance are different measurements.",
 ["evaluation/results/admission-v3/summary.json","docs/ClaimVeritas Revised Proposal.docx, Table 6","docs/final-report-draft.md, Admission-v3 measured evaluation"],45);
 metric(s,"20 / 20","Completed cases",56,191,365,103);
 metric(s,"0","Execution failures",458,191,365,103);
 metric(s,"4 / 5","Primary numerical targets",859,191,365,103,C.teal);
 const v=[["Primary measure","Observed","Target","Outcome"],["Verdict agreement","75% (15/20)","≥70%","Met"],["Retrieval hit@5","100% (15/15)","≥75%","Met"],["Quotation integrity","100% (30/30)","100%","Met"],["Tool success","100% (106/106)","≥90%","Met"],["Insufficient recall","40% (2/5)","≥80%","Unmet"]];
 const tb=table(s,v,56,325,1168,288,[460,280,200,228],16.5);
 tb.getCell(5,1).text.color=C.amber;tb.getCell(5,3).text.color=C.amber;
 note(s,"Retrieval excludes five insufficient-evidence cases without positive reference IDs. All 20 cases remain in verdict agreement.");
}
// 12
{
 const s=slide("Measured performance and engineering recovery","Separate benchmark versions remain separate observations",
 "The progression on the left shows completed verdict counts, not a pooled benchmark. The pilot exposed unreliable model-counted character offsets. We replaced those counts with deterministic matching of exact input passages. The next attempt exposed a legitimate request exceeding a stage ceiling, which led to generic measured admission within the existing budgets. The final cohort then completed all twenty cases. The figures on the right belong only to that final version, including the low observed standard cost.",
 ["evaluation/results/admission-v3/summary.json","evaluation/results/admission-v3/request-receipts.json","evaluation/results/exploratory-v1-partial/summary.json","evaluation/results/recovery-v2/summary.json","docs/g8-decomposition-recovery.md","docs/g8-admission-recovery.md"],45);
 t(s,"Completed verdicts / 20 scheduled",56,192,600,32,18,C.white,true,"Panel heading");
 chart(s,["Pilot","Recovery v2","Admission v3"],facts.journey.map(j=>j.verdicts),48,244,555,266);
 t(s,"Offset reliability",56,540,260,30,17,C.teal,true,"Panel heading");t(s,"Unique original passages",56,579,260,40,15.5,C.muted);
 t(s,"Request admission",340,540,270,30,17,C.teal,true,"Panel heading");t(s,"Measured payload bounds",340,579,285,40,15.5,C.muted);
 metric(s,"85.6%","Macro recall@5",665,191,263,105);
 metric(s,"77.3%","Micro recall@5",961,191,263,105);
 metric(s,"25.371 s","Median latency",665,326,263,105,C.white);
 metric(s,"35.993 s","p95 latency",961,326,263,105,C.white);
 rect(s,665,467,559,146,C.panel);
 t(s,"64 requests",686,487,239,40,24,C.teal,true);
 t(s,"63,889 tokens",965,487,239,40,24,C.white,true);
 t(s,"$0.180826",686,544,239,40,23,C.teal,true);
 t(s,"Estimated standard cost",965,549,239,46,15.5,C.muted);
 note(s,"Final output includes 2,504 reasoning tokens. Earlier partial attempts and intervening generic fixes are disclosed.");
}
// 13
{
 const s=slide("The limitations define the next research questions","Successful execution and exact quotations do not establish broad legal reliability",
 "The most important missed targets are insufficient-evidence recall and strict multi-hop evidence coverage. Some outputs cite whole parents where the reference requires exact child provisions, and some lack the necessary recorded path or relation. We keep the zero-of-five result unchanged. The references also lack human validation, and earlier attempts exposed the dataset during development. Future work should improve evidence granularity and abstention, then evaluate with independent expert annotations on a larger untouched sample.",
 ["evaluation/results/admission-v3/multi-hop-analysis.json","evaluation/results/admission-v3/analysis.md","docs/final-report-draft.md, Interpretation of errors and evidence coverage","evaluation/exploratory-v1/README.md"],45);
 metric(s,"40%","Insufficient recall, target ≥80%",56,204,550,126,C.amber);
 metric(s,"0 / 5","Strict necessary multi-hop coverage",674,204,550,126,C.amber);
 const items=[["Evidence granularity","Improve exact provision IDs, assessed relations and required paths"],["Controlled abstention","Distinguish unsupported specificity from positive contradiction"],["Independent evaluation","Expert annotations and a larger untouched sample"],["Broader source coverage","Explicitly version additional or updated regulatory text"]];
 items.forEach(([a,b],i)=>{const x=i%2?674:56,y=390+Math.floor(i/2)*121;t(s,a,x,y,550,35,20,C.teal,true,"Panel heading");t(s,b,x,y+44,550,61,17,C.muted);});
 note(s,"AI-only references, correlated model-family errors, twenty purposively selected cases and development exposure limit generalization.");
}
// 14
{
 const s=slide("ClaimVeritas makes regulatory decisions inspectable","A working bounded agent, traceable evidence and a complete measured exploratory study",
 "Our main contribution is the integrated, inspectable system. It combines hybrid retrieval and audited references with deterministic quotation checks, bounded orchestration and persistent reviewer support. We completed a real OpenAI evaluation and kept both its achievements and limitations visible. The interactive demonstration lets you inspect the evidence rather than take a verdict on trust. Thank you. We are ready to demonstrate a recorded investigation or discuss the implementation in more detail.",
 ["docs/final-report-draft.md","docs/investigation-demo.md","evaluation/results/admission-v3/summary.json"],30);
 t(s,"From regulatory claims\nto verifiable evidence",56,232,1050,165,42,C.white,true,"Closing statement");
 pill(s,"BOUNDED AGENT",56,452,275);pill(s,"ORIGINAL CITATIONS",389,452,300);pill(s,"REVIEWABLE RESULTS",746,452,330);
 link(s,"Explore the investigation workspace","http://localhost:3000/showcase#demo",56,561,940);
 t(s,"Q&A",1051,540,173,70,38,C.teal,true,"Panel heading","right");
 s.hidden=false;
}

// Optional backup slides stay out of the ordinary slideshow.
function backup(title,sub,script,sources){const s=slide(title,sub,script,sources,0,true);s.hidden=true;t(s,"OPTIONAL VIVA",1000,22,224,22,10,C.teal,true,"Appendix label","right");return s;}
// 15
{
 const s=backup("Why LangGraph, and what stops the agent?","Explicit state and conditional edges make the workflow inspectable and bounded",
 "LangGraph supplies the state-machine structure, not unrestricted autonomy. The graph tracks claims, attempts, verified evidence and errors. One evidence-driven reformulation is available per atom. The worker, graph, tool and provider limits enforce termination even if the model is uncertain. Unknown usage and session-level safety failures stop execution; contained failures remain recorded rather than receiving fabricated predictions.",
 ["backend/app/workflow/graph.py","backend/app/workflow/schemas.py","docs/hosted-application.md"]);
 [["State","Claims, queries, attempts, evidence and trace"],["Conditional action","Finish, reformulate once or request review"],["Graph bounds","1–5 atoms, ≤80 graph steps, ≤26 model calls"],["Execution bounds","45 s HTTP, 300 s worker, concurrency one"]].forEach(([a,b],i)=>{t(s,a,56,209+i*100,280,40,21,C.teal,true,"Panel heading");t(s,b,380,209+i*100,844,65,21,C.white);});
}
// 16
{
 const s=backup("RRF combines ranks without mixing score scales","The final implementation uses k = 60 and deterministic section-ID tie-breaking",
 "For each section, add one reciprocal contribution for each ranking in which it appears. The actual CV-12 Article 11 candidate has lexical rank one and semantic rank five. Its total is one over sixty-one plus one over sixty-five. A semantic-only candidate at rank one contributes only one over sixty-one. These are relevance ranking signals, not calibrated probabilities or evidence-entailment scores.",
 ["backend/app/retrieval/ranking.py","evaluation/results/admission-v3/saved-runs.json, CV-12"]);
 t(s,"RRF(d) = Σₘ 1 / (60 + rankₘ(d))",56,215,1168,80,35,C.teal,true);
 table(s,[["Actual CV-12 section","Lexical","Semantic","RRF"],...facts.retrieval.map(h=>[h.section_id.split(":").at(-1),h.ranks.lexical?.toString()??"—",h.ranks.semantic?.toString()??"—",h.rrf_score.toFixed(8)])],56,346,1168,260,[550,180,180,258],16);
}
// 17
{
 const s=backup("Why pgvector and FastEmbed?","Original text, local embeddings and saved decisions share a relational store",
 "FastEmbed runs BAAI/bge-small-en-v1.5 locally on CPU and emits 384-dimensional vectors. The corpus has 375 lossless embedding chunks and 347 section-level records. Semantic search uses exact pgvector cosine distance, then aggregates the best chunk back to its section. PostgreSQL also provides lexical search and transactions. We do not need a separate vector database or approximate index for this small corpus.",
 ["docs/g2-verification.md","backend/app/ingestion/embeddings.py","backend/app/retrieval/repository.py","docs/architecture.md"]);
 metric(s,"384D","Local CPU embedding vectors",56,206,355,135);
 metric(s,"375","Lossless source chunks",463,206,355,135);
 metric(s,"347","Stable corpus sections",869,206,355,135);
 const a=box(s,"FastEmbed","BAAI/bge-small-en-v1.5",56,430,300,100);
 const b=box(s,"pgvector cosine","Similarity = 1 − distance",489,430,300,100,true);
 const c=box(s,"Section aggregation","Best chunk, original full text",922,430,302,100);
 connect(s,a,b);connect(s,b,c);note(s,"Exact cosine search; no HNSW/IVFFlat index in the evaluated small-corpus deployment.");
}
// 18
{
 const s=backup("G4 returns original Unicode source slices","Carefully defined normalization preserves a mapping back to the stored original text",
 "The verifier first binds the specified source identity and edition. It supports exact matches and a narrow normalization of whitespace and quotation marks. Character mappings recover the original code-point interval. The returned quotation must equal the stored slice. Repeated phrases are handled deterministically, mismatched identifiers and invalid offsets fail safely, and serialization rechecks the source on save/read. The browser laboratory illustrates exact substring checks only.",
 ["backend/app/verification/quotes.py","backend/app/verification/service.py","docs/g4-verification.md"]);
 const q=facts.runs["CV-12"].atomic_results[0].evidence[1];
 rect(s,56,209,1168,155,C.panel);t(s,q.quote,78,240,1120,90,24,C.white);
 t(s,"ANNEX_IV",56,412,355,42,25,C.teal,true);t(s,"[13105, 13187)",485,412,400,42,25,C.white,true);
 t(s,"source[start:end] == displayed quotation",56,499,1168,60,27,C.teal,true);
 note(s,"No fuzzy or semantic quotation matching. Textual integrity and the model’s entailment judgment remain separate.");
}
// 19
{
 const s=backup("Reference traversal follows audited occurrences","Structural containment preserves hierarchy without creating a legal-reference hop",
 "Traversal uses the frozen twelve-occurrence allowlist and a verified database view. Unreviewed candidates and unresolved diagnostics remain stored for provenance but cannot become trusted edges. Direction, exact occurrence identity and containment steps survive in saved paths. Depth is at most two legal-reference hops, with at most ten additions and cycle/duplicate handling. The displayed CV-12 path is real, yet its strict multi-hop evaluation still fails the required exact-ID/path specification.",
 ["backend/app/retrieval/traversal.py","docs/g3-verification.md","evaluation/results/admission-v3/saved-runs.json, CV-12","evaluation/results/admission-v3/multi-hop-analysis.json"]);
 metric(s,"12","Audited occurrences",56,202,355,124);
 metric(s,"112","Unreviewed candidates, excluded",463,202,355,124,C.amber);
 metric(s,"57","Unresolved diagnostics, excluded",869,202,355,124,C.amber);
 const a=box(s,"Article 11","Initial retrieved source",56,426,315,96);
 const b=box(s,"Article 11(1)","Contains / no legal hop",453,426,315,96);
 const c=box(s,"Annex IV","Audited occurrence / hop 1",850,426,374,96,true);
 connect(s,a,b,"right","left",true,C.muted);connect(s,b,c);
 note(s,"Direction and audited occurrence are retained. Reaching a section does not prove complete necessary-evidence coverage.");
}
// 20
{
 const s=backup("Structured output and spending fail safely","Strict schemas protect structure; independent application checks enforce meaning and bounds",
 "The OpenAI Responses adapter requests strict JSON Schema, then validates with Pydantic and domain checks. Refusals, incomplete envelopes, invalid claims and unsafe citations cannot bypass those boundaries. Before dispatch, durable accounting reserves bounded requests and cost. The final benchmark allowed three dollars aggregate, with no fallback or HTTP retry. Actual standard usage cost was much lower, but conservative reservation is distinct from billing and does not authorize another run.",
 ["backend/app/workflow/openai_application.py","backend/app/core/openai_http.py","backend/app/core/openai_session.py","evaluation/results/admission-v3/batch-accounting.json"]);
 const a=box(s,"Strict JSON Schema","OpenAI Responses",56,218,328,100);
 const b=box(s,"Pydantic + domain checks","Claims, offsets and evidence IDs",475,218,330,100,true);
 const c=box(s,"Deterministic boundaries","G4, routing and durable admission",895,218,329,100);
 connect(s,a,b);connect(s,b,c);
 table(s,[["Final benchmark policy","Bound"],["Aggregate / batch / case","$3.00 / $1.00 / $0.30"],["Completion tokens per request","1,024 including reasoning"],["Concurrency / automatic HTTP retries","1 / 0"],["Standard usage estimate / conservative settlement","$0.180826 / $0.352600"]],56,387,1168,226,[790,378],15.5);
}
// 21
{
 const s=backup("What does 75% agreement represent?","Fifteen of twenty predictions matched frozen AI annotations without human validation",
 "The eleven supported reference cases include six supported selections and five multi-hop selections. Nine matched and two went to review. All four contradicted references matched. Of five insufficient references, two matched, two became contradicted and one went to review. Every case remains in the denominator. The Wilson interval is wide, and the labels are exploratory AI references rather than independent legal truth. A review prediction can be cautious while still disagreeing with the reference.",
 ["evaluation/results/admission-v3/summary.json","evaluation/exploratory-v1/README.md"]);
 const matrix=facts.summary.confusion_matrix;
 table(s,[["AI reference / prediction","Supported","Contradicted","Insufficient","Review"],...["SUPPORTED","CONTRADICTED","INSUFFICIENT_EVIDENCE"].map(r=>[r.replaceAll("_"," "),...["SUPPORTED","CONTRADICTED","INSUFFICIENT_EVIDENCE","NEEDS_REVIEW"].map(c=>String(matrix[r][c]))])],56,234,1168,262,[440,182,182,182,182],16);
 t(s,"15/20 agreement",56,552,400,40,25,C.teal,true);
 t(s,"95% Wilson interval: 53.1–88.8%",590,552,634,40,23,C.muted);
 note(s,"No NEEDS_REVIEW reference cases and no final execution failures. Review rate 3/20; abstention including insufficient 5/20.");
}
// 22
{
 const s=backup("Why did strict multi-hop coverage remain 0/5?","The frozen rule requires necessary groups, exact source IDs, relations and audited paths",
 "A related parent provision is not automatically credited as a required child identifier. CV-12 shows the distinction. The reference requires Annex IV item five and Article 9 paragraph two through the specified audited path. The application cited the parent Annex IV and retrieved Article 9 paragraph two directly. The words can overlap, but the saved evidence does not satisfy the unchanged strict rule. We did not add hierarchy-based credit after seeing the results.",
 ["evaluation/results/admission-v3/multi-hop-analysis.json","docs/final-report-draft.md, Interpretation of errors and evidence coverage"]);
 table(s,[["CV-12","Frozen requirement","Actual retained evidence"],["Documentation element","ANNEX_IV_ITEM_5","ANNEX_IV, supports"],["Lifecycle obligation","ART_9_P2 via required path","ART_9_P2, initial retrieval"],["Strict evidence coverage","Exact groups + relation + path","Not satisfied"]],56,224,1168,276,[260,454,454],16);
 t(s,"Multi-hop verdict agreement: 3/5",56,551,700,45,25,C.teal,true);
 t(s,"Strict evidence coverage: 0/5",760,551,464,70,23,C.amber,true);
 note(s,"The result does not establish that no linked source text was found. Evidence granularity remains a future improvement.");
}
// 23
{
 const s=backup("How can another person reproduce the project?","Source bytes, archived runs and deterministic scores have a read-only reproduction path",
 "Use the committed setup instructions and lockfiles for a fresh environment. Docker starts the local stack, with live inference disabled. Migrations, pinned ingestion and cached local embeddings prepare retrieval. The saved benchmark archives and scorer reproduce measurements without new model calls. Opening the showcase uses bundled authentic results. A new hosted execution needs fresh credit confirmation and its own authorization. Independent-machine startup evidence and the final recording remain manual delivery tasks.",
 ["README.md, committed ClaimVeritas setup","docs/showcase-handoff.md","evaluation/results/admission-v3/reproduce.md","docs/backup-restore.md"]);
 [["1","Build the pinned local stack","Docker, migrations, original source and cached CPU model"],["2","Inspect saved authentic results","/showcase#demo and existing saved-run read-back"],["3","Reproduce the fixed score","Archived case records + frozen references + read-only scorer"],["4","Keep hosted access disabled","Fresh authorization required for any new paid inference"]].forEach(([n,a,b],i)=>{t(s,n,56,208+i*102,60,55,28,C.teal,true);t(s,a,138,208+i*102,1086,35,21,C.white,true,"Panel heading");t(s,b,138,250+i*102,1086,45,17,C.muted);});
}

// Deliver human-readable notes and a source map directly from the authored deck.
await fs.mkdir(path.join(OUT,"previews"),{recursive:true});
await fs.mkdir(BUILD,{recursive:true});
const scriptLines=["# ClaimVeritas presenter script","","Main sequence: 14 slides. Optional viva: slides 15–23. Speaker notes in the PPTX contain the same cues and sources.",""];
for(const n of notes){scriptLines.push("## "+n.number+". "+n.title,"",n.appendix?"Optional viva response.":"Suggested time: "+n.seconds+" seconds.","",n.script,"","Sources: "+n.sources.join("; "),"");}
await fs.writeFile(path.join(OUT,"Presenter_Script.md"),scriptLines.join("\n"));
await fs.writeFile(path.join(OUT,"sources.json"),JSON.stringify(sourceMap,null,2));
await fs.writeFile(path.join(BUILD,"deck.json"),JSON.stringify(p.toProto()));
await fs.writeFile(path.join(BUILD,"notes.json"),JSON.stringify(notes,null,2));
for(const [i,s] of p.slides.items.entries()){
  const blob=await p.export({slide:s,format:"png",scale:1});
  await fs.writeFile(path.join(OUT,"previews","slide-"+String(i+1).padStart(2,"0")+".png"),new Uint8Array(await blob.arrayBuffer()));
  console.log("Rendered slide "+(i+1));
}
await(await PresentationFile.exportPptx(p)).save(path.join(BUILD,"candidate.pptx"));
// backup_pdf.py creates the all-slide visual backup from the inspected renders.
console.log("Created "+p.slides.items.length+" slides. Main speaking time: "+notes.reduce((sum,n)=>sum+n.seconds,0)+" seconds.");

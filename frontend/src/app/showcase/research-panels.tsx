"use client";

import { useState } from "react";
import { architecture, questions } from "./content";
import { Metric, SectionTitle, Verdict, percent, shortId, type PanelProps } from "./showcase";
import styles from "./showcase.module.css";

export function Overview({ data, navigate }: PanelProps) {
  const proof = data.runs["CV-01"].atomic_results[0].evidence[0];
  return <div className={styles.enter}>
    <div className={styles.hero}>
      <div><p className={styles.overline}>FAST-NUCES, KARACHI · AGENTIC AI PROJECT</p>
        <h1 className={styles.heroTitle}>Claims meet<br /><em>evidence.</em></h1>
        <p className={styles.heroSubtitle}>ClaimVeritas</p>
        <p className={styles.lead}>An inspectable agent for EU AI Act claim verification. It retrieves regulatory evidence, checks every quotation and makes its decisions traceable.</p>
        <div className={styles.actions}><button className={styles.primary} onClick={() => navigate("demo")}>Explore a real execution ↗</button><button onClick={() => navigate("architecture")}>See the architecture</button></div>
        <p className={styles.team}>Muhammad Abbas · Muhammad Sabeeh · Zaid bin Naveed</p>
      </div>
      <div className={styles.proofCard}><div className={styles.cardHeading}><span className={styles.overline}>ACTUAL OPENAI RESULT · CV-01</span><span className={styles.onlineDot} /></div><Verdict value="SUPPORTED" />
        <p className={styles.proofClaim}>{data.cases[0].claim}</p>
        <div className={styles.sourceLabel}><span>VERIFIED SOURCE EXCERPT</span><code>{shortId(proof.canonical_section_id)}</code></div>
        <blockquote>{proof.quote}</blockquote><p className={styles.muted}>Original English Official Journal edition · exact source slice</p>
        <button className={styles.textButton} onClick={() => navigate("citations")}>Inspect the trust boundary →</button>
      </div>
    </div>
    <div className={styles.grid3}>
      <Metric title="Real-model benchmark" value="20 / 20" note="Completed cases · admission-v3" />
      <Metric title="Reference agreement" value={percent(data.summary.accuracy)} note="Exploratory AI annotations · no human validation" />
      <Metric title="Quotation integrity" value={percent(data.summary.quote_integrity)} note="30 / 30 independently rechecked source spans" />
    </div>
    <div className={styles.grid3}>
      <div className={styles.card}><p className={styles.overline}>01 / THE PROBLEM</p><h2>Confident claims, missing proof</h2><p>Regulatory assertions can omit qualifications, mix obligations or cite words that the source never used.</p></div>
      <div className={styles.card}><p className={styles.overline}>02 / THE APPROACH</p><h2>Retrieve. Verify. Assess.</h2><p>Bounded LangGraph orchestration connects hybrid search, audited references, exact quotation checks and structured model assessment.</p></div>
      <div className={styles.card}><p className={styles.overline}>03 / THE DELIVERABLE</p><h2>An auditable research MVP</h2><p>A working web application, saved evidence, reviewer history and a reproducible measured evaluation.</p></div>
    </div>
    <div className={styles.scopeStrip}><span><strong>347</strong> source sections</span><span><strong>15 + 5</strong> articles + annexes</span><span><strong>384D</strong> local embeddings</span><span><strong>12</strong> audited reference occurrences</span></div>
  </div>;
}

export function Architecture() {
  const [selected, setSelected] = useState("graph");
  const item = architecture.find(n => n.id === selected)!;
  return <div className={styles.enter}><SectionTitle kicker="SYSTEM DESIGN" title="One pipeline. Inspectable boundaries." text="Select a component to explore its responsibility, data contract and implementation. This diagram explains architecture; it is not a recorded execution." />
    <div className={styles.archLayout}><div className={styles.archGrid} aria-label="Interactive architecture">
      {architecture.map((n, i) => <button key={n.id} aria-pressed={selected === n.id} onClick={() => setSelected(n.id)}><span className={styles.nodeNumber}>0{i+1}</span><small>{n.layer}</small><strong>{n.title}</strong><span className={styles.nodeArrow}>↗</span></button>)}
      <p className={styles.archFlow}>UI ↔ API ↔ Graph · Graph ↔ retrieval / model / verifier · all saved state ↔ PostgreSQL</p>
    </div><div className={styles.inspector} aria-live="polite"><p className={styles.overline}>{item.layer}</p><h2>{item.title}</h2><p>{item.purpose}</p><dl><dt>INPUT</dt><dd>{item.input}</dd><dt>OUTPUT</dt><dd>{item.output}</dd></dl><p className={styles.overline}>IMPLEMENTATION REFERENCES</p>{item.files.map(f => <code className={styles.file} key={f}>{f}</code>)}<p className={styles.overline}>CONTRACT / IMPLEMENTATION NOTE</p><pre>{item.excerpt}</pre></div></div>
    <div className={styles.callout}>The model proposes structured decisions. Original source text, trusted-reference policy, G4 verification and spending controls remain deterministic application boundaries.</div>
  </div>;
}

export function Journey({ data }: PanelProps) {
  const milestones = [
    ["01", "Freeze the source", "Official English EU AI Act snapshot, stable IDs, provenance and reproducible parsing."],
    ["02", "Find linked evidence", "PostgreSQL lexical search + local semantic vectors, RRF and audited two-hop traversal."],
    ["03", "Make quotations inspectable", "G4 returns exact original source slices with Unicode offsets and provenance."],
    ["04", "Bound the agent", "LangGraph state, one query reformulation per atom, review routing and durable persistence."],
    ["05", "Integrate real OpenAI", "Strict Responses schemas, usage accounting, single-use authorizations and a genuine hosted web result."],
    ["06", "Derive claim offsets", "After the pilot failure, generic unique passage matching replaced model-counted character positions."],
    ["07", "Recover request admission", "Measured serialization and budget-derived stage allocation addressed legitimate larger contexts."],
    ["08", "Complete the real benchmark", "All twenty cases received verdicts in admission-v3. Missed targets remain visible."],
  ];
  return <div className={styles.enter}><SectionTitle kicker="ENGINEERING JOURNEY" title="From isolated proof to complete measurement." text="Separate benchmark versions preserve both failures and the generic engineering changes between attempts. These results are not pooled." />
    <div className={styles.grid3}>{data.journey.map((j, i) => <div className={styles.journeyCard} key={j.name}><span className={styles.overline}>ATTEMPT 0{i+1} · {j.name}</span><strong>{j.verdicts}<small> / {j.cases}</small></strong><p>Completed verdicts in that version</p><div className={styles.bar}><span style={{ width: (100*j.verdicts/j.cases) + "%" }} /></div></div>)}</div>
    <div className={styles.timeline}>{milestones.map(([n, title, detail]) => <div key={n}><span>{n}</span><div><h2>{title}</h2><p>{detail}</p></div></div>)}</div>
    <div className={styles.callout}>Development exposure is disclosed: reliability fixes followed earlier partial evaluations. The final frozen AI reference set and final scorer were preserved.</div>
  </div>;
}

export function Questions({ navigate }: Pick<PanelProps, "navigate">) {
  const [query, setQuery] = useState("");
  const visible = questions.filter(q => (q.title + q.short + q.detail).toLowerCase().includes(query.toLowerCase()));
  return <div className={styles.enter}><SectionTitle kicker="EVALUATOR DESK" title="Ask the implementation." text="Search concise answers, then expand for technical detail and repository references. All answers describe the accepted system; no model requests are made." />
    <label className={styles.searchLabel}>Search technical questions<input type="search" value={query} onChange={e => setQuery(e.target.value)} placeholder="Try RRF, LangGraph, costs, quotation…" /></label>
    <div className={styles.chips}>{["LangGraph", "RRF", "costs", "human", "quotation"].map(x => <button key={x} onClick={() => setQuery(x)}>{x}</button>)}<button onClick={() => setQuery("")}>Show all</button></div>
    <p role="status" className={styles.muted}>{visible.length} questions</p><div className={styles.qa}>{visible.map(q => <details key={q.title}><summary><strong>{q.title}</strong><span>{q.short}</span></summary><p>{q.detail}</p><code className={styles.file}>{q.file}</code><button className={styles.textButton} onClick={() => navigate(q.section)}>Open related section →</button></details>)}</div>
    {!visible.length && <div className={styles.empty}>No matching question. Clear the search to explore all topics.</div>}
  </div>;
}

export function Limitations({ navigate }: Pick<PanelProps, "navigate">) {
  const limits = [
    ["Reference provenance", "Source-grounded dual-model AI annotations received no independent human validation. They are exploratory references, not human gold labels.", "Future study: independent human judgments and adjudication."],
    ["Twenty-case sample", "Small denominators create wide uncertainty. The 75% agreement estimate has a Wilson 95% interval of about 53.1–88.8%.", "Future study: a larger preregistered, independently authored sample."],
    ["Development exposure", "Two partial attempts informed generic engineering fixes. Shared model-family bias and correlated reviewer mistakes remain possible.", "Future study: separate development and untouched evaluation sets."],
    ["Insufficient-evidence recall", "2/5 cases matched the insufficient reference label. The original 80% target was not achieved.", "Future work: distinguish unsupported specificity, contradiction and review more reliably."],
    ["Strict multi-hop coverage", "0/5 passed the frozen exact-ID, relationship and audited-path rule. Linked retrieval alone is not multi-hop reasoning.", "Future work: evaluate complete necessary evidence groups and citation specificity."],
    ["Legal scope and interpretation", "A selected original-edition corpus is not complete current law. Verified quotations establish textual fidelity, not correct legal interpretation.", "Use: research decision support, with informed human review."],
  ];
  return <div className={styles.enter}><SectionTitle kicker="RESEARCH FINDINGS" title="Clear boundaries. Credible conclusions." text="The system demonstrates an auditable engineering pipeline. Its measured limitations define what the results can support." />
    <div className={styles.grid2}>{limits.map(([title, finding, future]) => <div className={styles.card} key={title}><span className={styles.amberDot} /><h2>{title}</h2><p>{finding}</p><p className={styles.future}>{future}</p></div>)}</div>
    <div className={styles.actions}><button className={styles.primary} onClick={() => navigate("evaluation")}>Return to measured results</button><button onClick={() => navigate("questions")}>Open technical Q&A</button></div>
  </div>;
}

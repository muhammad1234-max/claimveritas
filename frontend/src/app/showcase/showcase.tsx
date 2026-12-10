"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { sections } from "./content";
import { Overview, Architecture, Journey, Questions, Limitations } from "./research-panels";
import { Demo, Workflow, Retrieval, Citations } from "./system-panels";
import { Evaluation } from "./evaluation";
import type { Case, Ratio, ShowcaseData } from "./types";
import styles from "./showcase.module.css";

export const label = (s: string) => s.replaceAll("_", " ");
export const percent = (r: Ratio) => r.percent === null ? "N/A" : r.percent.toFixed(1).replace(".0", "") + "%";
export const shortId = (id: string) => id.split(":").at(-1) ?? id;
export const money = (value: number) => "$" + value.toFixed(6);

export function Verdict({ value }: { value: string | null }) {
  return <span className={styles.verdict} data-verdict={value}>{label(value ?? "UNAVAILABLE")}</span>;
}

export function Metric({ title, value, note, tone }: { title: string; value: string; note: string; tone?: string }) {
  return <div className={styles.metric} data-tone={tone}><span>{title}</span><strong>{value}</strong><small>{note}</small></div>;
}

export function CaseSelect({ cases, value, onChange }: { cases: Case[]; value: string; onChange: (id: string) => void }) {
  return <label className={styles.selectLabel}>Recorded case
    <select value={value} onChange={e => onChange(e.target.value)}>{cases.map(c => <option key={c.id} value={c.id}>{c.id + " · " + label(c.prediction ?? "Unavailable")}</option>)}</select>
  </label>;
}

export function SectionTitle({ kicker, title, text }: { kicker: string; title: string; text: string }) {
  return <div className={styles.sectionTitle}><p className={styles.overline}>{kicker}</p><h1>{title}</h1><p className={styles.lead}>{text}</p></div>;
}

export type PanelProps = { data: ShowcaseData; navigate: (id: string) => void };
export type SystemProps = PanelProps & { selected: string; chooseCase: (id: string) => void; present?: () => Promise<void>; isFullscreen?: boolean };

export function Showcase({ data }: { data: ShowcaseData }) {
  const [active, setActive] = useState("overview");
  const [selected, setSelected] = useState("CV-01");
  const [fullScreen, setFullScreen] = useState(false);
  const [screenMessage, setScreenMessage] = useState("");
  const root = useRef<HTMLDivElement>(null);
  const activeIndex = sections.findIndex(section => section[0] === active);

  const navigate = useCallback((id: string) => {
    if (!sections.some(s => s[0] === id)) return;
    setActive(id);
    window.history.replaceState(null, "", "#" + id);
    root.current?.scrollTo({ top: 0, behavior: "instant" });
    window.scrollTo({ top: 0, behavior: "instant" });
  }, []);

  useEffect(() => {
    const fromHash = () => {
      const id = window.location.hash.slice(1);
      if (sections.some(s => s[0] === id)) setActive(id);
    };
    const initial = requestAnimationFrame(fromHash);
    window.addEventListener("hashchange", fromHash);
    return () => { cancelAnimationFrame(initial); window.removeEventListener("hashchange", fromHash); };
  }, []);

  useEffect(() => {
    const handle = (e: KeyboardEvent) => {
      const el = e.target as HTMLElement;
      if (el.closest("input, textarea, select, [contenteditable=true]") || e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.key === "ArrowRight" || e.key === "PageDown") {
        e.preventDefault(); navigate(sections[Math.min(activeIndex + 1, sections.length - 1)][0]);
      }
      if (e.key === "ArrowLeft" || e.key === "PageUp") {
        e.preventDefault(); navigate(sections[Math.max(activeIndex - 1, 0)][0]);
      }
    };
    window.addEventListener("keydown", handle);
    return () => window.removeEventListener("keydown", handle);
  }, [activeIndex, navigate]);

  useEffect(() => {
    const changed = () => setFullScreen(Boolean(document.fullscreenElement));
    document.addEventListener("fullscreenchange", changed);
    return () => document.removeEventListener("fullscreenchange", changed);
  }, []);

  async function toggleScreen() {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else if (root.current?.requestFullscreen) await root.current.requestFullscreen();
      else setScreenMessage("Use your browser’s full-screen control to present.");
    } catch { setScreenMessage("Full-screen is unavailable here. The showcase remains usable in the browser."); }
  }

  const props = { data, navigate };
  const system = { ...props, selected, chooseCase: setSelected, present: toggleScreen, isFullscreen: fullScreen };
  return <div className={styles.portal} ref={root}>
    <a href="#showcase-content" className={styles.skip}>Skip to showcase content</a>
    <aside className={styles.rail}>
      <Link href="/showcase" className={styles.brand} aria-label="ClaimVeritas showcase home"><span className={styles.brandMark}>C<span>V</span></span><span>Claim<span>Veritas</span><small>RESEARCH SHOWCASE</small></span></Link>
      <nav aria-label="Showcase sections">{sections.map(([id, name]) => <button key={id} onClick={() => navigate(id)} aria-current={active === id ? "page" : undefined}><span className={styles.navDot} />{name}</button>)}</nav>
      <div className={styles.railBottom}><span className={styles.onlineDot} /> Offline-ready archive<p>Evaluated checkpoint <code>{data.evaluated_commit}</code></p><Link href="/">Verification workspace ↗</Link></div>
    </aside>
    <div className={styles.shell}>
      <div className={styles.topbar}><p>Research / <strong>{sections[activeIndex][1]}</strong></p><div><span className={styles.archiveMode}>Saved real results</span><button onClick={toggleScreen}>{fullScreen ? "Exit full screen" : "Full screen ↗"}</button></div></div>
      {screenMessage && <p role="status" className={styles.callout}>{screenMessage}</p>}
      <main className={styles.canvas} id="showcase-content" tabIndex={-1}>
        {active === "overview" && <Overview {...props} />}
        {active === "demo" && <Demo {...system} />}
        {active === "architecture" && <Architecture />}
        {active === "workflow" && <Workflow key={selected} {...system} />}
        {active === "retrieval" && <Retrieval {...system} />}
        {active === "citations" && <Citations {...props} />}
        {active === "evaluation" && <Evaluation {...system} />}
        {active === "journey" && <Journey {...props} />}
        {active === "questions" && <Questions navigate={navigate} />}
        {active === "limitations" && <Limitations navigate={navigate} />}
      </main>
      <footer className={styles.footer}><div><strong>Research decision support</strong><span>Not legal advice or compliance certification.</span></div><div className={styles.guide}><button disabled={activeIndex === 0} onClick={() => navigate(sections[activeIndex-1][0])}>← Previous</button><span>{activeIndex+1} / {sections.length}</span><button disabled={activeIndex === sections.length-1} onClick={() => navigate(sections[activeIndex+1][0])}>Next →</button></div><small>← → / Page Up / Page Down · guided sections</small></footer>
    </div>
  </div>;
}

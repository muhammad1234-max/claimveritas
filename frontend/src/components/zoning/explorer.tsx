"use client";

import Link from "next/link";
import { useEffect, useRef, useState, type FormEvent } from "react";
import {
  buildRequest, emptyForm, fetchOptions, formatDate, formFromRequest, lookup, optionalFields, unitField, validate,
  visibleFields, ZoningError, type Field, type Form, type Lookup, type Measure, type Options,
} from "@/lib/zoning";
import { strings } from "@/lib/strings";
import { ZoningResult } from "./result";
import styles from "./zoning.module.css";

const t = strings.explorer;
type Status = "idle" | "loading" | "done" | "error";

export function ZoningExplorer({ initialOptions }: { initialOptions: Options | null }) {
  const [options, setOptions] = useState(initialOptions);
  const [form, setForm] = useState<Form>(emptyForm);
  const [errors, setErrors] = useState<Partial<Record<Field, string>>>({});
  const [status, setStatus] = useState<Status>("idle");
  const [result, setResult] = useState<Lookup | null>(null);
  const [message, setMessage] = useState("");
  const [changed, setChanged] = useState(false);
  const [more, setMore] = useState(false);
  const request = useRef<AbortController>(null);
  const output = useRef<HTMLDivElement>(null);
  const fields = visibleFields(form);

  useEffect(() => () => request.current?.abort(), []);
  useEffect(() => {
    if (status !== "done" && status !== "error") return;
    output.current?.querySelector<HTMLElement>("[tabindex='-1']")?.focus();
  }, [status, result]);

  function set(name: Field, value: string) {
    // A road picked earlier belongs to the old name.
    setForm(old => ({ ...old, [name]: value, ...(name === "road_name" && { road_id: "" }) }));
    setErrors(old => ({ ...old, [name]: undefined }));
    setChanged(true);
  }

  async function run(next: Form) {
    const problems = validate(next);
    setForm(next);
    setErrors(problems);
    const first = Object.keys(problems)[0];
    if (first) {
      const field = document.getElementById("zoning-" + first);
      // A folded field cannot take the focus.
      field?.closest("details")?.setAttribute("open", "");
      field?.focus();
      return;
    }
    request.current?.abort();
    const controller = new AbortController();
    request.current = controller;
    setStatus("loading");
    setChanged(false);
    try {
      const answer = await lookup(buildRequest(next), controller.signal);
      if (request.current !== controller) return;
      setResult(answer);
      setStatus("done");
    } catch (error) {
      if (request.current !== controller) return;
      setResult(null);
      setMessage(error instanceof ZoningError ? error.message : t.failed);
      setStatus("error");
    }
  }

  function reset() {
    request.current?.abort();
    request.current = null;
    setForm(emptyForm);
    setErrors({});
    setResult(null);
    setChanged(false);
    setStatus("idle");
  }

  async function reload() {
    setStatus("loading");
    try {
      setOptions(await fetchOptions());
      setStatus("idle");
    } catch (error) {
      setMessage(error instanceof ZoningError ? error.message : strings.unknownError);
      setStatus("error");
    }
  }

  function select(name: Field, label: string, choices: Options["authorities"], help?: string) {
    if (!fields.has(name)) return null;
    const hint = [help, choices.find(choice => choice.value === form[name])?.help].filter(Boolean).join(" ");
    return <div className={styles.field}>
      <label htmlFor={"zoning-" + name}>{label}</label>
      <select id={"zoning-" + name} value={form[name]} onChange={event => set(name, event.target.value)} aria-describedby={hint ? `zoning-${name}-help` : undefined}>
        {choices.map(choice => <option key={choice.value} value={choice.value}>{choice.label}</option>)}
      </select>
      {hint && <p id={`zoning-${name}-help`} className={styles.help}>{hint}</p>}
    </div>;
  }

  function measure(name: Measure, label: string, units: Options["area_units"], help: string) {
    if (!fields.has(name)) return null;
    const unit = unitField(name);
    return <div className={styles.field}>
      <label htmlFor={"zoning-" + name}>{label}</label>
      <div className={styles.measure}>
        <input id={"zoning-" + name} inputMode="decimal" autoComplete="off" maxLength={18} value={form[name]} onChange={event => set(name, event.target.value)} aria-invalid={Boolean(errors[name])} aria-describedby={`zoning-${name}-help`} />
        <select aria-label={`${label} ${t.unit}`} value={form[unit]} onChange={event => set(unit, event.target.value)}>
          {units.map(choice => <option key={choice.value} value={choice.value}>{choice.label}</option>)}
        </select>
      </div>
      <p id={`zoning-${name}-help`} className={errors[name] ? styles.error : styles.help}>{errors[name] ?? help}</p>
    </div>;
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    void run(form);
  }

  return <main id="main-content" tabIndex={-1} className={styles.page}>
    <div className="wrap">
      <header className={styles.intro}>
        <h1>{t.title}</h1>
        <div>
          <p>{t.intro}</p>
          <p className={styles.muted}>{t.limits}</p>
        </div>
      </header>

      {!options ? <section className={styles.unavailable} aria-live="polite">
        <h2>{t.unavailableTitle}</h2>
        <p>{status === "error" ? message : t.unavailable}</p>
        <button type="button" className={styles.primary} onClick={() => void reload()} disabled={status === "loading"}>{status === "loading" ? t.retrying : t.retry}</button>
      </section> : <div className={styles.layout}>
        <form className={styles.form} onSubmit={submit} noValidate>
          <fieldset className={styles.questions}>
            <legend>{t.question}</legend>
            {options.investigations.map(choice => <label key={choice.value}>
              <input type="radio" name="investigation" value={choice.value} checked={form.investigation === choice.value} onChange={() => set("investigation", choice.value)} />
              <span>{choice.label}<small>{choice.help}</small></span>
            </label>)}
          </fieldset>
          {select("authority", t.authority[0], options.authorities, t.authority[1])}
          {select("classification", t.classification[0], options.classifications, t.classification[1])}
          {select("proposed_use", t.proposedUse, options.proposed_uses)}
          {measure("plot_area", t.plotArea[0], options.area_units, t.plotArea[1])}
          {select("special_area", t.specialArea, options.special_areas)}
          {select("old_city_zone", t.zone[0], options.old_city_zones, t.zone[1])}
          {select("residential_category", t.category[0], options.residential_categories, t.category[1])}
          {fields.has("road_name") && <div className={styles.field}>
            <label htmlFor="zoning-road_name">{t.road[0]}</label>
            <input id="zoning-road_name" list="zoning-roads-list" autoComplete="off" maxLength={120} value={form.road_name} onChange={event => set("road_name", event.target.value)} aria-describedby="zoning-road_name-help" />
            <datalist id="zoning-roads-list">{options.roads.map(road => <option key={road.id} value={road.name} />)}</datalist>
            <p id="zoning-road_name-help" className={styles.help}>{t.road[1]}</p>
          </div>}
          {measure("road_width", t.roadWidth, options.width_units, fields.has("old_city_zone") ? t.roadWidthOldCity : form.road_name && fields.has("road_name") ? t.roadWidthIfUnlisted : t.emptyIfUnknown)}
          {optionalFields.some(name => fields.has(name)) && <details className={styles.more} open={more} onToggle={event => setMore(event.currentTarget.open)}>
            <summary>{t.more}</summary>
            <p className={styles.help}>{t.moreHelp}</p>
            {select("rear_boundary", t.rear, options.rear_boundaries)}
            {measure("rear_street_width", t.rearWidth, options.width_units, t.emptyIfUnknown)}
            {measure("side_street_width", t.sideWidth[0], options.width_units, t.sideWidth[1])}
          </details>}
          {fields.has("area_name") && <div className={styles.field}>
            <label htmlFor="zoning-area_name">{t.neighbourhood[0]}</label>
            <input id="zoning-area_name" autoComplete="off" maxLength={80} value={form.area_name} onChange={event => set("area_name", event.target.value)} aria-describedby="zoning-area_name-help" />
            <p id="zoning-area_name-help" className={styles.help}>{t.neighbourhood[1]}</p>
          </div>}
          <div className={styles.actions}>
            <button className={styles.primary} disabled={status === "loading"}>{status === "loading" ? t.submitting : t.submit}</button>
            <button type="button" className={styles.secondary} onClick={reset}>{t.clear}</button>
          </div>
          <p className={styles.help}>{t.privacy}</p>
        </form>

        <div className={styles.output} ref={output} aria-busy={status === "loading"}>
          <p className={styles.hidden} role="status">{status === "loading" ? t.working : status === "done" && result ? t.ready : ""}</p>
          {status === "loading" && <p className={styles.waiting}>{t.working}…</p>}
          {status === "error" && <section className={styles.unavailable} role="alert">
            <h2 tabIndex={-1}>{t.failedTitle}</h2><p>{message}</p>
            <button type="button" className={styles.primary} onClick={() => void run(form)}>{t.retry}</button>
          </section>}
          {status === "done" && result && <>
            {changed && <p className={styles.stale}>{t.stale}</p>}
            <ZoningResult result={result} options={options} chooseRoad={id => void run({ ...form, road_id: id })} />
          </>}
          {status === "idle" && <section className={styles.start} aria-labelledby="zoning-start">
            <h2 id="zoning-start">{t.examples}</h2>
            <ul>{options.examples.map(example => <li key={example.id}><button type="button" onClick={() => void run(formFromRequest(example.request))}>{example.label}</button></li>)}</ul>
            <h3>{t.covered}</h3>
            <p>{options.coverage.summary}</p>
            <h3>{t.notCovered}</h3>
            <p>{t.notCoveredText}</p>
            <p><Link href="/karachi/sources">{t.sourcesLink}</Link></p>
            <p className={styles.muted}>{t.checked(formatDate(options.date_checked))}</p>
          </section>}
        </div>
      </div>}
    </div>
  </main>;
}

import { formatDate, megabytes, unitField, type Lookup, type Measure, type Options, type Road, type Rule } from "@/lib/zoning";
import { strings } from "@/lib/strings";
import styles from "./zoning.module.css";

const t = strings.result;
const tones: Record<Lookup["outcome"], "found" | "ask" | "stop"> = {
  RULE_FOUND: "found", MULTIPLE_RULES_FOUND: "ask", MORE_INFORMATION_REQUIRED: "ask", NO_MATCHING_RULE: "stop",
  SOURCE_GAP: "stop", SOURCE_CONFLICT: "stop", OUTSIDE_JURISDICTION: "stop", OUTSIDE_COVERAGE: "stop",
};

function Source({ item, quote }: { item: Rule | Road; quote?: string }) {
  const source = item.citation;
  return <div className={styles.source}>
    {quote && (quote.startsWith("“") ? <blockquote>{quote}</blockquote> : <p>{quote}</p>)}
    <p><a href={source.page_url} target="_blank" rel="noreferrer">{t.openPage(source.printed_page)}</a> <span className={styles.muted}>{t.pageNote(source.pdf_page, megabytes(source.document_bytes))}</span></p>
    <details>
      <summary>{t.details}</summary>
      <dl className={styles.pairs}>
        <div><dt>{t.source.regulation}</dt><dd>{source.regulation}</dd></div>
        <div><dt>{t.source.document}</dt><dd>{source.instrument}</dd></div>
        <div><dt>{t.source.authority}</dt><dd>{source.authority}</dd></div>
        <div><dt>{t.source.printedPage}</dt><dd>{source.printed_page}</dd></div>
        <div><dt>{t.source.pdfPage}</dt><dd>{source.pdf_page}</dd></div>
        <div><dt>{t.source.copy}</dt><dd>{source.document_version}</dd></div>
        {item.amendment_note && <div><dt>{t.source.amendment}</dt><dd>{item.amendment_note}</dd></div>}
        <div><dt>{t.source.checked}</dt><dd>{formatDate(source.date_checked)}</dd></div>
        <div><dt>{t.source.check}</dt><dd>{t.checks[item.verification_status]}</dd></div>
        <div><dt>{t.source.fingerprint}</dt><dd className={styles.code}>{source.document_sha256}</dd></div>
        {source.listing_url && <div><dt>{t.source.listing}</dt><dd><a href={source.listing_url} target="_blank" rel="noreferrer">{t.source.listingLink}</a></dd></div>}
      </dl>
    </details>
  </div>;
}

function Notes({ title, notes }: { title: string; notes: Rule["conditions"] }) {
  if (!notes.length) return null;
  return <details><summary>{title} ({notes.length})</summary><ul className={styles.notes}>{notes.map((note, index) => <li key={index}>
    <strong className={styles.status} data-status={note.status}>{t.conditionStatus[note.status]}</strong>
    {note.text} <a href={note.page_url} target="_blank" rel="noreferrer">{t.regulationPage(note.regulation, note.printed_page)}</a>
  </li>)}</ul></details>;
}

function RuleCard({ rule }: { rule: Rule }) {
  return <article className={styles.rule} data-role={rule.role}>
    <header>
      <p className={styles.regulation}>{t.regulation(rule.regulation)}</p>
      <h4>{rule.title}</h4>
      <p className={styles.muted}>{t.roles[rule.role]}</p>
    </header>
    {rule.role === "RELATED" && <p>{rule.plain_explanation}</p>}
    {rule.values.length > 0 && <table className={styles.values}>
      <caption className={styles.hidden}>{t.values(rule.title)}</caption>
      <tbody>{rule.values.map(value => <tr key={value.key}><th scope="row">{value.label}</th><td><strong>{value.printed}</strong>{value.note && <span>{value.note}</span>}</td></tr>)}</tbody>
    </table>}
    {rule.not_printed.length > 0 && <p className={styles.blank}>{t.blank(rule.not_printed.join(", "))}</p>}
    {rule.conflicts.map((conflict, index) => <div className={styles.conflict} key={index}>
      <p><strong>{conflict.values.join(" and ")}</strong></p>{rule.role !== "CONFLICTING" && <p>{conflict.explanation}</p>}
    </div>)}
    <Notes title={t.conditions} notes={rule.conditions} />
    <Notes title={t.exceptions} notes={rule.exceptions} />
    <Source item={rule} quote={rule.source_text} />
  </article>;
}

function RoadCard({ road, choose }: { road: Road; choose?: (id: string) => void }) {
  return <article className={styles.rule}>
    <header><p className={styles.regulation}>{t.roadNumber(road.number)}</p><h4>{road.printed_name}</h4></header>
    <p>{road.printed_limits ? t.limits(road.printed_limits) : t.noLimits}</p>
    {road.note && <p>{road.note}</p>}
    {choose && <button type="button" className={styles.secondary} onClick={() => choose(road.id)}>{t.useRoad(road.printed_name)}</button>}
    <Source item={road} />
  </article>;
}

function label(choices: Options["authorities"], value: string | null | undefined) {
  return choices.find(choice => choice.value === value)?.label ?? value ?? "";
}

function entered(result: Lookup, options: Options): [string, string][] {
  const input = result.original_inputs;
  const known = (value: string | null | undefined) => value && value !== "unknown" ? value : undefined;
  const choice = (choices: Options["authorities"], value: string | null | undefined) => known(value) && label(choices, value);
  const measure = (name: Measure) => {
    const unit = unitField(name);
    return input[name] ? `${input[name]} ${label(name === "plot_area" ? options.area_units : options.width_units, input[unit])}` : undefined;
  };
  const rows: Partial<Record<keyof typeof t.entered, string | null>> = {
    investigation: label(options.investigations, input.investigation),
    authority: label(options.authorities, input.authority),
    classification: choice(options.classifications, input.classification),
    proposed_use: choice(options.proposed_uses, input.proposed_use),
    plot_area: measure("plot_area"),
    special_area: choice(options.special_areas, input.special_area),
    old_city_zone: choice(options.old_city_zones, input.old_city_zone),
    residential_category: choice(options.residential_categories, input.residential_category),
    road_name: input.road_name,
    road_width: measure("road_width"),
    rear_boundary: choice(options.rear_boundaries, input.rear_boundary),
    rear_street_width: measure("rear_street_width"),
    side_street_width: measure("side_street_width"),
    area_name: input.area_name,
  };
  return Object.entries(rows).flatMap(([name, value]) => value ? [[t.entered[name as keyof typeof t.entered], value] as [string, string]] : []);
}

export function ZoningResult({ result, options, chooseRoad }: {
  result: Lookup; options: Options; chooseRoad?: (id: string) => void;
}) {
  const optional = result.optional_information;
  const main = result.matching_rules.filter(rule => rule.role !== "RELATED");
  const related = result.matching_rules.filter(rule => rule.role === "RELATED");
  const choosing = result.roads.some(road => road.match === "CANDIDATE");
  return <div className={styles.result}>
    <section aria-labelledby="zoning-answer" className={styles.answer} data-tone={tones[result.outcome]}>
      <p className={styles.outcome}>{t.outcomes[result.outcome]}</p>
      <h2 id="zoning-answer" tabIndex={-1}>{result.headline}</h2>
      {result.explanation.map(line => <p key={line}>{line}</p>)}
      {result.missing_information.length > 0 && <div className={styles.missing}>
        <h3>{t.missing}</h3>
        <ul>{result.missing_information.map(item => <li key={item.field}>{item.question}</li>)}</ul>
      </div>}
      {optional.length > 0 && <>
        <h3>{t.optional}</h3>
        <ul className={styles.notes}>{optional.map(item => <li key={item.field}>{item.question}</li>)}</ul>
      </>}
      <h3>{t.next}</h3>
      <p>{result.next_action}</p>
      <ul className={styles.flags} aria-label={t.flagsLabel}>{result.flags.map(flag => <li key={flag}>{t.flags[flag]}</li>)}</ul>
    </section>

    {result.roads.length > 0 && <section aria-labelledby="zoning-roads">
      <h3 id="zoning-roads">{choosing ? t.candidateRoads : t.listedRoad}</h3>
      {result.roads.map(road => <RoadCard key={road.id} road={road} choose={choosing ? chooseRoad : undefined} />)}
      {choosing && chooseRoad && <button type="button" className={styles.secondary} onClick={() => chooseRoad("none")}>{t.noneOfThese}</button>}
    </section>}

    {main.length > 0 && <section aria-labelledby="zoning-rules">
      <h3 id="zoning-rules">{t.rules}</h3>
      {main.map(rule => <RuleCard key={rule.id} rule={rule} />)}
    </section>}

    {related.length > 0 && <section aria-labelledby="zoning-related">
      <h3 id="zoning-related">{t.related}</h3>
      {related.map(rule => <RuleCard key={rule.id} rule={rule} />)}
    </section>}

    <section aria-labelledby="zoning-entered" className={styles.split}>
      <div>
        <h3 id="zoning-entered">{t.enteredTitle}</h3>
        <dl className={styles.pairs}>{entered(result, options).map(([term, value]) => <div key={term}><dt>{term}</dt><dd>{value}</dd></div>)}</dl>
      </div>
      {result.calculation_steps.length > 0 && <div>
        <h3>{t.matched}</h3>
        <ol className={styles.steps}>{result.calculation_steps.map((step, index) => <li key={index}>{step.description}{step.kind === "CONVERSION" ? " = " : " "}<strong>{step.result}</strong></li>)}</ol>
      </div>}
    </section>

    {(result.source_limitations.length > 0 || result.unresolved_notices.length > 0) && <section aria-labelledby="zoning-open">
      <h3 id="zoning-open">{t.unsettled}</h3>
      <ul className={styles.notes}>{result.source_limitations.map(line => <li key={line}>{line}</li>)}</ul>
      {result.unresolved_notices.map(notice => <article className={styles.notice} key={notice.url}>
        <p className={styles.regulation}>{t.press}{notice.event_date && `, ${formatDate(notice.event_date)}`}</p>
        <h4>{notice.headline}</h4><p>{notice.body}</p>
        <p><a href={notice.url} target="_blank" rel="noreferrer">{t.readIn(notice.publisher)}</a></p>
      </article>)}
    </section>}

    <section aria-labelledby="zoning-confirm">
      <h3 id="zoning-confirm">{t.confirm}</h3>
      {result.confirm_with_authority.length > 0 && <ul className={styles.notes}>{result.confirm_with_authority.map(line => <li key={line}>{line}</li>)}</ul>}
      <ul className={styles.contacts}>{result.contacts.map(contact => <li key={contact.name}>
        <strong>{contact.name}</strong>{contact.contact && <span>{contact.contact}</span>}
        {contact.website && <a href={contact.website} target="_blank" rel="noreferrer">{t.website}</a>}
      </li>)}</ul>
      <p className={styles.muted}>{t.footer(formatDate(result.date_checked), result.dataset_version)}</p>
    </section>
  </div>;
}

import { formatDate, megabytes, type Sources } from "@/lib/zoning";
import { strings } from "@/lib/strings";
import styles from "./zoning.module.css";

const t = strings.sources;
type Search = Sources["searches"][number];

function External({ href, children }: { href: string; children: React.ReactNode }) {
  return <a href={href} target="_blank" rel="noreferrer">{children}</a>;
}

function SearchCard({ item }: { item: Search }) {
  return <article className={styles.rule} data-role="RELATED">
    <header>
      <p className={styles.regulation}>{t.status[item.legal_status as keyof typeof t.status] ?? item.legal_status}</p>
      <h3>{item.title}</h3>
      <p className={styles.muted}>{item.authority}{item.reference && `, ${item.reference}`}. {item.geographic_scope}.</p>
    </header>
    <p>{item.uncertainty}</p>
    {item.url && <p><External href={item.url}>{t.where}</External></p>}
  </article>;
}

export function SourcesView({ data }: { data: Sources | null }) {
  const missing = data?.searches.filter(item => item.outcome === "UNAVAILABLE") ?? [];
  const used = new Set(data?.instruments.flatMap(instrument => instrument.documents.map(document => document.source_url)));
  const others = data?.searches.filter(item => item.outcome !== "UNAVAILABLE" && !(item.url && used.has(item.url))) ?? [];
  return <main id="main-content" tabIndex={-1} className={styles.page}>
    <div className="wrap">
      <header className={styles.intro}>
        <h1>{t.title}</h1>
        <div><p>{t.intro}</p><p className={styles.muted}>{t.limits}</p></div>
      </header>
      {!data ? <section className={styles.unavailable}><h2>{strings.explorer.unavailableTitle}</h2><p>{t.unavailable}</p></section> : <div className={styles.sources}>
        <section>
          <dl className={styles.totals}>{Object.entries(t.totals).map(([name, label]) => <div key={name}><dt>{label}</dt><dd>{data.totals[name as keyof Sources["totals"]]}</dd></div>)}</dl>
          <p className={styles.muted}>{strings.result.footer(formatDate(data.date_checked), data.dataset_version)}</p>
        </section>

        <section aria-labelledby="sources-documents">
          <h2 id="sources-documents">{t.documents}</h2>
          {data.instruments.map(instrument => <div className={styles.instrument} key={instrument.title}>
            <p>{instrument.title}. {instrument.authority}. {instrument.jurisdiction}.</p>
            {instrument.documents.map(document => <article className={styles.rule} key={document.source_id}>
              <header><h3>{document.label}</h3><p className={styles.muted}>{t.rulesFrom(document.rules_in_use)}</p></header>
              <p>{document.status_note}</p>
              <p><External href={document.source_url}>{t.open}</External> <span className={styles.muted}>({t.fileSize(document.page_count, megabytes(document.byte_size))})</span></p>
              <details>
                <summary>{strings.result.details}</summary>
                <dl className={styles.pairs}>
                  <div><dt>{t.published}</dt><dd>{document.published_on ? formatDate(document.published_on) : t.publishedUnknown}</dd></div>
                  {document.reference && <div><dt>{t.reference}</dt><dd>{document.reference}</dd></div>}
                  <div><dt>{t.checked}</dt><dd>{formatDate(document.date_checked)}</dd></div>
                  <div><dt>{t.fingerprint}</dt><dd className={styles.code}>{document.sha256}</dd></div>
                  {document.listing_url && <div><dt>{t.listing}</dt><dd><External href={document.listing_url}>{strings.result.source.listingLink}</External></dd></div>}
                </dl>
              </details>
            </article>)}
          </div>)}
        </section>

        <section aria-labelledby="sources-questions">
          <h2 id="sources-questions">{t.questions}</h2>
          <p>{t.questionsIntro}</p>
          {data.open_questions.map(item => <article className={styles.rule} key={item.id}>
            {item.regulation && <p className={styles.regulation}>{strings.result.regulation(item.regulation)}</p>}
            {item.printed_values.length > 0 && <div className={styles.conflict}><p>{t.printed}: <strong>{item.printed_values.join(" · ")}</strong></p></div>}
            <p>{item.explanation}</p>
            <p className={styles.muted}>{t.nextStep}: {item.next_step}</p>
            {item.page_url && item.printed_page && <p><External href={item.page_url}>{strings.result.openPage(item.printed_page)}</External></p>}
          </article>)}
        </section>

        <section aria-labelledby="sources-missing">
          <h2 id="sources-missing">{t.searches}</h2>
          <p>{t.searchesIntro}</p>
          {missing.map(item => <SearchCard key={item.title} item={item} />)}
          {others.length > 0 && <details><summary>{t.obtained} ({others.length})</summary>{others.map(item => <SearchCard key={item.title} item={item} />)}</details>}
        </section>

        <section aria-labelledby="sources-areas">
          <h2 id="sources-areas">{t.areas}</h2>
          <p>{t.special(data.covered_areas.join(", "))}</p>
          <dl className={styles.areas}>{data.jurisdictions.map(item => <div key={item.name}>
            <dt>{item.name}</dt>
            <dd>{item.covered ? t.covered : t.notCovered}. {item.note}{item.website && <> <External href={item.website}>{strings.result.website}</External></>}</dd>
          </div>)}</dl>
        </section>

        <section aria-labelledby="sources-reading">
          <h2 id="sources-reading">{t.reading}</h2>
          <dl className={styles.areas}>{t.guide.map(([term, text]) => <div key={term}><dt>{term}</dt><dd>{text}</dd></div>)}</dl>
        </section>
      </div>}
    </div>
  </main>;
}

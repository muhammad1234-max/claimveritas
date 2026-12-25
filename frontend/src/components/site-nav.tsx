import Link from "next/link";
import { strings } from "@/lib/strings";
import { BrandMark } from "./brand";

export function SiteNav() {
  return <header className="site-header">
    <div className="site-nav wrap">
      <Link href="/karachi/zoning" className="wordmark"><BrandMark />{strings.brand}</Link>
      <nav aria-label={strings.nav.label}>
        <Link href="/karachi/zoning">{strings.nav.check}</Link>
        <Link href="/karachi/sources">{strings.nav.sources}</Link>
        <a className="source-link" href="https://www.sbca.gos.pk/By_Laws_Ordinance">{strings.nav.official}</a>
      </nav>
    </div>
  </header>;
}

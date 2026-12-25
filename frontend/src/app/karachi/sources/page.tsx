import type { Metadata } from "next";
import { SourcesView } from "@/components/zoning/sources";
import { readBackend } from "@/lib/server-api";
import { strings } from "@/lib/strings";
import type { Sources } from "@/lib/zoning";

export const metadata: Metadata = { title: strings.sources.title, description: strings.sources.description };

export default async function KarachiSourcesPage() {
  const data = await readBackend("karachi/zoning/sources");
  return <SourcesView data={(data as Sources | undefined) ?? null} />;
}

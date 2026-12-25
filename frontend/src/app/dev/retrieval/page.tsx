import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { RetrievalExplorer } from "@/components/retrieval/explorer";
import { explorerEnabled } from "@/lib/dev-retrieval";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Retrieval explorer", robots: { index: false, follow: false } };

export default function RetrievalPage() {
  if (!explorerEnabled()) notFound();
  return <RetrievalExplorer />;
}

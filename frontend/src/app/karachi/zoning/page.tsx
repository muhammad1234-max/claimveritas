import type { Metadata } from "next";
import { ZoningExplorer } from "@/components/zoning/explorer";
import { readBackend } from "@/lib/server-api";
import type { Options } from "@/lib/zoning";

export const metadata: Metadata = {
  title: "Karachi zoning rules",
  description: "Look up the printed zoning and building rules for a Karachi plot, with the page of the official regulations each one comes from.",
};

export default async function KarachiZoningPage() {
  const data = await readBackend("karachi/zoning/options");
  return <ZoningExplorer initialOptions={(data as Options | undefined) ?? null} />;
}

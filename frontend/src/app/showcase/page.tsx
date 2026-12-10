import type { Metadata } from "next";
import snapshot from "./snapshot.json";
import { Showcase } from "./showcase";
import type { ShowcaseData } from "./types";

export const metadata: Metadata = {
  title: "ClaimVeritas | Research showcase",
  description: "Explore authentic executions, source integrity and the measured benchmark.",
};

export default function ShowcasePage() {
  // The deterministic exporter and contract tests validate this public snapshot.
  return <Showcase data={snapshot as unknown as ShowcaseData} />;
}

import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ClaimVeritas | Research workspace",
  description: "Inspect original source quotations and record reviewable claim decisions.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}

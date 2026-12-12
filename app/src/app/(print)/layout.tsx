import type { Metadata } from "next";
import "./print.css";

// Paper outputs (U2 brief, U7 notice). Their own root layout: no site header, no theme script,
// no Tailwind, so the printed page is exactly what the print CSS draws.
export const metadata: Metadata = { title: "NadiNet — print", robots: { index: false } };

export default function PrintLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="bn">
      <body>{children}</body>
    </html>
  );
}

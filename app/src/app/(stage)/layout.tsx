import type { Metadata } from "next";
import "./stage.css";

// The booth screens (/discover). Their own root layout: no site header or footer, a fixed 1280 x 720 stage.
export const metadata: Metadata = { title: "NadiNet — discover", robots: { index: false } };

export default function StageLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}

import fs from "node:fs";
import path from "node:path";

/** app/public/data/discover.json, written by scripts/gen_discover.py from src/claims.py. Server-only. */
export type Pin = { id: string; rank: number; x: number; y: number; x0: number; y0: number; hit: boolean };
export type Day = { date: string; model: number; usual: number };
export type Discover = {
  generated: string;
  git_rev: string;
  monsoon: {
    headline: string; body: string; source: string;
    optical: { url: string; label: string }; radar: { url: string; label: string };
  };
  finding: {
    headline: string; hero: string; back_squares: number; caption: string; split: string;
    legend_stayed: string; legend_back: string; cause: string; f1_run: boolean; source: string;
  };
  replay: {
    date: string; target: string; k: number; model: number; usual: number; headline: string;
    titles: [string, string]; subtitles: [string, string]; counters: [string, string]; ticks: string[];
    counter_model: string; counter_usual: string; counter_blank: string; caption: string;
    maps: { w: number; h: number; banks: string[]; model: Pin[]; usual: Pin[]; km_bar: { px: number; label: string } };
  };
  series: {
    k: number; n: number; rows: Day[]; mean_model: number; mean_usual: number; title: string; replay_label: string;
    caption: string; legend_model: string; legend_usual: string; years: string[];
  };
  evidence: { label: string; path: string; qr_missing: string; qr: { url: string; n: number; rows: string[]; border: number } | null };
};

export function readDiscover(): Discover {
  const p = path.join(process.cwd(), "public", "data", "discover.json");
  return JSON.parse(fs.readFileSync(p, "utf8")) as Discover;
}

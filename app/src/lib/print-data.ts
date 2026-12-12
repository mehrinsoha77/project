import "server-only";
import fs from "node:fs";
import path from "node:path";

// Paper data written by scripts/gen_brief.py and scripts/gen_notice.py. Read at build time only.
const PRINT = path.join(process.cwd(), "public", "data", "print");

export type QR = { url: string; bytes: number; version: number; ok_size: boolean; svg: string } | null;

export type BriefPlace = {
  n: number; id: string; rank: number; tier: "watch" | "warning_eligible"; tier_bn: string;
  place_bn: string; verified: boolean; reason_bn: string; reason_en: string;
};

export type Brief = {
  schema: number; union: string; slug: string; code: string; upazila: string;
  pass_date: string; pass_id: string; asof: string; age_days: number;
  freshness: "fresh" | "stale" | "verystale" | "expired"; valid_to: string; demo: boolean;
  strings_status: string; names_status: string;
  limits: { fresh: number; stale: number; verystale: number };
  text: Record<string, string> & { boxes: string[]; notes: string[]; digits: string } & Record<string, any>;
  places: BriefPlace[]; pages: number[][]; map_svg: string;
  qr: { field: QR; today: QR }; phone_missing: boolean; printed: string; git_rev: string;
};

export type BriefIndex = {
  pass_date: string; pass_id: string; asof: string; freshness: string; demo: boolean; n_listed: number;
  unions: { union: string; slug: string; code: string; upazila: string; n: number }[]; base_url_set: boolean;
};

function read<T>(rel: string): T | null {
  try {
    return JSON.parse(fs.readFileSync(path.join(PRINT, rel), "utf8")) as T;
  } catch {
    return null;
  }
}

export const briefIndex = () => read<BriefIndex>("brief/index.json");
export const readBrief = (slug: string) => (/^[a-z0-9-]+$/.test(slug) ? read<Brief>(`brief/${slug}.json`) : null);

export function bnDigits(s: string | number, digits: string): string {
  return String(s).replace(/[0-9]/g, (c) => digits[Number(c)]);
}

export type Notice = {
  schema: number; warning_id: string; union: string; slug: string; upazila: string; segment: string;
  pass_date: string; approved_at: string; demo: boolean; strings_status: string; names_status: string;
  village_verified: boolean;
  text: { headline: string; actions: string[]; approval: string; listen: string; call: string; report: string;
    caution: string; foot: string; draft: string; qr_missing: string };
  pictograms: string[]; drawing: string; qr: QR; phones_missing: string[]; git_rev: string;
};

export const noticeIndex = () =>
  read<{ union: string; slug: string; warning_id: string; demo: boolean }[]>("notice/index.json") ?? [];
export const readNotice = (slug: string, id: string) =>
  /^[a-z0-9-]+$/.test(slug) && /^[a-z0-9-]+$/.test(id) ? read<Notice>(`notice/${slug}/${id}.json`) : null;

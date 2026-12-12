#!/usr/bin/env node
// Module 8 gate for /discover (DESIGN_SPEC 2.4, 2.5, Part 4). Needs a running build: `cd app && npx next start -p 3123`.
//   NODE_PATH=$(npm root -g) node scripts/check_discover.mjs [--base http://localhost:3123] [--shots docs/wortec/screens]
// Checks: every number on screen equals the one in docs/CLAIMS_LEDGER.md (parsed from the ledger's own text, not from
// discover.json); 56 emptied squares; 9 and 0 filled pins; animation end frames by 2.4 s; keys (next, back, Home, End,
// blank); nothing outside the 1280 x 720 stage and no text boxes overlapping; banned words; offline reload.
import { createRequire } from "module";
import fs from "node:fs";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const BASE = arg("--base", "http://localhost:3123");
const SHOTS = arg("--shots", null);
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");

const fails = [];
const ok = (c, m) => { if (!c) fails.push(m); else console.log("  ok  " + m); };

// ---- the ledger, read as text
const ledger = fs.readFileSync(path.join(ROOT, "docs", "CLAIMS_LEDGER.md"), "utf8");
const row = (start) => ledger.split("\n").find((l) => l.startsWith("| " + start)) || "";
const fRow = row("More than half of apparent 28-day");
const dRow = row("Model ties or beats persistence");
const rRow = row("Replay day");
const num = (s) => Number(s.replace(/,/g, ""));
const F = fRow.match(/\*\*Measured\*\* \| ([\d.]+)% \(([\d,]+) of ([\d,]+)\).*monsoon ([\d.]+)%.*dry season ([\d.]+)%/);
const D = dRow.match(/\*\*Measured\*\* \| tied or beat on (\d+) of (\d+) dates \(lost on (\d{4}-\d{2}-\d{2}), (\d+) vs (\d+)\); mean hits ([\d.]+) vs ([\d.]+) of (\d+)/);
const R = rRow.match(/\*\*Measured\*\* \| (\d+) of (\d+) lost ≥ 40 m by the target pass \((\d{4}-\d{2}-\d{2})\); persistence (\d+) of (\d+)/);
ok(F && D && R, "ledger rows for the 56%, the test days and the replay are Measured and parse");
if (!(F && D && R)) { console.error(fails.join("\n")); process.exit(1); }
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const day = (iso) => { const [y, m, d] = iso.split("-").map(Number); return `${d} ${MON[m - 1]} ${y}`; };
const L = {
  pct: Math.round(Number(F[1])), back: F[2], n: F[3], mon: Math.round(Number(F[4])), dry: Math.round(Number(F[5])),
  tied: D[1], days: D[2], lostDay: day(D[3]), lostM: D[4], lostU: D[5], meanM: D[6], meanU: D[7], k: D[8],
  rM: R[1], rK: R[2], target: day(R[3]), rU: R[4],
};

const BANNED = /\b(safe|world-first|invincible|compliant|LOW|worst)\b/i;

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: SHOTS ? 2 : 1 });
const page = await ctx.newPage();
const errors = [];
page.on("pageerror", (e) => errors.push(String(e)));

async function layout(name) {
  const r = await page.evaluate(() => {
    const st = document.querySelector(".stage").getBoundingClientRect();
    const k = st.width / 1280;
    const boxes = [...document.querySelectorAll(".stage .abs")].map((e) => {
      const b = e.getBoundingClientRect();
      return { tag: e.tagName, text: (e.textContent || "").slice(0, 40), x: (b.left - st.left) / k, y: (b.top - st.top) / k,
        r: (b.right - st.left) / k, b: (b.bottom - st.top) / k, txt: /^(P|H1|A)$/.test(e.tagName) };
    });
    return boxes;
  });
  // every element that shows text, at any depth, and every box whose text spills out of it
  const spill = await page.evaluate(() => {
    const st = document.querySelector(".stage").getBoundingClientRect();
    const k = st.width / 1280;
    const bad = [];
    for (const e of document.querySelectorAll(".stage *")) {
      const own = [...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim());
      const b = e.getBoundingClientRect();
      if (own && b.width && ((b.left - st.left) / k < -0.5 || (b.right - st.left) / k > 1280.5 || (b.top - st.top) / k < -0.5 || (b.bottom - st.top) / k > 720.5))
        bad.push("outside: " + e.textContent.trim().slice(0, 30));
      if (e.classList.contains("abs") && e.style.height) {
        // line boxes, not font extents: lines x line-height for text, and each child's box, must end inside the box
        const lim = b.bottom + 1;
        for (const c of [e, ...e.querySelectorAll("*")]) {
          const cb = c.getBoundingClientRect();
          if (c !== e && cb.height && cb.bottom > lim) bad.push("spills: " + c.textContent.trim().slice(0, 30));
          if (![...c.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
          const lh = parseFloat(getComputedStyle(c).lineHeight);
          const rg = document.createRange();
          rg.selectNodeContents(c);
          const tops = [];
          for (const q of rg.getClientRects()) if (!tops.some((t) => Math.abs(t - q.top) < lh / 2)) tops.push(q.top);
          const pt = parseFloat(getComputedStyle(c).paddingTop) || 0;
          if (cb.top + pt + tops.length * lh * k > lim + 1) bad.push("spills: " + c.textContent.trim().slice(0, 30));
        }
      }
    }
    return bad;
  });
  ok(spill.length === 0, `${name}: no text clipped or spilling` + (spill.length ? ` (${spill.join(" | ")})` : ""));
  const out = r.filter((b) => b.x < -0.5 || b.y < -0.5 || b.r > 1280.5 || b.b > 720.5);
  ok(out.length === 0, `${name}: nothing outside the 1280 x 720 stage` + (out.length ? ` (${out.map((o) => o.text).join(" | ")})` : ""));
  const t = r.filter((b) => b.txt && b.r - b.x > 0 && b.b - b.y > 0);
  const hits = [];
  for (let i = 0; i < t.length; i++) for (let j = i + 1; j < t.length; j++) {
    const a = t[i], c = t[j];
    if (a.x < c.r - 0.5 && c.x < a.r - 0.5 && a.y < c.b - 0.5 && c.y < a.b - 0.5) hits.push(`${a.text} ✕ ${c.text}`);
  }
  ok(hits.length === 0, `${name}: no text boxes overlap` + (hits.length ? ` (${hits.join("; ")})` : ""));
  const words = await page.locator(".stage").innerText();
  ok(!BANNED.test(words), `${name}: no banned word` + (BANNED.test(words) ? ` (${words.match(BANNED)[0]})` : ""));
}
const shot = async (n) => { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `discover_${n}.png`) }); };
const text = (sel) => page.locator(sel).innerText();
const stepIs = async (s, n) => (await page.locator(".stage").getAttribute("data-step")) === String(s) &&
  (await page.locator(".stage").getAttribute("data-screen")) === String(n);

console.log("/discover/1 step 0 (monsoon frame)");
await page.goto(`${BASE}/discover/1`, { waitUntil: "networkidle" });
const imgs = await page.locator("img").evaluateAll((a) => a.map((i) => i.naturalWidth));
ok(imgs.length === 2 && imgs.every((w) => w > 0), "both images load");
ok(/a day apart/.test(await text(".stage")), "says the images are a day apart");
await layout("1.0"); await shot("1_0_monsoon");

console.log("/discover/1 step 1 (56%), animated from a key press");
await page.keyboard.press("ArrowRight");
await page.waitForTimeout(2500);
ok(await stepIs(1, 1), "→ goes to step 1");
ok((await text("[data-testid=hero]")) === `${L.pct}%`, `hero is ${L.pct}% (ledger ${F[1]}%)`);
const cap = await text("[data-testid=finding-caption]");
ok(cap.includes(L.n) && cap.includes(L.back), `caption has ${L.n} and ${L.back}`);
ok((await text("[data-testid=split]")).includes(`${L.mon}%`) && (await text("[data-testid=split]")).includes(`${L.dry}%`), `split is ${L.mon}% / ${L.dry}%`);
ok((await page.locator("rect[data-back='1']").count()) === L.pct, `${L.pct} squares came back`);
const filled = await page.locator("rect[data-back='1']").evaluateAll((rs) => rs.map((r) => getComputedStyle(r).fill));
ok(filled.every((f) => f === "rgb(255, 255, 255)"), "every came-back square has emptied by 2.5 s");
const heroOp = await page.locator("[data-testid=hero]").evaluate((e) => getComputedStyle(e).opacity);
ok(heroOp === "1", "number and caption visible at the end of the sequence");
ok((await text("[data-testid=cause]")).length > 20, "cause line present");
await layout("1.1"); await shot("1_1_finding");

console.log("/discover/2 step 0 → 1 (replay)");
await page.keyboard.press("ArrowRight");
await page.waitForURL(/\/discover\/2/);
await page.waitForLoadState("networkidle");
ok(await stepIs(0, 2), "→ on the last step of screen 1 opens /discover/2");
ok((await page.locator("circle[data-hit='1']").count()) === 0, "no pin filled before the replay");
await layout("2.0"); await shot("2_0_replay_start");
await page.keyboard.press("ArrowRight");
await page.waitForTimeout(2500);
ok((await text("[data-testid=counter-model]")) === `${L.rM}/${L.rK}`, `NadiNet counter ${L.rM}/${L.rK}`);
ok((await text("[data-testid=counter-usual]")) === `${L.rU}/${L.rK}`, `usual-guess counter ${L.rU}/${L.rK}`);
const svgs = page.locator("svg[role=img]");
const hitsA = await svgs.nth(0).locator("circle[data-hit='1']").count();
const hitsB = await svgs.nth(1).locator("circle[data-hit='1']").count();
ok(hitsA === Number(L.rM) && hitsB === Number(L.rU), `filled pins ${hitsA} and ${hitsB}`);
const pinsA = await svgs.nth(0).locator("circle.pin").count();
const pinsB = await svgs.nth(1).locator("circle.pin").count();
const gaps = await page.evaluate(() => [...document.querySelectorAll("svg[role=img]")].slice(0, 2).map((s) => {
  const c = [...s.querySelectorAll("circle.pin")].map((e) => [Number(e.getAttribute("cx")), Number(e.getAttribute("cy"))]);
  let m = Infinity;
  for (let i = 0; i < c.length; i++) for (let j = i + 1; j < c.length; j++) m = Math.min(m, Math.hypot(c[i][0] - c[j][0], c[i][1] - c[j][1]));
  return m;
}));
ok(gaps.every((g) => g >= 14), `no two pins overlap (closest centres ${gaps.map((g) => g.toFixed(1)).join(", ")} px; pins are 14 px)`);
ok(pinsA === Number(L.rK) && pinsB === Number(L.rK), `${L.rK} pins on each map`);
const full = await text(".stage");
ok(full.includes(L.target) && full.includes("12 Jul 2023"), `timeline runs 12 Jul 2023 → ${L.target}`);
ok(!/9 August|9 Aug/.test(full), "no 9 Aug date");
const rc = await text("[data-testid=replay-caption]");
ok(rc.includes(`about ${Math.round(Number(L.meanM))} of ${L.k}`) && (Number(L.meanU) < 1 ? rc.includes("under 1") : true),
  `caption: about ${Math.round(Number(L.meanM))} of ${L.k}, usual under 1`);
await layout("2.1"); await shot("2_1_replay_end");

console.log("/discover/2 step 2 (all test days)");
await page.keyboard.press("ArrowRight");
await page.waitForTimeout(400);
ok(await stepIs(2, 2), "→ goes to step 2");
const dc = await text("[data-testid=days-caption]");
ok(dc.includes(`${L.tied} of ${L.days}`) && dc.includes(`${L.lostDay}, ${L.lostM} vs ${L.lostU}`), `caption: ${L.tied} of ${L.days}; lost ${L.lostDay}, ${L.lostM} vs ${L.lostU}`);
const chart = await text(".stage");
ok(chart.includes(L.meanM) && chart.includes(L.meanU), `means ${L.meanM} and ${L.meanU} shown`);
const dots = await page.locator("[data-testid=days-chart] circle").count();
ok(dots >= 2 * Number(L.days), `${L.days} days plotted for both methods`);
await page.locator("[data-testid=days-chart] rect[tabindex='0']").first().focus();
ok(/NadiNet \d+ of/.test(await text("[data-testid=readout]")), "focus on a day shows its numbers (no hover-only tooltip)");
const qr = await page.locator("[data-testid=evidence-qr]").count();
const noqr = await page.locator("[data-testid=evidence-noqr]").count();
ok(qr + noqr === 1, qr ? "QR to /evidence shown" : "no QR (NADINET_BASE_URL unset): a labelled link to /evidence instead");
ok((await page.locator("a[href='/evidence']").count()) === 1, "link to /evidence");
await layout("2.2"); await shot("2_2_all_days");

console.log("keys");
await page.keyboard.press("ArrowLeft");
await page.waitForTimeout(100);
ok(await stepIs(1, 2) && (await text("[data-testid=counter-model]")) === `${L.rM}/${L.rK}`, "← jumps to the previous step's final frame");
await page.keyboard.press("b");
ok((await page.locator("[data-blank]").count()) === 1, "B blanks the screen");
await page.keyboard.press("ArrowRight");
ok((await page.locator("[data-blank]").count()) === 0 && await stepIs(1, 2), "any key returns, without moving on");
await page.keyboard.press("Home");
await page.waitForURL(/\/discover\/1$/);
await page.waitForLoadState("networkidle");
ok(await stepIs(0, 1), "Home opens /discover/1 step 0");
await page.keyboard.press("End");
await page.waitForURL(/\/discover\/2\?s=2/);
await page.waitForLoadState("networkidle");
ok(await stepIs(2, 2), "End opens /discover/2 step 2");

console.log("offline");
await page.goto(`${BASE}/discover/1`, { waitUntil: "networkidle" });
await page.evaluate(async () => { await navigator.serviceWorker.ready; });
await page.reload({ waitUntil: "networkidle" });
ok(await page.evaluate(() => !!navigator.serviceWorker.controller), "service worker controls /discover");
await ctx.setOffline(true);
for (const [u, s, n] of [["/discover/1", 0, 1], ["/discover/1?s=1", 1, 1], ["/discover/2", 0, 2], ["/discover/2?s=2", 2, 2]]) {
  await page.goto(BASE + u, { waitUntil: "load" });
  await page.waitForTimeout(300);
  ok(await stepIs(s, n), `offline: ${u} renders`);
}
await page.goto(`${BASE}/discover/1`, { waitUntil: "load" });
const offImgs = await page.locator("img").evaluateAll((a) => a.map((i) => i.complete && i.naturalWidth > 0));
ok(offImgs.length === 2 && offImgs.every(Boolean), "offline: both images load from the cache");
await ctx.setOffline(false);

ok(errors.length === 0, "no page errors" + (errors.length ? `: ${errors.join(" | ")}` : ""));
await browser.close();
if (fails.length) {
  console.log("\n/discover gate FAILED:\n- " + fails.join("\n- "));
  process.exit(1);
}
console.log("\n/discover gate PASSED");

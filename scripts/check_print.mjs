// Print-layout gate for the paper outputs (U2 brief, U7 notice), run against a running app:
//
//   cd app && npm run build && npx next start -p 3123 &
//   node scripts/check_print.mjs http://localhost:3123 /print/brief/gohaliabari [more paths…] [--pdf-dir out/]
//
// For each page it prints to A4 in headless Chromium and checks, in print media:
//   1. nothing is cut off: no sheet's content overflows its 210 x 297 mm box, and no element pokes
//      outside the 15 mm margins;
//   2. Bangla type: headline >= 24 pt, every other Bangla text >= 14 pt (Latin IDs/footer may be 9 pt);
//   3. QR codes: the symbol (without its quiet zone) is >= 30 mm wide;
//   4. every SVG/CSS line is >= 2 pt (stroke-width in the map, borders on boxes and rules);
//   5. 100% black: no colour other than #000 / #fff in computed text, border or fill;
//   6. the printed PDF has one page per sheet (no blank trailing page).
// Exit 0 and "PRINT CHECK PASSED" only if every page passes; otherwise the exact failures.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

// Playwright is installed globally in the dev container, not in app/node_modules.
const { chromium } = createRequire(import.meta.url)("playwright");

const args = process.argv.slice(2);
const pdfIdx = args.indexOf("--pdf-dir");
const pdfDir = pdfIdx >= 0 ? args.splice(pdfIdx, 2)[1] : null;
const [base, ...paths] = args;
if (!base || !paths.length) {
  console.error("usage: node scripts/check_print.mjs <base-url> <path> [...] [--pdf-dir dir]");
  process.exit(2);
}

const PX_PER_MM = 96 / 25.4;
const PX_PER_PT = 96 / 72;
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 900, height: 1200 }, deviceScaleFactor: 1 });
const failures = [];

for (const p of paths) {
  const url = base.replace(/\/$/, "") + p;
  const res = await page.goto(url, { waitUntil: "networkidle" });
  if (!res || res.status() !== 200) {
    failures.push(`${p}: HTTP ${res ? res.status() : "no response"}`);
    continue;
  }
  await page.emulateMedia({ media: "print" });
  await page.evaluate(() => document.fonts.ready);
  const r = await page.evaluate(({ PX_PER_MM, PX_PER_PT }) => {
    const out = { fails: [], sheets: 0, bnMinPt: 99, titlePt: 0, qrMm: [], minLinePt: 99 };
    const isBn = (s) => /[ঀ-৿]/.test(s);
    const okColour = (c) => /^rgba?\((0, 0, 0|255, 255, 255)(, 1)?\)$/.test(c) || c === "rgba(0, 0, 0, 0)" || c === "none";
    const sheets = [...document.querySelectorAll(".sheet")].filter((s) => getComputedStyle(s).display !== "none");
    out.sheets = sheets.length;
    sheets.forEach((s, i) => {
      if (s.scrollHeight > s.clientHeight + 1 || s.scrollWidth > s.clientWidth + 1)
        out.fails.push(`sheet ${i + 1}: content overflows the A4 box (${s.scrollHeight} > ${s.clientHeight} px)`);
      const box = s.getBoundingClientRect();
      const m = 15 * PX_PER_MM - 1;
      s.querySelectorAll("*").forEach((el) => {
        const cs = getComputedStyle(el);
        if (cs.display === "none" || el.closest("[hidden]")) return;
        const b = el.getBoundingClientRect();
        if (b.width === 0 && b.height === 0) return;
        if (b.left < box.left + m || b.right > box.right - m || b.top < box.top + m || b.bottom > box.bottom - m)
          if (!(el instanceof SVGElement && el.ownerSVGElement)) // svg children are clipped to the svg
            out.fails.push(`sheet ${i + 1}: <${el.tagName.toLowerCase()} class="${el.className?.baseVal ?? el.className}"> is outside the 15 mm margin`);
        const own = [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => n.textContent).join("").trim();
        if (own && isBn(own) && !(el instanceof SVGElement)) {
          const pt = parseFloat(cs.fontSize) / PX_PER_PT;
          if (el.tagName === "H1") out.titlePt = Math.max(out.titlePt, pt);
          else out.bnMinPt = Math.min(out.bnMinPt, pt);
        }
        for (const prop of ["color", "borderTopColor", "backgroundColor"]) {
          const v = cs[prop];
          if (prop.startsWith("border") && parseFloat(cs.borderTopWidth) === 0) continue;
          if (!okColour(v)) out.fails.push(`sheet ${i + 1}: ${prop} ${v} is not black or white`);
        }
        for (const side of ["Top", "Right", "Bottom", "Left"]) {
          const w = parseFloat(cs[`border${side}Width`]);
          if (w > 0 && cs[`border${side}Style`] !== "none") out.minLinePt = Math.min(out.minLinePt, w / PX_PER_PT);
        }
      });
      s.querySelectorAll("svg").forEach((svg) => {
        const vb = svg.viewBox.baseVal;
        const k = svg.getBoundingClientRect().width / (vb && vb.width ? vb.width : 1); // px per user unit
        if (svg.classList.contains("segno")) {
          const mods = vb.width - 8;                         // 4-module quiet zone each side
          out.qrMm.push((mods * k) / PX_PER_MM);
          return;
        }
        svg.querySelectorAll("text").forEach((e) => {
          const own = e.textContent.trim();
          if (own && /[\u0980-\u09FF]/.test(own)) out.bnMinPt = Math.min(out.bnMinPt, (parseFloat(e.getAttribute("font-size")) * k) / PX_PER_PT);
        });
        svg.querySelectorAll("[stroke-width]").forEach((e) => {
          if (e.tagName === "text") return;                  // white halo behind labels, not a line
          const pt = (parseFloat(e.getAttribute("stroke-width")) * k) / PX_PER_PT;
          out.minLinePt = Math.min(out.minLinePt, pt);
        });
        svg.querySelectorAll("[fill],[stroke]").forEach((e) => {
          for (const a of ["fill", "stroke"]) {
            const v = (e.getAttribute(a) || "").toLowerCase();
            if (v && !["#000", "#fff", "none", "#000000", "#ffffff", "black", "white"].includes(v) && !v.startsWith("url("))
              out.fails.push(`sheet ${i + 1}: svg ${a}=${v} is not black or white`);
          }
        });
      });
    });
    if (out.titlePt && out.titlePt < 24) out.fails.push(`Bangla headline ${out.titlePt.toFixed(1)} pt < 24 pt`);
    if (out.bnMinPt < 14 - 0.01) out.fails.push(`smallest Bangla text ${out.bnMinPt.toFixed(1)} pt < 14 pt`);
    out.qrMm.forEach((mm) => { if (mm < 30 - 0.05) out.fails.push(`QR symbol ${mm.toFixed(1)} mm < 30 mm`); });
    if (out.minLinePt < 2 - 0.01) out.fails.push(`thinnest line ${out.minLinePt.toFixed(2)} pt < 2 pt`);
    return out;
  }, { PX_PER_MM, PX_PER_PT });
  r.fails.forEach((f) => failures.push(`${p}: ${f}`));
  // 6. the printed PDF has exactly one page per sheet (no blank page after the last sheet).
  const pdfBuf = await page.pdf({ format: "A4", printBackground: true, preferCSSPageSize: true });
  const printed = (pdfBuf.toString("latin1").match(/\/Type\s*\/Page(?!s)/g) || []).length;
  if (printed !== r.sheets) failures.push(`${p}: prints ${printed} PDF page(s) for ${r.sheets} sheet(s)`);
  console.log(`${p}: ${r.sheets} sheet(s); title ${r.titlePt.toFixed(1)} pt; smallest Bangla ${r.bnMinPt.toFixed(1)} pt; ` +
    `QR ${r.qrMm.map((x) => x.toFixed(1) + " mm").join(", ") || "none (address not set)"}; thinnest line ${r.minLinePt.toFixed(2)} pt; ` +
    `${r.fails.length} failure(s)`);
  if (pdfDir) {
    fs.mkdirSync(pdfDir, { recursive: true });
    const f = path.join(pdfDir, p.replace(/^\/|\/$/g, "").replace(/\//g, "_") + ".pdf");
    await page.pdf({ path: f, format: "A4", printBackground: true, preferCSSPageSize: true });
    const kb = fs.statSync(f).size / 1024;
    console.log(`  PDF ${f} (${kb.toFixed(0)} KB)`);
  }
}
await browser.close();
if (failures.length) {
  console.log("PRINT CHECK FAILED:\n  " + failures.join("\n  "));
  process.exit(1);
}
console.log("PRINT CHECK PASSED");

// U4 gate for the static /today pages, run against a running app (cd app && npm run build && npx next start -p 3123):
//
//   NODE_PATH=$(npm root -g) node scripts/check_today.mjs http://localhost:3123 [--shots dir]
//
// Checks, in headless Chromium on a 360 x 740 phone viewport with 4x CPU slowdown:
//   1. place 1 on screen <= 3 s on 3G (1.6 Mbps, 562.5 ms RTT) and <= 5 s on slow 3G (500 kbps, 2000 ms RTT);
//   2. first visit <= 36 KB transferred (gzipped), every request counted;
//   3. works offline: after one online visit, the page reloads with no network and shows its rows and the
//      offline banner;
//   4. the share link /today?u=<union>&d=<date> opens that union and date;
//   5. the list comes before the map, and no model numbers (%, probabilities) appear on the page;
//   6. the states render: default, stale, very stale, expired, empty, offline, sheet open, link copied,
//      multi-union, loading/error (bad union).
// Prints "TODAY CHECK PASSED" or the exact failures.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const args = process.argv.slice(2);
const si = args.indexOf("--shots");
const shots = si >= 0 ? args.splice(si, 2)[1] : null;
const base = (args[0] || "http://localhost:3123").replace(/\/$/, "");
const U = "gohaliabari", D = "2023-07-12";
const fails = [];
const ok = (cond, msg) => { if (!cond) fails.push(msg); };
const NET = {
  "3G": { offline: false, downloadThroughput: (1.6 * 1024 * 1024) / 8, uploadThroughput: (750 * 1024) / 8, latency: 562.5 },
  "slow 3G": { offline: false, downloadThroughput: (500 * 1024) / 8, uploadThroughput: (500 * 1024) / 8, latency: 2000 },
};
const LIMIT = { "3G": 3000, "slow 3G": 5000 };
const browser = await chromium.launch();
const phone = { viewport: { width: 360, height: 740 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true };
if (shots) fs.mkdirSync(shots, { recursive: true });
const shot = async (p, name) => { if (shots) await p.screenshot({ path: path.join(shots, `today_${name}.png`), fullPage: false }); };

// 1-2. timing and bytes on a cold, throttled first visit
for (const net of Object.keys(NET)) {
  const ctx = await browser.newContext(phone);
  const p = await ctx.newPage();
  const cdp = await ctx.newCDPSession(p);
  await cdp.send("Network.enable");
  await cdp.send("Network.setCacheDisabled", { cacheDisabled: true });
  await cdp.send("Network.emulateNetworkConditions", NET[net]);
  await cdp.send("Emulation.setCPUThrottlingRate", { rate: 4 });
  let bytes = 0;
  cdp.on("Network.loadingFinished", (e) => { bytes += e.encodedDataLength; });
  const t0 = Date.now();
  await p.goto(`${base}/today/${U}/${D}`, { waitUntil: "commit" });
  await p.locator(".row").first().waitFor({ state: "visible" });
  const ms = Date.now() - t0;
  await p.waitForLoadState("load");
  await p.waitForTimeout(1500);                           // let the deferred script and service worker load
  console.log(`${net}: place 1 on screen after ${ms} ms (limit ${LIMIT[net]}); first visit ${(bytes / 1024).toFixed(1)} KB`);
  ok(ms <= LIMIT[net], `${net}: place 1 took ${ms} ms > ${LIMIT[net]} ms`);
  if (net === "3G") ok(bytes <= 36 * 1024, `first visit ${(bytes / 1024).toFixed(1)} KB > 36 KB`);
  await ctx.close();
}

// 3-6. behaviour, on an unthrottled phone
const ctx = await browser.newContext({ ...phone, permissions: ["clipboard-read", "clipboard-write"] });
const p = await ctx.newPage();
await p.goto(`${base}/today?u=${U}&d=${D}`, { waitUntil: "load" });
ok((await p.locator("#u").inputValue()) === U, "share link: the union select doesn't show the shared union");
ok((await p.content()).includes("১২ জুলাই ২০২৩"), "share link: the page isn't the 12 Jul 2023 pass");
const html = await p.content();
ok(html.indexOf('class="rows"') > -1 && html.indexOf('class="rows"') < html.indexOf('class="map"'), "the list doesn't come before the map");
const visible = await p.locator("main").innerText();
ok(!/%|probab|সম্ভাবনা/i.test(visible), "a model number (% or probability) is on the field page");
ok(!/\bLOW\b/.test(visible), "the word LOW is on the field page");
await shot(p, "1_default");
// sheet
await p.locator(".row").first().click();
await p.locator("#sheet:not([hidden])").waitFor();
ok(/[?&]p=1/.test(p.url()), "opening the sheet didn't push ?p=1");
await shot(p, "2_sheet");
await p.goBack();
ok(await p.locator("#sheet").isHidden(), "back didn't close the sheet");
// success state: copy link (laptop button is hidden on phone; use the send sheet's link button with no share API)
await p.evaluate(() => { delete navigator.share; Object.defineProperty(navigator, "share", { value: undefined }); });
await p.locator("#share").click();
await p.locator("#sdl").click();
await p.waitForTimeout(300);
ok((await p.locator("#ss").innerText()).includes("লিংক কপি হয়েছে"), "copying the link didn't show the success line");
await p.locator("#sdx").click();
await shot(p, "3_link_copied");
// freshness states via ?asof
for (const [asof, cls, name] of [["2023-07-30", "st", "4_stale"], ["2023-08-07", "vs", "5_very_stale"], ["2023-08-12", "ex", "6_expired"]]) {
  await p.goto(`${base}/today/${U}/${D}?asof=${asof}`, { waitUntil: "load" });
  ok(await p.locator("#fb").isVisible(), `${name}: no freshness banner`);
  ok((await p.getAttribute("html", "data-fresh")) === cls, `${name}: state is ${await p.getAttribute("html", "data-fresh")}, expected ${cls}`);
  await shot(p, name);
}
// empty union
await p.goto(`${base}/today/aona/${D}`, { waitUntil: "load" });
ok((await p.locator("main").innerText()).includes("তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ"), "empty state: missing the not-safe line");
await shot(p, "7_empty");
// offline: one online visit (service worker installs and caches), then reload with no network
await p.goto(`${base}/today/${U}/${D}`, { waitUntil: "load" });
await p.evaluate(() => navigator.serviceWorker.ready);
await p.reload({ waitUntil: "load" });
await p.waitForTimeout(500);
await ctx.setOffline(true);
let offlineOk = true;
try {
  await p.reload({ waitUntil: "load" });
  await p.locator(".row").first().waitFor({ state: "visible", timeout: 5000 });
} catch { offlineOk = false; }
ok(offlineOk, "offline: the page didn't reload from the service worker cache");
if (offlineOk) {
  ok(await p.locator("#ob").isVisible(), "offline: no offline banner");
  await shot(p, "8_offline");
}
await ctx.setOffline(false);
// multi-union (laptop) and error
const lap = await browser.newContext({ viewport: { width: 1280, height: 800 } });
const l = await lap.newPage();
await l.goto(`${base}/today?u=${U},katuli&d=${D}`, { waitUntil: "load" });
await l.locator("#m h2").nth(1).waitFor({ timeout: 5000 }).catch(() => {});
ok((await l.locator("#m h2").count()) === 2, "multi-union view didn't show 2 unions");
if (shots) await l.screenshot({ path: path.join(shots, "today_9_multi_laptop.png") });
await l.goto(`${base}/today?u=${U},no-such-union&d=${D}`, { waitUntil: "load" });
await l.locator("[role=alert]").waitFor({ timeout: 5000 }).catch(() => {});
ok(await l.locator("[role=alert]").isVisible(), "multi-union view: a bad union didn't show the error state");
if (shots) await l.screenshot({ path: path.join(shots, "today_10_error.png") });
await l.goto(`${base}/today/${U}/${D}`, { waitUntil: "load" });
if (shots) await l.screenshot({ path: path.join(shots, "today_11_laptop.png") });
await browser.close();
if (fails.length) {
  console.log("TODAY CHECK FAILED:\n  " + fails.join("\n  "));
  process.exit(1);
}
console.log("TODAY CHECK PASSED");

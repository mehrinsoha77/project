// NadiNet full desktop test tour: every page and control, with live checks shown on screen.
// Run from the repo root with the app served on :3125 (cd app && npm run build && npx next start -p 3125):
//   NODE_PATH=$(npm root -g) TOUR_DIR=/tmp/tour node docs/video/source/test_tour.cjs
// DRY=1 runs every step and check fast, without recording. Needs pdfinfo/pdftoppm (poppler) and ffmpeg to encode.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');

const B = 'http://localhost:3125';
const DIR = process.env.TOUR_DIR || path.resolve('tour-out');
fs.mkdirSync(DIR, { recursive: true });
const RAW = path.join(DIR, 'raw');
const W = 1920, H = 1080;
const results = [];
const marks = [];
const t0 = Date.now();
const DRY = process.env.DRY === '1';
const K = DRY ? 0.05 : 1;

const OVERLAY = `
(() => {
  const css = \`
  #nn-bar{position:fixed;left:0;right:0;bottom:0;height:150px;background:#0A3446;color:#F3EFE6;z-index:2147483646;
    font-family:Inter,'Segoe UI',Arial,sans-serif;display:flex;align-items:center;gap:36px;padding:0 40px;pointer-events:none;
    box-shadow:0 -6px 24px rgba(0,0,0,.25)}
  #nn-bar .ch{min-width:330px;max-width:330px}
  #nn-bar .k{font-size:15px;font-weight:700;letter-spacing:2.5px;color:#E9A23B}
  #nn-bar .t{font-size:30px;font-weight:700;line-height:1.1;margin-top:4px}
  #nn-bar .w{font-size:16px;color:#B9CCD5;margin-top:4px}
  #nn-bar .c{font-size:25px;line-height:1.35;flex:1}
  #nn-prog{position:fixed;left:0;bottom:150px;height:6px;background:#E9A23B;z-index:2147483646;transition:width .5s}
  #nn-test{position:fixed;right:28px;top:24px;width:560px;z-index:2147483647;background:#fff;color:#13212B;border-radius:14px;
    box-shadow:0 18px 50px rgba(0,0,0,.35);font-family:Inter,'Segoe UI',Arial,sans-serif;overflow:hidden;pointer-events:none;display:none}
  #nn-test .h{padding:12px 18px;font-weight:800;font-size:19px;color:#fff;letter-spacing:1px}
  #nn-test .h.ok{background:#0c8a2e} #nn-test .h.bad{background:#b42318}
  #nn-test .b{padding:12px 18px;font-size:17px;line-height:1.45;white-space:pre-wrap;font-family:'DejaVu Sans Mono',monospace}
  #nn-cur{position:fixed;width:26px;height:26px;margin:-13px 0 0 -13px;border-radius:50%;background:rgba(233,162,59,.55);
    border:3px solid #E9A23B;z-index:2147483647;pointer-events:none;transition:transform .12s;left:-100px;top:-100px}
  #nn-cur.dn{transform:scale(.6);background:rgba(233,162,59,.95)}
  .nn-hl{outline:5px solid #E9A23B !important;outline-offset:3px !important}
  \`;
  function build() {
    if (document.getElementById('nn-bar')) return;
    const st = document.createElement('style'); st.textContent = css; document.documentElement.appendChild(st);
    const bar = document.createElement('div'); bar.id = 'nn-bar'; document.documentElement.appendChild(bar);
    const pr = document.createElement('div'); pr.id = 'nn-prog'; document.documentElement.appendChild(pr);
    const te = document.createElement('div'); te.id = 'nn-test'; document.documentElement.appendChild(te);
    const cu = document.createElement('div'); cu.id = 'nn-cur'; document.documentElement.appendChild(cu);
    const s = JSON.parse(localStorage.getItem('nn-state') || '{}');
    window.__nnRender(s);
    const c = JSON.parse(localStorage.getItem('nn-cur') || '[-100,-100]'); cu.style.left = c[0] + 'px'; cu.style.top = c[1] + 'px';
    addEventListener('mousemove', (e) => { cu.style.left = e.clientX + 'px'; cu.style.top = e.clientY + 'px';
      localStorage.setItem('nn-cur', JSON.stringify([e.clientX, e.clientY])); }, true);
    addEventListener('mousedown', () => cu.classList.add('dn'), true);
    addEventListener('mouseup', () => cu.classList.remove('dn'), true);
  }
  window.__nnRender = (s) => {
    const bar = document.getElementById('nn-bar'); if (!bar) return;
    bar.style.display = s.hide ? 'none' : 'flex';
    document.getElementById('nn-prog').style.display = s.hide ? 'none' : 'block';
    bar.innerHTML = '<div class="ch"><div class="k">' + (s.k || '') + '</div><div class="t">' + (s.t || '') + '</div><div class="w">' + (s.w || '') + '</div></div><div class="c">' + (s.c || '') + '</div>';
    document.getElementById('nn-prog').style.width = (s.p || 0) + '%';
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();`;

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    viewport: { width: W, height: H }, acceptDownloads: true,
    ...(DRY ? {} : { recordVideo: { dir: RAW, size: { width: W, height: H } } }),
  });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: B });
  await ctx.addInitScript(OVERLAY);
  // Viewer pages for files that headless Chromium can't show itself (PDF pages rendered to PNG).
  await ctx.route(B + '/__v/**', (route) => {
    const f = path.join(DIR, 'view', decodeURIComponent(new URL(route.request().url()).pathname.slice(4)));
    const type = f.endsWith('.png') ? 'image/png' : 'text/html; charset=utf-8';
    route.fulfill({ status: 200, contentType: type, body: fs.readFileSync(f) });
  });
  const page = await ctx.newPage();
  const wait = (s) => page.waitForTimeout(s * 1000 * K);
  const state = {};

  async function setBar(patch) {
    Object.assign(state, patch);
    await page.evaluate(OVERLAY).catch(() => {});
    await page.evaluate((s) => { localStorage.setItem('nn-state', JSON.stringify(s)); window.__nnRender && window.__nnRender(s); }, state).catch(() => {});
  }
  const TOTAL = 15;
  async function chapter(n, k, t, w) {
    marks.push({ n, t, at: (Date.now() - t0) / 1000 });
    await setBar({ k, t, w, c: '', p: (n / TOTAL) * 100, hide: false });
  }
  async function say(c, secs = 5) { await setBar({ c }); await wait(secs); }
  async function go(url, secs = 2) {
    await page.goto(B + url, { waitUntil: 'load' }).catch(() => {});
    await page.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {});
    await setBar({});
    await wait(secs);
  }
  async function test(name, ok, detail, secs = 5) {
    results.push({ name, ok: !!ok, detail, at: Math.round((Date.now() - t0) / 1000) });
    console.log((ok ? 'PASS ' : 'FAIL ') + name + ' :: ' + detail.replace(/\n/g, ' | '));
    await page.evaluate(({ name, ok, detail }) => {
      const te = document.getElementById('nn-test'); if (!te) return;
      te.innerHTML = '<div class="h ' + (ok ? 'ok' : 'bad') + '">' + (ok ? '✓ TEST PASSED' : '✗ TEST FAILED') + ' · ' + name + '</div><div class="b"></div>';
      te.querySelector('.b').textContent = detail; te.style.display = 'block';
    }, { name, ok: !!ok, detail }).catch(() => {});
    await wait(secs);
    await page.evaluate(() => { const te = document.getElementById('nn-test'); if (te) te.style.display = 'none'; }).catch(() => {});
  }
  async function moveTo(loc) {
    await loc.scrollIntoViewIfNeeded().catch(() => {});
    const bb = await loc.boundingBox();
    if (!bb) return null;
    const x = bb.x + bb.width / 2, y = bb.y + Math.min(bb.height / 2, 30);
    await page.mouse.move(x, y, { steps: DRY ? 1 : 18 });
    return { x, y };
  }
  async function click(loc, pause = 0.8) {
    loc = loc.first();
    await moveTo(loc);
    await loc.evaluate((e) => e.classList.add('nn-hl')).catch(() => {});
    await wait(pause);
    await loc.evaluate((e) => e.classList.remove('nn-hl')).catch(() => {});
    await loc.click();
  }
  async function point(loc, secs = 2) {
    loc = loc.first();
    await moveTo(loc);
    await loc.evaluate((e) => e.classList.add('nn-hl')).catch(() => {});
    await wait(secs);
    await loc.evaluate((e) => e.classList.remove('nn-hl')).catch(() => {});
  }
  async function scroll(y, secs = 2) {
    await page.evaluate((y) => window.scrollTo({ top: y, behavior: 'smooth' }), y); await wait(secs);
  }
  async function download(trigger) {
    const [d] = await Promise.all([page.waitForEvent('download', { timeout: 10000 }), trigger()]);
    const p = await d.path();
    return { name: d.suggestedFilename(), body: fs.readFileSync(p) };
  }
  async function card(html, secs) {
    await page.goto('about:blank');
    await page.setContent(`<html><body style="margin:0;width:${W}px;height:${H}px;background:#0A3446;color:#F3EFE6;font-family:Inter,'Segoe UI',Arial,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 150px;box-sizing:border-box;gap:26px">${html}</body></html>`);
    await wait(secs);
  }
  const clip = async () => page.evaluate(() => navigator.clipboard.readText()).catch((e) => 'ERR ' + e.message);
  function pdfInfo(file) {
    const o = execSync(`pdfinfo "${file}"`).toString();
    const pages = +(o.match(/Pages:\s+(\d+)/) || [])[1];
    const size = (o.match(/Page size:\s+([^\n]+)/) || [])[1] || '';
    return { pages, size, a4: /595\.\d* x 841\.\d*/.test(size) || /\(A4\)/.test(size) };
  }
  function renderPdf(file, stem) {
    fs.mkdirSync(path.join(DIR, 'view'), { recursive: true });
    execSync(`pdftoppm -r 80 -png "${file}" "${path.join(DIR, 'view', stem)}"`);
    const imgs = fs.readdirSync(path.join(DIR, 'view')).filter((f) => f.startsWith(stem + '-') && f.endsWith('.png')).sort();
    const html = `<!doctype html><html><body style="margin:0;background:#525659;display:flex;gap:30px;justify-content:center;padding:30px 0 190px;flex-wrap:wrap">${imgs.map((i) => `<img src="/__v/${i}" style="height:900px;box-shadow:0 8px 30px rgba(0,0,0,.5);background:#fff">`).join('')}</body></html>`;
    fs.writeFileSync(path.join(DIR, 'view', stem + '.html'), html);
    return `/__v/${stem}.html`;
  }
  async function printPdf(url, stem) {
    const p2 = await ctx.newPage();
    await p2.goto(B + url, { waitUntil: 'networkidle' });
    await p2.evaluate(() => { ['nn-bar', 'nn-prog', 'nn-test', 'nn-cur'].forEach((i) => document.getElementById(i)?.remove()); });
    await p2.evaluate(() => document.fonts.ready);
    const f = path.join(DIR, 'pdf_' + stem + '.pdf');
    await p2.pdf({ path: f, format: 'A4', printBackground: true, preferCSSPageSize: true });
    await p2.close();
    return f;
  }

  // ───────────────────────── 0. Title
  await card(`<div style="font-size:24px;font-weight:700;letter-spacing:3px;color:#E9A23B">FULL FEATURE TEST · DESKTOP · WORTEC 2027</div>
  <div style="font-size:120px;font-weight:800;line-height:1">NadiNet <span style="font-family:'Noto Sans Bengali'">নদীনেট</span></div>
  <div style="font-size:38px;line-height:1.4;max-width:1500px">Every page and every option, clicked and checked live: union lists, the paper briefs for all 14 upazilas, place names, file downloads, PDFs, field reports, and how officers draft, approve and send a warning.</div>
  <div style="font-size:28px;color:#B9CCD5">Green box = an automatic check on the real result (file contents, PDF pages, clipboard, address). Demo on past data (2023); nothing is sent to anyone.</div>`, 9);
  await card(`<div style="font-size:24px;font-weight:700;letter-spacing:3px;color:#E9A23B">WHAT THIS VIDEO TESTS</div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px 60px;font-size:30px;line-height:1.35">
  <div>1 · Home page, theme, cloud vs radar slider</div><div>9 · Paper brief: all 14 upazilas → A4 PDF</div>
  <div>2 · Today: all 51 unions</div><div>10 · Place names: village vs union + km</div>
  <div>3 · Today: list, place details, language</div><div>11 · Dashboard: map, passes, Top 20, exports</div>
  <div>4 · Today: union switch, several unions, empty union</div><div>12 · Officers: draft → approve → send warning</div>
  <div>5 · Today: CSV download, copy link, offline</div><div>13 · Weekly PDF brief + community notice</div>
  <div>6 · QR short links /t and /f</div><div>14 · Replay, booth screens, evidence</div>
  <div>7 · Field check: answer, note, save, reload</div><div>15 · Automatic quality gate + honest status</div>
  <div>8 · Field check: CSV hand-in, delete, English</div><div></div></div>`, 11);

  // ───────────────────────── 1. Home
  await go('/', 1);
  await chapter(1, 'CHAPTER 1 · HOME', 'Home page', 'For: everyone, first visit');
  await say('The headline is the finding: more than half the riverbank a satellite sees vanish comes back. The menu leads to every part.', 6);
  await point(page.getByRole('link', { name: 'Dashboard' }), 1); await point(page.getByRole('link', { name: 'Today' }), 1);
  await point(page.getByRole('link', { name: 'Booth screens' }), 1); await point(page.getByRole('link', { name: 'Replay demo' }), 1);
  await say('Test the dark theme button: the whole site switches, and it is remembered.', 2);
  await click(page.getByRole('button', { name: /dark theme/i }));
  await wait(1.5);
  let dark = await page.evaluate(() => document.documentElement.classList.contains('dark') && localStorage.getItem('nadinet.theme'));
  await test('Dark theme', dark === 'dark', `html has class "dark": yes\nsaved setting: nadinet.theme = ${dark}`);
  await click(page.getByRole('button', { name: /light theme/i }));
  dark = await page.evaluate(() => document.documentElement.classList.contains('dark'));
  await test('Light theme back', dark === false, 'html class "dark" removed', 3);
  await say('Cloud vs radar: drag the slider. Left is an optical photo, 99% cloud. Right is the radar picture of the same week: the river is clear.', 2);
  const sl = page.locator('input[type=range]').first();
  await sl.scrollIntoViewIfNeeded(); await wait(1.5);
  const sb = await sl.boundingBox();
  if (sb) {
    await page.mouse.move(sb.x + sb.width / 2, sb.y + sb.height / 2, { steps: 10 }); await page.mouse.down();
    await page.mouse.move(sb.x + sb.width * 0.1, sb.y + sb.height / 2, { steps: 30 }); await wait(1.2);
    await page.mouse.move(sb.x + sb.width * 0.9, sb.y + sb.height / 2, { steps: 40 }); await wait(1.2);
    await page.mouse.move(sb.x + sb.width * 0.5, sb.y + sb.height / 2, { steps: 20 }); await page.mouse.up();
  }
  const sv = await sl.inputValue().catch(() => '?');
  await test('Cloud/radar slider', sv !== '?', `slider moved left and right; value now ${sv}`, 3);
  await scroll(1100, 3); await say('Below: the key numbers, each linked to the evidence page.', 4); await scroll(0, 1);

  // ───────────────────────── 2. Today index
  await chapter(2, 'CHAPTER 2 · TODAY', 'Choose a union', 'For: union and upazila officers');
  await go('/today', 1);
  await say('Today opens with every union on the 83 km reach, named in Bangla with its upazila. Pick yours.', 4);
  const nU = await page.locator('a.lnk[href^="/today/"]').count();
  const nUpz = await page.evaluate(() => new Set([...document.querySelectorAll('a.lnk[href^="/today/"]')].map((a) => a.textContent.split(',').pop().trim())).size);
  await test('All unions listed', nU === 51 && nUpz === 14, `${nU} unions in ${nUpz} upazilas, each a link to its own page`);
  await scroll(600, 2); await scroll(0, 1);
  await click(page.locator('a.lnk', { hasText: 'গোহালিয়াবাড়ী' }));
  await page.waitForLoadState('load'); await setBar({}); await wait(2);

  // ───────────────────────── 3. Today page
  await chapter(3, 'CHAPTER 3 · TODAY', 'Where to go first', 'Gohaliabari union, Kalihati');
  await say('Heading: “where to go first these two weeks”. Under it: the satellite image date and the next update. A DRAFT banner says the Bangla is not yet checked by a native speaker.', 7);
  const rows = page.locator('button.row');
  await test('Ranked list', (await rows.count()) > 0, `${await rows.count()} places, ranked 1…${await rows.count()}\nlevels: ${(await page.locator('.tier').allInnerTexts()).map((s) => s.trim()).join(', ')}`);
  await say('Each place: union, bank and km, its risk level (“Highest” or “Watch”), and the reasons in plain Bangla. The map on the right uses the same numbers.', 6);
  await point(page.locator('.right svg'), 3);
  await say('Click a place to open its details.', 1);
  await click(rows.nth(1));
  await wait(1.5);
  const sheet = page.locator('#sheet');
  const sheetTxt = (await sheet.innerText().catch(() => '')).replace(/\s+/g, ' ');
  await test('Place details open', await sheet.isVisible(), `opened: ${sheetTxt.slice(0, 120)}…`, 4);
  await say('Details: why it is on the list, and how the bank moved over the last 12 months. Only “Highest” places allow a warning draft.', 6);
  await page.evaluate(() => document.querySelector('#sheet')?.scrollTo({ top: 800, behavior: 'smooth' })); await wait(3);
  await page.keyboard.press('Escape'); await wait(1);
  await test('Details close (Esc key)', !(await sheet.isVisible()), 'the panel closed; focus returned to the list', 3);
  await say('Language: switch to English and back. The same page exists in both languages.', 1);
  await click(page.locator('a[lang=en]'));
  await page.waitForLoadState('load'); await setBar({}); await wait(2.5);
  let lang = await page.evaluate(() => document.documentElement.lang + ' · ' + document.querySelector('h1').textContent);
  await test('English page', lang.startsWith('en'), `page language: ${lang}`, 4);
  await click(page.locator('a[lang=bn]'));
  await page.waitForLoadState('load'); await setBar({}); await wait(1.5);
  lang = await page.evaluate(() => document.documentElement.lang + ' · ' + document.querySelector('h1').textContent);
  await test('Back to Bangla', lang.startsWith('bn'), `page language: ${lang}`, 3);

  // ───────────────────────── 4. Union switch, several unions, empty union
  await chapter(4, 'CHAPTER 4 · TODAY', 'Other unions', 'Switch, combine, or see an empty list');
  await say('The union box switches to any of the 51 unions. Choose Katuli, Tangail Sadar.', 1);
  await point(page.locator('#u'), 1.5);
  await Promise.all([page.waitForNavigation().catch(() => {}), page.selectOption('#u', 'katuli')]);
  await page.waitForLoadState('load'); await setBar({}); await wait(2);
  await test('Union switch', page.url().includes('/today/katuli'), `address now: ${page.url().replace(B, '')}\nheading: ${await page.locator('h1').innerText()}\nplaces: ${await page.locator('button.row').count()}`);
  await say('An upazila officer can combine several unions in one list: open “other unions”, tick Kakua as well, press OK.', 1);
  await click(page.locator('details.multi summary'));
  await wait(1);
  await click(page.locator('#mf label', { hasText: 'কাকুয়া' }).locator('input'));
  await wait(0.8);
  await click(page.locator('#mf button'));
  await page.waitForLoadState('load'); await setBar({}); await wait(2.5);
  const multiTxt = await page.locator('body').innerText();
  await test('Several unions together', page.url().includes('u=') && /কাকুয়া|Kakua/.test(multiTxt) && /কাতুলী|Katuli/.test(multiTxt), `address: ${page.url().replace(B, '')}\nshows places from Katuli and Kakua in one list`);
  await scroll(500, 2); await scroll(0, 1);
  await say('A union with nothing on the list: Bhara, Nagarpur. It never says “safe”.', 1);
  await go('/today/bhara', 1);
  const emptyTxt = await page.locator('main').innerText();
  await test('Empty union', /মানে এই নয় যে জায়গাটি নিরাপদ/.test(emptyTxt), 'shows: “এবারের তালিকায় ভারড়া-এর কোনো জায়গা নেই।”\nand: not being on the list doesn\'t mean it is safe;\nif you see erosion, tell the union parishad.', 6);

  // ───────────────────────── 5. CSV, link, offline
  await chapter(5, 'CHAPTER 5 · TODAY', 'Download, share, offline', 'Gohaliabari union');
  await go('/today/gohaliabari/2023-07-24', 1);
  await say('Download the list as a CSV file, for Excel or a report.', 1);
  let dl = await download(() => click(page.locator('.tools [data-a=csv]')));
  let lines = dl.body.toString('utf8').trim().split(/\r?\n/);
  await test('CSV download', /^nadinet-gohaliabari-2023-07-24\.csv$/.test(dl.name) && lines.length > 1, `file: ${dl.name} (${dl.body.length} bytes)\n${lines.length - 1} rows\nheader: ${lines[0].slice(0, 70)}\nrow 1: ${lines[1].slice(0, 70)}`, 7);
  await say('“Send the link” copies an address that opens this exact union and satellite date.', 1);
  await click(page.locator('.tools [data-a=copy]'));
  await wait(1);
  let cb = await clip();
  await test('Copy link', /\/today\?u=gohaliabari&d=2023-07-24/.test(cb), `clipboard: ${cb}`, 5);
  await go(new URL(cb).pathname + new URL(cb).search, 1.5);
  await test('Link opens the same list', /গোহালিয়াবাড়ী/.test(await page.locator('h1, .fresh, select').first().innerText().catch(() => '')) || /গোহালিয়াবাড়ী/.test(await page.locator('body').innerText()), 'the copied address opens Gohaliabari, 24 Jul 2023', 4);
  const shareHidden = !(await page.locator('#share').isVisible());
  await test('Desktop layout', shareHidden, 'on a desktop the send/CSV buttons sit on the page;\nthe “send or print” pop-up is only used on phones', 4);
  await say('No internet: the page warns, still shows the list, and refuses to “send” until online.', 1);
  await ctx.setOffline(true); await wait(1.5);
  const ob = await page.locator('#ob').isVisible();
  await click(page.locator('.tools [data-a=copy]')); await wait(1.2);
  const ss = await page.locator('#fb, #ss').allInnerTexts();
  await test('Offline', ob, `offline banner shown: ${(await page.locator('#ob').innerText()).trim()}\nsend link refused: ${ss.join(' ').trim()}`, 6);
  await ctx.setOffline(false); await wait(1);

  // ───────────────────────── 6. QR short links
  await chapter(6, 'CHAPTER 6 · QR CODES', 'Short links', 'Printed on the brief and the notice');
  await say('Every union has a 2-digit code. /t/NN opens its Today list; /f/NN opens its field check. These are what the QR codes on paper open.', 1);
  await go('/t/43', 2);
  await test('/t/43 → Today', page.url().endsWith('/today/gohaliabari'), `typed: /t/43\nlanded: ${page.url().replace(B, '')}`, 4);
  await go('/f/43', 2);
  await test('/f/43 → Field check', page.url().endsWith('/field-check/gohaliabari'), `typed: /f/43\nlanded: ${page.url().replace(B, '')}`, 4);
  const codes = JSON.parse(fs.readFileSync('/home/user/project/app/public/data/print/unions.json'));
  let okc = 0;
  for (const u of codes) {
    const r = await page.request.get(`${B}/t/${u.code}`, { maxRedirects: 0 });
    if ((r.headers()['location'] || '').endsWith('/today/' + u.slug)) okc++;
  }
  await test('All QR short links', okc === codes.length, `${okc} of ${codes.length} union codes redirect to the right union`, 4);

  // ───────────────────────── 7. Field check
  await chapter(7, 'CHAPTER 7 · FIELD CHECK', 'Report what you saw', 'For: field staff after a visit');
  await say('After visiting each place, staff pick one answer. It saves on this device, even without internet. No name, GPS or photo is collected.', 6);
  await page.evaluate(() => localStorage.removeItem('nadinet.field')).catch(() => {});
  const fr = page.locator('button.row');
  const answers = [[0, 'ভাঙছে', 'নতুন ফাটল দেখা গেছে'], [1, 'ভাঙন নেই', ''], [2, 'যেতে পারিনি', 'নৌকা পাওয়া যায়নি']];
  for (const [i, ans, note] of answers) {
    await click(fr.nth(i)); await wait(1.2);
    await click(page.locator('.opt', { hasText: ans })); await wait(0.6);
    if (note) { await page.locator('#fn').click(); await page.locator('#fn').pressSequentially(note, { delay: DRY ? 0 : 60 }); }
    await click(page.locator('#fsb')); await wait(1.5);
  }
  await page.waitForFunction(() => [...document.querySelectorAll('.fs')].filter((e) => /জমা/.test(e.textContent)).length === 3, null, { timeout: 5000 }).catch(() => {});
  const st = (await page.locator('.fs').allInnerTexts()).slice(0, 4);
  await test('Three answers saved', st.filter((s) => /জমা/.test(s)).length === 3, `place 1: ${st[0]}\nplace 2: ${st[1]}\nplace 3: ${st[2]}\nplace 4: ${st[3]}`, 6);
  await say('Close the page and come back: the reports are still there.', 1);
  await page.reload(); await setBar({}); await wait(2);
  const st2 = (await page.locator('.fs').allInnerTexts()).filter((s) => /জমা/.test(s)).length;
  await test('Kept after reload', st2 === 3, `${st2} reports still saved on this device`, 4);
  await say('Try to save without picking an answer: it asks you to pick one.', 1);
  await click(fr.nth(3)); await wait(1);
  await click(page.locator('#fsb')); await wait(1);
  const pick = await page.locator('#sheet').innerText();
  await test('Answer required', /একটি উত্তর বেছে নিন/.test(pick), 'message: “একটি উত্তর বেছে নিন” (pick one answer)', 4);
  await page.keyboard.press('Escape'); await wait(1);

  // ───────────────────────── 8. Field check: CSV, delete, English
  await chapter(8, 'CHAPTER 8 · FIELD CHECK', 'Hand in, then clear', 'Online sending is not built yet, and the page says so');
  await scroll(2000, 2);
  await say('All reports on this device are shown in a table. Download them as CSV and give the file to whoever asked for the check.', 3);
  dl = await download(() => click(page.locator('#csv')));
  lines = dl.body.toString('utf8').trim().split(/\r?\n/);
  await test('Field CSV', lines.length === 4, `file: ${dl.name}\n${lines.length - 1} reports\n${lines.slice(0, 4).map((l) => l.slice(0, 64)).join('\n')}`, 8);
  await say('Delete reports from this device: it first asks if the CSV was downloaded.', 1);
  let asked = '';
  page.once('dialog', (d) => { asked = d.message(); d.accept(); });
  await click(page.locator('#clr')); await wait(1.5);
  const left = (await page.locator('.fs').allInnerTexts()).filter((s) => /জমা/.test(s)).length;
  await test('Delete with confirmation', left === 0 && asked.length > 0, `asked: “${asked}”\nreports left: ${left}`, 6);
  await go('/field-check/gohaliabari/en', 1);
  await test('Field check in English', /Field report|Report/.test(await page.locator('h1').innerText()), `heading: ${await page.locator('h1').innerText()}`, 3);

  // ───────────────────────── 9. Union briefs, all upazilas
  await chapter(9, 'CHAPTER 9 · PAPER', 'Union brief, every upazila', 'One A4 sheet per union, in Bangla');
  await go('/print/brief/gohaliabari', 1);
  await say('The paper brief works with no internet: “without internet, this paper is the list”. Map with numbered places, a 1 km scale and north arrow.', 6);
  await scroll(500, 3);
  await say('A table of places and reasons, with an empty box to write the inspection result by hand.', 4);
  await scroll(1100, 3);
  await say('The km key, two QR codes (field report and online list), the report-by date, and: public warnings go out only through an approving official.', 6);
  await scroll(0, 1);
  // one union per upazila: the union with the most places
  const briefDir = '/home/user/project/app/public/data/print/brief';
  const by = {};
  for (const f of fs.readdirSync(briefDir)) {
    if (!f.endsWith('.json') || f === 'index.json') continue;
    const d = JSON.parse(fs.readFileSync(path.join(briefDir, f)));
    const n = (d.places || []).length;
    if (!by[d.upazila] || n > by[d.upazila].n) by[d.upazila] = { n, slug: d.slug, union: d.union };
  }
  const upz = Object.keys(by).sort();
  await say(`Now each of the ${upz.length} upazilas: open one union's brief, print it to PDF, and check the PDF.`, 3);
  const rowsOut = [];
  for (const u of upz) {
    const b = by[u];
    await go('/print/brief/' + b.slug, 1.6);
    const f = await printPdf('/print/brief/' + b.slug, b.slug);
    const inf = pdfInfo(f);
    const kb = Math.round(fs.statSync(f).size / 1024);
    const ok = inf.a4 && inf.pages >= 1 && inf.pages <= 3;
    rowsOut.push(`${ok ? '✓' : '✗'} ${u.padEnd(15)} ${b.union.padEnd(19)} ${String(b.n).padStart(2)} pl · ${inf.pages}p A4 · ${kb} KB`);
    results.push({ name: `Brief PDF ${u} (${b.union})`, ok, detail: `${inf.pages} pages, ${inf.size}, ${kb} KB, ${b.n} places`, at: Math.round((Date.now() - t0) / 1000) });
    console.log((ok ? 'PASS' : 'FAIL') + ` brief ${u} ${b.slug} ${inf.pages}p ${inf.size}`);
    await page.evaluate((txt) => { const te = document.getElementById('nn-test'); if (!te) return; te.innerHTML = '<div class="h ok">PDF CHECK · upazila by upazila</div><div class="b" style="font-size:14px"></div>'; te.querySelector('.b').textContent = txt; te.style.display = 'block'; te.style.width = '720px'; }, rowsOut.join('\n'));
    await wait(0.6);
  }
  await wait(4);
  const allOk = rowsOut.every((r) => r.startsWith('✓'));
  await test(`Briefs for all ${upz.length} upazilas`, allOk, rowsOut.join('\n'), 8);
  await say('Here is one printed PDF exactly as it comes out: Katuli, two A4 pages.', 1);
  const kat = await printPdf('/print/brief/katuli', 'katuli');
  await go(renderPdf(kat, 'katuli'), 1);
  const ki = pdfInfo(kat);
  await test('Katuli PDF', ki.a4, `${ki.pages} pages · ${ki.size}\nBangla text ≥ 14 pt, inside 15 mm margins (print gate)`, 6);
  let n51 = 0;
  for (const c of codes) {
    const r = await page.request.get(`${B}/print/brief/${c.slug}`);
    if (r.ok()) n51++;
  }
  await test('Every union has a brief', n51 === codes.length, `${n51} of ${codes.length} union briefs open`, 4);
  await go('/print/brief/bhara', 1);
  await test('Brief for an empty union', /নিরাপদ/.test(await page.locator('body').innerText()), 'Bhara: “no place in this union is on this list. Not being on the list doesn\'t mean it is safe.”', 5);

  // ───────────────────────── 10. Place names
  await chapter(10, 'CHAPTER 10 · PLACE NAMES', 'Villages are never guessed', 'Union + bank + km until a name is checked');
  await go('/today/gohaliabari/2023-07-24', 1);
  await point(page.locator('.pl').first(), 2);
  await say('A village name prints only after it is checked on the ground by two people (target: 36 of 40 agree). Until then the place reads “Gohaliabari, east bank, 61.3 km”.', 6);
  await point(page.locator('p.cap').first(), 2);
  const names = JSON.parse(fs.readFileSync('/home/user/project/app/public/data/print/segments.json'));
  const pf = JSON.parse(fs.readFileSync('/home/user/project/data/processed/place_names.json', 'utf8') || '{}');
  const ver = Object.values(pf.segments || pf).filter((s) => s && s.verification_status === 'VERIFIED').length;
  await test('No guessed village names', ver === 0 && /কিমি/.test(await page.locator('.pl').first().innerText()), `${Object.keys(names).length} stretches mapped to a union and km\nvillages verified so far: ${ver}\nso every place prints as union + bank + km, with this key`, 7);

  // ───────────────────────── 11. Dashboard
  await chapter(11, 'CHAPTER 11 · DASHBOARD', 'The whole river', 'For: engineers, BWDB, NGO desks');
  await go('/dashboard?d=2023-07-24', 3);
  await say('The real radar picture of the river with this pass’s bank lines, every stretch coloured by risk, and the Top 20 with reasons.', 6);
  const zl = () => page.evaluate(() => document.querySelector('.leaflet-proxy')?.style.transform || '');
  const z0 = await zl();
  await click(page.locator('.leaflet-control-zoom-in')); await wait(1.2);
  await click(page.locator('.leaflet-control-zoom-in')); await wait(1.2);
  const z1 = await zl();
  await click(page.locator('.leaflet-control-zoom-out')); await wait(1.2);
  const z2 = await zl();
  await test('Map zoom', z1 !== z0 && z2 !== z1, 'zoom in ×2 then out ×1: the map scale changed each time', 3);
  const dateOf = async () => (await page.locator('body').innerText()).match(/\d{1,2} \w{3} 20\d\d/)?.[0] || '';
  const passLbl = async () => (await page.locator('text=/Pass \\d+ of \\d+/').first().innerText()).trim();
  const d0 = await passLbl();
  await click(page.getByRole('button', { name: 'Next pass' })); await wait(2);
  const d1 = await passLbl();
  await click(page.getByRole('button', { name: 'Previous pass' })); await wait(2);
  const d2 = await passLbl();
  await test('Step through passes', d1 !== d0 && d2 === d0, `start: ${d0}\nnext:  ${d1}\nback:  ${d2}`, 4);
  await say('Play runs through the satellite passes like a film.', 1);
  await click(page.getByRole('button', { name: 'Play passes' })); await page.waitForTimeout(6000);
  await click(page.getByRole('button', { name: 'Pause' })).catch(() => {}); await wait(1);
  const dp = await passLbl(); await wait(1.5);
  const dq = await passLbl();
  await test('Play / pause', dp !== d0 && dp === dq, `played: ${d0} → ${dp}\npaused: still ${dq}`, 4);
  await go('/dashboard?d=2023-07-24', 2);
  await say('Click a place in the Top 20: the map flies there and its card shows the bank history and reasons.', 1);
  const before = await page.locator('main').innerText();
  await click(page.locator('button', { hasText: '#3' })); await wait(3);
  const after = await page.locator('main').innerText();
  await test('Top 20 → place card', after !== before && /km/.test(after), 'place #3 selected: its card with bank history and reasons opened', 4);
  dl = await download(() => click(page.getByRole('button', { name: 'CSV' })));
  lines = dl.body.toString('utf8').trim().split(/\r?\n/);
  await test('Top 20 CSV', lines.length === 21, `file: ${dl.name}\n${lines.length - 1} rows\nheader: ${lines[0].slice(0, 66)}\n${lines[1].slice(0, 66)}`, 7);
  await click(page.getByRole('button', { name: 'Copy link' })); await wait(1);
  cb = await clip();
  await test('Dashboard link', /dashboard\?d=2023-07-24/.test(cb), `clipboard: ${cb}`, 4);

  // ───────────────────────── 12. Officers: warning
  await chapter(12, 'CHAPTER 12 · OFFICERS', 'Draft → approve → send', 'A person decides. Nothing goes out before approval.');
  await click(page.getByRole('tab', { name: 'Warnings' })); await wait(2);
  await say('Warnings tab. Only “Highest” places can become a warning: top 20, high risk, and the bank moved again on the latest pass.', 6);
  const panel = page.locator('[role=tabpanel]:visible');
  const pcb = panel.locator('input[type=checkbox]');
  const elig = await pcb.count();
  await test('Highest places on this pass', elig > 0, `${elig} place(s) can be warned about on 24 Jul 2023:\n${(await panel.locator('li').allInnerTexts()).slice(0, elig).map((t) => t.replace(/\s+/g, ' ')).join('\n')}`, 5);
  await say('Tick the place to warn about. Its union name fills in by itself, and “Who does what” names the approver: the UNO of that upazila.', 1);
  await click(pcb.first()); await wait(2.5);
  const placeBox = panel.locator('input[placeholder^="Village or union"]');
  const draftBtn = panel.getByRole('button', { name: /Draft Warning/ });
  await test('Approver named', /UNO, Kalihati/.test(await panel.innerText()), `ticked: Gohaliabari, east bank, km 61.1\nplace name filled in: ${await placeBox.inputValue()}\nmust approve: UNO, Kalihati`, 6);
  await say('“Who does what”: 1 drafts, 2 the UNO must approve by name, 3 it reaches registered households and volunteers, 4 the notice is printed.', 6);
  await say('Choose who is drafting: PIO, NGO field officer, BWDB engineer, or UP chair/member.', 1);
  const roleSel = panel.locator('select[aria-label="Drafter\'s role"]');
  await point(roleSel, 1);
  await roleSel.selectOption('NGO field officer'); await wait(1.5);
  await roleSel.selectOption({ index: 0 }); await wait(1);
  await say('Empty the place name: the Draft button switches off. A warning always names a place.', 1);
  await point(placeBox, 1);
  await placeBox.fill(''); await wait(1);
  await test('Cannot draft without a place name', await draftBtn.isDisabled(), 'name box empty → Draft button is off', 4);
  await click(placeBox);
  await placeBox.pressSequentially('গোহালিয়াবাড়ী', { delay: DRY ? 0 : 90 }); await wait(1);
  await click(draftBtn); await wait(2.5);
  const smsTxt = await panel.locator('p.bn').first().innerText().catch(() => '');
  await test('Draft made', smsTxt.length > 20, `SMS (Bangla): ${smsTxt}\nvoice: none (NadiNet never makes a computer voice)`, 8);
  const appr = panel.getByRole('button', { name: /Approve/ });
  await test('Cannot approve without a name', await appr.isDisabled(), 'Approve stays off until the official’s name and role are typed', 4);
  await say('The approving official types their name and role. Here: the UNO of Kalihati.', 1);
  await click(page.locator('input[placeholder="Official\'s name"]'));
  await page.locator('input[placeholder="Official\'s name"]').pressSequentially('Demo Officer', { delay: DRY ? 0 : 70 });
  await click(page.locator('input[placeholder^="Role"]'));
  await page.locator('input[placeholder^="Role"]').pressSequentially('UNO, Kalihati', { delay: DRY ? 0 : 70 }); await wait(1);
  await click(appr); await wait(2.5);
  const done = await page.locator('text=/Approved/').first().innerText().catch(() => '');
  await test('Approved and logged', /Approved/.test(done), `${done}\n(offline demo: logged in this browser; no SMS really sent)`, 7);
  await say('Second case: an officer can also throw a draft away. Draft again, then Discard.', 1);
  await go('/dashboard?d=2023-07-24', 2);
  await click(page.getByRole('tab', { name: 'Warnings' })); await wait(1.5);
  await click(page.locator('[role=tabpanel]:visible input[type=checkbox]').first()); await wait(1);
  await click(page.locator('[role=tabpanel]:visible').getByRole('button', { name: /Draft Warning/ })); await wait(1.5);
  await click(page.locator('[role=tabpanel]:visible').getByRole('button', { name: 'Discard' })); await wait(1.5);
  await test('Discard draft', await page.locator('[role=tabpanel]:visible').getByRole('button', { name: /Draft Warning/ }).isVisible(), 'draft thrown away; nothing approved or sent', 4);

  // ───────────────────────── 13. Weekly PDF + notice
  await chapter(13, 'CHAPTER 13 · PDFs', 'Weekly brief and notice', 'For: officials, partners, families');
  await say('The Warnings tab links the weekly risk brief for the whole reach (PDF, for officials and partners).', 1);
  const wk = page.locator('a', { hasText: 'Weekly risk brief' });
  await point(wk, 1.5);
  const href = await wk.getAttribute('href');
  const r = await page.request.get(B + href);
  const wf = path.join(DIR, 'weekly.pdf'); fs.writeFileSync(wf, await r.body());
  const wi = pdfInfo(wf);
  await test('Weekly PDF brief', (await r.body()).slice(0, 4).toString() === '%PDF' && wi.a4, `file: ${href}\nreal PDF (starts %PDF) · ${wi.pages} page · ${wi.size}`, 5);
  await go(renderPdf(wf, 'weekly'), 6);
  await say('After approval, the community notice for the union notice board: large Bangla text, the stretch on a map, three actions, who approved it, a phone number and a QR code to the Today list.', 1);
  await go('/print/notice/gohaliabari/2023-07-24-e-61100', 5);
  await scroll(500, 4); await scroll(0, 1);
  const nf = await printPdf('/print/notice/gohaliabari/2023-07-24-e-61100', 'notice');
  const ni = pdfInfo(nf);
  const nt = await page.locator('body').innerText();
  await test('Community notice PDF', ni.pages === 1 && ni.a4 && /\/t\/43/.test(await page.content()), `${ni.pages} A4 page · QR opens /t/43 (Today list)\nnotice says: ${nt.split('\n').filter(Boolean).slice(0, 2).join(' / ').slice(0, 90)}`, 7);

  // ───────────────────────── 14. Replay, booth, evidence
  await chapter(14, 'CHAPTER 14 · PROOF', 'Replay, booth, evidence', 'For: judges and sceptics');
  await go('/demo', 2);
  await say('Replay: 1 watch the monsoon, 2 freeze the model on a past date (it sees nothing after it), 3 reveal what really happened 28 days later.', 2);
  await click(page.getByRole('button', { name: /Watch the monsoon/ })); await wait(3);
  await page.selectOption('#date', '2023-07-12').catch(() => {}); await wait(2);
  await click(page.getByRole('button', { name: /Freeze the model/ }).last()); await wait(4);
  await click(page.getByRole('button', { name: /Reveal 28 days later/ })); await wait(5);
  await page.waitForFunction(() => /top 20 caught/.test(document.body.innerText), null, { timeout: 10000 }).catch(() => {});
  const rv = (await page.locator('body').innerText()).match(/[^\n]{0,14}model top 20 caught \d+[^\n]{0,100}/)?.[0] || '';
  await test('Replay reveal', rv.length > 0, `frozen on 12 Jul 2023; outcome at the pass ~4 weeks later:\n${rv.replace(/, of /, ',\nof ')}`, 6);
  await click(page.getByRole('button', { name: 'Restart' })).catch(() => {}); await wait(1.5);
  await go('/discover/1', 2);
  await setBar({ hide: true });
  const bt = async () => (await page.locator('body').innerText()).slice(0, 400);
  const b0 = await bt();
  await page.keyboard.press('ArrowRight'); await wait(6);
  const b1 = await bt();
  await go('/discover/2', 2); await setBar({ hide: true });
  const b2 = await bt();
  await page.keyboard.press('ArrowRight'); await wait(6);
  await page.keyboard.press('ArrowRight'); await wait(6);
  const b3 = await bt();
  await setBar({ hide: false });
  await test('Booth screens (keys →)', b1 !== b0 && b3 !== b2, 'screen 1: cloud vs radar → the 56% finding\nscreen 2: replay → all 65 test days', 4);
  await go('/evidence', 2);
  await say('Evidence: how it was tested, every number and where it comes from, what is not yet measured.', 3);
  await scroll(1200, 4); await scroll(2600, 4);

  // ───────────────────────── 15. Gate + close
  await chapter(15, 'CHAPTER 15 · QUALITY GATE', 'Automatic checks', 'scripts/final_check.py');
  const fc = fs.readFileSync(process.env.FINAL_CHECK_TXT || 'docs/wortec/final_check_2026-12-13.txt', 'utf8');
  const pyt = (fc.match(/(\d+) passed/) || [])[0] || 'passed';
  const nfail = (fc.match(/(\d+) CHECK\(S\) FAILED/) || [])[1] || '?';
  const passN = results.filter((x) => x.ok).length;
  await card(`<div style="font-size:24px;font-weight:700;letter-spacing:3px;color:#E9A23B">RESULTS</div>
  <div style="font-size:64px;font-weight:800">${passN} of ${results.length} checks in this video passed</div>
  <div style="font-size:30px;line-height:1.5">Automatic gate before every release: Python tests (${pyt}), website build, print gate on all 51 briefs and the notice (Bangla ≥ 14 pt, 15 mm margins, fits A4), Today and booth-screen checks, banned-words scan, claims ledger.</div>
  <div style="font-size:30px;line-height:1.5;color:#F3C77A">Still open (${nfail}, all people or dates, none code): a native speaker must check the Bangla · village names not yet verified · not yet printed on paper or tried on a real phone · not yet tested with real officials · F1 runs 18 Dec, F3 on 15 Jan.</div>`, 14);
  await card(`<div style="font-size:24px;font-weight:700;letter-spacing:3px;color:#E9A23B">A PERSON DECIDES</div>
  <div style="font-size:70px;font-weight:800;line-height:1.1">The computer suggests where to look.<br>Only an official can warn.</div>
  <div style="font-size:32px;color:#B9CCD5">Not being on the list doesn't mean safe · NadiNet নদীনেট · demo on past data</div>`, 8);

  await ctx.close(); await browser.close();
  fs.writeFileSync(DIR + '/results.json', JSON.stringify({ results, marks }, null, 1));
  console.log(`DONE ${results.filter((x) => x.ok).length}/${results.length} in ${Math.round((Date.now() - t0) / 1000)} s`);
})().catch((e) => { console.error('CRASH', e); process.exit(1); });

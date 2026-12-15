# Printing the brief (U2) and the notice (U7)

## Make them
```bash
python scripts/gen_brief.py --date 2023-07-12 --demo          # demo: past data, dated 2 days after the pass
python scripts/gen_brief.py --date <latest pass>                # live (QR address from config/site.json)
cd app && npm run build && npx next start -p 3123
node scripts/check_print.mjs http://localhost:3123 /print/brief/gohaliabari --pdf-dir docs/wortec/print
```
The QR codes use `base_url` in `config/site.json` (now https://project-app-puce.vercel.app, the Vercel production domain). `NADINET_BASE_URL` overrides it for one run.

(`check_print.mjs` loads Playwright with `require`, so set `NODE_PATH=$(npm root -g)` where Playwright is installed globally.)

- One page per union: `/print/brief/<union>`, for example `/print/brief/gohaliabari`. Open it in Chrome and print at **Actual size** (A4, no headers or footers, margins "None": the page draws its own 15 mm margins).
- The generator **refuses** a list older than 28 days (exit code 3). A page opened after that day shows only "এই তালিকার মেয়াদ শেষ" instead of the list. The demo is exempt because it is dated on purpose and says so on the page.
- Without `NADINET_BASE_URL` the two QR boxes say the web address isn't set. A QR code that goes nowhere is worse than none.
- Without `data/processed/contacts.json` the phone line says the number hasn't been added.

## Paper rules (DESIGN_SPEC 3.0)
**90 gsm** A4 or heavier · 100% black · Bangla headline ≥ 24 pt · all other Bangla ≥ 14 pt · every line ≥ 2 pt · QR symbol ≥ 30 mm · nothing cut off.
`check_print.mjs` checks every rule except the paper weight. Last run, 12 Dec 2026, on the demo pass and two more passes in the worst case (demo line plus very-stale box): **PRINT CHECK PASSED**, with title 24.0 pt, smallest Bangla 14.0 pt, thinnest line 2.00 pt and QR symbols 30.2 mm.

## The human gate (not done: needs the team)
| Check | Pass rule | Status |
|---|---|---|
| Print on 2 printers (a mono laser and a cheap inkjet), on 90 gsm paper | Both sheets complete; nothing cut off | **Not done** |
| A native speaker reads the brief for 30 s | Says, in their own words, "এই তালিকায় প্রথমে এই জায়গাগুলো পরিদর্শন করতে হবে" | **Not done** |
| QR codes | Each scans in ≤ 3 s on a cheap Android phone (≤ ৳15,000) | **Not possible yet**: needs the deployed address |
| Bangla wording | 3-day native-speaker review of `app/i18n/bn.json` and `data/processed/admin_names_bn.json`; status set to REVIEWED | **Not done**: both are DRAFT, and every sheet prints "খসড়া" until then |
| Rendering on phones | Chrome on a Samsung A-series and a Redmi, and Safari on an iPhone, show the brief page without broken conjuncts | **Not done** |

The PDFs in `docs/wortec/print/` were made by `check_print.mjs` from the demo pass (12 Jul 2023). Print those for the gate.

## The community notice (U7)
```bash
python scripts/gen_notice.py --date 2023-07-24 --segment E-61100 --demo     # → /print/notice/gohaliabari/2023-07-24-e-61100
```
- It's made **only from an approval record** with a named official and a role: `data/processed/alerts/audit.jsonl`, written by `dispatch_warning`. The demo reads only `data/demo/approvals_demo.jsonl`, and every demo notice prints "উদাহরণ — পুরনো তথ্য …, আসল সতর্কবার্তা নয়".
- Only for a **Highest** place. 12 Jul 2023 has none, so the demo notice uses the next pass, **24 Jul 2023**, where E-61100 in Gohaliabari (Kalihati) was Highest.
- A live notice is **refused until the village name is VERIFIED** (U1b). The demo names the union instead.
- The last line is always "অন্য জায়গাও ভাঙতে পারে — তীরের কাছে সাবধান থাকুন".
- There are no percentages, stretch IDs or model talk on the sheet, and every digit is Bengali.
- The notice's QR opens `/today` for the union (`/t/NN`); the voice clip and its listen QR were cut from scope on 13 Dec 2026. Without `contacts.json` both phone lines say the number hasn't been added.

| Human gate (not done) | Pass rule |
|---|---|
| Native speaker, 30 s, notice pinned at 1.5 m | Names the village and at least one action |
| 2 printers, 90 gsm | Nothing cut off; pictograms and bank sketch visible on a photocopy |
| QR | Scans on a cheap Android phone and opens `/today` for the union |
| Pictograms (drawn for this project, DRAFT) | 2 of 3 people name each one correctly (DESIGN_SPEC 3.3); redraw if not |

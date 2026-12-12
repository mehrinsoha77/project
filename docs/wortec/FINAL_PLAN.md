# NadiNet: final plan for WORTEC 2027

This is the one plan to follow from 12 Dec 2026 to 28 Jan 2027. It replaces the conflicting parts of
`WORTEC_2027_PLAN.md` (booth, deck, posters) and `ISEF_AUDIT.md` (science, tests). Those two files remain the
detailed references. Where they disagree, this file wins.

---

## 1. The idea in one breath

> **Satellites see riverbanks move through monsoon cloud, but more than half of what they see disappear comes back.
> NadiNet counts only the land that stays gone, and that turns a useless signal into a forecast officials can act on.**

| Layer | What it is | Status |
|---|---|---|
| **The finding** (science) | 56.4% of apparent 28-day bank retreats ≥ 40 m are gone six months later (26,099 cases, 2015–2025) | Measured from committed labels; **why** it happens is decided by test F1 |
| **The method** (how) | Three traps caught by measuring: the map 100 m off, sand that looks like water, retreat that doesn't last | Measured |
| **The proof** (does it work) | Tested once on 2023–25: of the 20 places flagged, **42.3%** really lost land; the usual guess gets **4.1%**; 9/20 vs 0/20 on an ordinary day (12 Jul 2023) | In the ledger |
| **The product** (who it's for) | Ranked list and brief for officials; Bangla SMS/voice only after an official approves | Built; not deployed |

**The sentence a judge should remember** (wording fixed by F1 on 18 Dec):
- if F1 shows real temporary movement (flooding): **"More than half the riverbank a satellite sees vanish comes back."**
- if F1 shows tracing noise: **"More than half the riverbank a satellite sees vanish was never really gone."**

Either outcome is a finding. Choose the version the data supports, and don't word it until F1 has run.

**Theme:** Theme 04, Digital Technology / Data Analytics, *after checking the official 2027 theme list*.

---

## 2. What we say, and what we never say

| Say | Never say |
|---|---|
| "50,000–200,000 people a year (2013 study)" | "200,000 people" |
| "the satellite file assumed the ground 86 m higher than it is" | "the land is below sea level" |
| "an ordinary day: 9 of 20 vs 0 of 20" | "the worst monsoon day", "the 20 worst spots" |
| "the fixes make the map and the test honest" | "fixing the data improved the forecast" |
| "of 20 flagged, 42% really lost land; the usual guess 4%" | "42% accurate", "AI predicts erosion" |
| "we caught three traps by measuring" | "world-first", "nobody had measured", "the data was lying", "Newton-level", "invincible" |
| "built so an official can warn families early" | "warns families", "saves lives", "used by officials" |
| "tested on one reach, one track" | "works on any river" |
| "floods may explain part of it" (until F1) | "floods look like erosion" as a discovery |

---

## 3. The booth: five screens, 20 seconds (`/discover`)

| # | Screen | Big text (≥ 60 pt) | The button reveals |
|---|---|---|---|
| 1 | Cloudy monsoon image of the Jamuna | "In the monsoon, satellites can't see the river." | Radar of the same week: both banks visible |
| 2 | **The surprise:** one segment's bank over a year; points that "vanished" and came back | **"56% comes back"** | The 6-month window slides across: "We only count land still gone six months later." |
| 3 | The three traps, side by side (map, sand, lasting loss) | "100 m → 20 m · 38% → 71% · wait six months" | Each panel flips from before to after |
| 4 | The replay, 12 Jul 2023 | **"9 of 20 vs 0 of 20"** | Reveal 28 days later; footer: "all 65 test dates: 42% vs 4%" |
| 5 | Draft Bangla warning → official approves | "A person decides. Always." | The evidence page / claims ledger |

**The 20-second script:**
1. "Monsoon: the camera satellites see cloud. Radar sees through."
2. "But more than half of what radar sees disappear comes back. We only count what stays gone."
3. "We also caught a 100-metre map error and sand that looks like water."
4. "Then we tested on years it never saw. Of 20 flagged places, nine really lost land. The usual guess: zero."
5. "And an official approves every warning."

Hand the judge **Poster 2 (56%)** and say: "Every number is in our ledger. Check any of it."

**Physical moment:** three A3 posters (the 56% timeline, 100 m → 20 m, 38% → 71%), matte, two sets, generated from the same data as the screens.

**Fallback:** if the laptop fails, give the same script from the posters. Rehearse both versions at least 20 times.

---

## 4. The science: four tests, committed before they run

| Test | Question | It fails if… | Run once on |
|---|---|---|---|
| **F1** | Is the 56% flooding or tracing noise? (protected stretches as a control, plus dependence on river stage) | The control share ≥ 0.8 × the eroding share (then it's mostly noise); the stage effect CI includes 0 | 18 Dec 2026 |
| **F4** | Is "it eroded recently" better than a random pick? | Persistence − random has a CI excluding 0, in which case persistence is above chance | 18 Dec 2026 |
| **F2** | Does the ascending track (114) shift banks *east* by the predicted amount, and is the share still > 50%? | West, or outside ±30%, or share ≤ 50% | by 3 Jan 2027 |
| **F3** | Does the frozen model (rev `df83b06`) beat persistence on 2026? | Model mean ≤ persistence | 15 Jan 2027 |

**Rules:**
- All four protocols go into `docs/VALIDATION.md` in **one commit by 15 Dec**, before any of them runs.
- Each result goes into the claims ledger the same day, as **Measured** or **Not met**.
- **Disclosure:** the overall test-year share (55.2%) was looked at once, on 12 Dec.
- **If F2 or F3 fails, say so on Slide 10.** A reported miss is worth more than a hidden one.

---

## 5. Credibility work (people)

| Who | Ask | By |
|---|---|---|
| 10 contacts → at least 5 conversations: upazila PIO or UNO office (Sirajganj, Tangail), a BWDB engineer, an NGO working in chars, a char community leader | "Would you use this before the next monsoon? Why or why not?" (Bangla script and quote template in `WORTEC_2027_PLAN.md` §F) | Start 13 Dec, done 10 Jan |
| 1 domain expert (BUET IWFM first, then CEGIS) | 30-minute review of the method (email in `ISEF_AUDIT.md` §D) | Send by 20 Dec |

On the Impact slide, show the strongest quote **and** the most critical one. Label them "feedback", never "users".

---

## 6. Calendar

| Dates | Build (Claude and the team) | People (team only) | Gate to pass |
|---|---|---|---|
| **13–15 Dec** | Commit the F1–F4 protocols; set up CI for the reproduction of tier-1 numbers | Send 10 call requests; check the theme list | The protocol commit is dated before any result |
| **16–20 Dec** | Run F1 and F4; update the ledger; fix the finding's wording; start `/discover` | Expert email; calls | F1/F4 in the ledger |
| **21–27 Dec** | `/discover` screens 1, 2, 4, 5; the export script for screen 3 and the posters | Calls; book the Bangla speaker | `npm run build` passes; every on-screen number is read from data files |
| **28 Dec – 3 Jan** | Screen 3; posters; F2 (track 114) | Translate the quotes | Posters match the screens |
| **4–10 Jan** | New 3-minute video around the finding; literature review (about 25 papers) | Deploy to Vercel/Render; voiceover; Bangla clip; Twilio test | Video captions match §3 word for word |
| **11–17 Jan** | F3 scored once (15 Jan); deck final; Zenodo DOI | Print 2 poster sets | F3 in the ledger, whatever it shows |
| **18–27 Jan** | Freeze: only bug fixes | Rehearse 20+ times; hostile Q&A drills (both question lists) | Each team member can give the 20-second script and the poster fallback |

**Minimum honest set, if time runs short:** F1 + F4, `/discover` screens 1, 2 and 4, the posters, 5 calls, deployment. Cut F2 first, then the paper draft.

---

## 7. Deck (10 slides; a disclosure line on each)

1. **Title:** the finding sentence.
2. **Problem:** "50k–200k a year" (2013 study).
3. **Radar sees through cloud.** Disclose: one track, gaps of 1–2 months.
4. **The surprise: 56% comes back.** Disclose: one reach, the F1 result.
5. **Traps: 100 m → 20 m; 38% → 71%.** Disclose: 90th-percentile error 499 m.
6. **Count only what lasts:** the 6-month rule. Disclose: it misses some low-bank loss.
7. **Proof: 42.3% vs 4.1%; 9/20 vs 0/20; spatial 36.1% vs 4.8%.** Disclose: scored once.
8. **Four pre-registered tests, with results.** Disclose: any that failed.
9. **People: quotes and the human approval path.** Disclose: no pilot, no real SMS to the public.
10. **Next: pilot, second river, paper; claims ledger, QR code.** Disclose: what's not built.

---

## 8. Cut list (decided; don't reopen)

- **Padma reduced test:** cut. Twenty segments can't test a top-20 ranking.
- **Naming 10 ISEF winners:** cut. Only verified examples are used.
- **Retraining or re-scoring 2023–25:** forbidden by the test-once rule.
- **"Floods look like erosion" as Trap 3:** replaced by "retreat that doesn't last" until F1 decides.
- **New features or models before the competition:** cut. The finding wins, not features.

---

## 9. What success looks like on 1 Feb 2027

- A judge repeats the 56% sentence back to you.
- Every number on screen, poster and slide traces to a ledger row.
- Four pre-registered tests reported, including any that failed.
- At least 5 real quotes from people who would use it.
- A live URL, a 3-minute video, and two printed poster sets.

---

## 10. Usability track (added 12 Dec 2026, after the usability audit)

**What the audit got right, checked against the code:**
- no place names anywhere: segments are `W-12300` plus a lat/lon;
- risk shown as a raw percentage;
- no Bangla output for officials;
- the brief is hidden at the bottom of the Alerts tab;
- the app has never been tested on a low-end phone.

**What it got wrong:**
- **A paper output does exist:** an A4 PDF brief for every date (`src/alerts/brief.py`, `app/public/data/briefs/`). It's English and full of IDs.
- **The Segment tab doesn't list 871 segments.** It shows the history of one chosen segment.
- The personas (chair only has a phone, leader only uses paper, 3G) are **assumptions**. The 5 calls must confirm them.

**Claims this track must never make:**
- "the bank near your school **will move 64 m** in 4 weeks". The model gives the chance of losing ≥ 40 m, not an amount.
- a **LOW** label. "Not on the list" must read "no alert does not mean safe", never "low risk".
- a **top 5 per screen** (precision@5 was never pre-registered). Keep the validated top 20 and **group it by union**, so each union sees its own few.
- "usable in 5 minutes" or "works on a phone" before the tests below have passed.

**Policy check:** the current rule is that raw maps stay with officials and public views are aggregated to union level (land values). Segment lists in
community leaders' hands is a partner decision. Ask about it in the calls; don't build it in by default.

| # | Fix | Effort | Test that proves it |
|---|---|---|---|
| U1 | **Union and upazila name for each of the 871 segments** (official admin boundaries, e.g. geoBoundaries ADM4 for Bangladesh). Village names only if a native speaker from the reach checks them; a wrong village name is worse than an ID. | 1 day | A native speaker spot-checks 30 random segments; ≥ 28 are right |
| U2 | **Bangla one-page brief, per union**, rendered as an HTML print page in the browser with Noto Sans Bengali, then saved to PDF (ReportLab can't shape Bangla conjuncts correctly) | 3 days | Printed on a cheap printer; a native speaker reads it aloud in 30 s; nothing cut off |
| U3 | **Plain labels:** "সবচেয়ে বেশি ঝুঁকি / Highest" = Warning-eligible (the calibrated ≥ 50% precision level, 2022); "নজরে রাখুন / Watch" = rest of the top 20. No LOW. | 0.5 days | 5 people pick the highest-risk place in under 10 s |
| U4 | **Phone-first `/today` screen:** pick a union once → its places in the top 20 → tap for the reason → "Print / share PDF". Tabs renamed to questions ("Where first?", "Who should I tell?", "Evidence"). | 3 days | Loads in under 5 s on a throttled 3G profile (Playwright, Moto-class device); works in airplane mode after the first load |
| U5 | **Approval chain on the Alerts screen:** sender, approver and recipients named before "Approve" | 0.5 days | 5 people correctly say who receives the warning |
| U6 | The 5 calls double as **usability sessions** over WhatsApp video: the phone screen plus the Bangla PDF | (in the calls) | Report raw times and completions for n = 5. Not "80%", which is meaningless at n = 5 |

**About 8.5 days.** The audit's 20 days includes items that are cut: school and market distances (patchy rural map data), the "match my field report" view, and Bangla for the whole interface. They go on the roadmap.

**Fit with the calendar:**
- U1–U3 run 21–27 Dec, alongside `/discover` screens 1, 2 and 4.
- U4–U5 run 28 Dec – 3 Jan. **F2 (track 114) moves to "if time allows".**
- **Booth demo:** after the 20-second discovery script, add 15 seconds: "This is what an upazila officer gets", then the phone screen, then hand over the Bangla page.

**First action:** write the F1–F4 protocols into `docs/VALIDATION.md` and commit them before running anything.

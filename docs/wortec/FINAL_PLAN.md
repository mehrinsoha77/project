# NadiNet: complete final plan for WORTEC 2027

**Version:** 12 Dec 2026 (final). **Event:** WORTEC 2027, 28 Jan – 1 Feb 2027, Melaka, Malaysia, university category.
**Scoring:** Creativity 20% · Relevance 20% · Impact 20% · **Clarity 25%** · Prototype 15%.

This file is self-contained and is the one plan the team follows. `WORTEC_2027_PLAN.md` and `ISEF_AUDIT.md` are
background; where they disagree with this file, this file wins.

**Days available:** 46 (12 Dec → 27 Jan); about 25 working days of build time before the 18 Jan freeze.
**Bangladesh dates that slow things down:** 16 Dec (Victory Day), 25 Dec, 1 Jan, and Fri–Sat weekends.

---

## Part 1 — The idea

### 1.1 In one breath
> **Satellites see riverbanks move through monsoon cloud, but more than half of what they see disappear comes back.
> NadiNet counts only the land that stays gone. That turns a useless signal into a fortnightly list an upazila officer can act on, on a phone or on paper, in Bangla.**

### 1.2 Five layers, in the order a judge meets them
| Layer | What it is | Evidence | Status |
|---|---|---|---|
| **1. Problem** | Erosion displaces 50,000–200,000 people a year in Bangladesh, mostly in the monsoon, when camera satellites see only cloud | RMMRU/Sussex 2013 (context, not ours) | Cited |
| **2. Finding** | 56.4% of apparent 28-day bank retreats ≥ 40 m are gone six months later | `data/labels/labels_all.parquet` (26,099 cases, 2015–2025) | Measured; the **cause** is decided by F1 (18 Dec) |
| **3. Method** | Three traps caught by measuring: the map 100 m off → 20 m; radar judged unfairly 38% → 71%; count only loss that lasts six months | `geolocation_offset.json`, `mask_validation.json`, `docs/VALIDATION.md` | Measured |
| **4. Proof** | Tested once on 2023–25: of the 20 places flagged per date, 42.3% really lost land, against 4.1% for "it eroded recently" | `test_results.json`, claims ledger | Measured |
| **5. Use** | A Bangla one-page brief per union; a phone screen; a warning reaches families only after a named official approves | `src/alerts/`, new U1–U5 | Partly built; U1–U5 to do |

### 1.3 The sentence a judge remembers (fixed after F1 on 18 Dec)
- **If F1 shows real temporary movement:** "More than half the riverbank a satellite sees vanish comes back."
- **If F1 shows mostly tracing noise:** "More than half the riverbank a satellite sees vanish was never really gone."
- **If F1 shows a mix:** "More than half the riverbank a satellite sees vanish isn't lost for good — and we measured why."

Either result is a finding. Choose after the data, never before.

### 1.4 Theme
**Theme 04: Digital Technology, Computing & IoT (Data Analytics)**, once the official 2027 theme list has been checked (by 15 Dec).
**Framing sentence:** *"A data pipeline that measures and corrects systematic errors in free radar satellite data, then turns
the corrected record into a fortnightly, Bangla, phone-and-paper list of riverbank stretches at risk, tested on years it never saw."*

---

## Part 2 — The number bank (the only numbers anyone may use)

| Number | Plain wording | Source | Use on |
|---|---|---|---|
| 271 of 271 | every radar pass 2015–2025 processed | claims ledger | slides, paper |
| 871 | 200 m stretches on both banks | `reach.json` | everywhere |
| 83 km | Kazipur to Chauhali | METHODOLOGY | everywhere |
| **56.4%** (61.1% monsoon, 53.8% dry) | of apparent month-scale retreats are gone in six months | labels parquet (command in §4.6) | headline, poster 1 |
| 100 m → 20 m | map shift, then median error after correction | `geolocation_offset.json`, `mask_validation.json` | screen 3, poster 2 |
| 86 m | how much too high the satellite file assumed the ground was (59.9 + 26.6) | `geolocation_offset.json` | spoken explanation only |
| 499 m | 90th-percentile bank error (disclose) | `mask_validation.json` | slide 5 small print, Q&A |
| 38% → 71% | radar vs camera overlap: water only → water + bare sand | `mask_validation.json` | screen 3, poster 3 |
| **42.3% vs 4.1%** | of 20 flagged places that really lost land vs "it eroded recently" | ledger | screen 4, slide 7 |
| +38.2 pts (CI +30.6 to +46.7) | the gap, and its uncertainty | ledger | slide 7, Q&A |
| 36.1% vs 4.8% | trained upstream, tested downstream | ledger | slide 7 |
| **9 of 20 vs 0 of 20** | 12 Jul 2023 → 5 Aug 2023, an *ordinary* test day | `predictions/2023-07-12.json` | screen 4 replay |
| 20 of 20 | best test day (6 Jun 2023), said only to prove we didn't cherry-pick | predictions JSON | Q&A only |
| 64 of 65 | test dates where the model was at least as good as the usual guess (lost 1: 5 vs 6) | predictions JSON | Q&A only, once in the ledger |
| 29.6% vs 3.0% | excluding moves > 300 m | `sensitivity_large_events.json` | Q&A |
| ~2 minutes, ~3 h | processing per pass; delay before data appear on AWS (machine-specific) | `timing.json` | "measured on one 4-vCPU machine" |
| F1–F4 results | — | ledger, after each run | slide 8 |

**Rule:** a number not in this table, or not in the claims ledger after a test, never goes on a screen, poster, slide, video or paper.
Before the deck is final, add "56.4%", "86 m", "64 of 65" and "9 of 20" to `src/claims.py`, so the ledger generates them.

---

## Part 3 — Say / never say

| Say | Never say |
|---|---|
| "50,000–200,000 people a year (2013 study)" | "200,000 people" |
| "the satellite file assumed the ground 86 m higher than it is" | "the land is below sea level" |
| "an ordinary day: 9 of 20 vs 0 of 20" | "the worst monsoon day", "the 20 worst spots" |
| "the fixes make the map and the test honest" | "fixing the data improved the forecast" |
| "of 20 flagged, 42% really lost land; the usual guess 4%" | "42% accurate", "AI predicts erosion" |
| "chance of losing at least 40 m in four weeks" | "the bank **will move** 64 m" |
| "Highest risk" / "Watch" | "LOW risk", "safe" |
| "no alert does not mean safe" | anything implying an unlisted stretch is safe |
| "we caught three traps by measuring" | "world-first", "nobody had measured", "the data was lying", "Newton-level", "invincible", "unbreakable" |
| "[n] officials and NGO staff gave feedback" | "users", "partners", "used by", "adopted" |
| "built so an official can warn families early" | "warns families", "saves lives" |
| "one reach, one track; the method can be retested elsewhere" | "works on any river" |
| "manuscript in preparation" | "published", "peer-reviewed" |
| "floods may explain part of it" (until F1) | "floods look like erosion" as a discovery |

---

## Part 4 — Science track (pre-registered, scored once)

### 4.1 Rules for every test
1. **Pre-register first.** All protocols go into `docs/VALIDATION.md` under "Pre-registered tests, Dec 2026", in **one commit by Tue 15 Dec**,
   before any of them runs. Git dates are the proof.
2. **Each test runs once**, on the date given. A rerun needs a written reason, logged.
3. **Same-day reporting.** Each result goes into the ledger that day, as **Measured** or **Not met**.
4. **Disclosure.** The overall test-year non-persistence share (55.2%) was looked at once, on 12 Dec 2026. Say so in the protocol.
5. **Frozen.** No model, label, feature or threshold changes. The 2023–25 test years are never re-scored.

### 4.2 F1: flooding or tracing noise? (run 18 Dec, 2 days, **must do**)
- **Question:** how much of the 56% is real temporary movement (flooding and draining) and how much is the bank line jumping (side channels, sand bars, mask errors)?
- **Control stretches:** transects on protected banks that should not move: Sirajganj town protection works and the Bangabandhu Bridge guide bunds,
  chosen **from infrastructure maps only, by name and chainage, and listed in the protocol** before any bank-position data is opened.
- **Measurement:** for control and non-control transects separately, compute
  - (a) the rate of apparent 28-day retreats ≥ 40 m;
  - (b) the share of those that are gone in six months.

  Main result on 2015–2021 (training years); replication on 2023–2025.
- **Stage test:** logistic regression of "reversed" (yes/no) on the river-stage anomaly at the forecast date, using the existing in-belt water feature.
- **Decision rules, fixed now:**
  - mostly noise if the control reversal share ≥ 0.8 × the non-control share;
  - stage matters if the 95% CI of the stage coefficient excludes 0;
  - the headline wording (§1.3) follows from these two results.

### 4.3 F4: is "it eroded recently" better than a random pick? (run 18 Dec, 1 day, **must do**)
- **Method:** test dates 2023–25. Per date, draw 4,000 random sets of 20 segments, scored with the **same precision@20 function the ledger uses**
  (`src/models/metrics.py`), so the denominators match. Then a block bootstrap (blocks of 3 dates) on persistence − random and on model − random.
- **Decision:**
  - "persistence ≈ chance" only if the CI of persistence − random includes 0;
  - if persistence is above chance, drop that claim entirely.

### 4.4 F3: 2026 prospective test with the frozen model (run once on 15 Jan, 2 days, **must do**)
- **Model:** rev `df83b06` (6 Oct 2026), unchanged.
- **Data:** 2026 passes of track 150 (2026 data confirmed in the archive on 12 Dec). The protocol states S1A only, unless an S1A/S1C consistency check
  on near-simultaneous dates passes first, and that check is itself in the protocol.
- **Dates:** every 2026 forecast date whose 28-day target and 6-month window are complete on 15 Jan (about Jan – mid-Jun 2026).
- **Report:** per-date hits for the model and for persistence, plus the 2026 non-persistence share. The model "passes" if its mean precision@20 > persistence's.
  Claim no significance (few dates).

### 4.5 F2: second radar track, 114 ascending (**optional**, only if F1, F4 and U1–U4 are on time)
- **Prediction, committed before running:** the uncorrected banks shift **east** by 86.5 m / tan(θ of track 114), ±30%; the non-persistence share stays > 50%.
- **Fails if:** the shift is westward, outside ±30%, or the share is ≤ 50%. No retraining.

### 4.6 Supporting science work
| Task | Effort | Output |
|---|---|---|
| Bootstrap CI on the 20 m median error (resampling image pairs) | 0.5 day | `mask_validation.json` gains `bank_error_median_ci` |
| Permanence-rule sensitivity (median and 40th percentile instead of the 25th) | 0.5 day | Supplement table |
| Literature review, about 25 papers (Sentinel-1 bank lines, Jamuna morphology, CEGIS method, inundation vs erosion) | 3 days | `docs/RELATED_WORK.md`; any novelty claim checked against it |
| Reproduce the 56.4% from git | — | `python3 -c "import pandas as pd;L=pd.read_parquet('data/labels/labels_all.parquet');r=L.window_retreat_m>=40;print((r&(L.permanent_retreat_m<40)).sum()/r.sum())"` |

### 4.7 Reproducibility (2 days)
1. **CI workflow** (`.github/workflows/ci.yml`):
   - `pytest`;
   - re-derive every forecast metric from the committed features and labels into a **temporary folder** and diff against
     `test_results.json`.

   It must never append to the real `test_runs.log`: a reproduction is not a new score.
2. **Pin Python** to `3.13.16` in both Dockerfiles and `pyproject.toml`.
3. **Zenodo:** a repo tag, the processed radar windows of the 24 validation and fitting pairs, the S2 scenes, and a product-ID manifest with SHA-256 checksums. This gives a DOI.
4. **`REPRODUCE.md`:** every number → command → tier.
   - **Tier 1:** offline from git.
   - **Tier 2:** needs the public archive.
   - **Not a claim:** timing figures.

---

## Part 5 — Usability track (the tool a real officer can use)

### 5.1 What's true today (checked in code, 12 Dec)
- **Problems:**
  - no place names (`W-12300` plus lat/lon);
  - risk shown as a bare %;
  - nothing in Bangla;
  - the PDF brief exists but is English, full of IDs, and hidden at the bottom of the Alerts tab;
  - never tested on a cheap phone or a slow network;
  - the approval screen doesn't name the approver or the recipients.
- **Already fine:** the Segment tab shows one stretch's history, not 871 rows.
- **Unconfirmed:** "the chair has only a phone" and "the leader only uses paper" are guesses. The calls (Part 7) test them.

### 5.2 Fixes
| # | Fix | Effort | Test that proves it |
|---|---|---|---|
| **U1** | Union and upazila name for each of the 871 stretches, from official admin boundaries (geoBoundaries ADM4 for Bangladesh). Village names only after a native speaker from the reach checks them. | 1 day | A native speaker checks 30 random stretches; ≥ 28 are right |
| **U2** | **Bangla one-page brief per union**, built as a browser print page with Noto Sans Bengali, then saved to PDF (the current PDF library can't join Bangla letters correctly). It lists that union's stretches from the top 20, with the reason, the date and the safety line. | 3 days | Printed on a cheap printer; a native speaker reads it in 30 s; nothing cut off |
| **U3** | Plain labels: **"সবচেয়ে বেশি ঝুঁকি / Highest"** = Warning-eligible (the 2022-calibrated level with ≥ 50% precision); **"নজরে রাখুন / Watch"** = rest of the top 20. No LOW. | 0.5 day | 5 people pick the highest-risk place in under 10 s |
| **U4** | Phone-first **`/today`** screen: pick a union once (remembered) → its places → tap for the reason → **"Print / share PDF"**. Dashboard tabs renamed to questions: "Where first?", "Who should I tell?", "Evidence". | 3 days | Loads in under 5 s on a throttled-3G mid-range Android profile (Playwright); works in airplane mode after the first visit |
| **U5** | The Alerts screen names the sender, the approver and the recipients before "Approve" | 0.5 day | 5 people correctly say who receives the warning |
| **U6** | Usability sessions: the 5 calls (Part 7) show the phone screen and the Bangla page | in the calls | Raw times and completions reported for n = 5, no percentages |

**About 8.5 days.**

**Roadmap only, not before WORTEC:** school and market distances (rural map data is patchy), a "match my field report" view,
an all-Bangla interface, per-engineer "my segments" filters.

**Policy question for the calls:** the current rule keeps stretch-level maps with officials, and public views stay at union level (land values).
Whether a community leader should hold the list is a partner decision, not ours.

---

## Part 6 — The booth

### 6.1 Screens: `/discover` (the story), then `/today` (the use)
| # | Screen | Big text (≥ 60 pt) | Button reveals |
|---|---|---|---|
| 1 | Cloudy monsoon camera image | "In the monsoon, satellites can't see the river." | Radar of the same week: both banks visible |
| 2 | One stretch's bank over a year; "vanished" points that came back (chosen by a coded rule) | **"56% comes back"** (wording per F1) | The 6-month window slides: "We only count land still gone six months later." |
| 3 | Three traps side by side | "100 m → 20 m · 38% → 71% · wait six months" | Each panel flips from before to after |
| 4 | Replay, 12 Jul 2023 | **"9 of 20 vs 0 of 20"** | Reveal 5 Aug; footer: "all 65 test dates: 42% vs 4%" |
| 5 | Phone frame showing `/today` for one union | "This is what an upazila officer gets." | The Bangla page appears; "A person approves every warning." |

**All on-screen numbers are read from data files, never typed into the code. Everything works offline.**

### 6.2 The 35-second script
| Time | Say | Do |
|---|---|---|
| 0–4 s | "Monsoon. Camera satellites see cloud. Radar sees through." | Screen 1 → reveal |
| 4–9 s | "But more than half of what radar sees disappear comes back. We only count what stays gone." | Screen 2 → reveal |
| 9–13 s | "We also caught a 100-metre map error and sand that looks like water." | Screen 3 |
| 13–20 s | "Then we tested on years it never saw. Of 20 places flagged, nine really lost land. The usual guess: zero." | Screen 4 → reveal |
| 20–30 s | "This is what an upazila officer gets: their union, in Bangla, on a phone or on paper." | Screen 5; hand over the Bangla page |
| 30–35 s | "A named official approves every warning. Every number is in our ledger. Check any of it." | Hand over Poster 1 |

### 6.3 Recovery scripts
- **Laptop or power fails:** the same script on paper: Poster 1 → Poster 2 → Poster 3 → the Bangla page. Rehearse it as often as the app version.
- **"So it's wrong 58% of the time?"** "Yes. The usual guess is wrong 96% of the time. An officer can't inspect 871 stretches. We give them 20, and nearly half are real."
- **"Is 12 July cherry-picked?"** "It's close to our average. Our best day was 20 of 20, and some days were zero. All 65 days are on this chart." (one click away)
- **Jargon interruption:** "In short, [plain sentence]. Happy to go deep afterwards." Then go back to the script.
- **No wifi:** always demo from the local offline build, never from the deployed URL.

### 6.4 Physical objects on the table
| Object | Content | Spec |
|---|---|---|
| **Poster 1** | The 56% stretch timeline with the 6-month window shaded | A3 portrait, 297×420 mm + 3 mm bleed, 300 dpi PDF, matte laminate; headline ≥ 90 pt, number ≥ 200 pt, body ≥ 18 pt |
| **Poster 2** | Red (before) and blue (camera) bank lines with the gap arrow; 100 m → 20 m; small print: "fixes the map, not the ranking; 90th percentile 499 m" | same |
| **Poster 3** | Radar mask · camera water · camera water + sand; 38% → 71% | same |
| **Bangla brief** | U2 output for one union, 12 Jul 2023 | A4, 30 copies, for judges to take |

**Production:**
- Every object comes from the same data as the screens (`scripts/export_discovery.py --poster`).
- A footer on each gives the source file, team name, Theme, and a QR code to the evidence page (the GitHub README until it's deployed).
- **Printing:** two sets in Bangladesh by 17 Jan, carried in a tube; a PDF on a USB stick plus a Melaka print shop as backup.

---

## Part 7 — People: calls and expert review

### 7.1 Who (send 10 requests by 14 Dec; aim for at least 5 conversations by 10 Jan)
- **Upazila:** the PIO (Project Implementation Officer) or the UNO's office in Kazipur, Chauhali, Bhuapur or Nagarpur;
- **BWDB:** an SDE or XEN in the Sirajganj or Tangail O&M division;
- **NGO:** a programme officer from an NGO confirmed to work in char areas of this reach;
- **Community:** a union parishad member or char elder, reached through a personal contact, never cold.

### 7.2 Call script (Bangla, about 15 minutes, by phone or WhatsApp video)
1. **Consent.** "আমি একটি বিশ্ববিদ্যালয় প্রকল্প নিয়ে আপনার মতামত চাই। আপনার কথা প্রতিযোগিতায় উদ্ধৃত করতে পারি কি? নাম, নাকি শুধু পদবী?"
2. **Phone test (U6).** Share the `/today` link for their union: "Which place should your team visit first?"
   Time it, and note where they get stuck.
3. **Paper test.** Send the Bangla brief: "What does this page tell you to do?"
4. **Main question.** "আগামী বর্ষার আগে আপনি কি এটা ব্যবহার করবেন? কেন, বা কেন নয়?"
5. **Follow-ups.** "What would you need to trust it?" · "Who should receive this page?" · "Is anything on it wrong?" ·
   "Do you use a phone, a laptop or paper for this work?" (This tests the personas.)
6. **What not to say.** Don't promise warnings, money or a pilot.

### 7.3 Capture template (one per call; keep the raw notes)
```
Date | Name (if permitted) | Role, office | Upazila/union | Consent: name+role / role only / none
Device used: phone / laptop / paper     Time to pick first place: __ s   Completed without help: Y/N
Would use before next monsoon: Yes / No / Conditional — exact words (Bangla) + translation
Needs to trust it:            Wrong on the page (stretch IDs):
Strongest quote:              Most critical point:
```
**On the Impact slide:** show the strongest quote **and** the most critical one, labelled "feedback". Never call them users.

### 7.4 Expert review (send by 20 Dec)
- **Who:** BUET Institute of Water and Flood Management first, then CEGIS, then an international Jamuna morphology researcher.
  Check current affiliations before writing.
- **Email:**
  > Subject: 30-minute review request — Sentinel-1 bank retreat on the Jamuna (student project)
  > Dear Professor [Name], we are a university team studying Jamuna bank retreat from Sentinel-1 radar (271 passes, 2015–2025, Kazipur–Chauhali, 871 transects). One result surprised us: 56% of apparent 28-day retreats of 40 m or more are gone six months later, in the dry season as well as the monsoon. We are testing whether this is measurement variability or inundation, using protected stretches as a control. Would you have 30 minutes in the next three weeks to tell us where our method is weakest? Methods, data and code: [GitHub link]. A two-page summary is attached. Thank you, [names, university, contact]

---

## Part 8 — Deck (10 slides, a disclosure line on each)

| # | Slide | Disclosure (small, always visible) |
|---|---|---|
| 1 | The finding sentence; team; Theme | "Advisory decision support; a person approves every warning." |
| 2 | Problem: 50k–200k a year; erosion peaks when cameras are blind | "Displacement figure: RMMRU/Sussex 2013, via press." |
| 3 | Radar sees through cloud (99%-cloud image vs radar, same week) | "One track; a pass usually every 12 days, gaps of 1–2 months." |
| 4 | **56% comes back** (Poster 1 visual) | "One reach; cause per F1: [result]." |
| 5 | Traps: 100 m → 20 m; 38% → 71% | "Fixes the map, not the ranking; 90th percentile 499 m." |
| 6 | Count only what lasts: the 6-month rule | "Strict: it misses some loss on low banks." |
| 7 | Proof: 42.3% vs 4.1%; 9/20 vs 0/20; spatial 36.1% vs 4.8% | "Test years scored once; rules committed in advance." |
| 8 | Four pre-registered tests and their results (F1, F4, F3, F2) | "Any test that failed is shown here." |
| 9 | The officer's tool: phone screen, Bangla page, approval chain; call quotes and times | "Feedback from [n] people; no pilot; no public warning sent." |
| 10 | Next: pilot, second river, paper; ledger QR | "Not built: field validation, gauge data, a second river." |

---

## Part 9 — Delivery (deploy, video, voice)

| Task | Who | When | Done when |
|---|---|---|---|
| Deploy dashboard (Vercel, root `app/`) | Team (needs your account) | 4–6 Jan | `/discover` and `/today` load on a phone over 4G |
| Deploy API (Render, `render.yaml`); set `NADINET_API_URL` on Vercel | Team | 4–6 Jan | `/api/health` ok; an alert draft works when deployed |
| New 3-minute video around Parts 6.1–6.2 (Playwright recorder in `docs/video/source/`) | Build | 4–8 Jan | Captions match the script word for word |
| Voiceover | Team | 8–10 Jan | Audio aligned, 1080p export |
| Bangla warning clip (native speaker from Sirajganj/Tangail; script in `app/public/voices/README.md`) | Team | by 10 Jan | `warning_bangla.mp3` in place; the UI stops saying "missing" |
| Live Twilio test (trial account; verified test phone only) | Team | by 10 Jan | Real SMS and call received, screenshotted, logged |
| YouTube (unlisted) and submission link | Team | by 12 Jan | Plays in an incognito window |

---

## Part 10 — Hostile questions (the 12 that matter)

| Question | Answer |
|---|---|
| "What did you discover?" | "More than half the bank retreat a satellite sees isn't lasting land loss: [F1 wording]. Counting only what lasts is what made the forecast work." |
| "Isn't it a case study?" | "One reach, done carefully, plus a downstream hold-out and an unseen 2026 test [F3 result]. A second river is next, with its own test." |
| "How accurate?" | "Of 20 flagged places, 42% really lost land on years it never saw. The usual guess: 4%." |
| "Wrong 58% of the time?" | "Yes, and the usual guess is wrong 96% of the time. A person checks before anything reaches a family." |
| "Has anyone used it?" | "Not in practice. [n] officials and NGO staff tried the phone screen and the Bangla page: [quote]. A pilot is next." |
| "CEGIS already does this." | "CEGIS gives a yearly forecast before the monsoon. We add a fortnightly update during it. Complement, not replacement." |
| "Why trust the numbers?" | "Rules committed to git before scoring; scored once; a leakage test that catches a planted leak; four pre-registered tests reported whatever they showed." |
| "Terrain correction is textbook." | "Yes. The quick route from the raw archive skips it, and we caught it by checking. That's method, not our discovery." |
| "A 499 m error?" | "That's the 90th percentile: side channels joining the bank. The median is 20 m; 3-pass medians and the 6-month rule handle the jumps." |
| "Labels and features from the same radar: circular?" | "Shared sensor bias is possible; it's our main limitation. Future information is ruled out by test. The protected-stretch control (F1) bounds the noise." |
| "Cherry-picked day?" | "12 July is close to average; the best was 20 of 20; all 65 days are on the chart." |
| "Biggest limitation?" | "One track, one reach, no field truth. The pilot adds ground reports; the method is ready to retest elsewhere." |

---

## Part 11 — Calendar

| Dates | Build (code) | Team (people) | Gate to pass |
|---|---|---|---|
| **Sat 12 – Tue 15 Dec** | Commit F1–F4 protocols; CI workflow; pin Python; U1 union names | Check the theme list; send 10 call requests; find the Bangla speaker | Protocol commit dated before any result |
| **Wed 16 – Sun 20 Dec** | Run **F1** and **F4** (18 Dec); ledger; fix the headline wording; median-error CI; start U2 | Expert email; first calls | F1/F4 in the ledger |
| **Mon 21 – Sun 27 Dec** | U2 Bangla brief, U3 labels; `/discover` screens 1, 2 and 4; export script | Calls; book recording dates | Bangla page passes the print test; `npm run build` green |
| **Mon 28 Dec – Sun 3 Jan** | U4 `/today`, U5 approval chain; `/discover` screens 3 and 5; posters; *F2 if on time* | Calls with usability sessions (U6) | Phone test passes; posters match the screens |
| **Mon 4 – Sun 10 Jan** | New video; literature review; permanence sensitivity; `REPRODUCE.md` | Deploy; voiceover; Bangla clip; Twilio test; calls finished | Live URL on a phone; video captions final |
| **Mon 11 – Sun 17 Jan** | Run **F3** once (15 Jan); ledger; Zenodo DOI; deck | Print 2 poster sets and 30 Bangla pages (17 Jan) | F3 in the ledger, whatever it shows |
| **Mon 18 – Wed 27 Jan** | **Freeze:** bug fixes only | Rehearse the 35-s script and the paper-only script 20+ times; drill Part 10; travel | Every member can give both versions |

**Load check:** about 25 working days of build work in about 25 working days, so there's no slack.

**If late, cut in this order:** F2 → permanence sensitivity → Zenodo → literature review depth → `/discover` screen 3 (use Posters 2/3 instead).

**Never cut:** F1, F4, F3, U1–U3, screens 2 and 4, Poster 1, the calls, deployment.

---

## Part 12 — Risks

| # | Risk | Mitigation |
|---|---|---|
| 1 | A false claim reaches a judge | Parts 2 and 3; a banned-word check in the build; every number read from data files |
| 2 | F1 says "mostly noise" | Use that wording (§1.3). It's still a finding, and a warning to other satellite studies |
| 3 | F3 is weak or negative | Pre-registered; reported on slide 8; the pitch doesn't depend on it |
| 4 | Union names wrong or boundaries outdated | Native-speaker check (U1 test); union level only |
| 5 | Bangla renders wrongly | Browser rendering with Noto Sans Bengali; print test |
| 6 | No calls answered | 10 requests for 5 calls; start 13 Dec; written WhatsApp feedback counts |
| 7 | AWS archive becomes unreadable | Run the exports and F3 data download early; commit exported images |
| 8 | Laptop, power or wifi fails at the booth | Offline build; second device with a screen recording; paper-only script |
| 9 | Theme mismatch | Check by 15 Dec |
| 10 | Overrun | The cut order in Part 11 |

---

## Part 13 — Cut list (decided; don't reopen)
- **Padma 20-segment test:** cut. It can't test a top-20 ranking.
- **Retraining or re-scoring 2023–25:** forbidden.
- **A top 5 per screen:** cut. Not validated; the validated top 20 is grouped by union instead.
- **A LOW label, "the bank will move X m":** cut. Not what the model says.
- **School and market distances, field-report matching, all-Bangla interface:** roadmap.
- **New models or features before WORTEC:** cut.
- **Naming award winners we can't verify:** cut.

---

## Part 14 — What success looks like on 1 Feb 2027
1. A judge repeats the headline sentence back to us.
2. A judge takes the Bangla page and says it makes sense.
3. Every number shown traces to a ledger row.
4. Four pre-registered tests reported, failures included.
5. At least 5 real conversations, with times and quotes.
6. A live URL, a 3-minute video, posters, a Zenodo DOI.

---

## Part 15 — The first three actions
1. **Today:** check the WORTEC 2027 theme list. Send 10 call requests.
2. **By 15 Dec:** write the F1–F4 protocols (Part 4) into `docs/VALIDATION.md` and commit them **before running anything**.
3. **By 15 Dec:** U1, union and upazila names for all 871 stretches.

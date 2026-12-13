# NadiNet: complete final plan for WORTEC 2027

**Version:** 12 Dec 2026 (final, revision 2: usability fixes). **Event:** WORTEC 2027, 28 Jan – 1 Feb 2027, Melaka, Malaysia, university category.
**Scoring:** Creativity 20% · Relevance 20% · Impact 20% · **Clarity 25%** · Prototype 15%.

This file is self-contained and is the one plan the team follows. `WORTEC_2027_PLAN.md` and `ISEF_AUDIT.md` are
background; where they disagree with this file, this file wins. **Exact design values** (pixels, colours, type, states,
paper in mm and pt, QA checks) are in `DESIGN_SPEC.md`: this file wins on scope and dates, and the spec wins on pixels.

**Days available:** 46 (12 Dec → 27 Jan); about 25 working days of build time before the 18 Jan freeze.
**Bangladesh dates that slow things down:** 16 Dec (Victory Day), 25 Dec, 1 Jan, and Fri–Sat weekends.

---

## Part 1 — The idea

### 1.1 In one breath
> **Satellites see riverbanks move through monsoon cloud, but more than half of what they see disappear comes back.
> NadiNet counts only the land that stays gone. That turns a useless signal into a fortnightly list an upazila officer can act on, on a phone or on paper, in Bangla.**

### 1.2 Five layers (at the booth the order is Use → Finding → Proof; see Part 6)
| Layer | What it is | Evidence | Status |
|---|---|---|---|
| **1. Problem** | Erosion displaces 50,000–200,000 people a year in Bangladesh, mostly in the monsoon, when camera satellites see only cloud | RMMRU/Sussex 2013 (context, not ours) | Cited |
| **2. Finding** | 56.4% of apparent 28-day bank retreats ≥ 40 m are gone six months later | `data/labels/labels_all.parquet` (26,099 cases, 2015–2025) | Measured; the **cause** is decided by F1 (18 Dec) |
| **3. Method** | Three traps caught by measuring: the map 100 m off → 20 m; radar judged unfairly 38% → 71%; count only loss that lasts six months | `geolocation_offset.json`, `mask_validation.json`, `docs/VALIDATION.md` | Measured |
| **4. Proof** | Tested once on 2023–25: of the 20 places flagged per date, 42.3% really lost land, against 4.1% for "it eroded recently" | `test_results.json`, claims ledger | Measured |
| **5. Use** | A phone screen that tells an upazila officer where to inspect first; a Bangla brief per union with checked village names; an approved community notice; nothing reaches families without a named official's approval | `src/alerts/`, new U1–U11, timed sessions (Part 7) | Partly built; U1–U11 and sessions to do |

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
| 100 m → 20 m | map shift, then median error after correction | `geolocation_offset.json`, `mask_validation.json` | poster 2, slide 6 |
| 86 m | how much too high the satellite file assumed the ground was (59.9 + 26.6) | `geolocation_offset.json` | spoken explanation only |
| 499 m | 90th-percentile bank error (disclose) | `mask_validation.json` | slide 6 small print, Q&A |
| 38% → 71% | radar vs camera overlap: water only → water + bare sand | `mask_validation.json` | poster 2 inset, slide 6 |
| **42.3% vs 4.1%** | of 20 flagged places that really lost land vs "it eroded recently" | ledger | replay screen, slide 7 |
| "about 8 of every 20" | plain restatement of 42.3% | ledger value | Bangla brief footer, `/today` |
| +38.2 pts (CI +30.6 to +46.7) | the gap, and its uncertainty | ledger | slide 7, Q&A |
| 36.1% vs 4.8% | trained upstream, tested downstream | ledger | slide 7 |
| **9 of 20 vs 0 of 20** | 12 Jul 2023 → 5 Aug 2023, an *ordinary* test day | `predictions/2023-07-12.json` | replay screen, slide 7 |
| 20 of 20 | best test day (6 Jun 2023), said only to prove we didn't cherry-pick | predictions JSON | Q&A only |
| 64 of 65 | test dates where the model was at least as good as the usual guess (lost 1: 5 vs 6) | predictions JSON | Q&A only, once in the ledger |
| 29.6% vs 3.0% | excluding moves > 300 m | `sensitivity_large_events.json` | Q&A |
| ~2 minutes, ~3 h | processing per pass; delay before data appear on AWS (machine-specific) | `timing.json` | "measured on one 4-vCPU machine" |
| F1, F3, F4 results | — | ledger, after each run | slide 8 |
| Session results | median times, completions, ease, would-use | observer sheets (Part 7) | slide 4, Q&A |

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
| "in [n] timed sessions, the median time to find the first place was [X] s" | "easy to use", "usable in 5 minutes" without session results |
| "tested with [n] officials and NGO staff, on past data" | "validated by users", "field-tested" |
| "village names checked by a person from the reach" | any village name that hasn't passed the U1b check |
| "works offline after the first visit (tested)" | "works offline" before the airplane-mode test |
| "when the tool disagrees with the officer, the officer is heard" | "the next update learns from it", "it learns from field reports", "it gets smarter with use" |
| "field reports are what we check it against" | anything saying reports retrain or improve the model |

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

### 4.5 F2: second radar track, 114 ascending (**cut before WORTEC** to fund usability work; kept here so it can be pre-registered later)
- **Prediction, committed before running:** the uncorrected banks shift **east** by 86.5 m / tan(θ of track 114), ±30%; the non-persistence share stays > 50%.
- **Fails if:** the shift is westward, outside ±30%, or the share is ≤ 50%. No retraining.

### 4.6 Supporting science work
| Task | Effort | Output |
|---|---|---|
| Bootstrap CI on the 20 m median error (resampling image pairs) | 0.5 day | `mask_validation.json` gains `bank_error_median_ci` |
| Permanence-rule sensitivity (median and 40th percentile instead of the 25th) | after WORTEC | Supplement table |
| Literature review, about 25 papers (Sentinel-1 bank lines, Jamuna morphology, CEGIS method, inundation vs erosion) | 2 days | `docs/RELATED_WORK.md`; any novelty claim checked against it |
| Reproduce the 56.4% from git | — | `python3 -c "import pandas as pd;L=pd.read_parquet('data/labels/labels_all.parquet');r=L.window_retreat_m>=40;print((r&(L.permanent_retreat_m<40)).sum()/r.sum())"` |

### 4.7 Reproducibility (1.5 days before WORTEC)
1. **CI workflow** (`.github/workflows/ci.yml`):
   - `pytest`;
   - re-derive every forecast metric from the committed features and labels into a **temporary folder** and diff against
     `test_results.json`.

   It must never append to the real `test_runs.log`: a reproduction is not a new score.
2. **Pin Python** to `3.13.16` in both Dockerfiles and `pyproject.toml`.
3. **Zenodo (after WORTEC):** a repo tag, the processed radar windows of the 24 validation and fitting pairs, the S2 scenes, and a product-ID manifest with SHA-256 checksums. This gives a DOI.
4. **`REPRODUCE.md`:** every number → command → tier.
   - **Tier 1:** offline from git.
   - **Tier 2:** needs the public archive.
   - **Not a claim:** timing figures.

---

## Part 5 — Usability track: a decision tool, not a dashboard

### 5.1 What's true today (checked in code, 12 Dec)
- **Dashboard tabs:** "Top 20 / Segment / Alerts".
- **No place names:** stretches are `W-12300` plus a lat/lon.
- **Risk** is a bare %.
- **Nothing in Bangla.**
- **The PDF brief** is English, full of IDs, and hidden at the bottom of the Alerts tab.
- **Never tested** on a phone or a slow network.
- **The approval screen** doesn't name the approver or the recipients.
- **Who uses which device** (phone, laptop, paper) is a guess until the sessions in Part 7 test it.

### 5.2 Design rules (every screen and paper must pass all eight)
1. **One question and one main action per screen.**
2. **Place before number.** Village name (or union + km marker), never a stretch ID first. IDs appear only in small grey text, for engineers.
3. **Bangla first,** with an English toggle. Every Bangla line is proofread by a native speaker from the reach.
   *(The Bangla in this plan is a draft written by Claude and must be proofread.)*
4. **Only the validated ranking:** the top 20, grouped by union, **ranked 1…n within the union**. No top 5, no extra scoring.
5. **Never "LOW", never "safe", never a distance the bank "will" move.** The model gives the chance of losing ≥ 40 m in four weeks, nothing more.
6. **Freshness is visible:** pass date and expected next update. The radar passes every 12 days, with gaps of up to 72 days, so:
   a "stale" banner after 14 days, "very stale" after 24, and **"expired" after 28**, when the 4-week forecast window is over
   and drafting a warning is blocked (DESIGN_SPEC 1.8).
7. **No model numbers on user screens.** One plain skill line only: "In tests on 2023–25, about 8 of every 20 listed places really lost land."
8. **Evidence is a footer link** to `/evidence`, never a tab.

### 5.3 Who gets what
| User | Device (assumed; tested in Part 7) | Gets | Their question |
|---|---|---|---|
| Upazila PIO or committee chair | Phone | `/today`, plus the **official brief** | "Where do I send my team first?" |
| BWDB engineer | Laptop | `/today` wide layout; PDF + CSV export; multi-union filter | "Which stretches in my area need a site visit?" |
| NGO programme officer | Laptop + phone | `/today` with multi-union filter; share link; official brief | "Which communities should my field team visit?" |
| Community leader | Paper, through the union parishad phone (voice clip cut) | The **approved community notice**, only after an official approves a Warning | "Which bank should I warn my neighbours about?" |

**Why the community leader gets a notice and not the list:** the project's rule is that stretch-level risk lists stay with officials, because
they can move land prices, and that public messages go out only after approval. The community notice is the approved message
in printable form. Whether leaders should also see the raw list is asked in the sessions, not decided by us.

### 5.4 Screens (text mockups)

**Screen A: `/today` ("Where first?"), phone layout.**
Headline (≤ 15 words): **"এই দুই সপ্তাহে আগে কোথায় যাবেন — [ইউনিয়ন]"** / "Where to inspect first this fortnight — [Union]"
```
┌────────────────────────────────────┐
│ নদীনেট · [উপজেলা]          বাংলা|EN │
│ এই দুই সপ্তাহে আগে কোথায় যাবেন            │
│ [ইউনিয়ন ▾]                          │
│ স্যাটেলাইট ছবি: ১২ জুলাই ২০২৩         │
│ পরের আপডেট: ~২৪ জুলাই               │
├────────────────────────────────────┤
│ ১  [গ্রাম], পশ্চিম তীর  ● সবচেয়ে বেশি ঝুঁকি │
│    গত ৪ সপ্তাহে তীর ৩০ মিটার সরেছে   │
│ ২  [গ্রাম], পূর্ব তীর    ○ নজরে রাখুন  │
│    …                               │
├────────────────────────────────────┤
│  simple line map: two bank lines,  │
│  numbered pins 1…n for this union  │
├────────────────────────────────────┤
│ [প্রিন্ট / শেয়ার]   [মাঠের খবর দিন]    │
│ তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ।       │
│ প্রমাণ →                            │
└────────────────────────────────────┘
```
- **On the phone the list comes before the map,** so place 1 is visible without scrolling (DESIGN_SPEC 2.1.1).
- **Tapping a row** opens an inline sheet: all reasons, a 12-month bank sparkline (this replaces the old Segment tab), and buttons
  **"সতর্কবার্তার খসড়া"** (Warning-eligible only) and **"মাঠের খবর"** (field check).
- **Laptop layout:** list and map side by side, plus **PDF / CSV export**, a **multi-union select**, and a **share link**
  (`/today?u=<unions>&d=<date>`).

**Screen B: "Who should I tell?" (draft → approval).**
Headline: **"সতর্কবার্তার খসড়া — [গ্রাম]"** / "Draft warning for [village]"
```
SMS text (editable, Bangla)                  [voice clip ▶]
Drafted by:      you ([role])
Must approve:    [UNO / PIO of this upazila]     ← per-union role list
Will reach:      registered households and volunteers in [union]
Status:  ● Draft → ○ Sent for approval → ○ Approved → ○ Sent
[অনুমোদনের জন্য পাঠান]
```
- The roles come from a per-union contact table filled **only with partners' consent**. In the demo, roles show without phone numbers.

**Screen C: Field check** (small; build only if on time, see U9).
Each listed place gets three buttons, **ভাঙছে / স্থির / যেতে পারিনি** (eroding / stable / couldn't reach), plus an optional note.
Reports are saved on the phone offline, synced when online, and exported as CSV.
**They don't change the model before WORTEC.** They're the start of the ground truth the project lacks.

**Analyst view:** the existing `/dashboard` stays for experts and judges, but the Segment tab goes (history opens inline) and
Evidence becomes a footer link.

### 5.5 Paper outputs

**Output 1: Official brief** (A4, Bangla, one union per page). This is the officer's working document; the judges' copies are secondary.
```
┌──────────────────────────────────────────────────────────┐
│ নদীনেট — [ইউনিয়ন], [উপজেলা]                                │
│ স্যাটেলাইট ছবি: [তারিখ] · পরের আপডেট: ~[তারিখ]                 │
│                                                          │
│ এই দুই সপ্তাহে আগে এই জায়গাগুলো পরিদর্শন করুন                       │
│                                                          │
│ [simple line map of this union's bank, pins 1…n]          │
│                                                          │
│ #  জায়গা              তীর     ঝুঁকি            কারণ        ফল   │
│ ১  [গ্রাম] / কিমি ১২.৪  পশ্চিম  সবচেয়ে বেশি   …       ☐ভাঙছে ☐স্থির │
│ ২  …                                                     │
│                                                          │
│ পরিদর্শনের ফল [তারিখ]-এর মধ্যে জানান: [QR → মাঠের খবর] / [ফোন] │
│ তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ।                              │
│ জনসাধারণের কাছে সতর্কবার্তা যায় শুধু অনুমোদিত কর্মকর্তার মাধ্যমে।   │
│ পরীক্ষায় (২০২৩–২৫) তালিকার প্রতি ২০টির মধ্যে গড়ে প্রায় ৮টিতে     │
│ সত্যিই ভাঙন হয়েছে।                     [QR → এই তালিকা অনলাইনে] │
└──────────────────────────────────────────────────────────┘
```
- It's regenerated automatically after every radar pass.
- It prints "এই তালিকা {n} দিন পুরনো" ("this list is n days old") if printed more than 14 days after the pass, boxed after 24 days.
  After 28 days it **refuses to generate**, because the forecast window is over (DESIGN_SPEC 1.8, 3.2).

**Output 2: Approved community notice** (A4 only: shrinking to A5 would push the text below the 13 pt Bangla minimum; Bangla, large type, pictures). It exists **only after an official approves a Warning.**
```
┌──────────────────────────────────────────┐
│   [গ্রাম]-এর নদীতীরে ভাঙনের ঝুঁকি বেশি          │
│                                          │
│   [drawing: river, bank, village, marked  │
│    stretch]                               │
│                                          │
│   [picture] মালামাল ও গবাদিপশু সরানোর প্রস্তুতি নিন │
│   [picture] তীরের কিনারা থেকে দূরে থাকুন          │
│   [picture] ইউনিয়ন পরিষদের নির্দেশনা মেনে চলুন   │
│                                          │
│   অনুমোদন: [পদবী], [তারিখ]                    │
│   শুনতে: [QR] বা [ফোন নম্বর]   ← recorded clip │
│   ভাঙন দেখলে জানান: [ইউপি অফিসের ফোন]           │
│   অন্য জায়গাও ভাঙতে পারে — তীরের কাছে সাবধান থাকুন। │
└──────────────────────────────────────────┘
```
- **No percentages, no model talk.**
- **The last line isn't "তালিকায় না থাকার মানে এই নয় যে জায়গাটি নিরাপদ"**, because the community never sees a list. It says "other places can erode too; take care near the bank". (Draft; needs proofreading.)
- **Feedback goes through the union parishad phone.** There's no anonymous web form: it's easier for people with low literacy, and it keeps a person in the loop.

### 5.6 Fixes
| # | Fix | Build days | Test that proves it |
|---|---|---|---|
| **U1** | Union and upazila name for all 871 stretches (geoBoundaries ADM4) | 0.5 | A native speaker checks 30 random stretches; ≥ 28 are right |
| **U1b** | **Village names as distance ranges along each bank** (e.g. "W 12.0–13.4 km: [village]"). A native speaker from the reach labels them on a map, starting with the 165 stretches that appear on ≥ 5 dates (173 before the export matched the scored ranking, 12 Dec 2026); a second person checks | 0.5 build + about 2 team days | The second checker agrees on ≥ 36 of 40 random ranges. **Unchecked ranges print "[union], km 12.4", never a guessed name** |
| **U2** | Official brief (5.5, Output 1), browser-rendered with Noto Sans Bengali | 3 | Round 0 paper test (Part 7) |
| **U3** | Labels "সবচেয়ে বেশি ঝুঁকি / Highest" (Warning-eligible) and "নজরে রাখুন / Watch" (rest of the top 20) | 0.5 | Task T1 in the sessions |
| **U4** | `/today`: phone and laptop layouts, rank within union, inline history, freshness banner, offline after the first visit. Built as **static HTML pages** (no framework, system Bangla font): the current Next.js pages ship 87.6–263 KB of JS (measured) | 3 (+ the 0.5-day prototype, which becomes its first half) | Place 1 on screen ≤ 3 s on a 3G profile and ≤ 5 s on slow 3G; first visit ≤ 36 KB (DESIGN_SPEC P1–P2); full journey in airplane mode; tasks T1–T3 |
| **U5** | Screen B approval chain with roles per union | 0.5 | Task T4 |
| **U7** | Community notice (5.5, Output 2), approval-gated | 1 | Task T6 |
| **U8** | PDF + CSV export, multi-union select, share link | 1 | Task T3; an NGO participant shares to a second phone |
| **U9** | Field check (Screen C) | 1.5 | Task T7. **Build only if U1–U8 are done by 3 Jan** |
| **U10** | Remove the Segment tab (history inline); Evidence becomes a footer link | 0.5 | No user ever lands on a page with only charts |
| ~~**U11**~~ | **Cut from scope 13 Dec 2026** with the voice clip. The notice's QR opens /today instead | — | — |

**About 12.75 build days.** The cost is paid for by cuts listed in Part 13 (F2, Zenodo, permanence sensitivity, Poster 3 merged).

### 5.7 Usability targets (n is small; report every participant's raw result)
| Metric | Target | Measured by |
|---|---|---|
| Time to first decision (open → names the first place, T1) | median < 60 s | Stopwatch, phone |
| Time to action (open → warning drafted, with approver and recipients stated: T1→T4) | median < 5 min | Stopwatch |
| Completion without help | ≥ 4 of 5 participants on each of T1–T5 | Observer sheet |
| Errors (a wrong action taken) | ≤ 1 of 5 per task | Observer sheet |
| Ease rating | median ≥ 4 on a 1–5 scale | After the session |
| Would use before next monsoon | ≥ 4 of 5 say "yes" or "yes, if…" | After the session, with the reason |

### 5.8 Usability claims: earned only by passing tests
| Claim | Earned when | If it fails |
|---|---|---|
| "An officer finds where to go first in under a minute" | T1 median < 60 s in round 2 | Say the measured time, or don't mention time |
| "Works on a phone" | T1–T3 completed on participants' own phones, and the 3G load test passes | Fix before WORTEC, or say "tested on laptop only" |
| "Works offline" | Full journey in airplane mode after the first visit | Don't claim it |
| "Printable, in Bangla" | Round 0 paper test passes | Rewrite and retest |
| "Village names" | U1b check passes for the ranges used | Print union + km only |
| "Officials found it useful" | ≥ 4 of 5 "yes / yes, if…" | Quote what they actually said, including "no" |
| "Trusted" | Never claimed. Trust comes from a pilot | — |

---

## Part 6 — The booth: a person first, then the proof

### 6.1 What's on the table
- **A real Android phone** running `/today` offline, for the judge to hold and tap.
- **The laptop** with `/discover` (only two screens are needed now: the 56% and the replay).
- **The official brief:** 30 copies, one union, 12 Jul 2023 data.
- **The community notice:** 10 copies, marked "example of an approved warning, past data".
- **Poster 1** (56%) and **Poster 2** (map 100 m → 20 m, with the sand overlap 38% → 71% as an inset).

### 6.2 The 45-second script (tool first, honesty, then proof)
| Time | Say | Do |
|---|---|---|
| 0–6 s | "Every monsoon, an upazila officer on the Jamuna has to decide which riverbanks to check first, while clouds hide the river from ordinary satellites." | Card with the role. **A photo only of a real session participant who gave consent; never a stock or invented person.** |
| 6–16 s | "This is what we give them: their union, in Bangla. They open it and, in our tests, know where to send the team in [X] seconds." | Hand the judge the phone: `/today` → tap place 1 → reason. **[X] = the round-2 median; if not measured, or `FALLBACK: ACTIVE`, say "They open it and see where to send the team first."** |
| 16–23 s | "They print it, and the team goes. When it's serious, a warning is drafted, and nothing reaches families until a named official approves it." | The official brief into the judge's hand → the approval chain (Dashboard → Warnings, "Who does what") → the community notice |
| **23–28 s** | **Honesty moment:** "It will be wrong, often. When the tool disagrees with the officer, the officer is heard." | Look at the judge, not the screen. No slide. |
| 28–36 s | "Why trust the list? Because more than half of what satellites see the river take comes back. We only count what stays gone." | Laptop: **press 1 at 28 s** → the 56% sequence (2.3 s). Wording per F1 (`docs/FINAL_GOAL.md`) |
| 36–42 s | "Tested on years it never saw: on an ordinary day, nine of its twenty places really lost land. The usual guess: zero." | **Press 2 at 36 s** → `/discover/2`; **press 3 at 37.5 s** → the replay (counters at about 39.6 s) |
| 42–45 s | "Not a dashboard. A decision tool, and a person decides." | Point to the community notice |

**What the honesty moment means, and what it must never claim.**
- **"The officer is heard"** is true in the build: the list is only where to inspect first, and no warning leaves without a named official's approval (`src/alerts/send_alert.py`, U5 chain).
- **Never say** "the next update learns from it", "it learns from field reports" or "it gets smarter with use". A field report doesn't change the model. The model changes only when it is retrained and tested again, and the 2023–25 test years stay scored once.
- **The true version, for Q&A only:** "Field reports are the ground truth we check it against. They don't retrain it." Until Screen C (`/field-check`) is built and used, add: "We haven't collected any yet."

### 6.3 Recovery scripts
- **The phone fails:** use the laptop's `/today` in phone width.
- **The laptop fails:** Poster 1 → Poster 2 → the official brief → the notice. Rehearse this version as often as the app version.
- **"So it's wrong 58% of the time?"** "Yes. The usual guess is wrong 96% of the time. An officer can't check 871 stretches; we give them a short list, and nearly half are real."
- **"Does it learn from the officers' reports?"** "Not by itself. Field reports are the ground truth we check it against; the model changes only when we retrain it and test it again. We haven't collected any reports yet."
- **"Is 12 July cherry-picked?"** "It's close to our average. The best day was 20 of 20, and some days were zero. All 65 days are on this chart."
- **"Did real officers use it?"** "[n] tried it in timed sessions: [median time], [completions], and here is the most critical thing one said: [quote]. No pilot yet."
- **Jargon interruption:** "In short, [plain sentence]. Happy to go deeper afterwards." Then go back to the script.
- **No wifi:** never demo from the deployed URL. Everything runs offline.

### 6.4 Print specs
- **Posters:** A3 portrait, 297×420 mm + 3 mm bleed, 300 dpi PDF, matte laminate; headline ≥ 90 pt, number ≥ 200 pt, body ≥ 18 pt.
  A footer gives the source file, the team, the Theme, and a QR code to `/evidence`.
- **Briefs and notices:** printed on an ordinary office laser printer (that's the point), not a print shop.
- **Production:** everything comes from the same data as the screens (`scripts/export_discovery.py --poster`; the brief and notice from the U2/U7 print pages).
- **When:** two sets printed by 17 Jan and carried in a tube, plus PDFs on a USB stick.

---

## Part 7 — People: usability sessions, feedback, expert

### 7.1 Two different things, kept separate
| | **Usability session** | **Feedback call** |
|---|---|---|
| Purpose | Watch a person do real tasks; time them; record where they get stuck | Hear opinions: "would you use it, what would you need to trust it" |
| Counts as evidence for | The usability claims in 5.8 | Quotes on slide 4 and in Q&A, labelled "feedback" |
| Format | In person where possible (a Sirajganj field day), otherwise video with screen share; the participant's own phone | Phone or WhatsApp |
| Length | 30–40 min | 10–15 min |

### 7.2 Recruiting (send 12 requests by 14 Dec; target 5–8 sessions + any number of calls)
- **Officials:** a PIO or the UNO's office (Kazipur, Chauhali, Bhuapur, Nagarpur), and a union parishad member. Aim for 2–3 sessions.
- **BWDB:** an SDE or XEN, Sirajganj or Tangail O&M. Aim for 1 session.
- **NGO:** a programme officer from an NGO confirmed to work in chars of this reach. Aim for 1–2 sessions.
- **Community:** a char resident or elder, through a personal contact. Aim for 1–2 sessions, **notice task (T6) only**.
- **Native speakers:** two from the reach: one labels village ranges (U1b), one checks them and proofreads all Bangla.

### 7.3 Session protocol (same script every time, read in Bangla)
**Before the session:**
- Read the consent form: student project; **past data (July 2023)**; nothing will be sent to anyone.
- Recording, name and photo only with explicit consent. Otherwise record the role only.
- The observer writes; the facilitator reads the tasks and doesn't help unless the participant has been stuck for more than 60 s. That task is then marked "assisted".
- Ask the participant to think aloud.

**Tasks:**
| Task | Read aloud | Success means |
|---|---|---|
| T1 | "Open this link. Which place should your team inspect first?" | Names their union's place 1 (timed from open) |
| T2 | "Why is it on the list?" | States the reason in their own words |
| T3 | "Send this list to your team, or print it." | PDF opened or shared |
| T4 | "This place is serious. Prepare a warning. Who must approve it, and who will receive it?" | Draft made; approver and recipients stated correctly |
| T5 | (official brief on paper) "What does this page ask you to do, and by when?" | Inspect the listed places; report by the date |
| T6 | (community notice; community participants only) "What does this paper tell you to do?" | Names the village and at least one action |
| T7 | (if U9 is built) "Record that place 1 was stable." | Saved |

**After the tasks:**
- Ease rating, 1–5.
- "আগামী বর্ষার আগে আপনি কি এটা ব্যবহার করবেন? কেন, বা কেন নয়?"
- "What would you need to trust it?" · "Which device do you really use for this work?" · "Should community leaders see this list, or only approved notices?"

**Observer sheet (one per session):**
```
Session # | date | mode (in person / video) | role | device (own / provided, model) | consent: name / role only / photo
T1 time __ s  result ✓/assisted/✗  stuck at: ______
T2 … T7 same
Errors (wrong action, where): ______
Ease 1–5: __  Would use: yes / yes-if / no — exact words (Bangla + translation)
Biggest problem seen: ______        Strongest quote: ______
```

**Rounds (test → fix → retest):**
- **Round 0, 27–29 Dec:** paper only. The official brief is printed on a cheap printer; 2 native speakers do T5. Fix the wording.
- **Round 1, 2–3 Jan:** 2–3 sessions on U2–U5. Fix everything seen by 6 Jan.
- **Round 2, 7–10 Jan:** 3–5 sessions, including a Sirajganj field day. **These results are what the claims in 5.8 rest on.**

### 7.4 Feedback calls (anyone who can't do a session)
- Consent first.
- Send the official brief and the `/today` link.
- Ask the after-session questions above.
- Record using the same sheet, with tasks left blank.
- On slides, show the strongest quote **and** the most critical one, labelled "feedback".

### 7.5 Expert review (send by 20 Dec)
- **Who:** BUET Institute of Water and Flood Management first, then CEGIS. Check affiliations first.
- **Email:**
  > Subject: 30-minute review request — Sentinel-1 bank retreat on the Jamuna (student project)
  > Dear Professor [Name], we are a university team studying Jamuna bank retreat from Sentinel-1 radar (271 passes, 2015–2025, Kazipur–Chauhali, 871 transects). One result surprised us: 56% of apparent 28-day retreats of 40 m or more are gone six months later, in the dry season as well as the monsoon. We are testing whether this is measurement variability or inundation, using protected stretches as a control. Would you have 30 minutes in the next three weeks to tell us where our method is weakest? Methods, data and code: [GitHub link]. A two-page summary is attached. Thank you, [names, university, contact]

---

## Part 8 — Deck (10 slides: person first, then proof)

| # | Slide | Disclosure (small, always visible) |
|---|---|---|
| 1 | Title: the finding sentence; team; Theme | "Advisory decision support; a person approves every warning." |
| 2 | The officer's decision: 871 stretches, 20 minutes, a river hidden by cloud; 50k–200k people a year | "Displacement figure: RMMRU/Sussex 2013." |
| 3 | The tool: phone screen, official brief, community notice | "Past data (2023) shown; not yet used in a real monsoon." |
| 4 | Usability results: n sessions, median time to first decision, completions, ease, the strongest and most critical quote | "n = [n]; raw results per person in the appendix." |
| 5 | Why trust the list: **56% comes back**; we count only what lasts | "One reach; cause per F1: [result]." |
| 6 | Traps caught by measuring: map 100 m → 20 m; radar judged fairly 38% → 71% | "Fixes the map, not the ranking; 90th percentile 499 m." |
| 7 | Proof: 42.3% vs 4.1%; 9/20 vs 0/20; downstream 36.1% vs 4.8% | "Test years scored once; rules committed in advance." |
| 8 | Pre-registered tests F1, F4, F3, F5, with results (F4 run 13 Dec 2026: persistence no better than a random pick; model +36.8 pts over random) | "Any test that failed or wasn't run is shown here." |
| 9 | A person decides: the approval chain; what we refuse to do (no LOW, no "safe", no automatic warnings) | "No public warning has been sent." |
| 10 | Next: pilot with field checks, second river, paper; ledger QR | "Not built: field validation, gauge data, a second river." |

---

## Part 9 — Delivery (deploy, video, voice)

| Task | Who | When | Done when |
|---|---|---|---|
| Deploy dashboard (Vercel, root `app/`) | Team (needs your account) | 4–6 Jan | `/discover` and `/today` load on a phone over 4G |
| Deploy API (Render, `render.yaml`); set `NADINET_API_URL` on Vercel | Team | 4–6 Jan | `/api/health` ok; an alert draft works when deployed |
| New 3-minute video around Parts 6.1–6.2 (Playwright recorder in `docs/video/source/`) | Build | 4–8 Jan | Captions match the script word for word |
| Voiceover | Team | 8–10 Jan | Audio aligned, 1080p export |
| ~~Bangla warning clip~~ **Cut from scope 13 Dec 2026** (with U11, the audio link). The community notice reaches families through the union parishad phone; its QR opens /today | — | — | — |
| Live Twilio test (trial account; verified test phone only) | Team | by 10 Jan | Real SMS and call received, screenshotted, logged |
| YouTube (unlisted) and submission link | Team | by 12 Jan | Plays in an incognito window |

---

## Part 10 — Hostile questions (the ones that matter)

| Question | Answer |
|---|---|
| "What did you discover?" | "More than half the bank retreat a satellite sees isn't lasting land loss: [F1 wording]. Counting only what lasts is what made the forecast work." |
| "Isn't it a case study?" | "One reach, done carefully, plus a downstream hold-out and an unseen 2026 test [F3 result]. A second river is next, with its own test." |
| "How accurate?" | "Of 20 flagged places, 42% really lost land on years it never saw. The usual guess: 4%." |
| "Wrong 58% of the time?" | "Yes, and the usual guess is wrong 96% of the time. A person checks before anything reaches a family." |
| "Has anyone used it?" | "Not in a real monsoon. [n] officials and NGO staff did timed sessions on past data: median [X] s to find where to go first, [k] of [n] without help. The most critical thing one said: [quote]. A pilot is next." |
| "Why use this instead of CEGIS's yearly map?" | "Don't replace it. CEGIS says where erosion is likely this year; we say where to look first this fortnight, on the officer's phone." |
| "Why not give the community the whole list?" | "Stretch-level lists can move land prices, so the list stays with officials and the community gets an approved notice. We asked officials whether that's right: [answer]." |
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
| **Sat 12 – Tue 15 Dec** | Commit F1/F3/F4 protocols; CI; pin Python; U1 union names; village-range sheet template | Check the theme list; 12 session requests; recruit 2 native speakers; Bangla consent form | Protocol commit dated before any result |
| **Wed 16 – Sun 20 Dec** | **Clickable prototype** (static HTML, 12 Jul 2023 data) 16–17 Dec; run **F1** and **F4** (18 Dec); ledger; fix the headline wording; median-error CI; start U2 | Village ranges labelled (frequent stretches first); expert email; **Round P: 3-user prototype test, 19–20 Dec** (DESIGN_SPEC Part 6) | F1/F4 in the ledger; Round P results logged and DESIGN_SPEC at v1.1 **before U4 code starts on 21 Dec** |
| **Mon 21 – Sun 27 Dec** | U2 official brief; U3 labels; U1b import village names; U10 tab clean-up; start U4 | Second-person village check; Bangla proofreading; **Round 0 paper test, 27 Dec** | Paper test passes (T5 by 2 native speakers) |
| **Mon 28 Dec – Sun 3 Jan** | U4 `/today` (phone, laptop, offline); U5; U7 community notice; U8 export/share; `/discover` 56% and replay screens | **Round 1 sessions, 2–3 Jan** | 3G and offline tests pass; round 1 sheets complete |
| **Mon 4 – Sun 10 Jan** | Round-1 fixes (by 6 Jan); U9 if on time; video; literature review (2 days); `REPRODUCE.md`; posters | **Round 2 sessions, 7–10 Jan** (Sirajganj field day); deploy; voiceover; Bangla clip; Twilio test | Round 2 results vs targets in 5.7, logged |
| **Mon 11 – Sun 17 Jan** | Run **F3** once (15 Jan); ledger; `src/claims.py` additions; deck; final screenshots | Print posters, 30 briefs, 10 notices (17 Jan) | F3 in the ledger, whatever it shows |
| **Mon 18 – Wed 27 Jan** | **Freeze:** bug fixes only | Rehearse the 45-s script and the paper-only script 20+ times; drill Part 10; travel | Every member can give both versions |

**Load check:** about 25 build days in about 25 working days. It fits only because of the cuts in Part 13.

**If late, cut in this order:** U9 field check → literature review depth → U11 audio link → `/discover` (show the replay inside the existing demo page).

**Never cut:** F1, F4, F3; U1, U1b (for the places shown), U2, U3, U4, U5, U7; rounds 0, 1 and 2 (at least 5 sessions in total); Poster 1; deployment.

---

## Part 12 — Risks

| # | Risk | Mitigation |
|---|---|---|
| 1 | A false claim reaches a judge | Parts 2, 3 and 5.8; a banned-word check in the build; every number read from data files |
| 2 | F1 says "mostly noise" | Use that wording (§1.3). It's still a finding |
| 3 | F3 is weak or negative | Pre-registered; shown on slide 8 |
| 4 | **A wrong village name on paper** | U1b two-person check; unchecked ranges print union + km only |
| 5 | **Bangla errors** (this plan's Bangla is a draft) | A native-speaker proofread before round 0; fixes after rounds 0 and 1 |
| 6 | **Not enough session participants** | 12 requests for 5–8 sessions; video sessions allowed; at least 5 in total, or report the real n |
| 7 | **Sessions show the tool is hard to use** | That's what rounds 1 → 2 are for. If round 2 still fails, report the times honestly and show the fix plan |
| 8 | Community notice misread as a public risk map | Approval-gated only; marked "example, past data" at the booth |
| 9 | AWS archive unreadable | Download the 2026 data and exports early; commit exported images |
| 10 | Laptop, phone or wifi fails at the booth | Offline build on both devices; the paper-only script |

---

## Part 13 — Cut list (decided; don't reopen)
- **Cut to fund usability work:**
  - F2 (track 114);
  - the Zenodo DOI (after WORTEC);
  - the permanence-rule sensitivity (after WORTEC);
  - Poster 3 (merged into Poster 2);
  - `/discover` reduced to 2 screens.
- **Science:** the Padma 20-segment test; retraining or re-scoring 2023–25; new models or features.
- **Not what the model says:** a top 5 per screen, a LOW label, "the bank will move X m".
- **Unvalidated:** a "site-visit priority" score that mixes risk with infrastructure distance. It would replace the validated ranking with an untested one.
- **Version sprawl:** a third, NGO-specific brief. The official brief plus a share link covers it.
- **An anonymous public feedback form:** feedback goes through the union parishad phone instead.
- **Stock or invented people** in the demo or deck.
- **Roadmap:** school and market distances, field-report matching dashboards, an all-Bangla analyst view.
- **Unverifiable:** naming award winners we can't check.

---

## Part 14 — What success looks like on 1 Feb 2027
1. A judge holds the phone, finds place 1, and takes the Bangla brief.
2. A judge repeats the headline sentence back to us.
3. Usability: at least 5 timed sessions, results reported against the targets in 5.7, including misses.
4. Every number shown traces to a ledger row or a session sheet.
5. Three pre-registered tests reported (F1, F4, F3), failures included.
6. A live URL, a 3-minute video, two posters, two printed paper outputs.

---

## Part 15 — The first actions
1. **Today (team):** check the WORTEC 2027 theme list; send 12 session requests; find 2 native speakers from the reach.
2. **By 15 Dec (build):** write the F1, F3 and F4 protocols into `docs/VALIDATION.md` and commit them **before running anything**.
3. **By 15 Dec (build):** U1, union and upazila names for all 871 stretches, plus the village-range sheet for the native speaker.
4. **By 15 Dec (team):** a one-page Bangla consent form for the sessions.

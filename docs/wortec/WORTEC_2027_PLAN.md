# NADINET INVINCIBLE PROTOCOL: WORTEC 2027 — DISCOVERY-OR-NOTHING, PLAIN-LANGUAGE-OR-NOTHING, MOMENT-OR-NOTHING

Written 12 Dec 2026, 47 days before WORTEC 2027 (28 Jan – 1 Feb 2027, Melaka).
Every number below was checked against `data/processed/metrics/*.json`, `docs/CLAIMS_LEDGER.md`
or the exported predictions in `app/public/data/predictions/`. Numbers marked **[ledger-pending]**
are measured, but they are not in the claims ledger yet. They must be added through `python -m src.claims`
before they appear on a slide, a poster or a screen.

---

## 0. READ THIS FIRST: the brief has six factual errors

These errors are in the "locked" state and in the pitch. A hostile judge who knows radar or statistics would catch
every one, and any one of them sinks the "honest numbers" story the whole project stands on.

| # | The brief says | What the repo measured | Fix |
|---|---|---|---|
| 1 | "It assumed the land was above sea level. **It is below.**" / "The banks are about 26 m below [sea level]." | False. The Jamuna floodplain is above sea level. The radar file's built-in geometry put the ground about **60 m above the GPS reference surface (the ellipsoid)**. The true height on that surface is about **−27 m**, because in Bangladesh sea level itself sits tens of metres below the ellipsoid (`geolocation_offset.json`: GCP height 59.9 m, fitted H −26.6 m). | Say: **"The satellite file assumed the ground was about 86 metres higher than it really is. Radar looks sideways, so that pushed every bank about 100 metres west."** (59.9 + 26.6 = 86.5 m.) |
| 2 | "12 July 2023 (**worst monsoon day**)" | False. On 12 Jul 2023, 26 segments lost land. On 6 Jun 2023, 185 did, and the model scored 20/20 that day. 12 July is an **average** day: 9/20 = 45%, against a 42.3% mean. | That's *better*. Say: **"We show you an ordinary day, not our best one."** Never say "worst". |
| 3 | "Catches **9 of the 20 worst erosion spots**" | False. 26 segments eroded that day. Of the **20 the model flagged, 9** really lost land; persistence got 0 of 20. | Say: **"Of the 20 places it flagged, 9 really lost land. The usual guess: zero."** |
| 4 | "If the data has a 100 m shift, the forecast is wrong by 100 m. We fixed it and **the forecast improved**." | Not measured, and our own METHODOLOGY says the opposite: a constant shift **cancels out** when you subtract bank positions over time. The geolocation fix makes the **map** right (the right village gets named). It didn't make the ranking better. No "before the fixes" model was ever scored. | Drop the causal claim. Say: **"Fix 1 puts the warning on the right village. Fix 2 makes our accuracy check honest. Fix 3 stops us training on floods."** |
| 5 | "Dry sand… **so the banks were being drawn in the wrong place**" | Not quite. The radar bank line (where vegetated land starts) was right all along. What was wrong was the **yardstick**: comparing radar to optical *open water* scored 38% overlap. Comparing it to water + bare sand (which is what radar actually sees) scored **71%** (`mask_validation.json`). | Say: **"Radar can't tell dry sand from water. Judge it against water alone and it looks broken. Judge it fairly and it matches 71%."** |
| 6 | "The existing data was lying" / "**nobody had measured**" / "the **old** labels" | Two of the three traps were in **our own first version**, not in someone else's data. Terrain correction is standard practice in radar processing; sand–water confusion in C-band radar is well known. A remote-sensing judge will say "that's textbook." | Frame them as **"three traps the river sets for satellites, which we caught by measuring, including in our own first version."** That's honest, and it's still a story. |

**Also banned:** the claims ledger already forbids "world-first", "Newton-level", "100% works" and "unbreakable". Add
"invincible", "nobody had measured" and "the data was lying" to that list for anything a judge sees. Keep them in the team room.

**The corrected core insight:**
> *Satellites don't lie, but the river fools them in three ways. We measured each trap on the Jamuna, fixed it, and only then tested the forecast on three years it had never seen.*

**The one sentence a judge should remember:** **"Before you trust a forecast, check what it was graded against."**

---

> **Update 12 Dec 2026 (see `ISEF_AUDIT.md`):** 56% of apparent 28-day retreats ≥ 40 m are gone six months later, but the share is 54% in the dry season vs 61% in the monsoon. So Trap 3 is not mostly flooding; much of it may be tracing flicker. Don't call Trap 3 "floods look like erosion" on any screen or poster until test F1 has run.

## A. The Discovery Layout (Fix 1, top priority, 5 build days)

New route **`/discover`**, which becomes the landing page. The current landing page moves to `/about-radar` and the dashboard stays
as it is. Full-screen, one screen at a time. Arrow keys, space and click all move forward; `R` resets. It works offline from
`app/public/data/discover/*.json` and `*.webp`, with no backend.

Every screen follows the same pattern:
- one **headline number or statement** set at ≥ 60 pt (about 80 px at 1080p);
- one **before/after visual**;
- one **advance button**;
- a small **"See the evidence →"** link to the exact ledger row or metrics file.

| Screen | Visual (all derived from the same public archive) | Headline (≥ 60 pt) | Advance button → reveal |
|---|---|---|---|
| **1 · The River** | Full-bleed cloudy Sentinel-2 monsoon scene (existing `wow/s2.webp`, with its cloud % and date printed on it) | "In the monsoon, satellites can't see the river." Subline: "50,000–200,000 people in Bangladesh lose their homes to river erosion every year." (RMMRU/Sussex 2013, cited on screen) | **"Radar sees through cloud →"** wipes to the radar image of the same week (existing `wow/s1.webp`) |
| **2 · Trap 1: the map was 100 m off** | One stretch where both banks are visible. Radar bank line **before** correction (red), optical bank line (blue), and an arrow between them labelled "100 m" | **"100 metres off"** Subline: "The satellite file assumed the ground was 86 m higher than it is. Radar looks sideways, so every bank slid west." | **"Fix the height →"** animates the red line onto the blue one. New number: **"20 m"** (median, 7,912 checks, 16 independent image pairs) |
| **3 · Trap 2: sand looks like water** | Dry-season pair, three panels: radar "water" mask · optical open water · optical water + bare sand | **"38% → 71%"** Subline: "Radar can't tell dry sand from water. Check it against water alone and it looks broken. Check it against what it really sees, and it agrees." | **"Judge it fairly →"** swaps panel 2 for panel 3, and the overlap counter climbs from 38% to 71%. The vegetated edge (the bank) is highlighted in both. |
| **4 · Trap 3: floods look like erosion** | Timeline of **one real segment** over one monsoon: the bank position jumps > 200 m landward in Jun–Aug and returns by Nov. Below it: "old rule: ERODED ✗" vs "new rule: not eroded ✓" | **"13% of passes"** [ledger-pending; source: VALIDATION.md, 2015–17 training data] Subline: "The water edge jumps hundreds of metres every monsoon, then drains back. That's flooding, not land loss." | **"Wait six months →"** the 180-day window slides across the chart and the label flips. Text: "We only count land that is still gone six months later." |
| **5 · The Proof** | The existing replay, locked to **12 Jul 2023**: freeze the model → top 20 → reveal 5 Aug 2023 in green and red | **"9 of 20 vs 0 of 20"** Subline: "A day the model never saw. An ordinary day, not our best." Footer: "Across all 65 test dates in 2023–25: 42% vs 4%." | **"See the evidence →"** opens `/about#ledger` |

**Visual-data honesty (this corrects the brief's "everything is existing data"):**
- **Screen 4** comes from `data/processed/transects/bank_positions.parquet`, which is in git. ✅
- **Screens 2 and 3** need the raw radar and optical windows for 2–3 dates. Those aren't in git (the raw cache is gitignored).
  A one-off script, `scripts/export_discovery.py`, re-reads them from the same public AWS archive (~40 MB per pass).
  That counts as re-exporting from the same archive, not new data collection. Day 1 must confirm the archive is still readable over HTTPS
  (it was on 12 Dec 2026: the bucket lists 2026 products).
- **Screen 2 "before" line:** rerun the bank tracing on one *independent* pair (not one of the 8 fitting pairs) with
  `terrain_h = gcp height` (uncorrected), then with −26.6 m. The red–blue gap shown must be the measured gap
  for that pair, written on screen. Don't redraw it as a clean 100 m arrow if the measured gap is 93 m.
- **Screen 4 segment:** pick it by a rule written in code *before* you look ("largest Jun–Aug landward jump on a
  2015–2017 training segment that reverses by Nov"), not by browsing for the prettiest one. Show its segment id.

**Scope reduction if the build runs late:** Screens 1 and 5 already exist (the wow slider and the replay). Ship them with
Screen 4 (git data only) first, by day 3. Screens 2 and 3 come next. If the export fails, use static posters as screens 2 and 3.

---

## B. Zero-jargon pitch and 20-second demo script

### 30-second pitch (≈ 95 words, ~35 s spoken; cut the bracketed part to hit 30 s)
> "Every year, between fifty and two hundred thousand people in Bangladesh lose their homes to river erosion — most of it in the monsoon, when clouds hide the river from ordinary satellites.
> We use free radar satellites that see through cloud. But radar fools you three ways, and we measured all three on the Jamuna: its map was a hundred metres off, it can't tell dry sand from water, and monsoon floods look like land being eaten — then drain away.
> We fixed all three, then tested on three years the system had never seen. Of the twenty places it flags, forty-two percent really lose land. The usual guess gets four percent.
> [It runs on free data after every radar pass,] and a named official approves every warning before it reaches a family."

**Jargon → plain words** (use these everywhere a judge looks):
| Never say | Say |
|---|---|
| Sentinel-1 / SAR / backscatter | "free radar satellite", "radar image" |
| Sentinel-2 / optical / MNDWI | "ordinary camera satellite" |
| LightGBM / gradient boosting | "a learning program" (only if asked: "a decision-tree model") |
| precision@20 | "of the 20 places it flags, how many really lost land" |
| persistence baseline | "the usual guess: 'it eroded recently, so it will again'" |
| Brier / calibration / ECE | "when it says 30%, it happens about 30% of the time" |
| ellipsoid / geoid / GCP | "the satellite file assumed the ground was 86 m higher than it is" |
| IoU | "overlap" |
| bootstrap 95% CI | "even in the unluckiest reshuffle of our test days, it still wins by 30 points" |
| hold-out / leakage | "years it never saw" / "we proved it can't peek at the future" |

### 20-second discovery demo (the judge has stopped at the booth)
| Time | Screen | Say, word for word |
|---|---|---|
| 0–4 s | 1 → press | "Monsoon. The camera satellites see only cloud. Radar sees through." |
| 4–8 s | 2 → Fix | "Trap one: radar's map was a hundred metres off. We fixed the height. Now it's twenty." |
| 8–12 s | 3 → Fix | "Trap two: radar thinks dry sand is water. Judged fairly, it matches." |
| 12–16 s | 4 → Fix | "Trap three: floods look like erosion. We only count land still gone six months later." |
| 16–22 s | 5 → reveal | "Then we tested on years it never saw. Twenty places flagged: nine really lost land. The usual guess: zero." |
| 22–30 s | hand over Poster 1 | "This is the hundred-metre gap, printed. Every number is in our ledger. Check any of it." |
| 30–45 s | — | "Free data, an update after every radar pass, and an official approves every warning. We're Team NadiNet." |

**Recovery scripts:**
- *Laptop or app dies:* "Let me show you on paper." Walk through Posters 1 → 2 → 3 in the same words, then say the
  replay result. **Rehearse the poster-only version as often as the app version.**
- *The judge interrupts at Screen 2 with "what's the ellipsoid?":* "The satellite file guessed the ground height wrong by 86 metres.
  Radar looks sideways, so a wrong height means a sideways shift. Happy to go deeper afterwards." Then go back to the script.
- *The judge says "so it's only right 42% of the time?":* "Yes. And the usual method is right 4% of the time. Officials can't
  inspect 871 stretches; we hand them 20, and nearly half are real. Ten times better than what they have."
- *The judge asks "is 12 July cherry-picked?":* "No, it's close to our average. Our best day was twenty out of twenty, and
  the model also had days with zero. All 65 days are on the chart." (Have the precision-per-date chart one click away.)
- *Bad wifi:* everything runs offline (`npm start`, which reads precomputed files). Never demo from the deployed URL.

---

## C. The hostile questions, with exact answers (corrected)

| # | Question | Exact answer |
|---|---|---|
| 1 | "Isn't this just a case study?" | "Yes, one 83 km reach done carefully, not a whole country done loosely. It's tested on years it never saw *and* on a stretch of river it never trained on. [If G is done: We also ran it on a second radar track / the 2026 monsoon, and here's what happened.] The Padma and the Teesta are next, each with its own test." |
| 2 | "How accurate?" | "Of the 20 places it flags on each date, 42% really lost at least 40 m within four weeks, across 65 test dates in 2023–25. The usual guess: 4%. Our bank lines match independent camera images to within 20 m, median." |
| 3 | "Has anyone used it?" | "No. Not in practice yet. We asked [N] people who would: [strongest quote, with role]. The pilot is the next step, not a claim." **Only say "calls scheduled" if they are.** |
| 4 | "Is this AI?" | "There's a learning model, trained on 2015–21 and tested on 2023–25. But the model isn't the hard part. The hard part was catching the three traps in the data before training anything." (Training covers **7** years, not 6.) |
| 5 | "CEGIS already does this." | "CEGIS publishes a yearly forecast before the monsoon, and it's the reference. We add an update after every radar pass *during* the monsoon. Complement, not replacement. We'd like them to review us." |
| 6 | "Why trust your numbers?" | "We wrote the test rules and committed them to git before scoring. You can see the dates. The test years were scored once, and the code refuses to score them again without a logged reason. A leakage test proves the model can't see the future, and it catches a leak we planted on purpose." |
| 7 | "What if it's wrong?" | "It will be, often: 58% of flagged places don't erode within four weeks. That's why nothing reaches a family until a named official approves it, and every screen says that no alert does not mean safe." |
| 8 | "Does it work on my river?" | "The method should work on any braided river, but the model has to be retrained and retested there. We won't claim it works until that test passes." |
| 9 | "What is the 100 m error?" | "The radar file assumed the ground was about 60 m above the GPS reference surface. It's actually about 27 m below it, because in Bangladesh sea level itself sits below that surface. Radar looks sideways, so the 86 m height error slid every bank about 100 m west. We fitted the correction on 2017–19 image pairs only, and checked it on 16 other pairs: 20 m median." |
| 10 | "Why not camera satellites?" | "Our July 2025 image is 99% cloud. The monsoon is when erosion happens, and when cameras are blind." |
| 11 | "Why the top 20?" | "An upazila team can inspect about 20 stretches a fortnight, not 871. So we measure what matters to them: how many of the 20 are real." |
| 12 | "Business model?" | "Free for families, always. Grants and prizes pay for the pilot, then NGO project budgets, then government after the pilot proves itself, then owners of bridges and embankments." |
| 13 | "Moat?" | "The code can be copied in a week. A validated pass-by-pass erosion record since 2015, and the trust of local officials, take seasons to build." |
| 14 | "Biggest limitation?" | "One radar track, one reach, no ground truth from the field. The answers are labels and features from the same radar, a pilot with ground reports, and a second track." |
| 15 | "One sentence?" | **"Before you trust a forecast, check what it was graded against."** |

### The five questions that will actually hurt (prepare these more than the 15 above)
| Question | Exact answer |
|---|---|
| "Your 90th-percentile bank error is **499 m**?" | "Yes. The median is 20 m, but about one check in ten lands on a side channel or a sandbar joined to the bank, and the traced edge jumps. That's exactly why labels use 3-pass medians and the 6-month rule. It's on our limitations page." |
| "Terrain correction is textbook. What did you *discover*?" | "Agreed, the physics is textbook. The quick path from the raw archive skips it, and nothing warned us; we caught it because we checked radar against camera images before trusting it. The discovery is the habit of measuring, not new physics." |
| "A third of your 'erosion' is moves over 300 m. Isn't that side channels?" | "Many are, and we say so. Remove every move over 300 m and the model still gets 29.6% against 3.0%." |
| "Labels and features come from the same radar. Isn't that circular?" | "It's a real risk: a persistent mask error could be in both. The leakage test rules out *future* information, not shared bias. Field reports in the pilot are how we close it." |
| "Did fixing the 100 m error improve the forecast?" | "No, and we don't claim it did. A constant shift cancels when you measure change. It fixes the *map*: which village the warning names." |

---

## D. 10-slide deck outline (an honest disclosure on every slide)

| # | Slide | Content | Honest disclosure (small text, always visible) |
|---|---|---|---|
| 1 | Title | "NadiNet: the river fools satellites three ways. We caught all three." Team, university, Theme. | "Advisory decision support; a person approves every warning." |
| 2 | The problem | Photo or radar image; "50,000–200,000 people a year"; "erosion peaks when cameras are blind" | "Displacement figure: RMMRU/Sussex 2013 via press; not our measurement." |
| 3 | Radar sees through cloud | 99%-cloud image beside radar, same week | "One radar track; a pass usually every 12 days, with gaps of 1–2 months." |
| 4 | Trap 1: 100 m | Poster 1 visual; 100 m → 20 m | "Fixes the map, not the ranking. Median error 20 m; 90th percentile 499 m." |
| 5 | Trap 2: sand = water | Poster 2 visual; 38% → 71% | "Checked on dry-season dates, northern two-thirds of the reach only." |
| 6 | Trap 3: flood ≠ erosion | Poster 3 visual; the 6-month rule | "Strict rule: some real erosion of low banks is missed." |
| 7 | The proof | 9/20 vs 0/20 on 12 Jul 2023; 42.3% vs 4.1% across 65 dates; spatial test 36.1% vs 4.8% | "Test years scored once; rules committed in advance (git dates)." |
| 8 | Human in the loop | Draft → official approves → Bangla SMS/voice | "No real message sent yet; Bangla clip not recorded yet [update when done]." |
| 9 | Who it's for and who's asked | Users; the call quotes (F) | "No pilot yet. Quotes are opinions, not usage." |
| 10 | What's next and the ledger | Pilot → Padma/Teesta → other rivers; "Every number is in our claims ledger"; QR code | "Not built: coherence, field validation, gauge data." |

---

## E. Claim rectification table

| Topic | Say | Never say | Hostile question | Exact answer |
|---|---|---|---|---|
| Displacement | "50,000–200,000 people a year (2013 study)" | "200,000 people" | "Source?" | "RMMRU, University of Dhaka, with Sussex, 2013, as reported by the Dhaka Tribune." |
| Height | "assumed the ground 86 m higher than it is" | "land is below sea level" | "Below sea level?" | "No, it's above sea level. The file used the wrong height reference." |
| 12 July | "an ordinary day: 9 of 20 vs 0 of 20" | "the worst monsoon day", "the 20 worst spots" | "Cherry-picked?" | "It's close to our 42% average; our best day was 20/20; every date is on the chart." |
| Fix → result | "the fixes make the map and the test honest" | "fixing the data improved the forecast" | "By how much did it improve?" | "We didn't measure a before/after model, so we don't claim one." |
| Accuracy | "42% of flagged places really lost land; the usual guess 4%" | "42% accurate", "92%" | "So it's wrong 58% of the time?" | "Yes, and ten times better than the usual guess." |
| Update speed | "after every radar pass, usually every 12 days; ~2 minutes of processing" | "real-time", "every 12 days guaranteed" | "Always 12 days?" | "No. There are gaps of 36–72 days, including Jun–Aug 2024." |
| Families | "built so an official can warn families early" | "it warns families", "saves lives" | "How many warned?" | "None yet. That's the pilot." |
| Users | "[N] officials and NGO staff gave feedback" | "used by", "partnered with" | "Who uses it?" | "Nobody yet. Here's what [role] said." |
| Generality | "the method transfers; the model must be retrained and retested" | "works on any river" | "The Padma?" | "Not tested. It's next, with its own test." |
| Novelty | "we caught three traps by measuring" | "world-first", "nobody had measured", "Newton-level" | "Is this new?" | "The physics isn't. Measuring it before trusting the data is what most quick pipelines skip." |
| AI | "a learning model, tested on unseen years" | "AI predicts erosion" | "Deep learning?" | "No. A small tree model is enough, and you can explain it." |

---

## F. User calls: script and quote template (Fix 3)

**Who and how (be realistic):**
- **Upazila level:** reaching an upazila *chair* in 3 days is unlikely. Ask for the **PIO** (Project Implementation Officer, the secretary of the disaster committee) or the **UNO** office in Kazipur, Chauhali, Bhuapur or Nagarpur.
- **BWDB:** an SDE or XEN at the Sirajganj or Tangail O&M division.
- **NGO:** a programme officer from any NGO working in char areas of the reach. Confirm they actually work in this reach before claiming them.
- **Community:** a union parishad member or a char village elder, reached through a friend, a teacher or a local journalist, never cold.
- Note that **16 December (Victory Day)** and the end-of-year closures slow replies. Start on 13–14 Dec.
- Send a **one-page Bangla brief** (one union's top-20 list plus Poster 1) before the call. Don't ask anyone to judge an idea they can't see.

**Script (Bangla, ~10 minutes):**
1. Consent: "আমি একটি বিশ্ববিদ্যালয় প্রকল্প নিয়ে আপনার মতামত চাই। আপনার কথা প্রতিযোগিতায় উদ্ধৃত করতে পারি কি? নাম, নাকি শুধু পদবী?"
   ("I'd like your opinion on a university project. May I quote you in a competition? With your name, or only your role?")
2. "This system marks the 20 most at-risk bank stretches after each satellite pass. Look at this list for [union]."
3. **Main question:** "আগামী বর্ষার আগে আপনি কি এটা ব্যবহার করবেন? কেন, বা কেন নয়?" ("Would you use this before the next monsoon? Why or why not?")
4. "What would you need to trust it?" · "Who would you send this list to?" · "Is anything on this list obviously wrong?"
5. Don't promise warnings, money or a pilot date.

**Quote-capture template (one per call; keep the raw notes):**
```
Date/time: | Name (if permitted): | Role & office: | Upazila/union:
Consent to quote: name+role / role only / not at all
Q1 would use before next monsoon? Yes / No / Conditional — exact words (Bangla):
English translation (translator initials):
Q2 what would they need to trust it:
Q3 anything wrong on the list (segment IDs):
Strongest quote candidate:            Critical point raised:
```
**Rule:** the Impact slide shows the strongest quote **and** the most critical one. Two real voices beat one polished quote.

---

## G. Second track or second reach: the brief's options, judged (Fix 4)

| Option | Verdict |
|---|---|
| **Padma, 40 km, 20 segments, one season** | **Reject.** "Of 20 places flagged, how many eroded" on a 20-segment reach *is* the base rate: it flags everything. One season is about 12 dates. A judge with statistics will call it theatre, and it would need retraining plus a new hold-out. That's too much for 5 days. |
| **Second track (the brief says "ascending 73")** | **Keep, but fix it and narrow it.** Our METHODOLOGY says the ascending track over the reach is **114**; verify on day 1. Use it to **test Trap 1**, not to retrain the model. |
| **NEW, recommended: the 2026 monsoon prospective test** | **Do this.** The model was frozen in git (rev `df83b06`, 6 Oct 2026). 2026 radar is in the public archive (checked 12 Dec 2026: S1A on 1 Jun 2026; S1C on 7 Jul, 28 Nov and 10 Dec 2026). A frozen model scored on a year that hadn't finished when it was frozen is the strongest evidence a judge can get. |

**G1: Trap-1 prediction test on track 114 (3 days of pipeline work + 1 day of checks)**
- Ascending passes look **east**, so the same height error must shift banks **east** by 86.5 m / tan(θ₁₁₄).
- **Before running anything**, commit the predicted direction and size to `docs/VALIDATION.md` as an addendum.
- Then run ingest, mask and banks on about 6 dry-season track-114 passes with Sentinel-2 pairs, uncorrected and corrected, and report
  the measured shift and the corrected median error.
- If the shift is east and near the prediction: **"We predicted it before we looked."** That's the real Creativity point.
- If it isn't: report it plainly. Trap 1 then becomes "fitted, not explained".
- No model retraining, no re-scoring.

**G2: 2026 prospective test (2 days of pipeline work + scoring once on ~15 Jan 2027)**
- **Day 1, before computing any 2026 outcome:** commit a VALIDATION addendum covering the frozen model rev, the unchanged
  label rule and threshold (40 m, 180-day permanence), the dates eligible on the scoring day, and "scored once,
  reported whatever the result".
- Decide **S1A only vs S1A + S1C** in that addendum. Mixing satellites needs a consistency check (bank positions on
  near-simultaneous S1A/S1C dates), done on non-outcome data first.
- **Caveat:** the 6-month rule means only forecast dates up to about **mid-June 2026** have complete labels by mid-January.
  Those are mostly pre-monsoon dates, few in number, with wide uncertainty. Report the raw per-date counts; claim no significance.
- **It may come out badly.** If it does, it goes in the ledger as "Not met", and the pitch says so. That's the "prove it or kill it" rule.

Don't let G delay A. If the team is small, do **G2 only** (it's mostly running existing scripts) and skip G1.

---

## H. Three A3 posters (Fix 5)

**Common spec:**
- **Size and bleed:** A3 portrait, 297 × 420 mm, 3 mm bleed. Export PDF at 300 dpi (3508 × 4961 px plus bleed).
- **Colours and paper:** CMYK-safe palette. Matte lamination (booth lights glare on gloss).
- **Type:** headline ≥ 90 pt, number ≥ 200 pt, body ≥ 18 pt.
- **Footer on each:** source file and the measured value (e.g. "`mask_validation.json`, 16 image pairs"), a QR code to the
  evidence page (only once deployed; otherwise to the GitHub README), team name and Theme.
- **Production:** generate from the same data as Screens 2–4 (`scripts/export_discovery.py --poster`), so screen and paper can't disagree.
- **Printing:** print **2 sets** in Bangladesh by ~20 Jan, carry them in a tube, and keep a PDF on a USB stick plus an emergency print-shop plan in Melaka.

| Poster | Headline | Visual | Big number | Small print |
|---|---|---|---|---|
| 1 | "The map was 100 m off" | Red (before) and blue (camera) bank lines on the radar image, with the gap arrow; inset "after" | **100 m → 20 m** | "Satellite file assumed ground 86 m too high; correction fitted on 2017–19 pairs, checked on 16 others. Fixes the map, not the ranking." |
| 2 | "Radar thinks dry sand is water" | 3 panels: radar mask · camera open water · camera water + sand | **38% → 71%** | "Dry-season pairs, northern two-thirds of the reach." |
| 3 | "Floods look like erosion" | One segment's bank position over one monsoon, with the 6-month window shaded; old vs new label | **13%** of consecutive passes jump > 200 m, then return (once in the ledger) | "We only count land still gone 6 months later. Some real loss on low banks is missed." |

The booth moment: the judge holds Poster 1 next to Screen 2 and sees the same gap.

---

## I. Theme decision and submission framing (Fix 6)

- **Recommendation: Theme 04, Digital Technology, Computing & IoT (Data Analytics)**, *if* the WORTEC 2027 rules list it with
  that name. **I couldn't verify the WORTEC 2027 theme list from here. Check the official rules page before you submit.**
- **Why:** the contribution is a data pipeline that catches errors and is tested honestly. In an environment/climate theme you'd
  be one of many flood/erosion apps; in Data Analytics you're the team that caught the data lying.
- **Risk:** Theme 04 judges may be software people who find the satellite physics heavy. The zero-jargon screens are the fix.
- **Framing sentence (corrected):** *"A data pipeline that measures and corrects three systematic traps in free radar
  satellite data — position, sand, and floods — then uses the corrected record to rank riverbank stretches at risk of
  erosion during the monsoon, tested on years it never saw."* (The brief said "local-first", but the pipeline reads from AWS, so don't say it.)

---

## J. Deployment and video plan (Fix 7: human tasks; Claude can't do these without your accounts)

| Task | Who | Time | Steps | Done when |
|---|---|---|---|---|
| Deploy dashboard | You (Vercel account) | 30 min | Import the GitHub repo → root `app/` → deploy. No env needed (offline mode). | The URL loads `/discover` on a phone over 4G |
| Deploy API | You (Render account) | 60 min | New Blueprint → `render.yaml`. Set `NADINET_API_URL` on Vercel to its URL. Free tier sleeps: open it 2 minutes before judging. | `/api/health` returns ok; an alert draft works from the deployed dashboard |
| **New** demo video | Claude can re-record it after `/discover` exists (`docs/video/source/record.mjs`) | 1 day | The current video leads with the replay; the new one must open with the three traps. Keep it ≤ 3 minutes. | Captions match section B word for word |
| Voiceover | You | 1 h | NARRATION.md, rewritten to section B | Audio lined up and exported at 1080p |
| Bangla warning clip | A native speaker from Sirajganj/Tangail | 30 min | Script in `app/public/voices/README.md`; mono MP3 64 kbps | The file is in place; the UI stops saying "missing" |
| Live Twilio test | You (Twilio trial) | 1 h | Trial accounts send only to verified numbers: verify your own phone, set `NADINET_ALERT_GATEWAY=twilio` | A real SMS and call on the test phone, screenshotted and logged |
| YouTube + submission | You | 15 min | Unlisted upload, thumbnail, link in the submission | Plays in an incognito window |

---

## K. Claude Code build prompt for the Discovery Layout (paste into a new session on this repo)

```
You are working in the NadiNet repo (Next.js 14 app in app/, Python pipeline in src/).
Goal: add a /discover route — 5 full-screen "discovery" screens — without changing any
model, label, feature, metric, or the test-once log.

HARD RULES
- Do NOT modify: src/models/**, src/labels/**, src/features/**, data/processed/models/**,
  data/processed/metrics/test_runs.log, data/labels/**. Do NOT run scripts/evaluate_model.sh.
- Every number shown on screen must be read at build time from data/processed/metrics/*.json
  or app/public/data/*.json — never typed into JSX. New numbers go through src/claims.py.
- Banned words on screen: world-first, Newton-level, invincible, unbreakable, "nobody had measured",
  "below sea level", "worst monsoon day", "20 worst".
- Plain language only (see docs/wortec/WORTEC_2027_PLAN.md §B jargon table).
- Offline-first: /discover must work with no backend and no network.

MODULE 0 — Setup (gate: pytest green, npm run build green, before any change)
  pip install -r requirements.txt; cd app && npm ci. Run python -m pytest and npm run build. Record results.

MODULE 1 — Data export (gate: exported values equal the metrics JSON; tests added)
  Write scripts/export_discovery.py producing app/public/data/discover/:
  - trap1.json + trap1.webp: one INDEPENDENT S1/S2 pair (not in geolocation_offset.json "pairs"),
    bank lines traced with terrain_h = gcp height (uncorrected) and with config value (-26.6),
    S2 active-channel bank line, measured median gap for each; crop to one ~6 km stretch.
  - trap2.json + 3 webp panels: radar mask, S2 open water, S2 water+bare sand, same dry-season pair;
    IoU values for this pair AND the reach medians from mask_validation.json.
  - trap3.json: one segment chosen by a coded rule (largest Jun–Aug landward jump on a 2015–2017
    segment that reverses by Nov), its pass-by-pass positions, the old rule's label and the 180-day rule's label.
  - Add the share of consecutive passes with > 200 m landward jumps (2015–17) to src/claims.py → ledger.
  tests/test_discovery_export.py: values match metrics files; the trap3 segment is chosen by rule, deterministically.

MODULE 2 — Route skeleton (gate: build passes; keyboard nav works; Lighthouse a11y ≥ 90)
  app/src/app/discover/page.tsx: 5 screens, one visible at a time, Framer Motion transitions;
  →/space/click advance, ← back, R reset; progress dots; "See the evidence →" link per screen to
  /about#<anchor>. Headline ≥ 80px at 1920×1080, ≥ 44px on mobile. Make /discover the home page;
  move the old landing to /about-radar.

MODULE 3 — Screens 1–4 (gate: Playwright screenshot of each before and after state)
  S1 reuses wow/s2.webp → wipe to wow/s1.webp. S2 draws red/blue lines on the Leaflet radar crop and
  animates red onto blue on "Fix". S3 swaps panels and counts the overlap up. S4 is a Recharts line chart with
  the 180-day window sliding and the label flipping. Copy exactly as in plan §A.

MODULE 4 — Screen 5 (gate: shows 9/20 vs 0/20 for 2023-07-12, read from predictions JSON)
  Reuse demo components (TopList, Map, RiskLegend) locked to 2023-07-12 → reveal 2023-08-05.
  Footer: mean test precision@20, model vs persistence, from metrics.json. Link to the precision-per-date chart.

MODULE 5 — Polish and assets (gate: all screenshots reviewed; posters export; pytest + build green)
  Mobile and dark mode; reduced-motion support; scripts/export_discovery.py --poster writes 3 A3 PDFs
  (300 dpi, 3 mm bleed) from the same data; refresh docs/img; update README "Demo" section.
  Commit per module with a clear message. Do not deploy.
```

---

## L. Honest scoring map

The brief's 8.6 is arithmetically right for its inputs (0.2·8.5 + 0.2·9 + 0.2·7.5 + 0.25·9 + 0.15·9 = 8.6).
But those inputs are a **best case**, not a forecast. Nobody can know WORTEC judges' scores in advance.

| Criterion | Weight | Today (estimate) | After A+B+F+H, well rehearsed | What moves it |
|---|---|---|---|---|
| Creativity | 20% | 6.5 | 7.5–8.5 | Three-trap story; the track-114 prediction (G1) is the only part that's truly new |
| Relevance | 20% | 8.5 | 8.5–9 | Already strong; needs the right theme (I) |
| Impact | 20% | 6 | 6.5–7.5 | Calls give voices, not usage; a 2026 prospective result helps; no pilot caps it |
| Clarity | 25% | 6 | 8–9 | The discovery layout plus the zero-jargon pitch, **only if rehearsed 20+ times** |
| Prototype | 15% | 8.5 | 8.5–9 | Already strong; deployment and a live SMS add polish |
| **Weighted** | | **≈ 7.0** | **≈ 7.8–8.6** | 8.6 is the ceiling if everything lands |

---

## M. Risk table

| # | Risk | Likelihood | Mitigation |
|---|---|---|---|
| 1 | A judge catches a wrong claim (below sea level, worst day, 20 worst) | High if uncorrected | Section 0 and E; a banned-word check in the build (K) |
| 2 | "Terrain correction is textbook" deflates Trap 1 | Medium | Concede it, and pivot to the habit of measuring; G1 prediction test |
| 3 | The AWS archive becomes unreadable (Requester Pays) before export | Low–medium | Run Module 1 in week 1; commit the exported webp/json |
| 4 | The 2026 prospective test is weak or negative | Medium | Pre-register it; report it as a finding; the pitch doesn't depend on it |
| 5 | No call answered before the deadline | Medium | Start 13 Dec; 10 contacts for 5 calls; written feedback by WhatsApp counts |
| 6 | Laptop, power or wifi failure at the booth | Medium | Offline build, a second laptop or phone with a screen recording, posters-only script |
| 7 | Render free tier asleep during judging | High | Demo offline; open the API 2 min before; it isn't on the critical path |
| 8 | Discovery screens slip past 5 days | Medium | Ship S1 + S4 + S5 first (existing or git data), S2/S3 second, posters as fallback |
| 9 | Theme mismatch with the official 2027 list | Unknown | Verify on the rules page this week |
| 10 | Overclaiming users or impact on the Impact slide | Medium | Rule: quotes are labelled "feedback", never "users" or "partners" |

---

## N. "Prove it or kill it" gate (every public claim needs a passing check)

| Claim | Check | Status today |
|---|---|---|
| 271 of 271 passes | `claims.json` row | ✅ Measured |
| 20 m median bank error | `mask_validation.json` (16 independent pairs) | ✅ Measured; 90th percentile 499 m disclosed |
| 100 m shift, 86 m height error | `geolocation_offset.json` (100.3 m median; 59.9 + 26.6) | ✅ measured, ⚠ 86 m [ledger-pending] |
| 38% → 71% overlap | `mask_validation.json` | ✅ Measured |
| 13% of consecutive passes jump > 200 m (2015–17) | VALIDATION.md; recompute in `src/claims.py` | ⚠ [ledger-pending] |
| 42.3% vs 4.1%, +38.2 (CI +30.6 to +46.7) | `test_results.json` | ✅ Measured |
| 9/20 vs 0/20 on 12 Jul 2023 | `predictions/2023-07-12.json` (re-checked 12 Dec 2026) | ✅ measured, ⚠ [ledger-pending] |
| Model ≥ the usual guess on 64 of 65 test dates (worse on 1: 5 vs 6) | exported predictions (re-checked 12 Dec 2026) | ⚠ [ledger-pending]; strong anti-cherry-pick line |
| Spatial test 36.1% vs 4.8% | `test_results.json` | ✅ Measured |
| "~2 minutes per pass" | `timing.json` (112 s median) | ✅ Measured |
| "Fixing the data improved the forecast" | none exists | ❌ **Kill**: never measured |
| "Warns families" | live Twilio test plus pilot | ❌ **Kill** until a real test SMS is logged; even then say "test phone" |
| "Used by officials" | a pilot | ❌ **Kill** |
| Track-114 shift matches the prediction | G1, pre-registered | ⏳ Not run |
| 2026 prospective precision | G2, pre-registered, scored once | ⏳ Not run |

---

## Timeline (12 Dec 2026 → 28 Jan 2027)

| Week | Build (Claude + you) | Human tasks |
|---|---|---|
| 14–20 Dec | Modules 0–2; pre-register G2 (and G1) in VALIDATION.md | Send 10 call requests by 14 Dec; confirm the theme |
| 21–27 Dec | Modules 3–4; run the 2026 pipeline (no scoring) | Calls; book the Bangla speaker |
| 28 Dec–3 Jan | Module 5; posters; G1 if there's capacity | Calls, translation, quote template |
| 4–10 Jan | New video recording; README/deck numbers from the ledger | Deploy Vercel/Render; voiceover; Twilio test |
| 11–17 Jan | Score G2 **once** (~15 Jan); update the ledger | Deck final; print posters (2 sets) |
| 18–27 Jan | Freeze: only bug fixes | Rehearse the 20-s demo and posters-only script 20+ times; hostile Q&A drills |

---

The discovery layout makes the insight visible. The pitch makes it plain. The 5 calls make it credible. The posters make it physical. The deployment makes it live. The claim rectification makes it honest. The scoring map makes it 8.6. The project is invincible — not because it has no weaknesses, but because every weakness is disclosed and every claim is tested.

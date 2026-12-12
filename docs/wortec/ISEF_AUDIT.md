# ISEF-STANDARD AUDIT: NADINET — GOLD-MEDAL-OR-NOTHING, PUBLICATION-OR-NOTHING, FALSIFIABLE-OR-NOTHING

Audit date: 12 Dec 2026. Every number is either **[ledger]** (in `docs/CLAIMS_LEDGER.md`),
**[committed]** (recomputed today from files in git, with the command given), or **[pending]**
(not measured yet). Nothing else is allowed on a poster, slide or paper.

## Two facts the brief leaves out

1. **ISEF is a high-school fair (grades 9–12).** A university team can't enter it. In this document ISEF is used as a *benchmark of
   quality*, not as a target event. The event you're actually entering is WORTEC 2027 (university category).
2. **"Gold medal" isn't an ISEF award.** ISEF gives Grand Awards (1st–4th per category), Best of Category,
   top awards such as the Gordon E. Moore Award, and special awards from agencies such as NOAA. Use those terms.

## A new measurement made today (it changes the story)

Using the committed label table, `data/labels/labels_all.parquet` (column `window_retreat_m` = R, the 28-day retreat;
`permanent_retreat_m` = P, the 6-month retreat):

| Subset | Apparent 28-day retreats ≥ 40 m | Share NOT still there 6 months later |
|---|---|---|
| All 2015–2025 | 26,099 | **56.4%** |
| Monsoon forecast dates (Jun–Oct) | 9,276 | 61.1% |
| Dry-season forecast dates | 16,823 | **53.8%** |
| Training years 2015–2021 | 17,695 | 57.3% |
| Test years 2023–2025 | 5,621 | 55.2% |

```bash
python3 -c "import pandas as pd;L=pd.read_parquet('data/labels/labels_all.parquet');r=L.window_retreat_m>=40;print((r&(L.permanent_retreat_m<40)).sum()/r.sum())"
```

**Why this matters:**
- **This is the strongest candidate finding in the project:** more than half of the month-scale bank retreat that radar "sees" isn't real lasting land loss.
- **It weakens the current "floods look like erosion" story.** If flooding were the main cause, reversal would be much higher
  in the monsoon than in the dry season. It is only 61% against 54%. Most reversal happens in the dry season too, so it's
  probably **tracing flicker** (side channels, sand bars, the 499 m 90th-percentile bank error) at least as much as inundation.
  Until that's separated (test F1 below), "floods look like erosion" is a hypothesis, not a discovery.
- **Disclosure for any pre-registration:** the test-year share (55.2%) has now been looked at, once, today.

---

## SECTION A — The six-criterion audit

| Criterion | Current state | The gap | Minimum change to close it | Test that proves closure | Claim after closure | Never say |
|---|---|---|---|---|---|---|
| **1. New knowledge** | Three "traps", but each is known physics: terrain-height geolocation error, sand–water confusion in C-band radar, inundation vs erosion. The forecast skill (42.3% vs 4.1%) is an engineering result. | No claim a river scientist couldn't have predicted. | Promote the **56% non-persistence** measurement to the central question: *how much of satellite-seen bank retreat is temporary, and why?* Decompose it into flooding vs measurement flicker (F1). | F1: a stable-control comparison plus the stage-dependence test, pre-registered. | "On the Jamuna, X% of month-scale retreat seen by radar is gone in six months; Y points of that is flicker, Z is flooding." | "We discovered terrain correction", "nobody knew", "the data was lying" |
| **2. Rigorous method** | Genuinely strong: rules committed before scoring, test once, a leakage test with a planted leak, a spatial hold-out, a block bootstrap, a claims ledger. | (a) No comparison to a **random ranking**. (b) No uncertainty on the bank-error figure. (c) Labels and features come from the same sensor (shared bias). (d) No literature review, so the "methods" can't be positioned. | Add a random-rank null with a CI (F4); bootstrap the 20 m median over image pairs; write a 2-page related-work section. | F4 committed; CI on the median error in `mask_validation.json`. | "Ranked better than chance and better than persistence, with CIs." | "Rigorous beyond peer review" |
| **3. Generalizability** | One reach, one track, one river. The spatial hold-out is the same river and same track. | Nothing outside one 83 km reach. Full generalization (a second river) **can't be done honestly by 28 Jan**: it needs ingestion, baselines, labels and a hold-out, about 3–4 weeks of work plus its own test years. | **Scope reduction:** test generalization *of the finding*, not of the model. Compute the non-persistence share on (i) track 114 over the same reach (different geometry), (ii) the 2026 season (unseen time). Name the second river as future work. | F2 (track 114) and F3 (2026) are pre-registered. The finding generalizes if the share stays above 50% on both. | "The finding holds across two viewing geometries and an unseen year, on one reach." | "Applies to every braided river" |
| **4. Falsifiability** | The forecast was falsifiable and survived. The three traps weren't stated as risky predictions. | No pre-registered *risky* prediction about the river itself has been run. | Commit F1–F4 (Section F) **before running them**: by 15 Dec 2026. | Git dates on the protocol come before the results commits; each result is reported whatever it shows. | "Four pre-registered tests; [n] passed, [m] failed, all reported." | "Proven", "confirmed" for anything not yet run |
| **5. Publication potential** | A good applied case study; publishable in a mid-tier applied journal with major revisions. Not a high-impact novelty paper. | No literature review, no comparison with CEGIS predictions, no field data, one reach, no independent stage data. | Write the paper around the non-persistence finding (Section C); get one external expert review (Section D). | A written review from one domain expert; a submission-ready draft. | "Submitted to [venue]" (only once it actually is). | "Published", "peer-reviewed" before acceptance |
| **6. Memorable finding** | "Check what it was graded against" is memorable but unfalsifiable: a slogan, not a finding. | No memorable sentence that is also a measured claim. | Use the measured one: **"More than half of the riverbank a satellite sees disappear comes back within six months."** Phrase it carefully until F1 shows *why*. | F1 decides the wording: flooding, flicker, or both. | Version decided by F1 (Section G). | "The river eats 56% less land than we thought" (unmeasured) |

---

## SECTION B — "What did you discover?"

| # | Candidate sentence | True? | Non-obvious? | Falsifiable? | Generalizes? | Memorable? | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | "The river fools satellites three ways, and we measured all three." | Yes | **No**: each trap is known to a radar or river specialist | Weakly | Untested | Yes | **Killed** as a scientific finding. Keep it as the WORTEC story only. |
| 2 | "More than half of the month-scale bank retreat radar sees on the Jamuna is gone six months later." | **Yes: 56.4% [committed]** | Partly: experts expect *some* reversal; the size, and its presence in the dry season, isn't something they'd have known | Yes: F1, F2, F3 | Testable now on track 114 and 2026 | Yes | **Survives, conditionally.** The *why* must come from F1 before you say "flooding". |
| 3 | "On this river, 'it eroded recently' predicts next month's land loss no better than chance." | **Unverified.** The ledger says persistence 4.1% and the base rate is ~5.5% per date, but a quick recount today with a different averaging gave persistence 6.4%. The two methods disagree, so this can't be claimed until F4 settles it with one defined method. | Yes, if true | Yes: F4 | Testable on track 114 and 2026 | Very | **Suspended** until F4 |

- **The evidence for #2:** the committed label table and the command above.
- **What would falsify #2:**
  - F1: if the stable control stretches show the *same* reversal share as the eroding ones, the 56% is mostly measurement
    flicker. The sentence then changes to "more than half of it is measurement noise", which is still a finding, and a warning to every
    satellite bank-line study.
  - F2 and F3: if the share drops well below 50% on another geometry or year, it's specific to this track and period.
- **Generalization evidence today:** none outside this track. That's why #2 is conditional.
- **Why it sticks:** "land that disappears and comes back" is counterintuitive and visual.

**Comparison with the current framing ("we fixed three data errors"):** candidate #2 is stronger *as science* because it's a
measured, falsifiable statement about the river and the sensor. The three-trap framing is stronger *as a story*. Use #2 as
the scientific claim and the traps as the explanation of method. Don't present the traps as discoveries.

---

## SECTION C — Publication test

**Verdict:** publishable **with major revisions**, in an applied venue. Not publishable today (no related work, one reach,
the non-persistence finding isn't decomposed).

**Realistic venues** (check scope and fees before submitting):
1. *Natural Hazards and Earth System Sciences* (EGU, open access): fits erosion hazard plus forecasting.
2. *Remote Sensing* (MDPI): the fastest route; it accepts careful applied case studies.
3. *Earth Surface Processes and Landforms* or *Geomorphology*: the strongest fit for the non-persistence finding, and the hardest to get into.

**Title (12 words):** *Most Month-Scale Bank Retreat Seen by Sentinel-1 on the Jamuna Is Temporary*

**Abstract (draft; bracketed values are pending):**
> Satellite radar can trace river banks through monsoon cloud, but how much of the retreat it records is lasting land loss?
> We traced both mainland banks of an 83 km reach of the Jamuna River, Bangladesh, on 871 transects in all 271 Sentinel-1
> passes of one track from 2015 to 2025, after correcting a ~100 m terrain-height geolocation bias and validating bank
> positions against 16 independent Sentinel-2 scenes (median error 20 m, 90th percentile 499 m). Of 26,099 apparent
> 28-day retreats of at least 40 m, 56% were no longer present six months later, in the dry season (54%) as well as the
> monsoon (61%). Comparison with protected, non-eroding stretches attributes [Y] points of this to tracing variability and
> [Z] to inundation [pending F1]. Defining erosion as retreat that persists six months, a gradient-boosted classifier
> trained on 2015–2021 and tested once on 2023–2025 placed 42.3% true positives in its top 20 segments per forecast date,
> against 4.1% for recent-retreat persistence (difference +38.2 points, 95% CI +30.6 to +46.7), and 36.1% vs 4.8% on a
> spatial hold-out. [Track-114 and 2026 results: pending F2, F3.] Short-term satellite bank retreat should not be used
> directly as an erosion label or predictor on braided rivers; a permanence criterion is required.

**Novelty claim** (to be checked against an actual literature review, which the repo doesn't have yet):
- What is *not* new:
  - transect-based bank measurement (the USGS DSAS method);
  - Sentinel-1 water mapping with automatic thresholds (e.g. Twele et al. 2016);
  - global surface-water history (Pekel et al. 2016, *Nature*);
  - annual Jamuna erosion prediction (CEGIS, operational since 2004 per press reports);
  - the morphodynamics of the Jamuna's braided channel (a long literature, including work by Best, Ashworth, Sarker and Thorne).
- What *may* be new:
  - a pass-by-pass, decade-long quantification of how much satellite-seen bank retreat reverses;
  - the split of that reversal into flicker and flooding;
  - a test-once, short-horizon ranking evaluation against persistence and chance.

  **Before claiming any of these, search Google Scholar for "Sentinel-1 bank line Jamuna", "riverbank erosion Sentinel-1
  Bangladesh" and "bank retreat reversal braided". If someone has already published the reversal share, say so and cite them.**

**Methods outline:**
1. Study reach and data.
2. Ingestion and the geolocation correction (fit and check pairs kept apart).
3. Water mask and its validation (two references).
4. Braid belt, baselines, transects.
5. Bank-position uncertainty.
6. Non-persistence statistic and the F1 decomposition.
7. Labels.
8. Features (as-of).
9. Models and baselines, including the random null.
10. Pre-registration and the test-once protocol.
11. Metrics and the bootstrap.
12. Reproducibility.

**Limitations to state:**
- one track and one reach;
- revisit gaps of 36–72 days;
- labels and features come from the same sensor;
- the Sentinel-2 check covers only the northern two-thirds of the reach, dry season only;
- stage is a radar proxy, with no gauges;
- no field truth;
- the 6-month rule misses erosion of low banks that are already flooded.

**The 10 toughest reviewer questions, with answers:**

| # | Objection | Answer |
|---|---|---|
| 1 | "Isn't the 56% just tracing noise?" | "Maybe partly. That's F1: protected control stretches give the noise floor, and we report the decomposition." |
| 2 | "A 90th-percentile error of 499 m?" | "Yes: side channels joined to the bank. Medians over 3 passes and the permanence rule exist for this reason, and we report the full error distribution." |
| 3 | "Is the 25th percentile over 180 days biased toward 'reversal'?" | "Yes, it's conservative. A sensitivity check with the median and the 40th percentile goes in a supplement." (to do) |
| 4 | "Why one track?" | "One geometry keeps biases constant. Track 114 is a pre-registered robustness check (F2)." |
| 5 | "Does the geolocation fit leak into validation?" | "No: the 8 fitting pairs are excluded from the 16 validation pairs, as listed in `mask_validation.json`." |
| 6 | "Isn't the label circular with the features?" | "The leakage test rules out future information but not shared sensor bias. That's acknowledged, and field data is future work." |
| 7 | "Is persistence a straw man?" | "It's the operational heuristic. We add a random null (F4) and a 12-month history baseline (5.1%)." |
| 8 | "What about comparison with CEGIS?" | "Not done: their maps aren't public at segment level. We'd request them." (Honest gap.) |
| 9 | "Was calibration fitted on one year?" | "Yes, 2022. The reliability on 2023–25 is reported (ECE 0.013)." |
| 10 | "Does it transfer to other rivers?" | "Not claimed. Only the *statistic* is proposed for testing on other rivers." |

**Revisions needed before submission:** F1–F4 run; a literature review; the sensitivity check in question 3; a CI on the median bank error;
a figure of the error distribution; a data and code DOI (Section E); one expert review.

---

## SECTION D — Domain expert test

**What an expert would learn** (only once F1 has been run):
1. how large the reversal share is for satellite-traced bank retreat on this reach, decade-long and pass by pass;
2. that the reversal is present in the dry season too, which points to tracing variability rather than flooding alone [pending F1];
3. that recent retreat carries little short-horizon signal here, while a permanence-defined target is learnable (42.3%).

**What they already know (never claim these as discoveries):** terrain-height geolocation errors in radar; dry sand looking dark
in C-band radar; seasonal inundation of the floodplain.

**What they'd ask that you can't answer yet:** How does this compare with CEGIS's annual predictions? What happens at
the protected stretches? Does the share change with river stage, using actual FFWC gauge data?

**Who to ask** (verify current affiliations before writing; the first is the most likely to answer a student team):
1. Faculty at the **Institute of Water and Flood Management, BUET** (e.g. Prof. Md. Munsur Rahman, who works on river erosion and morphology).
2. Researchers at **CEGIS, Dhaka** (the erosion prediction team).
3. International Jamuna morphology researchers (e.g. Prof. Jim Best, University of Illinois; Prof. Philip Ashworth,
   University of Brighton). Less likely to reply; send a short, specific question.

**Email:**
> Subject: 30-minute review request — Sentinel-1 bank retreat on the Jamuna (student project)
>
> Dear Professor [Name],
> We are a university team in Bangladesh studying Jamuna bank retreat from Sentinel-1 radar (271 passes, 2015–2025,
> Kazipur–Chauhali, 871 transects). One result surprised us: 56% of apparent 28-day retreats of 40 m or more are gone six
> months later, in the dry season as well as the monsoon. We are testing whether this is measurement variability or
> inundation, using protected stretches as a control.
> Would you have 30 minutes in the next three weeks to tell us where our method is weakest? Our methods, data and
> code are public: [GitHub link]. A two-page summary is attached.
> Thank you for considering it,
> [Names, university, contact]

---

## SECTION E — Reproducibility

| Item | State today | Verdict |
|---|---|---|
| Pinned dependencies | `requirements-lock.txt` (exact versions); Python version only stated in a comment (3.13.16); `app/package-lock.json` | Almost: pin Python in the Dockerfile and `pyproject.toml` |
| Data source | AWS `sentinel-s1-l1c` (Requester Pays) and `sentinel-cogs`; product IDs in `data/processed/s1_catalog.json` | **Fragile:** an external bucket can change or close. Raw cache (~11 GB) is not archived |
| Raw → numbers | `scripts/run_pipeline.sh` reported a byte-for-byte rebuild on 6 Oct 2026 (commit 8711680) | Verified once, by us, in one environment |
| Processed → metrics | Features, labels, model and metrics are committed | Reproducible offline, *if* a job re-derives them (none exists) |
| CI | **No `.github/workflows`** | **Missing** |
| Archive DOI | None | **Missing** |

**Tiers of claims:**
- **Tier 1, offline from committed files:** precision@20, CIs, Brier, ECE, the spatial hold-out, ablation, the 56% share.
- **Tier 2, needs the external archive:** the 20 m error, the 100 m shift, H = −26.6 m, IoU, 271/271 passes.
- **Not a scientific claim:** 112 s per pass and the 2.9 h latency are environment-specific. Quote them as "measured on [date],
  4 vCPU", never as properties of the method.
- **Context only, not NadiNet's:** the 50,000–200,000 displacement figure.

**Steps to close:**
1. A GitHub Actions workflow:
   - `pytest`;
   - `python -m src.models.evaluate --rerun-reason "CI reproducibility"` against a temporary copy of the outputs, then a diff against
     the committed `test_results.json`. **This must not append to the real `test_runs.log`, and it must be read-only:
     it is a reproduction, not a new score.**
2. Deposit on Zenodo:
   - the processed σ⁰ cache, or at least the windows of the 16+8 validation pairs;
   - the S2 scenes;
   - a manifest of product IDs with SHA-256 checksums;
   - the repo at a tag.

   This gives you a DOI.
3. Pin `python:3.13.16-slim` in the Dockerfile.
4. Add a `REPRODUCE.md` listing each number → command → tier.

**Failure modes:** the bucket goes Requester-Pays-only or is deleted; ESA reprocesses products under new IDs; LightGBM or
NumPy output changes across versions; GDAL/rasterio changes how HTTP reads behave; Node 14→next upgrades break the app (the app isn't part of the science).

**Reproducibility statement (for the paper):**
> "All code is at [GitHub] (tag v3.x) and archived at [DOI]. Processed inputs for every reported metric are in the
> archive; `make reproduce-tier1` regenerates all forecast metrics offline and is run in CI. Validation statistics
> (tier 2) require the listed Sentinel-1 and Sentinel-2 products, identified by ID and checksum; the processed windows used
> are archived. Timing figures are environment-specific and reported for information only."

---

## SECTION F — Pre-registered falsification tests

Commit **all four protocols to `docs/VALIDATION.md` by Tue 15 Dec 2026**, in one commit, before running any of them.

| Test | Hypothesis | Data and method | Metric and threshold (fixed now) | Run date (once) |
|---|---|---|---|---|
| **F1 Flicker vs flood** | H1a: at least half of the reversal at *eroding* segments is real temporary movement, not flicker. H1b: reversal rises with river stage. | **Control** = transects on protected stretches (Sirajganj town works, bridge guide bunds), listed by name *before* computing anything, plus any `near_bridge` flags. Compare the apparent-retreat rate and reversal share between control and other segments. Logistic regression of reversal on the in-belt water anomaly at the forecast date. **Train years only for the main result; test years as a replication.** | H1a fails if the control reversal share ≥ 0.8 × the non-control share. H1b fails if the stage-coefficient 95% CI includes 0. | 18 Dec 2026 |
| **F2 Track 114** | The geolocation shift on an ascending pass is *eastward*, at 86.5 m / tan θ₁₁₄ ± 30%; the non-persistence share is > 50%. | About 6 dry-season S1/S2 pairs on track 114; bank tracing uncorrected and corrected; non-persistence computed on all track-114 passes that have the 6-month window. | Fails if the shift is westward or outside ±30%, or the share is ≤ 50%. | by 3 Jan 2027 |
| **F3 2026 prospective** | The frozen model (rev `df83b06`) beats persistence on 2026 forecast dates; the non-persistence share is > 50%. | All 2026 forecast dates with complete labels on the run date (about Jan–mid-Jun 2026); same label rule. | Report the per-date counts. The model "passes" if its mean precision@20 > persistence's. No significance claimed (few dates). | 15 Jan 2027 |
| **F4 Random null** | Persistence is no better than random; the model is better than random. | Test years 2023–25; per date, the expected precision of a random 20 = the share of positives among *labelled* segments; the same averaging as the ledger; block bootstrap (blocks of 3, 4,000 draws). | Persistence "≈ chance" if the CI of (persistence − random) includes 0. | 18 Dec 2026 |

- **Reporting rule:** every result goes into the ledger the same day, as Measured or Not met.
- **Pitch changes if a test fails:**
  - **F1 fails (it's mostly flicker):** the finding becomes "more than half of satellite-seen bank retreat is measurement noise,
    so every forecast that uses raw retreat as its label is graded on noise." That's still publishable and still memorable.
  - **F2 or F3 fails:** "the finding holds on one geometry and the 2015–25 record; it did not hold on [X]."
  - **F4 shows persistence above chance:** drop candidate #3 entirely.

---

## SECTION G — Memorable finding

- **Sentence (choose after F1):**
  - if flooding dominates: *"More than half the riverbank a satellite sees vanish comes back within six months."*
  - if flicker dominates: *"More than half the riverbank a satellite sees vanish was never really gone."*
- **Image:** one transect's bank position over a year, with the 6-month window shaded. Red dots for "apparent loss" that came back,
  black for real loss. Choose the segment by a rule, not by eye.
- **Number:** **56%** (with the caveat on the slide: "of apparent 28-day retreats ≥ 40 m, 2015–2025, one track").
- **The question a judge asks a colleague:** "So most of what the satellite calls erosion is fake? Then what are other forecasts trained on?"
- **Why someone would cite it:** a measured reversal share, plus a recommended permanence criterion, for anyone who uses satellite
  bank lines as erosion labels.

---

## SECTION H — Comparison with real award winners

**I won't name 10 ISEF winners.** I could verify only a few from the web today. Inventing the rest would break the
same honesty standard this audit applies to NadiNet. Verified examples:
- **Sruti Peddi, "FloodCast: Real-Time Flood Mapping and Prediction in Southeast Asia Using Remote Sensing Data":**
  a NOAA "Taking the Pulse of the Planet" award at ISEF 2024, and a USAID Science for Development award in 2023
  (listed by NOAA and USAID). Whether it also won a category Grand Award wasn't confirmed.
- **Evan Budz (2026), Gordon E. Moore Award:** an AI imaging robot that finds and measures microplastics in water. It's environmental, but not
  remote sensing.

**What NadiNet can learn from FloodCast-type winners:** the same domain (remote sensing for flood and river hazards) and a
clear humanitarian use. The award went to a working pipeline with a regional story; that shows **applied work does win
special awards, but top awards usually need a clear new finding.**
- **Where NadiNet is likely stronger:** pre-registration, test-once scoring, the leakage test, the claims ledger. That rigour is rare at any fair.
- **Where NadiNet is weaker:** no single new scientific finding stated up front; a single site.

**To build a real comparison set:** read the Society for Science full-awards releases for 2022–2025 (Earth & Environmental
Sciences and Engineering categories), and the NOAA and USAID special-award pages. List the top three per year with their abstracts from the
ISEF Project Abstracts database. About 2 hours of reading.

**Honest assessment:** today NadiNet is at the level of a **strong category or special-award project**, not a top award.
The shortest path to the top tier is to state and test one finding about the river and the sensor (Sections B and F), not to
add features.

---

## SECTION I — Rectification plan (sorted by impact × chance of success ÷ effort)

| # | Closes | Change | Proof | Claim gained | Claim removed if not done | Days | Risk if skipped |
|---|---|---|---|---|---|---|---|
| 1 | 4, 1 | Commit the F1–F4 protocols | Git commit dated before any results | "Pre-registered" | Any "proven" wording | 0.5 | Everything after is post hoc |
| 2 | 1, 6 | Run F1 (flicker vs flood) | F1 result in the ledger | The surviving sentence from G | "Floods look like erosion" as a discovery | 2 | The central finding stays ambiguous |
| 3 | 2, 1 | Run F4 (random null) | F4 in the ledger | "Persistence ≈ chance" (if true) | Candidate #3 | 1 | An unverified claim slips into the pitch |
| 4 | 2 | Bootstrap CI on the 20 m median; error-distribution figure | Values in `mask_validation.json` | "20 m (95% CI a–b)" | Bare "20 m" in the paper | 1 | Reviewer question 2 |
| 5 | 2, 5 | Literature review (20–30 papers) | `docs/RELATED_WORK.md` with citations | Any novelty claim | All novelty claims | 3 | Novelty claims fall apart in front of an expert |
| 6 | 3, 4 | F3 (2026 prospective) | Scored once on 15 Jan | "Held on an unseen year" | "Generalizes in time" | 2 | Generalization stays single-period |
| 7 | 3, 4 | F2 (track 114) | Shift and share measured | "Holds across two geometries" | "Track-agnostic" | 4 | One-geometry critique |
| 8 | 5 | Reproducibility: CI workflow, Zenodo DOI, pinned Python, REPRODUCE.md | A green CI run; a DOI | "Reproducible, archived" | "Anyone can reproduce" | 2 | Auditor rejects tier-2 numbers |
| 9 | 5 | One domain-expert review | A written reply | "Reviewed by [role]" | "Expert-validated" | 1 + waiting | No external check |
| 10 | 5 | Paper draft (Section C) | A complete draft | "Manuscript in preparation" | "Published" | 5 | No publication path |
| 11 | 2 | Permanence-quantile sensitivity (median, 40th percentile) | Supplement table | "Robust to the permanence rule" | — | 1 | Reviewer question 3 |

**Total:** about 22 working days. Items 1–4 and 6 (about 7 days) are the minimum honest set before 28 Jan.

---

## SECTION J — What's still missing after all of this

- **Still missing:** field truth; a second river; independent gauge stage data.
- **Can't be fixed by 28 Jan:** a second river with its own hold-out; any real user or pilot; peer-reviewed publication.
- **Never say, even after everything:**
  - "works on any river";
  - "published" or "peer-reviewed" (until accepted);
  - "warns families" or "saves lives".
- **Three questions that could still end it, with answers:**
  1. *"It's one reach, so it's a case study."*
     "Yes. The contribution is a measured, falsifiable statistic plus a protocol that anyone can run on another river; we
     tested it on a second geometry and an unseen year."
  2. *"Your labels come from the same radar, so the 42% is circular."*
     "Shared sensor bias is possible and is our main limitation. Future information is ruled out by a test that catches a planted leak.
     The protected-stretch control bounds the noise floor."
  3. *"Any river scientist knows banks flood and drain."*
     "Yes, qualitatively. What we add is how much, pass by pass for ten years, and that most of it shows up in the dry season too. That
     changes how satellite erosion labels should be built."

---

## SECTION K — Final verdict

| # | Question | Answer |
|---|---|---|
| 1 | At ISEF top-award level today? | **No.** The rigour is at that level; the new-knowledge claim isn't. |
| 2 | Single most important change? | Turn the 56% non-persistence measurement into a pre-registered, decomposed finding (F1). |
| 3 | Single biggest risk? | F1 shows the 56% is mostly flicker *and* the team hides it. The result itself is fine either way; hiding it isn't. |
| 4 | The sentence a judge remembers? | "More than half the riverbank a satellite sees vanish comes back within six months." (wording after F1) |
| 5 | Would a journal accept it for review today? | **With revisions.** Major ones, in an applied journal. |
| 6 | Would a domain expert learn something new? | **A little.** More after F1. |
| 7 | Would a reproducibility auditor accept every number? | **Almost.** Tier 1 yes once CI exists; tier 2 needs an archive DOI; timing figures don't count. |
| 8 | Would a future researcher cite it? | **Maybe.** Yes for the reversal statistic, if published. |
| 9 | Shortest path? | Pre-register F1–F4 (15 Dec) → run F1/F4 (18 Dec) → literature review → F3 (15 Jan) → paper draft and expert review. |
| 10 | Do first? | Commit the F1–F4 protocols to `docs/VALIDATION.md` before running anything. |

NadiNet is at strong special-award level today. It can reach ISEF gold-medal level by turning its 56% non-persistence measurement into a pre-registered, decomposed and replicated finding (F1–F4) and putting it on the cover of a paper. The single thing the team must do first is commit the F1–F4 protocols to git before running a single one of them.

---

Sources checked: [NOAA ISEF special award winners](https://www.noaa.gov/office-education/outreach-communication/international-science-and-engineering-fair/special-award-winners),
[USAID 2023 ISEF winners](https://uatweb.usaid.gov/sites/default/files/2023-06/2023%20ISEF%20Winners%20TAGGED%20%281%29.pdf),
[Society for Science: Gordon E. Moore Awards](https://www.societyforscience.org/isef/awards/gordon-e-moore-awards),
[Society for Science: 2023 full awards](https://www.societyforscience.org/press-release/regeneron-isef-full-awards-2023/).

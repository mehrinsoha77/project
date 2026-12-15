# Validation protocol

**Status: fixed before the test years were scored.** This file and the success
criteria in the README were committed before `python -m src.models.evaluate`
was first run; `git log -- docs/VALIDATION.md` shows the order. Any change
after the first test run is listed at the bottom with its reason.

One comparison decides the project:

> Does the model rank at-risk bank segments better than persistence on
> years it never saw?

## Unit of prediction

* **Segment** — a 200 m stretch of one mainland bank, represented by one
  transect cast perpendicular to a fixed baseline (871 transects, both banks,
  Kazipur to Chauhali, 24.10–24.85 °N).
* **Forecast date** — every Sentinel-1 pass of descending relative orbit
  150. A forecast is issued right after a pass and uses only passes at or
  before it.
* **Target** — did the segment's bank move landward by at least the
  threshold between the forecast pass and the pass nearest to 28 days later
  (accepted only if within ±8 days)?

## Label

```
b0  = median of b over the passes in [t - 24 d, t]
b1  = median of b over the passes within +-12 d of t_target      (t_target = pass nearest t + 28 d, accepted if within +-8 d)
bp  = 25th percentile of b over the passes in [t_target, t_target + 180 d]   (at least 4 passes)
R   = b1 - b0          retreat observed in the 28-day window
P   = bp - b0          retreat still there through the next low water
y   = 1[ R >= threshold and P >= threshold ]
threshold   = max(20 m, 2 x median bank-position error vs Sentinel-2)
major event = R >= 100 m and P >= 100 m
```

The medians remove single-pass flips (a side channel opening or closing).
The permanence term removes inundation: low land next to the bank floods in
June–August and drains in September–November, which moves the water edge by
hundreds of metres without any erosion. A 180-day window always contains
low-water passes. Labels may use future passes; features never do.

## Splits

| Split | Years | Use |
|---|---|---|
| Train | 2015–2021 | fit the model |
| Validation | 2022 | choose hyper-parameters from a fixed grid, fit isotonic calibration, set alert-tier thresholds |
| Test | 2023–2025 | scored **once** |

* **Temporal hold-out**: as above.
* **Spatial hold-out**: train on the upstream (northern) half of each bank
  (split at the median chainage), tune and calibrate on upstream 2022, test
  on the downstream half in 2023–2025.
* **No leakage**: every feature is as-of the forecast date.
  `tests/test_no_leakage.py` rebuilds the feature table from positions
  truncated at random dates and fails if any value changes; it also proves it
  can catch a planted leak. No location features (chainage, bank side) are
  given to the model. No water-level *forecasts* are used anywhere (none were
  available); river stage is proxied by observed in-belt water area.

## Methods compared

| | Score |
|---|---|
| **B0 persistence** | retreat over the last 84 days of the current bank (3-pass median) |
| **B1 history** | retreat over the previous 12 months of the permanent bank (6-month 25th percentile) |
| **M1** | LightGBM on the feature table, isotonic-calibrated on 2022 |

## Metrics

* **Precision@20** per forecast date: share of the 20 highest-ranked
  segments that lost at least the threshold within 28 days. Reported as the
  mean over test dates, and over monsoon (Jun–Oct) dates.
* **Difference M1 − B0** in per-date precision@20, with a 95% interval from
  a moving-block bootstrap (blocks of 3 consecutive forecast dates,
  4,000 resamples) because consecutive dates share overlapping windows.
* **Recall of major events**: share of (segment, date) pairs with
  R ≥ 100 m whose segment was in the top 20 beforehand.
* **PR-AUC**, **Brier score**, **reliability diagram** (10 fixed bins).
  Baselines are isotonic-calibrated on 2022 the same way, so Brier scores
  compare like with like.
* **Detection accuracy**: water-mask IoU and median bank-position error
  against cloud-free Sentinel-2 (MNDWI) scenes within ±2 days.
* **Ablations**: drop each feature group, retrain with M1's settings,
  recalibrate on 2022, report the change. Reporting only — never used to
  pick the model.

## Success levels (evaluated mechanically in `src/models/evaluate.py`)

| Level | Criterion |
|---|---|
| Minimum | median bank-position error ≤ 20 m **and** detection ran on every catalogued pass 2015–2025 |
| Good | M1 beats B0 on test precision@20 with a bootstrap 95% interval that excludes zero |
| Strong | Good, **and** the same on the spatial hold-out, **and** a lower Brier score than B0 |

If the model does not beat persistence, that is reported plainly. Cloud-proof
detection plus a persistence ranking is still useful, and the negative result
is a finding.

## Test-once rule

`src/models/evaluate.py` refuses to run a second time unless
`--rerun-reason` is given; every run is appended to
`data/processed/metrics/test_runs.log` with the git revision.

## Deviations from the v3.0 spec (decided before the test run)

* **Water level**: FFWC gauges and GloFAS could not be reached from the build
  environment; a radar-derived stage proxy (open water inside the braid belt)
  is used instead. Loaders for FFWC/GloFAS CSVs exist for later use.
* **Ingestion**: Sentinel-1 GRD read from the public AWS archive instead of
  Earth Engine (no EE credentials in the build environment). The EE scripts in
  `gee/` implement the same method but produced none of the results.
* **Coherence** and the **neural-operator surrogate** were not built; the
  ledger says so instead of reporting a number.

## Changes made before the first test run (with reasons)

All decided on training-period data (2015–2017 bank positions and
2017–2019 Sentinel-2 pairs); no 2022–2025 outcome had been computed.

1. **Geolocation correction.** Sentinel-1 banks were ~100 m west of
   Sentinel-2 banks on both sides (GCP terrain height). A constant terrain
   height, fitted on 2017–2019 pairs, now corrects the range position; the
   validation statistics use the other pairs.
2. **Optical reference for bank error** = active channel (water + bare sand,
   MNDWI > 0 or NDVI < 0.15), because C-band sees dry sand as dark as water.
   IoU against open water alone is reported too.
3. **Label definition.** The first version (forward minimum over 36 days)
   turned single riverward flips into false retreats and could not separate
   monsoon inundation from erosion: in 2015–2017, landward jumps > 200 m hit
   13% of consecutive passes, clustered in June–August and reversed in
   September–November. Replaced by the median/permanence definition above.
   Features moved to the same robust positions (3-pass median; 6-month 25th
   percentile), and `inundation_m` was added to the stage group.
4. Transect count is 871 (baselines rebuilt from the corrected 2015 masks).

## Changes after the first test run

The test years were scored once (`data/processed/metrics/test_runs.log`).
Nothing that affects the model, labels or metrics changed afterwards. Added
afterwards, as reporting only:

* a sensitivity analysis excluding positives with retreat > 300 m or > 500 m
  (`metrics/sensitivity_large_events.json`): the model still beats
  persistence (+26.6 pts, 95% CI +19.8 to +34.6 at 300 m);
* export fixes (PDF brief path, smaller radar previews) — presentation only.
* export ranking matched to the evaluation (12 Dec 2026, presentation only). The dashboard
  export used to rank every place on a date and break ties its own way, while the evaluation
  ranks only places whose 28-day outcome was measured, with its seeded tie-break. On 15 test
  dates the export's model top 20 differed by one hit, and on 3 dates (2024-02-25, 2024-03-08,
  2024-10-10) its persistence top 20 differed a lot. `src/api/export.py` now takes the ranks
  from the same frame the evaluation scored (`match_evaluation_ranks`); places with no measured
  outcome (2,325 of 48,454 rows on test dates) are ranked after the scored ones. Nothing was
  re-scored and no metric changed: the export's top-20 hits now equal `test_results.json` on
  all 65 dates (`tests/test_export_ranks.py`).

## Pre-registered tests, Dec 2026 (WORTEC 2027)

Rules for every test below:
1. **The protocol is committed before the test runs.** Git dates are the proof.
2. **Each test runs once,** on the date given. A rerun needs `--rerun-reason`, and it's logged.
3. **The result goes into `docs/CLAIMS_LEDGER.md` the same day,** whatever it shows.
4. **Frozen:** no model, label, feature or threshold changes. The 2023–25 test years are never re-scored.
5. **Disclosure:** before these protocols were written, the following had been looked at:
   - the overall came-back share (56.4%; 26,099 events, 14,711 came back);
   - its monsoon/dry split (61.1% / 53.8%) and its train/test split (57.3% / 55.2%);
   - the stage proxy's min/median/max over the 271 passes (86.8 / 573.0 / 1191.1 km²).

   **Nothing was looked at for the control stretches,** and no decomposition was computed.

### F1: what is the 56.4% made of? (three-way decomposition plus a residual; run once on 18 Dec 2026)

**Question.** Of the came-back events (window retreat R ≥ 40 m that isn't there through the next low water,
P < 40 m), what fraction is
- (a) **flooding** that drains;
- (b) **noise**: tracing artefacts from side channels, sand bars or mask errors;
- (c) **real temporary** bank movement;
- and what fraction is **unexplained**?

**Control stretches** (`src/analysis/controls.py`; chosen from geometry only, before any bank position at them was opened):

| Name | Bank | Chainage | Transects | Why it can't retreat |
|---|---|---|---|---|
| Sirajganj town protection | W | 43.3–47.7 km (`W-43300` … `W-47700`) | 23 | Hard point and town embankment along the riverfront of Sirajganj town (24.460 N, 89.705 E) ±2.2 km |
| Bangabandhu Bridge guide bunds | W | 52.3–53.9 km (`W-52300` … `W-53900`) | 9 | Within 1.5 km of the bridge axis (`near_bridge`) |
| Bangabandhu Bridge guide bunds | E | 54.7–57.3 km (`E-54700` … `E-57300`) | 14 | Same |

- **Changing the town extent:** a public source for the exact hard-point extent wasn't found, so the town range is the town's riverfront.
  Before the run it may be **narrowed, never widened,** from a BWDB drawing, in a commit made before 18 Dec.
- **If the protection itself failed:** news reports describe 80–100 m sections of the town protection eroding in some years.
  The validity check below catches that.

**Classification** (`src/analysis/decompose.py`). Every label row with R and P defined is used. All conditions use the label definitions above.
- **Event:** R ≥ 40 m. **Came back:** event with P < 40 m.
- **Stage class H** (high, rising): the stage proxy (open-water area of the braid belt, km²) at the target pass is ≥ the
  75th percentile of all 271 passes, **and** higher than at the forecast pass. Everything else is **O**.
- **Coherent (C):** at least one neighbouring transect on the same bank (±200 m) also has an event on the same forecast date.
  Otherwise **isolated (I)**.
- **Control noise rate per cell:** q[s,c] = control came-back events in (s,c) ÷ control rows in s.
  Expected noise at non-control transects: noise[s,c] = min(n[s,c], q[s,c] × m[s]), where m[s] is the non-control rows in s.
- **The four parts.** They're shares of N, the came-back events at non-control transects, and they add to 100%:
  - **noise** = Σ noise[s,c]
  - **flooding** = (n[H,·] − noise[H,·]): events on high rising stage beyond noise
  - **real temporary** = n[O,C] − noise[O,C]: coherent events on other dates beyond noise
  - **unexplained** = n[O,I] − noise[O,I]: isolated events on other dates beyond noise
- **Pooling,** fixed on the full data: if a stage class has < 5 control came-back events in either coherence class, its rate is
  pooled over coherence; if it has < 5 in total, one rate is used for both stage classes. The pooled noise is split in
  proportion to the non-control events.
- **CIs:** 95% percentile, from a moving-block bootstrap over forecast dates (blocks of 3; 2,000 replicates; seed 20261218).
- **Periods:** main result on all years (2015–2025, as for the 56.4%); also reported separately for 2015–2021 and 2023–2025.

**Validity check, reported alongside the result.** If the control stretches' *permanent* retreat rate (R and P ≥ 40 m per row) is
≥ 50% of the non-control rate, the controls aren't fixed banks. The result is then flagged "control contaminated: noise likely
overestimated". All four numbers are still reported.

**Changes from the request that defined this test, and why:**
- **(a) "reverses within the same dry season (before November)" is replaced by "high and rising stage".** Every came-back event
  already reverses within six months by definition, so the timing adds nothing measurable. The stage condition is what
  separates flooding.
- **(b) "appears in a control stretch with the same magnitude" is measured as a rate.** A single event at a non-control bank can't be
  matched to a control event, but the control rate per stratum estimates how many came-back events noise alone produces.
- **(c) "persists 6+ months but returns within 24 months" contradicts the question.** Events that persist six months are, by
  definition, not among the 56.4%. So (c) here is *coherent* came-back events beyond noise on normal stage. The request's
  slow-return question is answered separately, as **F1-S**.
- **An unexplained residual is added,** so the parts add to 100% without forcing events into a category.

**F1-S (secondary): slow returns.** Of the events that **stayed** gone (R and P ≥ 40 m) at non-control transects, the share whose
bank is back within 40 m of the forecast-date position two years later. That position is the median over passes within ±45 days of
t + 730 days, with at least 2 passes. Events without that data are counted as "no data". It's reported, never mixed into F1.

**Output:** `data/processed/f1_decomposition.json`, with `flooding_pct`, `noise_pct`, `real_temporary_pct` and
`unexplained_pct`. Each has a value, a 95% CI and a label. The file also holds the counts per cell, the pooling used, the
validity check, the by-period results and F1-S. The run is logged in `data/processed/metrics/f1_runs.log`.
`scripts/f1_decomposition.py` refuses to run while these protocol files have uncommitted changes, and refuses a second
run without `--rerun-reason`.

**Reporting rules:**
- **Every percentage is reported, whatever it shows.** A category under 5% is "small but present", never rounded to zero.
  Categories are never merged.
- **The headline clause** (`docs/FINAL_GOAL.md`) is chosen by the **largest** category. If the 95% CIs of the two largest
  overlap, the clause names both.

### F5: does the finding hold on a second reach of the Jamuna? (run once, after F1; must be in the ledger before the deck is final)

**Why the reach in the request was replaced.** The request named "Sirajganj to Bhuapur, ~40 km, 20 segments".
- **It isn't a second reach.** Sirajganj town (24.460 N, 89.705 E) and Bhuapur (24.458 N, 89.867 E; Wikipedia) are at the same
  latitude, about 16 km apart *across* the river, and both lie inside the main reach (24.09–24.85 N, 89.56–89.98 E).
- **The size doesn't add up.** 20 segments of 200 m is 4 km, not 40 km.
- **Run as written,** it would re-measure data that F1 already uses. It wouldn't be a generalization test.

**Reach (pre-registered; the team confirms it in a commit before the run):** the Jamuna **upstream** of the main reach, from its
northern edge at 24.85 N to 25.20 N (towards Bahadurabad Ghat). That's about 40 km, imaged by the same track 150.
- **Transects:** the same code and spacing (`src/banks/transects.py`, 200 m), which gives about 200 per bank. **All of them are used**,
  not a sample of 20.
- **Downstream alternative:** if the team chooses the reach below the main one (23.90–24.09 N, to the Padma confluence), that
  choice is committed before any mask is processed there.

**Data and labels:**
- **Passes:** the track-150 passes from 1 May 2023 to 30 Jun 2024. That covers the 24-day start window, the 28-day target and the 180-day permanence window.
- **Forecast dates:** June–November 2023 (one monsoon season, as requested).
- **Labels:** the same rules as the main reach (R and P, threshold 40 m, `src/labels/make_labels.py`). The same geolocation
  correction and mask settings, unchanged.

**Measurement:**
- **The came-back share:** came-back events ÷ events.
- **The F1 decomposition, with the same code.** Unless the second reach has its own pre-listed protected stretch, the **noise
  rates q[s,c] are taken from the main reach's controls for the same forecast dates**. That assumes the tracing noise per row is
  similar on both reaches, and the report says so.

**Prediction, fixed now:** the second reach's **flooding + noise share** is within **±10 percentage points** of the main reach's
flooding + noise share **for the same forecast dates (June–November 2023)**. The came-back shares are also reported side by side.

**Decision:**
- **Within ±10 points:** "the finding held on a second reach of the Jamuna" is earned.
  "Generalizes to braided rivers" is **not** earned: two reaches of one river aren't braided rivers in general.
- **Outside ±10 points:** the claim becomes "the finding holds on one reach of the Jamuna; a second reach showed [X]%."

**Output:** `data/processed/f5_generalization.json`, logged in `data/processed/metrics/f5_runs.log`. Runs once.

**Feasibility:** it needs the S1 GRD scenes from the Requester Pays bucket (the team's AWS credentials) and the pipeline run
on the new reach. At about 112 s per pass for about 35 passes, that's roughly 1–2 hours of processing plus downloads.
Not started on 12 Dec 2026.

### F4: is "it eroded recently" better than a random pick? (pre-registered 13 Dec 2026; run once, right after this commit)

**Question.** On the 65 held-out forecast dates (2023–2025), are persistence and the model better than 20 stretches picked at random?

**Inputs (nothing is re-scored):**
- **Model and persistence:** their per-date precision@20, read from `data/processed/metrics/test_results.json`
  (`temporal.M1_minus_B0.per_date`, written by the one scoring run on 6 Oct 2026). They're read, not recomputed.
- **Random:** the test labels `data/labels/test_2023_2025.parquet`. It holds 46,129 rows on 65 dates with a positive rate of 5.459%.
  That's the same row count, date count and positive rate as `test_results.json`, so the eligible stretches per date are the same.

**Method** (`scripts/f4_random_baseline.py`):
- Per date, draw **4,000** random sets of 20 eligible stretches. Each draw gives every row a uniform random score and
  calls the **same `precision_at_k` function** the ledger uses (`src/models/metrics.py`), so the denominators match.
  The random precision for the date is the mean over the 4,000 draws. Seed 20261213.
- Per-date differences: persistence − random, and model − random.
- **CIs:** `moving_block_bootstrap` from `src/models/metrics.py` (blocks of 3 dates, 4,000 replicates, the ledger's seed). That's the same
  procedure as the headline +38.2 pts.

**Decision, fixed now:**
- **Persistence:**
  - If the 95% CI of persistence − random **includes 0**, the claim "persistence is no better than chance" is earned.
  - If it's **entirely above 0**, persistence is above chance and the "≈ chance" claim is dropped.
  - If it's **entirely below 0**, the claim is "persistence did worse than a random pick".
- **Model:** "better than a random pick" is earned only if the CI of model − random is entirely above 0.

**Disclosure.** The overall test positive rate (5.5%) and persistence's mean precision@20 (4.1%) were already in the ledger.
So the sign of the mean difference could be guessed before the run; the CI couldn't.

**Date.** The plan (FINAL_PLAN §4.3) set 18 Dec. It's run right after this commit instead, because every input is already stored
and no new data is involved. The commit order is the proof that the protocol came first.

**Output:** `data/processed/f4_random_baseline.json`, logged in `data/processed/metrics/f4_runs.log`. A second run needs
`--rerun-reason`.

### F3: 2026 prospective test with the frozen model (pre-registered 13 Dec 2026; run once on 15 Jan 2027)

**Question.** Does the frozen model still beat persistence on 2026, a year that didn't exist when it was trained and tested?

**Frozen model:** rev `df83b06` (6 Oct 2026), files unchanged, checked by SHA-256 before the run:

| File | SHA-256 |
|---|---|
| `data/processed/models/m1_lgbm.txt` | `13cb78b1fbce9438a89496733b2d57749efe1357199ced9cacf251f6960dc09a` |
| `data/processed/models/calibrators.pkl` | `a27730d88a0e3c6114247f8ac6c3df84daf61f8fdc61bcf09bcb0d27f849678d` |
| `data/processed/models/m1_params.json` | `425326aa9c54c77c6afbfdc65e4583edf6d063f9aa63654661fdef4125cbe651` |

**Data:**
- **Passes:** the Sentinel-1 track-150 passes over the reach from 1 Jan 2025 to the run date (2025 for the 365-day feature history).
  They're processed with the same pipeline, geolocation correction and mask settings as v3.0.
- **Satellite:** Sentinel-1A only. Sentinel-1C passes are added only if a consistency check passes first. On every date where
  S1A and S1C imaged the reach within 6 days of each other, the median absolute difference in bank position over all
  transects must be ≤ 20 m (the bank-line error). The check and its result are logged before any label is opened.

**Forecast dates:** every 2026 pass date t whose label is complete on 15 Jan 2027. That means it has a target pass and at least 4 passes in the
180-day permanence window, as in §Label. That's expected to be about Jan to mid-Jun 2026. The list is fixed by that rule, not chosen.

**Labels, features, baselines:** the same code and thresholds (40 m), unchanged. Persistence is B0 (`ret_84_m`), as in the test.

**Report:**
- per-date precision@20 for the model and for persistence;
- their means and the number of dates;
- the 2026 came-back share (events with R ≥ 40 m and P < 40 m ÷ events with R ≥ 40 m).

**Decision:**
- The model **passes** if its mean precision@20 is greater than persistence's mean on these dates.
- With so few dates, **no significance is claimed** and no CI is used in the decision. The moving-block CI is reported for
  information only.

**If it can't run on 15 Jan** (no data access, pipeline failure), that's recorded in the ledger as "not run" with the reason, never
as a result.

**Output:** `data/processed/f3_prospective_2026.json`, logged in `data/processed/metrics/f3_runs.log`. Runs once.

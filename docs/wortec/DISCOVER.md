# `/discover`: the two booth screens (Module 8)

`/discover/1` (the monsoon frame, then the 56%) and `/discover/2` (the 12 Jul 2023 replay, then all 65 test days),
built to DESIGN_SPEC 2.4, 2.5 and Part 4 on a 1280 × 720 stage that scales to the window.

## Where the numbers come from
- `python -m src.claims` writes the ledger rows (`docs/CLAIMS_LEDGER.md`) from `data/labels/labels_all.parquet` and
  `data/processed/metrics/test_results.json` (the scored-once evaluation).
- `python scripts/gen_discover.py` calls the same functions and writes `app/public/data/discover.json`. The page
  components only lay its strings out. `tests/test_gen_discover.py` fails if a claim number is typed into
  `Stage.tsx`, or if the committed `discover.json` is out of date.
- Run both with the project venv (pandas, segno). Neither re-runs the evaluation.

| On screen | Value | Source |
|---|---|---|
| 56% (14,711 of 26,099) | came back six months later | labels parquet |
| Monsoon 61% · dry season 54% | 61.1% and 53.8% | labels parquet, forecast month Jun–Oct = monsoon |
| 9/20 vs 0/20, 12 Jul 2023 → 5 Aug 2023 | the replay day and its target pass | `test_results.json` per-date hits; target from `predictions/2023-07-12.json` |
| 64 of 65; lost once, 17 Oct 2025, 5 vs 6; means 8.46 and 0.82 | all test days | `test_results.json` per-date hits |
| Headline clause | "comes back" until F1 has run | `docs/FINAL_GOAL.md` table; read from `f1_decomposition.json` once it exists |

## Gate
```
cd app && npm run build && npx next start -p 3123
NODE_PATH=$(npm root -g) node scripts/check_discover.mjs --shots docs/wortec/screens
```
It reads the numbers from the ledger's own text and checks:
- the hero, caption, split, counters, pins, timeline, means and caption against the ledger;
- the 56 emptied squares and the 9 and 0 filled pins;
- the animation end frames by 2.5 s;
- the keys: → / Space / PageDown, ← / PageUp, Home, End, B / . (blank), F (fullscreen);
- that nothing is outside the stage, clipped or spilling, and that no text boxes overlap;
- that no two pins overlap, and that no banned word appears;
- offline reload of all four views through the service worker (`/discover/sw.js`, scope `/discover/`).

Screenshots: `docs/wortec/screens/discover_*`.

## Deviations from the spec, and why
- **Pins are moved apart.** On 12 Jul many of the 20 places are next to each other. At 14 px the dots stacked, and the
  map showed 3 red dots beside "9/20". Each pin that would overlap is moved to the nearest free spot (at most 34 px)
  with a 1 px leader line to its true place.
- **QR to /evidence** sits at the bottom right of step 2 (the spec places none). It is generated only when
  `NADINET_BASE_URL` is set. Until then a dashed box links to `/evidence` and says the QR comes once the public
  address is set. With a test address the QR decoded from a 1280 × 720 screenshot.
- **The "→ next" hint** appears only on the monsoon frame, as in the spec. On other steps it collided with the readout.

## Found while building: dashboard ranks vs the evaluation
The exported prediction files (`app/public/data/predictions/*.json`, used by the dashboard and `/today`) break ties
differently from the evaluation:
- **The model's top 20:** the hit count differs by one on 15 of the 65 test dates.
- **Persistence's top 20:** it differs a lot on 3 dates (2024-02-25, 2024-03-08, 2024-10-10). Many places tie on
  their last retreat there, and the evaluation breaks ties at random.

`/discover` therefore reads the evaluation, not the exports. On 12 Jul 2023 the two agree (9 and 0). The model,
labels and metrics were not changed: the test years were scored once.

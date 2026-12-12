# What the judge remembers

This is the one statement every decision is checked against. If a screen, slide, poster or sentence doesn't make it easier
for a judge to remember this, cut it.

> **A Bangla list on an upazila officer's phone, and on paper, that says which riverbanks to inspect first this fortnight.
> It is built on a finding: more than half of what satellites see the river take [F1 clause].
> Tested on years it never saw, about 8 of every 20 listed places really lost land; the usual guess got under 1.
> Nothing reaches families until a named official approves it.**

## The F1 clause (chosen by the largest category of the F1 decomposition, never before 18 Dec)

| Largest category in `data/processed/f1_decomposition.json` | Clause |
|---|---|
| `flooding_pct` | "…comes back when the flood drains" |
| `noise_pct` | "…was never really gone: it was the satellite's tracing" |
| `real_temporary_pct` | "…comes back: the bank really moves and returns" |
| `unexplained_pct` | "…comes back, and we can explain only part of why" |

- **If the 95% CIs of the two largest categories overlap,** the clause names both: "…comes back, mostly [a] and [b]".
- **A category under 5% is reported as "small but present",** never rounded to zero.
- **Until F1 is run,** the clause is "…comes back".

## Where each part is earned
| Part | Earned by | Status (updated 12 Dec 2026, after the v2 build) |
|---|---|---|
| Bangla list, phone and paper | U2, U4, U1/U1b; native-speaker proofreading | Built (`/today`, brief, notice); every Bangla string DRAFT until the native review; village names unverified (U1b) |
| "more than half … comes back" | 56.4% from `labels_all.parquet` (26,099 cases) | Measured |
| The F1 clause | F1 decomposition, run once on 18 Dec | Protocol committed; not run |
| "about 8 of every 20 … under 1" | Test years 2023–25, scored once (P@20 42.3% vs 4.1%) | Measured |
| "named official approves" | `src/alerts/send_alert.py` approval gate; U5 | Gate built; U5 chain shown on Dashboard → Warnings (`/who` screen not built) |

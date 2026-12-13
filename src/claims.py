"""The claims ledger, computed from the metrics files (spec §Claims ledger).

No claim reaches a slide, the README or the dashboard unless its status here
is *Measured*. Statuses:

* Measured – an experiment in this repository produced the number;
* Not met  – measured, and the target was missed (reported, not hidden);
* Target   – not measured yet;
* Not built – the component was not built in this run;
* Dropped  – v2.0 claims that no experiment can support.

CLI::

    python -m src.claims          # prints the ledger and writes docs/CLAIMS_LEDGER.md's table
"""
from __future__ import annotations

import json

from src import config

M = config.METRICS_DIR


def _load(name: str) -> dict | None:
    p = M / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def _ece(rel: list[dict]) -> float:
    n = sum(r["n"] for r in rel)
    return sum(r["n"] * abs(r["mean_pred"] - r["observed"]) for r in rel) / n if n else float("nan")


REPLAY_DATE = "2023-07-12"   # an ordinary test day, the one /discover/2 replays (not the worst, not the best)
MONSOON_MONTHS = (6, 7, 8, 9, 10)  # the same months as src/models/metrics.py


def _share(n: int, k: int) -> dict:
    return dict(n=int(n), back=int(k), pct=round(100 * k / n, 1) if n else None)


def finding() -> dict | None:
    """The 56%: of apparent 28-day retreats >= 40 m, the share no longer present six months later."""
    path = config.LABELS_DIR / "labels_all.parquet"
    if not path.exists():
        return None
    import pandas as pd
    L = pd.read_parquet(path, columns=["forecast_date", "window_retreat_m", "permanent_retreat_m"])
    seen = L.window_retreat_m >= 40
    back = seen & (L.permanent_retreat_m < 40)
    mon = L.forecast_date.dt.month.isin(MONSOON_MONTHS)
    years = L.forecast_date.dt.year
    return dict(all=_share(seen.sum(), back.sum()),
                monsoon=_share((seen & mon).sum(), (back & mon).sum()),
                dry=_share((seen & ~mon).sum(), (back & ~mon).sum()),
                years=[int(years.min()), int(years.max())], threshold_m=40, window_days=28, after_months=6,
                source="data/labels/labels_all.parquet: window_retreat_m >= 40, back = permanent_retreat_m < 40; "
                       "monsoon = forecast month Jun-Oct")


def test_days() -> dict | None:
    """Hits out of 20 per test date, from the evaluation that scored the test years once (test_results.json)."""
    tr = _load("test_results")
    if not tr:
        return None
    k = config.TOP_K
    rows = [dict(date=r["date"], model=round(r["model"] * k), usual=round(r["baseline"] * k))
            for r in tr["temporal"]["M1_minus_B0"]["per_date"]]
    n = len(rows)
    lost = [r for r in rows if r["model"] < r["usual"]]
    best = max(rows, key=lambda r: (r["model"], r["date"]))
    return dict(k=k, n=n, rows=rows, best=best,
                mean_model=round(sum(r["model"] for r in rows) / n, 2),
                mean_usual=round(sum(r["usual"] for r in rows) / n, 2),
                tied_or_beat=n - len(lost), lost=lost,
                source="data/processed/metrics/test_results.json, temporal.M1_minus_B0.per_date (x 20)")


def replay() -> dict | None:
    days = test_days()
    if not days:
        return None
    row = next((r for r in days["rows"] if r["date"] == REPLAY_DATE), None)
    if row is None:
        return None
    pred = config.ROOT / "app" / "public" / "data" / "predictions" / f"{REPLAY_DATE}.json"
    target = None
    if pred.exists():
        target = next((p.get("target") for p in json.loads(pred.read_text()) if p.get("target")), None)
    return dict(date=REPLAY_DATE, target=target, k=days["k"], model=row["model"], usual=row["usual"])


def f1_status() -> dict:
    p = config.PROCESSED / "f1_decomposition.json"
    if not p.exists():
        return dict(run=False)
    d = json.loads(p.read_text())
    cats = ["flooding_pct", "noise_pct", "real_temporary_pct", "unexplained_pct"]
    vals = {c: d[c]["value"] for c in cats if isinstance(d.get(c), dict) and "value" in d[c]}
    return dict(run=True, values=vals, largest=max(vals, key=vals.get) if vals else None)


def preregistered_rows() -> list[dict]:
    """F4, F3 and F5 (docs/VALIDATION.md, 'Pre-registered tests'): one row each, whatever they show."""
    rows = []
    f4 = _json(config.PROCESSED / "f4_random_baseline.json")
    if f4:
        p, m = f4["persistence_minus_random"], f4["model_minus_random"]
        pts = lambda d: f"{100 * d['mean']:+.1f} pts (95% CI {100 * d['lo']:+.1f} to {100 * d['hi']:+.1f})"
        rows.append(dict(claim="F4: persistence is no better than a random pick of 20 stretches",
                         status="Measured" if f4["persistence_verdict"] == "about_chance" else "Not met",
                         value=(f"persistence {100 * f4['mean_persistence']:.1f}% vs random {100 * f4['mean_random']:.1f}%: "
                                f"{pts(p)}, {f4['n_dates']} test dates"),
                         how="Pre-registered F4; 4,000 random draws per date, same precision@20, moving-block bootstrap"))
        rows.append(dict(claim="F4: the model beats a random pick of 20 stretches",
                         status="Measured" if f4["model_above_random"] else "Not met",
                         value=f"model {100 * f4['mean_model']:.1f}% vs random {100 * f4['mean_random']:.1f}%: {pts(m)}",
                         how="Pre-registered F4 (same run)"))
    else:
        rows.append(dict(claim="F4: persistence and the model against a random pick", status="Target",
                         how="Pre-registered F4 (docs/VALIDATION.md)"))
    f3 = _json(config.PROCESSED / "f3_prospective_2026.json")
    rows.append(dict(claim="F3: the frozen model beats persistence on 2026, a year it never saw",
                     status=("Measured" if f3 and f3.get("passed") else "Not met") if f3 else "Target",
                     value=(f"model {100 * f3['mean_model']:.1f}% vs persistence {100 * f3['mean_persistence']:.1f}%, "
                            f"{f3['n_dates']} dates" if f3 and "mean_model" in f3 else "–"),
                     how="Pre-registered F3, run once on 15 Jan 2027 with model rev df83b06"))
    f5 = _json(config.PROCESSED / "f5_generalization.json")
    rows.append(dict(claim="F5: the came-back finding holds on a second reach of the Jamuna",
                     status=("Measured" if f5.get("within_10_pts") else "Not met") if f5 else "Target",
                     value=(f"second reach flooding+noise {f5['second_pct']:.1f}% vs main {f5['main_pct']:.1f}%"
                            if f5 and "second_pct" in f5 else "–"),
                     how="Pre-registered F5 (upstream reach 24.85–25.20 N, monsoon 2023); needs the team's AWS access"))
    return rows


def _json(p) -> dict | None:
    return json.loads(p.read_text()) if p.exists() else None


def ledger() -> list[dict]:
    mv, tr, tm = _load("mask_validation"), _load("test_results"), _load("timing")
    out = []

    f = finding()
    if f:
        a, m, d = f["all"], f["monsoon"], f["dry"]
        out.append(dict(claim="More than half of apparent 28-day bank retreats of 40 m or more are gone six months later",
                        status="Measured",
                        value=(f"{a['pct']}% ({a['back']:,} of {a['n']:,}), {f['years'][0]}–{f['years'][1]}; "
                               f"monsoon {m['pct']}% ({m['back']:,} of {m['n']:,}), dry season {d['pct']}% "
                               f"({d['back']:,} of {d['n']:,})"),
                        how="Labels for every transect and forecast date (data/labels/labels_all.parquet); "
                            "monsoon = forecast month Jun–Oct"))
    f1 = f1_status()
    out.append(dict(claim="Why the retreat comes back (flooding, tracing noise, real temporary movement)",
                    status="Measured" if f1["run"] else "Target",
                    value=(", ".join(f"{k} {v:.1f}%" for k, v in f1["values"].items()) if f1["run"] else "–"),
                    how="F1 decomposition against protected control stretches, run once (docs/VALIDATION.md)"))

    if mv:
        ok = mv["bank_error_median_m"] <= 20.0
        out.append(dict(claim="Radar bank lines match Sentinel-2 within a median of 20 m",
                        status="Measured" if ok else "Not met",
                        value=(f"median {mv['bank_error_median_m']:.0f} m, 90th pct {mv['bank_error_p90_m']:.0f} m over "
                               f"{mv['n_transect_comparisons']} transect comparisons in {mv['n_pairs']} S1/S2 pairs "
                               f"(≤{mv['max_days_apart']} days apart, independent of the geolocation fit); IoU median "
                               f"{mv['iou_median']:.2f} vs optical active channel, {mv.get('iou_water_median', float('nan')):.2f} vs open water only"),
                        how="Comparison against cloud-free Sentinel-2 L2A (MNDWI) scenes of tile 45RYH"))
    else:
        out.append(dict(claim="Radar bank lines match Sentinel-2 within a median of 20 m", status="Target",
                        how="Comparison against at least 10 cloud-free Sentinel-2 scenes"))

    if tr:
        cov = tr["detection_coverage"]
        ok = cov["passes_processed"] == cov["passes_in_catalog"]
        out.append(dict(claim="Detection runs on every pass from 2015 to 2025 for the chosen reach",
                        status="Measured" if ok else "Not met",
                        value=f"{cov['passes_processed']} of {cov['passes_in_catalog']} track-150 passes in the archive processed",
                        how="Count of passes processed versus passes available in the public Sentinel-1 archive"))
        t = tr["temporal"]
        d = t["M1_minus_B0"]["all_dates"]
        out.append(dict(claim="Model beats persistence on precision@20 for 2023–2025",
                        status="Measured" if d["lo"] > 0 else "Not met",
                        value=(f"P@20 {t['M1']['precision_at_k']:.1%} vs {t['B0_persistence']['precision_at_k']:.1%}; "
                               f"difference {d['mean']*100:+.1f} pts (95% CI {d['lo']*100:+.1f} to {d['hi']*100:+.1f}), "
                               f"{d['n_dates']} forecast dates"),
                        how="Temporal hold-out, moving-block bootstrap over forecast dates"))
        days, rp = test_days(), replay()
        lost = "; ".join(f"lost on {r['date']}, {r['model']} vs {r['usual']}" for r in days["lost"]) or "never lost"
        out.append(dict(claim="Model ties or beats persistence on almost every test date",
                        status="Measured" if days["tied_or_beat"] >= days["n"] - 1 else "Not met",
                        value=(f"tied or beat on {days['tied_or_beat']} of {days['n']} dates ({lost}); "
                               f"mean hits {days['mean_model']} vs {days['mean_usual']} of {days['k']}"),
                        how="Hits in the top 20 per test date, from the same scored-once evaluation"))
        if rp:
            b = days["best"]
            out.append(dict(claim="Replay day: the 20 places listed after the 12 Jul 2023 pass",
                            status="Measured",
                            value=(f"{rp['model']} of {rp['k']} lost ≥ 40 m by the target pass ({rp['target']}); "
                                   f"persistence {rp['usual']} of {rp['k']}"),
                            how=(f"Same evaluation; an ordinary test day, chosen as an example "
                                 f"(best day {b['date']}: {b['model']} of {days['k']})")))
        s = tr["spatial"]
        ds = s["M1_minus_B0"]["all_dates"]
        out.append(dict(claim="Model beats persistence on the downstream half of the reach",
                        status="Measured" if ds["lo"] > 0 else "Not met",
                        value=(f"P@20 {s['M1']['precision_at_k']:.1%} vs {s['B0_persistence']['precision_at_k']:.1%}; "
                               f"difference {ds['mean']*100:+.1f} pts (95% CI {ds['lo']*100:+.1f} to {ds['hi']*100:+.1f})"),
                        how="Spatial hold-out: trained upstream half, tested downstream half, 2023–2025"))
        ece = _ece(t["reliability_M1"])
        ok = ece <= 0.05 and t["M1"]["brier"] < t["B0_persistence"]["brier"]
        out.append(dict(claim="Risk probabilities are calibrated",
                        status="Measured" if ok else "Not met",
                        value=(f"Brier {t['M1']['brier']:.4f} vs persistence {t['B0_persistence']['brier']:.4f}; "
                               f"expected calibration error {ece:.3f}"),
                        how="Brier score and reliability diagram on test years (target: ECE ≤ 0.05 and Brier below persistence)"))
    else:
        for c, h in (("Detection runs on every pass from 2015 to 2025 for the chosen reach", "Count of passes processed versus passes available"),
                     ("Model beats persistence on precision@20 for 2023–2025", "Temporal hold-out with a bootstrap 95% interval"),
                     ("Model beats persistence on the downstream half of the reach", "Spatial hold-out"),
                     ("Risk probabilities are calibrated", "Brier score and reliability diagram on test years")):
            out.append(dict(claim=c, status="Target", how=h))

    if tm:
        out.append(dict(claim="Time from a pass becoming available to an updated map",
                        status="Measured",
                        value=(f"processing median {tm['processing_median_s']:.0f} s per pass on {tm['n_passes']} recent passes "
                               f"({tm['machine']}); archive latency (sensing → on AWS) median {tm['ingest_latency_median_h']:.1f} h"),
                        how="Timed end-to-end runs (download → mask → banks → features → ranked list)"))
    else:
        out.append(dict(claim="Time from a pass becoming available to an updated map", status="Target",
                        how="Timed end-to-end runs on five recent passes"))

    out.extend(preregistered_rows())

    out.append(dict(claim="Radar coherence adds predictive value", status="Not built",
                    how="Needs SLC interferometric processing; not built in this run, so no claim is made"))
    for c, why in (("24-hour collapse forecast", "Not supported by the 6–12 day revisit"),
                   ("Sub-meter risk maps", "Not supported by 10 m pixels"),
                   ("Bed shear stress and pore pressure from satellite", "No bathymetry and no ground truth"),
                   ("Zero-shot use on any river on Earth", "Each river needs its own retraining and test"),
                   ("92.4% precision on 1,500 events, 1.42 s, 1.2 GB VRAM", "Never measured")):
        out.append(dict(claim=c, status="Dropped", how=why))
    return out


def markdown_table(rows: list[dict]) -> str:
    lines = ["| Claim | Status | Measured value | How it is measured |", "|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['claim']} | **{r['status']}** | {r.get('value', '–')} | {r['how']} |")
    return "\n".join(lines)


HEADER = """# Claims ledger

No claim reaches a slide, a pitch, the README or the dashboard until its
status here is **Measured**. Every number v2.0 asserted without an experiment
is **Dropped**. A measured miss is **Not met** and stays visible.

This file is generated by `python -m src.claims` from
`data/processed/metrics/*.json` and `data/labels/labels_all.parquet`;
do not edit the table by hand.

"""

FOOTER = """

**Words that never appear in the pitch:** "world-first", "Newton-level",
"100% works", "unbreakable", "invincible", "compliant", and "safe" (except
in the line "not being on the list doesn't mean safe").

Sources for context figures used in the README (not NadiNet measurements):
see the *Sources* section of the README.
"""


def write_markdown(rows: list[dict]) -> None:
    (config.ROOT / "docs" / "CLAIMS_LEDGER.md").write_text(HEADER + markdown_table(rows) + FOOTER, encoding="utf-8")


def main() -> None:
    rows = ledger()
    (M / "claims.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False))
    write_markdown(rows)
    print(markdown_table(rows))


if __name__ == "__main__":
    main()

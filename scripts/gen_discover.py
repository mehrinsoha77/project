#!/usr/bin/env python3
"""Build app/public/data/discover.json for the booth screens /discover/1 and /discover/2.

Every number on those screens comes from here, and every number here comes from src/claims.py (the same functions
that write docs/CLAIMS_LEDGER.md): the 56% from data/labels/labels_all.parquet, the replay and the 65 test days from
data/processed/metrics/test_results.json. The page components only lay the strings out.

The replay's pins come from app/public/data/predictions/2023-07-12.json (rank and b0_rank <= 20). The script refuses
to write if their hit counts differ from the scored evaluation.

    python scripts/gen_discover.py            # QR to /evidence only if a public address is set (config/site.json)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from src import claims  # noqa: E402
import gen_brief as gb  # noqa: E402

APP = ROOT / "app" / "public" / "data"
OUT = APP / "discover.json"
MAP_W, MAP_H = 320, 512

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_LONG = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]

# FINAL_GOAL.md: the clause is chosen by the largest F1 category; before F1 has run it is "comes back".
CLAUSE = {
    None: "comes back",
    "flooding": "comes back when the flood drains",
    "noise": "was never really gone: it was the satellite's tracing",
    "real_temporary": "comes back: the bank really moves and returns",
    "unexplained": "comes back, and we can explain only part of why",
}
PLAIN = {"flooding": "flooding", "noise": "tracing noise", "real_temporary": "real temporary movement",
         "unexplained": "unexplained"}


def day(d: str, long: bool = False) -> str:
    x = dt.date.fromisoformat(d)
    return f"{x.day} {(MONTHS_LONG if long else MONTHS)[x.month - 1]} {x.year}"


def git_rev() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return "unknown"


def headline(f1: dict) -> tuple[str, str]:
    stem = "More than half the riverbank a satellite sees vanish"
    if not f1.get("run"):
        return (f"{stem} {CLAUSE[None]}.",
                "Why it comes back (flooding, tracing noise or real movement) is measured once on 18 Dec 2026; "
                "not run yet.")
    d = json.loads((claims.config.PROCESSED / "f1_decomposition.json").read_text())
    cats = d.get("headline_category") or [f1["largest"].removesuffix("_pct")]
    if len(cats) == 2:
        clause = f"comes back, mostly {PLAIN[cats[0]]} and {PLAIN[cats[1]]}"
    else:
        clause = CLAUSE[cats[0]]
    parts = []
    for c in ("flooding", "noise", "real_temporary", "unexplained"):
        v = d[f"{c}_pct"]["value"]
        parts.append(f"{PLAIN[c]} {'small but present' if v < 5 else f'{v:.0f}%'}")
    return f"{stem} {clause}.", "Measured against protected stretches: " + ", ".join(parts) + "."


WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}


def about(x: float) -> str:
    return f"under {math.ceil(x)}" if x < 1 else f"about {round(x)}"


def replay_maps(date: str, k: int) -> dict:
    reach = json.loads((APP / "reach.json").read_text())
    preds = json.loads((APP / "predictions" / f"{date}.json").read_text())
    tr = {t["id"]: t for t in reach["transects"]}
    pos = {p["id"]: p["pos"] for p in preds if p.get("pos") is not None}
    pts = {i: gb.bank_point(tr[i], v, reach["s_range"]) for i, v in pos.items() if i in tr}
    # Fit the whole reach (all transects, so the frame doesn't move with the bank lines), geographic aspect.
    lons = [t["lon"] for t in tr.values()]
    lats = [t["lat"] for t in tr.values()]
    lat0 = (min(lats) + max(lats)) / 2
    kx, ky = 111_320.0 * math.cos(math.radians(lat0)), 110_540.0
    x0, x1 = min(lons) * kx - 1500, max(lons) * kx + 1500
    y0, y1 = min(lats) * ky - 1500, max(lats) * ky + 1500
    pad = 14
    sc = min((MAP_W - 2 * pad) / (x1 - x0), (MAP_H - 2 * pad) / (y1 - y0))
    ox = (MAP_W - (x1 - x0) * sc) / 2
    oy = (MAP_H - (y1 - y0) * sc) / 2

    def xy(ll):
        return round(ox + (ll[0] * kx - x0) * sc, 1), round(oy + (y1 - ll[1] * ky) * sc, 1)

    banks = []
    for b in ("W", "E"):
        ids = sorted((t for t in tr.values() if t["bank"] == b), key=lambda t: t["chainage_m"])
        run: list[str] = []
        for t in ids:
            if t["id"] in pts:
                x, y = xy(pts[t["id"]])
                run.append(f"{'M' if not run else 'L'}{x} {y}")
            elif run:
                if len(run) > 1:
                    banks.append("".join(run))
                run = []
        if len(run) > 1:
            banks.append("".join(run))

    def pins(key: str) -> list[dict]:
        """20 pins, 14 px each. A pin that would overlap one already placed is moved outward, away from the river
        (east bank right, west bank left), in 15 px steps; (x0, y0) keeps the true place for a leader line."""
        top = sorted((p for p in preds if p.get(key) and p[key] <= k), key=lambda p: p[key])
        out: list[dict] = []
        for p in top:
            ll = pts.get(p["id"]) or (tr[p["id"]]["lon"], tr[p["id"]]["lat"])
            x0, y0 = xy(ll)
            out_dir = 1 if tr[p["id"]]["bank"] == "E" else -1
            free = lambda x, y: (9 <= x <= MAP_W - 9 and 9 <= y <= MAP_H - 30 and  # noqa: E731
                                 all((x - q["x"]) ** 2 + (y - q["y"]) ** 2 >= 15 ** 2 for q in out))
            x, y = x0, y0
            if not free(x, y):
                cands = sorted(((dx * 15, dy * 15) for dx in range(-8, 9) for dy in range(-4, 5) if dx or dy),
                               key=lambda c: (c[0] ** 2 + c[1] ** 2, -out_dir * c[0], abs(c[1])))
                x, y = next(((round(x0 + dx, 1), round(y0 + dy, 1)) for dx, dy in cands if free(x0 + dx, y0 + dy)))
            out.append(dict(id=p["id"], rank=p[key], x=x, y=y, x0=x0, y0=y0, hit=p.get("y") == 1))
        return out

    w = round((x1 - x0) * sc)
    return dict(w=MAP_W, h=MAP_H, fit_w=w, banks=banks, model=pins("rank"), usual=pins("b0_rank"),
                km_bar=dict(px=round(10_000 * sc, 1), label="10 km"))


def qr(url: str | None) -> dict | None:
    if not url:
        return None
    import segno
    q = segno.make(url, error="m", micro=False)
    rows = ["".join("1" if c else "0" for c in row) for row in q.matrix]
    return dict(url=url, n=len(rows), rows=rows, border=4)


def build(base_url: str | None) -> dict:
    f = claims.finding()
    days = claims.test_days()
    rp = claims.replay()
    f1 = claims.f1_status()
    if not (f and days and rp):
        raise SystemExit("missing inputs: labels_all.parquet or test_results.json")
    wow = json.loads((APP / "wow" / "wow.json").read_text())

    a, mon, dry = f["all"], f["monsoon"], f["dry"]
    passes = claims._load("test_results")["detection_coverage"]["passes_processed"]
    back = round(a["pct"])
    per_square = round(a["n"] / 100)
    head1, cause = headline(f1)

    gap = (dt.date.fromisoformat(wow["s2"]["date"]) - dt.date.fromisoformat(wow["s1"]["date"])).days
    apart = "a day apart" if abs(gap) == 1 else f"{abs(gap)} days apart"

    maps = replay_maps(rp["date"], rp["k"])
    hits_m = sum(p["hit"] for p in maps["model"])
    hits_u = sum(p["hit"] for p in maps["usual"])
    if (hits_m, hits_u) != (rp["model"], rp["usual"]):
        raise SystemExit(f"replay pins ({hits_m}, {hits_u}) differ from the evaluation ({rp['model']}, {rp['usual']})")

    t0, t1 = dt.date.fromisoformat(rp["date"]), dt.date.fromisoformat(rp["target"])
    # five evenly spaced labels from the forecast's pass to its target pass (12 Jul → … → 5 Aug)
    ticks = [day((t0 + dt.timedelta(days=round((t1 - t0).days * i / 4))).isoformat()) for i in range(5)]

    lost = days["lost"]
    lost_txt = ("It never lost." if not lost else
                f"It lost once: {day(lost[0]['date'])}, {lost[0]['model']} vs {lost[0]['usual']}." if len(lost) == 1 else
                f"It lost on {len(lost)} days.")
    k = days["k"]

    evidence_url = (base_url.rstrip("/") + "/evidence") if base_url else None
    return dict(
        generated=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        git_rev=git_rev(),
        sources=dict(finding=f["source"], days=days["source"], pins=f"app/public/data/predictions/{rp['date']}.json",
                     ledger="docs/CLAIMS_LEDGER.md"),
        monsoon=dict(
            headline="Monsoon clouds hide the river.",
            body=(f"Same river, {apart}. Left: an ordinary satellite photo, {wow['s2']['cloud']:.1f}% cloud. "
                  "Right: radar, which sees through cloud."),
            source=f"Sentinel-2 {wow['s2']['id']} · Sentinel-1 pass {wow['s1']['pass_id']}",
            optical=dict(url=wow["s2"]["url"], label=f"Optical (Sentinel-2) · {day(wow['s2']['date'])}"),
            radar=dict(url=wow["s1"]["url"], label=f"Radar (Sentinel-1) · {day(wow['s1']['date'])}"),
        ),
        finding=dict(
            numbers=f,
            headline=head1,
            hero=f"{back}%",
            back_squares=back,
            caption=(f"Of {a['n']:,} times the radar saw a riverbank lose {f['threshold_m']} m or more in {WORDS[f['window_days'] // 7]} weeks, "
                     f"the bank was back {WORDS.get(f['after_months'], f['after_months'])} months later {a['back']:,} times."),
            split=f"Monsoon {round(mon['pct'])}% · dry season {round(dry['pct'])}%.",
            legend_stayed="Stayed gone: the only retreat NadiNet counts",
            legend_back="Came back",
            cause=cause,
            f1_run=bool(f1.get("run")),
            source=(f"{passes} Sentinel-1 passes, {f['years'][0]}–{f['years'][1]}, Jamuna (Kazipur–Chauhali). "
                    f"One square = 1% ≈ {per_square} cases. data/labels/labels_all.parquet"),
        ),
        replay=dict(
            date=rp["date"], target=rp["target"], k=k, model=rp["model"], usual=rp["usual"],
            headline=f"{day(rp['date'], long=True)}: which {k} places will lose land?",
            titles=["NadiNet's " + str(k), "The usual guess"],
            subtitles=["ranked by the model", "the places that eroded most recently"],
            counters=["NadiNet", "The usual guess"],
            ticks=ticks,
            counter_model=f"{rp['model']}/{k}", counter_usual=f"{rp['usual']}/{k}", counter_blank=f"–/{k}",
            caption=(f"Filled = the bank there really lost {f['threshold_m']} m or more within "
                     f"{f['window_days'] // 7} weeks. On an average test day "
                     f"NadiNet gets {about(days['mean_model'])} of {k}; the usual guess, {about(days['mean_usual'])}."),
            maps=maps,
        ),
        series=dict(
            k=k, n=days["n"], rows=days["rows"], mean_model=days["mean_model"], mean_usual=days["mean_usual"],
            title=f"All {days['n']} test days",
            replay_label=f"{day(rp['date'])} (shown before)",
            caption=f"NadiNet tied or beat the usual guess on {days['tied_or_beat']} of {days['n']} days. {lost_txt}",
            legend_model=f"NadiNet (mean {days['mean_model']})",
            legend_usual=f"The usual guess (mean {days['mean_usual']})",
            years=sorted({r["date"][:4] for r in days["rows"]}),
        ),
        evidence=dict(label="Evidence: how it was tested", path="/evidence", qr=qr(evidence_url),
                      qr_missing="(QR once the public address is set)"),
    )


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    import gen_brief
    data = build(gen_brief.site_base_url())
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    r, s = data["replay"], data["series"]
    print(f"discover.json: {data['finding']['hero']} ({data['finding']['numbers']['all']['back']:,} of "
          f"{data['finding']['numbers']['all']['n']:,}); replay {r['date']} → {r['target']}: "
          f"{r['counter_model']} vs {r['counter_usual']}; {s['caption']} QR: {'yes' if data['evidence']['qr'] else 'no'}")


if __name__ == "__main__":
    main()

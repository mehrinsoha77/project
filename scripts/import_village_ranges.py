#!/usr/bin/env python3
"""U1b: village names for the stretches that appear most often on the list, labelled and checked by people.

The native speaker labels; a second person checks; only then do names reach paper. Three steps:

    python scripts/import_village_ranges.py sheet                # 1. the labeller's sheet: the 173 frequent stretches
    python scripts/import_village_ranges.py check-sheet LABELS   # 2. 40 random labelled stretches for the checker
    python scripts/import_village_ranges.py import LABELS CHECK  # 3. write names; VERIFIED only if >= 36 of 40 agree

"Frequent" = listed in the top 20 on at least 5 forecast dates (FINAL_PLAN 5.6, U1b). The labeller writes the nearest
village's Bangla name for each stretch. Consecutive stretches on a bank with the same name become one range.
A stretch without a VERIFIED name prints "[union], km 12.4" (gen_brief.py, gen_notice.py), never a guessed name.
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import glob
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACES = ROOT / "data" / "processed" / "place_names.json"
PRED = ROOT / "app" / "public" / "data" / "predictions"
OUT = ROOT / "data" / "processed" / "u1b"
MIN_DATES, CHECK_N, CHECK_PASS, SEED = 5, 40, 36, 2027

LABEL_COLS = ["segment_id", "bank", "km", "union", "upazila", "lat", "lon", "dates_listed", "village_bn", "note"]
CHECK_COLS = ["segment_id", "bank", "km", "union", "village_bn", "agree_Y_or_N", "checker_note"]


def frequent(pred_dir: Path = PRED, min_dates: int = MIN_DATES) -> dict[str, int]:
    c: collections.Counter = collections.Counter()
    for f in glob.glob(str(pred_dir / "*.json")):
        if f.endswith("index.json"):
            continue
        for p in json.loads(Path(f).read_text()):
            if p.get("rank") and p["rank"] <= 20:
                c[p["id"]] += 1
    return {k: v for k, v in c.items() if v >= min_dates}


def write_sheet(places: dict, freq: dict[str, int], out: Path) -> Path:
    segs = {s["segment_id"]: s for s in places["segments"]}
    rows = sorted((segs[i] for i in freq if i in segs), key=lambda s: (s["bank"], s["km"]))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(LABEL_COLS)
        for s in rows:
            w.writerow([s["segment_id"], s["bank"], s["km"], s["union"], s["upazila"], s["lat"], s["lon"],
                        freq[s["segment_id"]], s.get("village_name") or "", ""])
    return out


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def labelled(rows: list[dict]) -> list[dict]:
    return [r for r in rows if (r.get("village_bn") or "").strip()]


def write_check(labels: list[dict], out: Path, n: int = CHECK_N, seed: int = SEED) -> Path:
    lab = labelled(labels)
    if len(lab) < n:
        raise SystemExit(f"only {len(lab)} stretches are labelled; the check needs {n}")
    pick = sorted(random.Random(seed).sample(lab, n), key=lambda r: (r["bank"], float(r["km"])))
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(CHECK_COLS)
        for r in pick:
            w.writerow([r["segment_id"], r["bank"], r["km"], r["union"], r["village_bn"].strip(), "", ""])
    return out


def agreement(check: list[dict]) -> tuple[int, int]:
    answered = [r for r in check if (r.get("agree_Y_or_N") or "").strip().upper() in ("Y", "N")]
    if len(answered) != len(check):
        raise SystemExit(f"{len(check) - len(answered)} rows of the check sheet have no Y or N")
    return sum(r["agree_Y_or_N"].strip().upper() == "Y" for r in answered), len(answered)


def ranges(rows: list[dict]) -> dict[str, tuple[float, float]]:
    """segment_id -> (start_km, end_km) of the run of consecutive same-name stretches it belongs to (per bank)."""
    out = {}
    for bank in ("E", "W"):
        b = sorted((r for r in rows if r["bank"] == bank), key=lambda r: float(r["km"]))
        run: list[dict] = []
        for r in b + [None]:
            if run and (r is None or r["village_bn"].strip() != run[-1]["village_bn"].strip()
                        or float(r["km"]) - float(run[-1]["km"]) > 0.21):
                lo, hi = float(run[0]["km"]), float(run[-1]["km"])
                for x in run:
                    out[x["segment_id"]] = (round(lo - 0.1, 1), round(hi + 0.1, 1))
                run = []
            if r is not None:
                run.append(r)
    return out


def apply(places: dict, labels: list[dict], check: list[dict], labeller: str, checker: str) -> dict:
    agree, n = agreement(check)
    if n < CHECK_N:
        raise SystemExit(f"the check sheet has {n} rows; it needs {CHECK_N}")
    lab = labelled(labels)
    names = {r["segment_id"]: r["village_bn"].strip() for r in lab}
    checked = {r["segment_id"] for r in check}
    if not checked <= set(names):
        raise SystemExit("the check sheet names stretches that the label sheet doesn't")
    passed = agree >= CHECK_PASS
    rng = ranges(lab)
    for s in places["segments"]:
        i = s["segment_id"]
        if i in names:
            s["village_name"] = names[i]
            s["village_range_start_km"], s["village_range_end_km"] = rng[i]
            s["verification_status"] = "VERIFIED" if passed else "LABELLED"
    places["u1b"] = dict(labelled=len(lab), check_agree=agree, check_n=n, check_pass=CHECK_PASS, passed=passed,
                         labeller_role=labeller, checker_role=checker, imported_on=dt.date.today().isoformat())
    return places


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sheet")
    c = sub.add_parser("check-sheet")
    c.add_argument("labels", type=Path)
    i = sub.add_parser("import")
    i.add_argument("labels", type=Path)
    i.add_argument("check", type=Path)
    i.add_argument("--labeller-role", required=True, help="role only, e.g. 'resident of Kazipur, teacher'")
    i.add_argument("--checker-role", required=True)
    a = ap.parse_args(argv)
    places = json.loads(PLACES.read_text())
    if a.cmd == "sheet":
        freq = frequent()
        p = write_sheet(places, freq, OUT / "label_sheet.csv")
        print(f"{p.relative_to(ROOT)}: {len(freq)} stretches listed on >= {MIN_DATES} dates")
    elif a.cmd == "check-sheet":
        p = write_check(read_csv(a.labels), OUT / "check_sheet.csv")
        print(f"{p.relative_to(ROOT)}: {CHECK_N} stretches for the second person (seed {SEED})")
    else:
        places = apply(places, read_csv(a.labels), read_csv(a.check), a.labeller_role, a.checker_role)
        PLACES.write_text(json.dumps(places, ensure_ascii=False, indent=1), encoding="utf-8")
        u = places["u1b"]
        verdict = "VERIFIED" if u["passed"] else f"LABELLED only (needs {CHECK_PASS} of {CHECK_N}); relabel and check again"
        print(f"{u['labelled']} stretches named; check {u['check_agree']} of {u['check_n']} agree: {verdict}")
        if not u["passed"]:
            sys.exit(2)


if __name__ == "__main__":
    main()

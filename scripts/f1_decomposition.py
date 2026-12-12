"""Run F1 once: decompose the "came back" share (docs/VALIDATION.md, section F1).

    python scripts/f1_decomposition.py                       # the one pre-registered run (18 Dec 2026)
    python scripts/f1_decomposition.py --rerun-reason "..."  # any further run, logged

Writes data/processed/f1_decomposition.json and appends a line to data/processed/metrics/f1_runs.log.
Refuses to run if the protocol files have uncommitted changes, so the result always matches a commit.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

PROTOCOL_FILES = ["docs/VALIDATION.md", "src/analysis/decompose.py", "src/analysis/controls.py",
                  "scripts/f1_decomposition.py"]
OUT = ROOT / "data" / "processed" / "f1_decomposition.json"
LOG = ROOT / "data" / "processed" / "metrics" / "f1_runs.log"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def guard(out: Path, rerun_reason: str | None, dirty: str) -> None:
    if dirty:
        raise SystemExit(f"Protocol files have uncommitted changes:\n{dirty}\nCommit them first.")
    if out.exists() and not rerun_reason:
        raise SystemExit(f"{out.name} already exists: F1 has been run. Pass --rerun-reason '<why>'; it is logged.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rerun-reason", default=None)
    ap.add_argument("--n-boot", type=int, default=None)
    a = ap.parse_args()
    guard(OUT, a.rerun_reason, git("status", "--porcelain", "--", *PROTOCOL_FILES))

    import pandas as pd

    from src.analysis import decompose as D
    from src.analysis.controls import CONTROL_IDS, CONTROL_STRETCHES
    from src.banks.bank_position import load_positions

    labels = pd.read_parquet(ROOT / "data" / "labels" / "labels_all.parquet")
    positions = load_positions()
    stage = positions.groupby("date")["belt_water_km2"].first()
    n_boot = a.n_boot or D.N_BOOT
    res = D.decompose(labels, stage, set(CONTROL_IDS), n_boot=n_boot)
    years = labels["forecast_date"].dt.year
    res["by_period"] = {
        "2015-2021": D.decompose(labels[years <= 2021], stage, set(CONTROL_IDS), n_boot=n_boot),
        "2023-2025": D.decompose(labels[years >= 2023], stage, set(CONTROL_IDS), n_boot=n_boot),
    }
    res["slow_returns_F1S"] = D.slow_returns(positions, labels, set(CONTROL_IDS))
    res["controls"] = CONTROL_STRETCHES
    res["generated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    res["git_rev"] = git("rev-parse", "--short", "HEAD")
    res["rerun_reason"] = a.rerun_reason
    OUT.write_text(json.dumps(res, indent=2, ensure_ascii=False))
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(f"{res['generated']} rev={res['git_rev']} reason={a.rerun_reason or 'first run'}\n")
    print(json.dumps({k: res[k] for k in res if k.endswith("_pct") or k == "headline_category"}, indent=2))


if __name__ == "__main__":
    main()

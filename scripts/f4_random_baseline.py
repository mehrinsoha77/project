"""Run F4 once: persistence and the model against a random pick (docs/VALIDATION.md, section F4).

    python scripts/f4_random_baseline.py                       # the one pre-registered run
    python scripts/f4_random_baseline.py --rerun-reason "..."  # any further run, logged

Nothing is re-scored: model and persistence per-date precision@20 are read from
test_results.json; the random pick is drawn over the stored test labels with the
ledger's own precision_at_k. Writes data/processed/f4_random_baseline.json and
appends to data/processed/metrics/f4_runs.log.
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

PROTOCOL_FILES = ["docs/VALIDATION.md", "scripts/f4_random_baseline.py", "src/models/metrics.py"]
OUT = ROOT / "data" / "processed" / "f4_random_baseline.json"
LOG = ROOT / "data" / "processed" / "metrics" / "f4_runs.log"
N_DRAWS = 4000
SEED = 20261213


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def verdict_persistence(ci: dict) -> tuple[str, str]:
    if ci["lo"] > 0:
        return "above_chance", "Persistence did better than a random pick; the 'about chance' claim is dropped."
    if ci["hi"] < 0:
        return "below_chance", "Persistence did worse than a random pick of 20 stretches."
    return "about_chance", "Persistence was no better than a random pick (the CI includes 0)."


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rerun-reason", default=None)
    ap.add_argument("--draws", type=int, default=N_DRAWS)
    a = ap.parse_args()
    dirty = git("status", "--porcelain", "--", *PROTOCOL_FILES)
    if dirty:
        raise SystemExit(f"Protocol files have uncommitted changes:\n{dirty}\nCommit them first.")
    if OUT.exists() and not a.rerun_reason:
        raise SystemExit(f"{OUT.name} exists: F4 has been run. Pass --rerun-reason '<why>'; it is logged.")

    import numpy as np
    import pandas as pd

    from src.models.metrics import moving_block_bootstrap, precision_at_k

    tr = json.loads((ROOT / "data/processed/metrics/test_results.json").read_text())["temporal"]
    labels = pd.read_parquet(ROOT / "data/labels/test_2023_2025.parquet")
    # The random pick must use the same eligible stretches as the scored run.
    assert len(labels) == tr["rows"], (len(labels), tr["rows"])
    assert labels["forecast_date"].nunique() == tr["forecast_dates"]
    assert abs(labels["y"].mean() - tr["positive_rate"]) < 1e-12

    per = pd.DataFrame(tr["M1_minus_B0"]["per_date"])
    per["date"] = pd.to_datetime(per["date"])
    per = per.set_index("date").sort_index()

    df = labels[["forecast_date", "y"]].copy()
    rng = np.random.default_rng(SEED)
    acc = None
    for _ in range(a.draws):
        df["rand"] = rng.random(len(df))
        p = precision_at_k(df, "rand")
        acc = p if acc is None else acc.add(p, fill_value=0.0)
    rand = (acc / a.draws).rename("random")
    rand.index = pd.to_datetime(rand.index)
    per = per.join(rand, how="inner")
    assert len(per) == tr["forecast_dates"], len(per)
    pos_rate = labels.groupby("forecast_date")["y"].mean()
    pos_rate.index = pd.to_datetime(pos_rate.index)
    per = per.join(pos_rate.rename("positive_rate"))

    pers_ci = moving_block_bootstrap(per["baseline"] - per["random"])
    model_ci = moving_block_bootstrap(per["model"] - per["random"])
    code, sentence = verdict_persistence(pers_ci)
    res = dict(
        test="F4",
        n_dates=int(len(per)), draws_per_date=a.draws, seed=SEED,
        mean_model=float(per["model"].mean()), mean_persistence=float(per["baseline"].mean()),
        mean_random=float(per["random"].mean()), mean_positive_rate=float(per["positive_rate"].mean()),
        persistence_minus_random=pers_ci, model_minus_random=model_ci,
        persistence_verdict=code, persistence_sentence=sentence,
        model_above_random=bool(model_ci["lo"] > 0),
        per_date=[dict(date=d.strftime("%Y-%m-%d"), model=float(r.model), persistence=float(r.baseline),
                       random=float(r.random), positive_rate=float(r.positive_rate)) for d, r in per.iterrows()],
        sources=dict(model_and_persistence="data/processed/metrics/test_results.json temporal.M1_minus_B0.per_date",
                     random="data/labels/test_2023_2025.parquet with src.models.metrics.precision_at_k"),
        generated=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        git_rev=git("rev-parse", "--short", "HEAD"),
        rerun_reason=a.rerun_reason,
    )
    OUT.write_text(json.dumps(res, indent=2))
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a") as f:
        f.write(f"{res['generated']} rev={res['git_rev']} reason={a.rerun_reason or 'first run'}\n")
    show = {k: res[k] for k in ("n_dates", "mean_model", "mean_persistence", "mean_random",
                                "persistence_minus_random", "model_minus_random", "persistence_sentence")}
    print(json.dumps(show, indent=2))


if __name__ == "__main__":
    main()

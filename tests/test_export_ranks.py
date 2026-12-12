"""The dashboard export's top 20 equals the scored top 20 on every test date (model and persistence)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_export_top20_matches_scored_results():
    pred = pd.concat([pd.read_parquet(ROOT / "data" / "demo" / f"predictions_{y}.parquet") for y in (2023, 2024, 2025)])
    per_date = json.loads((ROOT / "data/processed/metrics/test_results.json").read_text())["temporal"]["M1_minus_B0"]["per_date"]
    assert len(per_date) == 65
    for r in per_date:
        g = pred[pred["forecast_date"] == pd.Timestamp(r["date"])]
        assert g["rank"].is_unique and g["b0_rank"].is_unique
        assert g.loc[g["rank"] <= 20, "y"].mean() == r["model"], r["date"]
        assert g.loc[g["b0_rank"] <= 20, "y"].mean() == r["baseline"], r["date"]

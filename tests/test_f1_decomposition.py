"""F1 decomposition on synthetic data only (the real run is pre-registered for 18 Dec 2026)."""
import numpy as np
import pandas as pd
import pytest

from src.analysis import decompose as D
from src.analysis.controls import BRIDGE_GUIDE_BUNDS, CONTROL_IDS, SIRAJGANJ_TOWN


def _synthetic(seed=0, n_dates=60, flood_dates=(10, 11, 12, 34, 35, 36), control_rate=0.02, extra_flood=0.15,
               extra_low_coherent=0.04):
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2018-01-01", periods=n_dates, freq="12D")
    stage = pd.Series(np.where(np.isin(np.arange(n_dates), flood_dates), 900.0, 500.0), index=dates)
    stage.iloc[[d - 2 for d in flood_dates]] = 400.0          # rising into the flood
    controls = [f"W-{c:05d}" for c in range(100, 4100, 200)]   # 20 control transects
    others = [f"E-{c:05d}" for c in range(100, 40100, 200)]   # 200 non-control transects
    rows = []
    for j, t in enumerate(dates[:-2]):
        target = dates[j + 2]
        high = stage[target] >= stage.quantile(0.75) and stage[target] > stage[t]
        for tid in controls + others:
            p_noise = control_rate
            p = p_noise
            if tid in others:
                p += extra_flood if high else 0.0
            back = rng.random() < p
            rows.append(dict(transect_id=tid, forecast_date=t, target_date=target,
                             window_retreat_m=60.0 if back else 0.0, permanent_retreat_m=0.0))
        if not high:  # coherent pairs of real temporary movement at non-control transects
            for k in range(0, 200, 2):
                if rng.random() < extra_low_coherent:
                    for tid in (others[k], others[k + 1]):
                        rows.append(dict(transect_id=tid, forecast_date=t, target_date=target,
                                         window_retreat_m=80.0, permanent_retreat_m=0.0))
    df = pd.DataFrame(rows).groupby(["transect_id", "forecast_date"], as_index=False).max()
    return df, stage, set(controls)


def test_shares_add_to_100_and_have_cis():
    labels, stage, ctrl = _synthetic()
    res = D.decompose(labels, stage, ctrl, n_boot=200)
    total = sum(res[f"{c}_pct"]["value"] for c in D.CATEGORIES)
    assert total == pytest.approx(100.0, abs=0.05)
    for c in D.CATEGORIES:
        lo, hi = res[f"{c}_pct"]["ci95"]
        assert lo <= res[f"{c}_pct"]["value"] + 1e-6 and res[f"{c}_pct"]["value"] - 1e-6 <= hi


def test_flooding_found_when_events_cluster_on_rising_high_stage():
    labels, stage, ctrl = _synthetic(extra_low_coherent=0.0)
    res = D.decompose(labels, stage, ctrl, n_boot=100)
    assert res["flooding_pct"]["value"] > res["real_temporary_pct"]["value"]
    assert "flooding" in res["headline_category"]


def test_pure_noise_is_attributed_to_noise():
    labels, stage, ctrl = _synthetic(extra_flood=0.0, extra_low_coherent=0.0, control_rate=0.05)
    res = D.decompose(labels, stage, ctrl, n_boot=100)
    assert res["noise_pct"]["value"] > 80.0


def test_small_but_present_is_never_rounded_to_zero():
    assert D.label_value(0.3) == "small but present"
    assert D.label_value(0.0) == "none detected"
    assert D.label_value(12.0) == "reported"
    assert D.label_value(float("nan")) == "not estimable"


def test_pooling_falls_back_when_controls_are_sparse():
    tot = np.zeros(12)
    tot[8:12] = [1, 1, 10, 10]                # stage H has only 2 control events
    assert D.choose_pooling(tot).level == {"H": "all", "O": "all"}
    tot[8:12] = [6, 2, 10, 10]
    assert D.choose_pooling(tot).level == {"H": "stage", "O": "cell"}


def test_neighbours_keep_id_width():
    assert D.neighbours("W-00300") == ("W-00100", "W-00500")
    assert D.neighbours("E-12300") == ("E-12100", "E-12500")


def test_control_lists_are_fixed():
    assert len(SIRAJGANJ_TOWN) == 23 and SIRAJGANJ_TOWN[0] == "W-43300" and SIRAJGANJ_TOWN[-1] == "W-47700"
    assert len(BRIDGE_GUIDE_BUNDS) == 23
    assert len(CONTROL_IDS) == 46


def test_run_guard_refuses_second_run(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("f1cli", D.__file__.replace("src/analysis/decompose.py",
                                                                             "scripts/f1_decomposition.py"))
    cli = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cli)
    out = tmp_path / "f1.json"
    cli.guard(out, None, "")                  # first run allowed
    out.write_text("{}")
    with pytest.raises(SystemExit):
        cli.guard(out, None, "")              # second run refused
    cli.guard(out, "reviewer asked", "")      # allowed with a logged reason
    with pytest.raises(SystemExit):
        cli.guard(tmp_path / "new.json", None, " M docs/VALIDATION.md")  # uncommitted protocol

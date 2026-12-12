"""F1: where does the "came back" share come from? (pre-registered in docs/VALIDATION.md, section F1)

An *event* is a label row with window retreat R >= 40 m. A *came-back event* also has P < 40 m: the
retreat isn't there through the next low water. The came-back events at non-control transects are split
into four parts that add up to 100%:

    noise           expected from control stretches (hardened banks that can't retreat), per stratum
    flooding        came-back events in excess of noise on high, rising river stage
    real_temporary  excess events on other dates where a neighbouring transect also retreated (coherent)
    unexplained     excess events on other dates that are isolated (no neighbour retreated)

Strata: stage class s (H = stage at the target pass >= the 75th percentile of all passes AND higher
than at the forecast pass; O = everything else) x coherence c (C / I).

    q[s,c]     = control came-back events in (s,c) / control rows in s
    noise[s,c] = min(n[s,c], q[s,c] * m[s])        (m[s] = non-control rows in s)

Pooling (decided on the full data, then fixed for the bootstrap): if a stage has < 5 control came-back
events in either coherence class, its rate is pooled over coherence and split in proportion to the
non-control events; if a stage has < 5 in total, one rate is used for both stages.

Confidence intervals: moving-block bootstrap over forecast dates (blocks of 3), 2000 replicates.
This module is pure: it doesn't read files. ``scripts/f1_decomposition.py`` does the I/O and the
run-once guard.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
import pandas as pd

THRESHOLD_M = 40.0
STAGE_QUANTILE = 0.75
MIN_CONTROL_EVENTS = 5
BLOCK_LEN = 3
N_BOOT = 2000
SEED = 20261218
SMALL_PCT = 5.0
CATEGORIES = ("flooding", "noise", "real_temporary", "unexplained")
_ID = re.compile(r"^([WE])-(\d+)$")


def neighbours(tid: str, spacing_m: int = 200) -> tuple[str, str]:
    m = _ID.match(tid)
    if not m:
        raise ValueError(f"unexpected transect id {tid!r}")
    bank, ch = m.group(1), int(m.group(2))
    width = len(m.group(2))
    return f"{bank}-{ch - spacing_m:0{width}d}", f"{bank}-{ch + spacing_m:0{width}d}"


def classify_rows(labels: pd.DataFrame, stage: pd.Series, control_ids: set[str],
                  threshold_m: float = THRESHOLD_M, stage_q: float = STAGE_QUANTILE) -> pd.DataFrame:
    """Add event, came_back, stage_class, coherent and is_control columns to the label rows.

    ``stage`` is indexed by pass date (the open-water area of the braid belt, km^2); the
    75th-percentile cut is taken over every pass in ``stage``.
    """
    df = labels.dropna(subset=["window_retreat_m", "permanent_retreat_m"]).copy()
    df["event"] = df["window_retreat_m"] >= threshold_m
    df["came_back"] = df["event"] & (df["permanent_retreat_m"] < threshold_m)
    df["is_control"] = df["transect_id"].isin(control_ids)

    cut = float(stage.quantile(stage_q))
    s_f = df["forecast_date"].map(stage)
    s_t = df["target_date"].map(stage)
    df["stage_missing"] = s_f.isna() | s_t.isna()
    high = (s_t >= cut) & (s_t > s_f)
    df["stage_class"] = np.where(high.fillna(False), "H", "O")

    ev = df.loc[df["event"], ["transect_id", "forecast_date"]]
    event_keys = set(zip(ev["transect_id"], ev["forecast_date"]))
    coh = []
    for tid, d, is_ev in zip(df["transect_id"], df["forecast_date"], df["event"]):
        if not is_ev:
            coh.append(False)
            continue
        a, b = neighbours(tid)
        coh.append((a, d) in event_keys or (b, d) in event_keys)
    df["coherent"] = coh
    return df


@dataclass(frozen=True)
class Pooling:
    level: dict  # stage -> "cell" | "stage" | "all"


def _date_table(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Per forecast date: [m_H, m_O, mc_H, mc_O, nHC, nHI, nOC, nOI, kHC, kHI, kOC, kOI]."""
    dates = np.sort(df["forecast_date"].unique())
    idx = {d: i for i, d in enumerate(dates)}
    T = np.zeros((len(dates), 12))
    di = df["forecast_date"].map(idx).to_numpy()
    s = (df["stage_class"] == "O").to_numpy().astype(int)          # 0 = H, 1 = O
    c = (~df["coherent"].to_numpy()).astype(int)                     # 0 = C, 1 = I
    ctrl = df["is_control"].to_numpy()
    back = df["came_back"].to_numpy()
    np.add.at(T, (di[~ctrl], s[~ctrl]), 1)                           # m_s
    np.add.at(T, (di[ctrl], 2 + s[ctrl]), 1)                         # mc_s
    nb = back & ~ctrl
    np.add.at(T, (di[nb], 4 + 2 * s[nb] + c[nb]), 1)                 # n_sc
    kb = back & ctrl
    np.add.at(T, (di[kb], 8 + 2 * s[kb] + c[kb]), 1)                 # k_sc
    return dates, T


def choose_pooling(tot: np.ndarray, min_events: int = MIN_CONTROL_EVENTS) -> Pooling:
    k = tot[8:12].reshape(2, 2)
    level = {}
    if k.sum(axis=1).min() < min_events:
        return Pooling({"H": "all", "O": "all"})
    for si, s in enumerate("HO"):
        level[s] = "cell" if k[si].min() >= min_events else "stage"
    return Pooling(level)


def shares(tot: np.ndarray, pooling: Pooling) -> dict:
    m = tot[0:2]
    mc = tot[2:4]
    n = tot[4:8].reshape(2, 2)
    k = tot[8:12].reshape(2, 2)
    N = n.sum()
    noise = np.zeros((2, 2))
    for si, s in enumerate("HO"):
        lvl = pooling.level[s]
        if lvl == "cell":
            q = np.divide(k[si], mc[si], out=np.zeros(2), where=mc[si] > 0)
            expected = q * m[si]
        else:
            if lvl == "stage":
                q_s = k[si].sum() / mc[si] if mc[si] > 0 else 0.0
            else:
                q_s = k.sum() / mc.sum() if mc.sum() > 0 else 0.0
            total = q_s * m[si]
            split = n[si] / n[si].sum() if n[si].sum() > 0 else np.array([0.5, 0.5])
            expected = total * split
        noise[si] = np.minimum(n[si], expected)
    excess = n - noise
    out = {
        "noise": noise.sum(),
        "flooding": excess[0].sum(),
        "real_temporary": excess[1, 0],
        "unexplained": excess[1, 1],
    }
    return {key: (100.0 * v / N if N > 0 else float("nan")) for key, v in out.items()} | {"N": float(N)}


def block_bootstrap(T: np.ndarray, pooling: Pooling, n_boot: int = N_BOOT, block: int = BLOCK_LEN,
                    seed: int = SEED) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    n_dates = T.shape[0]
    n_blocks = int(np.ceil(n_dates / block))
    starts_max = max(n_dates - block, 0)
    reps = {c: np.empty(n_boot) for c in CATEGORIES}
    for b in range(n_boot):
        starts = rng.integers(0, starts_max + 1, size=n_blocks)
        rows = np.concatenate([np.arange(s, min(s + block, n_dates)) for s in starts])[:n_dates]
        r = shares(T[rows].sum(axis=0), pooling)
        for c in CATEGORIES:
            reps[c][b] = r[c]
    return reps


def label_value(v: float) -> str:
    if not np.isfinite(v):
        return "not estimable"
    if v == 0:
        return "none detected"
    if v < SMALL_PCT:
        return "small but present"
    return "reported"


def decompose(labels: pd.DataFrame, stage: pd.Series, control_ids: set[str], n_boot: int = N_BOOT,
              seed: int = SEED) -> dict:
    df = classify_rows(labels, stage, control_ids)
    dates, T = _date_table(df)
    tot = T.sum(axis=0)
    pooling = choose_pooling(tot)
    point = shares(tot, pooling)
    reps = block_bootstrap(T, pooling, n_boot=n_boot, seed=seed)

    ctrl = df[df["is_control"]]
    non = df[~df["is_control"]]
    rate = lambda d, col: float(d[col].sum() / len(d)) if len(d) else float("nan")  # noqa: E731
    perm_ctrl = rate(ctrl, "event") - rate(ctrl, "came_back") if len(ctrl) else float("nan")
    perm_non = rate(non, "event") - rate(non, "came_back")
    contaminated = bool(np.isfinite(perm_ctrl) and perm_non > 0 and perm_ctrl >= 0.5 * perm_non)

    result = {}
    for c in CATEGORIES:
        lo, hi = (np.nanpercentile(reps[c], [2.5, 97.5]) if np.isfinite(reps[c]).any() else (np.nan, np.nan))
        result[f"{c}_pct"] = {"value": round(point[c], 2), "ci95": [round(float(lo), 2), round(float(hi), 2)],
                              "label": label_value(point[c])}
    ranked = sorted(CATEGORIES, key=lambda c: -point[c])
    top, second = ranked[0], ranked[1]
    t_ci, s_ci = result[f"{top}_pct"]["ci95"], result[f"{second}_pct"]["ci95"]
    overlap = not (s_ci[1] < t_ci[0] or t_ci[1] < s_ci[0])
    result["headline_category"] = [top, second] if overlap else [top]
    result["counts"] = {
        "came_back_events_noncontrol": int(point["N"]),
        "events_noncontrol": int(non["event"].sum()),
        "came_back_share_noncontrol_pct": round(100 * non["came_back"].sum() / max(non["event"].sum(), 1), 2),
        "came_back_events_control": int(ctrl["came_back"].sum()),
        "control_rows": int(len(ctrl)),
        "noncontrol_rows": int(len(non)),
        "forecast_dates": int(len(dates)),
        "rows_stage_missing": int(df["stage_missing"].sum()),
        "per_cell": {name: int(v) for name, v in zip(
            ["m_H", "m_O", "mc_H", "mc_O", "n_HC", "n_HI", "n_OC", "n_OI", "k_HC", "k_HI", "k_OC", "k_OI"], tot)},
    }
    result["pooling"] = pooling.level
    result["validity"] = {
        "control_permanent_rate": perm_ctrl,
        "noncontrol_permanent_rate": perm_non,
        "control_contaminated": contaminated,
        "note": ("Control stretches show >= 50% of the non-control permanent-retreat rate, so they aren't fixed "
                 "banks; noise is then likely OVERestimated." if contaminated else "Control check passed."),
    }
    return result


def slow_returns(positions: pd.DataFrame, labels: pd.DataFrame, control_ids: set[str],
                 threshold_m: float = THRESHOLD_M, horizon_days: int = 730, half_window_days: int = 45,
                 min_passes: int = 2, start_window_days: int = 24) -> dict:
    """F1-S: of the events that stayed gone (R and P >= 40 m), how many are back within 24 months?

    b0  = median bank position over [t - 24 d, t] (as in the labels)
    b24 = median over passes within +-45 d of t + 730 d (at least 2 passes)
    back if b24 - b0 < 40 m. Events without b24 (end of archive) are counted as 'no data'.
    """
    stayed = labels[(labels["window_retreat_m"] >= threshold_m) & (labels["permanent_retreat_m"] >= threshold_m)
                    & ~labels["transect_id"].isin(control_ids)]
    pos = positions.pivot_table(index="transect_id", columns="date", values="bank_pos_m", aggfunc="first")
    pos = pos.reindex(sorted(pos.columns), axis=1)
    dates = pd.DatetimeIndex(pos.columns)
    back = nodata = 0
    for tid, t in zip(stayed["transect_id"], stayed["forecast_date"]):
        if tid not in pos.index:
            nodata += 1
            continue
        row = pos.loc[tid].to_numpy(dtype=float)
        w0 = (dates <= t) & (dates >= t - pd.Timedelta(days=start_window_days))
        tt = t + pd.Timedelta(days=horizon_days)
        w24 = np.abs((dates - tt).days) <= half_window_days
        v0, v24 = row[w0], row[w24]
        v0, v24 = v0[np.isfinite(v0)], v24[np.isfinite(v24)]
        if len(v0) == 0 or len(v24) < min_passes:
            nodata += 1
            continue
        if np.median(v24) - np.median(v0) < threshold_m:
            back += 1
    total = len(stayed)
    with_data = total - nodata
    return {"stayed_gone_events": int(total), "with_24m_data": int(with_data), "back_within_24m": int(back),
            "back_within_24m_pct": round(100 * back / with_data, 2) if with_data else None}

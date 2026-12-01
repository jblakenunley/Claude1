"""Combine forecasts, weight instruments, and estimate diversification multipliers.

FDM and IDM are re-estimated once a year from data available at that date only
(expanding window), and applied from the next trading day.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _div_mult(corr: np.ndarray, w: np.ndarray, cap: float) -> float:
    corr = np.nan_to_num(np.clip(corr, 0, 1), nan=0.0)
    np.fill_diagonal(corr, 1.0)
    v = float(w @ corr @ w)
    return float(np.clip(1 / np.sqrt(v), 1.0, cap)) if v > 0 else 1.0


def _year_ends(index: pd.DatetimeIndex) -> list[pd.Timestamp]:
    s = pd.Series(index, index=index)
    return list(s.groupby(index.year).max())


def fdm_series(forecasts: dict[str, pd.DataFrame], weights: dict[str, float], cap: float) -> pd.Series:
    rules = [r for r in weights if weights[r] > 0]
    if len(rules) < 2:
        idx = next(iter(forecasts.values())).index
        return pd.Series(1.0, index=idx)
    stacked = pd.concat({r: forecasts[r].stack() for r in rules}, axis=1)
    dates = stacked.index.get_level_values(0)
    idx = next(iter(forecasts.values())).index
    w = np.array([weights[r] for r in rules]); w = w / w.sum()
    out, last = pd.Series(np.nan, index=idx), 1.0
    for ye in _year_ends(idx):
        hist = stacked[dates <= ye].dropna()
        if len(hist) > 5000:
            last = _div_mult(hist.corr().values, w, cap)
        out.loc[out.index > ye] = last
    return out.fillna(1.0)


def combine(forecasts: dict[str, pd.DataFrame], weights: dict[str, float], fdm: pd.Series, cap: float) -> pd.DataFrame:
    num, den = None, None
    for r, wt in weights.items():
        if wt <= 0:
            continue
        f = forecasts[r]
        num = f.fillna(0) * wt if num is None else num + f.fillna(0) * wt
        den = f.notna() * wt if den is None else den + f.notna() * wt
    combined = (num / den.replace(0, np.nan)).mul(fdm, axis=0)
    return combined.clip(-cap, cap)


def instrument_weights(live: pd.DataFrame, classes: pd.Series, class_weights: dict[str, float]) -> pd.DataFrame:
    """Equal weight within asset class; class weights renormalised over classes with a live instrument."""
    w = pd.DataFrame(0.0, index=live.index, columns=live.columns)
    for cls, cw in class_weights.items():
        cols = [c for c in live.columns if classes.get(c) == cls]
        if not cols:
            continue
        n = live[cols].sum(axis=1).replace(0, np.nan)
        w[cols] = live[cols].astype(float).div(n, axis=0).fillna(0) * cw
    total = w.sum(axis=1).replace(0, np.nan)
    return w.div(total, axis=0).fillna(0)


def idm_series(sub_returns: pd.DataFrame, weights: pd.DataFrame, cap: float) -> pd.Series:
    out, last = pd.Series(np.nan, index=sub_returns.index), 1.0
    for ye in _year_ends(sub_returns.index):
        hist = sub_returns.loc[:ye].iloc[-2520:]          # trailing 10 years
        w = weights.loc[:ye].iloc[-1]
        cols = [c for c in w.index if w[c] > 0 and hist[c].count() > 250]
        if len(cols) >= 2:
            ww = w[cols].values / w[cols].sum()
            last = _div_mult(hist[cols].corr().values, ww, cap)
        out.loc[out.index > ye] = last
    return out.fillna(1.0)


def target_positions(forecast, vol, weight, idm, multiplier, price, equity, settings):
    """Contracts to hold, before buffering. Arrays are aligned by instrument.

    unit = contracts at forecast 10 = equity * vol_target * IDM * weight / (annual price vol * multiplier)
    """
    with np.errstate(invalid="ignore", divide="ignore"):
        unit = equity * settings["vol_target"] * idm * weight / (vol * 16 * multiplier)
        target = np.nan_to_num(forecast / 10 * unit)
        lev = (np.abs(target) * np.nan_to_num(price) * multiplier).sum() / equity
        if lev > settings["max_gross_leverage"]:
            target = target * settings["max_gross_leverage"] / lev
    return target, np.nan_to_num(np.abs(unit))


def buffered(held, target, unit, fraction):
    """Trade only when outside a band of +/- fraction*unit around target, and then only to its edge."""
    buf = unit * fraction
    lower, upper = target - buf, target + buf
    return np.round(np.where(held < lower, lower, np.where(held > upper, upper, held)))

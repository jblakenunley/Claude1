"""Forecast rules: trend (EWMAC, breakout) and carry.

Every rule returns a raw signal per instrument; scaling to a mean |forecast| of 10
is done online across the whole universe (expanding window, lagged one day), so
no constant is fitted on data the backtest later trades.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def price_vol(adjusted: pd.Series, span: int = 35, long_run_weight: float = 0.3) -> pd.Series:
    """Daily std of price changes, in price points; blended with its 10-year average."""
    d = adjusted.diff()
    fast = d.ewm(span=span, min_periods=span).std()
    slow = fast.rolling(2520, min_periods=260).mean()
    vol = (1 - long_run_weight) * fast + long_run_weight * slow.fillna(fast)
    floor = fast.rolling(2520, min_periods=20).quantile(0.05)  # protect against tiny vol estimates
    return vol.clip(lower=floor)


def ewmac(adjusted: pd.Series, vol: pd.Series, fast: int) -> pd.Series:
    return (adjusted.ewm(span=fast).mean() - adjusted.ewm(span=4 * fast).mean()) / vol


def breakout(adjusted: pd.Series, n: int) -> pd.Series:
    hi = adjusted.rolling(n, min_periods=n // 2).max()
    lo = adjusted.rolling(n, min_periods=n // 2).min()
    rng = (hi - lo).replace(0, np.nan)
    return (40 * (adjusted - (hi + lo) / 2) / rng).ewm(span=max(2, n // 4)).mean()


def _contract_years(c: pd.Series) -> pd.Series:
    c = c.astype("float")
    year, month = np.floor(c / 10000), np.floor((c % 10000) / 100)
    return year + (month - 1) / 12


def carry(multiple: pd.DataFrame, vol: pd.Series, smooth: int = 60) -> pd.Series:
    """Annualised roll yield of the held contract over the carry contract, per unit of annual vol.

    Positive when the contract we hold should roll up toward spot (backwardation for
    commodities, positive rate differential for FX, positive roll-down for bonds).
    """
    dt = _contract_years(multiple["CARRY_CONTRACT"]) - _contract_years(multiple["PRICE_CONTRACT"])
    dt = dt.where(dt.abs() > 1 / 24)
    annual = (multiple["PRICE"] - multiple["CARRY"]) / dt
    raw = annual / (vol * 16)
    return raw.ffill(limit=5).ewm(span=smooth, min_periods=10).mean()


RULES = {
    "ewmac8": lambda i, v: ewmac(i.adjusted, v, 8),
    "ewmac16": lambda i, v: ewmac(i.adjusted, v, 16),
    "ewmac32": lambda i, v: ewmac(i.adjusted, v, 32),
    "ewmac64": lambda i, v: ewmac(i.adjusted, v, 64),
    "breakout40": lambda i, v: breakout(i.adjusted, 40),
    "breakout80": lambda i, v: breakout(i.adjusted, 80),
    "breakout160": lambda i, v: breakout(i.adjusted, 160),
    "carry": lambda i, v: carry(i.multiple, v),
}


def online_scalar(raw: pd.DataFrame, min_obs: int = 2500, target: float = 10.0) -> pd.Series:
    """Scalar per date = target / mean |raw| pooled over every instrument and every
    prior date. Lagged one day so today's scaling never sees today's signal."""
    a = raw.abs()
    s, n = a.sum(axis=1).cumsum(), a.count(axis=1).cumsum()
    mean_abs = (s / n).where(n >= min_obs)
    return (target / mean_abs).shift(1)


def scaled_forecasts(raw_by_rule: dict[str, pd.DataFrame], cap: float = 20.0) -> dict[str, pd.DataFrame]:
    out = {}
    for rule, raw in raw_by_rule.items():
        out[rule] = raw.mul(online_scalar(raw), axis=0).clip(-cap, cap)
    return out

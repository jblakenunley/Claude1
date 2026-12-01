"""Short-horizon alpha search with a held-out test.

Protocol, fixed before any result was seen (2026-12-01):
  * Seven candidate signals, listed in CANDIDATES. No others were tried.
  * Discovery window 1990-01-01 .. 2009-12-31; holdout 2010-01-01 .. end of data.
  * A candidate is "selected" only if its discovery alpha t-stat > 2.0 after costs.
  * Alpha = intercept of daily strategy returns regressed on (a) S&P 500 futures
    returns and (b) the desk's trend+carry book, Newey-West t-stats (10 lags).
  * Positions are in risk units (1 = one daily standard deviation of the market);
    costs = slippage + commission per unit traded, from desk/config/universe.csv.
  * Timing reported two ways: signal at close t traded at close t (MOC on a
    near-close snapshot) and traded at close t+1 (conservative).

Run: DESK_DATA=... python -m desk.research.shortterm
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm

from desk import backtest, data

DISCOVERY = ("1990-01-01", "2009-12-31")
HOLDOUT = ("2010-01-01", "2100-01-01")
EQUITY = ["SP500_micro", "NASDAQ_micro", "DOW"]
BONDS = ["US2", "US5", "US10", "US20", "US30"]


def _xs_demean(x: pd.DataFrame, classes: pd.Series) -> pd.DataFrame:
    out = x.copy()
    for c in classes.unique():
        cols = [k for k in x.columns if classes[k] == c]
        out[cols] = x[cols].sub(x[cols].mean(axis=1), axis=0)
    return out


def candidates(r: pd.DataFrame, px: pd.DataFrame, classes: pd.Series) -> dict[str, pd.DataFrame]:
    """Signals use data to close t only. r = vol-normalised daily return."""
    rc = r.clip(-4, 4)
    c = {}
    c["ts_reversal_1d"] = -rc
    c["ts_reversal_5d"] = -(rc.rolling(5).sum() / np.sqrt(5))
    c["xs_reversal_5d"] = -_xs_demean(rc.rolling(5).sum() / np.sqrt(5), classes)
    c["xs_momentum_20d"] = _xs_demean(rc.rolling(20).sum() / np.sqrt(20), classes)

    # equity-index pullback in an uptrend: buy a 2-day selloff above the 200-day average, hold 5 days
    eq = [k for k in EQUITY if k in r.columns]
    sig = pd.DataFrame(0.0, index=r.index, columns=r.columns)
    two = rc[eq].rolling(2).sum() / np.sqrt(2)
    trigger = (two < -1.0) & (px[eq] > px[eq].rolling(200).mean())
    sig[eq] = trigger.astype(float).rolling(5, min_periods=1).max()
    c["equity_pullback"] = sig

    # turn of month: long equity indices from the last trading day through the 3rd of the next month
    idx = r.index
    month = pd.Series(idx.to_period("M"), index=idx)
    pos_in_month = month.groupby(month).cumcount()
    last = month != month.shift(-1)
    tom = (last | (pos_in_month <= 2)).astype(float)
    sig = pd.DataFrame(0.0, index=idx, columns=r.columns)
    # signal at close t sets the position held over t+1: hold from the close before the last day
    sig[eq] = np.repeat(tom.shift(-1).fillna(0).values[:, None], len(eq), axis=1)
    c["turn_of_month_equity"] = sig

    # month-end Treasury extension: long bond futures over the last 5 trading days of the month
    days_left = month.groupby(month).cumcount(ascending=False)
    me = (days_left <= 4).astype(float)
    bd = [k for k in BONDS if k in r.columns]
    sig = pd.DataFrame(0.0, index=idx, columns=r.columns)
    sig[bd] = np.repeat(me.shift(-1).fillna(0).values[:, None], len(bd), axis=1)
    c["month_end_treasuries"] = sig
    return c


def strategy_returns(sig: pd.DataFrame, r: pd.DataFrame, cost: pd.DataFrame, lag: int) -> pd.Series:
    pos = sig.shift(lag - 1) if lag > 1 else sig           # lag 1: held over t+1; lag 2: over t+2
    pos = pos.where(r.shift(-1).notna(), 0.0).fillna(0)
    gross = (pos.shift(1) * r).sum(axis=1)
    tc = (pos.diff().abs() * cost).sum(axis=1)
    live = r.notna().sum(axis=1).replace(0, np.nan)
    return ((gross - tc) / live).fillna(0)                  # equal risk per live market


def alpha(y: pd.Series, X: pd.DataFrame) -> dict:
    d = pd.concat([y.rename("y"), X], axis=1).dropna()
    d = d.loc[d["y"].ne(0).idxmax():]                   # from first active day; idle days count as zero
    if len(d) < 250:
        return {"n": len(d)}
    m = sm.OLS(d["y"], sm.add_constant(d[X.columns])).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
    ann = d["y"].std() * 16
    return {"n": len(d), "sharpe": d["y"].mean() * 256 / ann, "alpha_ann_sr": m.params["const"] * 256 / ann,
            "alpha_t": m.tvalues["const"], **{f"beta_{k}": m.params[k] for k in X.columns}}


def main():
    s, u = data.load_settings(), data.load_universe()
    p = backtest.prepare(data.load_all(u, data.data_root()), u, s)
    vol = p.vol.shift(1)
    r = p.prices.diff() / vol
    mult = u.loc[r.columns, "multiplier"]
    cost = (u.loc[r.columns, "slippage_points"] * mult + u.loc[r.columns, "commission_usd"]) / (vol * mult)
    book = backtest.run(p, s).returns.rename("trend_book")
    spx = r["SP500_micro"].rename("spx")
    X = pd.concat([spx, book], axis=1)

    rows = []
    for name, sig in candidates(r, p.prices, u.loc[r.columns, "asset_class"]).items():
        for lag in (1, 2):
            y = strategy_returns(sig, r, cost, lag)
            for label, (a, b) in (("discovery", DISCOVERY), ("holdout", HOLDOUT)):
                res = alpha(y.loc[a:b], X.loc[a:b])
                rows.append({"candidate": name, "fill": "close t" if lag == 1 else "close t+1", "window": label, **res})
    out = pd.DataFrame(rows)
    pd.set_option("display.width", 200)
    cols = ["candidate", "fill", "window", "n", "sharpe", "alpha_ann_sr", "alpha_t", "beta_spx", "beta_trend_book"]
    print(out[cols].round(2).to_string(index=False))
    return out


if __name__ == "__main__":
    main()

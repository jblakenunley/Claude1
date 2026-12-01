"""Daily event-driven backtest with compounding capital, integer contracts,
position buffering, next-day execution, slippage, commission and roll costs.

Timing: forecasts and targets use data to the close of day t. Orders fill at the
close of t+1. The position is therefore exposed to the price change of t+2.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import portfolio, signals
from .data import Instrument


@dataclass
class Prepared:
    prices: pd.DataFrame
    vol: pd.DataFrame
    contract: pd.DataFrame
    forecasts: dict[str, pd.DataFrame]
    classes: pd.Series
    universe: pd.DataFrame


def prepare(instruments: dict[str, Instrument], universe: pd.DataFrame, settings: dict) -> Prepared:
    names = list(instruments)
    vol = {n: signals.price_vol(instruments[n].adjusted, settings["vol_span_days"], settings["vol_long_run_weight"]) for n in names}
    raw = {r: pd.DataFrame({n: fn(instruments[n], vol[n]) for n in names}) for r, fn in signals.RULES.items()}
    idx = raw["ewmac8"].index
    idx = idx[idx.dayofweek < 5]                  # weekend stamps are partial sessions: drop them
    # carry an instrument's last value across its own holidays so one market's closure
    # never reshuffles the weights of the others
    raw = {r: df.reindex(idx).ffill(limit=5) for r, df in raw.items()}
    forecasts = signals.scaled_forecasts(raw, settings["forecast_cap"])
    prices = pd.DataFrame({n: instruments[n].adjusted for n in names}).reindex(idx).ffill(limit=5)
    contract = pd.DataFrame({n: instruments[n].multiple["PRICE_CONTRACT"] for n in names}).reindex(idx).ffill(limit=5)
    vol_df = pd.DataFrame(vol).reindex(idx).ffill(limit=5)
    return Prepared(prices, vol_df, contract, forecasts, universe["asset_class"], universe)


@dataclass
class Result:
    equity: pd.Series
    returns: pd.Series
    positions: pd.DataFrame
    pnl_by_instrument: pd.DataFrame
    costs: pd.Series
    trades: pd.Series
    idm: pd.Series
    fdm: pd.Series
    meta: dict = field(default_factory=dict)


def book(p: Prepared, settings: dict, rule_weights: dict[str, float] | None = None):
    """Combined forecasts, instrument weights, IDM and FDM for every date. Shared by
    the backtest and the live trader so both size positions identically."""
    rw = dict(rule_weights or settings["rule_weights"])
    fdm = portfolio.fdm_series(p.forecasts, rw, settings["fdm_cap"])
    F = portfolio.combine(p.forecasts, rw, fdm, settings["forecast_cap"])
    hist_ok = p.prices.notna().cumsum() >= settings["min_history_days"]
    live = F.notna() & p.vol.notna() & p.prices.notna() & hist_ok
    W = portfolio.instrument_weights(live, p.classes, settings["asset_class_weights"])
    # vol-normalised subsystem returns for the IDM (forecast lagged two days, as traded)
    sub = (F.shift(2) / 10) * p.prices.diff() / (p.vol.shift(2) * 16)
    idm = portfolio.idm_series(sub, W, settings["idm_cap"])
    return F, W, idm, fdm, rw


def run(p: Prepared, settings: dict, rule_weights: dict[str, float] | None = None, start: str | None = None) -> Result:
    F, W, idm, fdm, rw = book(p, settings, rule_weights)

    if start:
        keep = F.index >= pd.Timestamp(start)
        F, W, idm, fdm = F[keep], W[keep], idm[keep], fdm[keep]
    idx = F.index
    names = list(F.columns)
    u = p.universe.loc[names]
    mult = u["multiplier"].values.astype(float)
    cost_per = (u["slippage_points"].values * mult + u["commission_usd"].values).astype(float)

    P = p.prices.reindex(idx)[names].values
    V = p.vol.reindex(idx)[names].values
    C = p.contract.reindex(idx)[names].values
    Fv, Wv, Iv = F[names].values, W[names].values, idm.values
    buf_frac = settings["buffer_fraction"]

    n, k = len(idx), len(names)
    equity = np.empty(n); held = np.zeros(k); pending = np.zeros(k)
    pos_hist = np.zeros((n, k)); pnl_inst = np.zeros((n, k)); costs = np.zeros(n); trades = np.zeros(n)
    eq = float(settings["capital_usd"])
    prev_P = np.full(k, np.nan)

    for t in range(n):
        Pt = P[t]
        move = np.where(np.isnan(Pt) | np.isnan(prev_P), 0.0, Pt - prev_P)
        pnl = held * move * mult
        cost = 0.0
        if t > 0:  # roll: close old contract and open new one at the same size
            rolled = (C[t] != C[t - 1]) & ~np.isnan(C[t]) & ~np.isnan(C[t - 1])
            cost += float((2 * np.abs(held) * cost_per * rolled).sum())
        # execute yesterday's orders at today's close
        tradable = ~np.isnan(Pt)
        delta = np.where(tradable, pending - held, 0.0)
        cost += float((np.abs(delta) * cost_per).sum())
        trades[t] = np.abs(delta).sum()
        held = held + delta
        eq += float(pnl.sum()) - cost
        pnl_inst[t] = pnl; costs[t] = cost; equity[t] = eq; pos_hist[t] = held
        prev_P = np.where(np.isnan(Pt), prev_P, Pt)
        if eq <= 0:
            equity[t:] = 0; break

        # targets for tomorrow
        target, unit = portfolio.target_positions(Fv[t], V[t], Wv[t], Iv[t], mult, prev_P, eq, settings)
        pending = portfolio.buffered(held, target, unit, buf_frac)

    eqs = pd.Series(equity, index=idx)
    rets = (eqs.diff() / eqs.shift(1)).fillna(0)
    return Result(eqs, rets, pd.DataFrame(pos_hist, index=idx, columns=names),
                  pd.DataFrame(pnl_inst, index=idx, columns=names), pd.Series(costs, index=idx),
                  pd.Series(trades, index=idx), idm, fdm, {"rule_weights": rw})


def stats(r: Result) -> dict:
    ret = r.returns
    ret = ret[ret.ne(0).cummax()]                       # from first traded day
    years = len(ret) / 256
    eq = r.equity.loc[ret.index]
    cagr = (eq.iloc[-1] / eq.iloc[0]) ** (1 / years) - 1 if years > 0 and eq.iloc[0] > 0 else np.nan
    vol = ret.std() * 16
    dd = eq / eq.cummax() - 1
    down = ret[ret < 0].std() * 16
    monthly = (1 + ret).groupby(ret.index.to_period("M")).prod() - 1
    yearly = (1 + ret).groupby(ret.index.year).prod() - 1
    cost_drag = (r.costs.loc[ret.index] / r.equity.shift(1).loc[ret.index]).sum() / years
    return {
        "start": str(ret.index[0].date()), "end": str(ret.index[-1].date()), "years": round(years, 1),
        "cagr": cagr, "ann_vol": vol, "sharpe": ret.mean() * 256 / vol if vol else np.nan,
        "sortino": ret.mean() * 256 / down if down else np.nan, "max_drawdown": dd.min(),
        "skew_monthly": monthly.skew(), "worst_month": monthly.min(), "worst_year": yearly.min(),
        "best_year": yearly.max(), "pct_years_positive": (yearly > 0).mean(), "cost_drag_annual": cost_drag,
        "final_equity": eq.iloc[-1],
    }

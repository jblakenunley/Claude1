"""desk command line.

  python -m desk backtest [--start 2005-01-01] [--rules trend|carry|all] [--capital 1000000] [--out DIR]
  python -m desk update                 # append today's settlements from IB (paper connection is enough)
  python -m desk trade                  # dry run: show today's target book and the orders it implies
  python -m desk trade --execute        # send those orders to the IB PAPER account
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import backtest, data, portfolio, risk


def _rules(settings, which):
    rw = settings["rule_weights"]
    if which == "trend":
        return {k: v for k, v in rw.items() if k != "carry"}
    if which == "carry":
        return {"carry": 1.0}
    return rw


def cmd_backtest(a, settings, universe):
    if a.capital:
        settings["capital_usd"] = a.capital
    p = backtest.prepare(data.load_all(universe, data.data_root(a.data)), universe, settings)
    r = backtest.run(p, settings, _rules(settings, a.rules), start=a.start)
    st = backtest.stats(r)
    contrib = r.pnl_by_instrument.div(r.equity.shift(1), axis=0).T.groupby(universe["asset_class"]).sum().T
    st["return_by_asset_class_annual"] = (contrib.sum() / (len(contrib) / 256)).round(4).to_dict()
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in st.items()}, indent=2, default=str))
    if a.out:
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        r.equity.rename("equity").to_csv(out / "equity.csv")
        ((1 + r.returns).groupby(r.returns.index.year).prod() - 1).rename("return").to_csv(out / "yearly.csv")
        r.positions.iloc[-1].rename("contracts").to_csv(out / "last_positions.csv")
        (out / "stats.json").write_text(json.dumps(st, indent=2, default=str))


def cmd_update(a, settings, universe):
    """Extend every instrument from its last stored date to today, contract by contract.

    The same path handles one day or a multi-year gap: for each business day it
    picks the held and carry contracts by the roll rules, pulls each contract's
    closes once, and stitches rolls with the old contract's price on the roll day.
    """
    from . import broker_ib as ibx
    root = data.data_root(a.data)
    ib = ibx.connect(settings, a.port)
    today = dt.date.today()
    for name, row in universe.iterrows():
        try:
            inst = data.load_instrument(name, root)
            start = (inst.adjusted.index[-1] + pd.offsets.BDay(1)).date()
            if start > today:
                print(f"{name}: current"); continue
            listed = ibx.listed_contracts(ib, row)
            by_id = {x.id: x for x in listed}
            cache: dict[int, pd.Series] = {}

            def closes(c):
                if c.id not in cache:
                    cache[c.id] = ibx.history(ib, c.contract, start - dt.timedelta(days=7), min(c.expiry, today))
                return cache[c.id]

            added, skipped, checked = 0, 0, False
            for day in pd.bdate_range(start, today):
                held, carry = ibx.choose_contracts(listed, row, day.date())
                if held is None:
                    skipped += 1; continue
                hs = closes(held)
                if day not in hs.index:
                    continue                                   # holiday for this market
                if not checked:
                    prev = int(inst.multiple["PRICE_CONTRACT"].iloc[-1])
                    ref = float(inst.multiple["PRICE"].iloc[-1]) if prev == held.id else None
                    err = ibx.sanity(held, row, float(hs[day]), ref)
                    if err:
                        raise ValueError(f"REFUSED, {err}")
                    checked = True
                last_id = int(inst.multiple["PRICE_CONTRACT"].iloc[-1])
                old_px = None
                if last_id != held.id:
                    old = by_id.get(last_id)
                    os_ = closes(old) if old else pd.Series(dtype=float)
                    if day not in os_.index:
                        raise ValueError(f"roll {last_id}->{held.id} on {day.date()}: no close for the old contract")
                    old_px = float(os_[day])
                cs = closes(carry) if carry else pd.Series(dtype=float)
                inst = data.append_day(inst, day, float(hs[day]), held.id, float(cs.get(day, np.nan)),
                                       carry.id if carry else np.nan, old_px)
                added += 1
            data.save_instrument(inst, root)
            print(f"{name}: +{added} days, last {inst.adjusted.index[-1].date()}, holding {int(inst.multiple['PRICE_CONTRACT'].iloc[-1])}")
        except Exception as e:  # one market's failure never stops the rest
            print(f"{name}: FAILED {e}")
    ib.disconnect()


def cmd_trade(a, settings, universe):
    from . import broker_ib as ibx
    if risk.killed():
        sys.exit(f"Kill file present at {risk.KILL_FILE}. Not trading.")
    root = data.data_root(a.data)
    insts = data.load_all(universe, root)
    p = backtest.prepare(insts, universe, settings)
    stale = [n for n in p.prices if p.prices[n].last_valid_index() is not None
             and (pd.Timestamp.today() - p.prices[n].last_valid_index()).days > 5]
    if stale:
        sys.exit(f"Stale data, run `python -m desk update` first: {', '.join(stale)}")
    F, W, idm, _, _ = backtest.book(p, settings)
    names = list(F.columns); u = universe.loc[names]

    ib = ibx.connect(settings, a.port)
    equity = ibx.net_liquidation(ib)
    state = risk.load_state()
    hwm = max(float(state.get("high_water", equity)), equity)
    floor = 1.0 if a.reset_breaker else float(state.get("breaker_floor", 1.0))
    scale = risk.drawdown_scale(equity, hwm, settings["risk"]["drawdown_steps"], floor)

    settle = {n: float(insts[n].multiple["PRICE"].iloc[-1]) for n in names}   # last settlement of the held contract
    target, unit = portfolio.target_positions(F.iloc[-1].values, p.vol.iloc[-1].values, W.iloc[-1].values,
                                              float(idm.iloc[-1]), u["multiplier"].values.astype(float),
                                              p.prices.iloc[-1].values, equity * scale, settings)
    held_ib = ibx.positions_by_conid(ib)
    today = dt.date.today()
    orders, rows, contracts, ticks = [], [], {}, {}
    for k, name in enumerate(names):
        row = u.loc[name]
        listed = ibx.listed_contracts(ib, row)
        held_c, _ = ibx.choose_contracts(listed, row, today)
        if held_c is None:
            rows.append((name, None, None, target[k], "no contract")); continue
        contracts[(name, held_c.contract_month)] = held_c.contract; ticks[(name, held_c.contract_month)] = held_c.min_tick
        cur = held_ib.get(held_c.contract.conId, 0)
        roll_in = 0
        for old in listed:                               # positions left in other months: roll them
            q = held_ib.get(old.contract.conId, 0)
            if old.contract.conId != held_c.contract.conId and q:
                contracts[(name, old.contract_month)] = old.contract; ticks[(name, old.contract_month)] = old.min_tick
                orders.append(risk.Order(name, old.contract_month, int(-q), np.nan, "roll-out"))
                roll_in += int(q)
        total = cur + roll_in
        new = int(portfolio.buffered(np.array([total]), np.array([target[k]]), np.array([unit[k]]), settings["buffer_fraction"])[0])
        qty = roll_in + (new - int(total))               # one order in the held contract: roll-in plus rebalance
        if qty:
            orders.append(risk.Order(name, held_c.contract_month, qty, settle[name] if not roll_in else np.nan,
                                     "roll-in" if roll_in else "rebalance"))
        cur = total
        rows.append((name, held_c.contract_month, cur, round(target[k], 2), new))

    # live mids for the collar: an order is refused if the market has moved >collar from the settlement it was sized on
    mids = {}
    for o in orders:
        t = ib.reqTickers(contracts[(o.instrument, o.contract)])[0]
        mids[(o.instrument, o.contract)] = (t.bid + t.ask) / 2 if (t.bid and t.ask and t.bid > 0 and t.ask > 0) else np.nan
    for o in orders:
        if np.isnan(o.reference_price):
            o.reference_price = mids[(o.instrument, o.contract)]
    ok, bad = risk.check_orders(orders, dict(zip(names, target)), dict(zip(names, unit)), mids, settings)
    margin = ibx.initial_margin_after(ib, [(contracts[(o.instrument, o.contract)], o.quantity) for o in ok]) if ok else 0.0
    merr = risk.check_margin(margin, equity, settings)

    print(f"equity {equity:,.0f}  high-water {hwm:,.0f}  breaker scale {scale:.2f}  IDM {float(idm.iloc[-1]):.2f}")
    print(pd.DataFrame(rows, columns=["instrument", "contract", "held", "target", "new"]).to_string(index=False))
    for o in ok:
        print(f"ORDER {o.reason:9s} {o.instrument:14s} {o.contract} {o.quantity:+d}")
    for o, why in bad:
        print(f"REJECT {o.instrument} {o.contract} {o.quantity:+d}: {why}")
    if merr:
        print(f"REJECT ALL: {merr}")

    if a.execute and ok and not merr:
        b = settings["broker"]
        for o in ok:
            trade, status = ibx.work_limit_order(ib, contracts[(o.instrument, o.contract)], o.quantity, ticks[(o.instrument, o.contract)],
                                                 b["limit_step_ticks"], b["limit_max_steps"], b["limit_step_seconds"])
            print(f"{o.instrument} {o.contract} {o.quantity:+d}: {status}")
    state.update({"high_water": hwm, "breaker_floor": min(floor, scale), "last_run": str(dt.datetime.now()),
                  "equity": equity, "executed": bool(a.execute)})
    risk.save_state(state)
    ib.disconnect()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="desk")
    ap.add_argument("--data", help="price data root (default $DESK_DATA or ~/desk-data/futures)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("backtest"); b.add_argument("--start"); b.add_argument("--rules", default="all", choices=["all", "trend", "carry"])
    b.add_argument("--capital", type=float); b.add_argument("--out")
    u = sub.add_parser("update"); u.add_argument("--port", type=int)
    t = sub.add_parser("trade"); t.add_argument("--execute", action="store_true"); t.add_argument("--port", type=int)
    t.add_argument("--reset-breaker", action="store_true")
    a = ap.parse_args(argv)
    settings, universe = data.load_settings(), data.load_universe()
    {"backtest": cmd_backtest, "update": cmd_update, "trade": cmd_trade}[a.cmd](a, settings, universe)


if __name__ == "__main__":
    main()

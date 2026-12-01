"""Interactive Brokers adapter (ib_async): contract selection, daily data, positions, orders.

Paper trading is the default and the only mode reachable without an explicit
environment switch: connections go to the paper port (7497) unless
DESK_ALLOW_LIVE=1 is set AND a port is passed on the command line.
"""
from __future__ import annotations

import datetime as dt
import math
import os
from dataclasses import dataclass

import pandas as pd

MONTH_CODES = "FGHJKMNQUVXZ"


def _month_code(yyyymm: str) -> str:
    return MONTH_CODES[int(yyyymm[4:6]) - 1]


@dataclass
class Listed:
    contract: object         # ib_async Future
    contract_month: str      # YYYYMM
    expiry: dt.date
    min_tick: float
    multiplier: float

    @property
    def id(self) -> int:     # pysystemtrade contract id format, e.g. 20240600
        return int(self.contract_month) * 100


def connect(settings: dict, port: int | None = None):
    from ib_async import IB
    b = settings["broker"]
    if port is not None and port != b["paper_port"] and os.environ.get("DESK_ALLOW_LIVE") != "1":
        raise PermissionError("Live port refused. Set DESK_ALLOW_LIVE=1 to trade a live account.")
    ib = IB()
    ib.connect(b["host"], port or b["paper_port"], clientId=b["client_id"])
    return ib


def listed_contracts(ib, row: pd.Series, include_expired: bool = True) -> list[Listed]:
    from ib_async import Future
    details = ib.reqContractDetails(Future(symbol=row["ib_symbol"], exchange=row["exchange"], currency="USD",
                                           includeExpired=include_expired))
    out = []
    for d in details:
        c = d.contract
        exp = dt.datetime.strptime(c.lastTradeDateOrContractMonth[:8], "%Y%m%d").date()
        out.append(Listed(c, d.contractMonth, exp, float(d.minTick), float(c.multiplier or 0)))
    return sorted(out, key=lambda x: x.expiry)


def choose_contracts(listed: list[Listed], row: pd.Series, today: dt.date) -> tuple[Listed | None, Listed | None]:
    """Held contract per the hold cycle and roll offset; carry contract per the priced cycle."""
    hold = [x for x in listed if _month_code(x.contract_month) in row["hold_cycle"]
            and x.expiry + dt.timedelta(days=int(row["roll_offset_days"])) > today]
    if not hold:
        return None, None
    held = hold[0]
    priced = [x for x in listed if _month_code(x.contract_month) in row["priced_cycle"]]
    i = next((k for k, x in enumerate(priced) if x.contract_month == held.contract_month), None)
    carry = None
    if i is not None:
        j = i + int(row["carry_offset"])
        carry = priced[j] if 0 <= j < len(priced) else None
    return held, carry


def daily_close(ib, contract, days: int = 5) -> pd.Series:
    bars = ib.reqHistoricalData(contract, endDateTime="", durationStr=f"{days} D", barSizeSetting="1 day",
                                whatToShow="TRADES", useRTH=False, formatDate=1)
    return pd.Series({pd.Timestamp(b.date): b.close for b in bars}, dtype=float)


def history(ib, contract, start: dt.date, end: dt.date) -> pd.Series:
    """Daily closes for one contract between start and end (IB serves expired futures for a limited time)."""
    days = (end - start).days + 7
    dur = f"{days} D" if days <= 365 else f"{math.ceil(days / 365)} Y"
    bars = ib.reqHistoricalData(contract, endDateTime=dt.datetime.combine(end, dt.time(23, 59)), durationStr=dur,
                                barSizeSetting="1 day", whatToShow="TRADES", useRTH=False, formatDate=1)
    s = pd.Series({pd.Timestamp(b.date).normalize(): b.close for b in bars}, dtype=float)
    return s.loc[pd.Timestamp(start):pd.Timestamp(end)]


def sanity(listed: Listed, row: pd.Series, ib_price: float, our_price: float | None) -> str | None:
    """Refuse an instrument whose IB multiplier or price scale disagrees with our data."""
    if listed.multiplier and not math.isclose(listed.multiplier, float(row["multiplier"]), rel_tol=1e-6):
        return f"multiplier mismatch: IB {listed.multiplier} vs ours {row['multiplier']}"
    if our_price and our_price > 0 and abs(ib_price / our_price - 1) > 0.10:
        return f"price scale mismatch: IB {ib_price} vs ours {our_price}"
    return None


def net_liquidation(ib) -> float:
    for v in ib.accountSummary():
        if v.tag == "NetLiquidation" and v.currency in ("USD", "BASE"):
            return float(v.value)
    raise RuntimeError("NetLiquidation not available")


def positions_by_conid(ib) -> dict[int, float]:
    """{conId: signed contracts} for futures positions. Keyed by conId because the
    contract month and the expiry month differ for some markets (e.g. crude)."""
    out: dict[int, float] = {}
    for p in ib.positions():
        if p.contract.secType == "FUT":
            out[p.contract.conId] = out.get(p.contract.conId, 0) + p.position
    return out


def initial_margin_after(ib, orders: list[tuple[object, int]]) -> float:
    """Sum of what-if initial margin after each order (approximate: evaluated independently)."""
    from ib_async import MarketOrder
    total = 0.0
    for contract, qty in orders:
        state = ib.whatIfOrder(contract, MarketOrder("BUY" if qty > 0 else "SELL", abs(qty)))
        v = float(state.initMarginAfter or 0)
        if v < 1e300:                       # IB sends DBL_MAX when a field is unset
            total = max(total, v)
    return total


def work_limit_order(ib, contract, qty: int, min_tick: float, step_ticks: int, max_steps: int, step_seconds: int):
    """Start at the mid, step toward the far touch `step_ticks` ticks at a time, cancel after max_steps."""
    from ib_async import LimitOrder
    side = "BUY" if qty > 0 else "SELL"
    t = ib.reqTickers(contract)[0]
    bid, ask = t.bid, t.ask
    if not (bid and ask and bid > 0 and ask > 0):
        return None, "no two-sided quote"
    px = round(((bid + ask) / 2) / min_tick) * min_tick
    order = LimitOrder(side, abs(qty), px)
    trade = ib.placeOrder(contract, order)
    for _ in range(max_steps):
        ib.sleep(step_seconds)
        if trade.isDone():
            return trade, "filled"
        px = px + (min_tick * step_ticks if qty > 0 else -min_tick * step_ticks)
        far = ask if qty > 0 else bid
        px = min(px, far) if qty > 0 else max(px, far)
        order.lmtPrice = round(px / min_tick) * min_tick
        ib.placeOrder(contract, order)
    ib.sleep(step_seconds)
    if not trade.isDone():
        ib.cancelOrder(order)
        return trade, "unfilled, cancelled"
    return trade, "filled"

"""Risk controls applied between the target book and the broker.

Breakers only ever reduce risk on their own. Restoring risk is a human decision:
delete the state file's `breaker_floor` entry or pass --reset-breaker.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

KILL_FILE = Path.home() / "desk-data" / "KILL"
STATE_FILE = Path.home() / "desk-data" / "state.json"


def killed() -> bool:
    return KILL_FILE.exists()


def load_state() -> dict:
    return json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2, default=str))


def drawdown_scale(equity: float, high_water: float, steps: list[list[float]], floor: float = 1.0) -> float:
    """Exposure multiplier from drawdown. Ratchets down only: never above `floor` (the
    lowest scale already hit) until a human resets it."""
    dd = 1 - equity / high_water if high_water > 0 else 0.0
    scale = 1.0
    for threshold, s in steps:
        if dd >= threshold:
            scale = s
    return min(scale, floor)


@dataclass
class Order:
    instrument: str
    contract: str
    quantity: int          # signed
    reference_price: float
    reason: str = "rebalance"


def check_orders(orders: list[Order], targets: dict[str, float], units: dict[str, float],
                 last_prices: dict[tuple[str, str], float], settings: dict) -> tuple[list[Order], list[tuple[Order, str]]]:
    """Pre-trade checks. Returns (passed, rejected-with-reason)."""
    r = settings["risk"]
    ok, bad, seen = [], [], set()
    for o in orders:
        key = (o.instrument, o.contract)
        if key in seen:
            bad.append((o, "duplicate order")); continue
        seen.add(key)
        if o.quantity == 0:
            continue
        lp = last_prices.get(key)
        if lp is None or not np.isfinite(lp):
            bad.append((o, "no current price")); continue
        if abs(o.reference_price / lp - 1) > r["price_collar_pct"]:
            bad.append((o, f"price collar: ref {o.reference_price} vs last {lp}")); continue
        if o.reason == "rebalance":
            ceiling = max(1.0, r["max_order_fraction_of_target"] * max(abs(targets.get(o.instrument, 0)), units.get(o.instrument, 0)))
            if abs(o.quantity) > ceiling:
                bad.append((o, f"size {o.quantity} exceeds {ceiling:.1f} contracts")); continue
        ok.append(o)
    return ok, bad


def check_margin(initial_margin: float, equity: float, settings: dict) -> str | None:
    limit = settings["risk"]["max_margin_to_equity"]
    if equity > 0 and initial_margin / equity > limit:
        return f"margin {initial_margin / equity:.0%} of equity exceeds {limit:.0%}"
    return None

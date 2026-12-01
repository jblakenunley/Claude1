"""Price data: load, daily-resample and store futures history.

Format is pysystemtrade's CSV layout, which is also what `desk update` writes:
  <root>/adjusted_prices_csv/<INSTRUMENT>.csv   DATETIME,price            (back-adjusted)
  <root>/multiple_prices_csv/<INSTRUMENT>.csv   DATETIME,CARRY,CARRY_CONTRACT,PRICE,PRICE_CONTRACT,FORWARD,FORWARD_CONTRACT

Seed history: robcarver17/pysystemtrade, data/futures/ (GPL-3, kept outside this repo).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def load_settings(path: str | os.PathLike | None = None) -> dict:
    return json.loads(Path(path or HERE / "config" / "settings.json").read_text())


def load_universe(path: str | os.PathLike | None = None) -> pd.DataFrame:
    return pd.read_csv(path or HERE / "config" / "universe.csv").set_index("instrument")


def data_root(root: str | os.PathLike | None = None) -> Path:
    r = Path(root or os.environ.get("DESK_DATA", Path.home() / "desk-data" / "futures"))
    if not (r / "adjusted_prices_csv").is_dir():
        raise FileNotFoundError(
            f"No price data at {r}. Seed it with: git clone --depth 1 --filter=blob:none --sparse "
            "https://github.com/robcarver17/pysystemtrade ~/desk-data/pst && cd ~/desk-data/pst && "
            "git sparse-checkout set data/futures/adjusted_prices_csv data/futures/multiple_prices_csv "
            "&& ln -s ~/desk-data/pst/data/futures ~/desk-data/futures   (or set DESK_DATA)"
        )
    return r


def _daily_last(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.index = pd.to_datetime(df.index).normalize()
    df = df[df.index.dayofweek < 5]   # weekend stamps are partial overnight sessions, not closes
    return df[~df.index.duplicated(keep="last")].sort_index()


@dataclass
class Instrument:
    name: str
    adjusted: pd.Series          # back-adjusted price, one row per trading day
    multiple: pd.DataFrame       # PRICE, PRICE_CONTRACT, CARRY, CARRY_CONTRACT


def load_instrument(name: str, root: Path) -> Instrument:
    adj = pd.read_csv(root / "adjusted_prices_csv" / f"{name}.csv", index_col=0)["price"]
    mult = pd.read_csv(root / "multiple_prices_csv" / f"{name}.csv", index_col=0)
    adj = _daily_last(adj.to_frame())["price"].dropna()
    mult = _daily_last(mult).reindex(adj.index).ffill()
    return Instrument(name, adj, mult)


def load_all(universe: pd.DataFrame, root: Path) -> dict[str, Instrument]:
    out = {}
    for name in universe.index:
        try:
            out[name] = load_instrument(name, root)
        except FileNotFoundError:
            continue
    return out


def append_day(inst: Instrument, date: pd.Timestamp, price: float, price_contract: int,
               carry: float | None, carry_contract: int, old_contract_price: float | None = None) -> Instrument:
    """Append one settlement and extend the back-adjusted series (Panama method).

    Same contract as yesterday: adjusted moves by today's price change.
    Rolled to a new contract: adjusted moves by the OLD contract's change today
    (old_contract_price is required), then all history shifts by new - old so the
    series ends on the new contract's price with no artificial jump.
    """
    date = pd.Timestamp(date).normalize()
    adj, mult = inst.adjusted.copy(), inst.multiple.copy()
    last = mult.iloc[-1]
    if int(last["PRICE_CONTRACT"]) == int(price_contract):
        adj.loc[date] = adj.iloc[-1] + (price - last["PRICE"])
    else:
        if old_contract_price is None:
            raise ValueError(f"{inst.name}: roll to {price_contract} needs today's price of {int(last['PRICE_CONTRACT'])}")
        adj.loc[date] = adj.iloc[-1] + (old_contract_price - last["PRICE"])
        adj += price - old_contract_price
    mult.loc[date] = {"PRICE": price, "PRICE_CONTRACT": price_contract, "CARRY": carry,
                      "CARRY_CONTRACT": carry_contract, "FORWARD": None, "FORWARD_CONTRACT": None}
    return Instrument(inst.name, adj.sort_index(), mult.sort_index())


def save_instrument(inst: Instrument, root: Path) -> None:
    inst.adjusted.rename("price").rename_axis("DATETIME").to_csv(root / "adjusted_prices_csv" / f"{inst.name}.csv")
    inst.multiple.rename_axis("DATETIME").to_csv(root / "multiple_prices_csv" / f"{inst.name}.csv")

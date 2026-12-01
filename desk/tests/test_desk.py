"""Offline tests: no network, no broker, synthetic data only.  Run: python3 -m pytest desk/tests -q"""
import datetime as dt
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from desk import backtest, broker_ib, data, portfolio, risk, signals

DAYS = pd.bdate_range("2000-01-03", periods=3000)


def _inst(name, drift, seed, contract_step=63, backwardation=0.0):
    rng = np.random.default_rng(seed)
    px = 100 + np.cumsum(drift + rng.normal(0, 1, len(DAYS)))
    contract = 200003 + (np.arange(len(DAYS)) // contract_step) * 3
    contract = (contract // 100) * 100 + 0  # keep a plausible yyyymm00 shape
    mult = pd.DataFrame({"PRICE": px, "PRICE_CONTRACT": (2000 + np.arange(len(DAYS)) // 252) * 10000 + 300,
                         "CARRY": px - backwardation, "CARRY_CONTRACT": (2000 + np.arange(len(DAYS)) // 252) * 10000 + 600},
                        index=DAYS)
    return data.Instrument(name, pd.Series(px, index=DAYS), mult)


def _universe(names, cls="equity"):
    return pd.DataFrame({"asset_class": cls, "multiplier": 10.0, "commission_usd": 1.0, "slippage_points": 0.01,
                         "ib_symbol": "X", "exchange": "X", "hold_cycle": "HMUZ", "priced_cycle": "HMUZ",
                         "roll_offset_days": -5, "carry_offset": 1}, index=pd.Index(names, name="instrument"))


def test_ewmac_sign_follows_trend():
    up = pd.Series(np.linspace(100, 200, 500), index=DAYS[:500])
    v = signals.price_vol(up + np.random.default_rng(0).normal(0, 0.5, 500))
    assert signals.ewmac(up, v, 16).dropna().iloc[-1] > 0
    assert signals.ewmac(-up, v, 16).dropna().iloc[-1] < 0


def test_carry_sign_and_direction():
    vol = pd.Series(1.0, index=DAYS[:300])
    later_cheaper = pd.DataFrame({"PRICE": 100.0, "CARRY": 98.0, "PRICE_CONTRACT": 20240300, "CARRY_CONTRACT": 20240600}, index=DAYS[:300])
    assert signals.carry(later_cheaper, vol).iloc[-1] > 0          # backwardation: long earns roll
    nearer_cheaper = pd.DataFrame({"PRICE": 100.0, "CARRY": 98.0, "PRICE_CONTRACT": 20240600, "CARRY_CONTRACT": 20240300}, index=DAYS[:300])
    assert signals.carry(nearer_cheaper, vol).iloc[-1] < 0         # contango seen from the nearer contract


def test_online_scalar_has_no_lookahead():
    raw = pd.DataFrame(np.random.default_rng(1).normal(0, 1, (3000, 3)), index=DAYS)
    a = signals.online_scalar(raw, min_obs=100)
    raw2 = raw.copy(); raw2.iloc[2000:] *= 50
    b = signals.online_scalar(raw2, min_obs=100)
    pd.testing.assert_series_equal(a.iloc[:2001], b.iloc[:2001])


def test_buffer_trades_only_to_edge():
    held, target, unit = np.array([0.0, 10.0, 5.0]), np.array([6.0, 6.0, 5.4]), np.array([10.0, 10.0, 10.0])
    out = portfolio.buffered(held, target, unit, 0.1)
    assert list(out) == [5.0, 7.0, 5.0]     # 0->edge 5, 10->edge 7, 5 already inside band


def test_target_positions_formula():
    s = {"vol_target": 0.2, "max_gross_leverage": 100}
    t, unit = portfolio.target_positions(np.array([10.0]), np.array([1.0]), np.array([1.0]), 1.0,
                                         np.array([50.0]), np.array([100.0]), 1_000_000, s)
    assert unit[0] == pytest.approx(1_000_000 * 0.2 / (16 * 50))
    assert t[0] == pytest.approx(unit[0])


def test_leverage_cap_scales_book():
    s = {"vol_target": 0.2, "max_gross_leverage": 1.0}
    t, _ = portfolio.target_positions(np.array([20.0]), np.array([0.01]), np.array([1.0]), 1.0,
                                      np.array([50.0]), np.array([100.0]), 1_000_000, s)
    assert abs(t[0]) * 100 * 50 / 1_000_000 == pytest.approx(1.0)


def test_append_day_same_contract_and_roll():
    idx = pd.bdate_range("2024-01-01", periods=2)
    inst = data.Instrument("X", pd.Series([100.0, 101.0], index=idx),
                           pd.DataFrame({"PRICE": [100.0, 101.0], "PRICE_CONTRACT": [20240300] * 2,
                                         "CARRY": [102.0, 103.0], "CARRY_CONTRACT": [20240600] * 2}, index=idx))
    a = data.append_day(inst, pd.Timestamp("2024-01-03"), 102.0, 20240300, 104.0, 20240600)
    assert a.adjusted.iloc[-1] == 102.0
    b = data.append_day(a, pd.Timestamp("2024-01-04"), 105.0, 20240600, 107.0, 20240900, old_contract_price=103.0)
    assert b.adjusted.iloc[-1] == 105.0            # series ends on the new contract's price
    assert b.adjusted.iloc[-1] - b.adjusted.iloc[-2] == pytest.approx(1.0)   # move = old contract's 102 -> 103
    with pytest.raises(ValueError):
        data.append_day(a, pd.Timestamp("2024-01-04"), 105.0, 20240600, 107.0, 20240900)


def _settings():
    s = data.load_settings()
    s.update({"asset_class_weights": {"equity": 1.0}, "min_history_days": 100})
    return s


def test_backtest_profits_from_persistent_trends_and_pays_costs():
    names = ["A", "B", "C"]
    insts = {"A": _inst("A", 0.15, 1), "B": _inst("B", -0.15, 2), "C": _inst("C", 0.1, 3)}
    s = _settings()
    p = backtest.prepare(insts, _universe(names), s)
    r = backtest.run(p, s, rule_weights={k: v for k, v in s["rule_weights"].items() if k != "carry"})
    assert r.equity.iloc[-1] > s["capital_usd"]
    assert r.costs.sum() > 0
    assert (r.positions["B"].iloc[-500:] < 0).mean() > 0.8      # short the falling market


def test_backtest_does_not_trade_noise_much():
    insts = {n: _inst(n, 0.0, i + 10) for i, n in enumerate(["A", "B", "C"])}
    s = _settings()
    r = backtest.run(backtest.prepare(insts, _universe(list(insts)), s), s)
    st = backtest.stats(r)
    assert abs(st["sharpe"]) < 1.0        # no edge in a random walk beyond what noise allows


def test_drawdown_breaker_ratchets_down():
    steps = [[0.15, 0.75], [0.25, 0.5]]
    assert risk.drawdown_scale(100, 100, steps) == 1.0
    assert risk.drawdown_scale(80, 100, steps) == 0.75
    assert risk.drawdown_scale(95, 100, steps, floor=0.75) == 0.75   # recovery does not restore risk


def test_pre_trade_checks():
    s = data.load_settings()
    o = [risk.Order("A", "202403", 3, 100.0), risk.Order("A", "202403", 1, 100.0),
         risk.Order("B", "202403", 50, 100.0), risk.Order("C", "202403", 2, 110.0)]
    ok, bad = risk.check_orders(o, {"A": 3, "B": 4, "C": 2}, {"A": 2, "B": 2, "C": 2},
                                {("A", "202403"): 100.2, ("B", "202403"): 100.0, ("C", "202403"): 100.0}, s)
    assert [x.instrument for x in ok] == ["A"]
    reasons = " ".join(w for _, w in bad)
    assert "duplicate" in reasons and "exceeds" in reasons and "collar" in reasons


def test_contract_choice_respects_cycle_and_roll_offset():
    def L(m, exp):
        return broker_ib.Listed(SimpleNamespace(), m, exp, 0.25, 5.0)
    listed = [L("202412", dt.date(2024, 12, 20)), L("202503", dt.date(2025, 3, 21)), L("202506", dt.date(2025, 6, 20))]
    row = pd.Series({"hold_cycle": "HMUZ", "priced_cycle": "HMUZ", "roll_offset_days": -5, "carry_offset": 1})
    held, carry = broker_ib.choose_contracts(listed, row, dt.date(2024, 12, 10))
    assert (held.contract_month, carry.contract_month) == ("202412", "202503")
    held, carry = broker_ib.choose_contracts(listed, row, dt.date(2024, 12, 16))   # inside 5 days of expiry
    assert (held.contract_month, carry.contract_month) == ("202503", "202506")


def test_live_port_refused_without_switch(monkeypatch):
    monkeypatch.delenv("DESK_ALLOW_LIVE", raising=False)
    with pytest.raises(PermissionError):
        broker_ib.connect(data.load_settings(), port=7496)


def test_update_bridges_gap_through_a_roll(tmp_path, monkeypatch):
    """Store ends on the Mar contract; IB serves Mar and Jun closes; update must roll and stitch."""
    from desk import __main__ as cli
    root = tmp_path / "futures"; (root / "adjusted_prices_csv").mkdir(parents=True); (root / "multiple_prices_csv").mkdir()
    idx = pd.bdate_range("2025-02-24", "2025-02-28")
    inst = data.Instrument("X", pd.Series([100.0, 101, 102, 103, 104], index=idx),
                           pd.DataFrame({"PRICE": [100.0, 101, 102, 103, 104], "PRICE_CONTRACT": 20250300,
                                         "CARRY": 99.0, "CARRY_CONTRACT": 20250600, "FORWARD": np.nan,
                                         "FORWARD_CONTRACT": np.nan}, index=idx))
    data.save_instrument(inst, root)
    mar = broker_ib.Listed(SimpleNamespace(), "202503", dt.date(2025, 3, 21), 0.25, 10.0)
    jun = broker_ib.Listed(SimpleNamespace(), "202506", dt.date(2025, 6, 20), 0.25, 10.0)
    sep = broker_ib.Listed(SimpleNamespace(), "202509", dt.date(2025, 9, 19), 0.25, 10.0)
    days = pd.bdate_range("2025-02-17", "2025-03-21")
    series = {20250300: pd.Series(np.arange(len(days)) + 100.0 - 5, index=days),     # +1 a day
              20250600: pd.Series(np.arange(len(days)) + 98.0 - 5, index=days),
              20250900: pd.Series(np.arange(len(days)) + 96.0 - 5, index=days)}
    monkeypatch.setattr(broker_ib, "connect", lambda s, p=None: SimpleNamespace(disconnect=lambda: None))
    monkeypatch.setattr(broker_ib, "listed_contracts", lambda ib, row: [mar, jun, sep])
    # history receives the ib_async contract object; map it back to its contract id
    ids = {id(mar.contract): 20250300, id(jun.contract): 20250600, id(sep.contract): 20250900}
    monkeypatch.setattr(broker_ib, "history", lambda ib, c, s, e: series[ids[id(c)]].loc[pd.Timestamp(s):pd.Timestamp(e)])
    class FakeDate(dt.date):
        @classmethod
        def today(cls):
            return dt.date(2025, 3, 21)
    monkeypatch.setattr(cli.dt, "date", FakeDate)
    u = _universe(["X"]); u["multiplier"] = 10.0
    cli.cmd_update(SimpleNamespace(data=str(root), port=None), data.load_settings(), u)
    out = data.load_instrument("X", root)
    assert out.adjusted.index[-1] == pd.Timestamp("2025-03-21")
    assert int(out.multiple["PRICE_CONTRACT"].iloc[-1]) == 20250600          # rolled 5 days before Mar expiry
    assert out.adjusted.iloc[-1] == pytest.approx(series[20250600].iloc[-1])  # ends on the held contract
    assert np.allclose(out.adjusted.diff().loc["2025-03-03":], 1.0)           # every day +1: no roll jump


def test_trade_dry_run_books_orders_per_instrument(tmp_path, monkeypatch, capsys):
    """End-to-end dry run against a fake broker: two markets share a contract month,
    one holds a stale month that must roll. Nothing is sent."""
    from desk import __main__ as cli
    root = tmp_path / "futures"; (root / "adjusted_prices_csv").mkdir(parents=True); (root / "multiple_prices_csv").mkdir()
    days = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=2500)
    rng = np.random.default_rng(7)
    for name, drift in [("A", 0.2), ("B", -0.2)]:
        px = 1000 + np.cumsum(drift + rng.normal(0, 1, len(days)))
        data.save_instrument(data.Instrument(name, pd.Series(px, index=days), pd.DataFrame(
            {"PRICE": px, "PRICE_CONTRACT": 20990300, "CARRY": px, "CARRY_CONTRACT": 20990600,
             "FORWARD": np.nan, "FORWARD_CONTRACT": np.nan}, index=days)), root)
    last = {n: float(data.load_instrument(n, root).multiple["PRICE"].iloc[-1]) for n in "AB"}

    def L(month, conid, exp):
        return broker_ib.Listed(SimpleNamespace(conId=conid), month, exp, 0.25, 10.0)
    far = dt.date.today() + dt.timedelta(days=200)
    listed = {"A": [L("209903", 1, far), L("209906", 2, far + dt.timedelta(days=90))],
              "B": [L("209812", 10, dt.date.today() + dt.timedelta(days=2)), L("209903", 11, far)]}
    by_conid = {c.contract.conId: n for n, ls in listed.items() for c in ls}
    fake = SimpleNamespace(disconnect=lambda: None,
                           reqTickers=lambda c: [SimpleNamespace(bid=last[by_conid[c.conId]] - 0.25, ask=last[by_conid[c.conId]] + 0.25)])
    monkeypatch.setattr(broker_ib, "connect", lambda s, p=None: fake)
    monkeypatch.setattr(broker_ib, "net_liquidation", lambda ib: 1_000_000.0)
    monkeypatch.setattr(broker_ib, "listed_contracts", lambda ib, row: listed[row.name])
    monkeypatch.setattr(broker_ib, "positions_by_conid", lambda ib: {10: -3.0})       # B short 3 in the expiring month
    monkeypatch.setattr(broker_ib, "initial_margin_after", lambda ib, o: 10_000.0)
    monkeypatch.setattr(risk, "STATE_FILE", tmp_path / "state.json")
    monkeypatch.setattr(risk, "KILL_FILE", tmp_path / "KILL")
    s = data.load_settings(); s["asset_class_weights"] = {"equity": 1.0}; s["min_history_days"] = 100
    monkeypatch.setattr(data, "load_settings", lambda *a: s)
    u = _universe(["A", "B"])
    cli.cmd_trade(SimpleNamespace(data=str(root), port=None, execute=False, reset_breaker=False), s, u)
    out = capsys.readouterr().out
    orders = [l for l in out.splitlines() if l.startswith("ORDER")]
    assert any(" A " in l and "209903" in l and "+" in l for l in orders)       # long the rising market
    assert any(" B " in l and "209812" in l and "+3" in l for l in orders)      # buy back the expiring short
    assert any(" B " in l and "209903" in l and "-" in l for l in orders)       # re-short in the held month
    assert "REJECT" not in out
    assert not risk.STATE_FILE.exists() or '"executed": false' in risk.STATE_FILE.read_text()

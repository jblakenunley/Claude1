# desk — systematic futures trading engine

A trend and carry book across 38 USD futures markets, sized to a portfolio volatility target and traded through Interactive Brokers. It trades in paper mode by default. Standards and the current measured result are in [`briefs/trading-desk.md`](../briefs/trading-desk.md).

## Run it (Mac)

```bash
python3 -m venv ~/desk-venv && source ~/desk-venv/bin/activate
pip install -r desk/requirements.txt

# seed 40+ years of daily futures history (kept outside this repo)
git clone --depth 1 --filter=blob:none --sparse https://github.com/robcarver17/pysystemtrade ~/desk-data/pst
(cd ~/desk-data/pst && git sparse-checkout set data/futures/adjusted_prices_csv data/futures/multiple_prices_csv)
ln -s ~/desk-data/pst/data/futures ~/desk-data/futures

python -m desk backtest --start 2005-01-01 --out ~/desk-data/bt    # measured result
python -m pytest desk/tests -q                                      # 14 offline tests

# with IB Gateway logged into PAPER on port 7497
python -m desk update             # extend every market to today, stitching rolls
python -m desk trade              # dry run: target book and orders, nothing sent
python -m desk trade --execute    # send to the paper account
```

## How it works

| Step | File | What happens |
|---|---|---|
| Data | `data.py` | Daily settlements are stored in back-adjusted and multiple-price form. Rolls are Panama-stitched using the old contract's close on the roll day. |
| Forecasts | `signals.py` | Trend: EWMAC 8/16/32/64 and breakout 40/80/160. Carry: annualised roll yield divided by vol. Scalars are estimated online across the universe and lagged one day. |
| Combine | `portfolio.py` | Fixed rule weights: trend 60%, carry 40%. FDM and IDM are re-estimated yearly on an expanding window. Weights are equal within each asset class. |
| Size | `portfolio.py` | contracts = forecast/10 × equity × vol target × IDM × weight ÷ (annual price vol × multiplier). A ±10% buffer is applied, trading only to the buffer's edge. Gross leverage is capped. |
| Backtest | `backtest.py` | Forecast at close t, fill at close t+1, P&L from t+2. Integer contracts, compounding equity, slippage plus commission, and two trades per roll. |
| Risk | `risk.py` | Drawdown breakers ratchet down only. Pre-trade checks: price collar against live mid, size, duplicates, margin. A kill file at `~/desk-data/KILL` stops all trading. |
| Broker | `broker_ib.py` | Contract choice by hold cycle and roll offset. Each instrument is checked against IB's multiplier and price scale before trading. Limit orders start at mid and step toward the touch, then cancel. Live port access requires `DESK_ALLOW_LIVE=1`. |

Nothing private lives in this repo. Prices, state, fills and keys stay in `~/desk-data/` and the macOS keychain.

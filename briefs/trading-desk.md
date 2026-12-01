# Trading desk brief

The standard for any trading, market-data or execution work in this system.
Write for a former head of electronic trading who built order routers. He reads
fills, not prose.

## What the desk is

`desk/` is a systematic futures book: 38 USD-denominated markets across rates,
equity indices, FX, energy, metals and ags. Trend (EWMAC at four speeds,
breakouts at three) and carry forecasts are vol-scaled and combined, then sized to
a portfolio vol target with IDM and FDM. It trades integer contracts with a
position buffer, through Interactive Brokers. Paper is the default.

## Non-negotiables

1. **Out-of-sample or it didn't happen.** Forecast scalars, FDM and IDM are
   estimated on an expanding window and lagged. Rule and asset-class weights are
   fixed a priori. Any change to a weight or parameter is reported with the
   variants tried, never just the winner.
2. **Costs are first-class.**
   - Every result shows annual cost drag.
   - Slippage per contract comes from the universe file, commission per contract
     from the broker. Each roll costs two trades.
   - A change that improves gross return and worsens net is a regression.
3. **Timing is conservative.** The forecast uses the close of t, the fill is at
   the close of t+1, and P&L runs from t+2. No same-bar fills.
4. **Integer contracts at real capital.** Results are reported at the capital
   Blake will trade, with rounding. Fractional-position results are not results.
5. **Risk only shrinks automatically.**
   - Drawdown breakers ratchet down; restoring risk is a human action.
   - Pre-trade checks: price collar against live mid, order size against target,
     duplicates, margin after what-if.
   - A kill file at `~/desk-data/KILL` stops all trading.
6. **Paper before live, live by explicit switch.** The live port is refused unless
   `DESK_ALLOW_LIVE=1` is set.
7. **Data errors are the most expensive bug.** The trader refuses to run on any
   instrument more than 5 days stale. It refuses an instrument whose IB
   multiplier or price scale disagrees with the stored data. Rolls are stitched
   Panama-style, with the old contract's price on the roll day.

## How to present results

Numbers first, one table:
- CAGR, annual vol, Sharpe, max drawdown, worst year, monthly skew, cost drag,
  years positive;
- the period and the capital;
- return by asset class;
- what is NOT included: cash interest on margin, financing, taxes.

Then one paragraph on what would change the conclusion. No adjectives.

## Tells of junior work (reject on sight)

- A strategy described from papers with no run behind it.
- Parameters stated as specification without a backtest.
- "Limit at mid, step a tick" with no measurement of fill rate or shortfall.
- Results from a period with three instruments presented as a diversified book.
- In-sample fitting dressed as validation.
- Passive allocation offered in answer to "maximize growth".

## Current measured result

Run: `python -m desk backtest --start 2005-01-01`, 2026-12-01, on data through 2024-03-28.

| | 2005–2024 | 1990–2024 |
|---|---|---|
| CAGR | 12.0% | 18.4% |
| Annual vol | 21.2% | 24.6% |
| Sharpe | 0.64 | 0.81 |
| Max drawdown | −36.7% | −36.9% |
| Worst year | −19.7% | −19.7% |
| Cost drag | 1.3%/yr | 2.1%/yr |
| Years positive | 70% | 74% |

- **Basis:** $1M start, compounding, vol target 25%.
- **Excluded:** cash interest, which adds roughly the T-bill rate on unused margin.
- **Carry:** weak since 2005, with Sharpe 0.18 alone. Trend carried the book.
- **Robustness:** buffer 0.05–0.2 changes Sharpe by under 0.03. $250k capital gives Sharpe 0.59.

## Short-horizon alpha search, run 1 (2026-12-01)

Run with `python -m desk.research.shortterm`. Seven candidates were fixed in
advance. Discovery window 1990–2009, holdout 2010–2024/03, costs included.
Alpha is measured against S&P 500 futures and the trend book, with Newey-West t-stats.

| Candidate | Holdout alpha t | Verdict |
|---|---|---|
| Month-end Treasuries: long ZT/ZF/ZN/ZB/UB over the last 5 trading days | 4.24 (Sharpe 1.10, corr to trend book 0.01) | Survives. Published (Hartley & Schwarz, 2019); 2021–2023 negative after publication |
| Equity pullback above the 200-day average | 0.38 | No alpha beyond equity beta |
| Turn of month, equity indices | −0.74 | Dead, consistent with Maberly & Waggoner (2000) |
| Time-series reversal 1d and 5d | negative | Dead |
| Cross-sectional reversal 5d | unstable sign | Contaminated by asynchronous daily stamps |
| Cross-sectional momentum 20d | negative | Dead |

Daily public data cannot test anything faster than a day cleanly: the series'
timestamps are not synchronized settlements. The next search needs intraday bars
(handoff item 9).

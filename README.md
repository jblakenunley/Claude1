# Claude1

J Blake Nunley's working system. Products are judged by measured results.

| Product | What it does | Measured result |
|---|---|---|
| [`desk/`](desk/) | Systematic futures trading engine: trend and carry across 38 markets, IB paper trading | 2005–2024 backtest after costs: 12.0% CAGR, Sharpe 0.64, max drawdown −36.7% ([brief](briefs/trading-desk.md)) |
| [`morning-brief/`](morning-brief/) | Daily Aspen brief: snow, roads, news, events | Not yet scored: the ten evaluation items proposed 2026-11-30 are not built into `check_edition` |
| [`chablis/feed/`](chablis/feed/) | Public market and macro data feed | SEC source failing (HTTP 403) until `SEC_USER_AGENT` is set |

## Agents

| Agent | Role | Definition |
|---|---|---|
| Chablis | Data acquisition. First job: keep the desk's price store current. Also tool vetting and authorized recon | [`.claude/agents/chablis.md`](.claude/agents/chablis.md), [`chablis/`](chablis/) |
| Snowflake | Architecture advisor for agent and data systems | [`.claude/agents/snowflake.md`](.claude/agents/snowflake.md), [`snowflake/`](snowflake/) |
| Salesforce | Vendor-perspective advisor, run as a panel with Snowflake | [`.claude/agents/salesforce.md`](.claude/agents/salesforce.md) |

## Claude Code handoff

Steps that need the Mac, a signed-in browser, or GitHub settings or secrets are
queued in [`.claude/handoff/QUEUE.md`](.claude/handoff/QUEUE.md). In Claude Code
on the Mac, run `/handoff` to work the queue. Desk items come first.

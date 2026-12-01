# Claude Code handoff queue

Work that cloud sessions cannot do — it needs Blake's Mac, a browser signed in as him,
GitHub settings or secrets, local files, or an unrestricted network. Cloud sessions
append here; Claude Code on the Mac works it with `/handoff`.

**This repo is public.** Items describe the task, never the private detail. A secret,
a personal record or a private name goes in the private Drive folder
"Chablis Data (private)" and the item points there.

**Blake is not the operator.** Claude Code does each item itself. The only things
that come to Blake are the ones that are genuinely his: a sign-in, an approval, or
a choice only he can make. Those are gathered and asked once, together, at the
start of a `/handoff` run.

Needs: `gh` = GitHub CLI signed in as Blake · `browser` = Chrome with Claude in Chrome ·
`secret` = a key or credential · `local` = files or network on the Mac · `choice` = Blake decides

## Open

Reset 2026-12-01. The 26 items open before this date are closed as superseded: they served the
daily lessons, which are retired. They remain in git history (`git log -p -- .claude/handoff/QUEUE.md`).
Items 3 and 15 carry forward below because the desk and the feed need them.

| # | Added | From | Needs | Task | Done when |
|---|---|---|---|---|---|
| 1 | 2026-12-01 | Desk | choice | Pause the two scheduled tasks "Chablis daily lesson" and "Snowflake daily lesson" in Claude's scheduled-task settings. The lessons they run were removed from this repo on 2026-12-01; left on, each run burns 100k–300k tokens and fails on missing files. (A cloud session was not permitted to pause them.) | Both show paused |
| 2 | 2026-12-01 | Desk | local | Install IB Gateway (or TWS), log into the PAPER account, enable the API on port 7497, socket clients from 127.0.0.1 only, read-only off. `python3 -m venv ~/desk-venv && ~/desk-venv/bin/pip install pandas numpy ib_async pytest`. | `python -c "from ib_async import IB; IB().connect('127.0.0.1',7497,clientId=17)"` connects |
| 3 | 2026-12-01 | Desk | local | Seed price history outside the repo: `git clone --depth 1 --filter=blob:none --sparse https://github.com/robcarver17/pysystemtrade ~/desk-data/pst && cd ~/desk-data/pst && git sparse-checkout set data/futures/adjusted_prices_csv data/futures/multiple_prices_csv && ln -s ~/desk-data/pst/data/futures ~/desk-data/futures`. Then `python -m desk backtest --start 2005-01-01` from the repo. | Backtest prints CAGR 12.0%, Sharpe 0.64 (matches briefs/trading-desk.md) |
| 4 | 2026-12-01 | Desk | local | Bring the store current: run `python -m desk update` (IB data from 2024-03-28 forward needs IB's historical depth; where a gap is longer than IB serves, report which instruments). Fix any instrument the update REFUSES (multiplier or price-scale mismatch between IB and the store) by correcting `desk/config/universe.csv`, never by loosening the check. | Every instrument's last date is within 5 days; refusals listed and resolved |
| 5 | 2026-12-01 | Desk | local | Dry run, then paper: `python -m desk trade` (prints the book and orders, sends nothing). Then `python -m desk trade --execute` against paper. Schedule `update` then `trade --execute` with launchd at 16:30 ET on trading days. | Two consecutive paper sessions with fills recorded in `~/desk-data/state.json` |
| 6 | 2026-11-18 | Chablis | gh, choice | (was #3) Set repo variable `SEC_USER_AGENT` (`gh variable set SEC_USER_AGENT`). SEC requires a declared contact; Blake picks the address. The feed has returned HTTP 403 from SEC for 12 straight days without it. | Next feed run's SEC source returns data |
| 7 | 2026-11-20 | Chablis | local | (was #15) Move the ledger off Drive: the connector cannot write file content and the ledger outgrew its upload cap. Rebuild it locally from the `chablis-feed` branch (`feed.py load` is idempotent) at `~/desk-data/ledger.db`. | Local ledger holds every feed since 2026-11-19 |
| 9 | 2026-12-01 | Desk | local | Pull intraday history from IB for the short-horizon search: 5-minute bars, TRADES, for ZT, ZF, ZN, ZB, UB, MES, MNQ, MCL, MGC, as far back as IB serves, held contracts only. Write them to `~/desk-data/intraday/<symbol>/<contract>.parquet`. Never commit them. | Files exist for every symbol with at least 2 years each, or the IB depth limit is recorded per symbol |
| 8 | 2026-12-01 | Repo | gh | Merge or close open PR #19 and delete stale branches (`claude/*`, `chablis-keyed-*`, `*-trigger-*`). Keep `main`, `chablis-feed`, `chablis-scout`, `mb-data`. | `git ls-remote --heads` lists only those plus open PR branches |

## Done

| # | Done | By | Result |
|---|---|---|---|

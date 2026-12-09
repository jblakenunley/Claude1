Synthetic test fixtures shaped like each source's real format. The values are made up; never load them.

Exceptions, recorded excerpts of public-domain SEC files (Day 21, 2026-12-09): `sec_company_tickers.json` and
`sec_company_tickers_exchange.json` hold the first three records of each file as a fetch agent reported them from
stored copies (2026-12-08 and 2026-12-02). They are not the files: the agent read about 40,000 characters of 791,425
and 519,929. Used by `chablis/master.py selftest` to test parsing only; the master is never loaded from them.

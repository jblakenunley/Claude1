# Snowflake review queue

Where agents send anything they are not allowed to change themselves: a frozen
contract (`CONTRACTS.md`), a schema, a migration, a file format, or work that
belongs to another layer. The filing agent stops after filing.

**Snowflake** reviews each open item against `DOCTRINE.md` §8 and writes its
recommendation in the item. **The human owner** of the affected contract
decides. Nothing changes until the owner's decision is recorded.

This repo is public: describe the change, never private data. Point to the
private Drive folder "Chablis Data (private)" for anything sensitive.

Item format (C3):

```
### R<n> — <one-line title>
- Filed: YYYY-MM-DD by <agent>
- Contract / area: <C-id or file>
- Needed because: <the cleanup or feature that hit the limit>
- Proposed change: <what would change, and which consumers it touches>
- Snowflake review: <finding, evidence, risk, fix — §8>
- Decision: <owner, date, approve / reject / defer>
```

## Open

### R1 — Register the security master as a contract
- Filed: 2026-12-09 by chablis
- Contract / area: new; sits beside C2 (`chablis/ledger/schema.sql`), which is unchanged
- Needed because: Day 21 of the Chablis learning path built the identifier join the feed rests on (`chablis/master.py`, `chablis/ledger/master_schema.sql`). The feed's SEC series were named by ticker, and a ticker can change hands; they are now named by CIK (`SEC_CIK0001045810_Revenues_3M`). `master.db` resolves a ticker, FIGI, LEI, ISIN or CUSIP to that CIK for a stated date. `CONTRACTS.md` rule 1 says a pipeline that hands data to another registers its contract before its first run; no run has happened and no live data has been loaded.
- Proposed change: add a row C4 to `CONTRACTS.md`: producer `chablis/master.py` → consumers (any reader that joins feed series to an issuer), defined by `chablis/ledger/master_schema.sql`, human owner Blake. Also decide two points the agent will not: (a) the SEC series name is now `SEC_<CIK key>_<concept>`, a change to the series naming that C2's readers see (the ledger holds 0 SEC rows, so nothing needs migrating); (b) where `master.db` lives (a second file in the private Drive folder, or tables added to `schema.sql`, which would be a C2 version bump).
- Snowflake review: _open_
- Decision: _open_

## Closed

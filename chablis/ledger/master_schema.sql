-- Chablis security master. NOT part of contract C2 (ledger.db): a separate SQLite file, master.db, kept in the
-- private Google Drive folder "Chablis Data (private)". Never commit it to the public repo.
-- Proposed as a new contract in snowflake/REVIEW_QUEUE.md; until its owner decides, only chablis/master.py reads it.
-- Create: chablis/master.py opens the file with this schema (safe to re-run).
PRAGMA foreign_keys = ON;

-- One row per legal issuer, keyed by its SEC CIK ('CIK' + the 10-digit zero-padded number; the SEC says CIKs are
-- "not recycled"). A ticker is never a key: tickers change hands.
CREATE TABLE IF NOT EXISTS master_entity (
  entity_id  TEXT PRIMARY KEY,
  name       TEXT NOT NULL,            -- the name in the newest snapshot that listed it
  name_asof  TEXT NOT NULL
);

-- Which snapshots of which source were loaded: coverage, idempotency, and the row count the next load is checked against.
CREATE TABLE IF NOT EXISTS master_snapshot (
  source TEXT NOT NULL, asof TEXT NOT NULL, rows INTEGER NOT NULL, rejected INTEGER NOT NULL DEFAULT 0,
  sha256 TEXT NOT NULL, retrieved_at TEXT NOT NULL,
  PRIMARY KEY (source, asof)
);

-- An identifier pointing at an entity over a span of snapshot dates. first_seen is when the source first listed it
-- (known from, not true from): history starts at the first snapshot loaded. A mapping the source stops listing gets
-- gone_on and is kept; a ticker that comes back is a new row.
CREATE TABLE IF NOT EXISTS master_xref (
  scheme     TEXT NOT NULL CHECK (scheme IN ('TICKER','FIGI','COMPOSITE_FIGI','SHARE_CLASS_FIGI','LEI','ISIN','CUSIP')),
  value      TEXT NOT NULL,
  venue      TEXT NOT NULL DEFAULT '',  -- the exchange for a TICKER, else ''
  entity_id  TEXT NOT NULL REFERENCES master_entity(entity_id),
  first_seen TEXT NOT NULL,
  last_seen  TEXT NOT NULL,
  gone_on    TEXT,                      -- first snapshot that no longer listed it; NULL while listed
  lane       TEXT NOT NULL CHECK (lane IN ('public','private')),  -- 'public': the originator's terms, as read, permit publishing the
                                                                   -- identifier; else 'private'. The nightly branch still carries only
                                                                   -- US-government data (DOCTRINE.md section 10).
  source     TEXT NOT NULL, retrieved_at TEXT NOT NULL, evidence TEXT,
  PRIMARY KEY (scheme, value, venue, entity_id, first_seen),
  -- CUSIP Global Services' agreement bars publishing the CUSIP database "or any information contained therein or
  -- summaries or subsets thereof" outside clearing and settlement (TOOL_REGISTRY.md, Day 21): never in the public lane.
  CHECK (scheme NOT IN ('CUSIP','ISIN') OR lane = 'private')
);
CREATE INDEX IF NOT EXISTS master_xref_entity ON master_xref(entity_id);

#!/usr/bin/env python3
"""Chablis security master: the identifier join the feed rests on. Stdlib only.

An entity is a legal issuer keyed by its SEC CIK ('CIK0001045810'). A ticker, FIGI, LEI, ISIN or CUSIP is a
cross-reference to it, valid over a span of snapshot dates. A ticker is never a key: tickers change hands.
Schema: ledger/master_schema.sql (a separate file, master.db, in the private Drive folder; not contract C2).

  load-sec --in FILE --master PATH --asof YYYY-MM-DD    load a saved SEC company_tickers(.exchange).json snapshot
  resolve  --master PATH (--ticker T | --cik N) [--on YYYY-MM-DD] [--venue V]
  selftest                                              offline checks against fixtures, no network

Rules (DOCTRINE.md section 3 and 10, Day 21 note):
  - a snapshot older than the loaded one never moves history; one holding under 90% of the previous rows is a
    partial read and is refused, not read as a mass delisting;
  - a mapping a source stops listing is closed (gone_on), never deleted; a returning ticker is a new row;
  - a name that matches but no identifier agrees is held, never merged; two entities on one ticker are returned
    together as ambiguous, never resolved to one;
  - CUSIP and ISIN rows are private-lane only (CUSIP Global Services' terms, TOOL_REGISTRY.md).
"""
import argparse, collections, hashlib, json, os, re, sqlite3, sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA = os.path.join(HERE, "ledger", "master_schema.sql")
MIN_KEEP = 0.9
PRIVATE_ONLY = ("CUSIP", "ISIN")


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- check digits (pure, testable)

def _digits(s):
    """Letters to numbers, A=10 .. Z=35, as ISO 6166 and ISO 7064 expand them. s is already upper-case alphanumeric."""
    return "".join(str(int(ch, 36)) for ch in s)


def _luhn_ok(digits):
    t = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch) * (2 if i % 2 else 1)
        t += d // 10 + d % 10
    return t % 10 == 0


def isin_ok(x):
    """ISO 6166: two letters, nine alphanumerics, a check digit; Luhn over the letters expanded to numbers."""
    return bool(re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}[0-9]", x)) and _luhn_ok(_digits(x))


def _cusip_check(c8):
    t = 0
    for i, ch in enumerate(c8):
        v = {"*": 36, "@": 37, "#": 38}.get(ch) or int(ch, 36)
        v *= 2 if i % 2 else 1
        t += v // 10 + v % 10
    return str((10 - t % 10) % 10)


def cusip_ok(x):
    return bool(re.fullmatch(r"[0-9A-Z*@#]{8}[0-9]", x)) and _cusip_check(x[:8]) == x[8]


def isin_from_cusip(cusip9, country="US"):
    """Country code + the nine-character CUSIP + the ISIN check digit. The result is CUSIP-derived: private lane."""
    if not cusip_ok(cusip9):
        raise ValueError(f"{cusip9!r} fails the CUSIP check digit")
    return next(country + cusip9 + d for d in "0123456789" if isin_ok(country + cusip9 + d))


def lei_ok(x):
    """ISO 17442: 18 alphanumerics and two check digits; ISO 7064 MOD 97-10 leaves a remainder of 1."""
    return bool(re.fullmatch(r"[0-9A-Z]{18}[0-9]{2}", x)) and int(_digits(x)) % 97 == 1


def figi_ok(x):
    """12 characters: digits and consonants, the third 'G', the first two not digits and not BS, BM, GG, GB or VG, a
    check digit. The alphabet, the 'G' and the five prefixes follow python-stdnum 2.2 figi.py (the OpenFIGI pages read
    on 2026-12-09 do not state them; a sweep found the prefixes by their absence here); the weighting is its
    calc_check_digit, reimplemented."""
    if not re.fullmatch(r"[0-9BCDFGHJKLMNPQRSTVWXYZ]{12}", x) or x[0].isdigit() or x[1].isdigit() or x[2] != "G":
        return False
    if x[:2] in ("BS", "BM", "GG", "GB", "VG"):
        return False
    t = 0
    for i, ch in enumerate(x[:11]):
        v = int(ch, 36) * (2 if i % 2 else 1)
        t += v // 10 + v % 10
    return str((10 - t) % 10) == x[11]


def entity_id(cik):
    n = int(cik)
    if n <= 0:
        raise ValueError("CIK must be positive")
    return "CIK" + str(n).zfill(10)


def series_entity(series):
    """The entity a feed series belongs to: SEC_CIK0001045810_Revenues_3M -> CIK0001045810. None for any other series."""
    m = re.match(r"SEC_(CIK\d{10})_", series)
    return m.group(1) if m else None


# ---------------------------------------------------------------- SEC ticker files

def parse_sec_tickers(obj):
    """-> (shape, {(entity_id, TICKER, venue): name}, [(record, reason)]). Two shapes: company_tickers.json
    ({"0": {"cik_str", "ticker", "title"}}, no exchange) and company_tickers_exchange.json ({"data": [[cik, name,
    ticker, exchange]]}; a "fields" list, when the file has one, names the columns; the sample read had none)."""
    if isinstance(obj, dict) and isinstance(obj.get("data"), list):
        shape, fields = "company_tickers_exchange", obj.get("fields") or ["cik", "name", "ticker", "exchange"]
        rows = [dict(zip(fields, r)) if isinstance(r, (list, tuple)) else {} for r in obj["data"]]
        recs = [{"cik": r.get("cik"), "ticker": r.get("ticker"), "name": r.get("name"), "venue": r.get("exchange") or ""}
                for r in rows]
    elif isinstance(obj, dict):
        shape = "company_tickers"
        recs = [{"cik": v.get("cik_str"), "ticker": v.get("ticker"), "name": v.get("title"), "venue": ""}
                for v in obj.values() if isinstance(v, dict)]
    else:
        raise ValueError("not a SEC ticker file")
    good, bad = {}, []
    for r in recs:
        try:
            if isinstance(r["cik"], bool) or not isinstance(r["cik"], int):
                raise ValueError("cik is not an integer")
            t = str(r["ticker"]).strip().upper()
            if not t or t == "NONE" or not r["name"]:
                raise ValueError("empty ticker or name")
            good[(entity_id(r["cik"]), t, r["venue"])] = r["name"]
        except (ValueError, TypeError) as e:
            bad.append((r, str(e)))
    return shape, good, bad


# ---------------------------------------------------------------- the master

def open_master(path):
    c = sqlite3.connect(path)
    c.executescript(open(SCHEMA, encoding="utf-8").read())
    return c


def load_sec(c, obj, asof, retrieved=None):
    """One snapshot of a SEC ticker file as of `asof`. Returns what changed; raises, loading nothing, on a snapshot
    that is not newer than the last or that looks partial."""
    retrieved = retrieved or now()
    shape, good, bad = parse_sec_tickers(obj)
    source = "SEC:" + shape
    if not good:
        raise ValueError(f"{source}: no usable rows")
    prev = c.execute("SELECT asof, rows FROM master_snapshot WHERE source=? ORDER BY asof DESC LIMIT 1", (source,)).fetchone()
    if prev and asof <= prev[0]:
        raise ValueError(f"{source}: snapshot {asof} is not newer than {prev[0]}, already loaded")
    if prev and len(good) < MIN_KEEP * prev[1]:
        raise ValueError(f"{source}: {len(good)} rows against {prev[1]} on {prev[0]}: a partial read, not loaded")
    digest = hashlib.sha256(json.dumps(sorted(list(k) + [v] for k, v in good.items())).encode()).hexdigest()
    listed = {(r[0], r[1], r[2]) for r in c.execute(
        "SELECT entity_id, value, venue FROM master_xref WHERE scheme='TICKER' AND source=? AND gone_on IS NULL", (source,))}
    new = []
    for (eid, t, v), name in good.items():
        c.execute("INSERT INTO master_entity VALUES (?,?,?) ON CONFLICT(entity_id) DO UPDATE SET name=excluded.name, "
                  "name_asof=excluded.name_asof", (eid, name, asof))
        if (eid, t, v) in listed:
            c.execute("UPDATE master_xref SET last_seen=? WHERE scheme='TICKER' AND source=? AND value=? AND venue=? "
                      "AND entity_id=? AND gone_on IS NULL", (asof, source, t, v, eid))
        else:
            c.execute("INSERT INTO master_xref VALUES ('TICKER',?,?,?,?,?,NULL,'public',?,?,?)",
                      (t, v, eid, asof, asof, source, retrieved, f"{shape} {asof}"))
            new.append((eid, t, v))
    gone = sorted(k for k in listed if k not in good)
    for eid, t, v in gone:
        c.execute("UPDATE master_xref SET gone_on=? WHERE scheme='TICKER' AND source=? AND value=? AND venue=? "
                  "AND entity_id=? AND gone_on IS NULL", (asof, source, t, v, eid))
    lost = collections.defaultdict(set)
    for eid, t, v in gone:
        lost[(t, v)].add(eid)
    moved = sorted((t, v, sorted(lost[(t, v)]), eid) for eid, t, v in new if lost.get((t, v), set()) - {eid})
    holders = collections.defaultdict(set)
    for eid, t, v in good:
        holders[(t, v)].add(eid)
    ambiguous = sorted((t, v, sorted(e)) for (t, v), e in holders.items() if len(e) > 1)
    c.execute("INSERT INTO master_snapshot VALUES (?,?,?,?,?,?)", (source, asof, len(good), len(bad), digest, retrieved))
    c.commit()
    return {"source": source, "rows": len(good), "new": len(new), "closed": len(gone), "rejected": len(bad),
            "reassigned": moved, "ambiguous": ambiguous}


def add_xref(c, scheme, value, eid, lane, source, asof, retrieved=None, venue="", evidence=None):
    """A FIGI level, LEI, ISIN or CUSIP for an entity already in the master. Refuses a failed check digit and a
    CUSIP-derived identifier outside the private lane."""
    check = {"CUSIP": cusip_ok, "ISIN": isin_ok, "LEI": lei_ok, "FIGI": figi_ok, "COMPOSITE_FIGI": figi_ok,
             "SHARE_CLASS_FIGI": figi_ok}.get(scheme)
    if check is None:
        raise ValueError(f"{scheme}: add_xref takes CUSIP, ISIN, LEI or a FIGI level; tickers come from load_sec")
    if not check(value):
        raise ValueError(f"{scheme} {value!r} fails its check digit or format")
    if scheme in PRIVATE_ONLY and lane != "private":
        raise ValueError(f"{scheme} rows are private-lane only")
    c.execute("INSERT OR IGNORE INTO master_xref VALUES (?,?,?,?,?,?,NULL,?,?,?,?)",
              (scheme, value, venue, eid, asof, asof, lane, source, retrieved or now(), evidence))
    c.commit()


def resolve(c, scheme, value, on=None, venue=None):
    """The entities an identifier pointed to on a date. A date before the first snapshot is not covered, which is not
    the same as no match. More than one entity is ambiguity: all are returned, none chosen."""
    if scheme == "TICKER":
        lo, hi = c.execute("SELECT MIN(asof), MAX(asof) FROM master_snapshot").fetchone()
    else:
        lo, hi = c.execute("SELECT MIN(first_seen), MAX(last_seen) FROM master_xref WHERE scheme=?", (scheme,)).fetchone()
    on = on or hi
    out = {"scheme": scheme, "value": value, "on": on, "known_from": lo, "matches": [], "ambiguous": False, "note": None}
    if lo is None or on < lo:
        out["note"] = "before the first snapshot: not covered"
        return out
    q = ("SELECT DISTINCT entity_id FROM master_xref WHERE scheme=? AND value=? AND first_seen<=? "
         "AND (gone_on IS NULL OR ?<gone_on)")
    args = [scheme, value, on, on]
    if venue:
        q, args = q + " AND venue=?", args + [venue]
    out["matches"] = [r[0] for r in c.execute(q, args)]
    out["ambiguous"] = len(out["matches"]) > 1
    return out


def tickers_of(c, eid, on):
    return sorted({(r[0], r[1]) for r in c.execute(
        "SELECT value, venue FROM master_xref WHERE scheme='TICKER' AND entity_id=? AND first_seen<=? "
        "AND (gone_on IS NULL OR ?<gone_on)", (eid, on, on))})


# ---------------------------------------------------------------- selftest

def cmd_selftest():
    fx = lambda n: json.load(open(os.path.join(HERE, "feed", "fixtures", n), encoding="utf-8"))
    # check digits: vectors validated by python-stdnum 2.2 (its docstrings), plus a sweep against it (Day 21 log)
    assert isin_ok("US0378331005") and not isin_ok("US0378331003") and not isin_ok("us0378331005")
    assert cusip_ok("DUS0421C5") and not cusip_ok("DUS0421CN") and not cusip_ok("DUS0421C")
    assert lei_ok("213800KUD8LAJWSQ9D15") and not lei_ok("213800KUD8LXJWSQ9D15") and not lei_ok("213800KUD8LAJWSQ9D1")
    assert figi_ok("BBG000BLNQ16") and not figi_ok("BBG000BLNQ14") and not figi_ok("BBG000BLNQ1") and not figi_ok("1BG000BLNQ16")
    assert figi_ok("BBG001S5S399") and not figi_ok("VGG97DBQBFH8")  # an OpenFIGI documentation value; a reserved prefix passes the digit alone
    assert isin_from_cusip("DUS0421C5") == next(x for x in ["US" + "DUS0421C5" + d for d in "0123456789"] if isin_ok(x))
    try:
        isin_from_cusip("DUS0421CN")
        raise AssertionError("a CUSIP with a bad check digit gave an ISIN")
    except ValueError:
        pass
    assert entity_id("1045810") == "CIK0001045810" and entity_id(320193) == "CIK0000320193"
    assert series_entity("SEC_CIK0001045810_Revenues_3M") == "CIK0001045810" and series_entity("SEC_NVDA_Revenues_3M") is None
    assert series_entity("FRED_DGS10") is None
    # both SEC shapes parse, in the real file's integer CIKs
    shape, a, bad = parse_sec_tickers(fx("sec_company_tickers.json"))
    assert shape == "company_tickers" and not bad and a[("CIK0001045810", "NVDA", "")] == "NVIDIA CORP" and len(a) == 3, a
    shape, b, bad = parse_sec_tickers(fx("sec_company_tickers_exchange.json"))
    assert shape == "company_tickers_exchange" and not bad and ("CIK0001045810", "NVDA", "Nasdaq") in b and len(b) == 3, b
    _, _, bad = parse_sec_tickers({"data": [["1045810", "X", "XX", "Nasdaq"], [1, "Y"], [True, "Z", "ZZ", "NYSE"], [2, "", "Q", "NYSE"]]})
    assert len(bad) == 4, bad  # string CIK, short row, bool CIK, empty name: each rejected with a reason
    # as-of history: a ticker moves from one entity to another between snapshots, and a partial read is refused
    c = sqlite3.connect(":memory:")
    c.executescript(open(SCHEMA, encoding="utf-8").read())
    day1 = {"data": [[111, "OLD CO", "XYZ", "NYSE"], [320193, "Apple Inc.", "AAPL", "Nasdaq"], [1045810, "NVIDIA CORP", "NVDA", "Nasdaq"]]}
    day2 = {"data": [[222, "NEW CO", "XYZ", "NYSE"], [320193, "Apple Inc.", "AAPL", "Nasdaq"], [1045810, "NVIDIA CORP", "NVDA", "Nasdaq"]]}
    s1 = load_sec(c, day1, "2026-12-01")
    assert (s1["rows"], s1["new"], s1["closed"], s1["reassigned"]) == (3, 3, 0, []), s1
    for bad_load, d in (({"data": day2["data"][:1]}, "2026-12-02"), (day1, "2026-12-01")):  # 1 of 3 rows is partial; 12-01 is loaded
        try:
            load_sec(c, bad_load, d)
            raise AssertionError("load should have been refused")
        except ValueError:
            pass
    assert c.execute("SELECT COUNT(*) FROM master_snapshot").fetchone()[0] == 1
    try:
        load_sec(c, day2, "2026-11-30")
        raise AssertionError("an older snapshot was loaded")
    except ValueError:
        pass
    s2 = load_sec(c, day2, "2026-12-02")
    assert (s2["new"], s2["closed"], s2["reassigned"]) == (1, 1, [("XYZ", "NYSE", ["CIK0000000111"], "CIK0000000222")]), s2
    assert load_sec(c, day2, "2026-12-03")["new"] == 0  # unchanged: nothing new, last_seen moves
    assert resolve(c, "TICKER", "XYZ", "2026-12-01")["matches"] == ["CIK0000000111"]
    assert resolve(c, "TICKER", "XYZ", "2026-12-02")["matches"] == ["CIK0000000222"]
    assert resolve(c, "TICKER", "XYZ")["matches"] == ["CIK0000000222"]  # default: newest snapshot
    r = resolve(c, "TICKER", "XYZ", "2026-11-01")
    assert r["matches"] == [] and "not covered" in r["note"], r  # before history: not covered, not "no match"
    assert tickers_of(c, "CIK0000000111", "2026-12-02") == [] and tickers_of(c, "CIK0000000111", "2026-12-01") == [("XYZ", "NYSE")]
    assert c.execute("SELECT COUNT(*) FROM master_xref WHERE value='XYZ'").fetchone()[0] == 2  # history kept, not overwritten
    # two entities on one ticker are returned together
    s3 = load_sec(c, {"data": day2["data"] + [[333, "THIRD CO", "XYZ", "NYSE"]]}, "2026-12-04")
    assert s3["ambiguous"] == [("XYZ", "NYSE", ["CIK0000000222", "CIK0000000333"])], s3
    r = resolve(c, "TICKER", "XYZ", "2026-12-04")
    assert r["ambiguous"] and len(r["matches"]) == 2, r
    # other identifiers: check digit enforced, CUSIP and ISIN never public, entity must exist
    add_xref(c, "LEI", "213800KUD8LAJWSQ9D15", "CIK0000000222", "public", "test", "2026-12-04")
    add_xref(c, "CUSIP", "DUS0421C5", "CIK0000000222", "private", "test", "2026-12-04")
    for args in (("LEI", "213800KUD8LXJWSQ9D15", "CIK0000000222", "public"), ("CUSIP", "DUS0421C5", "CIK0000000222", "public"),
                 ("ISIN", isin_from_cusip("DUS0421C5"), "CIK0000000222", "public"), ("FIGI", "BBG000BLNQ14", "CIK0000000222", "public")):
        try:
            add_xref(c, *args, "test", "2026-12-04")
            raise AssertionError(f"add_xref accepted {args}")
        except ValueError:
            pass
    try:  # the table's own CHECK holds even if the Python guard is bypassed
        c.execute("INSERT INTO master_xref VALUES ('CUSIP','DUS0421C5','','CIK0000000222','d','d',NULL,'public','t','d','d')")
        raise AssertionError("the schema accepted a public CUSIP")
    except sqlite3.IntegrityError:
        pass
    try:
        add_xref(c, "LEI", "213800KUD8LAJWSQ9D15", "CIK0000999999", "public", "test", "2026-12-04")
        raise AssertionError("an xref for an unknown entity was accepted")
    except sqlite3.IntegrityError:
        pass
    print("master selftest ok")


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("load-sec")
    p.add_argument("--in", dest="infile", required=True)
    p.add_argument("--master", required=True)
    p.add_argument("--asof", required=True)
    p = sub.add_parser("resolve")
    p.add_argument("--master", required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--ticker")
    g.add_argument("--cik")
    p.add_argument("--on")
    p.add_argument("--venue")
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.cmd == "selftest":
        return cmd_selftest()
    c = open_master(a.master)
    if a.cmd == "load-sec":
        print(json.dumps(load_sec(c, json.load(open(a.infile, encoding="utf-8")), a.asof), indent=1))
    elif a.ticker:
        print(json.dumps(resolve(c, "TICKER", a.ticker.upper(), a.on, a.venue), indent=1))
    else:
        eid = entity_id(a.cik)
        on = a.on or c.execute("SELECT MAX(asof) FROM master_snapshot").fetchone()[0]
        print(json.dumps({"entity_id": eid, "on": on, "tickers": tickers_of(c, eid, on)}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])

#!/usr/bin/env python3
"""Replay a weekly, grouped, cooldown-filtered pin-update route over git tag history.

What it models (DOCTRINE.md section 6, A3): each Monday the route looks at every Action,
takes the highest full-version tag (vX.Y.Z) whose date is at least COOLDOWN days old and
newer than the current pin, and opens one grouped pull request holding every Action that
moved. Every pull request is assumed merged the same day. Tag date is
`git for-each-ref %(creatordate)`, the date Dependabot reads for a version tag
(common/lib/dependabot/git_metadata_fetcher.rb); a lightweight tag carries its commit's date.

Usage: pinsim.py --start 2025-12-31 --end 2026-12-31 --cooldown 0,3,7,14 \
           checkout=PATH/checkout.git[@v4.4.0] setup-python=PATH/setup-python.git

A bare clone made with `git clone --bare --filter=tree:0 URL DIR` is enough (commits and tags
only). Without @TAG the pin starts at the newest tag dated on or before --start.
"""
import argparse
import re
import statistics
import subprocess
from datetime import datetime, timedelta, timezone

FULL = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")


def tags(repo):
    out = subprocess.run(
        ["git", "-C", repo, "for-each-ref", "--format=%(refname:short) %(creatordate:unix)", "refs/tags"],
        check=True, capture_output=True, text=True).stdout
    rows = []
    for line in out.splitlines():
        name, ts = line.split()
        m = FULL.match(name)
        if m:
            rows.append((tuple(map(int, m.groups())), name, datetime.fromtimestamp(int(ts), timezone.utc)))
    return sorted(rows)


def mondays(start, end):
    d = start + timedelta(days=(7 - start.weekday()) % 7)
    while d <= end:
        yield d
        d += timedelta(days=7)


def replay(repos, start, end, cooldown):
    pins = {}
    for name, (rows, pin) in repos.items():
        if pin:
            pins[name] = next(r[0] for r in rows if r[1] == pin)
        else:
            old = [r for r in rows if r[2] <= start]
            pins[name] = max(old)[0] if old else (0, 0, 0)
    prs, updates, lags = [], 0, []
    for monday in mondays(start, end):
        moved = []
        for name, (rows, _) in repos.items():
            ok = [r for r in rows if r[0] > pins[name] and r[2] <= monday - timedelta(days=cooldown)]
            if ok:
                best = max(ok)
                pins[name] = best[0]
                moved.append(name)
                lags.append((monday - best[2]).days)
        if moved:
            prs.append((monday.date().isoformat(), moved))
            updates += len(moved)
    return prs, updates, lags


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--cooldown", default="0,3,7,14")
    ap.add_argument("repos", nargs="+", help="NAME=BARE_REPO[@PINNED_TAG]")
    a = ap.parse_args()
    start = datetime.fromisoformat(a.start).replace(tzinfo=timezone.utc, hour=5)
    end = datetime.fromisoformat(a.end).replace(tzinfo=timezone.utc, hour=5)
    repos = {}
    for spec in a.repos:
        name, _, rest = spec.partition("=")
        path, _, pin = rest.partition("@")
        repos[name] = (tags(path), pin or None)
    print("cooldown_days  prs  dependency_updates  lag_median_d  lag_max_d")
    for c in map(int, a.cooldown.split(",")):
        prs, updates, lags = replay(repos, start, end, c)
        med = statistics.median(lags) if lags else "-"
        print(f"{c:>13}  {len(prs):>3}  {updates:>18}  {med:>12}  {max(lags) if lags else '-':>9}")
        if c == int(a.cooldown.split(",")[0]) or c == 7:
            print("   weeks:", ", ".join(f"{d}:{'+'.join(m)}" for d, m in prs))


if __name__ == "__main__":
    main()

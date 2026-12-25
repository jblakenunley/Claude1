#!/usr/bin/env python3
"""Chablis registry hygiene (DOCTRINE.md section 6, v1.18; Security band v2.7). Stdlib plus git, no network.

  hygiene.py --scout DIR [--asof YYYY-MM-DD]

DIR holds the chablis-scout branch's YYYY-MM-DD.json files
(git archive origin/chablis-scout scout | tar -x -C <tmp>). Run from the repo root.
Reports rows past review, Security cells that disagree with the median S6 of the records within 14 days of the newest (v2.7),
and third-party imports or Actions with no registry row. Exit 1 if anything is reported.
Signal-class facts (prices, plan limits) sit in prose and are not checked here.
"""
import argparse, ast, glob, json, re, statistics, subprocess, sys
from datetime import date
from pathlib import Path

# Security bands v1.1: the six weighted checks, -1 dropped, record at most 90 days old.
# v2.5: S6 is applied only when 35 of the 45 weight was evaluable; below that the cell is "thin record".
# v2.7: the band is that of the median S6 over the applicable records within WINDOW days of the newest record.
WINDOW = 14
MIN_WEIGHT = 35
WEIGHT = {"Dangerous-Workflow": 10, "Token-Permissions": 7.5, "Pinned-Dependencies": 5,
          "Binary-Artifacts": 7.5, "Code-Review": 7.5, "Branch-Protection": 7.5}


def rows(text):
    """Every table row as {column: cell}, with its line number."""
    head = None
    for n, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if head is None:
            head = cells
        elif set("".join(cells)) - set("-: "):
            yield n, head[0], dict(zip(head, cells))


def records(scout_dir):
    """repo -> (newest record timestamp, its checks, {record timestamp: checks} for every record seen)."""
    best = {}
    for f in sorted(glob.glob(scout_dir + "/**/????-??-??.json", recursive=True)):
        for r in json.loads(Path(f).read_text())["repos"]:
            sc = r.get("scorecard") or {}
            day = str(sc.get("date"))  # full timestamp: a repo can have two runs on one day (renovate, 2026-12-14)
            if sc.get("checks"):
                cur = best.setdefault(r["repo"], [day, sc["checks"], {}])
                cur[2][day] = sc["checks"]
                if day >= cur[0]:
                    cur[0], cur[1] = day, sc["checks"]
    return {k: tuple(v) for k, v in best.items()}


def s6(checks):
    """(S6, evaluable weight); S6 is None below MIN_WEIGHT."""
    used = {k: w for k, w in WEIGHT.items() if checks.get(k, -1) >= 0}
    weight = sum(used.values())
    if weight < MIN_WEIGHT:
        return None, weight
    return sum(w * checks[k] for k, w in used.items()) / weight, weight


def band(day, seen):
    """(band, weight of the newest record, n records read): median S6 of the applicable records in the window."""
    newest = date.fromisoformat(day[:10])
    vals = [v for d, ch in seen.items() if (newest - date.fromisoformat(d[:10])).days <= WINDOW
            for v, _ in [s6(ch)] if v is not None]
    if not vals:
        return None, s6(seen[day])[1], 0
    m = statistics.median(vals)
    return (3 if m >= 7.5 else 2 if m >= 5 else 1 if m >= 2.5 else 0), s6(seen[day])[1], len(vals)


def third_party_imports():
    files = subprocess.check_output(["git", "ls-files", "*.py"], text=True).split()
    local = {Path(f).stem for f in files}
    found = set()
    for f in files:
        for node in ast.walk(ast.parse(Path(f).read_text())):
            if isinstance(node, ast.Import):
                found |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                found.add(node.module.split(".")[0])
    return found - sys.stdlib_module_names - local


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scout", required=True)
    ap.add_argument("--asof", type=date.fromisoformat, default=date.today())
    a = ap.parse_args()
    table = list(rows(Path("chablis/TOOL_REGISTRY.md").read_text()))
    recs, out, names = records(a.scout), [], []
    if not recs:
        sys.exit("no Scorecard records under " + a.scout)
    for n, first, row in table:
        if first not in ("Tool", "Action"):
            continue
        name = row[first]
        names.append(name.lower())
        due = row.get("Review by", "")
        if re.fullmatch(r"\d{4}-\d\d-\d\d", due) and date.fromisoformat(due) < a.asof:
            out.append(f"line {n} {name}: review date {due} passed")
        if any(row.get(k) for k in ("Adoption", "Upkeep", "Security", "Fit")) and not due:
            out.append(f"line {n} {name}: scored with no review date")
        repo = name.split()[0]
        if "Security" not in row or repo not in recs:
            continue
        day, checks, seen = recs[repo]
        want, used, nrec = band(day, seen)
        if (a.asof - date.fromisoformat(day[:10])).days > 90:
            want = None
        have = int(row["Security"]) if row["Security"].isdigit() else None
        if want != have:
            out.append(f"line {n} {repo}: Security {have} in registry, {want} from {nrec} record(s) to {day[:10]} (newest evaluable weight {used:g} of 45)")
    uses = set()
    for f in glob.glob(".github/workflows/*.y*ml"):
        uses |= set(re.findall(r"^\s*-?\s*uses:\s*([\w.-]+/[\w.-]+)", Path(f).read_text(), re.M))
    for dep in sorted(third_party_imports() | uses):
        if not any(dep.lower() in name for name in names):
            out.append(f"{dep}: used by this repo, no registry row")
    print("\n".join(out) or "hygiene: nothing to report")
    sys.exit(1 if out else 0)


if __name__ == "__main__":
    main()

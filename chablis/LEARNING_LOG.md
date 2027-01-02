# Chablis learning log

One entry per lesson, newest at the bottom. Under 300 words. Findings only.

Template:

```
## Day N — <topic> (YYYY-MM-DD, cycle C)
**Exercise:** what was run, against what.
**Findings:** scoped statements with their source.
**Registry:** tools scored or re-scored this lesson.
**Doctrine change:** none | what changed in §6 and why.
**Cost:** tokens if reported; Actions minutes if measured.
```

---

## Day 1 — Pinning (2026-11-19, cycle 1)
**Exercise:** `scout.py pins .github/workflows`, widened to every workflow the Actions API lists, each pin checked upstream via `git ls-remote`. Scout branch empty (0 runs), so signals were gathered directly; the Scorecard API fetch was refused twice (permission timeout), so Security is unscored.
**Findings:**
- `main`: 9 `uses:` lines, all first-party; 6 SHA-pinned (feed, scout), 3 tag-pinned (`morning-brief-data.yml`: checkout@v4 ×2, setup-python@v5).
- Audit gap: Actions lists 5 workflows, `main` holds 3. `chablis-keyed` (passes secrets to a step, `contents: write`) and `chablis-probe` exist only on a side branch or old commits and pin 4 more uses by tag, invisible to the audit: 13 uses, 7 by tag. Branch `chablis-keyed-trigger-001` is still there: its run failed; the two successful runs deleted theirs.
- Registry pins confirmed: checkout `11d5960` = v4.4.0, setup-python `a26af69` = v5.6.0 (`git ls-remote`). Floating `v4`/`v5` resolve to those commits today; newer majors exist.
- A moved tag runs before the secret-bearing step, beside the write token checkout persists (the workflow's own `git push` relies on it). In CVE-2025-30066 tags were retroactively repointed at one commit and the payload printed runner-memory secrets to logs ([advisory mirror](https://cve.circl.lu/vuln/ghsa-mrrh-fwg8-r2c3); [Wiz](https://threats.wiz.io/all-incidents/tj-actionschanged-files-supply-chain-attack)). Neither source reports a first-party tag compromise.
- GitHub can enforce SHA pins; unpinned `uses:` fail ([changelog 2025-08-15](https://github.blog/changelog/2025-08-15-github-actions-policy-now-supports-blocking-and-sha-pinning-actions/)).
- Schedule lag: all 12 scheduled runs among the latest 30 `morning-brief-data` runs fired 5.4–10.0 h after cron. The scout (09:17Z) and feed (10:41Z) crons cannot precede an 11:53Z lesson.
**Feed load:** none. `chablis-feed` holds no output (0 runs); 0 rows; Drive ledger reachable, unchanged.
**Registry:** pins and evidence updated, 2 side-branch rows added, `chablis-feed.yml` added to Where; no scores (bands undefined until Day 3).
**Doctrine change:** §6 and §10 dated notes.
**Cost:** tokens not reported.

## Day 2 — Adoption vs attention (2026-11-20, cycle 1)
**Exercise:** dependents against stars for scrapy, duckdb, OpenBB, yfinance, fredapi. Scout 2026-11-19 gave the attention side; GitHub search re-read stars 2026-11-20.
**Findings:**
- Dependents not obtained, so no gap is named. WebFetch refused all 15 attempts (10 `api.deps.dev`, 5 `github.com/*/network/dependents`): PROVENANCE_REQUIRED, permission request unanswered, as with Day 1's Scorecard fetch. No curl or Python fallback once WebFetch refused. Scoped to this run's WebFetch, not to deps.dev.
- `scout.py` carries no adoption signal (0 hits for deps.dev or dependents): stars, forks, issues, commits, contributors, Scorecard only.
- Attention, stars / forks / contributors / commits in 90 d (scout): scrapy 65,499 / 12,162 / 763 / 381; duckdb 43,190 / 4,224 / 1,005 / 11,889; OpenBB 75,567 / 7,905 / 280 / 26; yfinance 25,965 / 3,502 / 202 / 87; fredapi 1,675 / 242 / 10 / 0. Search re-read: stars within 0.05% of scout.
- Identity: `repo:OpenBB-finance/OpenBB` returns 422; the 75.6k-star repo (created 2020-12-20, not a fork, homepage openbb.co) is listed under owner `openbq-org`. Move unconfirmed (queue #16). Its GitHub licence is NOASSERTION, so AGPL-3.0 is still unconfirmed.
- Scout Scorecard: 16 of 28 present; 404 for 10 (incl. duckdb, fredapi, OpenBB), 406 for 2. Cause undetermined.
**Feed load:** 11,866 rows from feed 2026-11-19 (UST 294, FRED 3,987, CFTC 7,585, SEC 0). SEC-EDGAR failed: NVDA submissions and facts HTTP 403 on the workflow's fallback User-Agent (repo variable `SEC_USER_AGENT` unset, queue #3; cause not confirmed). Drive `update_file` cannot write content: ledger saved as a new dated file in the private folder, canonical unchanged (queue #15).
**Registry:** no scores; evidence added for the five and OpenBB.
**Doctrine change:** §6 dated note: Adoption stays blank without dependents; resolve canonical repo name first.
**Cost:** tokens not reported; fetch subagents 20.5k.

## Day 3 — Upkeep (2026-11-21, cycle 1)
**Exercise:** Defined the Upkeep bands and ran them on scrapy, duckdb, OpenBB, yfinance, fredapi, plus checkout and setup-python, from treeless git clones (`chablis/upkeep.py`). Scout 2026-11-20 was current (11 of 28 repos with errors). Git was the route: the GitHub API is denied here for out-of-scope repos.
**Findings:**
- Scores as of 2026-11-21: duckdb 3, setup-python 3, scrapy 2, yfinance 2, OpenBB 2, checkout 1, fredapi 0.
- 90-day commits from git match the scout for 7 of 7 (scrapy also `search/commits`, 381). The scout counts bots: 14 of setup-python's 17.
- Bus factor: scrapy's top author made 52% of the year's human commits, the top two 85%; yfinance's top author 54%; duckdb needs 9 people for half. fredapi: 2 commits in 365 d, last release 2024-05-05.
- checkout: last human commit 2026-07-20, but v2.8.0, v3.7.0, v4.4.0, v6.1.0 were tagged 2026-07-16 and v7.0.1 on 07-17. Scout `pushed_at` 2026-10-17 is dependabot branches. Day 1 named v6.1.0 and v6.3.0 as the newer majors; checkout v7.0.1 and setup-python v7.1.0 are newer (`git ls-remote`).
- OpenBB: openbb.co names openbq-org its steward (edit 2026-10-01); both owner names serve HEAD f0f1852b. `LICENSE` is Apache-2.0 on `main` and `develop`, not AGPL. A WebFetch of the raw README said AGPLv3, contradicting git; not used.
- WebFetch worked on 4 of 4 URLs a WebSearch had just returned. Day 1–2 refusals were on URLs from no search; cause untested.
**Feed load:** 9,986 rows read, 24 new (Treasury +14, FRED +10), ledger 11,890. SEC-EDGAR failed: NVDA HTTP 403, as 2026-11-19. `update_file` cannot write content, so saved as `ledger-2026-11-21.db` (queue #15).
**Registry:** Upkeep scored for 7 tools; Day 1 majors corrected; OpenBB licence and owner updated.
**Doctrine change:** §6 Upkeep bands v1; §10 ledger-continuity note.
**Cost:** tokens not reported; fetch subagent 36.4k.

## Day 4 — Issue health (2026-11-22, cycle 1)
**Exercise:** Open/closed counts and a creation cohort for seven tools (scrapy, duckdb, OpenBB, yfinance, fredapi, checkout, setup-python) from GitHub issue search, `chablis/issues.py`. Scout 2026-11-21 was current (now with `upkeep`, `dependents`).
**Findings:**
- The scout's `open_issues` includes PRs ([GitHub docs](https://docs.github.com/en/rest/issues/issues)): scrapy 171 = 98 issues + 73 PRs. 5 of 7 reconcile exactly; duckdb (+7) and yfinance (+1) differ by a snapshot gap.
- Open share of all issues filed: checkout 48.6% and fredapi 58%, against 2.3–8.5% for the other five.
- Time to close among recent closures is sweep-driven: scrapy median 1,985 d (81 of its latest 100 filed before 2026), yfinance 524 d (32 of 55). Not response.
- Cohort (created 2026-05-26..08-24), n / no comment / closed ≤30 d: duckdb 500 of 535 / 47% / 60%; scrapy 36 / 28% / 53%; checkout 28 / 61% / 61%; yfinance 25 / 8% / 68%; OpenBB 21 / 33% / 38%; setup-python 8 / 0% / 50%; fredapi 0. Checkout (Upkeep 1) matches duckdb (3) on speed: not Upkeep restated.
- Median first response not obtained: search has no comment timestamps; CHAOSS excludes bot replies ([source](https://chaoss.community/kb/metric-time-to-first-response/)), `comments:0` does not.
- Scorecard Maintained already counts issue activity (ossf/scorecard, 2026-11-21: "17 issue activity" in 90 days).
**Feed load:** 11,874 rows read from feed 2026-11-21, 1,913 new (CFTC 1,890, Treasury 14, FRED 9), ledger 13,803. SEC-EDGAR failed: NVDA HTTP 403. CFTC's 5,705 rows on 11-20 was the lookback passing one report week, not loss. **Not saved:** the 3.5 MB ledger exceeds the connector's per-call cap (~3.1 MB); `ledger-2026-11-21.db` stays newest (queue #15).
**Registry:** issue evidence on 7 rows; no scores.
**Doctrine change:** §6 note: issue health is evidence only, no scored line.
**Cost:** tokens not reported; fetch subagent 38.0k.

## Day 5 — OpenSSF Scorecard (2026-11-23, cycle 1)
**Exercise:** Read the 19 documented checks, tested the score formula on the scout's per-check data (2026-11-22, `main`'s `scout.py`: 17 of 28 repos with a record), and marked which checks Chablis weights. Risk levels came from the [pkg.go.dev table](https://beta.pkg.go.dev/github.com/ossf/scorecard/v5), read verbatim; two API records read directly.
**Findings:**
- Risk-weighted mean (10 / 7.5 / 5 / 2.5), -1 dropped, reproduces 19 of 19 reported scores within 0.05, deps.dev-sourced records included. The pages do not state the -1 rule; the data does.
- The 16 weekly-scan API records carry 14 checks, without Vulnerabilities, Dependency-Update-Tool, CI-Tests or Contributors; [cve-bin-tool](https://api.securityscorecards.dev/projects/github.com/intel/cve-bin-tool) and [secure-repo](https://api.securityscorecards.dev/projects/github.com/step-security/secure-repo) carry 18. The README (model-extracted summary) says three are omitted. For those 16 repos Scorecard holds no vulnerability evidence (queue #23).
- Six weighted checks rank the 16 at Spearman 0.76 against the overall: trufflehog 1st→6th, airbyte 10th→16th. CII-Best-Practices is 0 on 16 of 16; Signed-Releases -1 on 12; Dangerous-Workflow 0 on great_expectations and airbyte.
- Nine of 28 repos had no API record on four days. The 11-21 scout's 19 came from PR #19's code (unmerged); fredapi and recordlinkage's deps.dev records were 89 d old, the API's 6–27 d.
- Fetch: 6 of 6 URLs a search returned verbatim loaded; 5 others were refused (queue #17).
**Feed load:** feeds 11-21 and 11-22 into the 11-21 ledger: 1,913 new rows (CFTC 1,890, Treasury 14, FRED 9); 11-22 added 0; ledger 13,803. SEC-EDGAR failed: NVDA HTTP 403. Saved gzipped (329 KB; the 3.5 MB .db exceeds the upload cap) as `ledger-2026-11-23.db.gz`.
**Registry:** Scorecard evidence on 7 rows; no scores.
**Doctrine change:** §6 Scorecard checks v1; §10 gzipped-ledger note.
**Cost:** tokens not reported; fetch subagents 105.8k.

## Day 6 — License fit (2026-11-24, cycle 1)
**Exercise:** Read the LICENSE file at HEAD of all 28 watchlist repos (treeless clones), compared each with the SPDX texts in github/choosealicense.com (`b851d0a`), read nested license files where a repo has several, and checked clause wording against the texts and vendor FAQs. Scout 2026-11-23 was current.
**Findings:**
- The exercise calls this repo's LICENSE proprietary; the file is Apache-2.0 (initial commit `0cc6d85`, 2026-08-12; same text as `licenses/LICENSE-APACHE-2.0`). Blake's shipped products are proprietary, so the stops are written by posture: use, vendor, ship, host.
- 28 of 28 resolve from the file: MIT 13, Apache-2.0 11, BSD-3-Clause 2, AGPL-3.0 1 (trufflehog), ELv2 1 (airbyte). GitHub's field said NOASSERTION for airbyte, amass and OpenBB; amass and OpenBB are Apache-2.0 under a prepended notice.
- A root file is not the tree: duckdb has 36 nested files (mbedtls Apache-2.0 OR GPL-2.0-or-later; the TPC EULA); dlt's docs carry the dltHub License; Airbyte's README says all but airbyte-protocol (MIT) is ELv2.
- No tool stops at use. Trufflehog stops at vendor and ship (and host if modified, AGPL §13); airbyte at ship and host where its UI or API is exposed.
- Not used: GPL FAQ entries #UnreleasedMods and the AGPL one were read only as a summary, not verbatim.
- Fetch: 7 of 7 URLs a search returned loaded.
**Feed load:** 11,850 rows read (feed 2026-11-23), 24 new (Treasury 14, FRED 10), ledger 13,827; saved `ledger-2026-11-24.db.gz` (329,483 B). SEC-EDGAR failed: NVDA submissions and facts HTTP 403 (queue #3).
**Registry:** license evidence for 28 repos; no scores (Fit bands wait for Day 7).
**Doctrine change:** §6 Day 6 note, hard stops by posture.
**Cost:** tokens not reported; fetch subagents 84.4k.

## Day 7 — Rubric v1 review (2026-11-25, cycle 1)
**Exercise:** Scored the first ten watchlist tools on all four dimensions: Upkeep re-run from git (as of 2026-11-25), Scorecard from scout 2026-11-24 (current; 13 of 28 repos with errors), dependents from scout 2026-11-21 (the newest carrying them), runtime dependencies from each pyproject.
**Findings:**
- Adoption, Security and Fit had no bands; v1.1 sets them (`DOCTRINE.md` §6). Four scores exist for 3 of 10 (scrapy, sqlite-utils, great_expectations); none enters, since advisories are unsourced.
- Adoption is blank for 3: deps.dev dependents cover npm, Cargo, Maven and PyPI only ([docs](https://docs.deps.dev/api/v3alpha/index.html)), so Actions and airbyte have none. Code search counts workflow files (checkout 9,764,864; setup-python 1,507,328), a different measure.
- Day 2's gap: sqlite-utils is 7th of 7 by stars (2,228) and 2nd by dependents (760); scrapy is 1st (65,562) and 3rd (552). Spearman 0.29, n=7.
- Security is blank for 4 (crawlee, dlt, meltano, duckdb: 404 on 6 of 6 days). great_expectations' record stopped being served after 11-22. Six-check scores run 3.83 to 7.72; Token-Permissions is 0 on 5 of 6.
- Upkeep failed on airbyte: R0 (no tag since 2025-10-15) beside 656 human commits in 90 d, so L3 with R0 is now unscored. Four of ten sit within 7 points of the 50% bus line; kept.
- duckdb's PyPI package is built from duckdb/duckdb-python.
- Main's scout lost `dependents` and `upkeep` after 11-21 (PR #19 open).
- Fetch: 3 of 3 search-returned URLs loaded.
**Feed load:** feed 2026-11-24: 11,866 rows read, 17 new (Treasury 14, FRED 3), ledger 13,844; SEC-EDGAR failed (NVDA HTTP 403, queue #3). Saved as `ledger-2026-11-25.db.gz`.
**Registry:** ten tools scored; table added.
**Doctrine change:** §6 rubric v1.1; `upkeep.py` emits null for L3 with R0.
**Cost:** tokens not reported; fetch subagents 87.0k.

## Day 8 — Permissions (2026-11-26, cycle 1)
**Exercise:** Audited `permissions:` in all 5 registered workflows (11 file versions, 23 of 27 branches), read effective scope from the three 2026-11-25 job logs, and traced each write to a command. Scout 2026-11-25 was current (14 of 28 repos with errors).
**Findings:**
- All 11 versions grant only `contents: write`, workflow-wide; none has a job block; each is one job. None triggers on pull request, issue or comment events.
- Feed, scout and morning-brief ran with `Contents: write`, `Metadata: read`.
- Only pushes need the write: feed to `chablis-feed`; scout to `chablis-scout`; morning-brief to `mb-data` plus trigger-branch delete; side-branch keyed and probe to `chablis-data` plus delete. setup-python, fetch and probe steps need no write. Read from commands, not run with less.
- Moving the block to the job changes nothing here; narrowing needs separate read and write jobs.
- setup-python received the token though no workflow passes it ([docs](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token)). checkout stores it in git config unless told not to.
- action.yml documents no permissions key ([reference](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax.md)): an Action gets what its job grants.
- Both pinned Actions target Node 20, [removed 2026-09-23](https://github.blog/changelog/2026-09-23-node-20-is-no-longer-available-in-github-actions/), and run on Node 24.
- Fetch: 8 of 8 search-returned URLs loaded. Exposure detail is in the private recon folder.
**Feed load:** feed 2026-11-25: 11,877 rows read, 12 new (FRED), ledger 13,856; SEC-EDGAR failed (NVDA HTTP 403, queue #3). Saved `ledger-2026-11-26.db.gz`, hash verified.
**Registry:** checkout, setup-python: job hard stop and runtime evidence; scores unchanged.
**Doctrine change:** §6 rubric v1.2: job test added to the write hard stop.
**Cost:** tokens not reported; fetch subagents 126.0k.

## Day 9 — Third-party Actions (2026-11-27, cycle 1)
**Exercise:** Classified and re-read every Action in 11 workflow file versions on 27 branches; repository search showed one repo. Scout 2026-11-26 was current.
**Findings:**
- 13 `uses:` lines, two Actions, both GitHub-created; no third-party. checkout 4 SHA / 4 tag, setup-python 2 / 3.
- Verified creator means [partner identity](https://docs.github.com/en/enterprise-cloud@latest/actions/creating-actions/publishing-actions-in-github-marketplace?learn=create_actions&learnProduct=actions); the same page says listed Actions aren't reviewed. setup-python's [listing](https://github.com/marketplace/actions/setup-python) carries the badge.
- checkout's major tags move: `@v4` users [received a breaking backport](https://github.blog/changelog/2026-06-18-safer-pull_request_target-defaults-for-github-actions-checkout/) on 2026-07-20; SHA pins did not. Our v4.4.0 pin includes it (job log 2026-11-26).
- SHA pins get [no Dependabot alerts](https://docs.github.com/en/enterprise-server@3.11/actions/security-guides/using-githubs-security-features-to-secure-your-use-of-github-actions) (discontinued GHES page).
- [Lockfiles went GA 2026-10-28](https://github.blog/changelog/2026-10-28-github-actions-workflow-lockfiles-are-generally-available/): tags stay, locked commits run. The [concept page](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) calls SHA pinning unnecessary but still says preview. Mismatch behaviour unread.
- [Advisory database](https://github.com/github/advisory-database) search surfaced none naming either Action; four control Actions surfaced. Security pages rate-limited.
- Both default branches declare node24 (queue #25b).
**Feed load:** feed 2026-11-26: 11,875 rows, 22 new (Treasury 14, FRED 8), ledger 13,878; SEC-EDGAR failed (NVDA HTTP 403, queue #3). Saved `ledger-2026-11-27.db.gz`, hash verified.
**Registry:** both re-read, scores unchanged; tier table added.
**Doctrine change:** §6 v1.3: tier waives nothing; pin rule covers first-party; advisory route.
**Cost:** tokens not reported; fetch subagents 255.1k.

## Day 10 — Secrets in workflows (2026-11-28, cycle 1)
**Exercise:** Traced `CDOT_API_KEY` through `morning-brief-data.yml` and `fetch.py`, tested its guards offline with fake values, read the 2026-11-27 job log, scanned history. Scout 2026-11-27 was current (10 of 28 repos with errors).
**Findings:**
- Layers present: key passed by `env:` to one step, URL masked in the fetch log, a validator check, an exact-value search before commit. The job log shows `***`.
- Pattern: reach, placement, redaction in code, a gate that fails closed and is shown to fire (`DOCTRINE.md` §6).
- Write access [reads all repository secrets](https://docs.github.com/en/actions/reference/security/secure-use.md); a run uses the workflow file [from the event's commit](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflows).
- Public repositories can [limit environment secrets by branch](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments).
- [Log secret scanning](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/) is a preview announced for enterprises; free personal repositories are not mentioned.
- [Default `pull_request_target` block](https://docs.github.com/en/actions/concepts/about-actions-policies) enforces 2026-12-02; no workflow version on any branch uses that trigger.
- Census [puts its key in the URL](https://www.census.gov/data/developers/guidance/api-user-guide.API_Key.html); the feed records URLs publicly.
- Gaps and scan results are in the private recon folder.
- Fetch: two docs pages refused (permission timeout).
**Feed load:** feed 2026-11-27: 9,928 rows read, 2 new (FRED), ledger 13,880; SEC-EDGAR failed (NVDA HTTP 403, queue #3). Saved `ledger-2026-11-28.db.gz`, hash verified.
**Registry:** no scores.
**Doctrine change:** §6 v1.4 secrets rules; §10 keyed-source rule. Queue #26 added, #18 amended.
**Cost:** tokens not reported; fetch subagents 136.7k.

## Day 11 — Keeping pins current (2026-11-29, cycle 1)
**Exercise:** Dependabot against Renovate for our SHA pins, from docs, GitHub docs source and advisories; config check on 27 branches. Scout 2026-11-28 was current (11 of 28 repos with errors), without either tool.
**Findings:**
- No Dependabot or Renovate config surfaced on any branch.
- Recommend Dependabot version updates (queue #27): no fee surfaced, [no included minutes used](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-on-actions), no new third-party grant. Estimate: at most about 10 grouped PRs a year (Day 7 release days).
- It [updates SHA version comments](https://github.blog/changelog/2022-10-31-dependabot-now-updates-comments-in-github-actions-workflows-referencing-action-versions/) and [waits 3 days](https://github.blog/changelog/2026-07-14-dependabot-version-updates-introduce-default-package-cooldown/) by default.
- It sends [no alerts for SHA pins](https://docs.github.com/en/actions/reference/security/secure-use.md).
- It reads the [default branch](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference) unless told otherwise.
- Renovate is free hosted or CLI; [Enterprise up to $250](https://www.mend.io/pricing/) per developer yearly. Its hosted app takes [write on code and workflows](https://docs.renovatebot.com/security-and-permissions/).
- Renovate before 44.3.1 let digest updates [skip `minimumReleaseAge`](https://github.com/renovatebot/renovate/security/advisories/GHSA-g4qr-hw2h-687r). [Advisory search](https://github.com/github/advisory-database) surfaced six critical-rated unreviewed entries; each names a fix, 44.60.1 or earlier.
- Both update `actions.lock` ([Dependabot](https://docs.github.com/en/actions/how-tos/administer/enforce-workflow-lockfiles)); Renovate's support is [experimental](https://docs.renovatebot.com/modules/manager/github-actions/). No locked run observed.
- Rubric: the entry rule admits no application or Action (Adoption blank).
- Route: web-fetch and code search. Scorecard fetch refused for both and searches surfaced no record; both added to watchlist. Upkeep unscored: the git route leaves session scope.
**Feed load:** feed 2026-11-28: 9,927 rows read, 24 new (Treasury 14, FRED 10), ledger 13,904; SEC-EDGAR failed (NVDA HTTP 403, queue #3). Saved `ledger-2026-11-29.db.gz`, hash verified.
**Registry:** Fit only: Dependabot 3, Renovate 2 (posture U).
**Doctrine change:** §6 v1.5: every pin needs a named update route; advisories stay separate. Queue #27 added.
**Cost:** tokens not reported; fetch subagents 305.9k.

## Day 12 — Workflow injection (2026-11-30, cycle 1)
**Exercise:** Parsed all 11 workflow versions on 27 branches for triggers and script-text expressions; cross-checked with zizmor 1.33.1 offline and six local fixtures. Scout 2026-11-29 was current (11 of 30 repos with errors). Second repo: search returned only Claude1 and no repository-listing tool was available, so none was checked.
**Findings:**
- No version triggers on `pull_request_target`, pull request, issue, comment or `workflow_run`.
- GitHub [blocks `pull_request_target` by default](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/) in public repositories from 2026-12-02.
- GitHub's [untrusted context endings](https://docs.github.com/en/enterprise-server@3.20/actions/concepts/security/script-injections) include `ref` and `name`; it shows a hostile branch name.
- The safe form is an [environment variable read by the shell](https://codeql.github.com/codeql-query-help/actions/actions-code-injection-medium/), not `${{ env.X }}`.
- zizmor flagged five of five unsafe fixtures and passed the safe one.
- actionlint's [built-in list](https://www.github.com/rhysd/actionlint/blob/main/expr_insecure.go) covers only `github.head_ref` and `github.event.*`; Scorecard's matcher, [as quoted at an older commit](https://github.com/ossf/scorecard/issues/3915), likewise.
- Events made with `GITHUB_TOKEN` [start no new run](https://docs.github.com/en/actions/concepts/security/github_token), with listed exceptions.
- zizmor 1.27.0 [logged GitHub tokens](https://github.com/advisories/GHSA-f42p-wjw5-97qh) at debug level; fixed 1.28.0.
- Results for this repo's script text are in the private recon folder.
- actionlint was not run: the permission check refused the install. Two Scorecard pages were rate-limited.
**Feed load:** feed 2026-11-29: 9,903 rows read, 0 new, ledger 13,904; SEC-EDGAR failed (NVDA HTTP 403, 11 of 11 feeds, queue #3). Saved `ledger-2026-11-30.db.gz`, hash verified.
**Registry:** Security: Dependabot 3, Renovate 2. zizmor Fit 3; actionlint evidence only. Both added to the watchlist.
**Doctrine change:** §6 v1.6: no expression in script text; detector coverage is read; trigger restricted with the fix. Queue #28 added.
**Cost:** tokens not reported; fetch and lookup subagents 222.1k.

## Day 13 — Actions cost (2026-12-01, cycle 1)
**Exercise:** Timed the 79 runs the Actions API lists (2026-11-06 to 12-01, one job each) and read GitHub's billing pages. Scout 2026-11-30 was current (15 of 32 repos with Scorecard errors).
**Findings:**
- Scout, 12 scheduled runs: 47–82 s, median 64; 20 rounded minutes. The 32-repo run took 82 s.
- Scheduled runs, 11-19 to 11-30 averages: about 118 rounded minutes per 30 days (feed 30, scout 50, morning brief 38). One run each at its timeout would be 1,350.
- All 79 runs: 112 rounded minutes, 0 billable.
- Public-repo standard runners are free; private repos get [a dollar allowance](https://docs.github.com/en/billing/concepts/product-billing/github-actions): Free $12, Pro $18.
- Jobs [round up](https://docs.github.com/en/billing/reference/actions-runner-pricing); at $0.006, $12 is 2,000 Linux minutes, as the [pricing page](https://github.com/pricing) shows.
- Estimate for a private repo: 118 is 5.9% of 2,000; the read/write split (queue #25) makes it about 208. Account plan and other usage not read.
- Private runners are [half the size](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) (2 CPU, 8 GB).
- The self-hosted charge is [postponed](https://github.blog/changelog/2025-12-16-coming-soon-simpler-pricing-and-a-better-experience-for-github-actions/).
- Scheduled starts on 11-30 ran 12.7–13.2 h late, each workflow's longest.
**Feed load:** feed 2026-11-30: 11,808 rows read, 1,929 new (CFTC 1,905, report date 11-24; Treasury 14; FRED 10), ledger 15,833; SEC-EDGAR failed (NVDA HTTP 403, 12 of 12 feeds, queue #3). Saved `ledger-2026-12-01.db.gz`, hash verified.
**Registry:** no scores.
**Doctrine change:** §6 v1.7: cost is rounded job minutes at the repo's visibility. §10: an earlier cron no longer suffices. Queue #8, #13, #25 annotated.
**Cost:** tokens not reported; fetch subagents 116.2k.

## Day 14 — Actions policy (2026-12-02, cycle 1)
**Exercise:** Wrote the house Actions policy from Days 1–13 and today's reads; tested the three live workflows against it. Scout 2026-12-01 was current (12 of 32 repos with Scorecard errors). The second repository was not visible, so private-repository rules rest on docs.
**Findings:**
- Policy A1–E2 is in `DOCTRINE.md` §6. Cooldown is 7 days: CISA's [alert](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-github-action-cve-2025-30066) gives audit windows (not time live) of 3.5 days (tj-actions) and under 2 h (reviewdog); the 3-day default ends inside the first.
- Lockfiles stay out of the rule: the [how-to page](https://docs.github.com/en/actions/how-tos/administer/enforce-workflow-lockfiles) says "public preview" and carries an Enterprise Cloud badge.
- [`pull_request_target`](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/) is blocked by default in public repositories from today; "Private and internal repositories aren't affected."
- On GitHub Free, [environment secrets](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) exist only in public repositories, so Day 10's narrowing route is unavailable in a private one; plan unread.
- Entry rule: Adoption is `n/a` for a tool with no package (closes Day 11's open item).
- Gap list: private recon folder (queue #30).
- Both 2026-12-01 slots ran 21.6 h late; 3 of the latest 12 runs of each passed 11.2 h.
- Treasury returned HTTP 404, its first failure, and the run stayed green. Cause untested: shell proxy and WebFetch both refused (queue #29).
- Not read verbatim: Dependabot's cooldown section.
**Feed load:** feed 2026-12-02: 11,550 rows read, 10 new (FRED), ledger 15,843. Failing: SRC-UST-CURVE (HTTP 404, new); SRC-SEC-EDGAR (NVDA HTTP 403, 13 of 13 feeds, queue #3). Saved `ledger-2026-12-02.db.gz`, hash verified (`update_file` changes metadata only).
**Registry:** Security re-read for checkout, setup-python, Dependabot, Renovate (2, 2, 3, 2, unchanged); Adoption `n/a` on 9 rows.
**Doctrine change:** §6 v1.8 house policy and entry rule; §10 timing and green-run note.
**Cost:** tokens not reported; fetch subagent 46.7k (first call).

## Day 15 — Feed health (2026-12-03, cycle 1)
**Exercise:** Read all 13 `chablis-feed` manifests and rows (11-19 to 12-02), the last week closely; fixed the worst defect fixable from here. Scout 2026-12-03 was current (13 of 32 repos with Scorecard errors).
**Findings:**
- Rows per source, six feeds 11-26 to 12-02: Treasury 266–294, then 0; FRED 3,967–3,986; CFTC 5,670–7,595; SEC 0.
- Silent defect: CPI, M2, unemployment and payrolls came back with their whole history in 13 of 13 feeds, `cosd` notwithstanding. On 12-02, 3,770 of 3,975 FRED rows predated `since`, though the manifest said "Silent on: values before the lookback" and status `complete`.
- On 11-24 six past M2 values changed, and `load` overwrote them in the ledger.
- Fixed in `feed.py`: rows inside the lookback, else the latest 3 ([CES estimates revise for up to 2 months](https://www.bls.gov/web/empsit/cesvininfo.htm)). Selftest passes with a synthetic fixture; offline replay of 12-02 gives 3,975 → 217, no mismatch. No live run yet: expect about 217 next feed.
- Gaps: no `feed/2026-12-01` (a late run is dated by its start); the 12-02 slot had not started 25 h after cron.
- CFTC swings are three or four weekly reports in the window; no week is missing.
- SEC (HTTP 403, 13 of 13) waits on queue #3; Treasury's one 404 stays on #29.
**Feed load:** no newer feed; 12-02 re-read: 11,550 rows, 0 new, ledger 15,843. Failing: SRC-UST-CURVE (HTTP 404), SRC-SEC-EDGAR (HTTP 403). Saved `ledger-2026-12-03.db.gz`, hash verified.
**Registry:** no scores.
**Doctrine change:** §10: adapters enforce the lookback; health reads check rows against it. Older revisions are no longer re-pulled (Day 17 decides vintages). Queue #13 annotated.
**Cost:** tokens not reported; fetch subagent 50.7k.

## Day 16 — EDGAR (2026-12-04, cycle 1)
**Exercise:** Scored edgartools 6.5.0 (wheel read, not run) against `feed.py`'s stdlib SEC adapter; added two candidate sources. Scout 2026-12-03.
**Findings:**
- edgartools: Adoption 1, Upkeep 2, Security blank (no Scorecard record), Fit 1 (18 dependencies). Not entered; the adapter stays.
- Adapter defect: a 10-Q carries [quarter and year-to-date](https://www.law.cornell.edu/cfr/text/17/210.10-01) figures with one end and filing date; the ledger key kept one. Reproduced with synthetic facts. No SEC row had loaded.
- Fixed in `feed.py`: series carries the length (`_3M`, `_9M`); differing values on one key mark the pull `partial`. Selftest and a local-server end-to-end run pass; no SEC run yet.
- Companyfacts omits [custom-tag and below-entity facts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces?ref=edgartools.io); now in `Silent on:`.
- The adapter now sends SEC's [sample](https://www.sec.gov/os/accessing-edgar-data) `Accept-Encoding`. Whether it affects the 403 is untested.
- Candidates: [13F data sets](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) (quarterly; newest ends 2026-08-31) and [full-text search](https://www.sec.gov/edgar/search/efts-faq.html) (since 2001; FAQ names no API). edgartools covers both.
- Treasury's rates page loads, but its download link is script-rendered (queue #29).
**Feed load:** feed 2026-12-03: 7,794 rows read, 12 new (FRED), ledger 15,855. Failing: SRC-UST-CURVE (HTTP 404, 2 in a row), SRC-SEC-EDGAR (HTTP 403, 14 of 14). Saved `ledger-2026-12-04.db.gz`, hash verified.
**Registry:** edgartools scored (A, U, F).
**Doctrine change:** §10: prove the ledger key against the source's grain; two candidate sources.
**Cost:** tokens not reported; fetch subagents 100.7k.

## Day 17 — Macro (2026-12-05, cycle 1)
**Exercise:** Scored fredapi 0.5.2 (read, not run); compared values across the 15 feed snapshots (11-19 to 12-04). Scout 2026-12-04 (12 of 32 repos with errors).
**Findings:**
- Of 15,912 observations, 8 changed between pulls: 6 M2 (11-24, the [H.6](https://www.federalreserve.gov/releases/h6/current/default.htm) release date), 2 payrolls (12-04). Treasury, CFTC: 0. `load` overwrote all 8.
- The payroll pair matches [BLS's 12-04 release](https://www.bls.gov/news.release/archives/empsit_12042026.htm), which revised September's monthly change down 57,000 and October's 21,000.
- Fixed in `feed.py`: a changed value is a new row, dated when first retrieved; schema unchanged. Selftest passes; replaying all 15 feeds keeps all 8, latest values identical. Today's ledger holds only the later values (queue #32).
- Vintages belong in the ledger; ALFRED does not enter. FRED's [terms](https://fred.stlouisfed.org/legal/) restrict storing and archiving and name ALFRED. Effect on the existing source: private note (queue #31).
- BLS keeps [CES values as first released](https://www.bls.gov/web/empsit/cesfaq.htm), updated annually.
- fredapi: key sent as a query parameter; `get_series_as_of_date` returns every release up to the date, not one value per period (source read).
- Annual revisions reach past the 3 monthly rows re-pulled (2027-01-08, February).
- SEC still 403 with the Day 16 header. Treasury recovered (queue #29 closed).
**Feed load:** feed 2026-12-04: 6,187 rows read, 57 new, ledger 15,912. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 15 of 15). Saved `ledger-2026-12-05.db.gz`, hash verified.
**Registry:** fredapi A1, U0, S1, F3; not adopted.
**Doctrine change:** §10: revisions are new rows; read a host's service terms before a source enters; Upkeep 0 libraries are not used.
**Cost:** tokens not reported; fetch subagents 153k (one follow-up uncounted).

## Day 18 — Crypto (2026-12-06, cycle 1)
**Exercise:** Scored ccxt 4.5.96 (wheel read, not run) and read what eight exchanges' documents say about their public market data. Scout 2026-12-05 was current (12 of 32 repos with errors).
**Findings:**
- ccxt: Adoption 2 (237 PyPI dependents, scout 11-21), Upkeep 3, Security 2 (partial), Fit 1. No hard stop; the one advisory-database hit for `ccxt` is Apache Submarine.
- Fit: 23 declared dependencies, 17 exact pins; 54 vendored files, only starkware's carry a notice.
- I expected Bitfinex's 250 ms default to break its documented 10 to 90 requests a minute. ccxt prices those calls at 2.7, about 89 a minute: no breach.
- Terms: only Gemini's [agreement](https://gemini.com/market-data-agreement) names "personal and/or internal use" and storing. [OKX](https://www.okx.com/en-us/help/okx-api-agreement) allows "personal, non-commercial trading and account management"; Binance's [archive terms](https://data.binance.vision/Binance_Vision-Terms_of_Use.pdf) are CC BY-NC-SA. Coinbase's market-data terms failed to fetch twice; Bybit, Bitfinex and Bitstamp have no read text on public endpoints.
- Kraken, the feed's default venue: [Global Terms](https://www.kraken.com/fr/legal/global-terms) §9 bars "scripts" on "Our Content", which is not defined to include market data; its [guide](https://docs.kraken.com/exchange/guides/general/historical-data) describes public-endpoint collection for "backtesting and research". No text links the two.
- Routes: the shell refused deps.dev (CONNECT 403); the advisory came from a sparse git clone after `gh` contents was denied.
**Feed load:** feed 2026-12-05: 8,085 rows read, 1,923 new (CFTC 1,915, FRED 8), ledger 17,835, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 16 of 16, queue #3). Saved `ledger-2026-12-06.db.gz`, hash verified.
**Registry:** ccxt A2 U3 S2 F1; Exchange terms table.
**Doctrine change:** §6 v1.9 (Fit reads the installed artifact); §10 a terms row per venue. Queue #6 annotated.
**Cost:** tokens not reported; fetch subagents 226k (one follow-up uncounted).

## Day 19 — Equities, free tier (2026-12-07, cycle 1)
**Exercise:** Scored yfinance 1.8.0 (wheel read, not run) and read both sides' documents. Scout 2026-12-06 was current (12 of 32 repos with errors).
**Findings:**
- No week was measured. The private lane has not run (queue #5, #6), Drive `pulls/` was empty, and the shell cannot reach Yahoo or Massive (HTTP status 000).
- yfinance: Adoption 2 (894 dependents, scout 11-21), Upkeep 2, Security 2 (partial), Fit 2 (11 dependencies, no exact pins). The tracker had 6 issues in 30 days, none on rate limits: too few to count failures.
- Defect: yfinance returns an empty frame, not an error, when Yahoo sends no prices (source: `hide_exceptions` True), and `src_yahoo` caught only exceptions. A stub reproduced status `complete`, 0 rows, no error. Fixed: empty or stale (over 5 days) is an error. Selftest passes; no live run.
- Massive Basic: [5 requests a minute](https://massive.com/knowledge-base/article/what-is-the-request-limit-for-massives-restful-apis), "End-of-day", "2 years" ([Custom Bars](https://massive.com/docs/rest/stocks/aggregates/custom-bars.md)). The [pricing page](https://massive.com/pricing) shows no Basic card.
- Adjustment: Massive `adjusted=false` is raw, and "Nothing is dividend-adjusted". Yahoo's [help](https://help.yahoo.com/kb/SLN28256.html) names only Adj Close, so what its Close adjusts for is unread. Added `feed.py reconcile`.
- Massive says that from 2026-12-07 a daily bar's `t` is 9 PM ET the evening before. UTC dating holds under both conventions (tested); a weekend-dated bar is now an error.
- Massive's client moved: `repo:polygon-io/client-python` is 422, PyPI `massive` 2.13.0 points to `massive-com/client-python`.
**Feed load:** feed 2026-12-06: 8,061 rows read, 0 new, ledger 17,835, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 17 of 17, queue #3). Saved `ledger-2026-12-07.db.gz`, hash verified (`update_file` changes metadata only).
**Registry:** yfinance A2 U2 S2 F2; Equities section; Massive client noted, unscored.
**Doctrine change:** §10 Day 19 note: read how a library fails; Massive dates; reconcile. Queue #6 annotated.
**Cost:** tokens not reported; fetch subagent 27.3k.

## Day 20 — Vendors (2026-12-08, cycle 1)
**Exercise:** Read Massive, Databento, Alpaca and Tiingo price, coverage, history and terms; scored their Python clients (wheels read, not run). Scout 2026-12-07 was current (13 of 32 repos with errors).
**Findings:**
- Storing on a free tier: Massive's [terms](https://massive.com/legal/market-data-terms-of-service) grant it for personal, non-business use only; [Tiingo Starter](https://www.tiingo.com/tos) bars it; [Alpaca](https://files.alpaca.markets/disclosures/library/TermsAndConditions.pdf) bars copying without written consent; Databento's User Agreement was not read.
- Business use, monthly: [Tiingo](https://www.tiingo.com/about/pricing) $50, [Massive](https://massive.com/stocks) $2,499. Individual: Tiingo $0 or $30; Massive $0 to $199; Alpaca $0 or [$99](https://docs.alpaca.markets/us/docs/about-market-data-api).
- Databento's current price is unverified: [$199 Standard](https://databento.com/blog/introducing-databento-us-equities) (2025-01), then a [2026-05 post](https://databento.com/blog/updates-to-subscription-pricing) lists "$4,000" for US Equities, no tier named.
- History: free Massive 2 years; Alpaca since 2016; Tiingo 30+ years; Databento since 2018.
- Massive and paid Tiingo require deletion when the license ends.
- Defect: `src_massive` marked a 200 reply with no bars `complete`; so did Treasury, FRED and CFTC on empty replies. Treasury also asked only for the current year, omitting late December from January feeds. All fixed; selftest and stubs pass; no live run.
- Gaps: Scorecard, deps.dev and tiingo-python page fetches were refused. No vendor data was pulled.
**Feed load:** feed 2026-12-07: 8,074 rows read, 38 new (Treasury 28, FRED 10), ledger 17,873, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 18 of 18, queue #3). Saved `ledger-2026-12-08.db.gz`, hash verified (`update_file` changes metadata only).
**Registry:** databento A0 U2 S1 F2; alpaca-py A1 U2 F2; massive U2 F3; tiingo-python U0 F3 (not used). Vendors section; watchlist renames Massive's client.
**Doctrine change:** §10: a vendor terms row (storing, whose use, deletion, AI clause), a separate ledger file per vendor, and no zero-row source counts as success. Queue #6 annotated.
**Cost:** tokens not reported; fetch subagents 430k (three follow-ups uncounted).

## Day 21 — Identifiers (2026-12-09, cycle 1)
**Exercise:** Built the security master (`chablis/master.py`, stdlib), tested offline; read terms for CIK, FIGI, LEI, ISIN and CUSIP; scored four libraries (wheels read, not run). Scout 2026-12-08 was current (14 of 32 repos with Scorecard errors).
**Findings:**
- Defect: SEC series were named by ticker. A later company's fact on the same period end and filing date replaced the earlier one's, with 0 revised and 0 quarantined (reproduced). Series are now `SEC_CIK<10 digits>_...`; the ledger holds no SEC row. The master refuses a partial snapshot: the fetch read about 40,000 of 791,425 characters of `company_tickers.json`.
- Check digits against python-stdnum 2.2, 80,000 random values: 0 differences on valid ones; one-character errors still passed ISIN 1,296, CUSIP 1,335, FIGI 1,135, LEI 79 of 20,000. My first FIGI missed five reserved prefixes (218 of 20,000).
- The CUSIP agreement bars publishing the database or subsets outside clearing and settlement: CUSIP and ISIN rows are private only. The SEC's 13F data-sets page was refused twice. OpenFIGI's terms say public domain, its FAQ says MIT. LEI's CC0 is verbatim on AWS's registry, by summary on GLEIF's terms; no LEI-to-CIK file is named.
- Libraries: python-stdnum U0 F0 (LGPL; test oracle only), sec-cik-mapper U0 F3 (sends the SEC an invented contact), cymbology U0, openfigi-client repository not located. None adopted; Adoption and Security blank, as deps.dev and Scorecard were unreachable.
- Nothing ran live (no route to the identifier hosts).
**Feed load:** feed 2026-12-08: 8,099 rows read, 25 new, ledger 17,898, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 19 of 19, queue #3). Saved `ledger-2026-12-09.db.gz`, hash verified.
**Registry:** four rows; Identifiers section; watchlist +3.
**Doctrine change:** §6 v1.10; §10 Day 21 note. Queue #33; review R1.
**Cost:** tokens not reported; fetch subagents 324k.

## Day 22 — Passive subdomain discovery (2026-12-10, cycle 1)
**Exercise:** Scored subfinder and amass; read what each "passive" mode sends. Scout 2026-12-09 was current (16 of 35 repos with errors).
**Findings:**
- Not run: no domain with current ownership evidence was established, and the shell reaches no passive source. Queue #34; details in Drive `recon/`.
- subfinder 2.17.0 asks third-party sources and resolves names only with `-active` (code search). `-duc` stops its version check.
- amass v5 marks `-passive` "Deprecated since passive is the default setting", yet its default queries DNS and sweeps reverse DNS around addresses it finds (up to 100; 250 with `-active`). The user guide still describes a data-sources-only mode.
- subfinder: Upkeep 3, Security 2. amass: Upkeep 1, Security 1; one author made 253 of 254 commits in a year.
- Upkeep came from GitHub commit search and Homebrew version bumps; `upkeep.py` clones repositories, which this session's scope does not allow.
**Feed load:** feed 2026-12-09: 8,099 rows read, 25 new (Treasury 14, FRED 11), ledger 17,923, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 20 of 20, queue #3). Saved `ledger-2026-12-10.db.gz`, hash verified.
**Registry:** subfinder A n/a U3 S2 F3; amass A n/a U1 S1 F3; Passive recon section.
**Doctrine change:** §6 v1.11: read what "passive" sends; lapsed domains are not owned. Queue #34, #35.
**Cost:** tokens not reported; fetch subagents 127k.

## Day 23 — Certificate transparency (2026-12-11, cycle 1)
**Exercise:** Compared crt.sh with SSLMate's search API and its monitor, certspotter, from source and documents. Scout 2026-12-10 was current (13 of 35 repos with errors).
**Findings:**
- No domain queried: none is confirmed as Blake's (queue #34).
- Different questions: certspotter watches logs, scanning each whole unless `-start_at_end` ([README](https://github.com/SSLMate/certspotter)). SSLMate's [API](https://sslmate.com/help/reference/ct_search_api_v1) lists unexpired certificates only; crt.sh includes expired ones by default.
- Let's Encrypt [no longer runs](https://letsencrypt.org/docs/ct-logs/) RFC 6962 logs ([shutdown set](https://letsencrypt.org/2025/08/14/rfc-6962-logs-eol) for 2026-02-28). certspotter and [crt.sh's ingester](https://github.com/crtsh/ct_monitor) read the newer static logs.
- crt.sh's operator last stated [5 web requests a minute and 5 database connections per IP](https://groups.google.com/g/crtsh/c/QXQFoy331pE) (2023-06). Its source caps results at 10,000 and calls a truncated web result "a random subset"; JSON behaviour unread.
- crt.sh silence can be lag: [operator-reported backlog](https://groups.google.com/g/crtsh/c/sgYa8RBaY1k) October 2024 to about April 2025; [users reported one](https://community.letsencrypt.org/t/crt-sh-not-updating/247485) in May 2026. Today's lag unmeasured (page refused).
- SSLMate free: [10 domain-wide searches an hour](https://sslmate.com/pricing/ct_search_api).
**Feed load:** feed 2026-12-10: 6,210 rows read (the 11-10 CFTC report left the window), 26 new (Treasury 14, FRED 12), ledger 17,949, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 21 of 21, queue #3). Saved `ledger-2026-12-11.db.gz`, hash verified.
**Registry:** certspotter A n/a, U1, F3, Security blank; not entered. Certificate transparency section.
**Doctrine change:** §6 v1.12: pick by the question, check the protocol, scope the negative. Watchlist +certspotter; queue #36.
**Cost:** tokens not reported; fetch subagents 186k.

## Day 24 — Secret scanning (2026-12-12, cycle 1)
**Exercise:** Scored gitleaks and TruffleHog; tested gitleaks 8.16.0 (Ubuntu) on planted keys; scanned this repo's history with it plus a stdlib sweep. Scout 2026-12-11 was current (15 of 36 repos with errors).
**Findings:**
- gitleaks is "feature complete", security patches only ([README](https://github.com/gitleaks/gitleaks)); its author moved to Betterleaks.
- 200 planted keys a shape: AWS and GitHub 200; 32-hex named key 165; `?apiKey=` followed by `&` 0; Anthropic and OpenAI 0. A key added only in a merge commit needs `-m`.
- The default branch's generic rule also misses the `&` case (regex run in Python, 0 of 200).
- TruffleHog was not run: Go proxy and Docker Hub refused, no apt package. By default it verifies found keys and self-updates.
- Scan results: Drive `recon/`.
- WebFetch refused github.com, Scorecard and Homebrew (permission prompt unanswered); used code and commit search.
**Feed load:** feed 2026-12-11: 8,097 rows read, 1,889 new (CFTC 1,865, Treasury 14, FRED 10), ledger 19,838, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 22 of 22, queue #3). Saved `ledger-2026-12-12.db.gz`, hash verified.
**Registry:** gitleaks A n/a, U0, F3, Security blank; TruffleHog A n/a, U3, S2, F2; watchlist +betterleaks.
**Doctrine change:** §6 v1.13: verification and self-update off; plant test keys; `-m`; add a URL-key rule; search advisories by URL too. Queue #37.
**Cost:** tokens not reported; fetch subagents 71k.

## Day 25 — SBOM and dependency graph (2026-12-13, cycle 1)
**Exercise:** Ran Syft, cdxgen and cyclonedx-py on a clean copy of this repo and a planted one; swept imports; audited the resolved libraries. Scout 2026-12-12 was current (16 of 37 repos with errors).
**Findings:**
- No Python manifest, so no Python in the SBOM: Syft listed 6 Action entries, cdxgen 4. The code imports ccxt, jinja2, playwright and yfinance.
- Syft took a SHA pin's version from its comment (planted `v99.0.0` accepted) and dropped unpinned and `>=` requirements. cdxgen installs dependencies by default.
- GitHub's one-call SBOM export was [slated for removal 2026-11-13](https://github.blog/changelog/2026-05-12-synchronous-sbom-api-deprecated); it and its replacement answered 404, likely because the dependency graph is off (queue #38).
- ccxt pulls orjson 3.13.0: four advisories, no fixed release ([oss-sec](https://seclists.org/oss-sec/2026/q4/1088), 2026-12-10). Without it ccxt imports and parses a fixture. The other 40 packages had none (positive control passed). No private-lane run is recorded.
- ccxt 4.5.96 and yfinance 1.8.0 cannot share a venv; 4.5.97 can. Added `chablis/feed/requirements-private.txt`.
**Feed load:** feed 2026-12-12: 8,073 rows read, 0 new, ledger 19,838, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 23 of 23, queue #3). Saved `ledger-2026-12-13.db.gz`, hash verified.
**Registry:** ccxt gains a condition; syft, cdxgen, cyclonedx-python: Upkeep 3, 2, 3, Fit 3 each, Security blank, none entered; watchlist +3.
**Doctrine change:** §6 v1.14: advisories cover the resolved set; never verify a pin from an SBOM. §10: requirements file. Queue #6, #23, #38.
**Cost:** tokens not reported; fetch subagents 218k.

## Day 26 — Abandonment and forks (2026-12-14, cycle 1)
**Exercise:** Read abandonment flags for 26 PyPI names and the scout; traced actionlint and its forks. Scout 2026-12-13 was current (17 of 40 repos with errors).
**Findings:**
- 8 names had no release in 365 d; PyPI marked none `archived` (control: four known projects did).
- `sec-cik-mapper` is archived on GitHub, `active` on PyPI. It was in five scout runs unnoticed.
- actionlint: last commit 2026-04-19, release 2026-03-30, not archived, [maintenance issue](https://github.com/rhysd/actionlint/issues/719) without an author comment.
- Three candidates, no successor: jactionlint, kjanat's and Astral's forks. Original named in 20,960 workflow files; candidates 355, 153, 4.
- Both leading replacements are one person for at least 97% of their work.
- A name-matched fork search missed jactionlint; `polygon-api-client` points to no successor.
- Routes: GitHub pages and two docs pages refused (permission prompt unanswered); used search APIs, docs source and PyPI.
**Feed load:** feed 2026-12-13: 8,049 rows read, 0 new, ledger 19,838, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 24 of 24, queue #3). Saved `ledger-2026-12-14.db.gz`, hash verified.
**Registry:** actionlint n/a, U0, S1; jactionlint U2; dedupe and recordlinkage U0, S1; sec-cik-mapper hard stop; kjanat evidence only. Watchlist +jdx/jactionlint, +kjanat/actionlint.
**Doctrine change:** §6 v1.15: no flag is not life; a fork is a new tool; successor only by handover or displacement; count authors first.
**Cost:** tokens not reported; fetch subagents 91k.

## Day 27 — Model-powered tools (2026-12-15, cycle 1)
**Exercise:** Scored claude-code-action from its source and docs; read Anthropic and Copilot pricing and permissions. Scout 2026-12-14 was current (18 of 42 repos with errors; Scorecard 404 for this one).
**Findings:**
- `upkeep.py` counted `GitHub Actions` as a person (278 of 520 commits), costing claude-code-action a point. Corrected: Upkeep 3. Of 30 scored repos only cyclonedx-python changed (3 to 2).
- Default auth swaps the job's OIDC token at `api.anthropic.com` for an app token. The app takes [15 permissions, no subset](https://code.claude.com/docs/en/github-actions), among them write on Workflows and Actions: a stop on that path.
- GHSA-8q5r-mmjf-575q: a PR's `.mcp.json` gave code execution; fixed 1.0.74 (latest v1.0.298). Floating `v1` got it unasked, a pin needs a bump. `release.yml` force-pushes `v1`.
- It runs `bun install --production` at job time: 10 dependencies.
- [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing.md): Sonnet 5.5 $2 in, $10 out per million tokens; Opus 5.5 $4 and $20.
- [Copilot](https://docs.github.com/en/billing/concepts/product-billing/github-copilot-licenses): Pro $10, Pro+ $39, Max $100, Business $19; usage in AI credits. Cloud-agent limits came from summaries only; 3 of 8 pages returned other pages' metadata. Unverified.
- Scorecard: scout 404, shell proxy 403, fetch unanswered. Security blank (queue #39).
**Feed load:** feed 2026-12-15: 8,072 rows read, 24 new (Treasury 14, FRED 10), ledger 19,862, 0 revised. No `feed/2026-12-14` on the branch. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, 25 of 25, queue #3). Saved `ledger-2026-12-15.db.gz`, hash verified.
**Registry:** claude-code-action A n/a, U3, F2, Security blank, not entered; cyclonedx-python U 3 to 2; "Model-powered services" section.
**Doctrine change:** §6 v1.16: pipelines are not people; count a run-time install; B2 for writing Actions; default app path stop; floating tag moves. Queue #39.
**Cost:** tokens not reported; fetch subagents 286k.

## Day 28 — Prompt injection (2026-12-16, cycle 1)
**Exercise:** Traced the routes by which outside text reaches a lesson; checked 10 scout files; scanned the repo and data branches for hidden characters. Scout 2026-12-15 was current (19 of 42 repos with errors).
**Findings:**
- The scout carries no README, description or issue text (2026-12-06 to 12-15). `issues.py` emits counts only.
- Free text arrives through the model's own reads (search, fetched pages, advisory files, `upkeep.py` author names) and persists as quotes: the registry holds an outsider's issue title (Day 26).
- No invisible or bidirectional code points, of those tested, in 285 text files.
- Adaptive attacks "bypass 12 recent defenses", "above 90% for most" ([paper](https://arxiv.org/abs/2510.09023)).
- Meta's [Rule of Two](https://ai.meta.com/blog/practical-ai-agent-security/): unsupervised, at most two of untrusted input, private data, and state change or outbound communication.
- Cline, February 2026: an issue title entered a triage agent's prompt; that job held no publish secret, but a shared Actions cache linked it to the release job; an unauthorized cline@2.3.0 was on npm about eight hours ([Snyk](https://snyk.io/blog/cline-supply-chain-attack-prompt-injection-github-actions)).
- Scheduled tasks include all connected connectors by default, writes included ([docs](https://code.claude.com/docs/en/routines)).
**Boundary:** outside text is data; the limit that holds is what the reading session can do. Chablis's own exposure: private recon folder (queue #40).
**Feed load:** feed 2026-12-15 (later run, 04:51Z 12-16): 8,097 rows read, 26 new (Treasury 14, FRED 12), ledger 19,888, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, all 27 runs on the branch, queue #3). Saved `ledger-2026-12-16.db.gz`, hash verified.
**Registry:** no tool scored; no entry past review date.
**Doctrine change:** §6 v1.17: outside text is data; closed write list; Rule of Two for agent tools.
**Cost:** tokens not reported; fetch subagents 105k.

## Day 29 — Registry hygiene (2026-12-17, cycle 1)
**Exercise:** Checked review dates and class TTLs; recomputed Security from all 27 scout files; matched imports and `uses:` lines to rows. Scout 2026-12-16 was current (19 of 42 repos with errors).
**Findings:**
- No row was past its review date; the stale facts sat inside current rows.
- jinja2 and playwright, both imported by the Morning Brief, had no row and no pin.
- jinja2: last default-branch commit 2025-06-14, release 2025-03-05 ([PyPI](https://pypi.org/project/Jinja2/)): Upkeep 0 by the bands.
- playwright: Upkeep 3, Fit 2 (bundled Node.js, licenses not read in full).
- databento Security was wrong (1, should be 2): scored from a superseded record.
- renovate 2 to 3 on a newer record, 0.25 above the cut.
- Seven blank Security cells had records; syft now clears the entry rule (not adopted).
- Vendor prices passed 7 days; re-read refused. Marked STALE.
- Routes: the fetch tool refused all 11 pages tried; the shell proxy refuses the Scorecard and deps.dev APIs. Upkeep not re-run by clone (session scope).
**Feed load:** feed 2026-12-16: 8,099 rows read, 2 new (FRED), ledger 19,890, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). Saved `ledger-2026-12-17.db.gz`, hash verified.
**Registry:** 2 rows added, 9 Security cells set, sec-cik-mapper to Rejected; watchlist +2.
**Doctrine change:** §6 v1.18; new `chablis/hygiene.py`. Queue #41.
**Cost:** tokens not reported; fetch subagents 20k.

## Day 30 — Cycle close (2026-12-18, cycle 1)
**Exercise:** Read the 18 rubric notes against the 45 registry rows and what each decided; recomputed Security from all 28 scout files. Scout 2026-12-17 was current (20 of 44 repos with errors, all Scorecard).
**Findings:**
- 13 of 45 rows have all four scores; 15 have one blank, 9 of them Security. The scout holds no Scorecard record for 17 of 44 repos.
- As the rows record it, picks were decided by stops (python-stdnum, sec-cik-mapper, claude-code-action) or Upkeep 0 (fredapi, tiingo, cymbology), or held by a blank. No Adoption or Security band alone changed one.
- 10 rows are Upkeep 0: 7 silent, 3 thin (live, one author).
- Scorecard's CLI scores any public repo with a token; its weekly scan omits three checks ([README](https://github.com/ossf/scorecard), code-search fragments; the page fetch was refused).
- CFTC went semiweekly on 2026-12-16, as of Monday and Wednesday ([9336-26](https://www.cftc.gov/PressRoom/PressReleases/9336-26), by fetch agent; index pages refused). The ledger's newest COT week is Monday 2026-12-14. The adapter was unaffected; its scope line said Tuesday, now fixed, selftest ok.
- jinja2 Security 2, from a record `hygiene.py` found.
**Feed load:** feed 2026-12-17: 9,983 rows read, 1,908 new (CFTC 1,885, Treasury 14, FRED 9), ledger 21,798, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` cannot write content (queue #15); saved `ledger-2026-12-18.db.gz`, hash verified.
**Registry:** "Picks by job" (10) and "Upkeep 0 causes" added; jinja2 Security.
**Doctrine change:** §6 v2.0 (gates, floor, evidence; a blank is `not read` or `no route`); §10 note on CFTC's new grain. Queue #24 widened.
**Cost:** tokens not reported; fetch subagents 36k.

## Day 1 — Pinning (2026-12-19, cycle 2)
**Exercise:** `scout.py pins` on `main`; each pin checked against the named repository by `git ls-remote` and a blobless clone; Upkeep and Security re-scored under v2.0. Scout 2026-12-18 was current (19 of 44 repos with errors).
**Findings:**
- 9 `uses:` lines, 3 tag-pinned (`morning-brief-data.yml`), unchanged since 2026-11-18. Actions lists 5 workflows; `chablis-keyed` and `chablis-probe` are still registered and not on `main`.
- `v4` and `v4.4.0` still resolve to `11d5960`, `v5` and `v5.6.0` to `a26af69`. Newest: checkout v7.0.1, setup-python v7.1.0. No `dependabot.yml` on `main`.
- `11d5960` is on `releases/v4` only (a backport commit); `a26af69` is on `main` and `releases/v5`.
- Both pinned SHAs declare `node20`. The 2026-12-18 feed run succeeded with GitHub's annotation that both "are being forced to run on Node.js 24". The pin froze the files, not the runtime.
- [StepSecurity](https://stepsecurity.io/blog/actions-cool-issues-helper-github-action-compromised-all-tags-point-to-imposter-commit-that-exfiltrates-ci-cd-credentials) (2026-05-18): all 53 tags of actions-cool/issues-helper moved to imposter commits on no branch; SHA pins to known-good code unaffected. A Hacker News piece (2026-11-24, promotional) says "forks"; StepSecurity does not. Unverified, not used.
- Advisories: checkout 2 hits, neither affects it; setup-python 0; control 3.
- github.blog changelog pages redirected to blog.github.com and were refused; titles only.
**Feed load:** feed 2026-12-18: 8,094 rows read, 25 new (Treasury 14, FRED 11), ledger 21,823, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). CFTC: none new; the 12-16 report publishes after this feed ran. `update_file` cannot write content (queue #15); saved `ledger-2026-12-19.db.gz`, hash verified.
**Registry:** checkout (U1 S2) and setup-python (U3 S2) recomputed, no change; cycle 2 log added; review by 2027-03-19.
**Doctrine change:** §6 v2.1: pin tested for branch containment; pin freezes files, not the runtime (corrects v1.2 item 4). Queue #12, #25 noted.
**Cost:** tokens not reported; fetch subagents 47k.

## Day 2 — Adoption vs attention (2026-12-20, cycle 2)
**Exercise:** Stars against dependents for scrapy, duckdb, OpenBB, yfinance, fredapi; Upkeep and Security re-scored. Scout 2026-12-19 was current but carries no dependents (PR #19 unmerged), so dependents are the scout's deps.dev record of 2026-11-21, 29 d old, not re-pulled.
**Findings:**
- Live routes closed: WebFetch refused 16 URLs on `api.deps.dev`, `deps.dev` and `github.com` (PROVENANCE_REQUIRED, permission unanswered); the shell proxy refused deps.dev, pypistats, libraries.io, ecosyste.ms and BigQuery (CONNECT 403); search returned links only. Scoped to this run.
- Stars rank / dependents rank: OpenBB 1 / 5 (76,562 / 2), scrapy 2 / 3 (65,943 / 552), duckdb 3 / 1 (44,135 / 2,583), yfinance 4 / 2 (26,201 / 894), fredapi 5 / 4 (1,691 / 39). Biggest gap: OpenBB.
- That 2 counts PyPI `openbb` only. The repo also tags openbb-core, -cli, -mcp-server, -platform-api (`git ls-remote --tags`); PyPI lists `openbb-core` 2.0.1. Their dependents are unread: 2 is a floor.
- Spearman 0.26 over the 18 repos with counts (cycle 1: 0.29, n=7); -0.30 over these five.
- OpenBB Upkeep 2 to 3: the window rolled, absence factor 1 to 2. R3 lapses after 2026-12-28 without a release.
- yfinance 1.9.0 was published 2026-12-17 (PyPI); the tested version is 1.8.0.
**Feed load:** feed 2026-12-19: 9,729 rows read, 1,879 new (CFTC 1,865, Treasury 14), ledger 23,702, 0 revised. Failing: SRC-FRED-GOV (all 15 series HTTP 403; first failure, 230 rows on 12-18; cause not confirmed), SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` cannot write content (queue #15); saved `ledger-2026-12-20.db.gz`, hash verified.
**Registry:** 5 rows re-scored; OpenBB Adoption `not read`; review by 2027-03-20.
**Doctrine change:** §6 v2.2: a count belongs to one package name and one date.
**Cost:** tokens not reported; fetch subagents 21k.

=================
## Day 3 — Upkeep (2026-12-21, cycle 2)
**Exercise:** `upkeep.py` on scrapy, duckdb, OpenBB, yfinance and fredapi, then on all 44 watchlist repos at seven monthly dates (06-21 to 12-21). Scout 2026-12-20 was current (18 of 44 repos with errors).
**Findings:**
- The five read 2, 3, 3, 2, 0, unchanged. OpenBB's 3 lapses after 2026-12-28 without a release.
- `--asof` had no upper bound: at 2026-06-30 it showed yfinance's latest release 170 days in the future. Fixed; synthetic-repo test passes.
- One name under two addresses counted as two people. Merging them moves ossf/scorecard from 2 to 1.
- One commit ("update github actions", 2026-12-20) moved jinja2 from 0 to blank. Guarded; it stays 0.
- 47 of 264 monthly steps changed a score (21 repos); 9 crossed zero (7 repos). A three-read median did not help.
- Dependabot's blank Upkeep reads 3, so all four are scored and it meets the entry rule. Queue #27 is still Blake's decision.
- Route: anonymous treeless clones of public repositories. This session's stated GitHub scope is claude1 only; Day 29 treated such clones as out of scope, Days 1–2 did not (noted on queue #20).
**Feed load:** feed 2026-12-20: 9,715 rows read, 0 new, ledger 23,702, 0 revised. Failing: SRC-FRED-GOV (15 of 15 series HTTP 403, second feed running), SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). Saved `ledger-2026-12-21.db.gz`, hash verified (`update_file` cannot write content, queue #15).
**Registry:** 44 Upkeep reads; 4 scores changed, 7 blanks filled; review by 2027-03-21.
**Doctrine change:** §6 v2.3: identity rule, 20-commit guard on "not scored", a floor call quotes two earlier reads.
**Cost:** tokens not reported; no fetch subagents.

## Day 4 — Issue health (2026-12-22, cycle 2)
**Exercise:** `issues.py` on the seven cycle 1 tools and eight more Upkeep 0 rows (cohort: issues created 2026-06-25 to 09-23), now with `--bots` and `completed_30d`. Scout 2026-12-21 was current (19 of 44 repos with Scorecard errors).
**Findings:**
- Closure overstates response: yfinance closed 82% of its cohort in 30 d but completed 23% (59% of closures not planned); jinja 87% and 0% (13 of 13 not planned).
- Against 2026-11-22 (windows overlap 60 of 90 d), no-comment share moved up to 6 points and raw closure up to 14 (yfinance 68 to 82, n 25 and 22). No scored line.
- Upkeep 0 repos with 15+ cohort issues completed 0% (jinja), 11% (actionlint), 14% (gitleaks); five Upkeep 1+ tools 23 to 66%. Four Upkeep 0 repos had no issue filed.
- Bots: 1 of 22 yfinance issues had a bot comment, none in ten others; widest gap 5 points. `commenter:app/NAME` is not on the [GitHub page](https://docs.github.com/en/search-github/searching-on-github/searching-issues-and-pull-requests) (stored copy of 2026-10-27, read to 39,847 of 69,942 characters); it works by test (duckdb 1,176 issues; unknown slug HTTP 422).
- `repo:OpenBB-finance/OpenBB` returns 422 in search; `openbq-org/OpenBB` works.
- Scout `open_issues` equals issues plus PRs for 9 of 14 repos. The comments API is refused for out-of-scope repos: first-response time is still unread.
**Feed load:** feed 2026-12-21: 9,701 rows read, 0 new, ledger 23,702, 0 revised. Failing: SRC-FRED-GOV (15 of 15 HTTP 403, third feed running; newest FRED row 2026-12-17; queue #31), SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` takes no content (queue #15); saved `ledger-2026-12-22.db.gz`, hash verified.
**Registry:** issue evidence on 15 rows; no score changed; review by 2027-03-22.
**Doctrine change:** §6 v2.4: completion, not closure; a floor call reads the tracker.
**Cost:** tokens not reported; fetch subagent 26k.

## Day 5 — OpenSSF Scorecard (2026-12-23, cycle 2)
**Exercise:** Read [ossf/scorecard](https://github.com/ossf/scorecard) `main` (`c138c5e`); recomputed S6 over 27 records of 90 d or less (scout 2026-12-22, current; 19 of 44 repos HTTP 404); tried the CLI.
**Findings:**
- 20 checks are registered; SBOM and Webhooks are experimental, so 18 by default. Records here carry 14 (24), 18 (3) or 15 (1).
- The aggregate drops checks scored -1 from numerator and denominator (`GetAggregateScore`). Recomputing matches 27 of 27 within 0.048. Cycle 1's open question is closed.
- Branch-Protection without an admin token counts admin-only requirements as met: an upper bound. Token-Permissions reads files only: its 18 zeros of 26 are a floor. Pinned-Dependencies treats immutable-release tags as pinned (#5248, v5.7.0 not v5.6.0): a 10 is not SHA proof.
- S6 evaluable weight: 21 records 45 of 45, four 37.5, one 40, one 22.5 (cymbology). Counting -1 as 0 moves four bands.
- CLI: the [v5.7.0](https://github.com/ossf/scorecard/releases/tag/v5.7.0) asset matches its checksum file and the tag's commit. `--repo` is refused (GraphQL 403); `--local` ran 11 file checks. With api.osv.dev unreachable, three planted vulnerable dependencies all returned Vulnerabilities 10.
- The API fetch for checkout was refused (PROVENANCE_REQUIRED); the scout stores no scoring version.
**Feed load:** feed 2026-12-22: 9,933 rows read, 34 new (FRED 20, Treasury 14), ledger 23,736, 0 revised. FRED-GOV is complete again after three feeds of HTTP 403. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` cannot write content (queue #15); saved `ledger-2026-12-23.db.gz`, hash verified.
**Registry:** 27 Security reads; renovate 3 to 2, cymbology 1 to `thin record`; marks table; review by 2027-03-23.
**Doctrine change:** §6 v2.5: marks re-read from source; S6 applied from 35 of 45 weight; a CLI Vulnerabilities 10 needs reachable OSV. `hygiene.py` reads the weight. Queue #42.
**Cost:** tokens not reported; fetch subagent 9k.

## Day 6 — License fit (2026-12-24, cycle 2)
**Exercise:** Re-mapped licenses for all 44 watchlist repos from scout 2026-12-23 (current; 22 of 44 with errors) and the declared license of 30 published packages ([PyPI](https://pypi.org/pypi/fredapi/json) 28, [npm](https://registry.npmjs.org/renovate/latest) 2); read license files inside three artifacts. No other repository was read (session scope).
**Findings:**
- `LICENSE` here is Apache-2.0 (GitHub API; one commit, `0cc6d85`, 2026-08-12), not proprietary. It differs from `licenses/LICENSE-APACHE-2.0` by one leading blank line, not "same text" (cycle 1). Path wording fixed.
- Detector: MIT 19, Apache-2.0 13, NOASSERTION 4, BSD-3-Clause 3, AGPL-3.0 2, MPL-2.0, LGPL-2.1, BSD-2-Clause 1 each. 27 of 28 cycle 1 values unchanged; the 28th was renamed.
- No package contradicts its repo's license family. fredapi's record has no license metadata, yet its wheel and sdist ship the Apache-2.0 text; cymbology declares "BSD" and neither artifact (17 and 28 files) has a license file.
- Spellings differ: renovate `AGPL-3.0` (GitHub) and `AGPL-3.0-only` (npm); python-stdnum `LGPL-2.1`, then `LGPL` plus "LGPLv2+" (PyPI), while 338 of 338 headers say 2.1 or any later version.
- Not read: GPL FAQ entries and AGPL §13 verbatim (fetch agent: PROVENANCE_REQUIRED 3 of 3, unanswered; shell refused gnu.org and spdx.org; auto mode blocked a probe of other hosts, not retried); kjanat/actionlint's license (queue #43).
**Feed load:** feed 2026-12-23: 9,958 rows read, 28 new (FRED 14, Treasury 14; one FRED_M2SL revision, 23,532.8 to 23,532.1), ledger 23,764. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` cannot write content (queue #15); saved `ledger-2026-12-24.db.gz`, hash verified.
**Registry:** 44-repo license table; fredapi, python-stdnum Fit re-read, no score changed; review by 2027-03-24.
**Doctrine change:** §6 v2.6: license resolved from the text in the artifact; stops match by family; grant read from headers.
**Cost:** tokens not reported; fetch subagent 10k.

## Day 7 — Rubric review, first ten (2026-12-25, cycle 2)
**Exercise:** Re-scored the first ten watchlist tools under v2.6; replayed the Security band over all 35 scout files (28 repos with a record). Scout 2026-12-24 was current (17 of 44 repos with errors).
**Findings:**
- Five of ten have all four dimensions (cycle 1: three). Crawlee, dlt, meltano and duckdb have no Scorecard record in 35 of 35 files; airbyte's Upkeep is unscored.
- Upkeep moved on three since 2026-11-25: setup-python 3 to 2, sqlite-utils 1 to 2, great_expectations 3 to 2 (top author 47.0% to 51.0%, across the 50% line v1.1 named). Fit footprints held their bands.
- Security: 80 record-to-record steps, 4 band changes (renovate 3). renovate's Day 5 cell came from 1 of 24 records (7.38); the median of 13 is 7.75, band 3. By lesson day, newest-record changed the band 4 times, the 14-day median twice. Eleven of 28 records sit within 0.5 of a cut.
- `great-expectations/great_expectations` is now `fivetran/great_expectations` (GitHub search, PyPI's Repository URL). Fivetran's [press release](https://www.fivetran.com/press/fivetran-to-become-steward-of-the-great-expectations-open-source-community-and-gx-core-project) of 2026-05-13 announces stewardship plans and names no repository. Search 422s on the old name; the scout reads it by redirect.
- deps.dev still closed: shell refused (session network settings), fetch agent PROVENANCE_REQUIRED 3 of 3. Adoption lapses after 2027-02-19.
**Feed load:** feed 2026-12-24: 11,818 rows read, 1,884 new (CFTC 1,860 for Monday 12-21, Treasury 14, FRED 10), ledger 25,648, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` cannot write content (queue #15); saved `ledger-2026-12-25.db.gz`, hash verified.
**Registry:** ten rows re-scored; renovate Security 2 to 3; review by 2027-03-25.
**Doctrine change:** §6 v2.7: Security is the median band over 14 days; a moved repo is read from `full_name`. `scout.py` stores `full_name`, `hygiene.py` reads the median, the watchlist gains fivetran/great_expectations.
**Cost:** tokens not reported; fetch subagents 26k.

## Day 8 — Permissions (2026-12-26, cycle 2)
**Exercise:** Re-audited `permissions:` in the 5 registered workflows and every file version on all 28 branches; read the effective token from the three 2026-12-25 job logs. Scout 2026-12-25 was current (19 of 45 repos with errors).
**Findings:**
- Unchanged: 11 file versions (24 of 28 branches; cycle 1 23 of 27), each with one workflow-level `permissions: contents: write`, no job block; triggers only `schedule`, `workflow_dispatch`, `push`. `main`'s workflows last changed 2026-11-18 (commits API).
- Job logs, 3 of 3: Contents write, Metadata read, as on 2026-11-25. Every version has its own block, so the repository default governs none; that setting answers HTTP 403 from the proxy (queue #30).
- Each write maps to a command: `git push` to `chablis-feed`, `chablis-scout`, `mb-data`; `git push origin --delete` of the trigger branch. morning-brief's checkouts persist the token while the fetch step holds `CDOT_API_KEY`.
- The read/write split needs files to cross jobs; the [docs](https://docs.github.com/en/actions/tutorials/store-and-share-data.md) name `upload-artifact` and `download-artifact`. Neither is in any version: the fix adds two Actions to vet, now on the watchlist.
- Logs show `Cache mode: write`; GitHub made [untrusted triggers read-only](https://github.blog/changelog/2026-06-26-read-only-actions-cache-for-untrusted-triggers/) on 2026-06-26. No version has such a trigger or a cache step.
- New token key `vulnerability-alerts` ([changelog](https://github.blog/changelog/2026-09-03-github-actions-early-september-2026-updates)); not used here.
**Feed load:** feed 2026-12-25: 9,906 rows read, 17 new (Treasury 14, FRED 3), ledger 25,665, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` takes no content (queue #15); saved `ledger-2026-12-26.db.gz`, hash verified.
**Registry:** checkout, setup-python job test re-read, scores unchanged; two artifact Actions added, unscored; review by 2027-03-26.
**Doctrine change:** §6 v2.8: scope read from the job log; a fix that adds an Action is a tool entry.
**Cost:** tokens not reported; fetch subagents 49k.

## Day 9 — Third-party Actions (2026-12-27, cycle 2)
**Exercise:** Counted every `uses:` in all 11 workflow versions on 28 branches; audited the production lockfile and bundle (`dist/`) of the two Actions in use and the two the Day 8 split would add. Scout 2026-12-26 was current (18 of 47 repos with errors).
**Findings:**
- 30 `uses:` lines (checkout 19, setup-python 11; 12 SHA, 18 tag). No third-party Action. All four are `actions`-org; the Marketplace badge is unread (5 of 5 pages refused, PROVENANCE_REQUIRED).
- Tier does not predict contents. `npm audit --omit=dev` (control `@actions/artifact` 2.1.1: 10 hits): in-use setup-python v5.6.0 has 1 critical (form-data, in `dist/`) and 4 high; checkout v4.4.0 has 2 high. Their newest tags have 1 high each.
- upload-artifact v7.0.2: its one critical (cross-spawn) is not in `dist/`; enters, 2 / 2 / 2. download-artifact v8.0.2: critical fast-xml-parser 5.3.4 is in `dist/`; stopped, 1 / 2 / 2. Both pins are HEAD; no commit since 2026-10-07.
- Their READMEs, and checkout's, close contributions and promise security updates. Without a commit, download-artifact's Upkeep reads 0 from 2027-01-06.
- download-artifact takes no token unless `github-token` is set (read, not run).
- [GHSA-cxww-7g56-2vh6](https://github.com/advisories/GHSA-cxww-7g56-2vh6) names download-artifact (fixed 4.1.3); unreviewed GHSA-crfw-6q9f-w49f concerns the `act` runner.
**Feed load:** feed 2026-12-26: 9,881 rows read, 0 new, ledger 25,665, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). Newest CFTC row 2026-12-21; none yet for Wednesday 12-23 (12-25 was a holiday; cause unchecked). `update_file` takes no content (queue #15); saved `ledger-2026-12-27.db.gz`, hash verified.
**Registry:** 4 rows re-scored or scored, bundle table; review by 2027-03-27.
**Doctrine change:** §6 v2.9: an Action's advisory set is its production lock filtered by `dist/`; the stop reads critical only. Queue #44.
**Cost:** tokens not reported; fetch subagents 19k, both refused.

## Day 10 — Secrets in workflows (2026-12-30, cycle 2)
**Exercise:** The 12-28 and 12-29 runs each did this lesson but left only a patch in the private folder; nothing reached `main` (cause unrecorded). This run re-ran the commit guard and a candidate against 12 fake-value cases, zizmor 1.33.1 `--offline` on 11 workflow versions, branch reach, and the docs. Scout 2026-12-29 was current (19 of 47 repos with errors).
**Findings:**
- The live guard does not pass the case matrix (third reproduction); a candidate caught 8 of 8 fake-value leak cases, kept both controls clean and stopped on a bad path. Specifics and reach counts are in the private recon folder.
- `.github/workflows` on `main` last changed 2026-11-18 (commits API); queue #26 is open.
- zizmor `secrets-outside-env` fires only under `--persona=auditor`; no persona tests a script's handling of a secret.
- [Secure use](https://docs.github.com/en/actions/reference/security/secure-use.md) (copy 2026-11-02): "automatic redaction is not guaranteed". [Environments](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) (copy 2026-12-16): Free has environment secrets and deployment-branch rules for public repositories; silent on a branch's own workflow copy.
- [Roadmap](https://github.blog/news-insights/product-news/whats-coming-to-our-github-actions-2026-security-roadmap/) (updated 2026-03-30): scoped secrets planned, shipped status unread. [Log scanning](https://github.blog/changelog/2026-11-09-secret-scanning-detects-secrets-in-github-actions-workflow-logs/): still an enterprise preview.
- CFTC [release schedule](https://cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm) (copy 2026-12-30) lists December releases 16, 18, 23, 30, none on 25 or 28: no row after 12-21 is due before 12-30. It shows no as-of dates.
- Unread: repository and environment secrets (HTTP 403).
**Feed load:** feeds 2026-12-27 to 12-29: 9,880, 9,872 and 9,888 rows read, 17 new (FRED), ledger 25,698, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` has no content field (queue #15); saved `ledger-2026-12-30.db.gz`, hash verified.
**Registry:** zizmor blanks named, Fit re-read; review by 2027-03-30.
**Doctrine change:** §6 v2.10: guard case matrix; detector coverage read; a roadmap is not a control. Queue #26 amended.
**Cost:** tokens not reported; fetch subagents 92k.

## Day 11 — Keeping pins current (2026-12-31, cycle 2)
**Exercise:** Read the cooldown and tag-date code of Dependabot (`fab0c91`), Renovate (`7415fee`) and GitHub's option docs (`4810584`) from anonymous clones; replayed a weekly grouped route over the two pinned Actions' tags (`chablis/pinsim.py`); audited Renovate's resolved set. Scout 2026-12-30 was current (18 of 47 repos with errors).
**Findings:**
- Gap unchanged: pins checkout v4.4.0, setup-python v5.6.0; newest v7.0.1, v7.1.0. No update-bot config on 28 branches.
- 2026 replay: 7 grouped PRs, 8 bumps at any cooldown 0 to 14 d (A3 guessed ten); median merge delay 4, 5, 11, 18 d after tag date. First PR from today's pins: Monday 2027-01-04.
- Dependabot cooldown covers Actions through `default-days` only (docs table and code agree); default 3 d, not for security updates.
- Its tag date is git's `creatordate`, which the pusher sets (local test: a 2020-01-01 committer date reads 2020-01-01). checkout v7.0.1: tag 2026-07-17, Release 2026-07-20, so 7 d is 4.15 d from the Release. A date-lookup error skips the filter.
- Renovate takes the later of git date and Release date; `minimumReleaseAge` is off by default; a missing timestamp holds the update.
- Renovate 45.60.5 resolved set (596 packages): 0 critical, 1 high (nested node-tar), 4 moderate; control 44.0.0: 19. Its repository-only advisory GHSA-g4qr-hw2h-687r shows in neither the advisory-database search nor `npm audit`.
- Dependabot on standard runners uses no included minutes ([docs](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependabot-on-actions)). Recommendation unchanged: Dependabot (queue #27).
**Feed load:** feed 2026-12-30: 9,914 rows read, 27 new (Treasury 14, FRED 13), ledger 25,725, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` takes no content (queue #15); saved `ledger-2026-12-31.db.gz`, hash verified.
**Registry:** both bots re-read, no score changed; review by 2027-03-31.
**Doctrine change:** §6 v2.11: a cooldown's date source and missing-date behaviour; repository-only advisories.
**Cost:** tokens not reported; no fetch subagents.

## Day 12 — Workflow injection (2027-01-01, cycle 2)
**Exercise:** Re-parsed triggers and script text in all 11 workflow versions on 28 branches; ran zizmor 1.34.0, actionlint 1.7.12 and Scorecard 5.7.0 (`--local`) on them and on 16 fixtures (13 unsafe, 3 safe). Scout 2026-12-31 was current (18 of 47 repos with errors). Second repo: outside session scope, not checked.
**Findings:**
- Unchanged since 2026-11-30: triggers are `push`, `schedule`, `workflow_dispatch` only; `main`'s workflows last changed 2026-11-18; PR #19 is open. zizmor's result on the live files is in the private recon folder (queue #28).
- Fixtures: zizmor 13 of 13 unsafe, 0 of 3 safe; actionlint 5; Scorecard Dangerous-Workflow 5 (four injections, one untrusted checkout). Both miss `github.ref_name`, `github.ref`, `inputs` and `workflow_run.head_branch`; their source lists agree (Scorecard `3db5a7e`, actionlint `914e7df`).
- On the 11 live versions actionlint reports nothing and Dangerous-Workflow scores 10.
- `actions/checkout` v4.4.0 (the pin) and v7.0.1 refuse fork pull request code under `pull_request_target` and `workflow_run` unless `allow-unsafe-pr-checkout: true`. Read, not run.
- `pull_request_target` block: the changelog copy (11-30) says all public repositories; the docs copy (12-02, 20:58 UTC) says evaluate mode, enforcing for repositories already on the default policy. Enforcement unseen. Script-injections page refused, 2 of 2.
- actionlint's `go install` failed (proxy.golang.org unreachable); its release asset, checksum matched, ran.
**Feed load:** feed 2026-12-31: 11,778 rows read, 1,888 new (CFTC 1,865 for Monday 12-28, Treasury 14, FRED 9), ledger 27,613, 0 revised. Failing: SRC-SEC-EDGAR (NVDA HTTP 403, queue #3). `update_file` takes no content (queue #15); saved `ledger-2027-01-01.db.gz`, hash verified.
**Registry:** zizmor Fit 3 re-read, actionlint evidence only, checkout guard noted; no score changed; review by 2027-04-01.
**Doctrine change:** §6 v2.12: coverage measured on a fixture matrix; a clean actionlint or Scorecard result is not evidence of no injection.
**Cost:** tokens not reported; fetch subagents 44k.

## Day 13 — Actions cost (2027-01-02, cycle 2)
**Exercise:** Timed the 174 runs the Actions API lists (2026-11-06 to 2027-01-01), costed each live workflow by step, re-read GitHub's billing terms. Scout 2027-01-01 was current (18 of 47 repos with errors).
**Findings:**
- Scheduled runs, last 30 d: 151 rounded minutes (feed 54, scout 57, morning brief 40); cycle 1: 118. All 174 runs: 272 rounded, 193.9 unrounded; 0 billable ms on the run timed (public repo).
- Scout median 87 s over 47 repos (cycle 1: 64 s over 32): 2 minutes a run; the slowest, 119 s, is 1 s under 3.
- Read/write split (queue #25): 239 minutes per 30 d (cycle 1: 208), 12.0% of a $12 allowance against 7.6% now; assumes 6 s set-up.
- Terms, from `github/docs` source via code search (fetch refused 8 of 8 pages): allowance is "a monetary amount, not a fixed number of minutes"; Free $12, Pro $18, Team $18; jobs round up; Linux 2-core $0.006.
- The split's artifacts use storage: Free 500 MB, default retention 90 days; one night's feed is 4.07 MB, about 366 MB over 90 nights uncompressed.
- Lag: 0 of 30 feeds ready before that day's lesson; last 14 d ran 4.9 to 10.7 h late, against 9 of the 16 before over 11.2 h.
- Unread: self-hosted charge status (cycle 1's "postponed" is STALE).
**Feed load:** feed 2027-01-01: 9,863 rows read, 24 new (Treasury 14, FRED 10), ledger 27,637, 0 revised. Failing: SRC-SEC-EDGAR (HTTP 403, queue #3); SRC-UST-CURVE partial (2027 file HTTP 404). `update_file` takes no content (queue #15); saved `ledger-2027-01-02.db.gz`, hash verified.
**Registry:** no scores; cost section added.
**Doctrine change:** §6 v2.13: cost carries storage and a source date; a refused page has a second route. §10: lag.
**Cost:** tokens not reported; fetch subagents 22.6k, refused.

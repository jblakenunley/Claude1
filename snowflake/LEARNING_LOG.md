# Snowflake — learning log

Newest entry last. Template:

```
## YYYY-MM-DD — Cycle C, Day N: <topic>
**System:** <system worked>
**Finding:** <what the exercise showed — evidence, not opinion>
**Risk:** <what it costs if left>
**Fix:** <smallest change that addresses it>
**Doctrine change:** none | <section and change>
**Sources:** <any external facts used, with links>
```

---

## 2026-11-18 — Cycle 1, Day 1: Personal vs company agents
**System:** all five, from their briefs (only morning-brief is in this repo)
**Finding:** Morning-brief is personal: one reader, his sources, no shared data. opc is company-class by design — built to be installed and operated by a client. ERM is company-class (multi-tenant endpoint records on Salesforce). Dragonwing Signal's inputs are public but its output goes to paying subscribers, so its delivery is company-class even though its retrieval is personal. Chablis is the drift case: built as his personal data-acquisition agent, but its readouts already feed investment theses and could feed Dragonwing or client work — at that point it serves others on data it sourced under personal-agent rules.
**Risk:** Chablis's source licensing, robots/denials handling and audit trail were set for a personal agent. Reusing its output for subscribers or clients without re-review imports personal-grade governance into company-grade delivery.
**Fix:** Tag each Chablis source with permitted use (personal / redistributable) at acquisition time; block anything untagged from leaving the personal class.
**Doctrine change:** §1 — "change of class" made explicit: an agent whose *output* reaches others is company-class for delivery even when retrieval stays personal.
**Sources:** none external.

## 2026-11-19 — Cycle 1, Day 2: The six-stage loop
**System:** morning-brief (`fetch.py`, `render.py`, `TASK.md`, `morning-brief-data.yml`)
**Finding:** Sensing is strong and fixed: sources are pinned in `config.json`; `fetch.py` runs a parser selftest, wraps each source in `safely()`, logs failures to `logs/DATE.txt`, and `validate` range-checks values. Reasoning is the model in TASK.md step 3: headline and verdict from the data file plus NWS wording, news chosen from feed candidates. Planning does not exist as a stage — the plan is the fixed task prompt, so the model never produces one. Coordination exists only system-to-system (the `mb-trigger-*` branch push and polling `mb-data`); no human sees the edition before it reaches his phone, and `check_edition`/`validate` are machine gates, not checkpoints. Acting is render → SendUserFile → PushNotification → archive. Learning is half-built: `record_calls`/`score_calls` score NWS snow calls against the median 24h depth gain at seven SNOTEL stations (NRCS confirms daily values are midnight readings, so the start-of-day assumption holds), but the scores go only to the archive — no step reads them back to qualify the next forecast line. The one working feedback is repeat-avoidance from the last three edition records.
**Risk:** A scorebook nobody consumes costs compute and gives the appearance of learning; a persistent NWS bias would keep reaching print unflagged.
**Fix:** Feed the 14-day hit rate and mean error into the `nws` block that `fetch.py nws` prints for the writer, so the forecast sentence is hedged when recent calls ran high or low. (Design detail is Day 4.)
**Doctrine change:** §2 — assessment is not learning: stage 6 counts only when a later run reads the outcome. Planning may be fixed in the prompt for a single-format pipeline; record that it is.
**Sources:** [NRCS Montana snow survey FAQ — SNOTEL first/end-of-day values are midnight readings, PST](https://www.nrcs.usda.gov/state-offices/montana/montana-snow-survey/frequently-asked-snow-survey-questions-montana)

## 2026-11-20 — Cycle 1, Day 3: Coordination checkpoints
**System:** Chablis (agent file, `DOCTRINE.md` §7–8, ledger schema, handoff queue)
**Finding:** Chablis's only designed stage 4 is the §7 run contract, "state back before any run of size." "Of size" is undefined; the contract is said in the session, not written anywhere (the `pull` table has no contract field); nothing waits for a reply. In interactive runs that is visibility, not a checkpoint. Unattended runs have no human stage 4; the feed's plan is fixed in `feed_config.json` (acceptable per Day 2). The §8 recon authorization is self-recorded and checked by no one. The one checkpoint that does fire unattended is the harness permission prompt, and it fails closed: Day 1's 2 and Day 2's 15 WebFetch calls were refused with no one there to answer (queue #17). Queue `choice` items are a working batched checkpoint, used only for Mac-side work.
**Risk:** A new source, a credentialed pull, a use change (Day 1) or an active recon step can run on a contract no human saw. Any human sight of it is by chance.
**Fix (cheapest checkpoint):** Gate on novelty, not size. Known PUBLIC sources run without stopping. A new source, any CREDENTIALED/LICENSED pull, a personal→redistributable change, or any active recon step: Chablis writes the five-line contract as a `choice` row in `QUEUE.md` (private detail to Drive) and does not pull until the row is closed. No added tokens; Blake answers in the existing `/handoff` batch. Add a `contract` column to `pull` so the plan is kept with the run.
**Doctrine change:** §2 — a checkpoint is a plan a human sees *before* acting with the power to stop it; stating a plan without a pause is visibility. Gate checkpoints on novelty and class, not size.
**Sources:** none external.

## 2026-11-21 — Cycle 1, Day 4: Learning stage
**System:** morning-brief (`fetch.py` `score_calls`, `nws` subcommand; scores on `mb-data`, 2026-11-06 to 11-20)
**Finding:** No system closes the loop on outcomes; morning-brief's only read-back is repeat-avoidance (Day 2). The scorebook has 10 scored NWS calls (target days 11-13 to 11-19): 6 in band, 3 above, 1 below. Midpoint `error_in` averages +0.49 in, but 2.0 in of that 4.9 total comes from *hits*: a "0 to 1 inch" band on a dry day scores +0.5 though NWS was right. Error measured from the band edge is +0.25 in. Lead 0–1 day calls hit 5 of 7; lead 2 calls hit 1 of 3. Two of the three "high" misses are 1-inch calls against a 0 median depth gain, which settling can produce: depth can stay unchanged while new snow falls (avalanche.org). `score_calls` checks depth only, though `swe_in` is in the same records.
**Risk:** Feeding today's numbers to the writer would hedge NWS as running high on a sample where part of the bias is scoring artifact and part may be the gauge.
**Fix (the signal):** `fetch.py nws` prints one TRACK line for the writer: last 14 days' scored calls as in/above/below band, split by lead (0–1 d, 2 d). Score misses from the band edge, not the midpoint. A "high" counts only if median SWE gain is also under 0.1 in. STYLE rule: with ≥10 scored calls and misses ≥3:1 one way, the forecast sentence keeps NWS's band and drops firming words; no score figures print. On today's data it would not fire once the SWE check is applied, unless SWE confirms both 1-inch misses.
**Doctrine change:** §2 — a feedback signal must score the forecast on its own terms, against an observation the gauge can't hide, with a minimum sample before it changes output.
**Sources:** [avalanche.org — snow depth sensor: settling can leave depth unchanged despite new snow](https://avalanche.org/avalanche-encyclopedia/weather/weather-stations/snow-depth-sensor/)

## 2026-11-22 — Cycle 1, Day 5: Data agent: retrieval routing
**System:** morning-brief (`config.json`, `fetch.py run`, `TASK.md` steps 1–3)
**Finding:** Structured, script-retrieved: NRCS SNOTEL CSV (20 stations, two requests, ids pinned with a name guard); NWS point forecasts (22 points, two requests each); NWS alerts (3 points); CAIC zones (one GeoJSON, point-in-polygon); COtrip incidents and planned work (keyed, milepost-matched); Yahoo chart JSON for 12 markets, FRED fallback for the 10-yr only. Unstructured, script-retrieved: 31 RSS/Atom feeds (window-filtered, deduped, 12 per feed cap) and the NWS forecast discussion (sectioned, 900 chars). Unstructured, model-retrieved: playbook registries, resort pages, event links, and the fallback outlet search. Routing is static: every script source is pinned in `config.json`; the only run-time routes are Yahoo→FRED, the forecast-office lookup, Aspen Mountain reusing the summit forecast, the Monday 72h window, and the stale-cache refetch. Judgment applies only downstream (the writer picks stories from candidates). One mixed case carries weight: the snow bands the scorebook grades are regex-parsed from NWS prose (`snow_band`), while the points response the script already holds links `forecastGridData`, where NWS publishes `snowfallAmount` as a quantity.
**Risk:** A wording change NWS makes ("a dusting", "up to 2 inches") returns None, and the call goes unrecorded with no error, so the Day 4 signal thins without anyone seeing it.
**Fix:** Read `snowfallAmount` from `forecastGridData` as the primary snow call (one extra request at the summit point only); keep `snow_band` as the label and the fallback; log when the two disagree by more than one band. The grid field is reported missing at times, so the fallback stays.
**Doctrine change:** §3 — when a source publishes the same value structured and as prose, retrieve the structured form and keep the prose for wording; a parser over prose must log what it fails to parse.
**Sources:** [NWS API — gridpoints (raw forecast grid data)](https://weather-gov.github.io/api/gridpoints); [weather-gov/api #701 — snowfall amounts missing from /gridpoints](https://www.github.com/weather-gov/api/discussions/701)

## 2026-11-23 — Cycle 1, Day 6: Retrieval-time governance
**System:** ERM — not in repo; worked from its briefs (Salesforce package, LWC, Heroku service, multi-tenant). No ERM design doc in repo or Drive.
**Finding:** No written policy says who may see which endpoint records, so enforcement cannot be checked against one. ERM has three retrieval paths, and each one enforces differently. (1) LWC/Apex in the customer org: sharing, FLS and object permissions apply only in user mode. User mode is the default from API 67.0; at 66.0 and earlier the default is system mode, so the package's API version decides this. (2) Agent actions: the agent queries as its assigned running user, not as the person who asked, and Apex or Flow actions in system mode bypass sharing (vendor-blog claim, consistent with the Apex doc). (3) The Heroku service: if it copies records through Heroku Connect, Heroku recommends View All for the integration user and does not support sharing rules as a filter. The Postgres copy then holds every record without the org's sharing, and tenant and user scoping exist only in ERM's own code.
**Risk:** On paths 2 and 3, a user or agent can read endpoint records their own Salesforce access would hide, across tenants on path 3.
**Fix:** Write a one-page access policy (role → record scope → path). Pin the package to API ≥67.0 or declare `WITH USER_MODE` explicitly. Give agent actions a least-privilege running user and no system-mode actions. On Heroku, key every query on tenant id and re-check the caller's record access before returning anything.
**Doctrine change:** §4 — governance holds at every copy and identity. A replica does not inherit its source's sharing model, and an agent's identity is not the asker's.
**Sources:** [Apex access mode](https://developer.salesforce.com/docs/atlas.en-us.apexcode.meta/apexref/apex_classes_enforce_usermode.htm); [Heroku: sharing rules with Connect](https://help.heroku.com/7QQNUDRI/can-i-use-sharing-rules-to-restrict-record-visibility); [Obsidian: securing Agentforce](https://www.obsidiansecurity.com/academy/securing-salesforce-agentforce)

## 2026-11-24 — Cycle 1, Day 7: Output delivery as design
**System:** morning-brief, Chablis (three workflows, `TASK.md` steps 5–6, Chablis Drive save). opc, ERM and Dragonwing Signal have no delivery code in repo or briefs; not assessable.
**Finding:** Eight channels. Handled: the brief's data read (4-min poll, then own build); Chablis's Drive ledger save (11-22 miss back-loaded 11-23). Unhandled: (1–3) all three workflows commit with `git commit … && git push || echo "nothing new"`, so a rejected push prints "nothing new" and the job ends green; `fetch failed`/`feed failed`/`scout failed` are also logged and swallowed. GitHub sends failure notices only for failed runs (to the cron's last editor for schedules), so none of these failures ever notify anyone. (4) `TASK.md` step 5: SendUserFile and PushNotification have no failure branch, and nothing records that delivery happened. (5–6) step 6 archive is non-blocking by design, but its failures go unrecorded, so a missing `editions` record looks the same as a day with no edition. Dragonwing's subscriber delivery is company-class with no documented handling.
**Risk:** A failed data push or a failed send looks the same as a quiet day.
**Fix:** In each workflow, run `git diff --cached --quiet && echo "nothing new" || { git commit -q -m …; git push; }` so a push failure fails the job, and end with `exit 1` when the run's output file is missing (after the log is committed). In `TASK.md`, add `delivered: {file, push}` to the `editions` record and one PushNotification on any send error. Workflow edits go to the handoff queue.
**Doctrine change:** §2 — delivery must fail loudly: "nothing to send" and "send failed" are different exits, and each delivery leaves a record a later run can read.
**Sources:** [GitHub Docs — notifications for workflow runs](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs)

## 2026-11-25 — Cycle 1, Day 8: Accuracy
**System:** morning-brief — US 10-yr cell (`fetch.py market`, `config.json` ^TNX / DGS10, `render.py as_of_text`; archives on `mb-data`, 11-10 to 11-24)
**Finding:** Path: Yahoo chart `^TNX` (Cboe index), `regularMarketPrice` as value, prior trading-day close as base, ÷10 if over 20; FRED `DGS10` only if the Yahoo JSON fails to parse. The 15 archived rows are internally consistent. One is wrong in kind: on Wed 11-11, SIFMA recommended a full U.S. bond-market close, yet the brief printed 4.998, +2 bp, "today". The 11-12 row (+11 bp) is then measured from that holiday print (~5.00), not the last full session's close (4.978, implied from the 11-11 row's change), which would give +13 bp. Nothing checks value or date against an independent source, a calendar or a plausible range; the FRED fallback triggers on broken JSON, not on a wrong number; the row does not record which source served it, and `sources` always says "Yahoo Finance". Yahoo and FRED were unreachable from this sandbox, so the 11-11 bar itself was not re-pulled.
**Risk:** A wrong yield surfaces only if the reader spots it; the archive cannot show it later because source and checks are not recorded.
**Fix:** (1) Add `source` to each market row and to `sources` when FRED serves. (2) `config.json` gets a `bond_holidays` list (SIFMA full closes); for `fmt: yield`, drop bars on those dates before picking last and prev. (3) Plausibility gate: yield outside 0–15 % or |change| over 50 bp → log `implausible` and omit the cell.
**Doctrine change:** §6 — an accuracy check needs a second reference (another source, a calendar, or a range) and a recorded provenance per value; a fallback that fires only on parse failure is availability, not accuracy.
**Sources:** [SIFMA — full close recommendation, Veterans Day, Nov 11, 2026](https://www.sifma.org/news/press-releases/sifma-fixed-income-market-close-recommendation-in-the-u-s-the-u-k-and-japan-for-the-u-s-veterans-day-holiday-2026)

## 2026-11-26 — Cycle 1, Day 9: Efficiency
**System:** morning-brief (`fetch.py` `nws_forecast` and `headlines`, `STYLE.md` slots; `mb-data` news files 11-21 to 11-25, data file 11-25)
**Finding:** The 11-25 run made 97 fetches. 22 are `/points` lookups that only resolve each point's forecast URL. NWS says point mappings "don't change very often" and can be cached, yet they rerun daily. The news side keeps 239–266 candidates a day (51–73 KB). `headlines` prints all of them to the writer, about 29 KB, roughly 7k tokens at 4 chars/token (an estimate; the runtime reports no counts). A weekday edition fills at most about 38 story slots, so roughly 85% of what the writer reads goes unused. The pool is also skewed against the slots. `world` has 48 candidates for 3–4 slots. `longread` has 33–34 for one weekday slot. `companies` has 3–9 for 3–4 slots and `financials` 4–9 for 2–3. The thin sections are the ones the writer has to fill by web search — the costliest path. Mountains, SNOTEL and markets are used as fetched.
**Risk:** About 5k tokens of unread headlines every day, 22 redundant requests, and paid search calls for the sections the feeds don't cover.
**Fix:** (1) Cache `/points` → forecast URL in `config.json` and refetch only on a 404 or a weekly check. (2) `headlines` prints newest first, capped per hint at 3× the section maximum. On 11-21 to 11-25 data that keeps 103–112 lines (~12.5 KB), a cut of about 57%. (3) Add one or two free feeds tagged `companies`/`financials` and drop one `world` feed.
**Doctrine change:** §4 — efficiency is measured against what the output consumes: retrieve and show the model in proportion to slots, and treat a thin pool that forces search as waste too.
**Sources:** [NWS API FAQ — /points results can be cached](https://weather-gov.github.io/api/general-faqs)

## 2026-11-27 — Cycle 1, Day 10: Text-to-SQL
**System:** ERM — not in repo; assessed from its briefs (Salesforce package, LWC, Heroku service, multi-tenant) and Day 6. No ERM schema or question set exists in repo, so accuracy could not be measured.
**Finding:** Raw-schema generation does not hold on enterprise schemas. On Spider 2.0, o1-preview solved 17.1% of tasks and GPT-4o 10.1%, against GPT-4o's 86.6% on Spider 1.0. Agent systems now score 76.23 (Lite) and 96.70 (Snow) on the leaderboards. The approaches in use add layers around the model: a semantic model of named measures, filters and joins; a verified-query repository the model reuses when a question matches (the API reports which one); and retrieval of literal values. Snowflake claims 90%+ with a semantic model against 51% for single-prompt GPT-4o. That is its own 150-question set, so it is a vendor claim (§10). Salesforce's semantic layer (Tableau Semantics on Data 360) says access policies are embedded in its definitions, but its page does not say whether agent queries honor record sharing. For ERM, the open risk is the Heroku path. Free SQL over the Postgres copy holds every tenant's records with no sharing (Day 6), so one wrong or missing WHERE clause leaks another tenant's data.
**Risk:** Wrong answers stated as fact, plus cross-tenant reads, both from one generated query.
**Fix:** No free text-to-SQL in ERM v1. Put a small semantic layer in front (endpoint, tenant, status, the metrics users actually ask for) with 20–30 verified queries. Code, not the model, adds the tenant id and caller scope to every query. Score it against a held-out set of real ERM questions before any user sees it (Day 13).
**Doctrine change:** §3 — text-to-SQL is admissible only through a semantic layer with verified queries, scored on the system's own questions. Scope predicates are code-injected, never model-written.
**Sources:** [Spider 2.0](https://spider2-sql.github.io/); [Snowflake — Cortex Analyst accuracy](https://www.snowflake.com/engineering-blog/cortex-analyst-text-to-sql-accuracy-bi/); [Snowflake — verified query repository](https://docs.snowflake.com/en/user-guide/views-semantic/verified-query-repository); [Salesforce — semantic layer for agents](https://www.salesforce.com/blog/semantic-layer-ai-agents-data-360/)

## 2026-11-28 — Cycle 1, Day 11: Unstructured prep
**System:** Dragonwing Signal — its locked architecture spec and seed record workbook (private Drive; specifics stay there). No pipeline code exists yet.
**Finding:** Every source snapshot is a citation only, with no stored copy and no hash. Over half have no document date, and several have no publisher or source class. The seed claims were extracted by hand from the published issue, not from the sources. No claim records where its text sits in the source. The spec derives claim IDs from snapshot hash, extractor version and text span, so no ID can be computed yet. Chunking is not specified. The spec versions the normalizer, extractor and embedding model, but not the chunker, and the semantic index has no unit or locator. The change-detection normalizer is written for web pages, but most sources are filings, call transcripts, PDF product briefs and lifecycle tables. External evidence on chunking: Chroma found a 200-token recursive split with no overlap does well, and overlap lowers IoU. Vectara found semantic chunking's cost "not justified by consistent performance gains." EDGAR serves filing values as XBRL JSON with no key.
**Risk:** The planned extraction step has no source text to run on. Claims cannot be re-checked against their source, and the IDs that are meant to prevent duplicates cannot be computed.
**Fix:** (1) Capture every snapshot with its hash, document date, publisher and class before extraction. (2) Add a versioned chunker that splits on structure (filing item, speaker turn, whole table), then 200 tokens with no overlap. Each chunk carries snapshot ID, offsets and section. (3) Give every claim a span locator. (4) Take filed totals from XBRL, not from prose. Raise this as a new decision record, since the spec is locked.
**Doctrine change:** §3 — unstructured prep is a versioned derivation; see Amendments.
**Sources:** [Chroma — evaluating chunking](https://www.trychroma.com/research/evaluating-chunking); [Vectara — is semantic chunking worth it](https://arxiv.org/html/2410.13070v1); [SEC EDGAR APIs](https://www.sec.gov/page/sec-api-documentation)

## 2026-11-29 — Cycle 1, Day 12: Guardrails
**System:** Chablis (`DOCTRINE.md` §2, §8, §10; `ledger/schema.sql`; `feed.py`, `scout.py`)
**Finding:** Robots: doctrine says read `robots.txt` once per host and honor it, but no code fetches it, `robots_checked_at` is nullable, and status handling is unstated. RFC 9309: 4xx means the crawler MAY access; 5xx or unreachable means MUST assume complete disallow; cache at most 24 h; rules "are not a form of access authorization", so a robots allow does not clear a site's terms. Today's sources are all APIs, so the gap is latent. Licensing: `license` is required only for LICENSED; PUBLIC rows need no terms line. The Yahoo terms live as a string in `feed.py`, not the ledger. Day 1's permitted-use tag was never built. PII: neither doctrine has a personal-data rule, yet Chablis verifies people's records. Public data is not exempt where GDPR applies: a Polish firm was fined about €220,000 for scraping public business registers without Article 14 notice (due within one month). The EDPB (October 2026) advises avoiding sites that block scraping by robots.txt or CAPTCHA. Denials (403, terms refusal) land in `deadletter` with ordinary errors.
**Risk:** A source enters with no recorded right to use it, and personal data enters with no rule at all.
**Fix:** Policy v1, enforced at `source` insert. (1) `terms_ref` and `permitted_use` (personal / internal / redistributable) required for every class. (2) Non-API hosts: `robots.txt` fetched, RFC status rules, 24 h cache, verdict stored. (3) `contains_personal`: if yes, record purpose and retention, keep it out of the public lane, and log a notice decision for any EU subject. (4) Denials go to their own table, never retried. Schema change is for Chablis's owner.
**Doctrine change:** §6 — see Amendments.
**Sources:** [RFC 9309](https://datatracker.ietf.org/doc/html/rfc9309); [Inside Privacy — Polish Art. 14 fine](https://www.insideprivacy.com/data-privacy/polish-supervisory-authority-issues-gdpr-fine-for-data-scraping-without-informing-individuals/); [EDPB — web scraping at a glance](https://www.edpb.europa.eu/system/files/2026-10/edpb_guidelines-at-a-glance_ai-scraping_en.pdf)

## 2026-11-30 — Cycle 1, Day 13: Evaluation
**System:** morning-brief (`render.py check_edition`, `fetch.py validate`, `STYLE.md`, `TASK.md`; `samples/` 11-06)
**Finding:** Today's gates test form only: word counts, units, banned words, paywalled hosts, item counts. Run on the 11-06 sample, they caught one fault (verdict 33 words). They missed two that STYLE.md forbids: three URLs fill six slots across sections (one Yahoo page in markets, US, companies and financials), and the headline's "8 inches" is not in that day's data file (it is 11-05's). Ten-item set, graded on the edition (the outcome), code first:
1. `check_edition` returns nothing. 2. No URL in two sections. 3. Every page-1 number appears in today's data file, the last two data files, or the NWS wording. 4. NWS snow bands match `fetch.py nws` text exactly; none summed. 5. An active Aspen-area NWS alert puts the alert in the headline. 6. Every story is dated inside its window (24 h; 72 h Monday; 7 days science/long read). 7. No URL from the last three editions. 8. Every link returns 200 on render day. 9. Every event falls in the next seven days, and its FREE label matches its page (model grader). 10. The lead story ranks with the day's top two FT/Times subjects (model grader, calibrated weekly against Blake's mark).
Items 1–8 block delivery; 9–10 score the archive. Report a 14-day pass rate per item. Seed new items from every edition he corrects.
**Risk:** An edition can pass every gate and still print a stale number or one story three times.
**Fix:** Add items 2–4 and 7 to `check_edition` (data file and last three edition records as inputs), make the 11-06 sample a regression case, and write `factcheck` as item results.
**Doctrine change:** §6 — see Amendments.
**Sources:** [Anthropic — Demystifying evals for AI agents (Jan 2026)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)

## 2026-12-01 — Cycle 1, Day 14: Observability
**System:** morning-brief (`morning-brief-data.yml` run history via the Actions API, `mb-data` logs and data files 11-06 to 11-30, the playbook `editions` records)
**Finding:** Every data run is green with "0 validation issues"; three faults went unflagged. (1) No consumer. The last edition record is 11-17, and the last `mb-trigger-*` push run is 11-17 (the edition task has been disabled since that day). Since then the workflow ran 13 times, about 97 fetches each, for no edition; nothing reconciles production with consumption. (2) The backup is never on time. The 4:30am cron (11:30 UTC) started between 16:55 and 00:11 UTC on every scheduled run, 5.4 to 12.7 hours late. Always after the 5:33am edition, so it never served a paper. GitHub says scheduled runs can be delayed under load. (3) A dead source reads as health. RSS The TRADE failed on every run checked from 11-11 to 11-30, but the log shows it only as "96/97 fetches ok".
**Minimum signal:** a check that sits outside the pipeline, plus four numbers: edition record present by 06:30 MT; age of the data at render time (≤ 2 h); per-source consecutive failures (alert at 3); weekday story count against its 14-day median (alert below 70%).
**Risk:** The owner learns the paper stopped, or ran on stale data, only by noticing it himself.
**Fix:** A watchdog step at 06:30 MT that reads `editions/TODAY` and `mb-data` and fails loudly when any signal trips. Pause the cron, or move it to 05:15 MT, while the edition task is off.
**Doctrine change:** §6 — see Amendments.
**Sources:** [GitHub Actions API, workflow runs](https://docs.github.com/en/rest/actions/workflow-runs); [GitHub community — no assurance on scheduled jobs](https://github.com/orgs/community/discussions/27130)

## 2026-12-02 — Cycle 1, Day 15: Human handoff
**System:** Chablis (`DOCTRINE.md` §2–3, §5, §7; `.claude/agents/chablis.md`; `ledger/schema.sql`; `feed.py cmd_run`; `.claude/handoff/QUEUE.md`)
**Finding:** Chablis names uncertainty but gives it nowhere to go. (1) §3 holds a circumstantial entity match "with a recorded confidence", but the schema has no confidence column and no held state. `quarantine` and `deadletter` carry a reason, with no target, owner or resolved date. (2) "Escalate" in the agent file means sonnet to opus, a model step, not a person. An out-of-scope target is "reported" to no one. (3) No failure ceiling: §5 sets two routes as a floor, and `cmd_run` returns 0 whatever its sources did (the Treasury 404 on 12-02 ended green, queue #29). (4) The one human channel, the handoff queue, is a sink: 29 open items, 0 done since 11-18, 10 of them waiting on Blake's choice, with no age shown. OpenAI's guide names two triggers: exceeding failure thresholds, and actions that are "sensitive, irreversible, or have high stakes". Anthropic's adds pausing "when encountering blockers".
**Triggers and targets (v1):** identity unresolved after an identifier check → held, Blake (his knowledge outranks the record); access class unclear, new credential, terms or personal data unrecorded → Blake, choice; source fails 3 runs running, or both routes fail → Claude Code queue, never Blake; overwrite of curated rows or schema change → stop, opus review, then the owner; two sources disagree → one finding to Blake.
**Risk:** Doubt is resolved by silence: a held match ages out, a dead source looks healthy, a question waits unseen.
**Fix:** A `hold` table (trigger, target, opened, resolved, resolution); `cmd_run` exits non-zero on a source that loaded the day before; the queue shows each item's age, and Blake's choices go to him batched, oldest first.
**Doctrine change:** §6 — see Amendments.
**Sources:** [OpenAI — A practical guide to building agents](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf); [Anthropic — Building effective agents](https://www.anthropic.com/research/building-effective-agents)

## 2026-12-03 — Cycle 1, Day 16: Explainability
**System:** Dragonwing Signal — its locked architecture spec and seed record workbook (private Drive; specifics stay there). No pipeline code exists yet.
**Finding:** Findings already list the records they rest on, their scope and an approval slot, and rendered text maps back to its finding. The reasoning path is missing. (1) Dependency links carry no role: nothing says whether a record supports the finding, qualifies it, or is the checked-absent record the finding reports. The spec's gate on checked-absent evidence needs that role, so code cannot decide it. (2) No warrant: derived figures and "not X but Y" corrections show no step from the cited records. (3) The stability test the spec requires is blank on every seeded finding. (4) Some findings rest on no records, and none is approved yet. (5) Only negatives name what would overturn them, and the challenger agent's objections leave no citable record. W3C PROV-O already models a role on each derivation (`qualifiedDerivation`, `hadRole`). Toulmin's argument model names the parts: claim, grounds, warrant, qualifier, rebuttal.
**Rationale block (v1), one per finding:** claim (as rendered); grounds (record IDs, each with a role: supports, qualifies, reports-absence, testimony); warrant (one sentence; any figure computed by code from named records); qualifier (weakest evidence tier among the grounds, plus scope); rebuttal (what would overturn it, positives included, and any unresolved challenger objection by record ID); stability (two later source classes, or "not run"); derivation version and approval.
**Risk:** Readers see what a finding cites, not why it follows, and a role-dependent gate cannot run.
**Fix:** Add a role to each dependency link and warrant, qualifier and rebuttal fields to findings; the checker flags a blank warrant or stability test. Raise it as a new decision record, since the spec is locked.
**Doctrine change:** §6 — see Amendments.
**Sources:** [W3C PROV-O](https://www.w3.org/TR/prov-o/); [Toulmin model of argumentation (UTSA)](https://www.utsa.edu/twc/documents/Toulmin_Model_of_Argumentation.pdf)

## 2026-12-04 — Cycle 1, Day 17: Accuracy tolerance
**System:** all five (morning-brief and Chablis from this repo; ERM, opc and Dragonwing Signal from their briefs and earlier entries)
**Finding:** No system records an accuracy bar, and a single rating per system does not hold: each mixes tolerant outputs with zero-tolerance ones. Scale 1 (claims: partial, fast, appealable) to 5 (fiduciary: none tolerated).
- morning-brief: 2 overall (one reader who corrects it). NWS alerts and snow bands: 5, exact source wording (Day 13 item 4).
- Chablis: 4. A wrong identity match, or a figure feeding a thesis, misleads the owner's own decisions; a match is held, not guessed (Day 15).
- Dragonwing Signal: 4 to paying readers. If it comments on securities, the publisher's exclusion covers "bona fide" ("genuine", "disinterested commentary") publications "of general and regular circulation"; individualized advice is outside it. So: approved rationale block per claim (Day 16), fixed cadence, no per-reader tailoring. Not legal advice; a close call goes to counsel.
- ERM: record content 3 (operational, correctable by the tenant); access scope 5 (a cross-tenant record is a breach, not an error, Day 6).
- opc: no bar of its own; it inherits each client's domain, so the bar must be set at install.
NIST AI RMF does not prescribe tolerance: it is "highly contextual", set by the owner, law and sector norms.
**Risk:** One system-level bar is either too loose for its exact fields or too costly for the rest, and no gate can read an unwritten bar.
**Fix:** A per-output tolerance table in each system's config (output, rating, bar, gate, human step). opc's installer refuses to run until the client fills its table.
**Doctrine change:** §7 — see Amendments.
**Sources:** [Lowe v. SEC, 472 U.S. 181 (1985)](https://www.law.cornell.edu/supremecourt/text/472/181); [NIST AI RMF 1.0 — Framing risk](https://airc.nist.gov/AI_RMF_Knowledge_Base/AI_RMF/Foundational_Information/1-sec-risk)

## 2026-12-05 — Cycle 1, Day 18: Scalability
**System:** opc, worked from this repo as its reference instance (`ORG.md`, `CONTRACTS.md`, handoff queue, workflows, git history). No separate opc code exists.
**Finding:** Compute is not the first limit; people and shared files are.
1. **Anchor.** 6 agents and 7 skills, every anchor Blake. The queue holds 30 open items, 1 done in 18 days, 12 waiting on his choice. At 10 agents his decisions cap throughput; at 10 clients there is no other anchor.
2. **One branch, many writers.** Both lessons push straight to `main` with one rebase retry; 38 of 49 commits since 11-18 are agent commits. Ten scheduled writers turn that retry into lost runs.
3. **No tenant key.** One public repo, one queue, one Drive folder, one ledger. Queue rows, contracts and `ORG.md` have no client field. The ledger already exceeded the Drive connector's per-call cap at 13.8k rows (queue #15); ten clients' data cannot ride that route.
4. **Cost multiplies by copy.** Agents use about 4× a chat's tokens, multi-agent systems about 15×. Copying 10 agents with daily lessons into 10 clients is 100 sessions a day; learning shared once is 10.
5. **Runner ceiling.** GitHub Free allows 20 concurrent hosted jobs per account, and this repo's schedules already start 5–13 h late (Day 14).
**Risk:** One inbox and one branch become the outage.
**Fix:** Split shared (doctrine, agent definitions, lessons) from per-client (private repo or folder, data, queue, contracts, anchor, schedules). Add client and age columns to the queue. Each writer appends to its own path, or lands through a PR with a lock. An agent is added only with an anchor who has capacity.
**Doctrine change:** §5 — see Amendments.
**Sources:** [Anthropic — How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system); [GitHub Docs — Actions limits](https://docs.github.com/en/actions/reference/limits)

## 2026-12-06 — Cycle 1, Day 19: Flexibility
**System:** morning-brief, Chablis and opc from this repo (`fetch.py`, `render.py`, `TASK.md`, workflows, `.claude/agents`, skills). ERM and Dragonwing Signal have no code here; not assessed.
**Finding:** The deterministic layers already pass a model swap; the model layer and its state do not.
1. **Code is vendor-free.** `fetch.py` is stdlib Python; `scout.py` and the feed run "No model". No workflow calls a model API.
2. **Aliases, not IDs.** All six agent files set `model:` to an alias (opus ×3, sonnet ×3). Claude Code says aliases "update over time"; a release changes every agent's model on the same day, with no eval run.
3. **The edition prompt is harness-bound.** `TASK.md` names Claude-only tools (ToolSearch, ArtifactData, SendUserFile, PushNotification, Artifact publish). Its registries and edition records live in a claude.ai artifact store reachable only through ArtifactData. Swapping vendors loses the memory, not just the prompt.
4. **Graders are model-specific.** Day 13 items 9–10 are model graders calibrated on one model; a swap voids the calibration.
5. **Planned API workflow (queue #9).** Anthropic gives "at least 60 days' notice" before retirement, and requests to a retired model fail (404). An unpinned or unwatched ID ends the lesson silently.
**Risk:** The model changes under a green run, and the edition's history cannot leave its vendor.
**Fix:** Pin full model IDs in agent files and any API workflow; change them deliberately after re-running the Day 13 eval set. Export `editions` and registries daily to `mb-data` as JSON. List each prompt's harness tool names in a manifest so a port knows what to replace.
**Doctrine change:** §8 — see Amendments.
**Sources:** [Claude Code — Model configuration](https://code.claude.com/docs/en/model-config); [Anthropic — Model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)

## 2026-12-07 — Cycle 1, Day 20: Security and compliance
**System:** this repo's three workflows and the repo settings a cloud session can read.
**Finding:** Secret handling is designed in. Access scope and the supply chain are not.
1. **Pinning is uneven.** Both Chablis workflows pin actions to full commit SHAs. `morning-brief-data`, the only workflow that holds a third-party secret, uses `@v4`/`@v5` tags. GitHub: a full SHA is "the only way to use an action as an immutable release."
2. **A write token sits beside network-parsing code.** Every workflow declares `contents: write` for the whole job. Each persists the token on the checkout it later pushes from, while scripts parse outside responses. `morning-brief-data` persists it on both checkouts. `chablis-scout` also passes the token to `scout.py`, which only reads public APIs.
3. **Committed logs are not masked.** Runner masking covers Actions logs, not files pushed to a public branch, and GitHub says redaction "is not guaranteed". `fetch.py` strips `apiKey=` from logged URLs, and a pre-commit grep looks for the raw key. Neither catches an encoded key; `validate` passes if `***` appears anywhere.
4. **No gate on `main`.** It is unprotected and has no rulesets. Agents wrote 49 of the 53 commits since 11-18.
5. **Not verifiable from here.** The Actions settings, the secrets list and the secret-scanning state returned 403 or null. Queue #26 holds the private remediation note.
**Risk:** A moved tag or a compromised dependency runs with a write token and the CDOT key. Nothing reviews what reaches `main`.
**Fix:** Split each workflow into a fetch job (`contents: read`, `persist-credentials: false`, output handed over as an artifact) and a commit job (write, no network parsing). SHA-pin `morning-brief-data` and add Dependabot for `github-actions`. Make the leak guard key-specific, not `***`-tolerant. Fold this into #26.
**Doctrine change:** §6 — see Amendments.
**Sources:** [GitHub Docs — Secure use reference](https://docs.github.com/en/enterprise-server@3.21/actions/reference/security/secure-use); [actions/checkout README](https://github.com/actions/checkout)

## 2026-12-08 — Cycle 1, Day 21: Rollout readiness
**System:** ERM as an AgentExchange offering. No ERM design doc, schema or code in repo or Drive; worked from its briefs and Days 6, 10 and 17.
**Finding:** No rollout item passes yet, and the marketplace's own review is the first gate.
1. **Foundation.** Listing a managed package requires passing security review. ERM has an external service, so the review needs a Managed–Released package, Lightning Ready, a Checkmarx report, DAST scans of the Heroku endpoints with credentials, and information-security policies. None exist. Est. 1–2 + 3–4 weeks. The Day 6 and Day 10 fixes (access policy, user mode, scoped queries) are still open.
2. **Goal.** The positioning is written. A use case with a success measure is not.
3. **Leadership purpose.** For a vendor: the listing and buyer docs. Not drafted.
4. **Change management.** Review requires user docs; ERM has none, and no feedback channel.
5. **Governance.** The Agentforce rules constrain design: "Integrations with third-party LLM services… aren't allowed"; "Don't log Agentforce prompts or responses"; actions enforce CRUD, FLS and sharing; record IDs are never user input; confirmation comes before data changes. Service-agent actions run as the agent (Day 6). Re-reviews are risk-based, carry a fee and give about 60 days to fix. Nothing watches rule changes.
**Risk:** If the Heroku service calls an outside model, or if the observability plan logs prompts (Day 14), the review fails after the build. Rework then costs at least one 2–3-week retest cycle.
**Fix:** Run the review checklist at design time. Keep model calls inside the Salesforce trust layer. Observe outcomes and counts, not prompt text. Add DAST to the Heroku CI. Pin a monthly diff of the ISV security pages into the queue.
**Doctrine change:** §8 — see Amendments.
**Sources:** [How the security review works](https://developer.salesforce.com/docs/platform/isvforce/guide/security-review-how-it-works.html); [Required materials](https://developer.salesforce.com/docs/platform/isvforce/guide/security-review-required-materials.html); [Periodic re-reviews](https://developer.salesforce.com/docs/platform/isvforce/guide/security-review-periodic-reviews.html); [Secure Agentforce actions](https://developer.salesforce.com/docs/platform/isvforce/guide/secure-agentforce-actions.html)

## 2026-12-09 — Cycle 1, Day 22: Token and compute cost
**System:** morning-brief (`morning-brief-data.yml`, `TASK.md`, the scheduled task's settings and run history, Actions run history).
**Finding:** The compute side costs nothing. The model side has never been measured.
1. **Actions: $0.** Runs last 28–98 s and bill as 1 min each, but standard runners are free in public repos.
2. **Model: no record.** The writer runs Opus 5.5 as a scheduled session on plan usage. No step logs tokens, turns, searches or fetch subagents. Wall time: 17–22 min a run.
3. **Shadow line at API list price** (an estimate, not a measurement): cost = turns × context × cache-read rate + new context × cache-write rate + output × output rate + searches × $0.01. Inputs from repo sizes (headlines 7k tokens, data 6k, TASK and STYLE 2k, harness prompt about 40k); 25–50 turns at 55–90k context; 12–30k output. Opus 5.5 ($4 in, $5/$8 cache writes, $0.20 hits, $20 out): **$1.00–3.10 a run, $29–93 a month.** Sonnet 5.5: $0.48–1.60. Cache reads and writes are 60–70% of the line; the documents read are a small share.
4. **No consumer since 11-17.** Both cloud Brief tasks are disabled, and no `mb-trigger-*` push has come since 11-17. The data job has run 22 times since then with no fresh-fetch request; its scheduled start lagged 5.5–21.7 h. A desktop-local task, if one exists, is not visible from here.
**Risk:** An API move (queue #9) or a model change gets priced from a guess. A system with no consumer looks healthy.
**Fix:** End each model run by writing `usage {model, turns, input, cache_write, cache_read, output, searches, subagents, minutes}` to the edition record, priced from a dated price table in config. Reconcile `mb-data` commits against edition records every day (Day 14).
**Doctrine change:** §4. See Amendments.
**Sources:** [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing); [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions); [Actions runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing)

## 2026-12-10 — Cycle 1, Day 23: Model-tier routing
**System:** the four enabled scheduled tasks and three paused ones (settings read via the task list), morning-brief `TASK.md`, Chablis doctrine §9, `docs/COLLEAGUE_AGENTS_DESIGN.md`.
**Finding:** Tiers are set per task, never per step. The design doc's Haiku tier is unused.
1. **Six of seven tasks pin Opus 5.5 for the whole run.** Only the Chablis lesson runs Sonnet. No task uses Haiku, though the design doc assigns it "scheduled, settled jobs".
2. **Frontier steps are few.** Ones with no deterministic check: the brief's news choice and wording; two private drafting tasks' claim-to-source mapping, trace check and evidence extraction; lesson synthesis.
3. **Most turns are mechanical.** Git polling, feed paging, ledger load, artifact writes, link date checks, date and eligibility filters. Each output can be checked by code or by the step after it. All run at Opus prices.
4. **"Named escalations" are unnamed.** Chablis §9 says "opus only on named escalations". No list exists.
5. **Price gap.** Per MTok, input/output: Opus 5.5 $4/$20, Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50 (prompts up to 100k). Anthropic: "Haiku 5.5 suits high-volume and latency-sensitive work with checkable outputs". It says to compare models "on cost per completed task, not per token".
**Risk:** Mechanical turns dominate turn counts, and the Day 22 shadow line puts cache reads and writes per turn at 60–70% of cost. A per-task tier therefore pays frontier rates on the bulk of the run. Opus left as the default hides which steps actually need it.
**Fix:** Tag every step in each task prompt `frontier` or `checkable`. Move checkable steps to code, or to a Sonnet or Haiku subagent. Write the Chablis escalation list. Before any tier change, run the system's eval set and compare cost per completed run (Day 19, §8).
**Doctrine change:** §5. See Amendments.
**Sources:** [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing); [Optimizing for cost and intelligence](https://platform.claude.com/docs/en/about-claude/models/optimizing-for-cost-and-intelligence); [Anthropic — Building effective agents](https://www.anthropic.com/research/building-effective-agents)

## 2026-12-11 — Cycle 1, Day 24: Prompt injection
**System:** Chablis (agent definition, `scout.py`, `issues.py`, `upkeep.py`, `feed.py`), the handoff queue and `/handoff`.
**Finding:** Outside text reaches Chablis by two lanes. Only the coded lane has a boundary.
1. **Coded lane.** Scripts reduce outside repos to counts, dates and scores before a model reads them. Five free-text fields survive verbatim: release tags, Scorecard check names, git author names, CFTC/SEC labels, error strings.
2. **Model lane.** Sourcing, vetting and recon read pages and READMEs into a Sonnet session that also holds Bash, Write and a direct push to public `main`. Add ledger or recon data and that is the full lethal trifecta. WebFetch's separate summarizing call lowers the risk; Anthropic: "no system is completely immune".
3. **Escalation path.** Any cloud session can append to `QUEUE.md`. `/handoff` runs each row on the Mac with `gh` (workflow scope), Chrome signed in as Blake, the keychain and open network, and checks no row's origin. A page read in lane 2 can write a task for the Mac.
**Risk:** One injected page could push to public `main` or queue a Mac task that edits a workflow or secret. OWASP: no fool-proof prevention is known.
**Fix:** (a) Validate the five fields against patterns in code. (b) A run that read outside text writes proposals to a file; it does not push or queue in that run. (c) `/handoff` traces each new row to its commit, and puts rows touching workflows, secrets or sign-ins into its one opening question.
**Doctrine change:** §6. See Amendments.
**Sources:** [OWASP LLM01:2025](https://genai.owasp.org/llmrisk/llm01-prompt-injection/); [Willison — The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/); [Claude Code — Security](https://code.claude.com/docs/en/security)

## 2026-12-12 — Cycle 1, Day 25: Evidence freshness
**System:** morning-brief (`fetch.py`, `TASK.md`, `config.json`) 26 `mb-data` files (11-15 to 12-11), against the Chablis TTL classes.
**Finding:** Sources carry times. Only one is aged, and nothing gates on age.
1. **Classes.** realtime: roads, alerts, markets, forecast. signal: news, avalanche. structural: resort status, registries.
2. **Stamps.** NWS keeps issue times; SNOTEL must match the paper date; markets keep `as_of`; news is windowed (26 h, 72 h Mondays, `window_days`). CAIC keeps no time. Roads carry fetch time, not the record's.
3. **Only NWS is aged.** Past `STALE_H = 12` it refetches once, then uses a still-stale forecast anyway. `nws_age_h` (0.3–6.1 h observed) goes to the archive only. `validate` checks no age.
4. **Horizons drift.** 24 of 26 files were generated after 11:00 MT on their paper date, latest 21:32. Evening runs mix next-day `as_of` quotes (Asia, crypto) with the US session; no rule names the expected session.
5. **Absence reads as current.** `TASK.md` carries `resort_status` forward with no expiry. A route with no matched record prints "GO, Open, no incidents reported". `roadConditions` is parsed but never requested.
6. **Refetch is a cache-bust** (`?units=us`). NWS asks clients not to cache-bust; it serves Cache-Control and Last-Modified.
**Risk:** A stale or missing value prints as current. The writer cannot tell a 2-hour forecast from a 20-hour one.
**Fix:** Give each block in `config.json` a class and a max age at print time: roads 2 h, alerts by `expires`, forecast 12 h, markets the last expected session, avalanche the product's validity, resort status 7 d. Stamp blocks with the source's time. `validate` drops expired blocks; the paper prints "no report", not GO. Revalidate NWS by Last-Modified.
**Doctrine change:** §9, freshness now covered. See Amendments.
**Sources:** [NWS API — General FAQs](https://weather-gov.github.io/api/general-faqs); Chablis `DOCTRINE.md` §4

## 2026-12-13 — Cycle 1, Day 26: LLM failure classes
**System:** Snowflake's Day 22 entry (cost) and the entries after it, re-checked against `morning-brief-data.yml` push runs and `mb-data` commits.
**Finding:** Four of the seven classes appear. Each line cited its route; the faults are in the headings and in later reuse.
1. **Class 2, scope blindness.** Item 4 is headed "No consumer since 11-17". The evidence covered two channels: the cloud Brief tasks and `mb-trigger-*` pushes. The body names a blind spot (desktop tasks); the heading and Risk line drop it.
2. **Class 5, stale derived finding.** Two `mb-trigger-*` pushes from the owner's account (12-11, 01:58 and 02:01 UTC) ran fresh fetches for 12-10. As worded, item 4 is now false. Day 25, written after them, did not re-derive it. No forward edge links a finding to the entries that use it.
3. **Class 4, replacement.** Day 23's Risk line reasons from Day 22's "60–70%" cache share. It keeps "shadow line" but drops "an estimate, not a measurement".
4. **Class 7, inward-looking.** The shadow line is built from the agent's own guesses at turns and context. Nothing measured checks it.
5. **Classes 1, 3, 6: none found.** No entry carries a review date, so nothing is locked, and nothing is scheduled for re-check.
**Risk:** A dated negative becomes a standing fact, and an estimate becomes an input. Both then drive amendments.
**Fix:** Every negative states its route, a review date and the record that would overturn it. Every figure carries a basis (measured, estimate, recall) that travels with any quote. Correct Day 22 item 4 in the Day 29 revision.
**Doctrine change:** §9, LLM failure classes now covered. See Amendments.
**Sources:** register doctrine (seven failure classes; private); Actions run history, `morning-brief-data.yml`; `mb-data` commits of 2026-12-11.

## 2026-12-14 — Cycle 1, Day 27: Orchestration patterns
**System:** opc via this repo (`CLAUDE.md`, seven skill descriptions, `ORG.md`, `reviewer.md`).
**Finding:** opc already runs three patterns. Only one carries a label.
1. **Routing is the backbone.** The main session picks a skill by matching its description. Nothing settles a tie. A platform recommendation for a named client matches `exec-memo` ("recommend", "platform or stack choice") and `client-advisory` ("named client"). Neither file says which one wins.
2. **The panel is parallelization, not orchestrator-worker.** Its subtasks are fixed in advance (two vendor lenses, then the main session adds the no-new-platform option). Anthropic defines orchestrator-worker as subtasks "determined by the orchestrator based on the specific input".
3. **The reviewer evaluates once and does not loop.** It has written criteria, which is the condition Anthropic gives for evaluator-optimizer. It still runs "once per deliverable", so nothing re-checks the fixes it asks for.
4. **Orchestrator-worker fits opc poorly.** Client work is sequential and shares one context. Anthropic reports that multi-agent runs use about 15× a chat's tokens (reported, not measured here) and fit poorly where agents must share context or depend on each other.
**Pick:** routing with fixed workflows. Add one bounded evaluator pass. Use orchestrator-worker only as a named escalation for broad parallel research (ecosystem scans).
**Risk:** A misroute applies the wrong deliverable rules without any sign. A fix the reviewer asked for can ship unchecked.
**Fix:** Write a precedence rule into `CLAUDE.md`: a named client goes to `client-advisory`, which calls `exec-memo` for the memo. The reviewer re-checks only the items it flagged, at most once more, then passes them to Blake. Name each lane's pattern in `ORG.md`.
**Doctrine change:** §5. Orchestration patterns are now covered. See Amendments.
**Sources:** [Anthropic — Building effective agents](https://www.anthropic.com/engineering/building-effective-agents); [Anthropic — How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)

## 2026-12-15 — Cycle 1, Day 28: Platform comparison
**System:** ERM (from its brief). Agentforce + Data 360 vs Snowflake Cortex Agents; vendor docs read 12-14/15. All figures published, not measured.
**Finding:** Different billing units, no request-time spend stop on either side, and permissive governance defaults on both.
1. **Units.** Agentforce bills per action: 20 Flex Credits, $0.10 at the May 2025 price of $500/100k (the current pricing page was unreadable; dollar figure not re-verified). Prompts cost 2–16 credits by tier, Data 360 queries 3 per million rows, context assembly "TBA". Cortex bills per token in AI Credits ($2.00 global, $2.20 regional), plus warehouse SQL and Search serving.
2. **Change terms.** The 12-02-26 rate card: multipliers "may be updated from time to time" on 30 days' notice; no credit rollover.
3. **Caps.** Cortex budgets block only through a revoke procedure you write, up to 8 h late (2 h low-latency). The Agentforce rate card has no cap language.
4. **Identity.** Cortex runs as the caller's role; default secondary roles ('ALL') add every granted role, and a missing tool privilege only warns. Tenant isolation is a customer-written row access policy on an immutable session attribute. An Agentforce service agent runs as its own user. The Trust Layer lists zero retention and an audit trail but not where the audit is stored.
5. **Records.** Cortex logs per-request tokens and credits by model, up to 1 h late. Agentforce's Digital Wallet tracking appears only in the press release.
**Risk:** Per-action and per-token prices do not compare as quoted, and a default quietly widens what the agent sees.
**Fix:** Price one ERM eval run on each platform from dated rate cards. Set secondary roles to NONE and tool privileges to `reject`. Alert on spend outside the platform.
**Doctrine change:** §4. See Amendments.
**Sources:** [Snowflake AI pricing](https://docs.snowflake.com/en/user-guide/snowflake-cortex/pricing); [Cortex Agents access control](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-setup); [Multi-tenancy](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-multi-tenancy); [Resource budgets](https://docs.snowflake.com/user-guide/snowflake-cortex/cortex-agents-resource-budgets); [Agent usage history](https://docs.snowflake.com/en/sql-reference/account-usage/cortex_agent_usage_history); [Flex Credits rate card 12.2.26](https://www.salesforce.com/en-us/wp-content/uploads/sites/4/assets/pdf/Flex-Credits-Rate-Card-12.2.26.pdf); [Flexible pricing release](https://www.salesforce.com/news/press-releases/2025/05/15/agentforce-flexible-pricing-news/); [Trust Layer](https://developer.salesforce.com/docs/ai/agentforce/guide/trust.html)

## 2026-12-16 — Cycle 1, Day 29: Doctrine revision
**System:** `snowflake/DOCTRINE.md` (28 cycle-1 amendments), this log, and Actions run history for `morning-brief-data.yml` (read 12-16).
**Finding:** The amendments sat in an appendix. Sections 1–9 still read as the source wrote them, and three of them conflicted with later amendments.
1. **Misfiled.** The Day 8 accuracy amendment is tagged §6 but governs §4.1.
2. **§5 vs Day 27.** The body calls for "an orchestrating layer". The amendment and `CLAUDE.md` ("There is no coordinator agent") make routing the default.
3. **§6 guardrails.** The body places policy in the model. Days 12 and 24 place it at admission and at write paths.
4. **§9.** All seven gaps now have a first answer. None has had a second pass.
5. **Day 22 item 4, re-derived per Day 26.** The route is Actions push events on `mb-trigger-*`. The last two before 12-11 were 11-16 and 11-17 (12:34 UTC). Two came on 12-11 (01:58 and 02:01 UTC). None came between then and the scheduled run at 12-16 05:06 UTC. Desktop tasks are not visible from this route. Review on Day 30. One push event in the window would overturn it.
**Risk:** A reviewer who reads only the sections applies the source's framing, which was superseded on the points that matter most here.
**Fix:** Done: each section gets a dated "As amended" line, and the amendment governs where the two differ. §8 gets a list of amended checks for Day 30. Not done: re-verifying the cycle's external figures; they keep their original dates and cycle 2 re-reads them.
**Doctrine change:** §1–9 fold, with three conflicts settled. See Amendments, 2026-12-16.
**Sources:** none external. Actions run history, `morning-brief-data.yml`.

## 2026-12-17 — Cycle 1, Day 30: Full review
**System:** Chablis: agent file, `feed.py`, ledger schema, both workflows and 27 scheduled runs of each (read 12-17), against §8 as amended.
**Finding:** Three pass, four absent, one new gap.
1. **Pass.** Rows carry `retrieved_at`, freshness class and `_valid_until`; Actions are SHA-pinned; sources carry access class and license.
2. **Absent: read-only token.** Each workflow parses outside input and commits in one job with `contents: write`; the pushing checkout keeps its credentials while `feed.py` and `scout.py` run. Breaks the 2026-12-07 amendment and Chablis C1.
3. **Absent: model pin.** `model: sonnet` is an alias. No eval set found (route: grep of `chablis/`; review cycle 2).
4. **Absent: leak check.** Rubric v1.13 describes a gitleaks gate; no workflow runs one.
5. **Absent: client key.** Fine while Chablis stays personal-class (Day 1 drift case).
6. **New: the schedule is not the run time** (measured). The feed's cron is 10:41 UTC, unchanged since 11-18. Starts ranged 00:01–23:41 UTC; none within 6 h. No run on 12-01, 12-07 or 12-09 UTC; two on 12-08 and 12-16. Scout matches. A folder's date does not say when it was fetched. GitHub documents delays and dropped jobs under load.
7. **Day 22 item 4 re-checked.** No `mb-trigger-*` push since 12-11 02:01 UTC. It holds; review in cycle 2.
**Risk:** A write token sits beside outside-data parsers; the lesson can load a stale or missing feed as "last night's".
**Fix:** Split fetch (read) and commit (write) jobs. Have the lesson read `retrieved_at` from the manifest and log "no feed" past 30 h. Pin the full model ID. Workflow edits: handoff queue, Blake decides.
**Doctrine change:** §8, data accessibility now checks run time against schedule. See Amendments.
**Sources:** [GitHub Docs — Troubleshooting workflows](https://docs.github.com/en/actions/how-tos/troubleshoot-workflows); Actions run history for `chablis-feed.yml`, `chablis-scout.yml`, `morning-brief-data.yml`.

## 2026-12-18 — Cycle 2, Day 1: Personal vs company agents
**System:** all five against §1 as amended; Chablis read from `chablis-feed.yml`, `feed.py` source metadata, the `chablis-feed` branch tree and repo visibility (read 12-18). opc, ERM and Dragonwing are not in this repo; no record here shows their class changed since cycle 1.
**Finding:** The cycle-1 drift case has reached delivery (measured).
1. The repo is public (API, 12-18). The feed workflow commits the public lane to the `chablis-feed` branch: 27 date folders, 2026-11-19 to 12-17, each with a `SRC-FRED-GOV` file. Anyone can read them, so under §1 as amended the feed is company-class for delivery.
2. The branch README calls the lane "Public domain". `feed.py` labels the FRED source "FRED terms apply". Queue #31 (open since 12-05) records that FRED's service terms bear on this source. The label and the README disagree on the same rows.
3. Blake's 2026-11-18 decision scopes the feed to him and his agents, "not redistributed". `CLAUDE.md`: pulled data goes to Drive, "never here".
4. Cycle-1 fix, re-checked: sources carry a free-text `license`, not a machine-readable permitted use, and nothing blocks an untagged or restricted source from a public write.
5. FRED's terms page was not read this run. The fetch was refused because no one was there to approve it (route: web-fetch agent).
**Risk:** Rows whose host terms are unsettled are being published nightly, under a README that says no restriction applies.
**Fix:** Blake decides through #31. Smallest change: the commit step writes only sources whose license line says public domain, and the README stops saying "Public domain" for the whole lane. Moving feed output to private storage is the alternative. Workflow edits go through the queue.
**Doctrine change:** §1. Class is read from where output is stored, not from who it is meant for. See Amendments, 2026-12-18.
**Sources:** none external. Repo metadata, `chablis-feed` branch tree.

## 2026-12-19 — Cycle 2, Day 2: The six-stage loop
**System:** morning-brief against §2 as amended. Read on 12-19: `fetch.py` (unchanged since 11-25), `TASK.md`, 41 `mb-data` data files and the Playbook `editions` collection.
**Finding:** Stages 1, 3 and 5 are unchanged. Stage 4 still has no human pause. Stage 6 is still instrumentation only (measured).
1. **No read-back.** No code reads `scores`. The cycle-1 fix was not built. `error_in` is still midpoint-based, against 11-21 (a), and the check uses depth only (b).
2. **Sample.** 42 scores: 25 hit, 11 high, 6 low. They cover only 18 target days (11-13 to 12-16) because each issuance is scored, so n is 18.
3. **Bias flips.** On dry days, 8 of 21 scores ran high and none low. On snow days, 6 of 21 ran low and 3 high. The pooled mean is +0.41 in. A single mean, as designed in cycle 1, would hedge snow days the wrong way.
4. **The store has decayed.** `editions` holds 1 record from 11-18 to 12-18 against 39 data files. Repeat-avoidance, the one live feedback, reads 11-16, 11-17 and 12-10. Unarchived or unrun: not visible here.
5. **Gaps.** The data files for 12-01 and 12-14 are missing; neighbouring calls go unscored.
**Risk:** The feedback as designed acts on 18 outcomes with the wrong sign when it snows. The only live read-back is stale.
**Fix:** Score each target day once, using its latest issuance. Split the results into dry and snow, and add no hedge until each split has 10 or more days. Flag a missing `editions` record. These code changes go through the queue, for Blake to decide.
**Doctrine change:** §2, how stage-6 samples are counted and how a stale store is detected. See Amendments, 2026-12-19.
**Sources:** none external. `mb-data` branch, `editions` collection.

## 2026-12-20 — Cycle 2, Day 3: Coordination checkpoints
**System:** Chablis against §2 as amended. Read 12-20: git history since 11-20, schema, feed workflow, both queues, `CONTRACTS.md`.
**Finding:** The checkpoint designed in cycle 1 is untested for sources but bypassed for code (measured).
1. **Sources.** No source was added since 11-18 (all seven ids date from `3cf80ec`), so the novelty gate has not had to fire. The `contract` column was not added: `schema.sql` is unchanged since 11-18.
2. **Code.** 30 unattended Chablis lesson commits went straight to `main`. 7 changed `feed/feed.py`, the C2 producer that the nightly job runs with `contents: write`. 9 changed `watchlist.json`, which the scout reads. No human saw any first.
3. **Queued after shipping.** Day 21 (12-09) renamed the SEC series, a change C2 readers see, and filed R1 the same day. The code was already live. `CONTRACTS.md` rule 2 says "No silent edits".
4. **The channel does not close.** `QUEUE.md` has 39 open rows, 17 of them `choice`, the oldest from 11-18, and 1 row closed. R1 shows "Snowflake review: _open_" after 11 days. That review is Snowflake's; its lesson has no step for it.
**Risk:** Any lesson can change what the write-token job runs that night; the record comes after.
**Fix:** Lesson commits stay log-only (log, progress, doctrine, queue). Code and config go to a PR for Blake; the scheduled job runs `main` only. Add a step to Snowflake's lesson: review any open `REVIEW_QUEUE` row first. Workflow and branch-rule edits: handoff queue, Blake decides.
**Doctrine change:** §2. A change to code or config that a scheduled job runs counts as an act and needs the stage-4 pause. A queue row filed after the change ships is a record, not a checkpoint. See Amendments, 2026-12-20.
**Sources:** none external. Repo history and queue files.

## 2026-12-21 — Cycle 2, Day 4: Learning stage
**System:** morning-brief, plus the Chablis feed. Backtested the cycle-1 signal on 43 `mb-data` files (11-06 to 12-20).
**Finding:** The cycle-1 signal fails its backtest (measured).
1. **It would have misfired.** Run day by day, it fires "NWS runs low" on 11-22 to 11-27, from three low records covering two target days. Neither next scored day ran over its band: 11-27 was under; 11-23 was under by depth, inside by SWE.
2. **The SWE check is one-sided.** It excused 5 of 6 highs and tested no lows. Any 0.1 in gain excused a miss, even against a 2–4 in call. Scaling SWE at 10:1 to 14:1 (from Colorado–Wyoming site means of 72–103 kg/m³) leaves 3–4 high and 3 low over 19 target days: no direction.
3. **It cannot meet the 12-19 sample rule.** No 14-day window held more than 9 scored target days.
4. **A usable outcome goes unread.** RSS The TRADE returned HTTP 410 Gone on all 37 runs since 11-12. Day 14 logged the failure; it is still fetched. The feed's SEC source returned 403 in all 30 logs, and queue #3 has been open since 11-18. Recorded, never acted on.
**Risk:** The snow signal would have changed the forecast wording on noise. Dead sources stay in the pool.
**Fix:** Drop the snow hedge for now. Build the source signal first: at 3 consecutive failures, print the source, error and age in the log and flag it to Blake; he decides removal. For snow, compare liquid with liquid (`quantitativePrecipitation` against SWE gain) over the season. Blake decides; nothing queued.
**Doctrine change:** §2, backtest before use. See Amendments, 2026-12-21.
**Sources:** [Judson & Doesken, new-snow density (abstract)](https://mountainscholar.org/items/d9d9c980-8e22-422b-a45c-f9f876cc5418); [NWS API gridpoints](https://weather-gov.github.io/api/gridpoints)

## 2026-12-22 — Cycle 2, Day 5: Data agent: retrieval routing
**System:** morning-brief against §3 as amended. Read 12-22: `fetch.py`, `config.json`, 44 `mb-data` files (11-06 to 12-21).
**Finding:** The cycle-1 parser risk did not occur. The gap is what a None means (measured).
1. **Routing unchanged.** No source added or re-routed since cycle 1. The 11-22 fix was not built: snow calls still come from prose only (`snow_band`), and `forecastGridData` is never read.
2. **The parser missed nothing.** 216 distinct summit periods. All 80 with an amount sentence parsed. The 12 snow periods with no band carry no amount at all: "slight chance"/"chance", PoP 20–30%, or blowing snow.
3. **None is ambiguous, and dropped.** `record_calls` skips any day with no band. Dry, no-amount and unparsed all record nothing. Of 39 scorable days, 18 have a call and 21 are never scored. That drops 20 true negatives and hides false negatives.
4. **The one unforecast gain is likely noise.** 12-09 shows a median gain of 1.0 in under "Sunny" and "Mostly clear". `max(0, …)` keeps upward depth jitter and drops settling. Ultrasonic depth degrades in wind and storms.
5. RSS The TRADE: 42 of 44 runs failed; still fetched.
**Risk:** The scorebook samples only days NWS named an amount. It cannot show a missed storm or tell a dry day from a failure.
**Fix:** Record every day in the window as a call: band, `0 in` for a no-snow forecast, or `no_amount` with PoP. Score `0 in` days against a noise floor (≥1 in median and SWE gain). Blake decides; nothing queued.
**Doctrine change:** §3, a missing value is recorded with its reason. See Amendments, 2026-12-22.
**Sources:** [Anderson & Wirt 2008, ultrasonic snow depth sensor performance (WSC abstract)](https://westernsnowconference.org/node/718); `mb-data` branch.

## 2026-12-23 — Cycle 2, Day 6: Retrieval-time governance
**System:** ERM against §4 as amended. Searched 12-23: this repo, private Drive (full text), the salesforce log.
**Finding:** Nothing to audit yet; one cycle-1 rule was too broad.
1. **No policy, no code.** No ERM source, design or access policy on those three routes. The salesforce log has 0 entries, so its ERM lessons have not run. None of the 11-23 fixes can be checked. Review 2027-01-22; a written role → scope → path table overturns this.
2. **API 67.0 confirmed, wider.** From API 67.0 (Summer '26), Apex database operations default to user mode, and classes with no sharing keyword run with user sharing. At 66.0 and earlier, system mode. A class's API version is therefore an access setting: a version bump changes access with no logic diff. (Inference: classes keep the version they were saved at.)
3. **Agent identity depends on sign-in.** Cycle 1 said the agent always runs as its own user. A Sept 2026 article says an Agentforce service agent runs as the Agent User for anonymous or identified visitors, and as the visitor once authenticated. Employee agents and Apex/Flow action mode not covered. Not yet read on Salesforce's own pages.
**Risk:** Policy written after code makes the code the policy. A channel serving signed-in and anonymous visitors has two identities; one policy row covers only one.
**Fix:** Access policy with one row per entry point (LWC, agent anonymous, agent authenticated, Heroku): identity, record scope, class API version. Blake decides; nothing queued.
**Doctrine change:** §4, identity per entry point; API version is an access setting. See Amendments, 2026-12-23.
**Sources:** [Apex versioned behavior changes](https://developer.salesforce.com/docs/atlas.en-us.apexcode.meta/apexcode/versioned_behavior_changes.htm); [Set an access mode](https://developer.salesforce.com/docs/atlas.en-us.apexcode.meta/apexcode/apex_classes_enforce_usermode.htm); [Salesforce Ben: Agentforce permissions](https://www.salesforceben.com/agentforce-permissions-explained-agent-users-access-and-security/)

## 2026-12-24 — Cycle 2, Day 7: Output delivery as design
**System:** morning-brief, Chablis. Read 12-24: three workflows, `TASK.md` steps 2, 5–6, Actions runs 11-24 to 12-23.
**Finding:** No cycle-1 delivery fix was built, and the brief's main data channel arrives too late (measured).
1. **Unchanged.** All three workflows still end `git commit … && git push || echo "nothing new"` and swallow `fetch/feed/scout failed`. 89 runs in the window, 0 failed, while FRED and RSS The TRADE failed daily (Days 4–5). `TASK.md` still records no delivery.
2. **The trigger is silent.** Step 2 pushes an `mb-trigger-<time>` branch for a fresh 5:33am run. Two push runs in 30 days, both 12-10 evening Denver; none in the morning. Unrecorded: refused, or never pushed.
3. **The backup misses the reader.** Of 30 Denver dates, the `mb-data` file landed before 5:33am MST on 2 (12-02, 12-15); 26 landed after; 12-01 and 12-14 got none. Scheduled starts ran 2 to 21 hours after the 11:30 UTC cron.
4. So the brief's own build (step 2 fallback) is likely the normal path. Inference: nothing records which path served an edition.
**Risk:** The data the workflow validates is not the data most editions print. A broken trigger or a dead fallback looks like a normal morning.
**Fix:** Record `data_path: mb-data | self-built` and `trigger: pushed | refused | none` in the `editions` record, with one PushNotification line when self-built two days running. Workflow exit fix as cycle 1. Blake decides; nothing queued.
**Doctrine change:** §2, delivery is measured at the consumer's deadline, and a fallback that serves most runs is the primary path. See Amendments, 2026-12-24.
**Sources:** [GitHub Docs: events that trigger workflows, `schedule`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) ("can be delayed during periods of high loads… some queued jobs may be dropped"); Actions runs; `mb-data`.

## 2026-12-25 — Cycle 2, Day 8: Accuracy
**System:** morning-brief, US 10-yr cell, against §4.1 as amended. Read 12-25: `fetch.py market`/`validate`, `config.json`, 47 `mb-data` files (11-06 to 12-24).
**Finding:** No cycle-1 fix was built, and the cell's date label hides intraday prints (measured).
1. **Unchanged.** No `source` field, no `bond_holidays`, no market range gate in `validate`. `sources` still says "Yahoo Finance" on all 47.
2. **Traced point: 12-24, 5.032 %, 0 bp, as_of 2026-12-24.** Yahoo `^TNX` `regularMarketPrice`. The file was committed 17:51 UTC (12:51 ET). SIFMA's recommended early close that day was 2:00 p.m. So the print is intraday, about 70 minutes before the close, and labeled only with the date.
3. **One date, two values.** Three sessions appear in two files with different values: 11-13 (5.139 / 5.154), 11-20 (4.948, −10 bp / 4.912, −14 bp) and 12-04 (5.024 / 5.022). Whichever file an edition used, the label read the same.
4. **No independent check ran.** Yahoo and FRED were refused by this sandbox's proxy (403). The Treasury par-yield page fetch failed. Closes were not re-pulled.
**Risk:** A provisional value prints as the day's close, up to 3.6 bp off in this archive, and nothing in the record lets a reader or the archive tell the difference.
**Fix:** Store `regularMarketTime` as a full timestamp plus `state: intraday | close`, judged against the bond calendar, early closes included. Render "intraday HH:MM ET" when not closed. Cycle-1 fixes stand (source, holidays, range gate). Blake decides; nothing queued.
**Doctrine change:** §4.1, a value carries its state (provisional or final), not only its time. See Amendments, 2026-12-25.
**Sources:** [SIFMA, Christmas Day 2026 close recommendations](https://www.sifma.org/news/press-releases/sifma-fixed-income-market-close-recommendations-in-the-u-s-the-u-k-and-japan-for-the-christmas-day-and-u-k-boxing-day-holidays-2026) ("an early close at 2:00 p.m. EST on Thursday, December 24, 2026"); `mb-data` branch.

## 2026-12-26 — Cycle 2, Day 9: Efficiency
**System:** morning-brief, against §4 as amended. Read 12-26: `fetch.py`, `TASK.md`, `STYLE.md`, `mb-data` data and news files 12-20 to 12-25.
**Finding:** No cycle-1 efficiency fix was built; the waste is unchanged and still unpriced (measured unless tagged).
1. **Points lookups.** 22 `/points` calls in each of 6 runs, 22 distinct URLs, 9.9 s of request time on 12-24. NWS: applications "may cache the grid for a location" and should "check back… periodically."
2. **Headlines uncapped.** `headlines` prints every candidate: 183–252 lines, 20.8–29.3 KB a day (12-21 to 12-25). The cycle-1 cap (3× section maximum, newest first), simulated on 12-21 to 12-24, keeps 76–81 lines and cuts 65–69% of bytes.
3. **Slots with no source.** `companies` 0–4 and `financials` 0–5 candidates against 3–4 and 2–3 slots; `world` 37–48 for 3–4. Weekday Asia-Pacific and Middle East, and five of six weekend sections, have no tagged feed, so the writer fills them by search.
4. **Reuse ignores the source's contract.** Gridpoint endpoints support `If-Modified-Since` / 304; `fetch.py` never sends it. Its stale-forecast fallback appends `?units=us` to reach a fresh copy, a cache-bust (fired 0 times in 6 runs).
5. **Cost absent.** No usage in the data archive or the `editions` record, so token waste stays an estimate (~7k tokens/day at 4 chars/token, estimate).
**Risk:** Daily unread context and paid search for slots no feed covers, at a cost nothing records.
**Fix:** Cycle-1 fixes (1)–(3) stand. Add a slot → source map to `STYLE.md` naming search-filled slots; send `If-Modified-Since` on gridpoint fetches. Blake decides; nothing queued.
**Doctrine change:** §4, efficiency counted per slot; static lookups cached with re-check; conditional requests before refetch. See Amendments, 2026-12-26.
**Sources:** [NWS API documentation](https://www.weather.gov/documentation/services-web-api); [NWS API gridpoints FAQ](https://weather-gov.github.io/api/gridpoints) ("The API supports HTTP conditional requests"); `mb-data` branch.

## 2026-12-27 — Cycle 2, Day 10: Text-to-SQL
**System:** ERM against §3–4 as amended. Searched 12-27: this repo, private Drive (full text, since 12-20), two Salesforce pages, Spider 2.0.
**Finding:** Still nothing to score; the vendor path takes structured requests, not SQL.
1. **No ERM schema or question set.** None on those routes; the cycle-1 fix (semantic layer, 20–30 verified queries, code-injected scope, held-out set) is unbuilt. Review 2027-01-26; a written ERM schema or question list overturns this.
2. **The leaderboard tops have not moved since 11-27:** 76.23 Lite, 96.70 Snow; DBT tops at 65.6. Bare `Spider-Agent + model` rows sit far lower: 41.86 Lite (Claude Sonnet 4.5), 37.80 Snow, 14.70 DBT. The system around the model carries 35–59 points. Entries are undated; scores "may change slightly over time."
3. **Salesforce's Oct 2026 path is not text-to-SQL.** Apps and agents send semantic-field requests through the Semantic Query API, also exposed over MCP. "Verified questions" come from Q&A Calibration. Access is by Data 360 "classifications, governance tags, and policies." The two pages say nothing on record sharing or which identity a query runs as.
**Risk:** An MCP server over the semantic model is a new entry point with no row in the Day 6 access policy. An undocumented identity cannot be assumed to enforce tenant scope.
**Fix:** Cycle-1 fix stands, narrowed: the model picks measures, filters and verified-query IDs; code compiles the SQL and adds tenant and caller scope. Add MCP and Semantic Query API rows to the access policy. Blake decides; nothing queued.
**Doctrine change:** §3, the model emits a structured request, never SQL text; vendor sharing is unproven until documented per entry point. See Amendments, 2026-12-27.
**Sources:** [Spider 2.0 leaderboard](https://spider2-sql.github.io/); [Salesforce Developers, Oct 29 2026: Data 360 and Tableau Semantics](https://developer.salesforce.com/blogs/2026/10/build-trusted-conversational-analytics-with-aiforce-data-360-and-tableau-semantics); [Salesforce: semantic layer for agents](https://www.salesforce.com/blog/semantic-layer-ai-agents-data-360/)

## 2026-12-28 — Cycle 2, Day 11: Unstructured prep
**System:** Dragonwing Signal against §3 as amended. Read 12-28: architecture rev 3 and record workbook (private Drive; specifics stay there). Re-derived from the workbook, not quoted from Day 11.
**Finding:** No admission fix was built; both files last modified 2026-09-23.
1. **Admission unchanged (measured).** 27 of 27 snapshots citation-only, no hash; 15 have no document date, 5 no publisher, 3 no source class. Pipeline code: none on any route searched.
2. **The freshness gate cannot fire.** Checker reports 0 STALE, but 25 of 51 claims have TTL open, so they never age. Qualcomm has since reported FY2026 (secondary report: revenue $43.12bn, published Nov 4, 2026), superseding the seeded FY2025 and Q3 FY2026 reference figures. Nothing in the workbook records that a newer period exists.
3. **Two negative findings are past their review date** (2026-10-05 and 2026-12-01) with no review recorded.
4. **Structured route not tested.** EDGAR refused from the shell (proxy 403); the fetch route's permission went unanswered. Undated filing rows remain unrecovered by this route; review 2027-01-27.
**Risk:** "0 STALE" reads as current while the seed's financial base is a fiscal year old, and expired negatives still back the central finding.
**Fix:** Cycle-1 fixes (1)–(4) stand. Give periodic sources (filings, earnings releases) a supersession trigger: the next period's publication marks dependent claims STALE regardless of TTL. Checker counts TTL-open claims as "not evaluated", not as passing, and lists overdue review dates as a gate. Raise as a decision record; spec is locked. Blake decides; nothing queued.
**Doctrine change:** §3, a periodic source is superseded by its next period; an open TTL is unevaluated, not current. See Amendments, 2026-12-28.
**Sources:** [Constellation Research, Nov 4 2026: Qualcomm Q4 FY2026](https://www.constellationr.com/insights/news/qualcomms-diversification-push-comes-view-q4) ("revenue of $43.12 billion, down 3%"); private Drive workbook (not linked).

## 2026-12-29 — Cycle 2, Day 12: Guardrails
**System:** Chablis against §6 as amended (2026-11-29, 2026-12-18). Read 12-29: `ledger/schema.sql`, `feed/feed.py`, `scout.py`, `chablis/DOCTRINE.md`.
**Finding:** Policy v1 is unbuilt; schema last changed before 11-29 in every field the policy names.
1. **Terms and permitted use.** `license` stays optional and free text; no `permitted_use` column. `feed.py` passes a license string for all seven sources, so the gap is in the ledger, not the data: nothing at `source` insert blocks an untagged row.
2. **Robots.** `robots_checked_at` nullable; no code fetches `robots.txt`. All seven hosts are APIs, so still latent.
3. **Personal data.** No `contains_personal` field and no rule in Chablis's doctrine, though record verification runs through it.
4. **Denials.** `fetch()` returns 403 as the string "HTTP 403" into `missing`/`deadletter` with ordinary errors.
5. **What is enforced is in code.** Rate limits sit at the call site: SEC 0.2 s (SEC: "max request rate: 10 requests/second"; declared User-Agent, skipped if unset), Massive 13 s. They count as enforced, but live as comments, not in the source record.
6. **New signal.** IETF AI preferences (`train-ai`, `ai-use`, `search`) are at draft-09 (2026-12-14), a WG draft, not an RFC; it "does not: ensure that preferences are followed" and "Preferences are not a security mechanism."
**Risk:** The first non-API or personal-data source enters with no recorded right, and an access terms change is invisible to the ledger.
**Fix:** Policy v1 stands. Add `rate_limit` and `declared_identity` to `source`, read by `fetch()`. Record an AI-preference verdict per host with the draft version, stricter of terms, robots and preference governs. Schema change is for Chablis's owner. Blake decides; nothing queued.
**Doctrine change:** §6, access terms (rate, identity) and AI-usage preferences join the admission record; a preference is a restriction to honor, never a grant. See Amendments, 2026-12-29.
**Sources:** [IETF draft-ietf-aipref-vocab](https://datatracker.ietf.org/doc/draft-ietf-aipref-vocab/); [SEC, Accessing EDGAR Data](https://www.sec.gov/os/accessing-edgar-data)

## 2026-12-30 — Cycle 2, Day 13: Evaluation
**System:** morning-brief against §6 as amended. Read 12-30: `render.py check_edition`, `tests/`, `samples/`, and Playbook `editions` (10 records, 11-09 to 12-10).
**Finding:** Cycle-1 items unbuilt; the one edition since 11-17 shows the set grades against an unchecked reference (measured).
1. **Unchanged.** `check_edition` tests form only; no 11-06 regression case; `factcheck` still prose.
2. **Graded 12-10 on what its record holds.** Item 2: 50 URLs, none repeated, pass. Item 7: 0 overlap, but the last three editions are 23+ days old, so the pass is vacuous. Item 6: 26 URLs dated in window, 24 undated, ungradable.
3. **Item 3 trusts a wrong input.** `fetch.py` rated Independence Pass "Open, no incidents" from 11-20; CDOT closed it 11-03. The writer patched the data file, so item 3 passes the wrong value and fails the fix.
4. **Not covered.** 0 story pages opened (all 50 on feed titles); run fired 6:58 pm MT for a 5:33 am edition.
**Risk:** A gate that checks only against the data file approves whatever errors that file contains.
**Fix:** Cycle-1 items stand. Add (11) roads and alerts cross-checked against an independent source, "no incident" graded absent; (12) each story opened or labeled title-only; (13) delivered before deadline; (14) provisional values print their state. 1–8 and 11–14 block delivery (target ~100%); 9–10 score only. Seed items from `factcheck` corrections. Blake decides; nothing queued.
**Doctrine change:** §6, an eval also checks the truth of its reference input, and the repeat window is set in days. See Amendments, 2026-12-30.
**Sources:** [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (regression evals "should have a nearly 100% pass rate"; "20-50 simple tasks drawn from real failures is a great start"); Playbook `editions` (private).

## 2026-12-31 — Cycle 2, Day 14: Observability
**System:** morning-brief against §6 as amended (2026-12-01). Read 12-31: Actions runs since 12-01, `mb-data` files 12-02 to 12-30, `fetch.py validate`.
**Finding:** No cycle-1 watchdog was built; every run is still green with "0 validation issues", and the validator cannot see a missing block (measured).
1. **No consumer, unflagged.** Last `mb-trigger-*` push run 12-11 01:58 UTC; 20 scheduled runs since fed no edition, unreconciled.
2. **Cron unchanged, never on time.** Still 4:30 MT. 28 runs started 2.1–21.7 h after the slot (median 7.9 h); none before the 5:33 edition. 12-14 MT got no run and no data file, unnoticed.
3. **A dead source stays a ratio.** RSS The TRADE failed in 28 of 28 files, about 50 consecutive days; the log line still reads "96/97 fetches ok".
4. **Absent blocks pass.** 12-25: both NRCS SNOTEL fetches failed and `paper.snow` is missing, yet "valid". `validate` range-checks stations only if present. 12-23: NWS points failed, `nws_age_h` null, also "valid". 12-26: NWS age 10.4 h, over the 2 h signal, unflagged.
**Risk:** A live paper could print without snow or a current forecast while every gate reports health.
**Fix:** Cycle-1 watchdog stands (separate job, 06:30 MT). Add to `validate` a required-block manifest per weekday: absent block, null age, or a source failing 3 runs in a row is an issue, and the run exits non-zero. After 14 failing days a source is dropped or queued, not refetched. Pause the cron while the edition task is off. Blake decides; nothing queued.
**Doctrine change:** §6, completeness is checked against a manifest of expected blocks; an absent value is a failure, not a pass. See Amendments, 2026-12-31.
**Sources:** [GitHub REST API, workflow runs](https://docs.github.com/en/rest/actions/workflow-runs) (run start times); [GitHub community, no assurance on scheduled jobs](https://github.com/orgs/community/discussions/27130); `mb-data` branch.

## 2027-01-01 — Cycle 2, Day 15: Human handoff
**System:** Chablis against §6 as amended (2026-12-02). Read 01-01: schema, `cmd_run`, `chablis-feed.yml`, 42 feed manifests, Actions runs, handoff queue.
**Finding:** The v1 trigger table is unbuilt, and one trigger has fired for 41 days with no one seeing it.
1. **No held state.** No `hold` table or confidence column; `quarantine` and `deadletter` still carry a reason with no target, owner or resolved date.
2. **Failure is swallowed twice.** `cmd_run` now writes `status: failed` per source but still returns 0. The workflow step then appends `|| echo "feed failed"`, so even a non-zero exit would end green. GitHub fails a run only on nonzero exit. SEC EDGAR failed in 41 of 42 feeds (HTTP 403), past the 3-run ceiling since 11-21; the last 10 runs read `success`.
3. **The one human channel is still a sink.** Queue: 42 open, 1 done, 18 waiting on Blake's choice; oldest 44 days, median 41; no age column. The SEC fix (#3) waits on his choice of contact address, open since 11-18.
**Risk:** A fired trigger routed to a channel nobody drains, inside a run that reports success, is the same as no trigger.
**Fix:** v1 stands. Drop the `|| echo`; commit the manifest in an `if: always()` step, then fail the job. `cmd_run` exits 1 when any source fails 3 feeds running. Add an age column; a choice item past 14 days goes to Blake as one batched question. Blake decides; nothing queued.
**Doctrine change:** §6, a failure signal counts only where the run status reads it, and an escalation target is checked for closures. See Amendments, 2027-01-01.
**Sources:** [GitHub Docs, Set exit codes](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/set-exit-codes) ("Any other exit code indicates the action failed"); [SEC, Accessing EDGAR Data](https://www.sec.gov/os/accessing-edgar-data) ("Please declare your user agent in request headers"); `chablis-feed` branch.

## 2027-01-02 — Cycle 2, Day 16: Explainability
**System:** Dragonwing Signal against §6 as amended (2026-12-03). Read 01-02: record workbook, architecture rev 3 (private Drive). Re-derived from the workbook.
**Finding:** The v1 rationale block is unbuilt; both files last modified 2026-09-23 (measured).
1. **No roles.** 0 of 39 dependency links carry one.
2. **No warrant, qualifier or rebuttal fields.** 0 of 4 positive findings name an overturning artifact.
3. **The checker passes findings with no reasoning.** Two findings read PASS with blank warrant, blank stability test and no approval. A derived-figure correction rests on two TTL-open claims, one superseded by FY2026 (Day 11), with no computation on file.
4. **Empty on all 16 findings:** approval and stability test. 6 rest on no records.
5. **Qualifier is derivable now:** each link records its tier. Only role and warrant need authoring.
6. **New signal.** EU AI Act Art. 50 deployer duties apply from 2 Aug 2026; for AI text on public-interest matters the exit is review by someone "identifiable and empowered to approve, change, or reject". Whether a market brief is in scope is Blake's call; I am not a lawyer.
**Risk:** PASS tells a reader nothing about why a finding follows or who reviewed it.
**Fix:** v1 stands. Checker computes the qualifier, flags a blank warrant or role, and blocks an unapproved finding. Approval records reviewer, decision and date. Decision record (spec locked); Blake decides; nothing queued.
**Doctrine change:** §6, a gate passing a blank warrant is reported as not run; approval names reviewer and decision. See Amendments, 2027-01-02.
**Sources:** [Ropes & Gray, Art. 50](https://www.ropesgray.com/en/insights/viewpoints/2026/08/102nfqm/you-talkin-to-me-operationalising-the-eu-ai-acts-transparency-obligations); [Morgan Lewis](https://www.morganlewis.com/fr/blogs/sourcingatmorganlewis/2026/08/eu-ai-acts-transparency-rules-what-went-into-effect-on-2-august) ("On 2 August 2026, the transparency obligations in Article 50 ... began to apply"); private Drive workbook.

# Snowflake doctrine — architecture best practices for AI agents

Source: *A Practical Guide to AI Agents: Key agentic AI concepts, use cases and
considerations to drive ROI*, Snowflake Inc., December 2025 (21 pp.). Distilled
and paraphrased here as working doctrine; not a reproduction. Amended by the
daily learning path — every amendment is dated and traced to a log entry.
Cycle 1 amendments are folded into the sections below as "As amended" lines
(2026-12-16). The dated Amendments list stays the record; where a fold line and
an amendment differ, the amendment governs.

---

## 1. What kind of agent is it?

- **Personal agent** — acts for one person, sees that person's data, learns
  their habits. (Morning brief is one.)
- **Company agent** — works on shared organizational data, serves many users,
  bound by corporate policy. (Anything shipped to a client is one.)

The class decides the governance model. A personal agent that later serves a
team has changed class and must be re-reviewed.

**As amended.** Output sets class too: output that reaches anyone but the
owner makes the agent company-class for delivery (2026-11-18).

## 2. The agent loop

Every agent design should be traceable to six stages:

| Stage | Question the design must answer |
|---|---|
| 1. Sensing | What is the task, and which sources are the most relevant, reliable, accurate and current? |
| 2. Reasoning | Where does the model interpret context, and what does it decide? |
| 3. Planning | How is a plan of action produced from that reasoning? |
| 4. Coordination | Where is the plan shared with users or other systems before execution? |
| 5. Acting | What executes, with what permissions? |
| 6. Learning | How are outcomes assessed and fed back into the next run? |

A design with no stage 4 has no checkpoint. A design with no stage 6 does not
improve; it only repeats.

**As amended.** Stage 3 may be fixed in the prompt; the review records that it
is (2026-11-19). Stage 4 needs a pause with the power to stop, triggered by
novelty and class (2026-11-20). Stage 5 includes delivery, which fails loudly
and writes a record (2026-11-24). Stage 6 exists only when a later run reads a
scored outcome, scored on the output's own terms, with a minimum sample before
it acts (2026-11-19, 2026-11-21).

## 3. The data agent

Enterprise value comes from internal data, so most serious agents are **data
agents**: they combine data and tools to produce data-grounded answers where
accuracy is the whole point. Three actions:

1. **Retrieval** — plan and route each request to the right structured
   (tables, sheets) or unstructured (PDFs, images, video, transcripts) source,
   **enforcing access and governance policy at retrieval time**.
2. **Tool and agent calls** — combine retrieval output with tools (charting,
   reporting) or hand to other agents that hold other tools.
3. **Output delivery** — chat reply, a table feeding a dashboard, a scheduled
   PDF to named recipients. Delivery is part of the design, not an afterthought.

Specialize. A data agent is scoped to a business function; sales and R&D get
different agents over different data.

**As amended.** Route to the structured form of a value and log what prose
parsers miss (2026-11-22). Text-to-SQL only through a semantic layer and
verified queries, with scope predicates injected by code (2026-11-27).
Unstructured prep is a versioned derivation with locators on every chunk and
claim (2026-11-28).

## 4. Three requirements for retrieval

1. **Accuracy.** Wrong data makes the whole workflow worthless, however good
   the charts.
2. **Efficiency.** Too much accessible data inflates compute cost; too little
   hurts accuracy. Source selection is a cost control.
3. **Governance.** A single scalable framework for access and privacy controls,
   able to cover hundreds or thousands of agents. Agents get access the way
   employees do — scoped, revocable, audited.

Primary architectural components: a retrieval tool for structured data
(text-to-SQL is the hard part — models do not natively understand rows and
columns), a retrieval tool for unstructured data (preparation maturity is the
usual gap), both sitting on prepared, governed data.

**As amended.** Accuracy needs a second, independent reference per value
(2026-11-25; filed under §6, belongs here). Efficiency is measured against what
the output consumes, not what is accessible (2026-11-26). Governance holds at
every copy and every identity; the agent retrieves as its own user, and the
access policy is written before enforcement (2026-11-23). Cost is a per-run
usage record priced from a dated table (2026-12-09). Platforms are compared by
pricing the system's own eval run and by shipped governance defaults
(2026-12-15).

## 5. Multi-agent structure

Agents need "managers" and "cross-functional teams" the way an org does: an
orchestrating layer that routes work to specialists, each with its own data and
tools. Design the org chart before the prompts.

**As amended.** The source's "orchestrating layer" defaults to a router, not an
orchestrator agent: routing with a written precedence rule where triggers
overlap, fixed parallel lenses where the subtasks are known, orchestrator-worker
only on a written trigger (2026-12-14). Model tier is set per step, frontier or
checkable (2026-12-10). Scaling the org chart means shared-once vs per-client
parts, and an anchor who can absorb each agent's decisions (2026-12-05).

## 6. Trust layer

| | Guardrails | Evaluation | Observability |
|---|---|---|---|
| What | Business policy given to the model to filter harmful content, block denied topics, strip specified terms | Quantitative test scores on accuracy, consistency, safety, reliability — benchmarks plus real-world tests | Continuous evaluation of live responses: performance, behavior, interaction with data sources |
| Why | Responses stay inside policy and values | Responses are relevant, safe, high quality | Detects drift and model changes that move answers |

Plus three practices:

- **Human handoff.** The agent must detect its own uncertainty, recognize
  queries beyond its competence, and escalate. Define when and to whom up
  front — especially in high-stakes domains. Build the feedback loop in from
  the start; collecting and acting on feedback is where most teams stall.
- **Explainability.** The agent states its rationale: key data points and the
  reasoning path. Back it with audit logs, interpretability tooling, and
  manual reviews where the model is made to show its steps. Expect a trade-off
  against performance.
- **Ethics and bias.** Red-team, audit training and source data for diversity,
  and define an escalation path for when an action breaches policy.

**As amended.** The source's guardrail column is model-side filtering. It is
neither admission control nor an injection boundary. Guardrails for a data
agent sit at source admission, enforced in schema or code (2026-11-29).
Injection is bounded by removing write paths from any session that read
outside text (2026-12-11). Evaluation grades against the system's own rules,
deterministic first (2026-11-30). Observability watches outcomes from a
separate job (2026-12-01). Handoff is a table of triggers and targets with
closure counts (2026-12-02). Explainability is a rationale record with a
warrant and a rebuttal (2026-12-03). The pipeline's CI is part of this layer
(2026-12-07).

## 7. Accuracy tolerance is a design input

The claims-agent case (Accenture on Snowflake) is the most useful idea in the
source: insurance claims tolerate imperfect accuracy — customers accept partial
payouts for speed, decisions are internally appealable, regulation is lighter.
Fiduciary advice tolerates none. **Set the accuracy bar per domain before
choosing architecture**, and keep a human in the loop in proportion to the
cost of a wrong answer.

**As amended.** The bar is set per output class, not per system. Accuracy and
authorization are rated separately, and the bar is written into config where a
gate reads it (2026-12-04).

## 8. Review protocol — five principles plus rollout

Use this to assess any design. For each item: finding, evidence, risk, fix.

**Architecture principles**
1. **Scalability** — does it hold as models, agents and users multiply?
2. **Flexibility** — does it integrate with the rest of the stack (data
   sources, models, collaboration tools) and survive a model swap?
3. **Data accessibility** — first-, second- and third-party data, structured
   and unstructured, reachable and current (real or near-real time where it
   matters)?
4. **Trust** — guardrails, evals, observability present, and the
   agent-to-human handoff defined?
5. **Security and compliance** — granular access controls on data and
   models, proactive log monitoring?

**Rollout readiness**
1. Technology foundation assessed (processing, natural-language retrieval,
   deployment)?
2. Tied to a named business goal and use case?
3. Purpose communicated by leadership?
4. Change management — users trained to work with it and to give feedback?
5. Governance, compliance and human oversight in place, with a way to track
   changing regulation?

**Amended checks (2026-12-16).** Run with the questions above. A check stated
in doctrine but not enforced in code or config is scored absent.
1. Scalability: shared vs per-client split; client key on queue rows and
   contracts; decision backlog by age; one writer per path (2026-12-05).
2. Flexibility: model layer pins full IDs; eval set re-runs on any model
   change; vendor-held state has an export; retirement dates tracked
   (2026-12-06). Tier set per step (2026-12-10).
3. Data accessibility: each printed block has the source's own time, a class
   and a max age; expired blocks print as absent (2026-12-12). Each scheduled
   job's actual start times are compared with its cron, and missed runs are counted (2026-12-17).
4. Trust: admission guardrails, eval set, outside-the-pipeline signals,
   handoff table, rationale record, injection boundary (§6 as amended).
5. Security and compliance: read-only token for jobs that parse outside input;
   SHA-pinned actions; leak check on committed files; unreadable settings
   logged as unverified (2026-12-07). Retrieval identity and defaults
   (2026-11-23, 2026-12-15).
Rollout 1 adds the host marketplace's security rules as design inputs; rollout
5 adds a named watch on them (2026-12-08). Every negative finding states its
route and a review date. Every figure carries measured, estimate or recall
(2026-12-13).

## 9. What the source does not cover

The guide is an introductory vendor ebook. It is silent or thin on the
following; Snowflake answers these from the learning log and current sources,
never from the guide:

- Token and compute cost accounting; model-tier routing
- Prompt injection and tool-trust boundaries (data that carries instructions)
- Evaluation method — how to build a test set, what to measure, pass bars
- Evidence freshness — when retrieved data stops being current (see the
  per-class time-to-live model in the 1+Claude freshness workstream)
- Failure classes specific to LLM output (see register doctrine)
- Concrete orchestration patterns and their failure modes

**As amended (2026-12-16).** Cycle 1 covered every item: cost 2026-12-09, tier
routing 2026-12-10, injection 2026-12-11, evaluation method 2026-11-30,
freshness 2026-12-12, failure classes 2026-12-13, orchestration 2026-12-14.
Covered means a first answer, not a settled one; cycle 2 re-runs each item.

## 10. Vendor claims — do not use as load-bearing

The source cites: 82% of large enterprises planning agents within three years;
10% currently using them; 37% of 2024 VC to AI startups; agentic AI making 15%
of daily work decisions by 2028; 14% more issues resolved per hour; 90% less
prospecting time; a $47.1B market by 2030. These are survey and forecast
figures in vendor marketing. Cite them only as "Snowflake reports," and never
as the basis for a recommendation without an independent source.

---

## Amendments

Each amendment: date, section, change, log entry that drove it.

- **2026-11-18, §1.** Class is set by output as well as input: an agent whose output reaches people other than its owner is company-class for delivery, even if its retrieval stays personal. (Log: Cycle 1, Day 1.)
- **2026-11-19, §2.** Assessment is not learning: stage 6 is present only when a later run reads the scored outcome and changes behavior. A scorebook written only to an archive is stage-6 instrumentation, not stage 6. A planning stage may legitimately be fixed in the prompt for a single-format pipeline, but the review must record that it is fixed. (Log: Cycle 1, Day 2.)
- **2026-11-20, §2.** Stage 4 needs a pause: a checkpoint is a plan a human (or a named system) sees before execution with the power to stop it. A plan stated with no wait is visibility, not coordination. Trigger checkpoints on novelty and class (new source, credentialed or licensed access, change of use, active steps), not on an undefined "size", and route unattended ones to an existing batched channel rather than a prompt that fails closed. (Log: Cycle 1, Day 3.)
- **2026-11-21, §2.** A stage-6 feedback signal must (a) score the output on its own terms (in/out of a stated band, not distance from a midpoint the forecaster never claimed), (b) be checked against an observation the measurement cannot mask (e.g. SWE alongside depth), and (c) carry a minimum sample and a direction threshold before it changes what the next run says. (Log: Cycle 1, Day 4.)
- **2026-11-22, §3.** Route to the structured form: when a source publishes the same value both as a quantity and as prose, retrieval takes the quantity and keeps the prose only for wording. Any parser over prose must log what it fails to parse, so a silent None never thins a downstream signal. (Log: Cycle 1, Day 5.)
- **2026-11-23, §4.** Retrieval-time governance holds at every copy and every identity. A replica (sync, cache, warehouse) does not inherit its source's sharing model, so the copy re-enforces tenant and record scope itself. An agent retrieves as its own running user, not as the asker, so its actions run least-privilege and in user mode, and any system-mode path is listed and justified. Write the access policy first (role → record scope → retrieval path); enforcement cannot be audited without one. (Log: Cycle 1, Day 6.)
- **2026-11-24, §2.** Acting includes delivery, and delivery must fail loudly. A delivery step distinguishes "nothing to deliver" from "delivery failed" and gives them different exits, so the platform's own failure alerting can fire; a swallowed error that ends green is no handling. Every delivery writes a record (channel, artifact, success) that a later run can read, so a missed edition is distinguishable from no edition. (Log: Cycle 1, Day 7.)
- **2026-11-25, §6.** Accuracy needs a second reference. Every retrieved value is checked against something independent of its source (another source, a calendar of when the value can exist, or a plausible range), and each value records which source served it. A fallback that fires only when a response fails to parse protects availability, not accuracy. (Log: Cycle 1, Day 8.)
- **2026-11-26, §4.** Efficiency is measured against consumption, not access. For each retrieval, compare what is fetched and what the model is shown with what the output can hold. Cap what is shown to a small multiple of the slots it fills, cache lookups whose answer rarely changes, and count a source pool too thin for its slots as waste as well, because it pushes work onto the most expensive retrieval path (model-run search). (Log: Cycle 1, Day 9.)
- **2026-11-27, §3.** Text-to-SQL is admissible only through a semantic layer (named measures, filters, joins) plus a verified-query repository, and only after scoring on the system's own held-out questions. Free generation over a raw schema is not production-grade (Spider 2.0: frontier models 10–17% unaided). Tenant and record-scope predicates are injected by code, never written by the model, so a generation error cannot widen access. (Log: Cycle 1, Day 10.)
- **2026-11-28, §3.** Unstructured prep is a versioned derivation. A source is admissible to extraction only when it is stored with its hash, document date, publisher and source class. Chunking splits on the document's own structure (section, speaker turn, whole table) before any size limit, and is versioned like the extractor and the embedder. Each chunk carries a locator (snapshot, offsets, section), and each extracted claim keeps its span, so it can be re-checked against its source. Fixed-size chunking is the baseline. Semantic or model-driven chunking is adopted only when it beats that baseline on the system's own questions. Where a filing publishes the same value in structured form (XBRL), retrieval takes the structured value (§3, 2026-11-22). (Log: Cycle 1, Day 11.)
- **2026-11-29, §6.** For a data agent, guardrails sit at source admission, not only at output. Before any fetch, every source records its terms and permitted use (whatever its access class), its robots verdict where a crawler reads it (RFC 9309 status rules; a robots allow is not permission under the terms), and whether it carries personal data, with purpose and retention. Personal data in public sources is still personal data. Denials are recorded apart from errors and not retried. A policy stated in doctrine but not enforced in schema or code counts as absent. (Log: Cycle 1, Day 12.)
- **2026-11-30, §6.** An eval set grades the output against the system's own written rules, not only its form. Prefer deterministic checks; use a model grader only where code cannot judge, and calibrate it against the owner's marks. Start from the system's real faults (the owner's corrections become test cases), state which items block delivery and which only score, and report each item's pass rate over time. A rule written in a style guide with no check counts as untested. (Log: Cycle 1, Day 13.)
- **2026-12-01, §6.** Observability watches outcomes from outside the pipeline. A green run and a clean validation do not show health. The minimum signal set is: the output exists by its deadline; the age of the data the output used; per-source consecutive failures (not an aggregate success ratio, where one dead source disappears); and output volume against its own recent median. Producer and consumer are reconciled every day, so a pipeline running with no consumer, or a consumer reading stale data, is flagged. A scheduled trigger's real start-time distribution is measured, and a backup that cannot land before its deadline is not counted as a backup. The check runs in a different job from the one it watches, so a stopped job cannot also silence its own alarm. (Log: Cycle 1, Day 14.)
- **2026-12-02, §6.** Human handoff is a table of triggers and targets, not a disposition. Each trigger names its condition (an unresolved identity, an unclear right to use, a failure count, an irreversible write, a contradiction between sources) and its target (the owner, a named system or queue, or a stronger model, which is not a human). A held item records trigger, target, opened and resolved dates and the resolution, so an unanswered escalation is visible by age. Failure triggers carry a ceiling (retries, consecutive failed runs), and a run that trips one exits non-zero. The owner receives only decisions that are his, batched and oldest first. Mechanical work goes to the queue that does it. An escalation channel with no closure count is a sink. (Log: Cycle 1, Day 15.)
- **2026-12-03, §6.** Explainability is a record, not a citation list. Each conclusion carries a rationale block: its grounds, each with a role (supports, qualifies, reports an absence, testimony); a warrant saying how the grounds yield the conclusion, with any figure computed by code from named records; a qualifier (weakest evidence tier and scope); a rebuttal naming what would overturn it, for positive conclusions as well as negatives, plus any unresolved challenge; and the derivation version and approval. A gate that depends on a ground's role cannot run until the role is recorded. A blank warrant is flagged before release. (Log: Cycle 1, Day 16.)
- **2026-12-04, §7.** Set the accuracy bar per output, not per system. Most systems mix tolerant outputs with zero-tolerance ones (a safety alert in a news digest, an identity match in a research feed), so rate each output class on the claims-to-fiduciary scale and give it a gate and a human step in proportion. Rate accuracy and authorization separately: a correctable record can sit in a tenant scope where any leak is a breach. Write the bar into config, where a gate can read it; an unwritten bar is unset. A scaffold sets no bar of its own and requires the installer to set one. Where output reaches paying readers on regulated subjects, the bar includes the conditions that keep it a publication rather than advice (genuine, disinterested, regular and general circulation, not individualized). (Log: Cycle 1, Day 17.)
- **2026-12-05, §5.** Scale the org chart, not only the compute. A scaffold meant for many agents or many clients separates what is shared once (doctrine, agent definitions, learning) from what is per client (data store, queue, contracts, human anchor, schedules), and every queue row and contract carries a client key. Human decision throughput is a capacity to measure (open, closed and waiting-on-owner counts by age): an agent is added only with an anchor who can absorb its decisions. Writers on a shared branch each write to their own path or land through a lock or PR; a single retry is not concurrency control. Cost is counted per copy, so learning runs once per agent, not once per client. (Log: Cycle 1, Day 18.)
- **2026-12-06, §8.** The swap test runs per layer. Deterministic code (fetch, parse, validate, render) holds no model and is the portable core; keep it that way. In the model layer, anything scheduled or graded pins a full model ID, never an alias that moves on release, and a model change is a deliberate edit that re-runs the system's eval set and re-calibrates its model graders. State kept in a vendor's store (artifact databases, hosted memory) gets a vendor-neutral export the system itself writes. Each prompt lists the harness tools it depends on. Retirement notice (Anthropic: at least 60 days) is tracked against every pinned ID, since a retired ID fails rather than degrades. (Log: Cycle 1, Day 19.)
- **2026-12-07, §6.** A pipeline's CI is part of the trust layer. A job that runs code over outside input holds a read-only token with no persisted credentials. Writing (commit, push, publish) happens in a separate job that receives that output and parses nothing from the network. Every third-party action is pinned to a full commit SHA, with an updater that moves the pins. Runner log masking does not protect files the pipeline commits, so a committed log or output gets a leak check keyed to the secret itself, including its encoded forms. A branch that agents push to directly counts as unreviewed until a ruleset or a required check gates it. Settings the review cannot read are logged as unverified, not as passing. (Log: Cycle 1, Day 20.)
- **2026-12-08, §8.** For an offering sold through a marketplace, the marketplace's security review is rollout item 1, and its rules are design inputs to read before architecture, not a step after the build. Check model routing, logging and identity against them first. A host that bans third-party models or prompt logging decides where inference runs and limits observability to outcomes and counts. Rollout item 5 needs a named watch on the host's rule pages, because re-reviews are risk-based and come with a deadline to fix. (Log: Cycle 1, Day 21.)
- **2026-12-09, §4.** Cost is a per-run record, not an estimate. Every scheduled model run writes its usage by class: uncached input, cache writes, cache reads, output, tool fees (search count), subagents and runner minutes. It prices that usage from a dated price table in config. A run billed to a plan records the same usage at API list price as a shadow price, so a move to the API or a model change is costed before it is made. In an agentic run, cache reads and writes dominate input cost. Price the run as turns × context, not as the documents it reads. A producer whose consumer has stopped is waste even when its compute is free. (Log: Cycle 1, Day 22.)
- **2026-12-10, §5.** Route by step, not by task. Each step in a model run is tagged `frontier` (judgment with no deterministic check, where an undetected error costs more than the tokens) or `checkable` (code or a later step can verify its output). Checkable steps move to code first, then to a smaller-tier subagent. The session model is set by the frontier steps alone. Escalation to a larger tier is a written list of triggers, not a phrase. A tier rule in a design doc that no task's settings apply counts as absent. A tier change is judged on cost per completed run after the eval set passes, not on price per token. (Log: Cycle 1, Day 23.)
- **2026-12-11, §6.** Prompt injection is bounded by what a session may do after it reads, not by filtering what it reads. Outside content reaches a model only as structured fields produced by code, or else the session that read it loses its write paths for that run: no push, no publish, no queue entry, no message out. It writes a proposal that another step acts on. Free-text fields that survive the code boundary are validated against a pattern and quoted as data. A queue or handoff channel that a reading session can write to and a privileged session executes is an escalation path: each row is traced to its origin, and rows that touch workflows, secrets or sign-ins need the owner's approval. A session never holds private data, outside content and an outbound channel at once (the lethal trifecta). Summarizers and guardrails lower the rate; they do not count as the boundary. (Log: Cycle 1, Day 24.)
- **2026-12-12, §9 (evidence freshness, now covered).** Every block an output prints carries the source's own time (issue, observation, session or record update), not the fetch time, and a class with a maximum age measured at the moment of use, not at fetch. Classes follow the Chablis TTL table; realtime blocks get hours, set per block. An expired or missing block prints as absent, never as a default "clear" or "open"; a carried-forward value needs its own expiry. Age is enforced in the validator that gates the output, not only logged. Freshness is reached through the source's caching contract (Last-Modified, Cache-Control), not by cache-busting. (Log: Cycle 1, Day 25.)
- **2026-12-13, §9 (LLM failure classes, now covered).** An agent's own log is subject to the register doctrine's failure classes, as its data findings are. A negative is a statement about a route ("no push seen on X"), never about the world ("no consumer"), and the heading carries the same scope as the body. Each negative records a review date and the record that would overturn it. Each figure is tagged measured, estimate or recall, and the tag goes with every later quote; an estimate cannot be the sole ground of an amendment or a Risk line. A later entry that relies on an earlier finding re-derives it from records on the day of use, and does not quote it. (Log: Cycle 1, Day 26.)
- **2026-12-14, §5 (orchestration patterns, now covered).** Name the pattern each agent and skill runs, and use the simplest one that passes the eval set. Routing comes first. It needs a written precedence rule wherever two lanes' triggers overlap. Without one, the router guesses and leaves no trace. Fixed parallel lenses (the panel) are parallelization, and the aggregator's added option is part of the design. Use orchestrator-worker only when the subtasks cannot be known ahead of time and the work is parallel. Do not use it where workers must share one context or depend on each other's output, and require a written trigger before it runs, because it costs about 15× a chat (Anthropic, reported). An evaluator with written criteria re-checks only the items it flagged, under a fixed round cap, and then hands off to the owner. A single pass with no re-check leaves its own fixes unverified. (Log: Cycle 1, Day 27.)
- **2026-12-15, §4.** A platform comparison is made on the system's own work, not on list prices. Price one run of the system's eval set on each platform from that vendor's dated rate card, convert per-action, per-row and per-token units into cost per completed run, and record the rate card's date and its change-notice terms. Compare governance by shipped defaults, not by capability: the identity a request runs as (including inherited secondary roles), what happens when a tool privilege is missing, who writes the tenant-isolation policy, and where the audit record lives. A spend cap counts only if it stops a request when the request is made. Budget alerts that arrive hours later are monitoring, and a watch outside the platform backs them. A figure taken from a vendor announcement is tagged as recall until it has been read on the current pricing page. (Log: Cycle 1, Day 28.)
- **2026-12-16, §1–9 (fold).** Cycle 1's 28 amendments are folded into their sections as "As amended" lines, and the amendment governs where the two differ. Three conflicts are settled. (a) The 2026-11-25 accuracy amendment was filed under §6 but governs §4.1. (b) In §5, the source's "orchestrating layer" means a router by default, per 2026-12-14. (c) The §6 guardrail column is model-side filtering and counts as neither admission control (2026-11-29) nor an injection boundary (2026-12-11). §8 gains a list of amended checks for the Day 30 review, with a rule that a check not enforced in code or config is scored absent. §9 is marked covered for cycle 1, not settled. (Log: Cycle 1, Day 29.)
- **2026-12-17, §8 (data accessibility).** A schedule is a claim, not a run time. The review reads the run history of every scheduled job that lands data: start lag against the cron and days with no run, as measured figures. A consumer finds its input by the run's own retrieval stamp, not by a date folder or the expected schedule, and logs "no input" past a stated age rather than loading an older one as current. GitHub documents that scheduled events can be delayed under load and that queued jobs may be dropped. (Log: Cycle 1, Day 30.)
- **2026-12-18, §1.** Class is read from where output is stored, not from who it is meant for. Every write target (repo, branch, bucket, artifact) is checked for who can read it. A public target is publication, and makes the agent company-class for delivery whatever the stated audience. Each source carries a machine-readable permitted use, and the step that writes to a target blocks any source whose permitted use does not cover that target's readers. A README or label that describes a whole lane's license is checked against each source's own license line. (Log: Cycle 2, Day 1.)
- **2026-12-19, §2.** A stage-6 sample is counted in independent outcomes, such as target days, not in records. Repeat scores of the same outcome count once. Where the sign of the error depends on a condition (dry against snow, say), direction is measured per condition. A pooled mean is not used to change output. A read-back is only as current as the store it reads, so each run checks the store's latest record against its own date and logs a gap. (Log: Cycle 2, Day 2.)
- **2026-12-20, §2.** An agent's change to code or config that a scheduled job executes is itself an act and needs the stage-4 pause: it lands on a branch with a PR the owner sees, and the scheduled job runs only reviewed code. A review-queue or handoff row filed after the change is already live is a record, not a checkpoint. A batched checkpoint channel is measured by closures; one whose named reviewer has no step that reads it is not functioning as a checkpoint. (Log: Cycle 2, Day 3.)
- **2026-12-21, §2.** A feedback signal is backtested on the system's own history, run by run, before it may change output. The backtest reports when it would have fired and what the next outcome was. A correction for measurement error is applied to misses in both directions and scaled to the size of the call. The sample minimum must be reachable within the signal's window. Build first the signal whose outcome is unambiguous, such as a source that keeps failing, and name the change it triggers and who approves it. This replaces the cycle-1 snow signal's "median SWE gain under 0.1 in" test. (Log: Cycle 2, Day 4.)
- **2026-12-22, §3.** A missing value is recorded with its reason, never dropped. Retrieval distinguishes "source says none" (a forecast of zero), "source gave no amount" and "could not parse", and each is stored as its own outcome. A record that keeps only positive values cannot show misses or true negatives, and its sample is chosen by the source. Where an observation is clipped (gains floored at zero), it is scored against a stated noise floor. (Log: Cycle 2, Day 5.)
- **2026-12-23, §4.** Identity is set per entry point, not per agent. An agent channel can run as its own user for anonymous or merely identified visitors and as the visitor once authenticated, so the access policy has one row per entry point and sign-in tier (identity, record scope, enforcement point). This narrows the 2026-11-23 line "an agent retrieves as its own running user": that holds only where the channel says so. Where enforcement depends on platform version (Apex at API 67.0+ defaults to user mode and user sharing; 66.0 and earlier to system mode), the version of each class is recorded as an access setting, and a version change is reviewed as an access change. (Log: Cycle 2, Day 6.)
- **2026-12-24, §2 (delivery).** A delivery channel is measured against its consumer's deadline, not by job success: count the runs whose output arrived before the reader used it. A fallback that serves most runs is the primary path and is designed, logged and checked as one. Each output records which path served it, and a trigger that starts another system's run records whether it was sent, refused or answered. Extends 2026-11-24 ("delivery must fail loudly") and 2026-12-17 (schedule is a claim). (Log: Cycle 2, Day 7.)
- **2026-12-25, §4.1.** A value's time stamp is not enough: each value records whether it is provisional (intraday, preliminary, subject to revision) or final, judged against the source's own calendar, including early closes and holidays. A date-only label on a provisional value is wrong in kind even when the number is right. The output prints the state ("intraday 12:51 ET") wherever it is not final, and a later run that sees a final value for the same period replaces the provisional one, not a second record with the same label. Extends 2026-11-25 (provenance per value) and 2026-12-12 (source's own time). (Log: Cycle 2, Day 8.)
- **2026-12-26, §4 (efficiency).** Efficiency is counted per output slot. Each slot maps to a retrieval source; a slot with none is a search path, and the design names it and counts its calls. A lookup whose answer rarely changes (a point-to-grid mapping, an ID resolution) is cached with a stated re-check interval, not repeated every run. Refetch uses the source's conditional-request contract (`If-Modified-Since`, 304) before any query-string variant; a cache-bust needs a written reason. A waste found in two cycles with its fix unbuilt is reported with its measured size each time, not restated. Extends the cycle-1 §4 efficiency line (log 2026-11-26) and 2026-12-12 (caching contract). (Log: Cycle 2, Day 9.)
- **2026-12-27, §3.** Narrows 2026-11-27. Inside a semantic layer the model emits a structured request (measures, filters, dimensions, a verified-query ID), never SQL text; code compiles it and injects tenant and caller scope, so scope is structural rather than checked. Compare text-to-SQL options on bare-model baselines as well as system tops, because the system around the model carries most of the score. A vendor semantic layer's record-sharing and identity behavior is treated as not enforced until its documentation states it per entry point, and every new interface over it (an MCP server, a query API) gets its own row in the access policy. (Log: Cycle 2, Day 10.)
- **2026-12-28, §3.** Extends 2026-11-28. A periodic source (a filing, an earnings release, a lifecycle table) carries a supersession trigger: publication of the next period marks every claim resting on it STALE, whatever its TTL. A claim with no TTL is counted as "not evaluated", never as current, and a freshness gate that reports zero stale while TTLs are open is reported as not run. A negative finding past its review date is a gate, not a flag, until the review is recorded. (Log: Cycle 2, Day 11.)
- **2026-12-29, §6.** Extends 2026-11-29. A source's admission record carries its access terms as fields a fetcher reads (rate limit, declared identity), not as code comments, so a terms change shows in the ledger. Where a host publishes machine-readable AI-usage preferences (IETF aipref vocabulary, still a draft: record its version), the verdict is stored with the robots verdict and the stricter of terms, robots and preference governs. A preference can restrict use; its absence or an allow never grants a right the terms withhold. (Log: Cycle 2, Day 12.)
- **2026-12-30, §6 (evaluation).** Extends 2026-11-30. An eval that grounds output in a reference file also tests that file. For each safety-relevant block (closures, alerts), one item checks it against an independent source, and an "open" or "clear" that rests only on the absence of an incident is graded absent. When a writer patches the reference before rendering, the patch counts as an eval failure of the stage upstream and is logged as such. It does not count as a fix. Repeat and history windows are set in days. A window whose comparison records are older than the window is reported as not run. Items are split into regression items, which block delivery and target close to 100%, and capability items, which are scored only. Each correction the system makes to itself seeds a new item. (Log: Cycle 2, Day 13.)
- **2026-12-31, §6 (observability).** Extends 2026-12-01. A validator checks completeness against a manifest of the blocks each run must produce (by weekday where the format varies); a missing block, a null age or a source failing three runs in a row is an issue that fails the run, so range checks that skip absent values cannot report health. A source failing past a set window (default 14 days) is removed or handed off, not refetched. A signal specified but not running counts as absent in review. (Log: Cycle 2, Day 14.)
- **2027-01-01, §6 (handoff).** Extends 2026-12-02. A failure trigger counts only where the run's status reads it: a wrapper that swallows the exit (`|| echo`, `continue-on-error`) cancels the ceiling, so the check is made at the outermost layer that reports success. Each escalation target is checked for closures: a fired trigger whose target has closed nothing in 14 days, or whose item waits on the owner past 14 days, goes to the owner as one batched finding with its age. (Log: Cycle 2, Day 15.)
- **2027-01-02, §6 (explainability).** Extends 2026-12-03. A release gate that passes a conclusion with a blank warrant, no ground roles or no approval is reported as not run, whatever it prints. Fields code can compute from records already held (the qualifier's weakest tier) are computed, not authored. Approval is a record of an identifiable reviewer, the decision (approve, change, reject) and the date, not a name slot, so it can serve as the human-review evidence a transparency rule may ask for (EU AI Act Art. 50(4) deployer duties, in force from 2 Aug 2026; scope is the owner's legal call). (Log: Cycle 2, Day 16.)

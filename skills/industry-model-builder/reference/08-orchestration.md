# 08. Running the work at scale

An industry model is hundreds of products and a hundred use cases. That is too much for one context, and too important
to trust to unchecked workers. The pattern below worked for 608 contracts and 15 research lanes. It applies to any AI
platform that can run parallel workers. Platform specifics are in section 5.

## 1. The pattern

1. **Files, not chat.** Every brief, input chunk, worked example and checker lives in a file. A worker reads them,
   writes **one output file per item**, and runs the item's checker until it reports 0 errors.
2. **Small chunks.**
   - Expert work (review, authoring, research): 1 to 3 products, or one lane, per worker.
   - Schema-constrained drafts: up to 8 items per worker.

   Chunk by domain, so each worker has the domain's context.
3. **Status from the output folder.** A status script counts finished, passing items. Never read worker transcripts to
   learn progress (they are huge), and never report work as running without checking that a worker exists for it.
4. **Relaunch only the unfinished items.** Per-item files make a stall or a spend-limit stop cheap: only the open
   item is redone. A dead worker can leave a half-written file, so re-run every checker over everything before merging.
5. **Verify, do not trust.**
   - Re-run every checker centrally.
   - Spot-check sources and domain claims by hand.
   - Treat worker summaries as leads.
   - Check counts against the files.
6. **The main session integrates.** Merging, curation, ranking and anything that touches the repo happen in one
   place, after the gates.

## 2. Model choice

**A fast model by default for lower-level work; a strong model only where it clearly adds value over a fast one.**
A fast model costs a small fraction of a strong one, so a fast-model worker is nearly free next to a strong-model one.
Tiers, not product names, are what the method fixes: use the models your platform offers at each tier.

| Work | Tier | Why |
|---|---|---|
| Product authoring from fixed taxonomy rows (waves, pull-forwards, deferred segments), up to 8 products a worker | A fast model by default; a strong model when the maintainers choose quality for a run | measured (section 2b): strong-model drafts needed a real fix in about 1 in 6 products, fast-model drafts in 9 in 10 (5 in 6 even for the simplest bronze); the strong model costs far more. Ask the maintainers which, with these numbers |
| Use-case drafting, 5 a worker | A fast model | the strong-model value review follows |
| Mechanical work: lineage text, renames a review log lists, link fixes, regeneration and gate runs, source checks, status, site-data copies, Word and README formatting | A fast model, a script, or the main session when it is a few calls | no judgment needed |
| Masters and anchors, the agent-facing deep dive, gold scores | A strong model | an error propagates to every reader |
| Research lanes (facts, regulations, dated drivers) | A strong model | the fast-model pilot FAILED (section 2b): research decides what exists, and its errors are the hardest to undo |
| Lens reviews, domain (cluster) reviews, the central pass | A strong model | see the evidence below |
| Use-case value reviews | A strong model | the numbers go public |
| Regulations panel (asks read at the primary source) | A strong model | article-level accuracy |
| The overseeing (main) session | A strong model | canon rulings, conflicts, go-live checks |
| A mid model | second-line work only (section 2b) | tested as a domain reviewer: much cheaper and faster than a strong model, finds most omissions, but checks half as many facts and is lenient on structure. Use it for consistency, duplicate and wording sweeps, site copy and first-pass triage before a strong-model review; never as the last check on structure, keys, legal facts or public values |
| The strongest available tier | ask the maintainers first | higher price; may be best and fastest in a pilot |

**Evidence (Health Care R1).** Strong-model reviews of fast-model-written products found agent questions that read
health data, a column that showed a patient's restriction (EHDS Art 8 forbids it), mixed measurement units and inputs
with no source. Strong-model reviews of fast-model use-case drafts cut claimed value by about 60% and fixed double
counts, formula errors, a misread study and two-controller breaches. A fast model is the right author; a strong model is
the right reviewer.

**Switching models.** A worker's model can change at any time: workers start fresh from the briefs, CANON_NOTES and the
review logs, so nothing is handed over. Change the overseeing session's model only at a session boundary, never in the
middle of a stage. Keep the same brief and the same checker for workers on different models, and let the strong-model
central pass even out what they decided.

## 2b. Measured tests and the gates they set

Settle a cost-versus-quality choice with a small measured test on one slice before scaling it, then write the result
here. Results so far:

| Test | Result | Rule |
|---|---|---|
| Fast-model research lanes, strong-model domain review as the repair (Shipping and Logistics: six domains) | the research quality gate (material changes + additions <= 25% of the lane's proposals) failed in every domain (69% to 123%); 5 to 14 wrong facts a domain (standards, identifiers, resolution numbers; the EU regulations themselves mostly held); missing core records in every domain | research lanes run on a strong model; a fast-model lane plus a full strong-model repair costs about the same as a strong-model lane and is riskier |
| Same research scope, strong-model lane vs fast-model lane (ports) | the strong model found more products (31 vs 22), key columns, regulations (9 vs 4) and URLs (74 vs 33), at a higher cost and time | depth and verification are what the extra cost buys |
| Strong-model "gap passes" after fast-model lanes | most of their products survived the later review untouched; they found whole missing building blocks | keep one strong-model gap pass per pack, reading every lane's output, with an "executive gaps" list |
| Mid model vs strong model as domain reviewer, same brief | the mid model was several times faster and cheaper, checked 20 facts (9 unverifiable) against 40 (2 unverifiable), and passed the gate at 57% against 77% | a mid model for sweepable second-line work only (table above) |
| Strong-model product authoring vs fast-model authoring, same briefs, checker and strong-model cluster review | real authoring defects found by the review: strong model about 1 in 6 (none in keys, layers or grains), fast model 9 in 10 and 5 in 6 on a batch screened as the simplest (invented dates, unlinked keys, metrics on undefined codes) | the maintainers choose per run; screening "simple" products for a fast model did not make it safe, so a mixed plan needs a reason other than simplicity |
| Strong-model value review of live use cases (templates/value-review-brief.md) | the reviews cut the claimed value of drafted use cases by well over half in every pack reviewed | mandatory for every pack before its values go live |

**Right first time vs fix in a later sweep (the open-source rule).** For speed, accept errors a later
sweep fixes without rework; never accept errors that are hard to undo once published or open-sourced.
- Right first time (a strong model, gates, the maintainers' sign-off): the taxonomy (domains, masters and anchors, keys and
  identifiers, grain, layer, R1 closure), every id and use-case slug (published links and pins freeze them), horizontal
  bindings, the legal and privacy architecture (two-controller, unbundling, GDPR special categories, inside information),
  licence-clean text (no copied standard text), and no client, prospect or employer names anywhere, git history included.
- Fixable in a sweep (cheapest adequate model, then the sweep): use-case wording and examples, value numbers before the
  value review, extra use cases past R1, R2 depth, metric choices, descriptions and site copy.

**Gates before anything goes public:** the automated gates; the value review; a public-exposure scan of the site data
(client and company names, values against the reference institution's size, unverifiable claims); a licence scan for
copied standard text; and a maintainer's approval after a local preview. Before open-sourcing a repository: publish a clean
squashed export, never the working history (it holds removed names and internal notes).

## 3. Failure modes and what to do

| Symptom | Cause | Response |
|---|---|---|
| Workers hang at their first tool call | an intermittent safety-classifier timeout | Stop them and relaunch at most two per message, staggered |
| Every worker stops with HTTP 429 | a spend or rate limit | Push finished work first. Relaunch only the unfinished items once the limit resets. |
| A worker reports "done" but the files fail checks | a dead or rushed worker | Re-run the checker over everything and relaunch the failures |
| Research lanes return thin sources late in the run | the shared web-search allowance or rate limit is used up | Brief lanes to fetch primary pages directly, and record what they could not check |
| An item reported "in flight" is missing | no worker was ever launched for it | List the live workers and count the files. Never report from memory. |
| Every worker stops at once (ENOTFOUND, a network drop, a sleeping laptop) | an API outage or a lost connection | Resume each by SendMessage to the same agent: it keeps its context, and its edits are on disk (section 3g) |
| A batch shows 0 of n written long after its launch | a worker idling on its own background work | The stall check: resume it by message (section 3g) |

## 3b. Large authoring runs (from a run with 9 lanes, 41 authoring batches, 7 reviews and 17 use-case batches)

- **Prompts come from the plan file.** Generate each worker's prompt from `author_plan.json` (or the use-case plan) and the
  index. Two hand-typed prompts shifted product names by one; corrections reached the workers before they wrote, but
  only because they were sent at once.
- **Batch by chain.** Give one worker 3 to 5 products of one domain chain (bronze to gold), so it writes the names its
  neighbours will read. Masters and reference data go in the first wave.
- **Relay, do not wait.** When a worker reports a fact others need (no `utility_account_id` key exists; a code list; a
  column type; an event-grain rule), send it with SendMessage to the running workers it affects. Keep a list of every
  outside-cluster item in `STATE.md` and close each one.
- **Review by cluster once a domain is complete.** One expert reviewer per domain cluster (`templates/review-brief.md`)
  fixes joins, shared names and code lists, grain, aggregation and tiers across the cluster, and lists what it needs
  outside. In this run reviewers revised 145 of 151 new products: drafting alone is not the standard.
- **Overlap phases.** Start use-case authoring as soon as a use case's products exist (the batch checker reads metric
  names from the definitions), and re-check against the generated contracts at the end.
- **Each worker its own scratch folder.** Workers that shared one overwrote each other's helper scripts.
- **Keep the cap in view.** 20 concurrent agents: as each finishes, launch the next batch, review or use-case batch, so
  the slots stay full without exceeding it.

## 3c. Cluster reviews at scale (from the Energy and Utilities run: 13 strong-model reviews of 332 products)
- Collect every author's taxonomy notes into one REVIEW_NOTES.md section per cluster while authoring runs; reviewers
  start from their cluster's known defects.
- Launch a cluster's review as soon as all its products are written (`review_plan.py` READY), not after all authoring.
- When a reviewer finishes, relay its "outside my cluster" items to the reviewers still running (SendMessage); fix the
  items whose cluster has finished yourself; keep the list in `outside_items.md`.
- After the wave run `scripts/postreview_fix.py` (key examples, CDC uniqueness, subdomains, index) and then
  `check_product.py --all`.
- Canon lines about another product's key say that the owner's file wins; rewrite them when the owner lands.

## 4. Pacing

Launch in waves (wave 1 functional, wave 2 sector), so the second wave can be briefed with what the first found. Keep
the platform's concurrency cap in mind (for example 20 concurrent subagents).

**Two runs at once.** Each run takes half the agent cap. When a spend or rate limit nears, stop launching, let in-flight
work finish, and arm a wake-up (a background `sleep` to just after the reset) so the run resumes by itself. Before
pausing reviews, snapshot the product files: a review cut off by a limit is re-run in full against the snapshot, never
trusted half-done. Leave each run's status in the shared notes folder so the other run and the overseer can pace. Write
shared reference lists (code lists other batches will fk to, such as a transport mode list) in the first wave: parallel
batches otherwise leave cross-batch alignment work for every reviewer. Expect about 1 in 15 workers to need a relaunch.
Tell the maintainers when a run will take hours, and send short progress notes rather than leave them waiting in silence.

## 5. Agent-platform specifics (as run on a coding agent)

- Launch workers with the platform's agent tool, in the background, one brief per lane. Their completion arrives as a
  notification, so do not poll with sleep.
- Custom agent definitions are not picked up mid-session, and a worker's reasoning effort cannot be tuned. Choose the model instead.
- Wait for long jobs with a background command that exits when a condition is met.
- Worker transcripts are stored by the platform under its project data folder (`subagents/agent-<id>.jsonl`). A one-line file means it never started.
- Only use agents when the maintainers have asked for a team or the task is clearly parallel. Otherwise work in one session.

## 3d. Horizontal packs (from the CVM and Marketing run: 7 lanes, 1 lens review, 46 batches, 8 reviews, 17 use-case batches)
- Batch an industry's anchors and overlays together by industry (`make_plan.py` groups on `industry_scope`), and the
  universal core by domain chain, so one author writes the names its neighbours read.
- Review the universal core by domain and each industry's products by one expert in that industry (telco, banking,
  energy), with the industry's rules named in the prompt; launch each cluster's review as soon as it is complete.
- Relay cross-cluster findings to running reviewers with SendMessage (a new anchor without a reader, a renamed source
  key), and keep canon decisions in one CANON_NOTES file that every worker re-reads.
- Use a strong model for the masters and anchors, the agent-facing deep dive and the gold scores; a fast model for the
  rest. That kept the cost of a whole horizontal run low.

## 3e. Spend limits (from the contact-centre run: 7 lanes, 41 batches, 9 reviews, 19 use-case batches, 6 expert reviews)
- Strong-model reviews are the expensive step. Nine cluster reviews launched together use a large share of a usage
  allowance in minutes. When a limit is near, launch reviews in waves of 4 or 5 and check usage between waves.
- To stop a reviewer at a limit, stop it (TaskStop) and record which products it had finished. Resume it later with a
  prompt that names the finished products and carries the outside-cluster items still owed to it; its edits are already
  on disk. Four reviewers resumed this way and the checker stayed green.
- Write a PAUSE POINT section in `STATE.md` with numbered resume steps before any planned stop, so a restart (by a
  scheduled job or a new session) needs no conversation history.
- Size the review effort by products and overlays, not by the earlier horizontals, and offer the leaner review plan
  (reference/11 section 13) when the allowance is short.

## 3f. Identity and bookkeeping (from the cyber-resilience run: 9 lanes, 51 batches, 8 reviews, 23 use-case batches)
- **Freeze every taxonomy id before the first author starts**, the lens review's additions included
  (a local `research/ids_frozen.json`). Additions written after the freeze shifted later ids while briefs already named them; a
  product found later takes the next free id (DP188, DP189), and a retired id is never reused.
- **Keep a batch-to-agent map** in the run log (batch, agent id or name, launched at, products). One relay meant for the
  author of B09 went to B13; with the map, a relay names its batch and goes to the right worker.
- **File review notes by product id, not by cluster id.** The review plan changed from 12 clusters to 8 and notes filed
  under cluster ids had to be re-sorted; `REVIEW_NOTES.md` keyed by DP id survives any regrouping.
- **Security readers are checked like personal-data readers.** `check_product.py` refuses a `restricted_readers` entry
  that is not one of the product's consumers and warns when no column is `sens: restricted`; status scripts pass the
  same `--industry` so the persona canon applies.
- **Metric requests carry their use case.** A reviewer cannot cite a metric that does not exist yet, so the request
  names the use case, the display name, unit and direction (and the stand-in it `replaces`);
  `apply_metric_requests.py --attach` adds the row once the metric lands and lists every landed metric no use case
  cites (cyber: 17 of 18 had been left uncited).

## 3g. Releases, stalls and outages (from the telecom run: 17 lanes, 4 lenses, 114 authoring batches, 20 cluster reviews, 3 use-case reviews)
- **Release waves.** A later release (R2) is one wave of depth-sorted batches. `make_plan.py --release R2` sorts each
  domain's rows by R2 depth, so most of a batch's inputs are inside it or already written; `ready.py --release R2`
  lists a batch only when every R2 input outside it is written. Launch from that list as slots free (cap 20).
- **The stall check.** At every completion notification, run `status.py` (`--release R2` in S3). A batch with 0 of n
  written for over 30 minutes is resumed by message to its agent (the batch-to-agent map names it). In one R2 run a
  fast-model author sat 75 minutes "waiting on its own background work" with nothing written, holding three
  dependent batches. Check the partial and the not-started batches every time, not only at the end.
- **Resume, do not relaunch.** After an API outage or a sleeping laptop, send each stopped agent a message
  (SendMessage to the same agent id): it keeps its context, and its edits are already on disk. In one run all four lens
  reviewers died at once on an API outage (ENOTFOUND), and in another five cluster reviewers stopped in a network drop. All
  resumed this way, with no work lost. Relaunch from the prompt file only when an agent cannot be resumed, or when a
  review left no log file.
- **Before a planned pause**, write a PAUSE POINT section in `STATE.md` (what is done, what is running with its agent
  ids, the next steps in order; `templates/STATE.md`) and push a work-in-progress commit to the working branch, not to
  main: a half-built release does not pass the gates.
- **The planning-lane rewrite race (S1).** A research lane rewrote its output file three minutes after proposals v0 was
  built, so the domain review read v0. Build the proposals only after every lane has reported. Record each lane file's
  modification time in the proposals file. If one changes after the build, rebuild and translate the review's ids by
  name (with a local translation script: withdrawn proposals are dropped, added ones placed).
- **Relay cross-cluster items as they land.** Send each finished reviewer's outside-cluster items by message to the
  reviewers still running, at once (section 3c). The release's central pass takes the rest, rewrites the lineage
  readers (`scripts/lineage_readers.py --write`) and runs `postreview_fix.py`'s example compare: example drift across
  batches (three tower-lease formats; operator site ids on tower-hosted rows) survives every per-product check.

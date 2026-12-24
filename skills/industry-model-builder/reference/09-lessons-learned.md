# 09. Lessons learned (each produced a rule)

Each entry records what happened, the damage it did and the rule that prevents it. New entries go here and into
`CHANGELOG.md`; the rule itself goes into the chapter it belongs to.

## Taxonomy and identity

| What happened | Rule |
|---|---|
| The supplied Financial Services taxonomy had 7 domains. The review found capabilities with no home and re-cut them into 14. | Run an independent lens review of the domain split before authoring (`04` section 5). |
| `metadata.businessContext.domain` ended up with 18 spellings for 14 domains. | One exact title string per domain, from `industry.yaml`; the generator never types a domain name. |
| 52 of 80 `customer_id` columns pointed at Customer Demographics, not the Customer Master; 79 `instrument_id` columns pointed at a base reference extract. Only about 57% of shared-identifier columns hit their book of record. | Fix a book of record for every shared identifier in the taxonomy, before authoring (`04` section 3). Run `repoint_audit.py` at every gate. |
| `product_id`, `contract_id` and `account_id` each carried two or more meanings. | One identifier, one meaning. Prefix the variants. |
| Masters sat in silver and gold while bronze products joined to them: 168 upward references and 12 cycle-forming ones. | Place identity masters in the lowest layer their consumers need. The generator refuses upward edges. |
| Versioned masters keyed on (id, valid_from) left 389 id-only joins that OSI cannot express. | Give versioned masters a current-view port keyed on the identifier alone. |
| A key audit by pattern reported 94 "snapshot keys without a date"; checked against the declared grain, only 1 was real. | Judge keys against the grain sentence, not by column-name patterns. |
| Two curated keys had no time component (DP517, DP570). | The checker rejects a snapshot or versioned grain whose key lacks its date. |
| Seeded taxonomy lineage pointed at higher layers (15 violations). | Validate lineage direction when seeding, not after generation. |

## Contracts and generation

| What happened | Rule |
|---|---|
| `relationship: reference_data` is not in the schema enum. | Allowed values are `direct_consumption`, `lookup_enrichment` and `aggregation`. |
| Merging a regenerated pack would have overwritten conventions others had added on `main` (capitalised layers, `array` types). | Read the latest `main` before regenerating; the generator adopts the conventions in force; `carry_lineage.py` keeps the existing edges (757 kept, 0 lost). |
| Hyphen-aware text wrapping turned "segregation-of-duties" into "segregation- of-duties" in YAML. | Wrap with `break_on_hyphens=False`. |
| A rewrite of `catalogue.csv` failed to round-trip because the file uses CRLF line endings. | Prove a byte-identical round trip before editing any generated CSV. |
| The engine supports no plain `count` aggregation, and booleans in filters are lower case. | Use `count_distinct` on a key; write `flag = true`. |
| Financial Services stayed on FLUID 0.7.2 and Forge Engine 0.8.0 while the engine moved to 0.30.1, whose schemas accept only 0.7.3 to 0.7.7. | Pin the newest stable version at creation. Re-check at every refresh. Plan migrations as their own phase. |
| A Forge Engine release installed on Python 3.9 with `--ignore-requires-python`, then crashed at start-up on PEP 604 type syntax. | Releases from 0.27 need Python 3.10 or later. |
| 35 UK contracts always warn under `--strict` because the engine's region map has no UK entry. | Record known engine limitations in the pack README and in the hand-over. |

## Use-case research

| What happened | Rule |
|---|---|
| Wave 1 functional lanes leaned to risk, regulation and the big retail and markets businesses. | Always run sector lanes and a cross-industry lane as well. |
| Lanes wrote problems in the first person and at 60 or more words; the repository's use cases are third person and short. | Rewrite problems to at most 35 words, neutral voice, before emitting YAML. |
| The token-overlap merge missed near-duplicates ("historic lending redress" and "motor finance commission redress"; "open banking API operations" and "open banking payment initiation"). | Read every pair in the same cell and alias them by hand. |
| Three use cases had no product declaring a usable metric. | Add metrics to the contracts (counts and filtered ratios on real columns), re-run every contract gate, and update `catalogue.csv`. |
| New use cases reached businesses (markets, custody, insurance, leasing) that the pack's "retail and commercial bank" reference institution did not run. | Widen the reference institution, keep the original figures and flag the change for review. |
| Website links to the interactive page opened only for its owner. | Point reviewers at the repository. Share pages explicitly before sending a link. |

## Process

| What happened | Rule |
|---|---|
| Work was reported "in flight" that had no worker. | List the live workers and count the files before reporting. |
| A push went to `wip/fs-additions-p1`, not `main`, hidden by "Everything up-to-date". | Check `git branch --show-current` before every push, and `git ls-remote` after it. |
| A shell batch silently skipped 54 contracts with unknown domain ids. | Batch tools fail loudly on the first unknown id. |
| An `rsync` swept a 138 MB ontology clone into the workbench. | Never sync caches or clones wholesale; `.urlcache/` and ontology clones stay out of git. |
| A temporary scratch folder was wiped after about three days and took tools with it. | Keep the durable state in the repo's `workbench/<pack>/` or the build folder, never only in scratch. |
| The spend limit stopped every worker at once, three times. | Per-item outputs and a status script; push finished work before launching more. |
| A model switch mid-programme risked losing the thread. | Keep `workbench/<pack>/STATE.md` current: verified state, ranked issues, what is in flight, slips to re-check, environment notes. |

## From the first large extend run (skill v1.1.0)

| What happened | Rule |
|---|---|
| An unquoted comma in an `industry.yaml` flow mapping cut the HSE and governance domain titles to "Health" and "Risk", and cut sector descriptions, an area label, key meanings and lane labels. | Quote any value with a comma or a colon; `_industry.check_entries` now refuses an entry with an empty value. |
| Bronze CDC products hold one row per version, so uniqueness on the entity key fails on real data (published products too). | Uniqueness is key plus change time for CDC products (the generator's default), or the declared `unique` key. |
| A non-additive window on distinct counts (copied from the DP001 exemplar into 20 products) counted only the entities that changed on the last date. | No non-additive window on a distinct count; fix exemplars before authors copy them. |
| Sums and status counts over CDC versions double counted. | `current_version_flag` on CDC products and every metric filtered on it; the checker warns on a sum over a CDC table. |
| Averages flagged non-additive read only the latest date's events. | Non-additive on avg, min, max or median only for snapshot grains. |
| Twenty-odd columns shared a name with different code lists or types across products. | One name, one meaning: `check_product.py --all` reports clashes; new products rename, published ones record the exception. |
| Authors added inputs the taxonomy rows missed (FX rates, masters, evidence products) in about half the products. | Taxonomy rows list the standard inputs: the FX and index product for any amount converted, the masters for every party, the evidence product for any proof. |
| Columns were kept with no source (late-delivery damages, connectivity credits). | Every column has a source, or it is dropped and logged as a gap. |
| Four products were found missing during authoring. | Add them as fixed-ref rows (next free id), so no authored id moves. |
| The source check ran when 4 of 9 lanes had landed and was not re-run before the merge. | Check sources after the last lane; `merge_usecases.py` warns when the check is older than a lane file. |
| The use-case emitter wrote its default currency, not the pack's, and lane function codes (`real_estate`, `ops`) were not valid folders. | `industry.yaml` `currency` and `function_map`. |
| An author added a regulation only to clear the checker's warning. | The warning is information, not a target; the bar may be set per industry with a reason. |
| Regulation names were spelt two ways across batches. | Normalise to one spelling per instrument before emitting. |
| The pinned Forge Engine (0.27) needs Python 3.10+; the machine had 3.9. | Validate against the wheel's schema and the local engine; CI runs the pinned one; say so. |
| Workers sharing a scratch folder overwrote each other's helper scripts. | One scratch folder per worker. |
| Two prompts typed by hand shifted product names by one. | Generate prompts from the plan file and the index. |
| The use-case checker needed the generated catalogue, so use-case authors waited for generation. | check_usecase_batch.py and show_batch.py read the definitions (`--products`); author use cases while the reviews run, re-check after. |
| The website read each use case's research-lane products, not the authored ones. | build_repo_research.py writes the authored products into the library the site reads. |
| A generator copied from another pack lacked the masking the standard asks for; the deep dive showed unmasked personal data. | Check the generator against reference/05 before the first run; FLUID 0.7.6 masks before landing, so restrict columns for general readers and mask only what may be transformed. |
| Reviewers' cross-cluster findings arrived after other reviewers had finished. | Relay each finished reviewer's "outside my cluster" items to the reviewers still running; fix the rest in one pass after the wave. |
| A canon line about a key format, written before the owner existed, contradicted the owner. | The owner's file wins; rewrite the canon line when the owner lands. |


## From the CVM and Marketing run, the first industry horizontal (22 November 2026, skill v1.5.0)

| What happened | Rule |
|---|---|
| Seven lanes overlapped heavily on the universal core (three proposed a protection anchor, three a switching anchor, two a claims register). | A horizontal's taxonomy is curated row by row: each row names the proposals it takes and the script fails when a proposal is neither used nor dropped (the cvm-marketing run's taxonomy draft script). One anchor per entity, multi-industry. |
| The lanes and the first taxonomy applied the overlay test by lane: credit, insurance, home moves, contract ends and regulated notices were filed as banking or energy overlays. | The overlay test asks which industries a rule or signal binds, not which lane found it. Telcos sell handset credit and device cover, energy retailers appliance cover; all see home moves and contract ends. Five overlays became universal (reference/11 section 3). |
| The independent lens review found that every gold score lacked its label, its treated and control outcomes and its industry features, and that two protection paths broke the rule. | In a horizontal the lens review asks "can this score be trained from its inputs" and "which products could turn a protection flag into a targeting input" (templates/taxonomy-lens-brief.md). |
| Fast-model authors copied `product_kind` and `industry_scope` from the research entries instead of the fixed taxonomy row (two products). | `check_product.py --taxonomy-rows` refuses a definition whose fixed fields differ from its row; status scripts pass it. |
| An author hashed `contact_point_id` at landing, which would have broken every join to the contact-point register. | Keys are never masked; only raw values (email, phone, device ids) are hashed. Said in the author brief. |
| The generator from 1.4.0 wrote no column restrictions; a customer horizontal is personal data almost everywhere. | The generator writes `policy.authz.columnRestrictions` for every unmasked pii column (stewards plus `pii_readers`; the AI agent gateway denied). |
| The universal row carried half the library, so a cell cap of 9 blocked two 14-point trust use cases while 9-point ones ranked. | A horizontal sets a higher cell cap (11) and a universal cap that leaves the industry floors whole (reference/06). |
| `industry.yaml` written by hand had unquoted commas in two key meanings; nothing read it through the loader until the use-case merge. | Run the `_industry` loader as the Phase 0 gate (reference/07). |
| Use-case authors started before the gold scores existed and dropped them from retention and cross-sell use cases. | Start use-case batches that need a product only once its definition exists (plan by the products each batch needs; uc_plan), or re-attach after (reference/06). |
| Canon prose named product ids that the lens review's additions had shifted (DP005 for the exchange-rate reference, which became DP006). | Generate every id in a canon file from the index, or name products by name only in prose. |
| Batches were written to `launched.txt` before the launch call, and twelve sat unlaunched for a while. | Record a launch in the same step as the call. |
| FS bindings named products by guess (DP109 "Retail Loan Account" is a deposit accrual product). | `build_bindings.py` checks every bound DP id and name against the vertical's catalogue; run it at the taxonomy gate. |


## From the Contact Centre and Service run, the second industry horizontal (23 November 2026, skill v1.6.0)

| What happened | Rule |
|---|---|
| The contact centre masters records CVM only anchors (interactions, complaints), so the same entity is an anchor in one horizontal and a core master in the other. | A horizontal masters what its function's systems own and anchors the rest; the crosswalk records horizontal-to-horizontal links (6 to CVM) beside the vertical bindings (reference/11 section 11). |
| Adding taxonomy rows after the lens review shifted every later id, and briefs already named the old ids. | Freeze ids once the taxonomy is agreed (`research/ids_frozen.json`); a new row takes the next free id and a retired id is never reused. |
| Two horizontals share product names by design, and 11 contract ids clashed with CVM in `check_repo.py`. | Namespace a horizontal's contract ids with its pack prefix (reference/05 section 1); run check_repo at the first generation. |
| The generator copied from CVM had no AI tier `none`, which the voiceprint register needed. | The generator implements every tier in reference/05; test a `none` product before the full run. |
| `consumers` were free text, so one role could be spelt several ways across 41 batches (1.4.0 Next item 3). | A persona canon in `industry.yaml personas`; `check_product.py` refuses others. |
| The canon file named ids that later moved. | Generate the canon's keys table from `industry.yaml` and the index (`make_canon.py`), keep the decisions section by hand. |
| The lens-review template had no horizontal questions. | `templates/taxonomy-lens-brief.md` now has them. |
| Row-level unbundling (operator_role on energy network rows) had no key in the compact definition format. | Until a `row_filters` key exists, write the filter into column text, ai_instructions and extra_dq, and say so in the review brief. |
| Nine strong-model reviews launched together hit the usage limit within minutes. | Waves of 4 or 5 when a limit is near; stop and resume with a prompt carrying the owed items (reference/08 section 3e). |
| postreview_fix proposed 17 rewrites of example values, all noise. | Compare formats, not word lengths; skip `*_code` keys. |
| The schema used for validation lived in a scratch folder. | `scripts/validate_pack.py` with the schema in `scripts/schemas/`. |
| The deep-dive compliance panel counted only masked fields ("0 of 7"), though the generator restricts unmasked personal data. | The site contract carries `compliance.restricted`; the panel counts masked or restricted fields as protected. |
| Reviewers trimmed more than 20 texts over their length limits. | Next: length limits in `check_product.py` (CHANGELOG Next). |
| The sponsor wanted the Core and Rings landing without the lifecycle view. | `site.lifecycle_view: false` in `industry.yaml` (site contract `lifecycleView`, horizontals default true). |


## From the Cyber Resilience run, the third industry horizontal (24 November 2026, skill v1.7.0)

| What happened | Rule |
|---|---|
| The main checkout held another session's uncommitted vertical; "git checkout main" would have disturbed it. | Work in your own git worktree from `origin/main` when the checkout is busy (SKILL.md "Before you start"). |
| With four overlays, floors of 15 per industry plus 40 universal filled the 100 and left nothing to rank. | Industry floor = min(15, (100 - 40 - 12) / overlays), rounded down (reference/11 sections 6 and 13). |
| The verticals already master the function's own records (FS ICT assets, register of information and incidents; E&U incidents), so "never re-master" read as "anchor them". | For a function the verticals model as a corporate function, the horizontal masters it and the vertical products are equivalents; industry entities stay anchors (reference/11 section 13). |
| Exploit detail, detection logic and exposure needed the same reader control as personal data, and the definition format had no key for it. | `restricted_readers` in the definition, checked by `check_product.py` and written by the generator into column restrictions (reference/11 section 5). |
| Lens-review additions were written after authors started, and shifted later ids that briefs already named. | Freeze every id, lens additions included, before the first author starts (reference/08 section 3f). |
| A relay meant for the author of B09 (DP085) went to the agent writing B13. | Keep a batch-to-agent map in the run log (reference/08 section 3f). |
| Review notes were filed by cluster id; the plan went from 12 clusters to 8 and the notes had to be re-sorted. | File review notes by product id (reference/08 section 3f). |
| `check_usecase_batch.py` warned "ctx has 3 sentences" on all 52 universal use cases, whose third sentence reference/11 requires. | In a horizontal the "Industry nuance:" sentence is not counted (1.7.0). |
| A multi-file checker run reported 95 use cases for 100 (per-file runs totalled 100). | The checker counts each file once, reports unreadable files and repeated slug keys as errors, and prints the use cases authored in `repo_authoring/` beside the count (1.7.0). |
| `build_library_data.py` dropped the lanes' `industry_nuance`, so authors wrote nuance lines from general knowledge and the expert reviewers rewrote them (23 in one review alone). | The library carries `industry_nuance` and `show_batch.py` prints it (1.7.0). |
| `postreview_fix.py` proposed 51 example rewrites, all noise (an example for a health service replaced by the telco one). | A same-family example with context in its value is left alone; `--dq-only` runs the CDC uniqueness fix alone (1.7.0). The 11 it still flags are different key families or layouts, worth a look. |
| 17 of 18 metrics the use-case reviewers requested were added to the products but never cited by the use case that asked (found at Phase 9 from "5 use cases have only one metric"). | A request names its use case and row; `apply_metric_requests.py --attach` wires it and lists every landed metric no use case cites (reference/08 section 3f). Fixed in the pack as 1.0.1. |
| The website's lifecycle ring is hard-coded to the CVM customer lifecycle; with the NIST CSF ring the website tests failed (87 of 90, with the grid issue below). | Ask at Phase 0 whether the site can draw the lifecycle; until the ring is generic, `lifecycle_view: false` (reference/11 section 8). |
| A website test assumed every horizontal serves consumers, and an illustrative cyber placeholder sat in the grid. | Fixed on the website (53554a6): the business-only grid test checks consumer horizontals only; placeholders go when the real pack lands. |
| Authoring wave 2 cost far more than projected from the earlier horizontals. | Size the effort by products and overlays, and offer the leaner review plan when allowance is short (reference/08 section 3e). |

## From the CVM and Marketing 1.1.0 additions (1 December 2026, skill v1.7.1)

| What went wrong | Rule |
|---|---|
| A new duty (CCD2 Articles 35 and 36, from 20 November 2026) was first sized on the whole credit book, but the Directive does not apply to agreements existing on that date (Article 2(2), point (l)). | Before sizing a value model on a new instrument, read its scope and transition articles: which contracts and firms it binds, and from when. Say it in the ctx or the driver basis, and never withhold the duty itself from a control group (stagger only what is added). |
| Re-running the 1.7.0 source check on an older pack also fetched the lanes' dossier citations, and the published "unique sources" count moved from 174 to 241 with no use case changed. | Read the research README diff before publishing; `build_repo_research.py` should count use-case sources apart from dossier citations (CHANGELOG 1.7.1, Next 3). |

## From the Telecommunications run (S1 to S3), the first two-release vertical (1 December 2026, skill v1.8.0)

| What happened | Rule |
|---|---|
| S3: re-ranking the live library to 100 for R2 would have taken 14 live, reviewed use cases off the website (ranking target 100, caps). | `curation.json pin` keeps every published use case; `merge_usecases.py` ranks pinned ones first. A target above 100 is the sponsor's decision (telecom: 120) (reference/06 section 4). |
| S1 to S3: the canon's key-owner table, typed by hand in S1, named DP145 as the owner of `collection_case_id`; DP135 owns it. Found in S3. | Generate the canon's key-owner table from `industry.yaml` keys and the index, or check it against them; never type owner ids by hand (CHANGELOG 1.8.0 Next 3). |
| S3: R2 authors dropped real instruments (WEEE, GPSR, ESPR, the right to repair, IFRS 16, IAS 2) because the dossier covered only R1's domains. | Extend the dossier for each release's domains before its authors start: one strong-model pass, each instrument verified at its primary source (reference/02 section 5). |
| S3: a fast-model author idled 75 minutes "waiting on its own background work" with nothing written, holding three dependent batches. | The stall check: `status.py` at every completion; a batch at 0 of n for over 30 minutes is resumed by message (reference/08 section 3g). |
| S3: the generator has no `weekly` refresh class, so weekly builds (DP259, DP448, DP450, DP451) declare `daily`, and their freshness check would warn six days a week. | No rule change yet, because the fix is in the generator and the checker: a `weekly` class is CHANGELOG 1.8.0 Next 2. |
| S3: example drift across batches (PAG-TOWER, PAG-PIL and TWR for tower lease agreements; NS- site ids on tower-hosted rows) passed every per-product check. | The release's central pass runs `postreview_fix.py`'s example compare and applies the true fixes (reference/08 section 3g). |
| S3: a later-release batch could not start until its R2 inputs existed. | `make_plan.py --release R2` sorts each domain's rows by R2 depth, and `ready.py --release R2` launches a batch only when every input outside it is written (SKILL.md "Releases"; reference/08 section 3g). |
| S3: re-binding the horizontals left their gap registers stale (cyber G01 still said "no telecom pack"; G16 said roaming data is held nowhere). | Re-binding a horizontal refreshes its gap register (`build_library_data.py`, `build_repo_research.py`) in the same release (reference/11 section 15). |
| S3: rebuilding cyber's research folder to fix two gap texts stamped today's date on its research date and on every use case's "added" status; cyber's `merged/` outputs had never been committed. | Rebuild another pack's research with `build_library_data.py --today <its research date>` and diff the result; commit `merged/library.json` and `top100.json` (reference/07, gates added in 1.8.0). |
| S3: the DP054 quote metrics were requested in R1, landed by a reviewer in R2, and superseded by the R2 funnel DP061; `apply_metric_requests.py` then listed them NOT CITED. | A request that a later release supersedes moves to `_metric_requests_superseded` with its reason (reference/06 section 8). |
| S3: the seven R2 reviews renamed about 20 R2 columns whose names clashed with R1 code lists. | A later release keeps the earlier release's names; a different list needs a different name, and the R2 side is renamed (reference/05 rule 12). |
| S3: the first gate to fail on R2 was `tests/test_site_export.py`, which pins the live telco counts (351 products, 100 use cases). | A release of a live industry updates the test's expected counts in the same commit; the test keeps pinning live counts (reference/07). |
| S2: masters and status-changing streams had to share one shape across 77 batches, and two ERP time-dependent masters (DP137, DP143) hold future-dated versions. | Masters are bronze CDC version tables: `current_version_flag`, `unique` [key, `changed_at`], every metric on current versions; an ERP time-dependent master flags the version in force today (reference/05 section 4). |
| S2: telecom's anchors of the horizontals' records were drafted with invented key formats and lists (DP496 `case_id` CSE- for contact-centre's CASE-2026-11-0091234; DP495 SIC- for cyber's INC-2026-11-000412); the R01 review replaced them. | An anchor carries the source pack's key formats, never invented ones (reference/11 section 4). |
| S2: the canon treated `msisdn`, `imsi`, `eid` and `imei` as keys, but their masters already had another key (`number_id`, `iccid`, `equipment_id`), so the checker failed the second key and no reader could fk to it . | `msisdn`, `imsi`, `eid` and `imei` are attributes with no fk, not pack keys; readers join on `number_id`, `iccid`, `subscription_id` or `equipment_id`. A pack key is a master's primary key (reference/05 rule 8). |
| S2: a canon example (`partner_network_id` ESPTE) looked like a real Spanish operator's TADIG code . | Only ITU test-network (MCC-MNC 001-01) and fictional identifiers in examples (reference/05 rule 13). |
| S2, found again in S3: telecom's anchors of horizontal records used their own code lists (DP495 and DP496 in R01); in S3 the R14 review moved DP500 to CVM's channel spellings and DP504 to HR's competence scopes (the telco list into its own column). | An anchor uses the source pack's code lists, never its own (reference/11 section 4). |
| S1: a research lane rewrote its output file three minutes after proposals v0 was built, so the domain review read v0. | Build proposals only after every lane has reported; record each lane file's modification time; if one changes, rebuild and translate ids by name (reference/08 section 3g). |
| S1 and S3: an API outage (all four lens reviewers) and a network drop (five cluster reviewers) stopped every running agent. | Resume each by SendMessage to the same agent, which keeps its context; no work was lost (reference/08 section 3g). |
| S2: the website's local build needs a recent Node (22.23.4 or later), and its branch previews can sit behind access control. | Run `npm test` and let the website's CI build (reference/07). |
| S2: `trace_lineage.py` globs `financial-services/` only, so its result for any other pack was vacuous (earlier packs' "0 warnings" too). | Say which tracer you ran; trace every pack with a copy until the tracer takes `--pack` (reference/07). |

## From the Health Care run (R1, 24 November 2026, skill v1.6.0; folded into v1.9.0)

| What happened | Rule |
|---|---|
| Eight top-100 use cases stood on deferred core products and could measure only proxies; four were pharmacy, so a swap would have broken the sector floor. | Before writing use cases, list each one's deferred products; pull the core ones forward (fast-model authors, one strong-model review) or swap the use case (reference/06 section 4). |
| Domain reviewers split on whether ward and bed keys on patient rows are health data; a central pass had to flip 20 products. | Write contested cross-domain rules into CANON_NOTES before the domain reviews (reference/08 section 3c). |
| The review logs listed about 245 taxonomy-row input fixes. | Once a product is written, its taxonomy row takes `upstream` from the definition (`consumes` plus fk owners); health-care's `taxonomy_draft.py` does it (reference/04). |
| `merge_usecases.py` added 0.5 per extra lane for merges within one lane; 7 of 10 tier-1 items came from merges, three dated beyond the 18-month rule. | Read tier-1 items by hand until the script counts distinct lanes and flags dates (reference/06 section 4). |
| The website deep dive counted only `pii` fields (4 of 10 protected on Patient 360), and the copied generator said "consumer service" rules. | Preview the deep dive locally before going live; check sovereignty labels when copying a generator (reference/07). |
| Strong-model reviews of fast-model output found health data in agent questions, a visible restriction flag, mixed units, double-counted value and two-controller breaches. | Fast-model authors, strong-model reviews: the model-tier table (reference/08 section 2). |

- **Squash only from the current base (7 Dec 2026).** `git reset --soft origin/main` on a branch based on an older main
  silently reverts every commit pushed in between (health-care 1.1.1 undid a shipping commit; restored in 4fbe80b). Fetch
  and rebase first, then squash, and check `git show --name-status` lists only your own paths before pushing.

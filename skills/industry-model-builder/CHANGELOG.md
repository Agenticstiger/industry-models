# Changelog and lessons log

Every run of this skill ends with an entry here: what it built, what worked, what failed, and the rule each failure
produced. Then fold the rule into the reference chapter it belongs to and bump `version` in `SKILL.md`. Newest first.

## 1.13.0 (2026-12-17) Foreign-key checks stay live; financial-services documented
Built: `forge_050` no longer parks foreign-key existence checks (the 1.12.0 pass moved 4,475 `valid_values` rules of 1,194 bronze
contracts into `extensions.declaredNotRun`). The rules stay where the generators wrote them; `declaredNotRun` holds only what
no release can run (accuracy and anomaly checks over columns that are not numeric, anomaly checks over column lists).
`.github/scripts/validation_env.sh` (sourced by `validate_contracts.sh` and `.githooks/pre-commit`) holds the operator
stand-ins and `fluid_pack_product_ids`; validation exports `FLUID_QUALITY_REFERENCE_ALLOWLIST` as the pack's own product ids,
the engine's documented path for source-aligned products. All ten generator-built packs regenerated. The pre-commit hook is
strict and notes a `fluid` version that differs from the pin.
Worked: copying each pack's tree and comparing md5 lists listed exactly which contracts changed when the working tree was too
dirty for `git diff`.
Failed: the 1.12.0 pass treated "the engine reports it as not executed" as "park it" and so removed a working integrity check
from 1,194 contracts; the engine's own scope rule (contract, `consumes[]`, operator allowlist) had a supported answer.
-> Rule (reference/07 section 1): read the engine's documented operator setting before parking a rule. A list of every product id of
all eleven packs is 177 KB, past the 128 KB limit of one environment string on Linux, so `validate_contracts.sh` hands each call
its own pack's list when the list is over 100,000 characters. On Forge 0.50.3 the composition index is not built, so every
parallel worker started with a cold scan (about 280 s of CPU each); the script runs one warm-up validate first.
financial-services (`migrate_fs_076.py`): the 37 `array` and 2 `JSON` columns changed to `STRING` now say how the value is held
in their description; `catalogue.csv` counts (`columns`, `measures`, `kpi_metrics`, `upstream_products`) are synced from the contracts
on every run; the pack README lists the stand-ins an adopter replaces. Root README: Quick start rewritten (works as written with
0.50.3; the sample contract is `financial-services/silver/dp363_...`), "Engine settings and placeholders" added.
Next: ask the engine to read quoted literals as data (draft issue: the metric-filter `concat('DEL', 'ETE')` workaround reverts
then); move the parked business conditions back when `type: condition` ships.

## 1.12.0 (2026-12-17) The ten generator-built packs on Forge 0.50.3, strict
Built: one shared adapter, `forge_050(doc)` in `workbench/tools/forge_policy.py`, called by the end of every generator's
`contract_doc` (the ten packs: tower-management, telecom, health-care, energy-utilities, shipping-logistics,
finance-procurement, cyber-resilience, cvm-marketing, contact-centre, hr-workforce). It is tower-management's 0.48 work
(placeholder owner, label length, no onBreach, no dbt-from-Git builds, entity/dimension names, `<template>` text in descriptions and label values, rules parked in
`extensions.declaredNotRun`) lifted out of that one generator and extended for what 0.50.3 adds. All ten packs now pin Forge 0.50.3
with `strict: "1"` in `.github/scripts/pick_packs.py` (they were on 0.27.0; tower-management on 0.48.0) and pass it with 0 FAIL and
0 warnings (results in reference/07 section 1). Product ids, columns and the model did not change: only contract fields the
engine reads.
Worked: generators are deterministic, so each fix was one edit in the adapter, a regeneration of the pack and a diff against a
copy of the pack taken first (the working tree was dirty, so `git diff` could not isolate the change). Tower-management's own
regeneration was the control: the adapter reproduced its committed contracts byte for byte except the 58 bronze contracts that
carried the new reference finding.
Failed: a `<country>` in a label value (`labels.grain`) was read as a gap to fill, which the description-only template fix
missed; one contract of 2,685 failed the first full run. 0.50.3 also reads inside string literals. The metric-view SQL check blocks the statement keywords `delete`, `insert`,
`merge`, `grant`, `update`... as whole words even in quotes, so `change_type <> 'DELETE'` (130 metric filters, 99 of them in
shipping-logistics) failed in six packs and, with the filter, the ratio metrics that read it. A sample of 12 contracts per pack found
it; the first sample (10 to 25 contracts) of two packs had missed it. -> Rule (reference/07 section 1): the adapter writes such a
literal as `concat('DEL', 'ETE')`; scan every metric filter with the engine's own `validate_sql_expression_allowlist` after
authoring (`defang_expression` in `workbench/tools/forge_policy.py`).
Learned: 0.50 scopes `labels.references` to the contract and its `consumes[]`. A source-aligned product with an acquisition build
consumes nothing, so the existence check of each of its foreign keys (a `valid_values` rule) is reported as not executed; the
adapter parks those rules in `declaredNotRun` with the product they read (the operator-side alternative is
`FLUID_QUALITY_REFERENCE_ALLOWLIST`). In all, 6,733 rules sit in `declaredNotRun` in 1,997 of the 2,685 contracts (most are foreign-key existence checks of
bronze products; accuracy bounds over text, date or boolean columns and anomaly checks over column lists are parked the same way). Forge 0.50 needs no composition index. Under load (load average above 100) one strict call took 10 to 25 seconds,
so sample about 12 contracts per pack before a full run.
Next: when `type: condition` ships in a release the pack's fluidVersion supports (0.7.7 bundles it, the packs are 0.7.6), rewrite
the parked business conditions as condition rules and move them back; then drop the `condition` branch of the adapter.

## 1.11.1 (2026-12-14) Health Care (health-care), S3 Session 1: R2 products and two-controller row filters
Built: health-care 1.2.0, 400 contracts (289 R1 + 111 R2; 4 to the Backlog: DP249, DP366, DP368, DP382), 44 fast-model author
batches of 2-3 products, nine strong-model domain reviews (C01-C09) and a central pass; check_product 400: 0 fail, 0 cycles, 0
canon warnings (30 justified warnings). Two-controller row filters on DP396, DP399, DP400: one `policy.authz.rowFilters`
entry per reader with a fixed `where` on the copied `payer_flag` column (Forge 0.27.0 refuses session functions).
Worked: an strong-model structure check of the frozen outlines before authoring (52 findings, 31 fixed in the rows first) and a
re-cut by R2 depth, so no batch waited on a missing input after launch.
Failed: fast-model authoring, again: the strong-model domain reviews revised 77 of 111 fast-model products materially (about 7 in 10;
canon name clashes, aggregation over snapshots, special-category leaks such as an opt-out flag shown to clinicians).
Every product passed the checker first, so the checker does not catch these. -> Rule (reference/08 section 2, confirms
1.11.0): fast-model authoring is only acceptable with a full strong-model domain review costed in; prefer strong-model authoring.
Checker: check_product.py accepts and validates `row_filters` (each entry names a declared reader and a non-empty fixed
predicate with no session function), and the masking check accepts `restricted` classification as masked.
Unverified citations: the central pass removed 32 standards entries on live R1 products that the dossier did not
confirm (listed in the health-care research notes, kept with the project's private history, for the S3 research refresh).

## 1.11.0 (2026-12-14) Shipping and Logistics (shipping-logistics), new vertical, S3: R2 and the rings
Built: R2 of shipping-logistics 1.1.0, 451 contracts (234 R1 + 217 R2; FLUID 0.7.6), 46 authoring batches (45 strong-model, 1
fast-model), nine strong-model domain reviews (R10-R18) and a central pass, check_product 451: 0 fail, 0 cycles, 0 canon warnings;
120 use cases with their 65 R2 references restored (values unchanged, checked by YAML diff); a gap register of 20 real
gaps replacing 16 "planned R2" themes; the four horizontals bound to the new vertical (cvm-marketing 1.1.4,
contact-centre 1.0.2, cyber-resilience 1.0.3, hr-workforce 1.0.2: 47 shipping rows, 27 bound, 20 gap); a dossier
extension (40 instruments confirmed at primary text, 6 corrections to live text).
Worked: **all-strong-model authoring, measured** (chosen for this run): reviewers found a real authoring defect in about 1 in
6 strong-model products (1 in 4 counting cross-batch alignments) against 9 in 10 of S2's fast-model drafts of the same domains; strong-model
authoring cost about twice a fast model's tokens per product. The six products screened as the simplest for a fast model
came back with material defects in 5 of 6 (invented dates, unlinked keys, counts on undefined
values). A launch stop with in-flight margin, a wake-up armed for the reset and a snapshot before
pausing reviews kept two parallel runs under the usage cap. The dossier extension at authoring start
corrected live R1 text (an air security code deleted in 2022, an unverified IMDG date, a customs FX rule).
Failed: the S1 key registry named `sscc` a join key of DP184, whose frozen key is `logistic_unit_id` (unauthorable owner)
-> Rule: scripts/check_key_registry.py at Phase 3 and before each release (it also checks GS1 check digits; the canon's
SSCC example was wrong and four products copied it). The gate runtime S2 used (Python 3.12 for Forge 0.27.0 and the Ossie
export) lived in a session scratchpad and was wiped -> Rule (reference/07): no gate runtime in a scratchpad; run CI on the
branch (workflow_dispatch) before main. The four horizontals had no rows at all for the new vertical (telecom's had
standard-only rows) -> Rule (reference/11 section 15): add an industry overlay with one industry code in every
industry_code list and one key convention across the horizontals, set by the orchestrator. Two horizontals' gap
registers still said "No telco pack exists" two weeks after telecom went live -> Rule: a vertical's ring refreshes every
horizontal gap text that names it. Reviewers still find cross-batch alignment work when parallel batches create a code
list another batch needs (DP418 transport modes) -> Rule (reference/08): write shared reference lists first.
Rules: reference/08 section 2 (authoring model, measured), 2b (the all-strong-model test), 4 (pacing two runs); reference/11
section 15 (vertical with no rows); reference/07 (CI on the branch); SKILL.md "How R2 runs" (key registry check, taxonomy
sync, use-case value diff, gap register after R2); scripts/check_key_registry.py, scripts/sync_taxonomy_from_written.py.
S2 lessons recorded now: checker `kind: attribute|external` keys (1.10.1 in code); one build per product (topic plus
derived silently drops the derivation; a checker error); FLUID 0.7.6 dq types (reconciliation a checker error);
show_batch prints a null sponsor safely; value reviewers write revised_Vn.json and the orchestrator merges (six
reviewers shared batch files); public value text is the reviewed logic, never lane EUR ranges; company and trade-press
sources are dropped from the public record; an strong-model R1-extension lane when the S1 pool holds too few R1-feasible reserves
for 120 use cases.
Next: lift make_plan.py / ready.py / status.py --release R2 and make_reviews_r2.py into scripts/ (four packs now copy
them); a site-data diff in the change summary that names files outside the run's packs (another pack's deep dive drifted).

## 1.10.0 (2026-12-07) Measured model tiers, the value review, speed with safety
Built: no new pack. Tests on Shipping and Logistics S1 and value reviews of three live packs (financial-services 1.1.1,
energy-utilities 1.1.1, health-care 1.1.1; FS, E&U and health went to 120/120/119 use cases the same weekend).
Worked: strong-model value reviews (6 reviewers per 120 use cases, ranked by value, launched in waves, cross-set double counts passed
by message), cutting drafted values sharply; strong-model gap passes after research lanes.
Failed: fast-model research lanes (the research quality gate failed in all six domains measured, 69% to 123% against 25%);
mid-model as last-line reviewer (checks half as many facts; lenient on structure); a squash from a stale base that reverted
another commit; an unverified identifier and standard written into a kickoff brief and copied by every lane.
Rules: reference/08 sections 2 and 2b (tiers, tests, right-first-time vs sweepable, public gates, open-source export);
templates/value-review-brief.md; reference/09 (squash only from the current base); never write unverified specifics into
a brief without marking them "to verify".
Next: a public-exposure and licence scan script for tools/site_export; a clean-export script for the open-source release;
lift the value-review ranking (value_review_plan.json) into scripts/.

## How to write an entry

```
## <version> (<date>) <industry or pack>, <mode: new | extend | refresh>
Built: <counts: products, domains, use cases, gates passed>
Worked: <practices worth keeping>
Failed: <what went wrong> -> Rule: <the rule, and the chapter it now lives in>
Next: <open improvements, in priority order>
```

## 1.9.1 (2026-12-02) Generators meet the Forge 0.27.0 policy rules (726 contracts in 7 packs)
Built: no pack. `workbench/tools/forge_policy.py` (`forge_027`), called by every 0.7.6 generator (contact-centre,
cvm-marketing, cyber-resilience, energy-utilities, health-care, hr-workforce, telecom), rewrites each expose policy:
allow lists become `access: deny` for every other reader, labelled `rule: named-readers-only` (the intent: only stewards
and named readers see the columns; the site export counts those denies as restricted, which covers tier-none products);
`privacy.masking` becomes `access: mask` with `nullify` plus a gateway deny; `rowLevelPolicy` is dropped, and
health-care's two-controller registers (DP396, DP399, DP400): a per-reader `authz.rowFilters` with
`is_account_group_member(...)` was refused by Forge 0.27.0 (no session functions in row filters; only a fixed predicate
over the table's columns), and their readers are shared personas, so they declare no row rule for now (Backlog: personas
per controller, then one filter per persona). 726 contracts regenerated; nothing but their
expose policies changed. Two of these calls (`nullify` instead of `last_four`, the labelled denies) and the row-filter trial came from an independent fix in the "finance horizontal estimate" session.
Trade-off: `nullify` means no reader sees more than the token it saw before, but counts over a masked column (5 semantic
entries: contact-centre DP020, cyber DP033, DP071, DP175, energy-utilities DP033) no longer work for readers. A hash mask
in the FLUID Spec (BigQuery and Unity Catalog both offer one) would restore them: a request for the engine's builders.
About 30 column descriptions still say "hashed at landing", which these builds never did: reword at each pack's next run.
Failed: the generators wrote policy shapes local Forge 0.8.0 accepts and 0.27.0 refuses -> Rule: read the pinned
engine's CI result before calling a release green (reference/07, since 1.8.1); generate policies through forge_policy.py.
Next: a hash mask in FLUID; the "hashed at landing" wording; per-controller personas for health-care row filters.

## 1.9.0 (2026-12-02) Model tiers by default; lessons from the Health Care R1 release
Built: no pack in this version. The Health Care vertical went live as R1 on 24 Nov 2026 (289 of 404 products, 100 use
cases, 10 EU regulations with 30 asks; industry-models 91a6a73 and 891e916, website f5decdb); its lessons are folded in.
Worked: fast-model authors plus strong-model domain reviews; pulling products forward by use-case demand (two rounds); a central pass
for the cross-domain rules the reviewers split on; a local website preview, which caught two flaws before going live.
Failed: eight top-100 use cases first stood on deferred core products and measured only proxies -> Rule: before writing
use cases, list each use case's deferred products and pull the core ones forward or swap the use case (reference/06
section 4). Domain reviewers split on one rule (ward and bed keys phi or internal) -> Rule: write contested cross-domain
rules into CANON_NOTES before the reviews (reference/08 section 3c). About 245 taxonomy-row input fixes sat in review
logs -> Rule: once a product is written, its taxonomy row takes `upstream` from the definition (reference/04).
`merge_usecases.py` scored same-lane merges as extra lanes (7 of 10 tier-1 items came from merges) and does not check
the 18-month tier-1 rule -> Rule: read tier-1 items by hand until the script counts distinct lanes (reference/06
section 4). The website deep dive counted only `pii` as personal data (a health pack also marks `phi`) and a copied
generator kept another pack's `regulatory-scope` label -> Rule: preview the deep dive locally before going live and
check sovereignty labels when copying a generator (reference/07).
New rule: a fast model by default for lower-level work, a strong model only where it clearly adds value
(reviews, central pass, masters, research, use-case value reviews, the overseeing session); a mid model only after a pilot;
the strongest tier on the maintainers' word. SKILL.md "Working at scale" and reference/08 section 2.
Next: make taxonomy upstream-from-definitions a script step; count distinct lanes in `merge_usecases.py`; pilot a mid
model on two reviews.

## 1.8.1 (2026-12-01) CI: Forge 0.27.0 validation finishes again, and what it found
Built: no pack. validate_contracts.sh now builds the Forge Engine's composition index once per job
(`.github/scripts/forge_index/`), prints each result as it lands, and runs one call per CPU; runs on main are no
longer cancelled by the next push. Every pack job now finishes in 5 to 10 minutes (it could not finish in 30).
Failed: from 19 Nov 2026 every pack-validation job pinned to Forge 0.27.0 hit the 30-minute limit,
shown as "cancelled", and sessions read that as a superseded run. Forge 0.2x parses every contract in the repository on
each `fluid validate` call (about two minutes a call at 2,500 contracts). The first complete run (1 Dec 2026, branch
ci/forge-validate-speed) shows 726 contracts failing 0.27.0 rules that the local Forge 0.8.0 does not apply: 683
`columnRestrictions` with `access: allow` (contact-centre, cvm-marketing, cyber-resilience, health-care, hr-workforce,
telecom: the shared generator's allow lists), 40 `policy.privacy.masking` on a dbt-databricks expose (all seven
0.27.0 packs but tower-management), 3 `rowLevelPolicy` (health-care); the 212 "writes no Databricks expose" errors
follow from the first error in the same contract. tower-management and financial-services pass.
-> Rule: local 0.8.0 is not the judge of a 0.27.0 pack; read every pack job's conclusion on the commit, and treat a
30-minute "cancelled" as unproven (reference/07). Never loop `fluid validate` over a 0.27.0 pack without the index.
Next: fix the generators (allow lists -> deny for every other reader; masking on Databricks -> column masks; row-level
policy) in every pack, regenerate, and get every pack job green.

## 1.8.0 (2026-12-01) Telecommunications (telecom), new vertical in three stages
Built: the first vertical in two releases, under the sponsor's fast-to-website rule (26 Nov 2026). S1 froze 533 products
(DP001 to DP544, 11 ids retired by merges) in 15 domains plus anchors and 7 sectors: R1 351, R2 177, Backlog 5. R1 went
live on fluidfabric.eu on 1 Dec 2026 on the sponsor's word (industry-models 5649d28, website 86b7daa); R2 went live the same
night. 528 FLUID 0.7.6 contracts (278 bronze, 150 silver, 100 gold); 120 use cases (the 100 live, pinned, plus 20 new;
The sponsor chose 120); a 25-gap register. S1: 17 strong-model research lanes (530 product proposals, 187 use cases, 373 URLs, 1
dead), an independent domain review, 4 strong-model lens reviews (47 additions, 140 tweaks), every id frozen, R1 closed. S2
(R1): 77 authoring batches, 13 strong-model cluster reviews and a central pass, 20 fast-model use-case batches, 2 strong-model use-case
reviews. S3 (R2): the dossier extended by 23 instruments, 37 authoring
batches (21 fast-model, 16 strong-model), the 7 R2 cluster reviews (R14 to R20) plus a central pass, 4 use-case batches, 2 restorer
passes (58 references back in 42 live use cases), use-case review U3, and 4
horizontals re-bound to telecom products as patch releases (cvm-marketing 1.1.3, contact-centre 1.0.1,
cyber-resilience 1.0.2, hr-workforce 1.0.1); telecom 1.1.0. Gates (ASSEMBLY_LOG.md, R2 assembly): check_product 528
(499 pass, 29 justified warnings, 0 fail, 0 cycles, 0 canon warnings); r2_check --written 0; apply_metric_requests 7
already declared, 0 not cited; FLUID 0.7.6 schema and fluid validate (local Forge 0.8.0) 528/528; check_repo PASS (2523
unique ids); check_semantics 0 errors; repoint_audit 1171 columns, 100% on their book of record; check_usecase_batch
120 (103 pass, 17 warn, 0 fail); emit_usecases --check 0 differ; check_packs 0 problems; build_index current; pytest
52; site bundle production 58 and preview 57 pass, and 67 and 66 with `--previous` (telco +177 products, +20 use cases,
-0). export_ossie --check not run (Python 3.9; CI runs it).
Worked: offering R1 at Phase 0 and building it to be completed cheaply: ids frozen for R1 and R2 before the first
author; the R1 closure check (r1_check.py) and the R2 one (r2_check.py --written); the lens review before authoring
(it found the ePrivacy consent path, R1 holes and about 10 duplicate pairs); the leaner R1 reviews with the depth folded
into S3. Depth-sorted R2 batches launched by ready.py --release R2. R1 read-only to R2 authors, with "R1 change needed"
lines routed by make_reviews_r2.py to the reviewer that owns the domain. A central pass after each review wave, with the
lineage readers rewritten by script. `curation.json pin`. One binding agent per horizontal, each a patch release with
its own gates. Resuming agents by message after the S1 API outage (4 lenses) and the S3 network drop (5 reviews), with
no work lost. A PAUSE POINT and a work-in-progress push to the working branch before the laptop slept.
`check_site_bundle.py --previous`. Smoke tests on the live site right after each Cloudflare deploy. A lessons file
kept as the run went (in the run's working notes, kept with the project's private history).
Failed: see reference/09 "From the Telecommunications run" (21 rows). (1) Re-ranking the live library to 100 for R2
would have taken 14 live, reviewed use cases off the website, and SKILL.md had no rule for a second release -> Rule:
`curation.json pin`, a target above 100 is the sponsor's decision, and the release section (SKILL.md "Releases";
reference/06 section 4). (2) The canon's key-owner table, typed by hand in S1, named DP145 for DP135 -> Rule: generate
or check it, never type owner ids (reference/09; Next 3). (3) R2 authors dropped real instruments because the dossier
covered R1's domains -> Rule: extend the dossier per release (reference/02 section 5). (4) A fast-model author idled 75
minutes with nothing written, holding three batches -> Rule: the stall check (reference/08 section 3g). (5) About 20
R2 column names clashed with R1 code lists -> Rule: a later release keeps the earlier names; the R2 side is renamed
(reference/05 rule 12). (6) Example drift across batches passed every per-product check -> Rule: the central pass runs
postreview_fix's example compare (reference/08 section 3g). (7) Re-bound horizontals kept stale gap registers -> Rule:
refresh the gap register in the same release (reference/11 section 15). (8) Rebuilding cyber's research stamped today's
date -> Rule: `--today <its research date>` and a diff; commit `merged/` (reference/07). (9) Superseded metric requests
listed NOT CITED -> Rule: `_metric_requests_superseded` (reference/06 section 8). (10) pytest pinned the live counts
and failed first -> Rule: update them in the release's commit (reference/07). (11) A lane rewrote its file after
proposals v0, so the domain review read v0 -> Rule: build after every lane reports, record modification times,
translate by name (reference/08 section 3g). (12) An outage and a network drop stopped every agent -> Rule: resume by
SendMessage (reference/08 section 3g). (13) The website's local build needs Node 22.23.4 or later -> Rule: npm test,
push, smoke-test live (reference/07). (14) trace_lineage.py reads Financial Services only -> Rule: say which tracer
you ran (reference/07). (15) S2: anchors with invented key formats and lists, `msisdn` and the like treated as keys, a
canon example that looked like a real TADIG code -> Rules: reference/11 section 4, reference/09, reference/05 rule 13.
(16) No `weekly` refresh class, so weekly builds declare `daily` -> no rule yet, because the fix is in the generator
and the checker (Next 2).
Added: SKILL.md (version 1.8.0; section "Releases (R1 and R2) and the fast-to-website rule" with the vertical-after-
horizontals paragraph; Phase 0, 3, 6 and 8 pointers; files table; worked examples); reference/02 section 5;
reference/05 rule 7 (consent-bound retention), rule 11 (`_ratio`), rules 12 and 13, section 4 (CDC masters, the version
in force today), section 5 (protection instructions reach agents, conditions never); reference/06 sections 1, 4 (pin,
a target above 100, restoring products) and 8 (superseded requests); reference/07 tool inventory (lineage_readers.py,
the telecom release scripts) and "Gates added in 1.8.0"; reference/08 two failure rows and section 3g;
reference/09 "From the Telecommunications run"; reference/11 section 4 and section 15; templates/STATE.md ("Release
plan" and the PAUSE POINT block); scripts/lineage_readers.py (generic, `--defs`) and scripts/README.md. Already in the
scripts during the run, documented here: merge_usecases.py `pin` and check_product.py's `_ratio` exemption.
Next: (1) generic release scripts in scripts/: lift make_plan, ready and status with `--release` (and r1_check,
r2_check) from workbench/telecom; (2) a `weekly` refresh class in the generator and the checker; (3) a key-owner canon
table generated from industry.yaml; (4) a restore-refs helper that adds a later release's products back to authored
use cases; (5) emit each product's release (R1 or R2) for the website; (6) a telco agent spec for forge-cli from this
pack; (7) the curation candidates for the next telco release (section 13 of the telecom run's working state, kept with the project's private history).

## 1.7.1 (2026-11-24, renumbered 2026-12-01) CVM and Marketing 1.1.0 curation (cvm-marketing), refresh
First written as 1.6.1 on a branch cut before 1.7.0; renumbered when rebased onto 1.7.0.
Built: the reviewers' drop-or-merge suggestions applied to a live horizontal: 3 drops and 4 merges, 93 use cases
(universal 49, telco 15, financial services 14, below its floor of 15, energy 15), the merged use cases rewritten in their
batches, gap register repointed, use-cases/ re-emitted, "Retired in 1.1.0" in the research README, pack 1.1.0, and an
advice note on additions (the curation note for 1.1, kept with the project's private history). Gates: check_usecase_batch fail 0,
check_packs 0 problems, build_index current, pytest 52, check_site_bundle production 34/0 and preview 33/0.
Failed: (1) with `ranking.target` at the authored count, a merge freed a place in the universal trust cell and a
researched but unauthored candidate (score 12.5) displaced an authored one (9.0) -> Rule: `curation.json hold` keeps
researched, unauthored candidates out of the ranking (merge_usecases.py; reference/06 section 4). (2) An alias source
that tied its target on evidence became the merge's base record, so the site would have shown its research text under
the target's slug -> Rule: ties go to the alias target (merge_usecases.py); regression-checked on the 1.0.1 curation
(top 100 and every candidate record identical).
Next: (1) make the alias target always the base record of a merge; three live CVM merges (accredited-comparison-tool-
acquisition, regulated-contract-end-renewal, ai-generated-content-marking) still carry a higher-scoring source's
problem and value text on the website, so change it with the sponsor's go-ahead; (2) `emit_usecases.py --check` in CI
(12 CVM files carried a stale area label in their header comment until this re-emit).
Also (1 December 2026): two additions authored and reviewed, 95 use cases (universal 50,
telco 15, financial services 15, energy 15; every floor whole). financial-difficulty-early-support (FS, CCD2 Articles 35
and 36) got its research record as a one-item lane file (`usecases/out/curation-1-1.json`, read
against the Official Journal text); data-sharing-monetisation-boundaries (universal, Data Act and C-413/23 P) left `hold`. Two metric requests landed with `--attach` (DP087, DP158); gap G22 added; batch18 and review
UCR7. Gates: check_usecase_batch 95 fail 0; check_product 160 pass, 2 known warnings; schema and fluid validate
162/162; check_repo PASS; check_semantics 0 errors; check_packs 0 problems; pytest 52; site bundle production and
preview pass. Failed: (3) the first draft sized the new duty on the whole credit book, but CCD2 does not apply to
agreements existing on 20 November 2026 (Article 2(2), point (l)) -> Rule: before sizing a value model on a new
instrument, read its scope and transition articles (which contracts and firms it binds, and from when) and say so in
the ctx or the basis (reference/09). (4) The 1.7.0 `check_sources.py` also fetches the lanes' dossier citations, so a
re-run on an older pack moved its published "unique sources" from 174 to 241 although no use case changed.
Next: (3) `build_repo_research.py` to count the use cases' sources apart from dossier citations; (4) wire the 15
round-2 CVM metrics that `apply_metric_requests.py` lists as NOT CITED (requested before `--attach`), with the sponsor's
go-ahead.

## 1.7.0 (2026-11-24) Cyber Resilience (cyber-resilience), the third industry horizontal, new
Built: 175 FLUID 0.7.6 products (115 bronze, 34 silver, 26 gold) in 11 domains on an asset-and-service spine
(`ict_asset_id` mapped to `business_service_id`, incidents as `security_incident_id`): 131 core and 14 anchors
universal; telco 6 overlays and 3 anchors, financial services 7 and 2, energy and utilities 7, health care 5 (overlays
14%; four overlays, the first with health care). bindings.yaml: 48 bound, 13 pending (health in build), 18
standard-only, 7 gaps, 67 equivalents, 13 horizontal links. Top 100 use cases (universal 52, 12 per industry) in EUR; an
18-theme gap register. 9 strong-model research lanes (218 proposals, 150 use cases; 227 URLs, 0 dead), one strong-model lens review, 51
authoring batches, 8 leaner strong-model cluster reviews (142 of 175 revised), 23 fast-model use-case batches, 4 strong-model use-case
expert reviews (97 of 100 revised) and the model-level review (every regulation ask read
at the Publications Office). Gates: check_product 172 pass and 3 justified warnings, 0 fail, 0 cycles, 0 canon
warnings; FLUID 0.7.6 schema and fluid validate (Forge 0.8.0) 175/175; check_repo PASS (1595 unique ids);
check_semantics 0 errors; check_packs 0 problems; build_index current; pytest 52; site bundle production 40 and preview
39 pass. Live on fluidfabric.eu on the sponsor's instruction (24 Nov), Core and Rings only. Phase 9 found 17 of 18 requested
metrics uncited and fixed the pack (12 use cases, cyber-resilience 1.0.1, site data unchanged). Run in a git worktree. This version also carries the health-care branch's `scripts/build_dossier.py` and the
`check_sources.py` dossier checks (instrument anchors, financial years not read as acts), already on main since the
cyber Phase 0 commit d98bbef and labelled 1.7.0 there.
Worked: a worktree instead of the busy main checkout; reusing the verticals' key names (FS DP574, DP580, E&U DP277);
"defend, never profile" written into every brief; `restricted_readers` for security-sensitive columns; frozen ids with
retired ids never reused; the leaner review plan the sponsor chose (quality held: 0 fail, 0 cycles, 0 canon warnings)
with the skipped depth recorded as a deferred phase; primary-text reads of ITS 2024/2956, RTS 2025/532 and IR 2024/2690;
the FS citation corrections found by the lanes, shipped as financial-services 1.0.1 on a separate worktree.
Failed: see reference/09 "From the Cyber Resilience run" (15 rows). The ones that cost most: 17 of 18 requested metrics
never wired into their use cases -> Rule: a request names its use case; `apply_metric_requests.py --attach` and its NOT
CITED list (reference/08 section 3f). The lanes' nuance dropped by the library -> Rule: build_library_data.py carries
`industry_nuance`, show_batch.py prints it (reference/07). Floors of 15 with four overlays -> Rule: min(15, (100 - 40 -
12) / overlays) (reference/11 section 6). The function's records already mastered by verticals -> Rule: the
function-record equivalents rule (reference/11 section 13). Lens additions written after authors started shifted ids ->
Rule: freeze every id before the first author (reference/08 section 3f). The lifecycle ring drew only the customer
lifecycle and a website test assumed every horizontal is B2C -> Rule: `lifecycle_view: false` until the ring is generic
(reference/11 section 8); the test was fixed on the website. Batch checker noise and an undercount; postreview_fix
noise -> fixed in the scripts.
Added: SKILL.md worktree rule, horizontal floors formula, lifecycle-ring limit, restricted readers, leaner review plan,
nuance and `--attach`; reference/11 sections 13 and 14 and edits to 5, 6 and 8; reference/08 section 3f and cyber
costs in 3e; reference/07 "Gates added in 1.7.0"; reference/06 metric-request fields; reference/09 15 rows;
check_usecase_batch.py (horizontal nuance sentence not counted; each file counted once; unreadable files and repeated
slug keys fail; authored total printed), build_library_data.py and show_batch.py (`industry_nuance`), postreview_fix.py
(`--dq-only`; same-family contextual examples left alone: 51 proposals to 11 on this pack), apply_metric_requests.py
(NOT CITED, `--attach`); templates/usecase-brief.md request fields; templates/STATE.md batch-to-agent map.
Next: (1) a generic build_bindings.py in scripts/ (three horizontals have now rewritten it); (2) a launch helper that
records the batch-to-agent map and launched.txt in the same step as each launch; (3) the website's lifecycle ring read
from the data (stages, hub, label), then cyber `lifecycle_view: true`; (4) the cyber deferred deep-review phase
(section 9 of the cyber-resilience run's working state, kept with the project's private history, with the 11 example differences postreview_fix still flags, such as DP060
`ICR-` against the owner's `CRD-`); (5) re-bind the 13 pending health bindings when the health-care pack lands; (6) a
cyber agent spec for forge-cli from this pack; (7) still open from 1.6.0: length limits in check_product.py, a
`row_filters` key, make_canon.py into scripts/, export_ossie per pack.

## 1.6.0 (2026-11-23) Contact Centre and Service, B2C (contact-centre), the second industry horizontal, new
Built: 148 FLUID 0.7.6 products (99 bronze, 24 silver, 25 gold) in 11 domains over a case spine (`case_id`, contacts as
`interaction_id`, the customer as `customer_id`): 105 core and 18 anchors universal; telco 7 overlays and 3 anchors,
financial services 5 and 5, energy and utilities 4 and 1 (overlays 11%). bindings.yaml: 62 bound, 11 gaps, 24
standard-only, 10 equivalents, 6 horizontal links to CVM. Top 100 use cases (universal 55, 15 per industry) in EUR; a
16-theme gap register. 7 strong-model research lanes (161 proposals, 118 use cases), one strong-model lens review (+10 products, 4
overlays made universal), 41 authoring batches, 9 strong-model cluster reviews (4 stopped at a usage limit and resumed), 19
fast-model use-case batches, 6 strong-model use-case expert reviews (value cut about two thirds) and the model-level review. Gates:
check_product 147 pass and 1 justified warning, FLUID 0.7.6 schema and fluid validate 148/148, check_repo PASS (1420
unique ids), check_semantics 0 errors, check_packs 0 problems, pytest 52, website tests 75. Live on fluidfabric.eu on
the sponsor's instruction, Core and Rings only (no lifecycle view), the telco overlay under the CVM public-data exception.
Weekly usage 79% to past 92% (the sponsor allowed the overrun).
Worked: reusing CVM's names, keys, code lists and bindings; frozen ids; a persona canon; batching overlays by industry;
resume prompts for stopped reviewers; the use-case expert review and the model-level review (regulation asks read
against the Official Journal); a local preview before go-live.
Failed: see reference/09 "From the Contact Centre and Service run" (14 rows). The ones that cost most: 11 contract ids
clashed with CVM (now namespaced); nine reviews launched together near the ceiling; a generator without tier `none`;
postreview_fix noise; a compliance panel that ignored restricted columns.
Added: reference/11 sections 11 and 12 (masters versus anchors across horizontals, the case spine, the per-industry
lifecycle view); reference/05 namespaced ids and tier `none` in the generator; reference/07 gates added in 1.6.0;
reference/08 section 3e (spend limits, waves, resume prompts); templates/taxonomy-lens-brief.md horizontal questions;
scripts/validate_pack.py with scripts/schemas/fluid-schema-0.7.6.json; check_product.py persona canon; postreview_fix.py
format compare and code-list exemption; site contract `lifecycleView` and `compliance.restricted`.
Next: (1) a generic build_bindings.py in scripts/ with `horizontal_links` (two horizontals copy it now); (2) length
limits (capability, ai_instructions, column descriptions) in check_product.py; (3) a `row_filters` key in the definition
and the generator for unbundling (check FLUID 0.7.6 policy support); (4) make_canon.py into scripts/; (5) the CVM
corrections this run found (DP012 budget billing, DP008 VIDEO and RELAY_SERVICE, CVM bindings to this pack), a CVM change
for the sponsor to approve; (6) the contact-centre product follow-ups and v1.1 curation candidates (workbench/contact-centre/
STATE.md section 7); (7) export_ossie per pack, still FS-only.

## 1.5.1 (2026-11-22) CVM and Marketing round 2 and go-live
Built: a use-case expert review (6 strong-model reviewers, all 100 revised; value models cut to defensible figures), a
model-level review (sectors, domains, site copy, every regulation ask checked against its product and primary text, 21
gaps), 14 metric requests applied; site contract `group`, `kind` and `scope` with `--status-override` for local preview;
the website's Industry Horizontals group, Core and Rings landing, lifecycle view with a back button and badges; live on
fluidfabric.eu on the sponsor's instruction (telco overlay approved as a public-data exception).
Added: SKILL.md section "Horizontal industry models"; reference/11 sections 8 to 10 (the website, the second review
round, lessons for the next horizontal). Rule: every horizontal runs the use-case expert review and the model-level
review before hand-over, and is reviewed on a local preview build before going live.

## 1.5.0 (2026-11-22) CVM and Marketing, B2C (cvm-marketing), the first industry horizontal, new
Built: the first industry horizontal in one evening, from one instruction: 162 FLUID 0.7.6 products (85 bronze, 47
silver, 30 gold) in 11 domains; 123 universal (111 core, 12 anchors) and 39 industry-specific (telco 15, financial
services 13, energy and utilities 11; overlays are 14% of the pack); bindings.yaml (56 bindings checked against the FS
and E&U catalogues, 7 recorded gaps, 25 telco standard-only, 8 equivalents); the top 100 use cases (universal 52, telco
16, FS 16, E&U 16) in EUR; a 13-theme gap register. 7 strong-model research lanes (165 product proposals, 120 use cases, 174
sources: 2 dead, 40 blocked), one strong-model lens review (12 additions, 3 merges, 5 overlays made universal), 46 authoring
batches (strong-model for masters, anchors, the deep dive and the gold scores; fast-model for the rest), 8 strong-model cluster reviews (149
of 162 products revised), 17 fast-model use-case batches and one strong-model repair pass. Gates: check_product 162 (160 pass, 2
known warnings, 0 fail, 0 cycles, 0 canon clashes), FLUID 0.7.6 schema 162/162, fluid validate 162/162 (Forge 0.8.0
local), check_repo PASS (1272 unique ids), check_semantics 0 errors. Weekly usage 68% to 76%.
Worked: a new chapter (reference/11) on what a horizontal changes; industries as the sector axis and the lifecycle as
the areas; anchor/core/overlay kinds enforced by the checker; a curated taxonomy script that fails when a proposal is
neither used nor dropped; one anchor per entity, multi-industry; batching and reviewing overlays by industry (one
telco, one banking, one energy expert); relaying every finished reviewer's outside-cluster items to the reviewers
still running (about 25 relays, nearly all closed inside the wave); a canon file every worker re-reads; primary-text
checks of the newest instruments (Regulation (EU) 2026/1744, Implementing Regulation (EU) 2026/855).
Failed: see reference/09 "From the CVM and Marketing run" (12 rows), each now a rule. The ones that cost most: the
overlay test applied by lane instead of by rule (five overlays were universal); gold scores without labels or control
outcomes until the lens review; authors copying kind and scope from research entries (now --taxonomy-rows); a key
masked at landing; use-case batches started before the scores existed (31 repaired); the post-review example
alignment rewriting 32 bank and energy ids to telco ones (shape now ignores the industry prefix); unquoted commas in
industry.yaml found late (loader at the Phase 0 gate).
Added: reference/11-industry-horizontals.md; `kind`, `product_kind`, `industry_scope`, `binds_to`, `pii_readers` in the
definitions and the checker; `--taxonomy-rows`; the extra_dq severity check; generator column restrictions for unmasked
personal data (1.4.0 Next item 1) and horizontal labels; map_needs `--aliases`; check_sources XHTML for EU publications
(1.4.0 Next item 4); postreview_fix tolerates code-list keys and industry prefixes; build_bindings.py (pack workbench);
make_plan and review_plan group overlays by industry.
Next: (1) DONE on the branch (22 Nov, round 2): site contract `group` (vertical | horizontal) in the registry and `kind`/`scope` in
products.json, so the library can show Industry Horizontals (a schemas.py change: a maintainer); (2) the telco
overlay meets the website rule of 12 Nov 2026 (no telco data-product set): the sponsor decides before any status beyond
hidden; (3) the vertical gaps the bindings found (FS current-view ports on DP512/DP511/DP595/DP603, an FS
target-market master, an FS insurance policy master, an FS assisted-interaction product, E&U home-services sales);
(4) cost data for customer margin (G13); (5) a generic build_bindings in scripts/ once a second horizontal exists;
(6) export_ossie per pack, still FS-only.

## 1.4.0 (2026-11-19) Energy and Utilities (energy-utilities), new industry
Built: a new industry in one evening, from one instruction, live on fluidfabric.eu before midnight. 332 FLUID 0.7.6 products
(184 bronze, 82 silver, 66 gold) in 15 domains and 10 business types plus the corporate functions; the top 100 use
cases (EUR), 97 naming a binding EU instrument; 17-theme gap register. 14 research lanes, 78 authoring batches (47
masters on strong-model, the rest fast-model drafts), 13 strong-model cluster reviews (325 of 332 products revised), 17 fast-model use-case
batches. Gates: check_product 332 (0 fail, 0 cycles, 0 canon warnings), schema 332/332, fluid validate 332/332,
check_repo PASS, check_semantics 0 errors, check_packs 0 problems, pytest 38, site bundle 22/22, website 49 tests.
Worked: drafts on fast-model and masters plus cluster reviews on strong-model kept a 332-product industry affordable; one
REVIEW_NOTES.md section per cluster, filled from every author's report while authoring ran, gave each reviewer its
known defects up front; relaying each finished reviewer's "outside my cluster" items to the reviewers still running
(SendMessage) closed most cross-cluster fixes inside the review wave; a mechanical pass after the reviews (new
scripts/postreview_fix.py) aligned key examples to their owners, turned uniqueness rules on CDC tables into
current-version checks, capitalised subdomains and rebuilt the index from the definitions; use-case authoring ran in
parallel with the reviews against the definitions (check_usecase_batch and show_batch now work before the pack
exists) and needed one metric fix afterwards; unbundling written into the canon notes held across 13 reviewers.
Failed: check_usecase_batch.py needed catalogue.csv, so authors could not start before generation -> Rule: it and
show_batch.py read the definitions (--products, --slug) when the pack has no contracts yet (reference/06).
The website showed each use case's research-lane products, not the authored ones, so the deep dive (DP033) showed 0
use cases -> Rule: build_repo_research.py replaces the library's dps with the authored set (reference/06).
The deep dive's compliance facet showed "0 of 2" personal-data fields masked: the Tower-derived generator emits no
policy.privacy.masking, although reference/05 asks for it -> Rule: generate.py emits masking from a definition's
`masking` list and check_product.py checks it; under FLUID 0.7.6 masking transforms the column before it lands, so
use it on agent-facing products and identifiers that may be hashed, and use columnRestrictions (not landing masks) to
keep personal data from general readers in source-aligned products (reference/05).
A CANON line written before the master existed (market participant key as the EIC code) contradicted the master the
reviewer wrote (a surrogate MP- key) -> Rule: canon lines about another product's key format say "the owner's file
wins" and are rewritten when the owner lands (reference/08).
Authors invented 217 consumer personas (near-duplicates such as environmental-compliance, -managers, -officers) ->
Rule (next run): give authors the persona list in industry.yaml and check it.
The index test assumed Financial Services was the first pack; a new pack sorting first broke it -> Rule: select
packs by name in tests.
Next: (1) columnRestrictions for personal data in the generator (52 energy products hold pii columns; none restricted
yet), with landing masks only where hashing is right; (2) a pack-constants block in industry.yaml for the generator
(catalogue prefix, groups, regions, owner domain); (3) a persona canon per industry with a checker; (4) check_sources.py
sends Accept: application/xhtml+xml to publications.europa.eu (EUR-Lex anchors read "missing" otherwise); (5) the 17
energy gap themes as the v1.1 build list (congestion forecast, flexibility baselines, membership child products,
network-side priority register, charging station master); (6) the website explorer opens a deep dive from a changed
hash only after a reload (hashchange).

## 1.3.0 (2026-11-19) website: site contract v1
Built: tools/site_export (compiler, stage 1 checks, JSON Schemas as the public allowlist, FS parity, 14 tests); the
website explorer generalised (adapter, per-industry pages, data/industries/, an industry-data unit test). FS parity:
920 of 924 rendered states byte-identical; the other four carry the corrected wording the repository's library already
had.
Worked: snapshot every rendered state of the old explorer before touching it, then compare byte for byte after (the
proof that "zero visual change" holds); keep the engine's former values as defaults so the old industry renders
unchanged; move industry-specific logic (regulation evidence) into data as templates filled from the contract; check
every published string for real company names, and tell the owner before go-live.
Failed: a placeholder value that Python treats as true let a preview industry into the production registry in the
prototype -> Rule: the "no preview data in production" check (tools/site_export) and a test that a preview without a
badge stays invisible. The plan guessed "about 15" industry bindings in the website engine; there were about 100 ->
Rule: count with grep before sizing a refactor (reference/01 section 5 lists what the site now reads). The first
regulation set of a new industry mixed general standards with sector rules -> Rule: draw an industry's compliance
from the regulators its research cites, with the data product that answers each requirement (reference/01 section 5).
Standing improvement: move industry.yaml from workbench/<pack>/ into <pack>/; the compiler reads both.

## 1.2.0 (19 November 2026) Extending a pack at scale
Built: the method for a large extend run: one compact definition per product, research lanes, authoring batches, cluster
expert reviews, use-case batches and a gap register by theme. Every gate passed on the result.
Review metrics: business definitions, examples and sensitivity on 100% of columns, synonyms 99.8%, a KPI metric and AI
instructions on every product, productType on every contract, no silver or gold product without inputs.
Worked: one definition per product so dozens of workers edit in parallel; wording-only patches for published products;
taxonomy as a script with every drop recorded; fixed-ref rows for products found missing while authoring; relaying one
worker's findings to the running workers it affects; cluster reviews after drafting; starting use-case authoring against
the definitions before the contracts exist; metric requests applied to the definitions; additive, reproducible amendments to published products.
Failed: see reference/09 "From the first large extend run", each now a rule. The ones that cost most: an unquoted
comma in industry.yaml truncating titles; CDC version semantics (uniqueness, distinct counts, sums over versions); one
column name with two code lists; taxonomy rows missing standard inputs; columns with no source; a source check run
before all lanes had landed; prompts typed by hand.
Added: scripts list_proposals, build_taxonomy, map_needs, check_product (with the one-name-one-meaning check),
apply_column_patches, check_usecase_batch, apply_metric_requests; templates for compact product authoring, enrichment,
cluster review and use cases; industry.yaml currency, function_map and per-industry bars.
Next (standing improvements, in priority order):
1. A cluster-review planner: launch each domain's review when its last product lands, and collect every reviewer's
   outside-cluster items into one tracked list.
2. One generic generator for both formats (unchanged from 1.0.0 item 1).
3. Generalise the website builder to read every pack's library.json and industry.yaml (1.0.0 item 5).
4. Generalise tools/export_ossie.py to every pack (1.0.0 item 2).
5. Migrate Financial Services to the current FLUID version (1.0.0 item 3).
6. publish-pack.py --pack (1.0.0 item 4), ordered by dependency inside each layer.
7. Use-case schema v3 with businessType, area and evidence fields (1.0.0 item 6).
8. Find the Telco model the website cites ("620+" products) (1.0.0 item 7).

## 1.1.0 (19 November 2026) Post-run review program
Built: `scripts/post_run_review.py`, `reference/10-post-run-review.md`, Phase 9 rewritten as an automatic, mandatory
review, a non-blocking CI step that prints the quality table on every push, and `INSTALL.md`.
Worked: the first review of an existing small pack found real gaps against the Financial Services standard
before any change: column business definitions on 5% of columns, no `metadata.productType`, regulations on only half
the use cases, 4 products above 16 columns and one description over 520 characters.
Next: unchanged from 1.0.0.

## 1.0.0 (19 November 2026) Initial skill, distilled from the first two packs

Built from:
- the Financial Services pack: 608 contracts in 14 domains with 104 subdomains, a 510-product expert review, 98 P1 additions from an eight-lens taxonomy review, FIBO alignment, the OSI model, port lineage, and 105 use cases including the research-ranked top 100;
- a second, smaller pack: FLUID 0.7.6 contracts with Databricks and Kafka builds;
- the website's fluidfabric.eu industry library builder;
- the Command Centre's catalogue importer;
- the Forge Engine's industry agent specs.

Worked:
- the compact spec format with per-product checkers;
- expert review as a separate pass from drafting;
- lens-based taxonomy gap reviews;
- masters and keys fixed before authoring;
- two waves of use-case research lanes (functional, then sector and cross-industry);
- checking every cited URL;
- hand curation of every use case's classification;
- coverage rules in ranking;
- the gap register matched to the taxonomy backlog;
- value models sized for a stated reference institution;
- adding metrics to contracts when a use case needed one;
- one output file per item, and the state file at every hand-over.

Failed: see `reference/09-lessons-learned.md`. Every lesson there is a rule in this version.

Next (standing improvements, in priority order):
1. One generic generator that reads the spec format in `reference/05` and writes the target `fluidVersion`: merge
   `workbench/tools/generate2.py` (enrichment) with `workbench/tower-management/generate.py` (0.7.6 shape).
2. Generalise `tools/export_ossie.py` to every pack (`--pack`), and add `workbench/tools/trace_lineage.py` and
   `repoint_audit.py` to CI.
3. Migrate Financial Services from FLUID 0.7.2 to the current stable version, on the current Forge Engine.
4. One publish script for every pack: `scripts/publish-pack.py --pack <pack>`.
5. Generalise the website builder to read every pack's `use-case-research/library.json` and `industry.yaml`.
6. Add optional `businessType`, `area` and `evidence` fields to the use-case schema (a v3), so the matrix lives in the
   files rather than in a header comment.
7. Find the Telco model the website cites ("620+" products). It is not in this repository.

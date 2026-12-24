---
name: industry-model-builder
description: Build, extend or refresh a FLUID industry model (an industry pack) end to end. Research an industry from regulators, standards bodies and reference models. Define its sectors, data domains and subdomains. Design the data-product taxonomy. Author every data product as a full FLUID Spec contract to the Financial Services standard. Research and rank the top 100 use cases with their data products, metrics and value. Ship a pack that passes the Forge Engine, loads into the Command Centre and publishes to the fluidfabric.eu industry library. Use for any new industry (telco, utilities, health, retail, energy, public sector and others), for an industry horizontal (one capability across industries, such as CVM and marketing or contact centre and service, with a universal core and industry overlays), and for deepening an existing pack (Tower Management, Financial Services).
version: 1.13.0
---

# Industry Model Builder

You are building an **industry model**: a governed, research-backed catalogue of data products and use cases for one
industry, published as an **industry pack** in `Agenticstiger/industry-models`. The reference packs set the bar:
the Financial Services pack (608 products, 14 domains, 104 subdomains, 123 use cases, every column typed, defined,
exemplified and classified) and the Tower Management pack (FLUID Spec 0.7.6; every binding is a mock, shaped like
Databricks tables and Redpanda topics, and the generator emits the dbt builds). New packs should meet that standard.

Three systems can consume a pack: the Forge Engine, the Command Centre and the fluidfabric.eu industry library. Only
the Forge Engine is needed to build and validate a pack. The Command Centre and fluidfabric.eu are optional consumers;
the steps that prepare a pack for them (marked below) can be skipped.

## Glossary

| Term | Meaning |
|---|---|
| **Sponsor** | The person who owns the run's outcome: confirms scope, approves go-live and answers cost questions. |
| **R1, R2, S3** | **R1** is the first release of a pack; **R2** is its second release (products that need R1 first). Stages are the work: **S1** blueprint, **S2** delivers R1, **S3** delivers R2. See "Releases (R1 and R2)". |
| **PAUSE POINT** | A block in `STATE.md` that records exactly where a run stopped and what the next session does first. |
| **SDP, ADP, CDP** | Source-aligned, aggregate and consumer-aligned data products: the bronze, silver and gold layers. |
| **STATE.md** | The handover file in `workbench/<pack>/` (a local working file, not published): gate results, release plan, pause point and run log. Template: `templates/STATE.md`. |
| **Lens review** | A review of the draft taxonomy by reviewers who did not write it, one per lens (a business area such as lending and credit, or markets), each proposing missing products and changes. Financial Services used eight lenses. |

This file is the method. Detail lives in `reference/`, ready-to-fill briefs and configs in `templates/`, and the
pipeline scripts in `scripts/`. Read `CHANGELOG.md` before starting: it holds every lesson so far.

## The model you produce

```
Industry
 └─ Sectors (business types: retail banking, mortgages... or none, for a single-business industry)
     └─ Data domains (who owns the system of record: 8 to 15 per industry, plus cross-industry functions)
         └─ Subdomains (owning teams: 4 to 12 per domain)
             └─ Data products, one FLUID contract each, in three layers:
                  SDP / Bronze  source-aligned       (what a system of record emits)
                  ADP / Silver  aggregate            (mastered, joined, domain-modelled)
                  CDP / Gold    consumer-aligned     (analytics, regulatory and agent-facing outputs)
Use cases (the top 100): each owned by one sector and one functional area, naming 3 to 6 data products,
the product metrics that prove it works, the value logic and the dated regulations that drive it.
```

Three systems consume what you build, so every output has a fixed shape (see `reference/01-output-contract.md`):

| Consumer | Reads | Gate |
|---|---|---|
| **Forge Engine** (`fluid` CLI, package data-product-forge) | every `*.fluid.yaml` contract | `fluid validate` passes on the pinned engine version |
| **Command Centre** (optional) | contracts via `fluid publish` (bronze, then silver, then gold); `pack.yaml`, `catalogue.csv` and `use-cases/` via its catalogue importer | `tools/check_packs.py` passes; the importer's `--dry-run` lists readiness and the build list |
| **fluidfabric.eu industry library** (optional) | the `site` block of `industry.yaml`, `pack.catalogue.json`, `pack-index.json`, `use-case-research/`, the featured deep-dive contracts, compiled by `tools/site_export` into site contract v1 (reference/01 section 5) | `python tools/site_export/check_site_bundle.py` and `pytest tests/test_site_export.py` pass; the website's `npm test` passes on the data pull request |

## Modes

- **New industry.** All phases, 0 to 9.
- **Extend a pack** (add a sector, a domain, products or use cases; for example, Telco Tower). Phases 0 and 2 to 9 for
  the slice you add. Keep ids, keys and slugs that exist, and re-run every gate over the whole pack, not just the slice.
- **Industry horizontal** (one capability that every industry runs, such as CVM and marketing, finance, workforce
  or cyber: a universal core plus industry overlays, bound to each vertical's book of record through anchors). All
  phases, with the differences in `reference/11-industry-horizontals.md`: set `kind: horizontal`, make the sector axis
  the industries and the functional areas the capability's lifecycle, give every product a `product_kind` (anchor,
  core, overlay) and an `industry_scope`, ship `bindings.yaml`, and batch and review overlays by industry.
- **Refresh** (review date in `pack.yaml` passed, a regulation moved, a new Forge Engine release). Phases 1, 4, 6, 7 and 8 as needed.
  Re-verify dates and sources, migrate the `fluidVersion`, and re-rank use cases.

## Before you start (do all of it)

1. **Sync.** Work on a branch and open a pull request (sign off every commit, see `CONTRIBUTING.md`):
   `git fetch && git checkout -b feat/<pack> origin/main`. Check `git branch --show-current` before every commit and
   every push. If the checkout is not clean, or another session owns it (`git status`, `git worktree list`), never
   switch its branch: work in your own worktree, `git worktree add -b feat/<pack> ../<repo>-<pack> origin/main`, and
   rebase onto `origin/main` before every push.
2. **Read the reference packs**: `financial-services/` (breadth, the review standard, the use-case research) and
   `tower-management/` (current FLUID Spec, mock bindings shaped like Databricks and Redpanda, the compact generator),
   plus `schemas/` and `tools/`.
3. **Check the engine.** Install the current data-product-forge in a Python 3.11 virtual environment (releases from
   0.27 need Python 3.10 or later). List the bundled schemas and target the newest **stable** `fluidVersion` it ships
   (0.7.6 in November 2026; 0.7.7 is a preview). See `reference/07-gates-and-tools.md`.
4. **Read the Forge Engine's industry agent** for this industry: `fluid_build/cli/agent_specs/<industry>.yaml` in
   forge-cli (finance, insurance, telco, energy, healthcare, retail, government, education, logistics, manufacturing,
   media, pharma). Its reference model, product types and regulations are your starting frame. Your model must be
   consistent with it, and it should be improved from what you learn.
5. **Write `workbench/<pack>/industry.yaml`** from `templates/industry.yaml`. It is the single source the scripts and
   the website read: scope, jurisdictions, reference frameworks, reference institution, sectors, data domains (with
   short labels, icons and one-paragraph summaries), functional areas, canonical keys and research lanes.

**Working folders.** A run also creates local working folders under `workbench/<pack>/`: `research/`, `products-staging/`,
`review/` and `usecases/` (and scratch folders for scripts that read them). They are created during the run, hold drafts,
batches, review logs and intermediate files, and are not committed. Where this skill names a path in one of them, create it
in your own checkout.

## The method: ten phases, each with an exit gate (0 to 9)

Do not start a phase until the previous gate passes. Record each gate result in `workbench/<pack>/STATE.md`, which is
the handover file for whoever picks the work up next.

### Phase 0. Frame the industry
Scope (what is in and out), jurisdictions and regions, the reference institution (a plausible mid-sized operator with
real-looking scale, used for every value example), and the primary reference models. Cost and offer a first release
(R1) and the stages to complete it (section "Releases (R1 and R2) and the fast-to-website rule").
**Gate:** `industry.yaml` written and read through the loader without error
(`python -c "import sys; sys.path.insert(0,'skills/industry-model-builder/scripts'); from _industry import Industry; Industry('workbench/<pack>/industry.yaml')"`:
it refuses a value cut by an unquoted comma), and the sponsor has confirmed the scope, the sectors and the reference institution.

### Phase 1. Research the industry
Build an evidence dossier: the value chain, revenue pools by sector, the systems of record, canonical identifiers,
headline KPIs, the regulatory calendar with dated obligations, and the reference models with what each covers.
Primary sources first: regulators, standard setters, official statistics and enforcement records. Industry research
only corroborates. **Gate:** `workbench/<pack>/research/dossier.md` with every claim cited, and unverified items marked as such.
How: `reference/02-industry-research.md`.

### Phase 2. Sectors, data domains and subdomains
Sectors are the business types a large operator runs. Data domains are the systems of record and the teams that own
them. Subdomains are owning teams inside a domain. Functional areas are a fixed, cross-industry list of kinds of work,
used to classify use cases. Test the split before you build on it: every product has exactly one home, masters have a
home, no domain mixes unrelated systems, and cross-industry functions (HR, finance, technology, data, ESG) are owned once.
**Gate:** a domain charter in `industry.yaml` (id, title, short label, icon, one-paragraph summary, owner-team slug,
value stream, reference-model areas covered), reviewed by an independent lens. How: `reference/03-sectors-and-domains.md`.

### Phase 3. The data-product taxonomy
Per domain: build a capability map from the reference models and regulations, then define the products that serve it.
Name masters and books of record first, fix every primary key before authoring, and give each shared identifier one
owner and one meaning. Then run an independent gap review by lens (for example, eight lenses for Financial Services),
which proposes additions (P1 to P3) and tweaks. With research lanes, `scripts/list_proposals.py` lists every lane's
proposals by domain with near-duplicates grouped; write the consolidation as a script (`workbench/<pack>/research/taxonomy_draft.py`:
one row per product with the proposals it merges, its inputs and every drop with a reason), and `scripts/build_taxonomy.py`
turns it into the index and one authoring row per product. A product found missing during authoring gets the next free
id as a fixed-ref row, so no authored id ever moves. Masters are bronze (CDC from the master-data hub), so every layer can
reference them. **Gate:** `taxonomy.json` and `products_index.txt` (`id|name|tier|layer|domain|subdomain|pk=...`),
no orphan foreign keys, no upward references, every P1 capability covered, every row's release set and every id frozen
(`research/ids_frozen.json`), and R1 closed under its inputs. How: `reference/04-data-product-taxonomy.md`.

### Phase 4. Author the contracts
Keep one definition per product (`workbench/<pack>/products/DPnnn.json`, the compact format in `reference/05-contract-standard.md`
section 9). Authoring workers write 3 to 5 related products each from their taxonomy rows (`templates/product-author-brief-compact.md`)
and run `scripts/check_product.py` on each until it prints PASS or WARN; existing products are improved only through
wording patches (`templates/enrichment-brief.md`, `scripts/apply_column_patches.py`). When a domain is complete, an expert
reviewer reads the whole cluster and makes it one coherent model: joins, shared names and code lists, grain and keys,
aggregation, tiers (`templates/review-brief.md`). Then `check_product.py --all` (0 failures, 0 cycles), and the generator
turns the definitions into full FLUID contracts at the target `fluidVersion`, with governance defaults, OSI-aligned
semantics, DQ rules, lineage through ports, the header comment and the layer dictionaries. **Gate:** `fluid validate`
100% on the pinned engine (or, where the pinned engine needs a newer Python than the machine has, the target schema from
the engine wheel plus the local engine, and CI for the pinned one); `check_repo.py` PASS; `check_semantics.py` 0 errors;
port lineage trace 0 errors, with every warning explained; identity audit run.

### Phase 5. Standards alignment and the semantic model
Align products and columns to the industry ontology (FIBO for finance, TM Forum SID for telco, IEC CIM for utilities,
HL7 FHIR for health, ACORD for insurance, GS1 for retail and logistics). Export the OSI (Apache Ossie) semantic model
and validate it with the official validator. Write glossary terms from column business names and definitions.
**Gate:** alignment coverage report with outliers named; Ossie model valid for every contract.

### Phase 6. Research the top 100 use cases
Run research lanes in parallel: one per business function (credit, payments, risk and so on) and one per sector, plus a
cross-industry lane for corporate functions. Each lane returns 8 to 12 use cases as JSON with dated drivers, sources,
3 to 6 real data-product ids and model gaps, and names the new data it needs by the lane's own proposals. After the
taxonomy, `scripts/map_needs.py` turns those needs into product ids. Check every source **after the last lane lands**,
merge, curate the classification by hand, and rank to 100 with coverage rules (a later release of a live library pins
its published use cases, and the sponsor may set a target above 100). **Gate:** 0 dead links, every use case
with a dated driver and real product ids, classification 100% curated, gap register matched to the taxonomy backlog.
How: `reference/06-use-case-library.md`.

### Phase 7. Assemble the pack
Write the use cases as `fluid.dev/optimizer/v2` YAML with value models sized for the reference institution (in the
`currency` of `industry.yaml`), and metrics the contracts actually declare: authors write batches (`templates/usecase-brief.md`),
check them with `scripts/check_usecase_batch.py`, and request any missing metric, which `scripts/apply_metric_requests.py`
adds to the product definition (never to the generated YAML) before regenerating. Normalise regulation names across batches,
and never add a regulation only to clear a warning. Re-run Phase 4's gates. Write
`pack.yaml`, `catalogue.csv`, the research folder and the website library files, register the pack in CI, and
regenerate the index. **Gate:** `check_packs.py` 0 problems; `build_index.py --check` current; `pytest tests` green; CI
matrix updated.

### Phase 8. Publish and hand over
Commit to your branch, push it and open a pull request. Check that the remote matches.
The next two steps are optional and apply only if you feed those consumers. Validate the pack with the Command Centre importer (`optimizer-catalog.py validate <pack>` works offline;
`import <pack> --dry-run` needs a running Command Centre) and check the publish order (inside a layer, every product
after the products it consumes). For the fluidfabric.eu website, fill the `site` block of `industry.yaml` (reference/01 section 5:
status, search titles, copy, featured deep dive, regulations with evidence templates, papers, link ids, currency) and
run `tools/site_export`: `check_site_bundle.py` must pass in production and preview mode. A new industry starts at
`status: hidden`; set `preview` to review it on the website's branch preview, and `live` only with a maintainer's
approval (a later release of a live industry needs no new approval once its gates are green). The `site-export` workflow then hands the files to the website as one data pull request (until the GitHub App
exists, copy `dist/site/data/industries/` into the website's `data/industries/` and open the pull request by hand).
Name any icon key or compliance-canon id the site lacks. Deliver the Word document and the interactive summary, and send
the maintainers a short note asking them to review. **Gate:** CI green on GitHub (or every gate re-run locally if you
cannot read CI); the Command Centre readiness report produced; the site checks pass and, once published, the website's
`npm test` passes on the data pull request.

### Phase 9. Review the run and improve this skill (automatic, mandatory, every run)
Run the review program: `python skills/industry-model-builder/scripts/post_run_review.py --repo . --pack <pack> --gates`.
It measures the pack against the quality bars, compares it with the last review and writes
`workbench/<pack>/review/post-run-review-<date>.md` (a local file) with eight questions. Fix the real defects it shows. Answer every
question, and turn each answer into a skill change (a rule, a template, a script) or an explicit "no change, because ...".
Add a dated entry to `CHANGELOG.md`, bump `version` in this file's front matter, and commit as
`skill: v<x.y.z> after the <pack> run`. CI runs the same review in summary mode on every push. A lesson that lives only in
a chat transcript or a private note is lost. How: `reference/10-post-run-review.md`.

## Speed with safety (1.10.0, December 2026)

Model tiers and the gates are measured, not assumed (reference/08 section 2b): research lanes and domain reviews on a strong model;
a fast model for authoring from a fixed list and use-case drafts; a mid model only for sweepable second-line work; a strong-model value
review (templates/value-review-brief.md) before any pack's values go public. What is hard to undo (taxonomy, keys, ids,
slugs, bindings, legal and privacy architecture, licence-clean text, no client names) is right first time; what a later
sweep fixes (wording, values before review, R2 depth) may be done fast and cheap. Settle new cost-versus-quality choices
with a small measured test first.

## Releases (R1 and R2) and the fast-to-website rule

**The rule.** Every industry-model run investigates a fast-to-website first release. At
Phase 0, cost and offer an **R1**: every domain and every industry ring (sector) populated, 100 use cases, gates green,
built so that completing it later costs little rework. Four things make that possible:
- freeze every id for R1 and R2 before the first author (`research/ids_frozen.json`; reference/08 section 3f);
- make R1 closed under its inputs (the R1 closure check below);
- run the lens review before authoring;
- keep a leaner review plan for R1, and fold the skipped depth into the completion stage.

In the same turn as the offer, create the clean-up reminder for the completion stage (R2, the Backlog, the deferred
reviews, the website update), with a date: a note in the repository's tracker, and a scheduled reminder where one fits. Record the plan and
the reminder in the "Release plan" block of `STATE.md` (`templates/STATE.md`).

**Stages and releases.** Stages are the work; releases are what the website shows. **S1** delivers the blueprint
(Phases 0 to 3, every id frozen; no website change). **S2** delivers **R1** (Phases 4 to 8 for R1; live on the
sponsor's word). **S3** delivers **R2** (the R2 products, the deferred reviews, the website update, Phase 9).
Unscheduled ideas and gaps are the **Backlog**. The taxonomy's `priority` field keeps its values, because the scripts
read them: P1 = R1, P2 = R2, P3 = Backlog. Reports to the sponsor use S and R only.

**The R1 closure check** (the Phase 3 gate, and again on the written definitions after R1 authoring):
- every R1 product reads only R1 products: its taxonomy `upstream`, and after authoring each `consumes` and `fk` target;
- every domain has R1 gold, and every subdomain has an R1 product;
- a failure is closed by promoting the input to R1 or dropping the read.

The closure script (`r1_check.py`, a local working script; `--fix-up` lists the P2 inputs that would have to move to close R1)
is written per run. On written R1 definitions it can find R2 inputs the authors added; route them to the reviewers.

**How R2 runs** (S3):
1. **Batches.** `make_plan.py --release R2` cuts the R2 rows by domain and sorts them by R2 depth (how many R2 products
   stand between a row and R1), so a batch's own inputs come first. `ready.py --release R2` launches a batch only when
   every R2 input outside it is written. Run `status.py --release R2` at every completion (the stall check, reference/08
   section 3g). The three scripts are local working scripts in `products-staging/` until they are lifted into `scripts/`.
2. **The author brief addendum** (a local file, `products-staging/AUTHOR_BRIEF_R2.md`). R1 files are read-only to
   authors. A change an R2 product needs in an R1 product is written in the batch notes as
   `R1 change needed: DPnnn <column> <what> <why>`, for a reviewer to apply. A name that exists keeps its meaning
   (reference/05 rule 12).
3. **The R2 closure check**, `r2_check.py --written`: every R2 product reads only R1 or R2 products, never the Backlog,
   nothing upward and no cycle, in the taxonomy and in the written definitions. Run it after authoring, in every review
   and in the central pass.
4. **Cluster reviews by domain** own the R2 products of their domains and the R1 products of those domains that R2 asks
   to change (`make_reviews_r2.py` collects the R1 wiring, the plain-attribute keys whose owner is now R2, and every
   "R1 change needed" line). They never rename or remove an R1 column, measure or metric that a use case cites.
5. **A central pass** after the reviews takes the outside-cluster items, rewrites the lineage readers mechanically
   (`scripts/lineage_readers.py --write`, so reviewers skip lineage-only items) and runs `postreview_fix.py`'s example
   compare.
6. **The dossier** is extended for the release's domains before its authors start (reference/02 section 5).
7. **Use cases.** `curation.json pin` keeps every published use case through the re-rank. The target may go above 100:
   that is a question for the sponsor, with the evidence (reference/06 section 4). Telecom went to 120 on 1 December
   2026, the first pack past 100; the library review of 8 December 2026 decides whether other packs follow.
   Later-release products are restored to the authored use cases that R1 had to leave them out of.
8. **Checks the Shipping S3 run added (1.11.0).** Before R2 authors start: `scripts/check_key_registry.py` (every join
   key is its owner's primary key; GS1 examples carry valid check digits) and the dossier extension for the release
   (it can correct live R1 text). After the central pass: `scripts/sync_taxonomy_from_written.py --write`
   (taxonomy `upstream` and `sectors` follow the reviewed definitions). After the use-case
   restore: diff every use case's `value` block against the live YAML (it must be identical unless a value review ran),
   and rewrite the gap register so it lists the gaps that remain, never "planned R2" themes. Keep an S2-owed register
   (`products-staging/S3_OWED.md`, a local file) with an owner per item and close each line in a log.
9. **Publishing.** An update of a live industry needs no new approval once the gates are green and the sponsor has
   approved the industry's go-live. Run `check_site_bundle.py --previous` first, and update the live counts in
   `tests/test_site_export.py` in the same commit (reference/07).

**A vertical that lands after its horizontals.** Horizontals built before a vertical existed bind to its industry as
`standard-only` (or `gap`). The vertical's release re-binds them to its products. Use one binding agent per horizontal,
give each horizontal a patch release with its own gates, and refresh its gap register in the same release. Telecom's
R2 re-bound four. How: `reference/11-industry-horizontals.md` section 15.

## Horizontal industry models (one capability across industries)

A horizontal models a capability every industry runs (CVM and marketing, live 22 November 2026; contact centre and
service, live 23 November 2026; cyber resilience, live 24 November 2026; later finance, workforce) as a **universal
core plus industry overlays**, bound to each vertical's own books of record. Read `reference/11-industry-horizontals.md`
in full before Phase 0; the worked examples are the CVM and Marketing, Contact Centre and
Cyber Resilience packs (each run's `STATE.md`, a local file that is not published, holds its run log). A horizontal
masters only what its function's systems own; another horizontal may anchor the same entity (reference/11 section 11). Where a vertical already masters
the function's own records (FS ICT assets and incidents under DORA), those become equivalents, not anchors (reference/11
section 13). What changes, phase by phase:

0. **Frame.** `kind: horizontal` in `industry.yaml`. Sectors are the industries: `cross-industry` renamed "Universal
   core" plus one per overlay industry (floors: about 40 universal and, per industry, min(15, (100 - 40 - 12) / overlays)
   rounded down: 15 for three overlays, 12 for four; `cell_cap` 11). Functional areas
   are the capability's lifecycle. Add an `anchors` domain (plumbing, shown last). Keys come in two families: the
   function's own (for CVM `person_id`) and the anchored industry keys (`customer_id` "as the industry's book of record
   holds it"), plus an `industry_code` code list. Reuse the names and keys of any other horizontal that holds the same
   entity. Write the persona canon (`personas`, checked by `check_product.py`). Ask the sponsor whether the website
   shows the lifecycle view (`site.lifecycle_view`), and tell them the website's lifecycle ring today draws only the
   customer lifecycle: a horizontal with another lifecycle (cyber's NIST CSF functions) ships with
   `lifecycle_view: false` until the ring is generic. Run the `_industry` loader at this gate. Reuse the verticals'
   reference institutions and add a universal reference business.
1. **Research lanes.** One method-and-foundations lane, one cross-industry regulation lane, one or two functional lanes
   for the universal core, and one lane per industry overlay. Give every lane the existing vertical products it may bind
   to, and ask each proposal for `kind` (anchor, core, overlay), `industry_scope` and, for anchors, `binds_to`.
3. **Taxonomy.** Curate row by row in a script that fails when a proposal is neither used nor dropped. One anchor per
   entity, multi-industry. Apply the overlay test **by rule, not by lane**: which industries does this rule or signal
   bind? (CVM: credit, insurance, home moves, contract ends and regulated notices were universal.) One feature product
   per industry carries its signals into the universal scores. Run one independent lens review that also asks whether
   every gold score can be trained from its inputs (label, treated and control outcomes, features). Check every bound
   vertical DP id and name against its catalogue (`build_bindings.py`).
4. **Authoring and review.** Batch an industry's anchors and overlays together; the core by domain chain. Review the
   core by domain and each industry by one expert in it. Use `--taxonomy-rows` in every check (authors copy kind and
   scope from research otherwise). Keys are never masked; raw contact values are. The generator restricts every
   unmasked personal-data column and implements every AI tier, `none` included. Contract ids carry the pack prefix
   (`<layer>.cc_<domain>.<product>_v1`); run `check_repo.py` and `scripts/validate_pack.py` at the first generation.
   When compute is short launch strong-model reviews in waves of 4 or 5 (reference/08 section 3e), or agree the leaner review
   plan with the sponsor (merged clusters, 4 use-case reviewers; reference/11 section 13). Protection signals reach
   marketing (or service) only as suppression or support flags, through one protection anchor. Security-sensitive
   columns (`sens: restricted`: exploit detail, detection logic, exposure) name their readers in `restricted_readers`,
   and the generator restricts them like personal data; a security horizontal defends, never profiles staff.
6. **Use cases.** Universal use cases carry an "Industry nuance:" line per industry, written from the lane's research
   (`show_batch.py` prints it; `check_usecase_batch.py` does not count it as a third ctx sentence), size for the universal reference,
   and prove uplift with an experiment or holdout product. Launch a use-case batch only when the products it needs
   exist (or re-attach them after). Then run a **use-case expert review** (one reviewer per batch group, so no two edit
   one file): in CVM it cut most value models by 50 to 90% and fixed false nuance lines and holdouts that would have
   withheld legally required notices. Each reviewer's metric request names its use case and the row to cite, so
   `apply_metric_requests.py --attach` wires it in (in cyber, 17 of 18 landed metrics were never cited until Phase 9).
7. **Assemble.** Ship `<pack>/bindings.yaml` (bound, gap, standard-only, equivalents) and keep the research gap register
   current; reviewers' "drop or merge" suggestions that would breach a floor go to the next version's curation list.
8. **Website.** Set `site.group: horizontal`. The library lists it under **Industry Horizontals**; its landing is the
   **Core and Rings** wheel (hub = universal core, rings = industries) with a quiet "See it as the customer lifecycle"
   link to the lifecycle ring (unless `site.lifecycle_view: false`) and a clear "Back to Core and Rings" button;
   products show OVERLAY and ANCHOR badges.
   Review it locally with `build_site_bundle.py --mode preview --status-override <pack>=preview` before going live.

## Quality bars (non-negotiable)

**Evidence.** Never invent a regulation, an article number, a code list, a message name, a statistic or a date. Cite a
URL for every substantive claim. Check dates against today. Where a figure cannot be confirmed, leave it out or mark it,
and keep conflicting figures with both sources named.

**Contracts.** Every product needs all of the following:
- a business definition of 240 to 520 characters naming the governing standard;
- a grain sentence starting "One row per";
- a true minimal primary key, with the as-of or effective date in the key of every snapshot or versioned record;
- for every column: a type, a definition, an example, synonyms and a sensitivity;
- foreign keys that name the owning product's key column exactly (a role-named key such as `a_end_fibre_node_id` only
  where a product references one entity twice);
- a source for every column (an input it consumes or its own feed); a column no input can fill is dropped and logged as a gap;
- amounts with a currency (a `currency_code` column, or a `_usd`-style unit in the name, or the stated reporting currency);
- aggregation semantics that are right (flows sum; stocks are non-additive over time; ratios are never summed; on a CDC
  version table, metrics filter `current_version_flag = true` and distinct counts carry no non-additive window);
- 1 to 4 KPI metrics and AI context (instructions, three questions, synonyms);
- strict sovereignty, an `agentPolicy` tier, DQ rules, `qos`, `observability`, lineage through `consumes` ports, `schemaEvolution`, `lifecycle` and `docs`.

Plain business language beats a wrong specific.

**Use cases.** Every use case needs:
- products named by catalogue id and exact catalogue name;
- metrics that exist in the named product's semantics;
- a value model with at least one driver the organisation supplies, typical ranges with a stated basis, and a formula over the drivers;
- the regulations that drive it;
- illustrative figures only, sized for the reference institution.

**Vocabulary.** FLUID Spec (never "FLUID Specification"); Forge Engine (never "Forge compiler", never standalone
"FORGE"); the `fluid` CLI; data-product-forge; Command Centre (en-GB copy) or Command Center (en-US repos and code); Outcome
Optimiser; FLUX (a standard for the simulation of data products). Say plainly when a component is not yet released.

**Honesty.** Report what passed and what did not. "Validated" means schema- and policy-valid, not deployed or approved
by a data owner. Bindings stay `deployment-mode: mock` until a real platform is named.

## Working at scale

Large industries need parallel workers. The pattern that works: one output file per item, a per-item checker the worker runs
until it reports 0 errors, chunks of 1 to 3 products for expert work (up to 8 for drafts), a status script that reads the output
folder (never the worker transcripts), and relaunching only unfinished items. Generate every worker prompt from the plan
file and the index, never by hand. Give each worker its own scratch folder. Relay what one worker finds to the running
workers it affects (a join, a code list, a renamed column). Verify, do not trust: re-run every checker over everything
before merging. Details and failure modes: `reference/08-orchestration.md`.

**Model tiers: a fast model by default for lower-level work; a strong model only where it clearly
adds value over a fast one.** A fast model (a small fraction of a strong model's price) authors products and use-case drafts and does mechanical
work (lineage text, logged renames, regeneration, gate runs, site-data copies). A strong model does masters and the deep dive,
research lanes, lens and domain reviews, the central pass, use-case value reviews, the regulations panel and the
overseeing session. A mid model only after a two-review pilot shows it beats a strong model on time and cost; the strongest
available tier only on the sponsor's word. Cost each stage by tier at Phase 0. Table and evidence: `reference/08-orchestration.md` section 2.

## Files in this skill

| Path | Use it for |
|---|---|
| `reference/01-output-contract.md` | The exact files a pack contains, and how each feeds the Forge Engine, the Command Centre and the website |
| `reference/02-industry-research.md` | Sources, reference models per industry, the dossier, the evidence bar |
| `reference/03-sectors-and-domains.md` | Defining sectors, data domains, subdomains and functional areas, with tests |
| `reference/04-data-product-taxonomy.md` | Capability maps, layers, masters, keys, gap review, sizing |
| `reference/05-contract-standard.md` | Every contract block, the spec format, the review rules, governance defaults |
| `reference/06-use-case-library.md` | Research lanes, scoring, curation, ranking, the gap register and repo YAML |
| `reference/07-gates-and-tools.md` | Every gate and command, environment setup, the tool inventory |
| `reference/08-orchestration.md` | Running many workers safely; recovering from stalls and limits |
| `reference/09-lessons-learned.md` | Failure modes seen so far and the rule each produced |
| `reference/10-post-run-review.md` | The post-run review program: what it measures, the quality bars, closing a run |
| `reference/11-industry-horizontals.md` | Industry horizontals: industries as the sector axis, anchor/core/overlay products, the binding crosswalk, protection never targeting, per-industry value models, the website group; re-binding them when a vertical lands after them |
| `templates/` | `industry.yaml`, `pack.yaml`, `STATE.md` (with the release plan and the PAUSE POINT block); briefs for research lanes, lenses, compact product authoring, enrichment, cluster review and use cases; the use-case authoring batch |
| `scripts/` | Taxonomy (proposal listing, taxonomy build, needs mapping, key registry check, taxonomy sync from the written definitions); products (per-product checker, wording patches, metric requests, lineage readers); the use-case pipeline (source check, merge and rank, library data, batch checker, YAML emit, research folder); identity audit; the post-run review. See `scripts/README.md` |
| `CHANGELOG.md` | Versions and the lessons log. Read it first; add to it last |

Worked examples. The run folders named here are local working folders of the authors and are **not published**; the
published result of each run is the pack itself. In a clone, read the pack instead:
- Telecom (a two-release vertical: 533 products frozen, R1 351 and R2 177, 120 use cases, four horizontals re-bound).
  Run folder `workbench/telecom/` (not published).
- Cyber Resilience (the third horizontal: 175 products, four overlays, the leaner review plan). Run folder
  `workbench/cyber-resilience/` (not published).
- CVM and Marketing (the first industry horizontal: 162 products in the compact format, 7 lanes, a curated taxonomy
  script, a lens review, 46 authoring batches, 8 cluster reviews by domain and by industry, `bindings.yaml`). Run folder
  `workbench/cvm-marketing/` (not published).
- Financial Services (608 products in the spec format, 74 added use cases). Run folder not published.
- Tower Management (170 products in the compact format, cluster reviews, 100 use cases). Run folder not published.

Each run's working state file holds its run log and lessons; those files are not published either.

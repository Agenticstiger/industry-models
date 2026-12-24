# 07. Gates, commands and tools

## 1. Environment

```bash
python3.11 -m venv .venv                              # a Python 3.10+ virtualenv; releases from data-product-forge 0.27 need Python >= 3.10
.venv/bin/pip install "data-product-forge==<pinned version>" pyyaml jsonschema sqlglot pytest
export PATH="$PWD/.venv/bin:$PATH"
fluid --version
python -c "import fluid_build, os; print(sorted(os.listdir(os.path.join(os.path.dirname(fluid_build.__file__), 'schemas'))))"
```

- Use the newest stable `fluidVersion` the engine bundles. Pin the same data-product-forge version in
  `.github/workflows/validate.yml` for the pack.
- Use a Python 3.10+ virtualenv for a current engine; an older Python can only run an older engine (ask before
  downloading a newer runtime). Node is needed for Word documents (`workbench/tools/build_docx.js`, with the `docx` package
  installed). Without LibreOffice, Word files cannot be rendered to check layout; headless Chrome prints HTML to PDF and
  takes screenshots.
- When the pinned engine needs a newer Python than the machine has, validate locally against the target schema shipped
  in the engine wheel (`fluid_build/schemas/fluid-schema-<version>.json`, with `jsonschema`) and with the local engine
  (`fluid validate`; older engines print advisory region-map warnings for some regions), and let CI run the pinned
  engine. Say which you ran.
- The Command Centre importer validates a pack offline: `python3 scripts/optimizer-catalog.py validate <pack dir>` in the
  Command Centre repository (commercial).
- CI runs Python 3.11 on GitHub. `gh` must be logged in to read Actions results. If it is not, re-run every gate locally
  and say that you did.
- **History (1 Dec 2026): a local Forge 0.8.0 was not the judge of a pack pinned to 0.27.0.** Every pack now pins 0.50.3, so run that release locally (`pip install data-product-forge==0.50.3`). Then, 0.27.0 added rules 0.8.0 lacks (1 Dec 2026: no
  `columnRestrictions` with `access: allow`; no `policy.privacy.masking` on an expose a dbt-databricks build writes; no
  `rowLevelPolicy` on Databricks). Only CI runs the pinned engine, so read the CI result of the commit before calling a
  release green: `gh run view <run> --json jobs` and the conclusion of every `validate <pack>` job of the contract-validation workflow.
  "cancelled" at exactly 30 minutes is the job time limit, not a newer push: it proves nothing. From 19 Nov to 1 Dec 2026
  every 0.27.0 pack job stopped that way and hid 726 failing contracts.
- **Fixed in 1.9.1 (2 Dec 2026): every 0.7.6 generator calls `workbench/tools/forge_policy.py`** (`forge_027`), which
  turns allow lists into `access: deny` (labelled `rule: named-readers-only`) for every reader the list does not name,
  `privacy.masking` into `access: mask` with `nullify` plus a deny for the AI agent gateway, and drops `rowLevelPolicy`
  (not mapped on Databricks). A generator that needs row separation writes `authz.rowFilters` itself: one fixed boolean
  over the table's columns per reader (no session functions such as `is_member()` or `is_account_group_member()`, no
  subqueries; functions limited to lower, upper, length, trim, coalesce, abs), so the readers must map to the rows
  (for example one persona per legal entity). A new pack copies a 0.7.6 generator, so it inherits the call; keep it. The site export reads mask
  rules as masked columns (`masked_columns` in build_site_bundle.py).
- **From 17 Dec 2026 the ten generator-built packs are gated strict on Forge 0.50.3** (`fluid validate --strict`, pinned per
  pack in `.github/scripts/pick_packs.py` with `strict: "1"`; financial-services joined them the same day, migrated from 0.7.2 by `workbench/tools/migrate_fs_076.py`, so every pack is 0.7.6 on 0.50.3 strict). Strict fails a contract on
  warnings too, and 0.50.3 warns about what 0.27.0 never read. Every generator ends `contract_doc` with
  `forge_050(doc)` from `workbench/tools/forge_policy.py` (the shared adapter, ported from tower-management's 0.48 work), so
  a new pack copies the call and gets these fixes: (1) `metadata.owner.email` is `{{ env.FLUID_OWNER_EMAIL }}` and the
  deprecation contact is left out (no `*.example.com` placeholder; validate_contracts.sh sets the variable to an RFC 2606
  `.invalid` address); (2) a governance label (a Unity Catalog tag value) is cut to 256 characters at a sentence boundary;
  (3) `observability.onBreach` is not written (Databricks emails the owner; Slack and PagerDuty need a destination a
  workspace admin creates); (4) a dbt-from-Git build is not written (the repository does not exist, and Forge adds the rules
  to the uploaded project as dbt tests); acquisition builds stay; (5) a semantic dimension named like an entity is dropped
  (one MetricFlow namespace); (6) `<template>` text in a description or a label value is written as a `code span`; (7) a metric `filter`
  whose string literal holds a word the engine's SQL allow list blocks (`'DELETE'`, `'INSERT'`, `'MERGE'`, `'GRANT'`: it
  reads inside quotes) is written `concat('DEL', 'ETE')`; (8) a rule no release can run moves word for word to
  `extensions.declaredNotRun` with a `notRunBecause`: an accuracy bound or anomaly check over columns that are not numeric (a
  bound compares numbers; business conditions wait for `type: condition`, forge-cli #1270). **Foreign-key existence checks
  are not parked: they stay in `dq.rules`** (an earlier pass of 17 Dec 2026 parked 4,475 of them). The engine lets a reference
  rule read the contract itself, its `consumes[]` and the products the operator names in `FLUID_QUALITY_REFERENCE_ALLOWLIST`
  (comma-separated product ids, set in the environment of the run, never in a project file); a source-aligned product
  consumes nothing, so CI names the products of the pack it validates. `.github/scripts/validation_env.sh` holds that and the
  other operator stand-ins (`DATABRICKS_WAREHOUSE_ID`, `FLUID_ACQUISITION_SECRET_REF_ALLOWLIST`, `FLUID_OWNER_EMAIL`) and
  `fluid_pack_product_ids`; `validate_contracts.sh` and `.githooks/pre-commit` source it. An environment that runs
  `fluid test` sets its own list. Run a single contract with `source .github/scripts/validation_env.sh` first. Fix a new finding in
  `forge_050`, never in a generated contract, and regenerate. Result (strict, 2 jobs): telecom 528/0/0, health-care 400/0/0, energy-utilities 332/0/0, shipping-logistics 451/0/0, finance-procurement 208/0/0 (one
  `<country>` label fixed after the first run), cyber-resilience 175/0/0, cvm-marketing 162/0/0, contact-centre 148/0/0,
  hr-workforce 111/0/0 (PASS/WARN/FAIL). Forge 0.50 needs no composition index
  (`forge_index/` builds none); a validate call costs about a second on an idle machine.
- Forge 0.2x re-reads every `*.fluid.yaml` under the workspace root on each `fluid validate` call (the composition check
  of `consumes[]`), about 45 ms a file, so one call costs about two minutes at 2,500 contracts. validate_contracts.sh
  builds that index once per job (`.github/scripts/forge_index/`) and hands it to each call; never loop `fluid validate`
  over a 0.27.0 pack without it.

## 2. The gates, in the order CI runs them

| # | Gate | Command | Passes when |
|---|---|---|---|
| 1 | Contract validation | `FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh <pack>` with the pack's pinned engine (0.50.3 for every pack). The script sources `.github/scripts/validation_env.sh`, exports `FLUID_QUALITY_REFERENCE_ALLOWLIST` as the product ids of the packs it validates (when unset), and, when the composition index is not used, runs one warm-up `fluid validate` first so the parallel calls do not each scan cold | 0 FAIL. In strict mode a warning fails the contract, so none is left. Foreign-key existence checks run (see section 1). |
| 2 | Governance policy | `python .github/scripts/check_repo.py` | PASS: naming, layer and folder agree, strict sovereignty, agentPolicy with audit, training denied, semantics, sensitivity on every column, binding, lineage |
| 3 | Semantic integrity | `python tools/check_semantics.py` | 0 errors (warnings explained) |
| 4 | OSI model | `python tools/export_ossie.py --fetch --check --per-contract` (to regenerate, run it without `--check`; it needs Python 3.10 or later) | the enterprise model is valid, every contract is valid, and the committed model matches |
| 5 | Packs | `python tools/check_packs.py` | 0 problems in every pack |
| 6 | Index current | `python tools/build_index.py --check` | "pack index and use-case README are current" |
| 7 | Tests | `python -m pytest tests -q` | all pass |
| 8 | Lineage ports (CI job `lineage-and-identity`) | `python workbench/tools/trace_lineage.py . --json /tmp/trace.json` | 0 errors; every warning class counted and explained |
| 9 | Identity audit (CI job `lineage-and-identity`, all 11 packs) | `python skills/industry-model-builder/scripts/repoint_audit.py . --pack <pack>` | each shared identifier points at its book of record; every exception listed |
| 10 | Standards export (a step of the `fluid-validate` job) | `source .github/scripts/validation_env.sh && python tools/export_standards.py <pack>` | every contract exports with the engine's own exporters to ODCS 3.1.0 (per expose) and Bitol ODPS 1.0.0, and every document passes the JSON Schema the engine bundles |
| 11 | Standards alignment (CI workflow `standards-alignment`) | `python tools/align/check_alignment.py` | "alignment check: ok": every SSSOM file valid, every pack's status and coverage current |
| 12 | README pack table (CI job `readme-table`) | `python tools/readme_table.py --check` | the generated table in README.md is current |

A pre-commit hook (`.githooks/pre-commit`) re-validates the contracts a commit changes.

## 3. Tool inventory

**In the repository (`tools/`), run by CI:** `check_packs.py`, `build_index.py`, `packlib.py`, `check_semantics.py`,
`export_ossie.py` (Financial Services only; to be generalised), `export_standards.py` (ODCS and ODPS, every pack),
`align/check_alignment.py`, `readme_table.py`.

**In `workbench/tools/` (from the Financial Services build):**
- Generation: `generate2.py` with `fslib.py` (spec plus enrichment into contracts, FLUID 0.7.2), `seed_additions.py`, `curate_specs.py`.
- The review programme: `make_rev_inputs.py`, `next_chunks.py`, `rev_status.py`, `enrich_check.py` (the per-product checker), `merge_rev.py`, `review_stats.py`.
- Lineage: `trace_lineage.py`, `carry_lineage.py` (keeps the existing edges when regenerating), `close_reference_ports.py`.
- Standards: `fibo_index.py`, `fibo_align.py`, `apply_fibo.py`, `osi_export.py`.
- Quality: `validate_all.py`, `semantics_check.py`, `qa_audit.py`, `canon_check.py` (consistency of shared columns). CI runs every gate on each pull request.
- Documents: `build_docx.js` (the Word house style), `build_taxreview*.py`.

**In `workbench/tower-management/`:** `generate.py` and `products.py` (the FLUID 0.7.6 generator; start new packs from it).

**In this skill, for taxonomy and products (from the first large extend run):**

| Script | Step |
|---|---|
| `list_proposals.py` | list every lane's product proposals by domain and layer, near-duplicates grouped, use-case needs counted |
| `build_taxonomy.py` | the agreed taxonomy (with fixed-ref rows for late additions) into `products_index.txt` and one authoring row per product |
| `map_needs.py` | turn each use case's needs (lane proposal names) into product ids of the taxonomy |
| `check_product.py` | the per-product checker; `--all` adds references, layers, cycles and the one-name-one-meaning check |
| `apply_column_patches.py` | wording-only patches to existing definitions (definitions, examples, synonyms, AI text) |
| `apply_metric_requests.py` | add the metrics use-case authors request to the definitions, checked |
| `check_usecase_batch.py` | the per-batch use-case checker (metrics declared, value model, text rules) |
| `lineage_readers.py --defs <folder> [--write]` | a release's central pass: append the build readers (from the `consumes` graph) that each `taxonomy_lineage` text does not name; reports the count without `--write` (1.8.0) |

**In `workbench/telecom/` (the release scripts of the telecom run, to be lifted into `scripts/`, CHANGELOG 1.8.0 Next 1):**

| Script | Step |
|---|---|
| `research/r1_check.py [--fix-up]` | the R1 closure check: every R1 product reads only R1, every domain has R1 gold, every subdomain an R1 product |
| `research/r2_check.py --written` | the R2 closure check: every R2 product reads only R1 or R2 (never the Backlog), nothing upward, no cycle; `--written` also checks the definitions authors wrote (their `consumes` and `fk` targets). Exit 1 on any failure |
| `products-staging/make_plan.py --release R2` | R2 authoring batches by domain, sorted by R2 depth, prompts generated from the plan |
| `products-staging/ready.py --release R2 [N]` | the unlaunched batches whose R2 inputs outside the batch are written |
| `products-staging/status.py --release R2 [--check]` | progress from the output folder: done, partial and not-started batches (the stall check) |
| `products-staging/make_reviews_r2.py` | R2 cluster reviews by domain, each owning the R1 products R2 asks to change |

**In this skill (`skills/industry-model-builder/scripts/`), the use-case pipeline,** driven by `industry.yaml`:

| Script | Step |
|---|---|
| `check_sources.py` | fetch every cited URL, find each claim's anchors, report by lane |
| `merge_usecases.py` | validate the lanes, merge and alias, apply the curation, score, rank with coverage rules |
| `build_library_data.py` | build the library JSON for the website and the documents |
| `show_batch.py` | print use cases with each product's declared metrics, for authoring (`--slug`, and `--products` to read the definitions before the contracts exist) |
| `postreview_fix.py` | after the cluster reviews: owners' key-example formats, CDC uniqueness rules as current-version checks, subdomain case, the index rebuilt from the definitions |
| `emit_usecases.py` | write the authoring batches as v2 YAML in the house style |
| `apply_contract_updates.py` | add measures and metrics to contracts, touching nothing else |
| `build_repo_research.py` | write `<pack>/use-case-research/` |
| `repoint_audit.py` | audit identifiers against their books of record |

**Elsewhere:**
- The Command Centre (commercial) importer: `scripts/optimizer-catalog.py` in its own repository (not published here).
- The fluidfabric.eu website's library builder: `scripts/build-phoenix-library.mjs` in the website repository (not published here).
- The Forge Engine's industry agents: `fluid_build/cli/agent_specs/*.yaml` in Agenticstiger/forge-cli.
- The FLUID Spec schemas and the diffs between versions: `schema/` and `schema-diffs/` in open-data-protocol/fluid.

## 4. Before every push

1. Run `git branch --show-current`. It must show the branch you mean ("Everything up-to-date" once hid a push to the wrong branch).
2. Run `git fetch` and confirm you are not behind. Rebase onto, or fast-forward to, `origin/main`.
3. Re-run gates 1 to 7, plus 8 and 9 when contracts changed.
4. After the push, run `git ls-remote origin refs/heads/main` and confirm it equals your HEAD.
5. Do not write `set -o pipefail`-less loops that hide failures. Make every batch tool exit non-zero on the first unknown
   id; one silently skipped 54 contracts once.

## Gates added in 1.5.0 (industry horizontals)
- Phase 0: read `industry.yaml` through the `_industry` loader (it refuses a value cut by an unquoted comma).
- Phase 3 and 4: `check_product.py --taxonomy-rows workbench/<pack>/products-staging/taxonomy` refuses a definition
  whose name, layer, key, `product_kind` or `industry_scope` differs from its taxonomy row; in a `kind: horizontal`
  pack every product needs `product_kind` and `industry_scope`, anchors are bronze and list `binds_to`.
- Phase 7: `python workbench/<pack>/build_bindings.py` writes `<pack>/bindings.yaml` and fails on a bound DP id or name
  the vertical's catalogue does not hold; `--check` proves it is current.
- `map_needs.py --aliases <file>`: lanes guess other lanes' product names; map them before ranking.
- `check_sources.py` asks publications.europa.eu for XHTML, so CELEX anchors are read (1.4.0 item 4).

## Gates added in 1.6.0 (the contact-centre run)
- After every generation: `python scripts/validate_pack.py <pack> [--fluid]` validates every contract against the FLUID
  JSON Schema kept in `scripts/schemas/` (it survives a scratch-folder wipe) and, with `--fluid`, the local Forge Engine.
- At the first generation, not at assembly: `.github/scripts/check_repo.py`, because contract ids must be unique across
  the repository and a second horizontal reuses the first one's product names (namespace them, reference/05 section 1).
- `check_product.py` reads the persona canon from `industry.yaml personas` and refuses a `consumers` entry outside it;
  write the canon at Phase 0 (about 20 to 25 personas for a horizontal).
- `postreview_fix.py` compares example formats (runs of letters or digits collapsed) and skips code-list keys (`*_code`),
  whose values are different codes by design; in 1.5.1 17 of 17 proposed rewrites were noise.
- Register a new pack in four CI places in one commit: `PACK_FLUID_VERSIONS` in `.github/scripts/check_repo.py`, the pack
  tuple in `tools/check_semantics.py`, `PACKS` in `.github/scripts/validate_contracts.sh` and the matrix in
  `.github/workflows/validate.yml`; a test that names horizontals by id (`tests/test_site_export.py HORIZONTALS`) too.

## Gates added in 1.7.0 (the cyber-resilience run)
- Phase 1: `scripts/build_dossier.py` and the `check_sources.py` dossier checks (from the health-care branch): every
  instrument the dossier names is listed with its anchors, and a financial year (2025/26) is not read as an act.
- Phase 4: `check_product.py` checks `restricted_readers` like `pii_readers` (each one a consumer; a warning when no
  column is `sens: restricted`).
- Phase 4 after the reviews: `postreview_fix.py --dq-only` (the CDC uniqueness fix alone); without it, examples in the
  owner's key family that carry context (industry, regime, member state) are left alone and counted.
- Phase 6: `check_usecase_batch.py` reads `kind` from `industry.yaml` (beside the workdir, or `--industry`) and, in a
  horizontal, does not count the "Industry nuance:" sentence; it counts each batch file once, fails on an unreadable
  file or a slug key written twice, and prints `files N read of M named | authored in repo_authoring/: K`, so a count
  below K means a file was skipped.
- Phase 6: `apply_metric_requests.py` lists every landed metric no use case cites (NOT CITED); with `--attach` it adds
  each request's row to the use case it names. Re-run the batch checker and `emit_usecases.py` after.
- Phase 6: `build_library_data.py` keeps each lane use case's `industry_nuance` (one line per industry) and
  `show_batch.py` prints it.

## Gates added in 1.8.0 (the telecom run: releases R1 and R2)
- Phase 3, and after R1 authoring: the R1 closure check (`r1_check.py`). In S3: `r2_check.py --written` after
  authoring, in every R2 review and in the central pass; it must exit 0.
- A release's central pass: `scripts/lineage_readers.py --defs <definitions> --write`, then the dry run reports 0.
- Before publishing an update of a live industry: `python tools/site_export/check_site_bundle.py --previous <website
  data/industries> --change-summary <file>` (the website checkout's current data). It checks that every id a live link
  uses still exists, and writes the change summary (for example a release that adds products and use cases and removes none).
- A release of a live industry updates the expected counts in `tests/test_site_export.py`
  (`test_registry_lists_live_industries_and_tiles`) in the same commit. The test pins live counts on purpose, so it is
  the first gate to fail on a second release (for example 351 products and 100 use cases became 528 and 120).
- Rebuilding another pack's research folder (to fix a gap text after a re-binding, for example) uses
  `build_library_data.py --today <its research date>`, because `--today` defaults to today and stamps it on the research
  date and on every use case's "added" status. Diff the result: only the intended texts may change. Keep a pack's merged outputs (`library.json`, `top100.json`) in
  its local `usecases/merged/` working folder so a later run in the same checkout can rebuild without re-merging.
- `tools/export_ossie.py --check` needs Python 3.10 or later. On Python 3.9 it does not run; say so, and let CI run it.
- `workbench/tools/trace_lineage.py` (gate 8) globs `financial-services/` only, so for any other pack its result is
  vacuous. A copy that reads every pack reports no errors and only "references a
  master but does not consume its port" warnings, the class every pack has. Say which you ran until the tracer takes `--pack`.
- The website needs a recent Node (22.23.4 or later; Node 24 recommended) for a local build. On an older Node, run
  `npm test` and let the website's CI build; its branch previews may sit behind access control, so they cannot be checked headless.

**Gate runtimes and CI on the branch (1.11.0; updated 1.13.0).** Forge 0.50.3 strict (pinned for every pack) and `export_ossie.py --check` need Python 3.10+. Never keep that runtime in a temporary scratch folder (routine cleanup wipes them). Where no durable 3.10+ runtime exists, push the work branch and run the validate
workflow on it (`gh workflow run validate.yml --ref <branch>`; workflow_dispatch validates every pack), read each job's
conclusion, then rebase and open the pull request. The repository's pre-commit hook (`.githooks/pre-commit`) runs the local
`fluid validate --strict` on every staged contract: a release commit of about 900 contracts takes several minutes.


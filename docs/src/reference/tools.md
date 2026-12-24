---
title: Tools
description: The scripts in the repository, grouped by what they are for.
---

# Tools

Run every tool from the repository root. Install the dependencies first with
`pip install --require-hashes -r requirements/dev.txt`.

## Checks and generators in `tools/`

| Tool | What it does |
|---|---|
| `tools/check_packs.py` | The use-case gate: every use case is well formed and true to the products it names. |
| `tools/check_semantics.py` | Semantic-model integrity of each contract's `semantics` block. |
| `tools/build_index.py` | Generates `pack-index.json`, the pack bundles and the catalogues. `--check` fails when they are stale. |
| `tools/readme_table.py` | Generates the pack table in `README.md`. `--check` fails when it is stale. |
| `tools/docs_site.py` | Generates the pack pages and the release notes of this site. `--check` fails when they are stale. |
| `tools/export_standards.py` | Exports every contract to ODCS 3.1.0 and ODPS 1.0.0 and checks each document against its JSON Schema. |
| `tools/export_ossie.py` | Exports the financial-services contracts to an Open Semantic Interchange (Apache Ossie) model. |
| `tools/packlib.py` | Shared helpers: loading, the catalogue and the value formula. |

## Standards and alignment

| Tool | What it does |
|---|---|
| `tools/standards/fetch.py` | Downloads the pinned standards sources into a cache and verifies their sha256. |
| `tools/standards/build_index.py` | Builds the uniform term index of each registered standard. `--check` fails when a committed index is stale. |
| `tools/align/propose.py` | Proposes heuristic candidate mappings. |
| `tools/align/dossier.py` | Writes one dossier per product for the curators. |
| `tools/align/apply_curation.py` | Applies curation decisions and reviews to the SSSOM file. |
| `tools/align/check_alignment.py` | The alignment gate. `--write` refreshes `coverage.json`. |

See [Standards alignment](../concepts/standards-alignment.md) and
[`tools/align/README.md`](https://github.com/Agenticstiger/industry-models/blob/main/tools/align/README.md).

## Website export

`tools/site_export/` compiles the packs into the JSON the fluidfabric.eu industry library renders. It is optional. See
[`tools/site_export/README.md`](https://github.com/Agenticstiger/industry-models/blob/main/tools/site_export/README.md).

## CI scripts in `.github/scripts/`

| Script | What it does |
|---|---|
| `validate_contracts.sh` | Validates every contract of the packs you name. |
| `validation_env.sh` | The operator stand-ins a validation run needs, and `fluid_pack_product_ids`. |
| `check_repo.py` | The governance-policy gate. |
| `pick_packs.py` | Chooses the packs to validate, and pins the Forge Engine release of each. |

## Generators and the skill

| Where | What it does |
|---|---|
| `workbench/<pack>/generate.py` | Writes the contracts of a generator-built pack from its definitions. See [Regenerate a generator-built pack](../guides/regenerate-a-pack.md). |
| `workbench/tools/` | Tools shared by all packs, such as the lineage trace and the shared contract adapter. |
| `skills/industry-model-builder/scripts/` | The pipeline scripts of the method. See [Build a new industry pack](../guides/build-a-pack.md). |

The full inventory, with the commands in the order CI runs them, is
[`reference/07-gates-and-tools.md`](https://github.com/Agenticstiger/industry-models/blob/main/skills/industry-model-builder/reference/07-gates-and-tools.md)
in the skill.

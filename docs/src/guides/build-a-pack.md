---
title: Build a new industry pack
description: Create, extend or refresh an industry pack with the industry-model-builder skill.
---

# Build a new industry pack

The method for building, extending or refreshing a pack is the skill
[`skills/industry-model-builder`](https://github.com/Agenticstiger/industry-models/blob/main/skills/industry-model-builder/SKILL.md).
It holds the ten phases with their gates, the contract and use-case standards, the output contract, templates and the
pipeline scripts. AI agents and people use the same instructions.

## Before you start

1. Open an issue with the **New industry pack** template and wait for agreement, as
   [Contributing](../community/contributing.md) asks.
2. Work on a branch and open a pull request. Sign off every commit.
3. Read the skill's `CHANGELOG.md`: it holds every lesson so far.

## The modes

| Mode | Use it when |
|---|---|
| New industry | You start a pack: all phases, 0 to 9. |
| Extend a pack | You add a sector, a domain, products or use cases. Keep existing ids, keys and slugs, and re-run every gate over the whole pack. |
| Industry horizontal | You model one capability that every industry runs, with a universal core and industry overlays. |
| Refresh | A review date passed, a regulation moved or there is a new engine release. |

## The ten phases

| Phase | What it produces |
|---|---|
| 0. Frame the industry | `workbench/<pack>/industry.yaml`: scope, jurisdictions, the reference institution, sectors and domains. |
| 1. Research the industry | An evidence dossier, with every claim cited and primary sources first. |
| 2. Sectors, data domains and subdomains | The domain charter, reviewed by an independent lens. |
| 3. The data-product taxonomy | The taxonomy and product index, with every id frozen. |
| 4. Author the contracts | One definition per product, generated into FLUID contracts, then validated. |
| 5. Standards alignment and the semantic model | Mappings to the industry's standards and the semantic model. |
| 6. Research the top 100 use cases | The ranked use-case library, each use case naming its products, metrics and value logic. |
| 7. Assemble the pack | The pack manifest, catalogue and generated files. |
| 8. Publish and hand over | The pull request and the hand-over to the consumers. |
| 9. Review the run and improve the skill | The lessons of the run, added to the skill's `CHANGELOG.md`. |

Do not start a phase until the previous gate passes. Never invent a regulation, code list, statistic or date: cite
primary sources.

## Gates before the pull request

Run the gates in [The gates](../reference/gates.md) for what you touched, and the pack-specific checks the skill lists,
such as `check_product.py --all`. Add your lessons to the skill's `CHANGELOG.md` when you finish: improving the skill
is part of every run.

## Consumers of a pack

Only the Forge Engine is needed to build and validate a pack. The Command Centre and the fluidfabric.eu industry library
are optional consumers, and the steps that prepare a pack for them can be skipped.

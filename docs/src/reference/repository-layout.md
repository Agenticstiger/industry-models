---
title: Repository layout
description: What each top-level folder and file of the repository holds.
---

# Repository layout

## The packs

The eleven pack folders each have the same shape: `pack.yaml`, `catalogue.csv`, `bronze/`, `silver/`, `gold/`,
`use-cases/`, `alignment/`, and the generated `pack.catalogue.json` and `pack.bundle.json`. See the
[pack overview](../packs/index.md).

## Shared folders and files

| Path | Contents |
|---|---|
| `pack-index.json` | Generated: every pack, its version, digests and use-case summaries. Never edited by hand. |
| `schemas/` | JSON Schemas for the pack manifest (`industry-pack.v1`) and use cases (`usecase.v2`). |
| `standards/` | The standards registry and the term indexes. See [Standards registry](./standards-registry.md). |
| `tools/` | Checks, generators and the alignment tooling. See [Tools](./tools.md). |
| `workbench/` | Generator source for each pack, and the tools shared by all packs. The rest of the authors' workbench is not published. |
| `skills/industry-model-builder/` | The method for building a pack. |
| `requirements/` | Hash-pinned dependency sets that every workflow installs from. |
| `tests/` | The tests of the tooling. |
| `site/` | Teaser content for the website export. |
| `docs/` | This documentation site. |
| `.github/` | Workflows, scripts, issue and pull request templates, and Dependabot configuration. |
| `.githooks/` | A pre-commit hook that re-validates the contracts a commit changes. |

## Project files

| File | Purpose |
|---|---|
| `README.md` | The overview, with the generated pack table. |
| `AGENTS.md` | The instructions for AI agents and people working in the repository. |
| `CONTRIBUTING.md`, `GOVERNANCE.md`, `SECURITY.md`, `SUPPORT.md`, `CODE_OF_CONDUCT.md` | See [Community](../community/README.md). |
| `LICENSE`, `LICENSES/`, `NOTICE`, `THIRD-PARTY-NOTICES.md`, `REUSE.toml` | See [Licence and notices](../community/licence.md). |
| `CHANGELOG.md` | See [Release notes](./release-notes.md). |
| `CITATION.cff` | How to cite the repository. |

## Generated files

Never edit these by hand: `pack-index.json`, `<pack>/pack.bundle.json`, `<pack>/pack.catalogue.json`,
`<pack>/use-cases/README.md`, the pack pages and release notes of this site, and the pack table in `README.md`.

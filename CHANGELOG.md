# Changelog

All notable changes to this repository are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The history of each pack stays in that pack's own records
(its `README.md`, `pack.yaml` version and review logs).

## [Unreleased]

### Changed

- health-care 1.3.1: the README, the pack description and the website page now say that the pack is not for clinical
  decisions.
- cyber-resilience 1.1.0: 104 use cases after an integration review of the whole library (12 added, 8 merged into a
  better home, 18 value models corrected), with the Health Care links now bound and 31 more links to other packs.
- tower-management 1.1.0: 94 use cases after an integration review of the whole library (6 merged into a better home, 24
  value models corrected). Licences on public roads now cite section 13 of the Planning and Development Act 2024, which
  replaced section 254 of the 2000 Act on 26 November 2026. Old links to merged use cases open their new home.

## [1.0.0] - 2026-12-24

First release.

### Added

- Eleven industry packs with 3,293 data-product contracts on FLUID Spec 0.7.6 and 1,250 use cases. Each pack brings its
  research and a gap register, and every contract carries its own semantic model. Every pack is validated with
  `fluid validate --strict` on Forge Engine 0.50.3.
- Docs and READMEs that lead with the Data Mesh product types of FLUID Spec's `metadata.productType`: SDP
  (source-aligned), ADP (aggregate) and CDP (consumer-aligned). The `bronze/`, `silver/` and `gold/` folders,
  `metadata.layer` and the contract ids use the medallion names. The concepts page "Data product types" explains both.
- The documentation site (VuePress), with search, a page for each pack, `llms.txt` and `llms-full.txt`.
- The standards registry (`standards/`): pinned, machine-readable industry standards and a uniform term index, built
  by `tools/standards/`. Only names and identifiers are indexed; licensed text is not copied.
- The SSSOM standards-alignment check (`tools/align/`, workflow `standards-alignment`): mappings from products and
  columns to a standard's identifiers, a `coverage.json` per pack, and a `stable` or `preview` maturity for each
  standard. Mappings are curated with AI assistance, checked by independent AI verifiers and pending
  subject-matter-expert review.
- `tools/export_standards.py`, run for each pack in the validate job: every contract exports with the Forge Engine's
  own exporters to ODCS 3.1.0 (one data contract per expose) and Bitol ODPS 1.0.0, and each document is checked against
  the JSON Schema the engine bundles.
- A "Generators reproduce the packs" check: regenerating the ten generator-built packs must reproduce every committed
  file byte for byte.
- A merged use case keeps its old link: a pack's `use-case-research/moved.json` names each retired slug's new home, and
  the site export publishes it as `movedUseCases` in `industry.json`.
- `.github/scripts/validation_env.sh`, the operator stand-ins a validation run needs, shared by CI and the pre-commit
  hook, and a "Contract validation result" check that branch protection can require.
- `requirements/`: hash-pinned dependency sets for CI and contributors (`pip install --require-hashes`), kept current
  by Dependabot.
- The Apache-2.0 licence (`LICENSE`, `LICENSES/`, `NOTICE`), REUSE licence annotations (`REUSE.toml`) and
  `THIRD-PARTY-NOTICES.md`, which lists the owner and terms of every cited standard.
- Governance files: `CONTRIBUTING.md` with the Developer Certificate of Origin and the one list of gates,
  `CODE_OF_CONDUCT.md`, `GOVERNANCE.md`, `SECURITY.md`, `SUPPORT.md`, `CITATION.cff`, issue and pull request templates
  and `CODEOWNERS`.

### Notes

- Example values are fictitious: company names, phone numbers in reserved ranges, IBANs with invalid check digits, and
  synthetic clinical codes in health-care. The reference companies the packs are sized for are illustrative, not real.
- Placeholders that no one can register: AWS S3 bucket names start with `amzn-s3-demo-` (a prefix AWS reserves), Google
  Cloud project ids and bucket names contain `google` (which Google Cloud refuses), and example web addresses use the
  reserved `.example` domain. Agent policies name `approved-model-a` and `approved-model-b` instead of real AI models.
- Owner mailboxes are `{{ env.FLUID_OWNER_EMAIL }}`, set by the environment that applies a contract.
- Quality rules no Forge release can run yet sit word for word in `extensions.declaredNotRun` (forge-cli #1270).
  Foreign-key existence checks stay in `dq.rules`; they run where the operator names the referenced products in
  `FLUID_QUALITY_REFERENCE_ALLOWLIST`, which CI does for each pack.

### Security

- A secret scan, the DCO check, the REUSE check and OpenSSF Scorecard run in CI.
- The website hand-over runs only on a push to `main` after every check passes, and its secrets sit in a protected
  `site-handover` environment.
- Pack releases: a `pack-*` tag must point at a commit on `main`; the signing job runs no repository code; `SECURITY.md`
  gives the `cosign verify-blob` command for the signed index.
- Every workflow install is hash-pinned, every checkout that does not push drops its credentials, the validation script
  escapes file names in workflow commands, and the Ossie validator download is checked against pinned sha256 digests.

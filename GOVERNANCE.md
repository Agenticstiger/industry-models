<!-- Adapted from GOVERNANCE.md in Agenticstiger/forge-cli. -->
# Governance

This document describes how the Industry Models project is governed.

The project relies on two GitHub features. [Discussions](https://github.com/Agenticstiger/industry-models/discussions),
with an "Ideas" category, is where questions, proposals and significant decisions are discussed in the open. Private
vulnerability reporting (the repository's Security tab, "Report a vulnerability") is how security reports reach the
maintainers; see [SECURITY.md](SECURITY.md).

## Roles

- **Users** use the packs. They help by filing issues and joining [Discussions](https://github.com/Agenticstiger/industry-models/discussions).
- **Contributors** have had a pull request merged. All contributions follow the [Contributing Guide](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
- **Committers** have shown sustained, high-quality contributions. They have write access and can review, merge, triage and take part in release decisions. Existing committers nominate; maintainers approve.
- **Maintainers** set the direction of the project and decide on releases, governance changes and new committers. The maintainers are the owners listed in [CODEOWNERS](.github/CODEOWNERS), on behalf of Agentics Transformation Ltd.

## Decisions

Most decisions are made in pull requests. A pull request merges when it has one approving review from a committer or
maintainer, every gate passes and no review comment is unresolved. Content that the website publishes needs approval
from the owners named in CODEOWNERS.

Significant decisions (a new pack, a change to the contract or output standard, licensing, governance) follow this
process: open a Discussion in the "Ideas" category, allow at least 7 days for comment, then the maintainers decide and
record the reason in the thread. If there is no consensus, the maintainers decide.

## Alignment with the FLUID Spec

The FLUID Spec is a multi-party project that is not solely owned by Agentics Transformation Ltd. This repository
follows the published FLUID Spec and does not define it. Changes that need a change to the spec go to the spec project.

## Releases

Pack releases are tagged `pack-<name>-<version>` and follow [Semantic Versioning](https://semver.org/). The release
workflow publishes a signed pack index.

## Amendments

The maintainers may amend this document, following the process for significant decisions.

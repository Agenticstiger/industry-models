---
title: Governance
description: The roles in the project and how decisions are made.
---

# Governance

This page summarises [`GOVERNANCE.md`](https://github.com/Agenticstiger/industry-models/blob/main/GOVERNANCE.md).

## Roles

- **Users** use the packs and help by filing issues and joining Discussions.
- **Contributors** have had a pull request merged.
- **Committers** have shown sustained, high-quality contributions. They have write access and can review, merge and
  triage.
- **Maintainers** set the direction and decide on releases, governance changes and new committers. They are the owners
  listed in [CODEOWNERS](https://github.com/Agenticstiger/industry-models/blob/main/.github/CODEOWNERS).

## Decisions

Most decisions are made in pull requests. A pull request merges when it has one approving review from a committer or
maintainer, every gate passes and no review comment is unresolved. Content that the website publishes needs approval
from the owners named in CODEOWNERS.

Significant decisions (a new pack, a change to the contract or output standard, licensing, governance) start as a
Discussion in the Ideas category. The maintainers allow at least 7 days for comment, then decide and record the reason
in the thread.

## The FLUID Spec

The FLUID Spec is a multi-party project. This repository follows the published spec and does not define it. Changes
that need a change to the spec go to the spec project.

## Releases

Pack releases are tagged `pack-<name>-<version>` and follow Semantic Versioning. The release workflow publishes a
signed pack index.

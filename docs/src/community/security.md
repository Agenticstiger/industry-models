---
title: Security
description: How to report a vulnerability and how to verify a signed pack release.
---

# Security

This page summarises [`SECURITY.md`](https://github.com/Agenticstiger/industry-models/blob/main/SECURITY.md), which has the full policy.

## Report a vulnerability

**Do not report a vulnerability in a public issue.** Use GitHub's
[private vulnerability reporting](https://github.com/Agenticstiger/industry-models/security/advisories/new). `SECURITY.md` names a fallback if you cannot use the
form.

Include the type of issue and the files concerned, the commit, tag or branch, steps to reproduce, the impact and any
proof of concept.

## What counts

The packs are data: contracts, use cases and documents. Nothing in them is executed by this repository. In scope are
the tools in `tools/` and `.github/`, the signed release workflow, the site export, and any secret or personal data
committed by mistake. A mapping or content error is not a vulnerability: use the standards-mapping correction template.

## What to expect

We acknowledge a report within 48 hours, give an estimated timeline for a fix within 7 days and tell you when it is
fixed. We follow coordinated disclosure.

## Release integrity

Each pack release (a `pack-<name>-X.Y.Z` tag) publishes `pack-index.json` and its Sigstore keyless signature bundle as
assets of the GitHub release. Verify the signature, and the per-pack digest in the index, before you use a release. The
verification command is in `SECURITY.md`.

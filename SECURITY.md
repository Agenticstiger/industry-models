<!-- Adapted from SECURITY.md in Agenticstiger/forge-cli. -->
# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| `main` | yes |
| the latest release of each pack, tag `pack-<name>-X.Y.Z` (for example `pack-hr-workforce-1.0.0`) | yes |
| an older `pack-<name>-X.Y.Z` tag | only where a consumer still pins it and the issue is serious |

The version each pack's latest tag carries is in `pack-index.json`.

## Reporting a vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

Use GitHub's [private vulnerability reporting](https://github.com/Agenticstiger/industry-models/security/advisories/new).
It keeps the report private until a fix ships and lets us draft an advisory with you.

If you cannot use that form, email **change@agenticstransformation.com**.

Please include, as far as you can:

- the type of issue and the files or paths concerned;
- the commit, tag or branch affected;
- steps to reproduce, and the impact;
- any proof of concept.

## What counts

The packs are data (contracts, use cases, documents); nothing in them is executed by this repository. In scope: the
tools in `tools/` and `.github/`, the signed release workflow, the site export, and any secret or personal
data committed by mistake. A mapping or content error is not a vulnerability: use the standards-mapping correction
template.

## Disclosure

- We acknowledge a report within 48 hours.
- We give an estimated timeline for a fix within 7 days.
- We notify you when it is fixed and credit you in the release notes unless you prefer not to be named.

We follow [coordinated disclosure](https://en.wikipedia.org/wiki/Coordinated_vulnerability_disclosure). Please give us
reasonable time before going public, avoid privacy violations and service disruption, and do not access or modify
other people's data.

## Release integrity

Each pack release (a `pack-<name>-X.Y.Z` tag) publishes `pack-index.json` and its Sigstore keyless signature bundle,
`pack-index.json.sigstore.json`, as assets of the GitHub release. The signature is made by the `release-pack` workflow
of this repository, running for a `pack-*` tag, and says so in its certificate. Verify it, and the per-pack digest in the
index, before using a release. You need [cosign](https://docs.sigstore.dev/cosign/system_config/installation/) 2.x.

```bash
TAG=pack-hr-workforce-1.0.0   # the release you use
gh release download "$TAG" --repo Agenticstiger/industry-models --pattern 'pack-index.json*'

cosign verify-blob \
  --bundle pack-index.json.sigstore.json \
  --certificate-identity-regexp '^https://github\.com/Agenticstiger/industry-models/\.github/workflows/release-pack\.yml@refs/tags/pack-.*$' \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  pack-index.json
```

`Verified OK` means that file was signed by that workflow in this repository for a `pack-*` tag. Anything else (a
different workflow, repository or ref, or an edited file) fails. Then check the digest of each pack you consume against
the entry in the verified `pack-index.json`, and pin the tag.

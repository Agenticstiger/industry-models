---
title: The gates
description: The checks every pull request runs, summarised, with a link to the canonical commands.
---

# The gates

Every pull request runs the gates below. **The canonical list of commands, exactly as CI runs it, is in
[`CONTRIBUTING.md`](https://github.com/Agenticstiger/industry-models/blob/main/CONTRIBUTING.md#running-the-gates).**
This page summarises what each gate checks and does not repeat the commands, so the two cannot drift. Run the gates for
what you touched before you open a pull request, and say which you ran.

| Gate | What it checks | Workflow |
|---|---|---|
| Contract validation | Every contract against the FLUID Spec, with the Forge Engine release the pack pins. In strict mode a warning fails the contract. | `validate.yml` |
| Standards export | Every contract exports to ODCS 3.1.0 and ODPS 1.0.0 with the engine's exporters, and each document passes the engine's JSON Schema. | `validate.yml` |
| Governance policy | The policy every contract carries. See [The governance policy](../concepts/governance-policy.md). | `validate.yml` |
| Semantic integrity | The `semantics` block of each contract. | `validate.yml` |
| Open Semantic Interchange export | The financial-services contracts export to an Apache Ossie model that its validator accepts. The other packs are not exported yet. | `validate.yml` |
| Use cases | Schema, product ids, metrics, formula soundness, and that each range names its basis. | `validate.yml` |
| Generated index | `pack-index.json`, the bundles and the catalogues are current. | `validate.yml` |
| Tests | The tests of the tooling. | `validate.yml` |
| Lineage and identity | Every `consumes[]` edge resolves to a real output port, and shared identifiers point at their book of record. | `validate.yml` |
| README table | The pack table in `README.md` is current. | `validate.yml` |
| Generators | The generators reproduce the ten generator-built packs byte for byte. | `validate.yml` |
| Standards alignment | The SSSOM files, the coverage files and the standards index. | `alignment.yml` |
| Documentation site | The generated pages are current, the site builds and the built site has no dead link. | `docs.yml` |
| Licence | Every file carries licence information (REUSE). | `reuse.yml` |
| Secret scan | No secret is committed. | `secrets-scan.yml` |
| Sign-off | Every commit carries a Developer Certificate of Origin sign-off. | `dco.yml` |

OpenSSF Scorecard also runs (`scorecard.yml`).

## Strict validation

`FLUID_VALIDATE_STRICT=1` is what CI sets for every pack. Validating a whole pack can take a long time, so validate the
contracts you changed first. See [Validate a pack as CI does](../guides/validate-a-pack.md).

## The documentation gate

```bash
python tools/docs_site.py --check
cd docs && npm ci && npm run docs:build && npm run docs:check-links
```

`docs_site.py --check` fails when a generated page is stale. The build fails on a dead internal link. The link check
reads the built HTML and fails on any reference that no file in the build serves.

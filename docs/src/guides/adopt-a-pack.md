---
title: Adopt a pack
description: Copy a pack into your repository, give contracts real bindings and run them per environment.
---

# Adopt a pack

This guide covers what to do after the steps in [Use a pack in your platform](../get-started/use-a-pack.md): wiring the
contracts to your platform and your environments.

## 1. Copy the pack with its structure

Copy the whole pack folder, or the contracts you need together with the products they consume. A contract that consumes
a product you did not copy cannot be composed. The `consumes` block of a contract and the `catalogue.csv` columns
`layer` and `upstream_products` show what it needs.

## 2. Replace the bindings

Every `exposes[].binding` in a pack is a mock, shaped like the platform the pack targets (for example Databricks tables
and Redpanda topics in the Telco Towers pack). Replace each binding with a real one for your platform: its `platform`,
`format` and `location`. Remove the `deployment-mode: mock` label.

Settings that belong to where the contract is applied, and not to the contract, stay in the environment. For example,
the Telco Towers contracts' Redpanda builds read credentials from an environment variable, and the operator allows that
pairing with `FLUID_ACQUISITION_SECRET_REF_ALLOWLIST`. `.github/scripts/validation_env.sh` documents each stand-in.

## 3. Set the environment

At minimum, set the owner's mailbox and the reference allowlist for your workspace:

```bash
export FLUID_OWNER_EMAIL=data-products@your-company.example
export FLUID_QUALITY_REFERENCE_ALLOWLIST="<comma-separated product ids in your workspace>"
```

Keep these in the environment of the run, never in a project file.

## 4. Use overlays for environments

The Forge Engine can apply a per-environment overlay over a base contract (`fluid <command> --env <name>`), so one
contract serves development, staging and production without copies. How overlays are found and merged depends on the
engine release and the contract's `fluidVersion`; read the Forge Engine documentation for the release you run
(the packs use FLUID Spec 0.7.6 and Forge Engine 0.50.3), then check each overlay with `fluid validate --strict`.

## 5. Validate, plan, apply, publish

```bash
fluid validate --strict <contract>
fluid plan <contract>
fluid apply <contract>
fluid publish <contract>
```

`plan` and `apply` need real bindings. Publish in the order SDP (`bronze/`), then ADP (`silver/`), then CDP (`gold/`). Run each command with
`--help` for the options of your release.

## 6. Re-confirm what the pack cannot know

The contracts are reviewed drafts. Have each data owner confirm the contract, the sensitivity of each column and the
retention. Lineage labelled `content-inferred` or `proposed` needs a domain owner's confirmation. Replace the
illustrative figures in the use cases with your own drivers.

---
title: Quickstart
description: Set up a Python environment, validate one contract with the Forge Engine and browse a pack.
---

# Quickstart

This page takes you from a clone to a validated contract in a few minutes. You need Git and Python 3.10 or later (CI
uses 3.11).

## 1. Get the repository

```bash
git clone https://github.com/Agenticstiger/industry-models.git
cd industry-models
```

## 2. Install the tools

The Forge Engine is the `fluid` CLI. It ships in the `data-product-forge` package, release 0.50.3, which every pack
pins. The hash-pinned contributor set installs it together with the tools the repository checks use.

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements/dev.txt
fluid --version
```

## 3. Validate one contract

The contracts take the owner's mailbox from the environment, so set it first. Any address works for validation.

```bash
export FLUID_OWNER_EMAIL=you@your-company.example
fluid validate --strict financial-services/silver/dp363_counterparty_credit_exposure.fluid.yaml
```

A passing run exits with code 0 and prints no failure. The first validation of an ADP or CDP contract (the `silver/` or `gold/` folder) can take
several minutes: the engine scans the workspace once to learn which products compose with each other, and then caches
the result.

## 4. Browse a pack

Pick a pack from the [overview](../packs/index.md). Each pack folder has the same shape:

```text
<pack>/
  README.md            what the pack covers and how it was built
  catalogue.csv        one row per data product
  bronze/  silver/  gold/   the contracts (SDP, ADP, CDP), named dpNNN_<product>.fluid.yaml
  use-cases/           business use cases
  alignment/           the mapping to the industry's standards
```

Look at the catalogue and a use case:

```bash
head -3 health-care/catalogue.csv
ls health-care/use-cases
```

## Next steps

- [Use a pack in your platform](./use-a-pack.md): copy contracts and replace the placeholders.
- [Validate a pack as CI does](../guides/validate-a-pack.md): the strict, whole-pack run.
- [Concepts](../concepts/README.md): what a data product, a layer and a use case are here.

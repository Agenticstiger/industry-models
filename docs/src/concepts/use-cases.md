---
title: Use cases and value models
description: How a pack states business use cases, the products they need and an illustrative value model.
---

# Use cases and value models

A pack's **use cases** are the business reasons for its data products. Each is a YAML file in the standard
`fluid.dev/optimizer/v2` format (`kind: UseCase`), kept under `<pack>/use-cases/<function>/` and named
`<slug>.usecase.yaml`. The format is specified by
[`schemas/usecase.v2.schema.json`](https://github.com/Agenticstiger/industry-models/blob/main/schemas/usecase.v2.schema.json).

## What a use case states

- **Metadata:** a slug, a name and a function (the kind of work, for example `access` in Health Care).
- **Spec:** the sponsor, the problem and the business context.
- **Data products:** the products it needs, by stable taxonomy id (for example `DP122`), each with its role and a
  criticality of `required` or `optional`.
- **Metrics:** each read from a named product's own semantic model, with a unit and a direction (`up` or `down`, the better way).
- **Value:** a type (`revenue`, `cost_saving`, `risk_reduction` or `productivity`), a currency, a horizon in months, a
  confidence, the drivers and a formula over the driver ids.
- **Regulations:** the instruments that drive the use case.

## The value model

A value model is a formula over **drivers**, using `+ - * /` and parentheses. A driver has an id, a label and a unit,
and is stated in one of two ways:

- an `example` value, a sample for the reference institution that you replace with your own; or
- a `typical` range with `low`, `likely` and `high` values, which must also name its basis.

| `basisType` | Meaning |
|---|---|
| `published` | A published figure, cited in the `basis` text. |
| `observed` | A figure observed in data, described in the `basis` text. |
| `assumption` | A planning assumption, stated as such and to be calibrated with your own data. |

The checker `tools/check_packs.py` verifies the schema, product ids, metrics and the soundness of the formula, and that
each range names its basis.

## How to read the figures

**The figures are illustrative.** They are planning assumptions for a fictional reference institution, written in the
currency of the pack. They are not benchmarks, and a pack never presents them as such. Enter your own drivers before
relying on a number.

## Where to find them

- Each pack folder has `use-cases/`, with a generated `README.md` that lists every use case by function.
- [`pack-index.json`](https://github.com/Agenticstiger/industry-models/blob/main/pack-index.json) lists them all.
- The [pack pages](../packs/index.md) count them by function and value type.
- The evidence behind the ranking is in each pack's `use-case-research/` folder, where it exists.

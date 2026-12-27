---
title: Use-case schema
description: The fields of a fluid.dev/optimizer/v2 use case.
---

# Use-case schema

A use case is a YAML file with `apiVersion: fluid.dev/optimizer/v2` and `kind: UseCase`. The schema is
[`schemas/usecase.v2.schema.json`](https://github.com/Agenticstiger/industry-models/blob/main/schemas/usecase.v2.schema.json).
It is a superset of `fluid.dev/optimizer/v1`. See [Use cases and value models](../concepts/use-cases.md) for how to read
one.

## Fields

| Field | Required | Meaning |
|---|---|---|
| `metadata.slug` | yes | The identifier of the use case. |
| `metadata.name` | yes | Its display name. |
| `metadata.function` | yes | The business function. It must equal the name of the folder the file is in. |
| `spec.sponsor` | no | The role that typically sponsors it. |
| `spec.problem` | yes | The problem it solves. |
| `spec.businessContext` | yes | How the data products help. |
| `spec.dataProducts[]` | yes | `ref` (the stable taxonomy id), `name`, `role` and `criticality` (`required` or `optional`). |
| `spec.metrics[]` | yes | `name`, `from` (a product and one of its metrics), `unit`, `direction` (`up` or `down`) and an optional `kpi`. |
| `spec.value.type` | yes | `revenue`, `cost_saving`, `risk_reduction` or `productivity`. |
| `spec.value.currency` | yes | The currency of the figures. |
| `spec.value.horizonMonths` | yes | The horizon, in months. |
| `spec.value.confidence` | yes | A number. |
| `spec.value.drivers[]` | yes | An `id`, a `label` and a `unit`, then either an `example`, or a `typical` range (`low`, `likely`, `high`) with a `basisType` (`assumption`, `published` or `observed`) and a `basis`. |
| `spec.value.formula` | yes | Arithmetic over driver ids: `+ - * /` and parentheses. |
| `spec.regulations[]` | no | The regulations that drive the use case. |
| `import.initialStage` | no | `idea`, `qualified`, `planned`, `building` or `live`. |

A driver is either an `example` or a `typical` range with its basis, never both.

## Check a use case

```bash
python tools/check_packs.py
python tools/build_index.py --check
```

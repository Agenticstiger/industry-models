# Semantic models: FLUID aligned to the Open Semantic Interchange

Every contract's `exposes[].semantics` block describes the business meaning of its data (entities, dimensions, measures, metrics) so that BI tools and AI agents query it correctly instead of guessing. FLUID v0.7.2 designs this block to be OSI-aligned; this folder proves it.

**Open Semantic Interchange (OSI)** is the vendor-neutral, open specification for exchanging semantic models across analytics, BI and AI platforms, now an incubating project at the Apache Software Foundation as [Apache Ossie](https://github.com/apache/ossie). This repository targets the core metadata specification **0.2.0.dev0**.

## What is here

[`financial-services.ossie.yaml`](financial-services.ossie.yaml) is one Ossie semantic model generated from all 608 contracts:

| Ossie construct | Count | Comes from |
|---|---:|---|
| Datasets | 608 | One per data product |
| Fields | 10,748 | Every column, with multi-dialect expression, `is_time` role, label, definition, datatype and synonyms |
| Relationships | 1002 | Foreign-key columns that point at another product's primary or unique key |
| Metrics | 3,737 | Every measure and every KPI metric, as governed SQL expressions with AI context |

## How FLUID maps to OSI

| FLUID contract | OSI (Apache Ossie) |
|---|---|
| Data product (`exposeId`) and its `binding` | `dataset` and its `source` |
| Primary entity | `primary_key` (composite keys supported) |
| Unique entity | `unique_keys` |
| Column with sensitivity, definition, synonyms | `field` with `expression`, `datatype`, `label`, `description`, `ai_context.synonyms` |
| Time dimension | `field.dimension.is_time` |
| Foreign entity with a resolved reference | `relationship` (`from_columns` to `to_columns`) |
| Measure (`agg`, `expr`) | `metric` with an aggregate `expression` |
| Ratio and derived metrics | `metric` expressions built from their inputs |
| Semi-additive measure (`nonAdditiveDimension`) | `ai_context.instructions` on the metric, so agents never sum across time |
| `semantics.labels` (grain, instructions, questions, synonyms) | `ai_context` at dataset level |
| Governance (classification, jurisdiction, AI tier) | dataset `custom_extensions` (vendor `FLUID`) |

## Validation

- The enterprise model passes the **official Ossie validator** (JSON schema, unique names, resolvable references, relationship arity and SQL parsing per dialect), pinned to Apache Ossie commit `939a3061` and re-run by CI on every push.
- Every contract on its own is also exported and validated: 608 of 608 single-contract models pass.
- A FLUID-side semantic integrity check covers every contract: 2,036 entities, 3,078 dimensions, 1,761 measures (957 semi-additive), 1,976 KPI metrics, with no dangling references.

```bash
pip install pyyaml jsonschema sqlglot
curl -fsSLO https://raw.githubusercontent.com/apache/ossie/939a3061e53e11c82a347fcaed9b050f275990b9/validation/validate.py
curl -fsSLO https://raw.githubusercontent.com/apache/ossie/939a3061e53e11c82a347fcaed9b050f275990b9/core-spec/ossie-schema.json
python validate.py financial-services.ossie.yaml --schema ossie-schema.json
```

Relationships are only emitted where the referenced column is that product's primary or unique key; 389 references point at a part of a composite key and stay as FLUID foreign entities and `references` labels.


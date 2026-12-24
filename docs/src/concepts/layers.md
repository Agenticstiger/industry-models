---
title: Data product types (SDP, ADP and CDP)
description: How the three data product types of a pack, SDP, ADP and CDP, relate to source systems, domains and consumers, and how they map to the bronze, silver and gold folders.
---

# Data product types: SDP, ADP and CDP

Every data product is one of three Data Mesh types:

- **SDP**: source-aligned data product.
- **ADP**: aggregate data product.
- **CDP**: consumer-aligned data product.

The type of a product is set in the contract (`metadata.productType`). The Forge Engine validator checks it against the
`metadata.layer` value, and a governance check makes the folder, the layer and the prefix of the contract id agree.

| Type | Folder | Aligned to | What it is |
|---|---|---|---|
| **SDP** (source-aligned data product) | `bronze/` | the source systems | Products next to the system of record: what a source emits. Masters and books of record are SDPs. |
| **ADP** (aggregate data product) | `silver/` | a domain | Products that master, join and model the data of one domain. |
| **CDP** (consumer-aligned data product) | `gold/` | the consumer | Products that serve analysts, applications, regulatory reports and AI agents. |

## Why two sets of names

FLUID Spec's `productType` is the canonical classification. It uses the Data Mesh names SDP, ADP and CDP, and this
documentation leads with them.

The folders and the `metadata.layer` value keep the medallion names (bronze, silver and gold), because many teams know
them and because paths and contract ids are stable. Each product carries both. The validator requires the two to agree:
SDP with bronze, ADP with silver and CDP with gold. A contract where they disagree fails.

## Rules that follow

- **Types flow upward.** A product may consume products of its own type or an earlier one (SDP, then ADP, then CDP). A
  contract that consumes a later type fails the governance check.
- **No cycles.** The lineage graph of the pack must have none.
- **Everything resolves.** A contract that consumes a product the pack does not hold is refused.
- **Contract ids** start with the layer: `bronze.`, `silver.` or `gold.`.

## In the pack overview

The pack pages and the [overview](../packs/index.md) show products as `total (SDP/ADP/CDP)`. For example, Health Care
has 400 products: 172 SDP, 135 ADP and 93 CDP.

For the method that decides which products exist of each type, see the
[industry-model-builder skill](../guides/build-a-pack.md).

---
title: The governance policy
description: The governance blocks every contract in a pack carries, and the gate that enforces them.
---

# The governance policy

Every contract in every pack carries the same governance blocks. The gate `.github/scripts/check_repo.py` fails when a
contract lacks one.

| Requirement | What the gate checks |
|---|---|
| **Naming** | The file is `dpNNN_<slug>.fluid.yaml`, and the `labels.taxonomy-id` matches the prefix. |
| **Layer** | The folder, `metadata.layer` and the id prefix agree. |
| **Spec version** | `fluidVersion` is the version the pack pins, and `kind` is `DataProduct`. |
| **Strict sovereignty** | `sovereignty` sets a jurisdiction and allowed regions, and `enforcementMode` is `strict`. |
| **Agent policy** | `policy.agentPolicy` is mandatory, `auditRequired` is true, and training and fine-tuning are denied. |
| **AI access tier** | `ai-access-tier` is one of `open`, `controlled`, `restricted` or `none`. A product with tier `none` allows no use case and no model. |
| **Semantics** | A `semantics` block is present. |
| **Sensitivity** | Every column has a sensitivity classification. |
| **Binding and lineage** | Both are present. |
| **Integrity across contracts** | Column references resolve, `consumes` and `lineage.upstream` agree, layers flow upward and there are no cycles. |

## What the agent policy does

An AI agent that reads a product is bound by that product's `agentPolicy`: the use cases it may and may not serve (for
example inference and analysis allowed, training denied), token limits, whether it may store data, a retention policy,
mandatory audit, and a stated purpose limitation. In the Health Care pack, for example, personal and health data are hashed, tokenised or
column-restricted and never served to AI agents. See [Health Care](../packs/health-care.md).

## What sovereignty does

`sovereignty` names the jurisdiction, the regions where data may live and the regions it may not, and, in the
reference contracts, that cross-border transfer is not allowed. Enforcement is strict.

## Other checks

- `tools/check_semantics.py` checks the semantic integrity of each `semantics` block.
- `tools/export_ossie.py` exports the financial-services contracts to an Open Semantic Interchange model and validates
  it.

See [The gates](../reference/gates.md) for the whole list. These are policies of this repository. They are not legal
advice, and data owners and compliance teams must confirm a contract before use.

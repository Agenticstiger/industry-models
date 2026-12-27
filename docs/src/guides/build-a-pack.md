---
title: Propose or change an industry pack
description: Agree a new industry pack with the maintainers, or change an existing one.
---

# Propose or change an industry pack

## Propose a new pack

1. Open an issue with the **New industry pack** template: the industry, its scope and the published standards and
   primary sources it would cite.
2. Wait for agreement before you build anything, as [Contributing](../community/contributing.md) asks.

## Change an existing pack

1. Work on a branch and open a pull request. Sign off every commit.
2. Keep existing ids, keys and slugs: other packs and adopters refer to them.
3. Edit the source of the pack and regenerate it. See [Regenerate a generator-built pack](./regenerate-a-pack.md).
4. Run [the gates](../reference/gates.md) for what you touched.

Never invent a regulation, code list, statistic or date: cite primary sources.

## Consumers of a pack

Only the Forge Engine is needed to validate a pack. The Command Centre and the fluidfabric.eu industry library are
optional consumers.

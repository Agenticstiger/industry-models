---
title: Regenerate a generator-built pack
description: Change a product definition and rewrite the contracts, and how CI checks that the generators reproduce the packs.
---

# Regenerate a generator-built pack

Ten of the eleven packs are written by generators (the folders with a `products.py` in `workbench/`). Their source is in `workbench/<pack>/`: `generate.py`, `products.py`,
the per-product definitions and `industry.yaml`. Shared helpers are in `workbench/tools/`. The other pack,
financial-services, is not reproduced from published source: its contracts are the source of truth, so they are edited directly.

**Never edit a generated contract by hand.** Fix the definition or the shared adapter and regenerate, so the next run
does not undo your change.

## Change and regenerate

1. Edit the product definition under `workbench/<pack>/products/`, or `products.py`, or the shared adapter
   `workbench/tools/forge_policy.py` when the fix applies to every pack.
2. Check the definitions, then rewrite the contracts and the pack's `catalogue.csv`:

   ```bash
   python skills/industry-model-builder/scripts/check_product.py --products workbench/<pack>/products --industry workbench/<pack>/industry.yaml --all
   python workbench/<pack>/generate.py
   ```

3. Rebuild the generated index files:

   ```bash
   python tools/build_index.py
   ```

4. Check that the working tree changed only where you intended: `git status` and `git diff`.
5. Run the gates in [The gates](../reference/gates.md), starting with the validation of the contracts you changed.

## The CI check

The `generators` check runs every generator and fails on any difference from the committed files:

```bash
for defs in workbench/*/products.py; do python "$(dirname "$defs")/generate.py"; done && git status --porcelain
```

The output must be empty. A pack whose committed contracts differ from what its generator writes fails the pull
request. That is how the repository shows that the generator source reproduces every generated pack.

## What does not ship

The workbench holds more than the generators: research, review and working notes that are not published. A few tools
there read those files and cannot run in a clone. The generators and the shared tools do.

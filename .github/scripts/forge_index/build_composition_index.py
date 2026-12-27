"""Build the composition index the FLUID Forge CLI would build, once, for a whole CI job.

Why: from Forge 0.2x, `fluid validate <file>` checks `consumes[]` composition (a gold product may read silver, and so
on). To learn each upstream's product type it walks up from the contract to the workspace root (the folder holding
`.git`) and parses EVERY `*.fluid.yaml` there, on every call. With about 2,500 contracts in this repository one call
spends about two minutes parsing, so a pack of 500 contracts needs hours and the CI job hit its 30-minute limit from
19 Nov 2026 on, which GitHub reports as "cancelled".

This script asks the CLI's own functions (`_iter_fluid_yaml` and `_index_entry` in `fluid_build.forge.product_types`)
for the entry of every contract once, and writes them to a JSON table keyed by real path. `sitecustomize.py` (next to
this file) hands that table back to each `fluid validate` process. Each contract is still validated by its own
`fluid validate <file>` process: only the re-parsing of the sibling contracts is saved, and the entries are the ones
the CLI itself computes.

Usage: python build_composition_index.py <workspace root> <output.json>
Exits 3 when the installed CLI has no composition index (Forge 0.8.0): the caller then runs without the table.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

try:
    from fluid_build.forge import product_types as pt
except Exception:  # noqa: BLE001 - an older CLI without composition rules
    sys.exit(3)
if not (hasattr(pt, "_iter_fluid_yaml") and hasattr(pt, "_index_entry")):
    sys.exit(3)


def entry(path: str):
    result = pt._index_entry(Path(path))
    return os.path.realpath(path), (list(result) if result is not None else None)


def main() -> int:
    root, out = Path(sys.argv[1]).resolve(), sys.argv[2]
    paths = sorted(str(p) for p in pt._iter_fluid_yaml(root))
    with ProcessPoolExecutor() as pool:
        table = dict(pool.map(entry, paths, chunksize=32))
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(table, fh)
    indexed = sum(1 for v in table.values() if v is not None)
    print(f"composition index: {len(table)} contracts read once, {indexed} with an id")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Add the missing build readers to each product's `taxonomy_lineage` text (a release's central pass, skill 1.8.0).

    python skills/industry-model-builder/scripts/lineage_readers.py --defs workbench/<pack>/products-staging/new [--write]

`taxonomy_lineage` is prose ("Source -> DPnnn -> readers"). Authors and reviewers name the readers they know. A later
release adds products that read earlier ones (the telecom R2 added 177 products to a live R1 of 351), so many earlier
products gain readers their text does not name. Reviewers skip these lineage-only items; this script rewrites them
mechanically from the final graph after the cluster reviews.

A reader here is a product whose `consumes` names this product (a build input). Fk joins are not listed: a master such
as telecom DP066 has over 100. Missing readers are appended as "; also read by DPxxx, DPyyy". Text already there is
left alone. Without --write it only reports. Generic over any definitions folder via --defs.
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--defs", required=True, help="the folder of product definitions (DPnnn.json) to read and fix in place")
    ap.add_argument("--write", action="store_true", help="save the rewritten texts (default: report only)")
    a = ap.parse_args()
    defs = Path(a.defs)
    files = sorted(defs.glob("DP[0-9][0-9][0-9].json"))
    if not files:
        raise SystemExit(f"no DPnnn.json definitions in {defs}")
    P = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in files}
    readers = defaultdict(set)
    for ref, d in P.items():
        for c in d.get("consumes") or []:
            if c and c[0] != ref:
                readers[c[0]].add(ref)
    changed = 0
    for ref, d in P.items():
        lin = d.get("taxonomy_lineage", "")
        named = set(re.findall(r"\bDP\d{3}\b", lin.split(f"-> {ref} ->", 1)[-1])) if f"-> {ref} ->" in lin else set(re.findall(r"\bDP\d{3}\b", lin))
        missing = sorted(readers[ref] - named - {ref})
        if not missing:
            continue
        changed += 1
        new = lin.rstrip(" .") + "; also read by " + ", ".join(missing)
        if a.write:
            d["taxonomy_lineage"] = new
            (defs / f"{ref}.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"products {len(P)}; lineage texts missing build readers: {changed}" + (" (written)" if a.write else " (report only)"))


if __name__ == "__main__":
    main()

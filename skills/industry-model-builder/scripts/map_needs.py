#!/usr/bin/env python3
"""Turn each use case's `needs` (names of products its lane proposed) into data-product refs of the agreed taxonomy.

Research lanes name existing products by id and the new data a use case needs by the names of their own proposals.
Once the taxonomy is agreed (build_taxonomy.py), every proposal either became a product (its id is in a taxonomy row's
`from`) or was dropped. This script rewrites each lane file for the use-case pipeline:

- a need whose proposal became DPnnn is added to the use case's `data_products` as {"ref": "DPnnn", "role": ...};
- a need whose proposal was dropped, or that names no proposal, is kept in `unmapped_needs` and reported, so it
  reaches the gap register instead of disappearing.

    python skills/industry-model-builder/scripts/map_needs.py --research workbench/<pack>/research/out \
        --taxonomy workbench/<pack>/research/taxonomy.json --proposals workbench/<pack>/research/proposals.json \
        --out workbench/<pack>/usecases/out
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys


def norm(s: str) -> str:
    s = re.sub(r"\(v2\)|\(new\)", "", str(s), flags=re.I)
    return " ".join(re.findall(r"[a-z0-9]+", s.lower()))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--research", required=True)
    ap.add_argument("--taxonomy", required=True)
    ap.add_argument("--proposals", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--aliases", default="", help="JSON {need name: taxonomy product name or DPnnn}: lanes guess other lanes' names")
    a = ap.parse_args()
    tax = json.load(open(a.taxonomy, encoding="utf-8"))["products"]
    by_prop = {}
    by_name = {}
    for t in tax:
        for pid in t.get("from", []):
            by_prop[pid] = t["ref"]
        by_name[norm(t["name"])] = t["ref"]
    if a.aliases:
        refs = {t["ref"] for t in tax}
        for need, target in json.load(open(a.aliases, encoding="utf-8")).items():
            ref = target if target in refs else by_name.get(norm(target))
            if not ref:
                raise SystemExit(f"alias {need!r} -> {target!r}: no such product in the taxonomy")
            by_name[norm(need)] = ref
    props = json.load(open(a.proposals, encoding="utf-8"))["proposals"]
    lane_names = collections.defaultdict(dict)  # lane -> normalised proposal name -> proposal id
    all_names = collections.defaultdict(set)
    for p in props:
        lane_names[p["lane"]][norm(p.get("name", ""))] = p["id"]
        all_names[norm(p.get("name", ""))].add(p["id"])
    os.makedirs(a.out, exist_ok=True)
    stats = collections.Counter()
    unmapped = []
    for f in sorted(glob.glob(os.path.join(a.research, "*.json"))):
        lane = os.path.basename(f)[:-5]
        d = json.load(open(f, encoding="utf-8"))
        for u in d.get("use_cases", []):
            have = {x.get("ref") for x in u.get("data_products", [])}
            left = []
            for n in u.get("needs", []) or []:
                k = norm(n)
                pid = lane_names[lane].get(k) or next(iter(sorted(all_names.get(k, ()))), None)
                ref = by_prop.get(pid) if pid else None
                ref = ref or by_name.get(k)
                if ref:
                    stats["mapped"] += 1
                    if ref not in have:
                        u.setdefault("data_products", []).append({"ref": ref, "role": f"{n} (v2 product)"})
                        have.add(ref)
                else:
                    stats["unmapped"] += 1
                    left.append(n)
                    unmapped.append({"lane": lane, "use_case": u.get("slug"), "need": n,
                                     "why": "proposal dropped in the taxonomy" if pid else "names no proposal"})
            u["unmapped_needs"] = left
        with open(os.path.join(a.out, os.path.basename(f)), "w", encoding="utf-8") as fh:
            json.dump(d, fh, indent=1, ensure_ascii=False)
        stats["lanes"] += 1
    with open(os.path.join(a.out, "..", "unmapped_needs.json"), "w", encoding="utf-8") as fh:
        json.dump(unmapped, fh, indent=1, ensure_ascii=False)
    print(f"lanes {stats['lanes']} | needs mapped to products {stats['mapped']} | unmapped {stats['unmapped']} (-> unmapped_needs.json)")
    for x in unmapped:
        print(f"  {x['lane']}:{x['use_case']}: {x['need']} ({x['why']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

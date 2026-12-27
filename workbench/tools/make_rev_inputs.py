#!/usr/bin/env python3
"""Build the review-chunk input files rev-in/R###.json (consecutive products, so each agent keeps domain context).

Usage: make_rev_inputs.py [--n 3] [--skip DP247,DP361]
Products that already have a passing per-product output in rev-out/ are skipped when --skip-done is given.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--skip", default="DP247,DP361")
    ap.add_argument("--only-section", default="")
    a = ap.parse_args()
    taxo = L.load_taxonomy()
    specs = L.load_specs(os.path.join(L.SCRATCH, "spec-out"))
    skip = set(filter(None, a.skip.split(",")))
    secs = set(filter(None, a.only_section.split(",")))
    items = []
    for t in taxo:
        if t["id"] in skip:
            continue
        if secs and str(t["section_no"]) not in secs:
            continue
        items.append({
            "taxonomy": {
                "id": t["id"], "name": t["name"], "tier": t["tier"], "layer": t["layer"],
                "section": f"{t['section_no']}: {t['section']}", "description": t["description"],
                "lineage": t["lineage"], "upstream_products": t["up_dp"], "downstream_consumers": t["down_tokens"],
            },
            "spec": specs[t["id"]],
        })
    out_dir = os.path.join(L.SCRATCH, "rev-in")
    os.makedirs(out_dir, exist_ok=True)
    chunks = []
    cur, cur_sec = [], None
    for it in items:  # never mix taxonomy sections inside one chunk
        sec = it["taxonomy"]["section"]
        if cur and (len(cur) == a.n or sec != cur_sec):
            chunks.append(cur)
            cur = []
        cur.append(it)
        cur_sec = sec
    if cur:
        chunks.append(cur)
    index = {}
    for i, ch in enumerate(chunks, 1):
        name = f"R{i:03d}"
        json.dump(ch, open(os.path.join(out_dir, name + ".json"), "w"), indent=0)
        index[name] = [c["taxonomy"]["id"] for c in ch]
    json.dump(index, open(os.path.join(L.SCRATCH, "rev-chunks.json"), "w"), indent=0)
    print(f"{len(items)} products -> {len(chunks)} chunks of <= {a.n}")


if __name__ == "__main__":
    main()

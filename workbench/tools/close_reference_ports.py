#!/usr/bin/env python3
"""Make every declared foreign key traceable through the ports: if a column references another product, consume its port.

Usage: close_reference_ports.py --root gen [--report gen/port_closure.json] [--dry-run]

A column label `references: <contract>.<column>` is a join to another data product, but lineage can only be traced
through `consumes[]`. This adds the missing port for each such reference, tagged `reference-join` so it stays
distinguishable from a derivation edge, and records the ones it cannot add:
  - upward references (the referenced product sits in a higher layer), which are a modelling issue for the owner;
  - references that would close a cycle in the lineage graph.
"""
import argparse
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402
import generate as G  # noqa: E402
import yaml  # noqa: E402

RANK = {"bronze": 0, "silver": 1, "gold": 2}


def reaches(adj, start, target, limit=100000):
    """True if target is reachable from start (so adding target -> start would close a cycle)."""
    seen, stack, n = {start}, [start], 0
    while stack and n < limit:
        n += 1
        for m in adj.get(stack.pop(), ()):
            if m == target:
                return True
            if m not in seen:
                seen.add(m)
                stack.append(m)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--report", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    paths = sorted(glob.glob(os.path.join(a.root, "financial-services", "*", "*.fluid.yaml")))
    docs, name_of, port_of, layer_of, dp_of = {}, {}, {}, {}, {}
    for f in paths:
        d = yaml.safe_load(open(f, encoding="utf-8"))
        docs[d["id"]] = [f, d]
        ex = d["exposes"][0]
        port_of[d["id"]] = ex["exposeId"]
        layer_of[d["id"]] = str(d["metadata"]["layer"]).lower()
        name_of[d["id"]] = d["name"] if "name" in d else d["labels"].get("taxonomy-id", d["id"]).upper()
        dp_of[d["id"]] = d["labels"]["taxonomy-id"].upper()
    adj = collections.defaultdict(set)  # upstream -> downstream
    for cid, (_f, d) in docs.items():
        for e in d.get("consumes") or []:
            if e.get("productId") in docs:
                adj[e["productId"]].add(cid)
    added, upward, cyclic, nonkey = 0, [], [], 0
    touched = set()
    for cid in sorted(docs):
        f, d = docs[cid]
        ex = d["exposes"][0]
        cons = {e.get("productId"): e for e in d.get("consumes") or []}
        lin = d.setdefault("lineage", {})
        ups = {e.get("productId"): e for e in lin.get("upstream") or []}
        for c in ex["contract"]["schema"]:
            ref = (c.get("labels") or {}).get("references")
            if not ref:
                continue
            tid, _, col = ref.rpartition(".")
            if tid not in docs or tid == cid or tid in cons:
                continue
            if RANK[layer_of[tid]] > RANK[layer_of[cid]]:
                upward.append({"product": dp_of[cid], "column": c["name"], "references": dp_of[tid],
                               "from_layer": layer_of[cid], "to_layer": layer_of[tid]})
                continue
            if reaches(adj, cid, tid):
                cyclic.append({"product": dp_of[cid], "column": c["name"], "references": dp_of[tid]})
                continue
            entry = {"productId": tid, "exposeId": port_of[tid], "versionConstraint": "^1.0.0",
                     "purpose": f"Column {c['name']} is a foreign key into {dp_of[tid]}, so this product reads that port to resolve and validate it.",
                     "tags": ["reference-join"]}
            d.setdefault("consumes", []).append(entry)
            cons[tid] = entry
            if tid not in ups:
                lin.setdefault("upstream", []).append({"productId": tid, "exposeId": port_of[tid],
                                                       "relationship": "lookup_enrichment", "tags": ["reference-join"],
                                                       "labels": {"relationship-detail": "foreign key"}})
            adj[tid].add(cid)
            added += 1
            touched.add(cid)
    for cid, (f, d) in docs.items():
        if cid in touched and not a.dry_run:
            text = open(f, encoding="utf-8").read()
            head = "".join(l for l in text.splitlines(keepends=True)[:8] if l.startswith("#"))
            open(f, "w", encoding="utf-8").write(head + G.dump(d))
    print(f"reference ports: +{added} consumes entries across {len(touched)} contracts; "
          f"{len(upward)} upward references and {len(cyclic)} cycle-forming references left undeclared"
          + (" (dry run, nothing written)" if a.dry_run else ""))
    if a.report:
        json.dump({"added": added, "contracts_touched": len(touched), "upward_references": upward,
                   "cycle_forming_references": cyclic}, open(a.report, "w"), indent=1)


if __name__ == "__main__":
    main()

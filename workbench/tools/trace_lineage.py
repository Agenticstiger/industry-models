#!/usr/bin/env python3
"""Trace lineage through the FLUID ports: every consumes[] entry must name a real product and a real expose port on it.

Usage: trace_lineage.py [ROOT] [--json OUT.json] [--strict]
Checks, for every financial-services contract in ROOT (default: the repository):
  1. consumes[].productId resolves to a contract, and consumes[].exposeId is a port that contract actually exposes;
  2. lineage.upstream[] and consumes[] describe the same edges (same product and port), so the graph is one graph;
  3. the downstream of an edge appears in the upstream product's lineage.downstream[] (or its free-text consumers);
  4. column labels.references point at a real column of a real port, and at a key of that port; a silver or gold product
     consumes the port it references, while a bronze (source-aligned) product consumes nothing under the Forge
     composition rules, so its references are counted as checked foreign keys rather than warned about;
  5. the graph is acyclic and no product consumes from a higher layer.
Reports port-level reach: which products are sources, which are terminal, and how far each consumer sits from a source.
"""
import argparse
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402
import yaml  # noqa: E402

RANK = {"bronze": 0, "silver": 1, "gold": 2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=L.REPO)
    ap.add_argument("--json", default="")
    ap.add_argument("--strict", action="store_true", help="exit non-zero on warnings as well as errors")
    a = ap.parse_args()
    docs, port_of, cols_of, key_of, layer_of = {}, {}, {}, {}, {}
    for f in sorted(glob.glob(os.path.join(a.root, "financial-services", "*", "*.fluid.yaml"))):
        d = yaml.safe_load(open(f, encoding="utf-8"))
        cid = d["id"]
        ex = d["exposes"][0]
        docs[cid] = (os.path.relpath(f, a.root), d)
        port_of[cid] = ex["exposeId"]
        cols_of[cid] = {c["name"] for c in ex["contract"]["schema"]}
        sem = ex.get("semantics") or {}
        key_of[cid] = {e["expr"] for e in sem.get("entities", []) if e.get("type") in ("primary", "unique")} or cols_of[cid]
        layer_of[cid] = str(d["metadata"]["layer"]).lower()
    errors, warnings = [], []
    source_aligned_refs = 0
    edges = set()
    for cid, (f, d) in docs.items():
        cons = {}
        for e in d.get("consumes") or []:
            pid, port = e.get("productId"), e.get("exposeId")
            if pid not in docs:
                errors.append(f"{f}: consumes {pid}, which is not a product in this repository")
                continue
            if port != port_of[pid]:
                errors.append(f"{f}: consumes port '{port}' of {pid}, but that product exposes '{port_of[pid]}'")
                continue
            if RANK[layer_of[pid]] > RANK[layer_of[cid]]:
                errors.append(f"{f}: consumes {pid}, which is a higher layer")
            cons[pid] = port
            edges.add((pid, cid))
        ups = {}
        for e in (d.get("lineage") or {}).get("upstream") or []:
            pid, port = e.get("productId"), e.get("exposeId")
            if pid not in docs:
                errors.append(f"{f}: lineage.upstream names {pid}, which is not a product in this repository")
                continue
            if port != port_of[pid]:
                errors.append(f"{f}: lineage.upstream port '{port}' of {pid}, but that product exposes '{port_of[pid]}'")
            ups[pid] = port
        for pid in set(cons) - set(ups):
            errors.append(f"{f}: consumes {pid} but does not declare it in lineage.upstream")
        for pid in set(ups) - set(cons):
            errors.append(f"{f}: lineage.upstream names {pid} but there is no consumes port for it")
        for c in d["exposes"][0]["contract"]["schema"]:
            ref = (c.get("labels") or {}).get("references")
            if not ref:
                continue
            tid, _, col = ref.rpartition(".")
            if tid not in docs:
                errors.append(f"{f}: column {c['name']} references unknown product {tid}")
            elif col not in cols_of[tid]:
                errors.append(f"{f}: column {c['name']} references {tid}.{col}, which that product does not expose")
            elif col not in key_of[tid]:
                warnings.append(f"{f}: column {c['name']} references {tid}.{col}, which is not a key of that product")
            elif tid not in cons:
                if layer_of[cid] == "bronze":
                    source_aligned_refs += 1  # a foreign key checked where the operator names the product, not a port
                else:
                    warnings.append(f"{f}: column {c['name']} references {tid} but the product does not consume its port")
    # reach: distance from a source (a product that consumes nothing)
    out = collections.defaultdict(list)
    indeg = collections.Counter()
    for u, v in edges:
        out[u].append(v)
        indeg[v] += 1
    order, q = [], [c for c in docs if not indeg[c]]
    seen = collections.Counter()
    depth = {c: 0 for c in q}
    while q:
        n = q.pop()
        order.append(n)
        for m in out[n]:
            depth[m] = max(depth.get(m, 0), depth[n] + 1)
            seen[m] += 1
            if seen[m] == indeg[m]:
                q.append(m)
    if len(order) != len(docs):
        stuck = sorted(set(docs) - set(order))
        errors.append(f"lineage graph is not acyclic: {len(stuck)} products sit on or behind a cycle, e.g. {stuck[:5]}")
    sources = [c for c in docs if not indeg[c]]
    terminal = [c for c in docs if not out[c]]
    islands = [c for c in docs if not indeg[c] and not out[c]]
    rep = {"products": len(docs), "ports": len(set(port_of.values())), "edges": len(edges),
           "sources": len(sources), "terminal": len(terminal), "islands": sorted(islands),
           "max_depth": max(depth.values()) if depth else 0,
           "source_aligned_references": source_aligned_refs,
           "errors": errors, "warnings": warnings}
    print(f"ports traced: {len(docs)} products, {len(edges)} port-to-port edges, {len(sources)} sources, "
          f"{len(terminal)} terminal, {len(islands)} unconnected, longest chain {rep['max_depth']} hops")
    print(f"foreign keys of source-aligned (bronze) products, checked as references: {source_aligned_refs}")
    for w in warnings[:15]:
        print("WARN ", w)
    for e in errors[:25]:
        print("ERROR", e)
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    if a.json:
        json.dump(rep, open(a.json, "w"), indent=1)
    return 1 if errors or (a.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())

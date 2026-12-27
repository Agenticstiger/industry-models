#!/usr/bin/env python3
"""Carry the lineage graph of the published contracts into the regenerated ones.

Usage: carry_lineage.py --root gen [--ref origin/main] [--repo REPO] [--report gen/lineage_carry.json]

The published contracts on `ref` connect the catalogue with content-inferred edges. A regeneration would drop them,
so every edge they declare (consumes[], lineage.upstream[], lineage.downstream[]) is merged into the regenerated
contract: an edge the new contract already declares keeps its own wording and gains the published tags, and every
other edge is copied across unchanged.
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402
import generate as G  # noqa: E402
import yaml  # noqa: E402


def published(repo, ref, relpath):
    r = subprocess.run(["git", "-C", repo, "show", f"{ref}:{relpath}"], capture_output=True, text=True)
    return yaml.safe_load(r.stdout) if r.returncode == 0 else None


def key_of(e):
    return (e.get("productId"), e.get("exposeId"))


def merge_list(mine, theirs, keyfn):
    """Keep my entries (and their wording), append theirs; my entry inherits their tags."""
    out = list(mine or [])
    index = {keyfn(e): e for e in out}
    added = 0
    for e in theirs or []:
        k = keyfn(e)
        if k in index:
            have = index[k]
            tags = sorted(set(have.get("tags", [])) | set(e.get("tags", [])))
            if tags:
                have["tags"] = tags
        else:
            out.append(e)
            added += 1
    return out, added


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--ref", default="origin/main")
    ap.add_argument("--repo", default=L.REPO)
    ap.add_argument("--report", default="")
    ap.add_argument("--catalog", default="", help="also add the carried edges to this catalogue, so the docs count the merged graph")
    a = ap.parse_args()
    tax = L.load_taxonomy()
    cat = json.load(open(a.catalog)) if a.catalog else []
    cat_by_id = {p["id"]: p for p in cat}
    dp_of_contract = {p["contract_id"]: p["id"] for p in cat}
    stats = {"contracts": 0, "consumes_added": 0, "upstream_added": 0, "downstream_added": 0, "not_published": []}
    for t in tax:
        path = os.path.join(a.root, t["relpath"])
        if not os.path.exists(path):
            continue
        pub = published(a.repo, a.ref, t["relpath"])
        if not pub:
            stats["not_published"].append(t["id"])
            continue
        text = open(path, encoding="utf-8").read()
        head = "".join(l for l in text.splitlines(keepends=True)[:8] if l.startswith("#"))
        doc = yaml.safe_load(text)
        stats["contracts"] += 1

        cons, n = merge_list(doc.get("consumes"), pub.get("consumes"), key_of)
        stats["consumes_added"] += n
        if cons:
            doc["consumes"] = cons
        lin, plin = doc.setdefault("lineage", {}), pub.get("lineage") or {}
        up, n = merge_list(lin.get("upstream"), plin.get("upstream"), key_of)
        stats["upstream_added"] += n
        if up:
            lin["upstream"] = up
        if cat:  # the catalogue drives the documentation, so it must show the same edges the contract carries
            entry = cat_by_id.get(t["id"])
            have = {u["id"] for u in entry["upstream"]}
            for e in up:
                dp = dp_of_contract.get(e.get("productId"))
                if dp and dp not in have:
                    entry["upstream"].append({"id": dp, "basis": "content-inferred"})
                    have.add(dp)
        down, n = merge_list(lin.get("downstream"), plin.get("downstream"), lambda e: e.get("consumer"))
        stats["downstream_added"] += n
        if down:
            lin["downstream"] = down
        open(path, "w", encoding="utf-8").write(head + G.dump(doc))
    print(f"lineage carried into {stats['contracts']} contracts: +{stats['consumes_added']} consumes, "
          f"+{stats['upstream_added']} upstream, +{stats['downstream_added']} downstream edges"
          + (f"; {len(stats['not_published'])} not on {a.ref}" if stats["not_published"] else ""))
    if cat:
        json.dump(cat, open(a.catalog, "w"), indent=1)
    if a.report:
        json.dump(stats, open(a.report, "w"), indent=1)


if __name__ == "__main__":
    main()

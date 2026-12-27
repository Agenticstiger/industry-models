#!/usr/bin/env python3
"""Build compact audit packs for the late-stage review (one JSON file per half-section), from the merged enrichment + catalog.

Usage: build_audit_pack.py --enrich ENRICH_DIR --catalog catalog.json --out-dir audit [--per-pack 38]
Writes audit/pack_<section>_<part>.json and audit/index.json.
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--enrich", required=True)
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--per-pack", type=int, default=38)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    taxo = L.by_id(L.load_taxonomy())
    cat = {p["id"]: p for p in json.load(open(a.catalog))}
    E = {}
    for f in glob.glob(os.path.join(a.enrich, "*.json")):
        for o in json.load(open(f)):
            E[o["id"]] = o
    packs = {}
    for pid in sorted(E):
        e, s, t, c = E[pid], E[pid]["spec"], taxo[pid], cat.get(pid, {})
        edges = {u["id"]: u["basis"] for u in c.get("upstream", [])}
        cols = []
        for r in s["cols"]:
            d = {"n": r[0], "t": r[1], "req": bool(r[2]), "role": r[3], "sens": r[4], "def": e["cols"][r[0]]["def"], "ex": e["cols"][r[0]]["ex"]}
            if len(r) > 6:
                d["rule"] = r[6]
            cols.append(d)
        item = {
            "id": pid, "name": t["name"], "layer": t["layer"], "tier": t["tier"], "section": t["section_no"],
            "taxonomy": {"description": t["description"], "lineage": t["lineage"]},
            "summary": e["summary"], "grain": e["grain"], "standards": e["standards"], "consumers": e["consumers"],
            "pk": s["pk"], "unique": s.get("unique", []), "time": s["time"], "class": s["class"], "ai_tier": s["ai"], "jurisdiction": s["juris"],
            "regs": s.get("regs", []), "retention": s["retention"], "latency": s["latency"], "kind": s["kind"], "cols": cols,
            "nonadd": e["nonadd"], "metrics": s.get("metrics", []),
            "upstream": [{"id": u["id"], "name": taxo[u["id"]]["name"], "why": u["why"], "basis": edges.get(u["id"], "proposed")} for u in e["upstream"]],
            "refs": {k: {"id": v, "name": taxo[v]["name"]} for k, v in e["refs"].items()},
            "dq_extra": e["dq_extra"], "ai_instructions": e["ai"]["instructions"], "example_questions": e["ai"]["questions"],
            "open_questions": e["open_questions"], "review_changes": e["changes"],
        }
        packs.setdefault(t["section_no"], []).append(item)
    index = {}
    for sn, items in sorted(packs.items()):
        k = max(1, -(-len(items) // a.per_pack))
        size = -(-len(items) // k)
        for i in range(k):
            chunk = items[i * size:(i + 1) * size]
            name = f"pack_{sn}_{i + 1}.json"
            json.dump(chunk, open(os.path.join(a.out_dir, name), "w"), separators=(",", ":"))
            index[name] = [x["id"] for x in chunk]
    json.dump(index, open(os.path.join(a.out_dir, "index.json"), "w"), indent=0)
    for name, ids in index.items():
        print(name, len(ids), f"{os.path.getsize(os.path.join(a.out_dir, name)) // 1024} KB")


if __name__ == "__main__":
    main()

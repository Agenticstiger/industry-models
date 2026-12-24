#!/usr/bin/env python3
"""Print ranked use cases with each named product's declared semantic metrics, for authoring repo YAML.

Usage: show_batch.py --workdir workbench/<pack>/usecases --repo . --pack <pack> [--start 0 --end 10] [--all]
                     [--slug <slug>] [--products <definitions folder>]...

By default only use cases not already in the repository are shown (the ones you will author). For each product it lists
the metric names `tools/check_packs.py` will accept in `metrics[].from.metric`. A product with no metrics needs one added
(contract_updates.json + apply_contract_updates.py) if the use case depends on it. In a horizontal it also prints the
research lane's industry nuance lines (1.7.0), the source for the use case's "Industry nuance:" sentence.
"""
import argparse
import json
import os
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--workdir", required=True)
ap.add_argument("--repo", required=True)
ap.add_argument("--pack", required=True)
ap.add_argument("--start", type=int, default=0)
ap.add_argument("--end", type=int, default=10)
ap.add_argument("--all", action="store_true", help="include use cases already in the repository")
ap.add_argument("--slug", action="append", default=[], help="show only these use cases (repeatable)")
ap.add_argument("--products", action="append", default=[],
                help="product definition folders (DPnnn.json): their metrics win over generated contracts (later folders win)")
A = ap.parse_args()
sys.path.insert(0, os.path.join(os.path.abspath(A.repo), "tools"))
import packlib  # noqa: E402

pack = Path(A.repo).resolve() / A.pack
lib = json.load(open(os.path.join(A.workdir, "merged", "library.json")))
rows = [u for u in lib["use_cases"] if A.all or not u["existing"]]
spec = {}
for d in A.products:
    for f in sorted(Path(d).glob("DP[0-9][0-9][0-9].json")):
        try:
            spec[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass


def metrics_of(ref):
    if ref in spec:
        return sorted(m.get("name", "") for m in spec[ref].get("metrics") or [])
    return sorted(packlib.product_metrics(pack, ref)) if pack.exists() else []


if A.slug:
    rows = [u for u in rows if u["slug"] in A.slug]
    A.start, A.end = 0, len(rows)
print(f"{len(rows)} use cases to author; showing {A.start} to {min(A.end, len(rows))}")
for u in rows[A.start:A.end]:
    print(f"## {u['slug']} | {u['segment']} / {u['domain']} | tier {u['tier']} ({u['evidence']}) | sponsor: {(u['sponsor'] or '')[:60]}")
    print(f"   name: {u['name']}")
    print(f"   value: {u['value'][:260]}")
    print("   drivers: " + " || ".join(d["what"][:70] for d in u["drivers"][:4]))
    nuance = u.get("industry_nuance")
    if isinstance(nuance, str):  # a library.json built before 1.7.0 holds no nuance; a string is one line
        nuance = [nuance] if nuance.strip() else []
    for line in nuance or []:
        print(f"   nuance: {line[:240]}")
    if u.get("segment") == "cross-industry" and "industry_nuance" in u and not nuance:
        print("   nuance: NONE in the research - write the Industry nuance sentence from the lanes' rules and say so")
    for p in u["dps"]:
        ms = metrics_of(p["id"])
        print(f"   {p['id']} {p['name'][:44]} [{p['role'][:50]}] metrics: {', '.join(ms)[:400] or 'NONE - add one if needed'}")

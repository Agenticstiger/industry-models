#!/usr/bin/env python3
"""List every research lane's product proposals, grouped by domain and layer, for the taxonomy consolidation (Phase 3).

    python skills/industry-model-builder/scripts/list_proposals.py --research workbench/<pack>/research/out \
        --industry workbench/<pack>/industry.yaml [--json workbench/<pack>/research/proposals.json]

It validates each lane file (JSON, required keys, domain codes, layers, pk) and prints one line per proposal:
`domain layer | name | pk | grain | priority | lane | upstream`. Proposals whose names are near-duplicates across lanes
are grouped and marked `~` so the consolidation sees every candidate merge. It also counts the use cases' `needs`
per proposed product name, the strongest signal of which proposals use cases depend on.
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys

import yaml

STOP = {"and", "the", "of", "for", "per", "data", "product", "record", "records", "register", "master", "view", "a", "to"}


def toks(s: str) -> set:
    return {w.rstrip("s") for w in re.findall(r"[a-z0-9]+", str(s).lower()) if w not in STOP and len(w) > 2}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--research", required=True, help="the folder of lane JSON files")
    ap.add_argument("--industry", required=True)
    ap.add_argument("--json", default="")
    ap.add_argument("--sim", type=float, default=0.5, help="name similarity (Jaccard) that marks a candidate merge")
    a = ap.parse_args()
    ind = yaml.safe_load(open(a.industry, encoding="utf-8"))
    doms = {d["id"]: d for d in ind.get("domains", [])}
    props, needs, problems = [], collections.Counter(), []
    for f in sorted(glob.glob(os.path.join(a.research, "*.json"))):
        lane = os.path.basename(f)[:-5]
        try:
            d = json.load(open(f, encoding="utf-8"))
        except json.JSONDecodeError as e:
            problems.append(f"{lane}: invalid JSON ({e})")
            continue
        for k in ("verdict", "dossier", "capabilities", "products", "use_cases"):
            if not d.get(k):
                problems.append(f"{lane}: missing or empty '{k}'")
        for i, p in enumerate(d.get("products", [])):
            p = dict(p)
            p["lane"] = lane
            p["_n"] = f"{lane}#{i + 1}"
            if p.get("domain") not in doms:
                problems.append(f"{lane}: product '{p.get('name')}' has unknown domain '{p.get('domain')}'")
            if p.get("layer") not in ("bronze", "silver", "gold"):
                problems.append(f"{lane}: product '{p.get('name')}' has layer '{p.get('layer')}'")
            if not p.get("pk"):
                problems.append(f"{lane}: product '{p.get('name')}' has no pk")
            props.append(p)
        for u in d.get("use_cases", []):
            for n in u.get("needs", []) or []:
                needs[str(n).strip().lower()] += 1
    # group near-duplicate names across lanes
    groups, seen = [], set()
    for i, p in enumerate(props):
        if i in seen:
            continue
        g = [i]
        for j in range(i + 1, len(props)):
            if j in seen:
                continue
            a_, b_ = toks(p.get("name", "")), toks(props[j].get("name", ""))
            if a_ and b_ and len(a_ & b_) / len(a_ | b_) >= a.sim:
                g.append(j)
                seen.add(j)
        seen.add(i)
        groups.append(g)
    order = {d: n for n, d in enumerate(doms)}
    groups.sort(key=lambda g: (order.get(props[g[0]].get("domain"), 99), {"bronze": 0, "silver": 1, "gold": 2}.get(props[g[0]].get("layer"), 3), props[g[0]].get("name", "")))
    cur = None
    for g in groups:
        p0 = props[g[0]]
        if p0.get("domain") != cur:
            cur = p0.get("domain")
            print(f"\n## {cur}: {doms.get(cur, {}).get('title', '?')}")
        for k, i in enumerate(g):
            p = props[i]
            mark = "~" if k else " "
            nd = needs.get(str(p.get("name", "")).strip().lower(), 0)
            print(f"{mark} {p['_n']} {p.get('layer', '?')[:1].upper()} | {p.get('name')} | pk {','.join(p.get('pk') or [])} | {p.get('priority', '?')} | {p['lane']}"
                  f"{' | needed by ' + str(nd) if nd else ''} | {str(p.get('grain', ''))[:90]} | up: {', '.join(map(str, p.get('upstream') or []))[:90]}")
    by_dom = collections.Counter(p.get("domain") for p in props)
    by_pri = collections.Counter(p.get("priority") for p in props)
    print(f"\nproposals {len(props)} in {len(groups)} name groups | by domain {dict(by_dom)} | by priority {dict(by_pri)}")
    for m in problems:
        print("problem:", m)
    if a.json:
        json.dump({"proposals": [{"id": p["_n"], **{k: v for k, v in p.items() if k != "_n"}} for p in props],
                   "groups": [[props[i]["_n"] for i in g] for g in groups],
                   "needs": dict(needs), "problems": problems}, open(a.json, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

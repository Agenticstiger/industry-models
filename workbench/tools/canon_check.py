#!/usr/bin/env python3
"""Cross-catalogue consistency of shared columns: the same column name should carry the same type, rule and (near-)same sensitivity everywhere.

Usage: canon_check.py ENRICH_DIR [--min 3] [--top 40]
Reports names used by >= --min products with more than one (type, rule) combination or conflicting sensitivity.
"""
import argparse
import collections
import glob
import json
import os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("enrich")
    ap.add_argument("--min", type=int, default=3)
    ap.add_argument("--top", type=int, default=40)
    a = ap.parse_args()
    use = collections.defaultdict(list)
    for f in glob.glob(os.path.join(a.enrich, "*.json")):
        for o in json.load(open(f)):
            for r in o["spec"]["cols"]:
                rule = r[6] if len(r) > 6 else ""
                use[r[0]].append((o["id"], r[1], rule, r[4], r[3]))
    rows = []
    for name, lst in use.items():
        if len(lst) < a.min:
            continue
        tr = collections.Counter((t, rule) for _, t, rule, _, _ in lst)
        se = collections.Counter(s for _, _, _, s, _ in lst)
        if len(tr) > 1 or len(se) > 1:
            rows.append((len(lst), name, tr, se))
    rows.sort(key=lambda x: -x[0])
    print(f"{len(use)} distinct column names; {sum(1 for l in use.values() if len(l) >= a.min)} used by >= {a.min} products; {len(rows)} with divergent type/rule/sensitivity")
    for n, name, tr, se in rows[: a.top]:
        print(f"\n{name}  ({n} products)")
        for (t, rule), c in tr.most_common(4):
            print(f"   {c:3d} x {t} {rule}")
        if len(se) > 1:
            print("   sensitivity:", dict(se.most_common(4)))


if __name__ == "__main__":
    main()

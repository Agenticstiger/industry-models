#!/usr/bin/env python3
"""Quantify what the expert review changed: structured v1 -> v2 spec diffs per product, aggregated per category and section.

Usage: review_stats.py --v1 SPEC_DIR --enrich ENRICH_DIR --out review_stats.json
Categories (each counted once per product where it applies) are derived from the specs themselves, not from the reviewers' prose.
"""
import argparse
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

CATS = [
    ("agg_fixed", "Aggregation semantics corrected (averaged or summed ratios, rates and snapshots made safe)"),
    ("nonadd_declared", "Stock/snapshot measures declared non-additive over time"),
    ("fk_repaired", "Foreign keys repaired (pointed at nothing, now at a real owning product)"),
    ("cols_added", "Missing attributes added"),
    ("cols_removed", "Filler, duplicate or mis-scoped columns removed"),
    ("pk_changed", "Primary key corrected"),
    ("class_changed", "Classification or AI tier corrected"),
    ("sens_changed", "Column sensitivity corrected"),
    ("regs_changed", "Regulation tags corrected"),
    ("retention_changed", "Retention period corrected"),
    ("type_changed", "Data types or code lists corrected"),
    ("metrics_added", "KPI metrics defined"),
    ("lineage_added", "Upstream lineage links added"),
]


def agg(role):
    return role.split(":", 1)[1] if role.startswith("measure:") else None


def diff(old, new, E):
    c = {}
    oc = {r[0]: r for r in old["cols"]}
    nc = {r[0]: r for r in new["cols"]}
    added, removed = sorted(set(nc) - set(oc)), sorted(set(oc) - set(nc))
    if added:
        c["cols_added"] = len(added)
    if removed:
        c["cols_removed"] = len(removed)
    if old["pk"] != new["pk"]:
        c["pk_changed"] = 1
    if (old["class"], old["ai"]) != (new["class"], new["ai"]):
        c["class_changed"] = 1
    if sorted(old.get("regs", [])) != sorted(new.get("regs", [])):
        c["regs_changed"] = 1
    if old["retention"] != new["retention"]:
        c["retention_changed"] = 1
    common = set(oc) & set(nc)
    if any(oc[k][4] != nc[k][4] for k in common):
        c["sens_changed"] = 1
    tc = sum(1 for k in common if oc[k][1] != nc[k][1] or (oc[k][6:] != nc[k][6:]))
    if tc:
        c["type_changed"] = 1
    fixed = 0
    for k in common:
        oa, na = agg(oc[k][3]), agg(nc[k][3])
        if oa != na and (oa or na):
            fixed += 1
    fixed += sum(1 for k in removed if agg(oc[k][3]))
    if fixed:
        c["agg_fixed"] = 1
    if E.get("nonadd"):
        c["nonadd_declared"] = len(E["nonadd"])
    old_fk = {k for k, r in oc.items() if r[3] == "fk"}
    new_fk = {k for k, r in nc.items() if r[3] == "fk"}
    changed_fk = {k for k in old_fk if k not in nc or nc[k][3] != "fk"} | (new_fk - old_fk)
    if changed_fk:
        c["fk_repaired"] = len(changed_fk)
    if new.get("metrics") and not old.get("metrics"):
        c["metrics_added"] = len(new["metrics"])
    if E.get("upstream"):
        c["lineage_added"] = len(E["upstream"])
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1", required=True)
    ap.add_argument("--enrich", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    v1 = L.load_specs(a.v1)
    taxo = L.by_id(L.load_taxonomy())
    per, by_sec, tot = {}, collections.defaultdict(collections.Counter), collections.Counter()
    n = 0
    for f in sorted(glob.glob(os.path.join(a.enrich, "*.json"))):
        for E in json.load(open(f)):
            pid = E["id"]
            if pid not in v1:  # authored by the taxonomy review, so there is no first-generation spec to diff against
                per[pid] = {"verdict": "authored", "changes": E["changes"], "diff": {}, "open_questions": E["open_questions"],
                            "cols_before": 0, "cols_after": len(E["spec"]["cols"])}
                n += 1
                tot["products"] += 1
                tot["authored"] += 1
                tot["columns_after"] += len(E["spec"]["cols"])
                tot["open_questions_total"] += len(E["open_questions"])
                by_sec[taxo[pid]["section_no"]]["authored"] += 1
                continue
            d = diff(v1[pid], E["spec"], E)
            per[pid] = {"verdict": E["verdict"], "changes": E["changes"], "diff": d, "open_questions": E["open_questions"],
                        "cols_before": len(v1[pid]["cols"]), "cols_after": len(E["spec"]["cols"])}
            n += 1
            for k in d:
                tot[k] += 1
                by_sec[taxo[pid]["section_no"]][k] += 1
            tot["products"] += 1
            tot["revised"] += 1 if E["verdict"] == "revised" else 0
            tot["columns_before"] += len(v1[pid]["cols"])
            tot["columns_after"] += len(E["spec"]["cols"])
            tot["cols_added_total"] += d.get("cols_added", 0)
            tot["cols_removed_total"] += d.get("cols_removed", 0)
            tot["fk_repaired_total"] += d.get("fk_repaired", 0)
            tot["nonadd_total"] += d.get("nonadd_declared", 0)
            tot["metrics_total"] += d.get("metrics_added", 0)
            tot["open_questions_total"] += len(E["open_questions"])
    json.dump({"totals": dict(tot), "by_section": {str(k): dict(v) for k, v in by_sec.items()}, "cats": CATS, "per_product": per},
              open(a.out, "w"), indent=1)
    print(f"{n} products; revised {tot['revised']}; " + "; ".join(f"{k}={tot[k]}" for k, _ in CATS))
    print(f"columns {tot['columns_before']} -> {tot['columns_after']} (+{tot['cols_added_total']} / -{tot['cols_removed_total']}); "
          f"fk repaired {tot['fk_repaired_total']}; nonadd declared {tot['nonadd_total']}; open questions {tot['open_questions_total']}")


if __name__ == "__main__":
    main()

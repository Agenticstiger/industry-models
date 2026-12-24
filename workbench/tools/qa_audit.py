#!/usr/bin/env python3
"""Library-wide QA audit over generated contracts (beyond what `fluid validate` checks).

Usage: qa_audit.py ROOT [--json OUT.json]
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

REGION_MAP = {  # copied from fluid_build/policy/sovereignty.py (CLI 0.8.0) for cross-checking
    "us-east-1": "US", "us-east-2": "US", "us-west-1": "US", "us-west-2": "US", "eu-west-1": "EU",
    "eu-west-2": "EU", "eu-west-3": "EU", "eu-central-1": "EU", "eu-north-1": "EU", "ca-central-1": "CA",
    "us-central1": "US", "us-east1": "US", "us-west1": "US", "europe-west1": "EU", "europe-west2": "EU",
    "europe-west3": "EU", "europe-west4": "EU",
}
LAYER_RANK = {"bronze": 0, "silver": 1, "gold": 2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--json", default="")
    a = ap.parse_args()

    tax = L.load_taxonomy()
    by = L.by_id(tax)
    files = sorted(glob.glob(os.path.join(a.root, "financial-services", "*", "*.fluid.yaml")))
    issues = collections.defaultdict(list)
    docs = {}
    for f in files:
        m = re.search(r"/(bronze|silver|gold)/(dp\d{3})_", f)
        layer_dir, pid = m.group(1), m.group(2).upper()
        try:
            d = yaml.safe_load(open(f, encoding="utf-8"))
        except Exception as ex:  # noqa: BLE001
            issues["yaml_parse"].append((pid, str(ex)))
            continue
        docs[pid] = (f, layer_dir, d)

    # --- A. structural -------------------------------------------------------------------------
    for pid, t in by.items():
        if pid not in docs:
            issues["missing_contract"].append(pid)
            continue
        f, layer_dir, d = docs[pid]
        if layer_dir != t["layer"]:
            issues["wrong_folder"].append((pid, layer_dir, t["layer"]))
        if os.path.basename(f) != t["filename"]:
            issues["filename_mismatch"].append((pid, os.path.basename(f), t["filename"]))
        if d.get("fluidVersion") != "0.7.2":
            issues["fluid_version"].append((pid, d.get("fluidVersion")))
        if d.get("kind") != "DataProduct":
            issues["kind"].append(pid)
        if d.get("id") != t["contract_id"]:
            issues["id_mismatch"].append((pid, d.get("id"), t["contract_id"]))
        md = d.get("metadata", {})
        if md.get("layer") != layer_dir:
            issues["metadata_layer_vs_folder"].append((pid, md.get("layer"), layer_dir))
        for need in ("owner",):
            if need not in md:
                issues["metadata_missing"].append((pid, need))
        if not md.get("businessContext", {}).get("domain"):
            issues["metadata_domain_missing"].append(pid)
        ex = (d.get("exposes") or [{}])[0]
        for need in ("contract", "binding", "policy"):
            if need not in ex:
                issues["expose_missing"].append((pid, need))
        if "agentPolicy" not in ex.get("policy", {}):
            issues["agent_policy_missing"].append(pid)
        if "sovereignty" not in d:
            issues["sovereignty_missing"].append(pid)
        cols = ex.get("contract", {}).get("schema", [])
        if not cols:
            issues["no_columns"].append(pid)
        for c in cols:
            if "sensitivity" not in c:
                issues["column_without_sensitivity"].append((pid, c["name"]))

    ids = [d.get("id") for _, _, d in docs.values()]
    for i, c in collections.Counter(ids).items():
        if c > 1:
            issues["duplicate_contract_id"].append(i)
    ex_ids = [(d["exposes"][0]["exposeId"]) for _, _, d in docs.values()]
    for i, c in collections.Counter(ex_ids).items():
        if c > 1:
            issues["duplicate_expose_id"].append(i)

    # --- B. referential ------------------------------------------------------------------------
    id_to_pid = {d.get("id"): pid for pid, (_, _, d) in docs.items()}
    expose_of = {pid: d["exposes"][0]["exposeId"] for pid, (_, _, d) in docs.items()}
    edges = 0
    for pid, (f, layer_dir, d) in docs.items():
        for c in d.get("consumes", []):
            up = id_to_pid.get(c["productId"])
            if not up:
                issues["dangling_consumes"].append((pid, c["productId"]))
                continue
            edges += 1
            if expose_of[up] != c["exposeId"]:
                issues["consumes_expose_mismatch"].append((pid, c["exposeId"], expose_of[up]))
            if LAYER_RANK[docs[up][1]] > LAYER_RANK[layer_dir]:
                issues["layer_inversion"].append((pid, layer_dir, up, docs[up][1]))
        lin = d.get("lineage", {})
        ups = {u["productId"] for u in lin.get("upstream", [])}
        cons = {c["productId"] for c in d.get("consumes", [])}
        if ups != cons:
            issues["lineage_vs_consumes"].append(pid)
        for dn in lin.get("downstream", []):
            if "." in dn["consumer"] and dn["consumer"] not in id_to_pid:
                issues["dangling_downstream"].append((pid, dn["consumer"]))

    # --- C. governance -------------------------------------------------------------------------
    warn_uk = 0
    for pid, (f, layer_dir, d) in docs.items():
        sov = d.get("sovereignty", {})
        ex = d["exposes"][0]
        loc = ex["binding"]["location"]
        region = loc.get("region")
        if region:
            if sov.get("allowedRegions") and region not in sov["allowedRegions"]:
                issues["region_not_allowed"].append((pid, region))
            if region in sov.get("deniedRegions", []):
                issues["region_denied"].append((pid, region))
            rj = REGION_MAP.get(region, "Unknown")
            if sov.get("jurisdiction") not in (rj, "Global") and rj != "Global":
                if sov.get("jurisdiction") == "UK" and rj == "EU":
                    warn_uk += 1
                else:
                    issues["jurisdiction_region_mismatch"].append((pid, sov.get("jurisdiction"), region, rj))
        ap_ = ex["policy"]["agentPolicy"]
        if set(ap_.get("allowedUseCases", [])) & set(ap_.get("deniedUseCases", [])):
            issues["usecase_overlap"].append(pid)
        if not ap_.get("canReason", True) and "reasoning" in ap_.get("allowedUseCases", []):
            issues["reasoning_conflict"].append(pid)
        if not ap_.get("canStore", True) and ap_.get("retentionPolicy", {}).get("maxRetentionDays", 0) > 0:
            issues["store_retention_conflict"].append(pid)
        if not ap_.get("auditRequired"):
            issues["audit_not_required"].append(pid)
        if "training" not in ap_.get("deniedUseCases", []):
            issues["training_not_denied"].append(pid)
        cols = ex["contract"]["schema"]
        masked = {m["column"] for m in ex["policy"].get("privacy", {}).get("masking", [])}
        crs = ex["policy"]["authz"].get("columnRestrictions") or []
        restricted_cols = set(crs[0].get("columns", [])) if crs else set()
        for c in cols:
            if c["sensitivity"] == "pii" and c["name"] not in masked:
                issues["pii_without_masking"].append((pid, c["name"]))
            if c["sensitivity"] in ("pii", "restricted") and c["name"] not in restricted_cols:
                issues["sensitive_without_column_restriction"].append((pid, c["name"]))
        if any(c["sensitivity"] == "pii" for c in cols) and ap_.get("canReason") is True:
            issues["pii_but_can_reason"].append(pid)

    # --- D. cross-library column consistency -----------------------------------------------------
    colinfo = collections.defaultdict(lambda: {"types": collections.Counter(), "sens": collections.Counter(), "n": 0})
    for pid, (_, _, d) in docs.items():
        for c in d["exposes"][0]["contract"]["schema"]:
            if c["name"].startswith("_"):
                continue
            ci = colinfo[c["name"]]
            ci["types"][c["type"]] += 1
            ci["sens"][c["sensitivity"]] += 1
            ci["n"] += 1
    type_inconsistent = {n: dict(ci["types"]) for n, ci in colinfo.items() if ci["n"] >= 3 and len(ci["types"]) > 1}
    sens_inconsistent = {n: dict(ci["sens"]) for n, ci in colinfo.items() if ci["n"] >= 3 and len(ci["sens"]) > 1}

    # --- E. stats --------------------------------------------------------------------------------
    stats = collections.defaultdict(collections.Counter)
    total_cols = 0
    sens_cols = collections.Counter()
    for pid, (f, layer_dir, d) in docs.items():
        ex = d["exposes"][0]
        t = by[pid]
        stats["layer"][layer_dir] += 1
        stats["tier"][t["tier"]] += 1
        stats["section"][f"{t['section_no']} {t['section']}"] += 1
        stats["kind"][ex["kind"]] += 1
        stats["jurisdiction"][d["sovereignty"]["jurisdiction"]] += 1
        stats["ai_tier"][ex["policy"]["agentPolicy"]["labels"]["ai-access-tier"]] += 1
        stats["classification"][ex["policy"]["classification"]] += 1
        stats["platform"][f'{ex["binding"]["platform"]}/{ex["binding"]["format"]}'] += 1
        stats["refresh"][ex["labels"]["refresh-class"]] += 1
        stats["owner_team"][d["metadata"]["owner"]["team"]] += 1
        stats["crossborder"][str(d["sovereignty"]["crossBorderTransfer"])] += 1
        for c in ex["contract"]["schema"]:
            total_cols += 1
            sens_cols[c["sensitivity"]] += 1
    rep = {
        "files": len(files), "contracts_parsed": len(docs),
        "issues": {k: v for k, v in issues.items()},
        "issue_counts": {k: len(v) for k, v in issues.items()},
        "consumes_edges": edges, "uk_region_map_gap": warn_uk,
        "total_columns": total_cols, "column_sensitivity": dict(sens_cols),
        "type_inconsistent": type_inconsistent, "sens_inconsistent": sens_inconsistent,
        "stats": {k: dict(v) for k, v in stats.items()},
    }
    if a.json:
        json.dump(rep, open(a.json, "w"), indent=1, default=str)
    print(f"contracts parsed: {len(docs)} / files: {len(files)} / total columns: {total_cols} / consumes edges: {edges}")
    print(f"UK contracts flagged only by the CLI's missing UK region mapping: {warn_uk}")
    if issues:
        print("\nISSUES:")
        for k, v in issues.items():
            print(f"  {k}: {len(v)}  e.g. {v[:3]}")
    else:
        print("\nno structural/referential/governance issues")
    print("\nshared column names with >1 type:", len(type_inconsistent))
    for n, v in sorted(type_inconsistent.items(), key=lambda kv: -sum(kv[1].values()))[:25]:
        print(f"   {n}: {v}")
    print("shared column names with >1 sensitivity:", len(sens_inconsistent))
    for n, v in sorted(sens_inconsistent.items(), key=lambda kv: -sum(kv[1].values()))[:25]:
        print(f"   {n}: {v}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())

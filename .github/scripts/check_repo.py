#!/usr/bin/env python3
"""Governance policy gate: naming, layer/folder agreement and the governance blocks every contract must carry."""
import glob
import os
import re
import sys

import yaml

LAYERS = ("bronze", "silver", "gold")
RANK = {"bronze": 0, "silver": 1, "gold": 2}
TIERS = {"open", "controlled", "restricted", "none"}
# Each pack pins the FLUID schema version its contracts were generated against.
PACK_FLUID_VERSIONS = {"financial-services": "0.7.6", "tower-management": "0.7.6", "energy-utilities": "0.7.6", "cvm-marketing": "0.7.6", "contact-centre": "0.7.6", "cyber-resilience": "0.7.6", "health-care": "0.7.6", "hr-workforce": "0.7.6", "telecom": "0.7.6", "shipping-logistics": "0.7.6", "finance-procurement": "0.7.6"}
errors, ids, taxo = [], set(), set()
first_generation = []
docs = {}
files = sorted(f for pack in PACK_FLUID_VERSIONS for f in glob.glob(f"{pack}/*/*.fluid.yaml"))
if not files:
    sys.exit("no contracts found under the industry packs")

for f in files:
    pack = f.split("/")[0]
    layer = f.split("/")[1]
    base = os.path.basename(f)
    m = re.match(r"^(dp\d{3})_[a-z0-9_]+\.fluid\.yaml$", base)
    if layer not in LAYERS:
        errors.append(f"{f}: folder must be one of {LAYERS}")
    if not m:
        errors.append(f"{f}: file name must be dpNNN_<slug>.fluid.yaml")
        continue
    d = yaml.safe_load(open(f, encoding="utf-8"))
    who = f"{f}"
    if d.get("fluidVersion") != PACK_FLUID_VERSIONS[pack] or d.get("kind") != "DataProduct":
        errors.append(f"{who}: fluidVersion must be {PACK_FLUID_VERSIONS[pack]} and kind DataProduct")
    if str(d["metadata"].get("layer", "")).lower() != layer or not d["id"].startswith(layer + "."):  # metadata.layer is the capitalised schema enum
        errors.append(f"{who}: metadata.layer / id prefix must equal the folder ({layer})")
    if d["id"] in ids:
        errors.append(f"{who}: duplicate contract id {d['id']}")
    ids.add(d["id"])
    tid = d.get("labels", {}).get("taxonomy-id")
    if tid != m.group(1):
        errors.append(f"{who}: labels.taxonomy-id ({tid}) must match the file prefix ({m.group(1)})")
    taxo.add(tid)
    sov = d.get("sovereignty", {})
    if sov.get("enforcementMode") != "strict" or not sov.get("jurisdiction") or not sov.get("allowedRegions"):
        errors.append(f"{who}: sovereignty must set jurisdiction, allowedRegions and enforcementMode strict")
    ex = d["exposes"][0]
    ap = ex.get("policy", {}).get("agentPolicy")
    if not ap:
        errors.append(f"{who}: policy.agentPolicy is mandatory")
    else:
        if ap.get("auditRequired") is not True:
            errors.append(f"{who}: agentPolicy.auditRequired must be true")
        denied = set(ap.get("deniedUseCases", []))
        if not {"training", "fine_tuning"} <= denied:
            errors.append(f"{who}: agentPolicy must deny training and fine_tuning")
    if not ex.get("semantics"):
        errors.append(f"{who}: semantics block is mandatory")
    if any("sensitivity" not in c for c in ex["contract"]["schema"]):
        errors.append(f"{who}: every column needs a sensitivity classification")
    if "binding" not in ex or "lineage" not in d:
        errors.append(f"{who}: binding and lineage are mandatory")
    docs[d["id"]] = (f, d)
    tier = (ap or {}).get("labels", {}).get("ai-access-tier")
    if tier not in TIERS:
        errors.append(f"{who}: agentPolicy.labels.ai-access-tier must be one of {sorted(TIERS)}")
    elif tier == "none" and ((ap or {}).get("allowedUseCases") or (ap or {}).get("allowedModels")):
        errors.append(f"{who}: AI tier none must allow no use case and no model")
    sem = ex.get("semantics") or {}
    if "labels" not in sem:  # first-generation contract (not yet through the expert review): basic semantics block only
        first_generation.append(d["id"])
    elif sem["labels"].get("ossie-version") != "0.2.0.dev0":
        errors.append(f"{who}: semantics.labels.ossie-version must be 0.2.0.dev0")

# ---- cross-contract integrity: references resolve, lineage is consistent, layers flow upward, no cycles -----------------
graph = {}
for cid, (f, d) in docs.items():
    ex = d["exposes"][0]
    for c in ex["contract"]["schema"]:
        ref = c.get("labels", {}).get("references")
        if ref:
            tid, _, col = ref.rpartition(".")
            tgt = docs.get(tid)
            if not tgt:
                errors.append(f"{f}: column {c['name']} references unknown contract {tid}")
            elif tid == cid:
                errors.append(f"{f}: column {c['name']} references its own contract")
            else:
                cols = {x["name"] for x in tgt[1]["exposes"][0]["contract"]["schema"]}
                if col not in cols:
                    errors.append(f"{f}: column {c['name']} references {tid}.{col}, which does not exist")
    up = [u["productId"] for u in d.get("consumes", [])]
    lin = [u["productId"] for u in d.get("lineage", {}).get("upstream", [])]
    if sorted(up) != sorted(lin):
        errors.append(f"{f}: consumes and lineage.upstream disagree")
    graph[cid] = up
    for u in up:
        if u not in docs:
            errors.append(f"{f}: consumes unknown product {u}")
        elif RANK[docs[u][1]["metadata"]["layer"].lower()] > RANK[d["metadata"]["layer"].lower()]:
            errors.append(f"{f}: consumes {u}, which is a higher layer")
        elif u == cid:
            errors.append(f"{f}: consumes itself")
state = {}


def visit(n, path):
    if state.get(n) == 2:
        return
    if state.get(n) == 1:
        errors.append("lineage cycle: " + " -> ".join(path + [n]))
        return
    state[n] = 1
    for m in graph.get(n, []):
        if m in graph:
            visit(m, path + [n])
    state[n] = 2


for n in graph:
    visit(n, [])

print(f"checked {len(files)} contracts, {len(ids)} unique ids")
if first_generation:
    print(f"note: {len(first_generation)} first-generation contract(s) are not through the expert review yet; OSI label checks skipped for them")
if errors:
    print("\n".join(errors[:60]))
    sys.exit(f"{len(errors)} governance policy violation(s)")
print("governance policy gate: PASS")

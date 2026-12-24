#!/usr/bin/env python3
"""Audit how shared identifier columns point at their books of record.

An identifier's owner is a product whose primary key is that column alone, or a master/register/registry/golden record
whose key starts with it (a versioned master keyed on identifier plus valid-from). For every other product carrying a
column of that name, report what it references today: an owner (correct), another product (mis-pointed) or nothing.
Owners are found automatically, so treat the totals as approximate and check the important rows by hand; set the book
of record for each identifier in industry.yaml `keys`.

Usage: repoint_audit.py <repo> --pack <pack> [--json out.json] [--min-users 3]
Primary keys are read from each contract's primary semantic entity (CONCAT_WS(...) or a single column).
"""
import collections
import glob
import json
import os
import re
import sys

import yaml

import argparse
ap = argparse.ArgumentParser()
ap.add_argument("repo")
ap.add_argument("--pack", required=True)
ap.add_argument("--json", default="")
ap.add_argument("--min-users", type=int, default=3)
A = ap.parse_args()
repo, out_json = A.repo, A.json or None
prods = {}
PK = {}


def pk_of(doc):
    ents = ((doc["exposes"][0].get("semantics") or {}).get("entities") or [])
    prim = next((e for e in ents if e.get("type") == "primary"), None)
    if not prim:
        return [c["name"] for c in doc["exposes"][0]["contract"]["schema"] if "primary-key" in (c.get("tags") or [])]
    expr = prim.get("expr", "")
    m = re.match(r"(?i)concat_ws\(\s*'[^']*'\s*,(.*)\)\s*$", expr)
    return [x.strip() for x in m.group(1).split(",")] if m else [expr.strip()]
for f in sorted(glob.glob(os.path.join(repo, A.pack, "*", "*.fluid.yaml"))):
    d = yaml.safe_load(open(f))
    dp = re.match(r"(dp\d+)", os.path.basename(f)).group(1).upper()
    ex = d["exposes"][0]
    cols = ex.get("contract", {}).get("schema", [])
    pk = pk_of(d)
    prods[dp] = {"file": os.path.relpath(f, repo), "name": d.get("name", ""), "id": d.get("id"),
                 "layer": os.path.basename(os.path.dirname(f)), "pk": pk,
                 "cols": {c["name"]: (c.get("labels") or {}).get("references") for c in cols}}
by_pid = {p["id"]: dp for dp, p in prods.items()}

# who owns an identifier: a product whose single-column primary key is that column, preferring masters
owners = collections.defaultdict(list)
MASTER_RE = re.compile(r"master|register|registry|golden|directory|catalog|book of record", re.I)
for dp, p in prods.items():
    if len(p["pk"]) == 1:
        owners[p["pk"][0]].append(dp)
    elif p["pk"] and MASTER_RE.search(p["name"]) and re.search(r"_(id|code)$", p["pk"][0]):
        owners[p["pk"][0]].append(dp)      # versioned master: (identifier, valid_from) - it owns the identifier

report = []
for col, owns in sorted(owners.items()):
    masters = [o for o in owns if MASTER_RE.search(prods[o]["name"])] or owns
    users = [(dp, p["cols"][col]) for dp, p in prods.items() if col in p["cols"] and dp not in owns]
    if len(users) < A.min_users:
        continue
    tally = collections.Counter()
    detail = collections.defaultdict(list)
    for dp, ref in users:
        if not ref:
            key = "(no reference)"
        else:
            tgt_pid = ref.rsplit(".", 1)[0]
            key = by_pid.get(tgt_pid, tgt_pid)
        tally[key] += 1
        detail[key].append(dp)
    on_master = sum(n for k, n in tally.items() if k in masters)
    report.append({"column": col, "owners": owns, "masters": masters, "users": len(users), "on_master": on_master,
                   "tally": dict(tally.most_common()), "detail": {k: sorted(v) for k, v in detail.items()}})

report.sort(key=lambda r: -(r["users"] - r["on_master"]))
print(f"{'identifier':28s} {'book of record':22s} users on-master  pointing elsewhere / unlinked")
for r in report[:40]:
    m = ",".join(r["masters"][:3])
    rest = ", ".join(f"{k} {v}" for k, v in r["tally"].items() if k not in r["masters"])
    print(f"{r['column'][:28]:28s} {m[:22]:22s} {r['users']:5d} {r['on_master']:9d}  {rest[:110]}")
tot = sum(r["users"] for r in report); onm = sum(r["on_master"] for r in report)
names = lambda ks: "; ".join(f"{k} {prods[k]['name']} ({prods[k]['layer']})" for k in ks if k in prods)
for r in report[:14]:
    print(f"  {r['column']}: book of record {names(r['masters'])} | elsewhere: {names([k for k in r['tally'] if k not in r['masters']][:3])}")
print(f"\nidentifiers with >={A.min_users} users: {len(report)}; columns {tot}; already on their book of record {onm} ({onm*100//max(1,tot)}%)")
if out_json:
    json.dump({"products": {k: {kk: v[kk] for kk in ('name', 'layer', 'pk')} for k, v in prods.items()}, "report": report},
              open(out_json, "w"), indent=1)

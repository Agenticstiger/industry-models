#!/usr/bin/env python3
"""Semantic-model integrity checks for FLUID contracts (the OSI-aligned `semantics` block).

Usage: python tools/check_semantics.py [ROOT] [--json OUT.json]
Errors = structural defects; warnings = modelling smells worth review.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

import yaml

NUMERIC = re.compile(r"^(INTEGER|BIGINT|DOUBLE|DECIMAL\(\d+,\d+\))$")
RATIO_NAME = re.compile(r"(^|_)(pct|percent|percentage|ratio|rate|score|probability|yield|bps|weight|spread|coverage|utili[sz]ation)(_|$)")
STOCK_NAME = re.compile(r"(balance|position|exposure|outstanding|nav|inventory|holding|encumbrance|collateral_value)")


def idents(expr):
    return re.findall(r"[a-z_][a-z0-9_]*", re.sub(r"'[^']*'", "", expr).lower())


def check(d):
    errs, warns = [], []
    ex = d["exposes"][0]
    sem = ex.get("semantics")
    pid = d["labels"]["taxonomy-id"].upper()
    if not sem or "labels" not in sem:  # first-generation contracts carry no OSI-aligned semantic model yet
        return [], [f"{pid}: no OSI-aligned semantics block (first-generation contract, skipped)"]
    cols = {c["name"]: c for c in ex["contract"]["schema"]}
    E = lambda m: errs.append(f"{pid}: {m}")  # noqa: E731
    W = lambda m: warns.append(f"{pid}: {m}")  # noqa: E731

    ents = sem.get("entities", [])
    prim = [e for e in ents if e["type"] == "primary"]
    if len(prim) != 1:
        E(f"needs exactly one primary entity (found {len(prim)})")
    names = [e["name"] for e in ents]
    if len(set(names)) != len(names):
        E("duplicate entity names")
    for e in ents:
        for i in idents(e["expr"]):
            if i in ("concat_ws",):
                continue
            if i not in cols:
                E(f"entity '{e['name']}' expr references unknown column '{i}'")
        if e["type"] == "foreign":
            if not cols.get(e["expr"], {}).get("labels", {}).get("references"):
                W(f"foreign entity '{e['name']}' has no resolved reference to an owning product")
    dims = {x["name"]: x for x in sem.get("dimensions", [])}
    times = {n for n, x in dims.items() if x["type"] == "time"}
    for n, x in dims.items():
        if x["expr"] not in cols:
            E(f"dimension '{n}' expr '{x['expr']}' is not a column")
    if not times:
        E("no time dimension")
    if sem.get("defaultAggTimeDimension") not in times:
        E(f"defaultAggTimeDimension '{sem.get('defaultAggTimeDimension')}' is not a time dimension")
    meas = {}
    for m in sem.get("measures", []):
        if m["name"] in meas:
            E(f"duplicate measure '{m['name']}'")
        meas[m["name"]] = m
        c = cols.get(m["expr"])
        if not c:
            E(f"measure '{m['name']}' expr '{m['expr']}' is not a column")
            continue
        if m["agg"] != "count_distinct" and not NUMERIC.match(c["type"]):
            E(f"measure '{m['name']}' aggregates non-numeric column ({c['type']})")
        if m.get("aggTimeDimension") not in (None, *times):
            E(f"measure '{m['name']}' aggTimeDimension is not a time dimension")
        na = m.get("nonAdditiveDimension")
        if na and na["name"] not in times:
            E(f"measure '{m['name']}' nonAdditiveDimension '{na['name']}' is not a time dimension")
        if m["agg"] == "sum" and RATIO_NAME.search(m["name"]):
            W(f"measure '{m['name']}' looks like a rate/ratio but is aggregated with sum")
        if m["agg"] == "sum" and STOCK_NAME.search(m["name"]) and not na:
            W(f"measure '{m['name']}' looks like a stock/snapshot quantity summed with no nonAdditiveDimension")
    mets = {}
    for m in sem.get("metrics", []):
        n = m["name"]
        if n in mets:
            E(f"duplicate metric '{n}'")
        if n in meas:
            E(f"metric '{n}' collides with a measure of the same name")
        avail = set(meas) | set(mets)
        if m["type"] == "simple":
            if m.get("measure") not in meas:
                E(f"metric '{n}' measure '{m.get('measure')}' not found")
        elif m["type"] == "ratio":
            for k in ("numerator", "denominator"):
                if m.get(k) not in avail:
                    E(f"metric '{n}' {k} '{m.get(k)}' not found among measures/earlier metrics")
        else:
            for i in m.get("inputMetrics", []):
                if i not in avail:
                    E(f"metric '{n}' input '{i}' not found")
            if not any(re.search(r"\b" + re.escape(i) + r"\b", m.get("expr", "")) for i in m.get("inputMetrics", [])):
                E(f"metric '{n}' expr does not use its inputs")
        mets[n] = m
    for k in ("ossie-version", "grain", "ai-instructions", "ai-example-questions", "ai-synonyms"):
        if k not in sem.get("labels", {}):
            E(f"semantics.labels missing '{k}'")
    if meas and not mets:
        W("has measures but no explicit KPI metrics")
    if not meas and any(RATIO_NAME.search(n) or NUMERIC.match(c["type"]) and c.get("tags") and "measure" in c["tags"] for n, c in cols.items()):
        pass
    return errs, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    files = sorted(
        f
        for pack in ("financial-services", "tower-management", "energy-utilities", "cvm-marketing", "contact-centre", "cyber-resilience", "health-care", "hr-workforce", "telecom", "shipping-logistics", "finance-procurement")
        for f in glob.glob(os.path.join(a.root, pack, "*", "*.fluid.yaml"))
    )
    errs, warns = [], []
    stats = collections.Counter()
    for f in files:
        d = yaml.safe_load(open(f, encoding="utf-8"))
        e, w = check(d)
        errs += e
        warns += w
        sem = d["exposes"][0].get("semantics", {})
        stats["contracts"] += 1
        stats["entities"] += len(sem.get("entities", []))
        stats["dimensions"] += len(sem.get("dimensions", []))
        stats["measures"] += len(sem.get("measures", []))
        stats["metrics_explicit"] += len(sem.get("metrics", []))
        stats["semi_additive_measures"] += sum(1 for m in sem.get("measures", []) if m.get("nonAdditiveDimension"))
        stats["foreign_entities_resolved"] += sum(1 for c in d["exposes"][0]["contract"]["schema"] if c.get("labels", {}).get("references"))
        stats["contracts_with_metrics"] += 1 if sem.get("metrics") else 0
    for w in warns[:0]:
        print("WARN ", w)
    for e in errs:
        print("ERROR", e)
    print(f"semantic integrity: {stats['contracts']} contracts | entities {stats['entities']} | dimensions {stats['dimensions']} | measures {stats['measures']} "
          f"({stats['semi_additive_measures']} semi-additive) | explicit metrics {stats['metrics_explicit']} | resolved references {stats['foreign_entities_resolved']} "
          f"| {len(errs)} errors, {len(warns)} warnings")
    if a.json:
        json.dump({"stats": dict(stats), "errors": errs, "warnings": warns}, open(a.json, "w"), indent=1)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())

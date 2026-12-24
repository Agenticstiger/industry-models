#!/usr/bin/env python3
"""Merge the lens research files into one deduplicated proposal (additions with new IDs, tweaks, coverage, structure notes).

Usage: merge_research.py [--in research] [--out research/proposal.json] [--csv research/proposed-additions.csv]
"""
import argparse
import collections
import csv
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

PRI = {"P1": 0, "P2": 1, "P3": 2}
# editorial pass over the lens outputs: duplicates across lenses are dropped, one name is disambiguated, and new-domain labels are unified
DROP = {"Record of Processing Activities": "duplicate of Record of Processing Activities (ROPA) from the financial-crime lens",
        "Suspicious Transaction and Order Report Filing": "duplicate of Suspicious Transaction and Order Report (STOR)"}
RENAME = {"Single Customer View (Depositor Protection)": "Depositor Single Customer View (DGS)"}
DOMAIN_NORM = {
    "NEW: Lending, Credit and Trade Finance": "8 Lending, Credit and Trade Finance",
    "NEW: Wealth, Asset Management and Fund Services": "9 Wealth, Asset Management and Insurance",
    "NEW: Insurance, Pensions and Long-Term Savings": "9 Wealth, Asset Management and Insurance",
    "NEW: Treasury, ALM and Capital Management": "10 Treasury, ALM and Capital",
    "NEW: Financial Crime, Conduct and Customer Lifecycle": "11 Financial Crime, Conduct and Customer Lifecycle",
    "NEW: Cards, Issuing and Merchant Acquiring": "12 Cards and Merchant Acquiring",
    "NEW: Post-Trade, Clearing and Settlement": "13 Post-Trade, Clearing and Settlement",
}
ESG_DOMAIN = "14 ESG, Sustainable Finance and Climate"
EXISTING = {"1": "1 Reference Data and Core Master Data", "2": "2 Open Banking and Retail Banking", "3": "3 Payments, Clearing and Cash Management",
            "4": "4 Markets: Trading, Execution and Derivatives", "5": "5 Securities Finance and Collateral", "6": "6 Risk Management and Operational Resilience",
            "7": "7 Regulatory Reporting and Financial Control"}
STOP = {"the", "and", "of", "for", "to", "a", "in", "by", "data", "master", "log", "daily", "status", "state", "record", "report", "feed", "registry", "table", "summary", "product", "products"}


def toks(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP}


def jac(a, b):
    return len(a & b) / max(1, len(a | b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", default=os.path.join(L.SCRATCH, "research"))
    ap.add_argument("--out", default=os.path.join(L.SCRATCH, "research", "proposal.json"))
    ap.add_argument("--csv", default=os.path.join(L.SCRATCH, "research", "proposed-additions.csv"))
    ap.add_argument("--first-id", type=int, default=511)
    a = ap.parse_args()
    taxo = L.by_id(L.load_taxonomy())
    existing = {i: toks(t["name"]) for i, t in taxo.items()}
    lenses, adds, tweaks, coverage, structure, problems = {}, [], [], [], [], []
    for f in sorted(glob.glob(os.path.join(a.inp, "*.json"))):
        if os.path.basename(f) in ("evidence.json", "proposal.json"):
            continue
        try:
            d = json.load(open(f))
        except Exception as e:  # noqa: BLE001
            problems.append(f"{os.path.basename(f)}: invalid JSON ({e})")
            continue
        lens = d.get("lens") or os.path.basename(f)[:-5]
        lenses[lens] = {"verdict": d.get("verdict", ""), "n_add": len(d.get("additions", [])), "n_tweak": len(d.get("tweaks", []))}
        for x in d.get("additions", []):
            x = dict(x)
            x["lens"] = lens
            adds.append(x)
        for x in d.get("tweaks", []):
            if x.get("id") in taxo:
                tweaks.append({**x, "lens": lens})
            else:
                problems.append(f"{lens}: tweak references unknown id {x.get('id')}")
        for c in d.get("coverage", []):
            coverage.append({**c, "lens": lens})
        for s in d.get("structure", []):
            structure.append({"lens": lens, "note": s})
    # dedupe additions: cluster by name similarity, keep highest priority, merge lens/drivers/upstream
    adds.sort(key=lambda x: (PRI.get(x.get("priority", "P3"), 2), x.get("name", "")))
    kept = []
    dup_of_existing = []
    editorial = []
    for x in adds:
        if x.get("name") in DROP:
            editorial.append({"name": x["name"], "reason": DROP[x["name"]], "lens": x["lens"]})
            continue
        x["name"] = RENAME.get(x.get("name"), x.get("name"))
        d = str(x.get("domain"))
        x["domain"] = ESG_DOMAIN if "ESG" in x["lens"] else DOMAIN_NORM.get(d, EXISTING.get(d, d))
        t = toks(x.get("name", ""))
        clash = next((i for i, tk in existing.items() if t and jac(t, tk) >= 0.75), None)
        if clash:
            dup_of_existing.append({"name": x["name"], "existing": clash, "lens": x["lens"]})
            continue
        m = next((k for k in kept if jac(t, toks(k["name"])) >= 0.7), None)
        if m:
            m.setdefault("also_proposed_by", []).append(x["lens"])
            m["drivers"] = sorted(set(m.get("drivers", [])) | set(x.get("drivers", [])))
            m["upstream"] = sorted(set(m.get("upstream", [])) | set(x.get("upstream", [])))
            continue
        kept.append(x)
    kept.sort(key=lambda x: (PRI.get(x.get("priority", "P3"), 2), str(x.get("domain", "")), x.get("lens", ""), x.get("name", "")))
    for i, x in enumerate(kept):
        x["id"] = f"DP{a.first_id + i}"
        x["upstream"] = [u for u in x.get("upstream", []) if u in taxo]
    out = {"lenses": lenses, "additions": kept, "tweaks": tweaks, "coverage": coverage, "structure": structure,
           "duplicates_of_existing_dropped": dup_of_existing, "editorial_drops": editorial, "problems": problems}
    json.dump(out, open(a.out, "w"), indent=1)
    with open(a.csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "name", "priority", "domain", "subdomain", "layer", "tier", "grain", "why", "drivers", "upstream", "lens", "also_proposed_by", "confidence"])
        for x in kept:
            w.writerow([x["id"], x.get("name"), x.get("priority"), x.get("domain"), x.get("subdomain", ""), x.get("layer"), x.get("tier"), x.get("grain", ""), x.get("why"),
                        "; ".join(x.get("drivers", [])), " ".join(x.get("upstream", [])), x.get("lens"), " ".join(x.get("also_proposed_by", [])), x.get("confidence", "")])
    c = collections.Counter(x.get("priority") for x in kept)
    cov = collections.Counter(x.get("status") for x in coverage)
    print(f"lenses {len(lenses)} | additions raw {len(adds)} -> {len(kept)} after dedupe ({dict(c)}) | dropped as duplicates of existing: {len(dup_of_existing)} | tweaks {len(tweaks)} | coverage {dict(cov)} | problems {len(problems)}")
    for p in problems[:10]:
        print("  PROBLEM", p)


if __name__ == "__main__":
    main()

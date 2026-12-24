#!/usr/bin/env python3
"""Mechanical fixes across clusters after the expert reviews (Phase 4).

    python skills/industry-model-builder/scripts/postreview_fix.py --defs workbench/<pack>/products-staging/new \
        --industry workbench/<pack>/industry.yaml --index workbench/<pack>/products_index.txt [--write]

Run it after every cluster review has finished and before check_product.py --all (skill 1.4.0, from the Energy and
Utilities run, where it made 174 changes in 90 products).

1. Uniqueness rules in `extra_dq` on CDC version tables (a `current_version_flag` column or acquisition_mode cdc) fail
   on real data, because the table holds one row per version. They become accuracy rules checked on current versions
   (the reviewers' fix in R01; reference/09 lessons).
2. Key examples: every column that references a key (an `fk`, or a column named like a canonical key of industry.yaml)
   takes an example in its owner's format. A consumer example whose shape (digits as 9, letters as A) differs from the
   owner's example is replaced by the owner's example. Since 1.7.0 (cyber-resilience, where all 51 proposed rewrites were
   noise) an example in the same key family as the owner's (the same leading token, after any industry prefix: DSG-,
   REQ-, AUT-, SVC-) that carries context in the rest of the value (an industry, a regime such as NIS2 or DORA, a member
   state, a product) is left alone and counted; only a different family (ICR- for CRD-) or a different numeric layout
   (PVC-2026-0042 for PVC-2026-11-0007314) is rewritten.
3. Subdomains: a lower-case first letter is capitalised, spellings that differ only in case within a domain take the
   most common spelling, and the merges in MERGE_SUB are applied in the definitions.
4. products_index.txt is rebuilt from the definitions (name, type, layer, domain, subdomain, primary key), so a
   reviewer's move of a product to another domain or a key rename reaches the index.
Dry run by default; --write saves the files. Prints every change. --dq-only runs fix 1 alone (no example, subdomain or
index changes): the safe pass when the reviewers have already settled examples and subdomains.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

import argparse  # noqa: E402

_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--defs", required=True, help="the folder of product definitions (DPnnn.json) to fix in place")
_ap.add_argument("--industry", required=True)
_ap.add_argument("--index", required=True)
_ap.add_argument("--write", action="store_true")
_ap.add_argument("--dq-only", action="store_true", help="only fix 1 (uniqueness on CDC tables); no examples, subdomains or index")
_A = _ap.parse_args()
NEW = Path(_A.defs)
IND = yaml.safe_load(Path(_A.industry).read_text(encoding="utf-8"))
WRITE = _A.write


def shape(v) -> str:
    # A horizontal's keys carry an industry prefix (TEL-, FS-, EU-, OTH-): the same key format in another industry is
    # not a different shape (1.5.0: the CVM run had 32 bank and energy examples rewritten to telco ones).
    v = re.sub(r"^[A-Z]{2,4}-", "P-", str(v))
    # 1.6.0: compare the FORMAT, not word lengths: runs of letters collapse to A and runs of digits to 9, so mnemonic
    # keys (AIS-REPEAT-RISK-V2, AIS-VOICEBOT-BILLING-V3) keep their meaning (CC run: 17 of 17 proposed rewrites were noise).
    return re.sub(r"A+", "A", re.sub(r"9+", "9", re.sub(r"[A-Za-z]", "A", re.sub(r"\d", "9", v))))


# industry prefixes a horizontal's keys carry (TEL-SVC-..., FS-SVC-..., HC-SVC-...): not part of the key family
INDUSTRY_PREFIX = {"TEL", "TELCO", "FS", "EU", "EUT", "HC", "HLT", "OTH", "OTHER"}


def family(v) -> tuple:
    """(key family, context): the leading token after any industry prefix, and whether the rest carries letters."""
    toks = [t for t in re.split(r"[-_.:@/]+", str(v)) if t]
    while len(toks) > 1 and toks[0] in INDUSTRY_PREFIX:
        toks = toks[1:]
    if not toks:
        return "", False
    lead = re.match(r"[A-Za-z]*", toks[0]).group(0).upper()
    rest = toks[0][len(lead):] + "".join(toks[1:])
    return lead, bool(re.search(r"[A-Za-z]", rest))


def contextual_same_family(ex, target) -> bool:
    fe, ce = family(ex)
    ft, ct = family(target)
    return bool(fe) and fe == ft and (ce or ct)


prods = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted(NEW.glob("DP[0-9][0-9][0-9].json"))}
owner_of = {k["name"]: k["owner"] for k in IND.get("keys", []) if k.get("owner")}  # a code-list key (industry_code) has no owner


def owner_example(ref: str, col: str):
    p = prods.get(ref)
    if not p:
        return None
    for c in p["columns"]:
        if c["name"] == col:
            return c.get("example")
    return None


changes = []
left_alone = 0
for ref, p in prods.items():
    dirty = False
    names = {c["name"] for c in p["columns"]}
    cdc = "current_version_flag" in names or p.get("acquisition_mode") == "cdc"
    if cdc:
        for r in p.get("extra_dq") or []:
            if r.get("type") == "uniqueness":
                r["type"] = "accuracy"
                d = r.get("description", "")
                if "current" not in d.lower():
                    r["description"] = "Checked on current versions only (the table keeps one row per version): " + d
                changes.append(f"{ref} dq {r.get('id')}: uniqueness -> accuracy on current versions")
                dirty = True
    for c in p["columns"]:
        if _A.dq_only:
            break
        if c.get("pk"):
            continue
        if c["name"].endswith("_code"):
            continue  # 1.6.0: a code-list key's values are different codes, not formats of one key (CC R04)
        target = None
        if c.get("fk"):
            oref, ocol = c["fk"].split(".", 1)
            target = owner_example(oref, ocol)
        elif c["name"] in owner_of and owner_of[c["name"]] != ref:
            target = owner_example(owner_of[c["name"]], c["name"])
        ex = c.get("example")
        if target is None or ex is None or str(ex) == "":
            continue
        if shape(ex) != shape(target) and contextual_same_family(ex, target):
            left_alone += 1  # 1.7.0: same key family, context in the value (industry, regime, member state)
            continue
        if shape(ex) != shape(target):
            changes.append(f"{ref}.{c['name']}: example {ex!r} -> {target!r}")
            c["example"] = target
            dirty = True
    if dirty and WRITE:
        (NEW / f"{ref}.json").write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

# 3. subdomains (definitions and the index)
import collections  # noqa: E402
MERGE_SUB: dict = {}  # subdomain merges the reviewers asked for, {"old name": "new name"}
spell = collections.defaultdict(collections.Counter)
for ref, p in prods.items():
    s = p.get("subdomain") or ""
    spell[(p.get("domain"), s.lower())][s] += 1


def norm_sub(dom: str, s: str) -> str:
    s = MERGE_SUB.get(s, s)
    best = spell[(dom, s.lower())].most_common(1)
    if best and best[0][0].lower() == s.lower():
        s = max(spell[(dom, s.lower())].items(), key=lambda kv: (kv[1], kv[0][:1].isupper()))[0]
    return s[:1].upper() + s[1:] if s else s


sub_fixed = {}
for ref, p in ([] if _A.dq_only else prods.items()):
    s = p.get("subdomain") or ""
    n = norm_sub(p.get("domain"), s)
    if n != s:
        changes.append(f"{ref} subdomain {s!r} -> {n!r}")
        p["subdomain"] = n
        sub_fixed[ref] = n
        if WRITE:
            (NEW / f"{ref}.json").write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
idx = Path(_A.index)
lines = idx.read_text(encoding="utf-8").splitlines()
out = []
TYPE = {"bronze": "Source", "silver": "Aggregate", "gold": "Consumer"}
for line in ([] if _A.dq_only else lines):
    f = line.split("|")
    if len(f) == 7 and f[0] in prods:
        q = prods[f[0]]
        pk = ",".join(c["name"] for c in q["columns"] if c.get("pk"))
        want = [f[0], q["name"], TYPE[q["layer"]], q["layer"], q["domain"], q.get("subdomain") or "", f"pk={pk}"]
        for i, (a, b) in enumerate(zip(f, want)):
            if a != b:
                changes.append(f"index {f[0]} field {i} {a!r} -> {b!r}")
        f = want
    out.append("|".join(f))
if WRITE and not _A.dq_only:
    idx.write_text("\n".join(out) + "\n", encoding="utf-8")

for line in changes:
    print(line)
if left_alone:
    print(f"{left_alone} example differences left alone: same key family as the owner, context in the value")
print(f"{len(changes)} changes in {len({c.split('.')[0].split(' ')[0] for c in changes})} products ({'written' if WRITE else 'dry run'})")

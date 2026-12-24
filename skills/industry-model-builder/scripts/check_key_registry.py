#!/usr/bin/env python3
"""Check a pack's key registry and its identifier examples before anyone authors against them (skill 1.11.0).

    python skills/industry-model-builder/scripts/check_key_registry.py --industry workbench/<pack>/industry.yaml \
        --index workbench/<pack>/products_index.txt [--defs workbench/<pack>/products-staging/new] [--canon <CANON_NOTES.md>]

1. Every join key in industry.yaml `keys` (no `kind: attribute` or `kind: external`) names an owner whose primary key in
   products_index.txt IS that key. Shipping and Logistics S3 found `sscc` registered as a join key owned by DP184, whose
   frozen key is `logistic_unit_id`: the checker then fails the owner ("this product owns the key, so it must be the pk")
   and warns on every reader. Fix: mark such identifiers `kind: attribute` (as the IMO number and GLN are), or re-key.
2. GS1 identifiers carry a valid mod-10 check digit in every example: SSCC (18 digits), GTIN (14, or 8, 12, 13), GLN
   (13). The S1 canon's SSCC example had a wrong check digit and four products copied it. Columns named `sscc`, `gtin`,
   `site_gln` or ending `_gln` are checked in --defs; 18-digit and 13-digit examples are also checked in --canon text
   next to the words SSCC or GLN.
Exit 1 on any finding. Run it at the Phase 3 gate and again before each release's authoring starts."""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml


def gs1_ok(digits: str) -> bool:
    body, check = digits[:-1], int(digits[-1])
    s = sum(int(d) * (3 if i % 2 == 0 else 1) for i, d in enumerate(reversed(body)))
    return (10 - s % 10) % 10 == check


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--industry", required=True)
    ap.add_argument("--index", required=True)
    ap.add_argument("--defs")
    ap.add_argument("--canon")
    a = ap.parse_args()
    idx = {}
    for line in Path(a.index).read_text().splitlines():
        if line.strip():
            parts = line.split("|")
            idx[parts[0]] = parts[-1].replace("pk=", "").strip()
    keys = yaml.safe_load(Path(a.industry).read_text()).get("keys", [])
    problems = []
    for k in keys:
        if k.get("kind") in ("attribute", "external"):
            continue
        m = re.match(r"(DP\d{3})", str(k.get("owner", "")))
        if not m:
            problems.append(f"key {k['name']}: owner '{k.get('owner')}' is not a product of this pack (mark it kind: external?)")
        elif m.group(1) not in idx:
            problems.append(f"key {k['name']}: owner {m.group(1)} is not in the index")
        elif idx[m.group(1)] != k["name"]:
            problems.append(f"key {k['name']}: owner {m.group(1)} is keyed on {idx[m.group(1)]}; make the key kind: attribute or re-key")
    gs1 = {"sscc": (18,), "gtin": (8, 12, 13, 14), "site_gln": (13,)}
    if a.defs:
        for f in sorted(Path(a.defs).glob("DP[0-9][0-9][0-9].json")):
            d = json.loads(f.read_text())
            for c in d.get("columns", []):
                name = c.get("name", "")
                lengths = gs1.get(name) or ((13,) if name.endswith("_gln") else None)
                ex = re.sub(r"\D", "", str(c.get("example", "")))
                if lengths and ex and len(ex) in lengths and not gs1_ok(ex):
                    problems.append(f"{d['ref']} {name}: example {ex} has a wrong GS1 check digit")
    if a.canon:
        text = Path(a.canon).read_text()
        for m in re.finditer(r"(SSCC|sscc|GLN|gln)[^\n]{0,120}?`(\d{13}|\d{18})`", text):
            if not gs1_ok(m.group(2)):
                problems.append(f"canon: example {m.group(2)} near {m.group(1)} has a wrong GS1 check digit")
    for p in problems:
        print(p)
    print(f"keys {len(keys)}; problems {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

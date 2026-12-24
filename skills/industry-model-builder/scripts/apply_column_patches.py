#!/usr/bin/env python3
"""Apply enrichment patches to compact product definitions, then check them.

An enrichment worker never rewrites a product file. It writes a patch, one per product:

    workbench/<pack>/products-staging/enrich/DPnnn.patch.json
    {"ref": "DPnnn",
     "columns": {"<column name>": {"bd": "...", "desc": "...", "syn": "...", "example": "..."}},
     "product": {"description": "...", "wide_reason": "...", "ai_questions": "..."}}

Only the keys below can be patched, only existing columns can be named, and nothing is ever removed, so a patch can
improve wording but cannot change a name, type, key, rule or layer. `--check` applies in memory and runs
check_product.py on the result; `--write` also saves the product files (indent 1, UTF-8, as generate.py expects).

    python skills/industry-model-builder/scripts/apply_column_patches.py --products workbench/<pack>/products \
        --patches workbench/<pack>/products-staging/enrich --industry workbench/<pack>/industry.yaml --check [DPnnn ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_product as cp  # noqa: E402

COLUMN_KEYS = {"bd", "desc", "syn", "example", "bn"}
PRODUCT_KEYS = {"description", "business_value", "wide_reason", "ai_questions", "ai_synonyms", "ai_instructions", "grain"}


def apply(p: dict, patch: dict) -> list:
    problems = []
    if patch.get("ref") != p["ref"]:
        problems.append(f"patch ref {patch.get('ref')} does not match {p['ref']}")
    byname = {c["name"]: c for c in p["columns"]}
    for name, ch in (patch.get("columns") or {}).items():
        c = byname.get(name)
        if c is None:
            problems.append(f"column {name} is not in {p['ref']}")
            continue
        for k, v in ch.items():
            if k not in COLUMN_KEYS:
                problems.append(f"column {name}: key '{k}' cannot be patched (only {sorted(COLUMN_KEYS)})")
            elif not isinstance(v, str) or not v.strip():
                problems.append(f"column {name}: '{k}' must be a non-empty string")
            else:
                c[k] = v.strip()
    for k, v in (patch.get("product") or {}).items():
        if k not in PRODUCT_KEYS:
            problems.append(f"product key '{k}' cannot be patched (only {sorted(PRODUCT_KEYS)})")
        elif not isinstance(v, str) or not v.strip():
            problems.append(f"product '{k}' must be a non-empty string")
        else:
            p[k] = v.strip()
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--products", action="append", required=True, help="product folders (repeatable; the patched file is written where it lives)")
    ap.add_argument("--patches", required=True)
    ap.add_argument("--industry", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="apply in memory and check; write nothing")
    g.add_argument("--write", action="store_true", help="apply, check and save the product files")
    ap.add_argument("refs", nargs="*", help="DPnnn refs (default: every patch in --patches)")
    a = ap.parse_args()
    ind = cp.load_industry(a.industry)
    allp = cp.load_products(a.products)
    patches = {f.name.split(".")[0]: f for f in sorted(Path(a.patches).glob("DP[0-9][0-9][0-9].patch.json"))}
    refs = a.refs or sorted(patches)
    bad = 0
    for r in refs:
        f = patches.get(r)
        if not f:
            print(f"FAIL {r}: no patch file {r}.patch.json in {a.patches}")
            bad += 1
            continue
        try:
            patch = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"FAIL {r}: patch is not valid JSON ({e})")
            bad += 1
            continue
        p = allp.get(r)
        if not p:
            print(f"FAIL {r}: no product {r}.json in {a.products}")
            bad += 1
            continue
        problems = apply(p, patch)
        errs, warns = cp.check(p, allp, ind)
        status = "FAIL" if problems or errs else "WARN" if warns else "PASS"
        print(f"{status} {r} {p['name']} ({len(patch.get('columns') or {})} columns patched)")
        for m in problems:
            print(f"    patch: {m}")
        for m in errs:
            print(f"    error: {m}")
        for m in warns:
            print(f"    warn:  {m}")
        if problems:
            bad += 1
            continue
        if a.write:
            out = {k: v for k, v in p.items() if not k.startswith("_")}
            Path(p["_file"]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        bad += bool(errs)
    print(f"patches {len(refs)} | with problems or errors {bad}" + (" | written" if a.write else " | check only"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

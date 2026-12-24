#!/usr/bin/env python3
"""Turn the agreed taxonomy into the product index and one authoring row per new product (Phase 3 -> Phase 4).

You write the taxonomy by hand, after reading `list_proposals.py`'s output: `workbench/<pack>/research/taxonomy.json`

    {"products": [
      {"ref": "DP020", "name": "Tenant and Operator Master", "layer": "bronze", "domain_code": "reference",
       "subdomain": "Party Master Data", "schema_name": "reference", "table": "tenant_master", "pk": "tenant_id",
       "grain": "One row per tenant ...", "priority": "P1", "from": ["commercial-colocation#3", "finance-portfolio#7"],
       "upstream": ["DP001"], "notes": "what the author must know (optional)"}]}

This script:
- checks the rows (ids unique and new, keys unique, tables unique, domains known, layers valid, upstream not higher);
- writes `products_index.txt` for the whole pack (`id|name|tier|layer|domain|subdomain|pk=...`), existing products first;
- writes `products-staging/taxonomy/<ref>.json` per new product: the row plus the research guidance of every proposal it
  came from (key columns, why, standards, upstream names) and the use cases that need it;
- prints the keys in industry.yaml that the new products now own, so you can set their owners.

    python skills/industry-model-builder/scripts/build_taxonomy.py --pack-dir workbench/<pack> \
        --taxonomy workbench/<pack>/research/taxonomy.json --proposals workbench/<pack>/research/proposals.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

TIER = {"bronze": "Source", "silver": "Aggregate", "gold": "Consumer"}
LAYERS = {"bronze": 0, "silver": 1, "gold": 2}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack-dir", required=True, help="workbench/<pack> (holds industry.yaml, products/, research/)")
    ap.add_argument("--taxonomy", required=True)
    ap.add_argument("--proposals", required=True, help="the --json output of list_proposals.py")
    ap.add_argument("--research", default="", help="the lane folder (default <pack-dir>/research/out), for use-case needs")
    a = ap.parse_args()
    W = Path(a.pack_dir)
    ind = yaml.safe_load(open(W / "industry.yaml", encoding="utf-8"))
    doms = {d["id"]: d for d in ind.get("domains", [])}
    existing = {}
    for f in sorted((W / "products").glob("DP[0-9][0-9][0-9].json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        existing[p["ref"]] = p
    tax = json.load(open(a.taxonomy, encoding="utf-8"))["products"]
    props = {p["id"]: p for p in json.load(open(a.proposals, encoding="utf-8"))["proposals"]}
    lanes = Path(a.research) if a.research else W / "research" / "out"
    needs_by_name = {}
    for f in sorted(lanes.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for u in d.get("use_cases", []):
            for n in u.get("needs", []) or []:
                needs_by_name.setdefault(str(n).strip().lower(), []).append(f"{f.stem}:{u.get('slug')}")
    errors = []
    rows = {}
    pks, tables = {}, {}
    for p in existing.values():
        pk = next(c["name"] for c in p["columns"] if c.get("pk"))
        pks.setdefault(pk, []).append(p["ref"])
        tables[p["table"]] = p["ref"]
    for t in tax:
        r = t.get("ref", "?")
        for k in ("ref", "name", "layer", "domain_code", "subdomain", "schema_name", "table", "pk", "grain", "priority"):
            if not t.get(k):
                errors.append(f"{r}: missing '{k}'")
        if not re.match(r"^DP\d{3}$", r):
            errors.append(f"{r}: ref must be DPnnn")
        if r in existing or r in rows:
            errors.append(f"{r}: ref already used")
        if t.get("layer") not in LAYERS:
            errors.append(f"{r}: layer '{t.get('layer')}'")
        if t.get("domain_code") not in doms:
            errors.append(f"{r}: unknown domain_code '{t.get('domain_code')}'")
        if t.get("table") in tables:
            errors.append(f"{r}: table '{t.get('table')}' is already {tables[t['table']]}")
        tables[t.get("table")] = r
        if t.get("pk") in pks:
            # one row per site, lease or tenant: allowed when the key column is also an fk to its owner
            owner = t.get("pk_fk")
            if not owner or owner.split(".")[0] not in pks[t["pk"]]:
                errors.append(f"{r}: key '{t.get('pk')}' is already the key of {', '.join(pks[t['pk']])}; "
                              f"set \"pk_fk\": \"<owner>.{t.get('pk')}\" if this product holds one row per that entity")
        else:
            pks.setdefault(t.get("pk"), []).append(r)
        for x in t.get("from", []):
            if x not in props:
                errors.append(f"{r}: proposal '{x}' is not in {a.proposals}")
        rows[r] = t
    allrows = {**{r: {"layer": p["layer"]} for r, p in existing.items()}, **rows}
    for r, t in rows.items():
        for u in t.get("upstream", []):
            if u not in allrows:
                errors.append(f"{r}: upstream {u} does not exist")
            elif LAYERS.get(allrows[u].get("layer"), 9) > LAYERS.get(t.get("layer"), 0):
                errors.append(f"{r}: upstream {u} is a higher layer")
    if errors:
        for e in errors:
            print("error:", e)
        return 1
    # the index: existing products as they are, then the new rows
    lines = []
    for r, p in existing.items():
        pk = next(c["name"] for c in p["columns"] if c.get("pk"))
        lines.append(f"{r}|{p['name']}|{TIER[p['layer']]}|{p['layer']}|{p['domain']}|{p['subdomain']}|pk={pk}")
    for r, t in sorted(rows.items()):
        lines.append(f"{r}|{t['name']}|{TIER[t['layer']]}|{t['layer']}|{doms[t['domain_code']]['title']}|{t['subdomain']}|pk={t['pk']}")
    (W / "products_index.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    out = W / "products-staging" / "taxonomy"
    out.mkdir(parents=True, exist_ok=True)
    for r, t in rows.items():
        src = [props[x] for x in t.get("from", [])]
        needed = sorted({s for p in src for s in needs_by_name.get(str(p.get("name", "")).strip().lower(), [])}
                        | {s for s in needs_by_name.get(t["name"].strip().lower(), [])})
        row = {
            **{k: v for k, v in t.items() if k != "from"},
            "domain": doms[t["domain_code"]]["title"],
            "owner_team": t.get("owner_team") or doms[t["domain_code"]].get("owner_team"),
            "value_stream": t.get("value_stream") or doms[t["domain_code"]].get("value_stream"),
            "needed_by_use_cases": needed,
            "research": [{k: p.get(k) for k in ("id", "name", "layer", "grain", "pk", "key_columns", "why", "upstream", "standards", "priority",
                                                    "kind", "industry_scope", "binds_to")} for p in src],
        }
        (out / f"{r}.json").write_text(json.dumps(row, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    keys = {k["name"]: k for k in ind.get("keys", [])}
    owned = [(t["pk"], r) for r, t in rows.items() if t["pk"] in keys and not t.get("pk_fk")]
    print(f"index: {len(lines)} products ({len(existing)} existing, {len(rows)} new) -> {W / 'products_index.txt'}")
    print(f"rows: {len(rows)} -> {out}")
    for k, r in owned:
        print(f"key {k}: owned by {r} (set its owner in industry.yaml keys)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

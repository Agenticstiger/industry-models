#!/usr/bin/env python3
"""Bring the taxonomy rows' `upstream` and `sectors` into line with the written, reviewed definitions (skill 1.11.0,
from the Shipping and Logistics S3 run). Run it after a release's central pass: reviewers rewire inputs in the
definitions, and the taxonomy's `upstream` (which r1_check.py and r2_check.py read) and `sectors` drift. Ids, names,
layers, tables, pks and priorities never change here.

    python skills/industry-model-builder/scripts/sync_taxonomy_from_written.py --workbench workbench/<pack> [--write]

`upstream` = the products a definition reads: its `consumes` ids plus its `fk` targets, without itself, in id order
(the taxonomy's meaning: bronze rows list their fk owners, silver and gold rows their inputs and fk targets).
`sectors` = the definition's `sectors`. Writes research/taxonomy.json and products-staging/taxonomy/DPnnn.json only with
--write; without it, it reports what would change."""
import json
import sys
from pathlib import Path

W = Path(sys.argv[sys.argv.index("--workbench") + 1]).resolve() if "--workbench" in sys.argv else Path(__file__).resolve().parents[1]
NEW = W / "products-staging" / "new"
TAXF = W / "research" / "taxonomy.json"
ROWS = W / "products-staging" / "taxonomy"
doc = json.loads(TAXF.read_text())
by = {p["ref"]: p for p in doc["products"]}
changed_up, changed_sec = [], []
for f in sorted(NEW.glob("DP[0-9][0-9][0-9].json")):
    d = json.loads(f.read_text())
    ref = d["ref"]
    if ref not in by:
        continue
    reads = {c[0] for c in d.get("consumes", [])} | {c["fk"].split(".")[0] for c in d.get("columns", []) if c.get("fk")}
    reads.discard(ref)
    up = sorted(reads)
    if sorted(by[ref].get("upstream", [])) != up:
        changed_up.append((ref, sorted(set(by[ref].get("upstream", [])) - set(up)), sorted(set(up) - set(by[ref].get("upstream", [])))))
        by[ref]["upstream"] = up
    if d.get("sectors") and by[ref].get("sectors") != d["sectors"]:
        changed_sec.append((ref, by[ref].get("sectors"), d["sectors"]))
        by[ref]["sectors"] = d["sectors"]
print(f"upstream changed on {len(changed_up)} rows; sectors changed on {len(changed_sec)} rows")
for r, dropped, added in changed_up[:12]:
    print(f"  {r}: -{dropped} +{added}")
for r, old, new in changed_sec[:12]:
    print(f"  {r} sectors: {old} -> {new}")
if "--write" in sys.argv:
    TAXF.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    for ref, p in by.items():
        rf = ROWS / f"{ref}.json"
        if rf.exists():
            row = json.loads(rf.read_text())
            row["upstream"] = p.get("upstream", [])
            if p.get("sectors"):
                row["sectors"] = p["sectors"]
            rf.write_text(json.dumps(row, indent=1, ensure_ascii=False) + "\n")
    print("written: research/taxonomy.json and products-staging/taxonomy/*.json")

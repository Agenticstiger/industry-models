#!/usr/bin/env python3
"""Write the FIBO alignment into the contracts: product-level classes in the semantic labels, and per-column classes.

Usage: apply_fibo.py --root gen --alignment fibo/alignment.json [--release 2026Q2] [--dry-run]

The alignment is machine-proposed from the FIBO Production ontologies and is recorded as such: `fibo-alignment` carries
the strongest match type, `fibo-release` pins the quarter the IRIs come from, and `fibo-review` says a subject-matter
expert has not confirmed it yet. SKOS match semantics are used deliberately (FIBO itself publishes no mapping properties).
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402
import generate as G  # noqa: E402
import yaml  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--alignment", default=os.path.join(L.SCRATCH, "fibo", "alignment.json"))
    ap.add_argument("--release", default="2026Q2")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    align = json.load(open(a.alignment))
    n_prod = n_col = 0
    for f in sorted(glob.glob(os.path.join(a.root, "financial-services", "*", "*.fluid.yaml"))):
        text = open(f, encoding="utf-8").read()
        d = yaml.safe_load(text)
        pid = d["labels"]["taxonomy-id"].upper()
        al = align.get(pid)
        if not al:
            continue
        sem = d["exposes"][0].get("semantics")
        if not sem:
            continue
        lab = sem.setdefault("labels", {})
        lab["fibo-classes"] = "; ".join(h["qname"] for h in al["classes"])
        lab["fibo-alignment"] = min((h["match"] for h in al["classes"]), key=lambda m: ["exactMatch", "closeMatch", "broadMatch"].index(m))
        lab["fibo-release"] = f"EDM Council FIBO {a.release} Production"
        lab["fibo-review"] = "machine-proposed from the FIBO Production ontologies; not yet confirmed by a subject-matter expert"
        n_prod += 1
        for c in d["exposes"][0]["contract"]["schema"]:
            q = al["columns"].get(c["name"])
            if q:
                c.setdefault("labels", {})["fibo"] = q
                n_col += 1
        if not a.dry_run:
            head = "".join(l for l in text.splitlines(keepends=True)[:8] if l.startswith("#"))
            open(f, "w", encoding="utf-8").write(head + G.dump(d))
    print(f"FIBO alignment written to {n_prod} contracts and {n_col} columns" + (" (dry run)" if a.dry_run else ""))


if __name__ == "__main__":
    main()

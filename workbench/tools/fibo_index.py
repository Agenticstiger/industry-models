#!/usr/bin/env python3
"""Index the FIBO Production quickstart (one Turtle file) into the class list the alignment needs.

Usage: fibo_index.py [--ttl qs.ttl] [--out fibo/classes_prod.json]
Records, per owl:Class: prefixed name, full IRI, rdfs:label, skos:definition and the ontology prefix.
Everything in the Production quickstart is Release maturity; classes outside it are flagged when the alignment cites them.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

PREFIX = re.compile(r'^@prefix\s+([A-Za-z0-9_-]+):\s*<([^>]+)>')
SUBJ = re.compile(r'^([A-Za-z0-9_-]+):([A-Za-z0-9_-]+)\s*$')
LABEL = re.compile(r'^\s*rdfs:label\s+"((?:[^"\\]|\\.)*)"')
DEFN = re.compile(r'^\s*skos:definition\s+"((?:[^"\\]|\\.)*)"')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ttl", default=os.path.join(L.SCRATCH, "qs.ttl"))
    ap.add_argument("--out", default=os.path.join(L.SCRATCH, "fibo", "classes_prod.json"))
    a = ap.parse_args()
    prefixes, out = {}, []
    cur = None
    for line in open(a.ttl, encoding="utf-8"):
        m = PREFIX.match(line)
        if m:
            prefixes[m.group(1)] = m.group(2)
            continue
        m = SUBJ.match(line)
        if m:
            cur = {"prefix": m.group(1), "name": m.group(2), "is_class": False, "label": "", "definition": ""}
            continue
        if cur is None:
            continue
        if re.match(r"^\s*a\s+owl:Class\s*[;.]", line):
            cur["is_class"] = True
        m = LABEL.match(line)
        if m and not cur["label"]:
            cur["label"] = m.group(1)
        m = DEFN.match(line)
        if m and not cur["definition"]:
            cur["definition"] = m.group(1)
        if line.strip() in (".", "") and cur.get("is_class"):
            base = prefixes.get(cur["prefix"], "")
            out.append({"qname": f"{cur['prefix']}:{cur['name']}", "iri": base + cur["name"],
                        "label": cur["label"] or cur["name"], "definition": cur["definition"][:300], "ns": cur["prefix"]})
            cur = None
        elif line.strip() == ".":
            cur = None
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(out, open(a.out, "w"), indent=1)
    ns = {}
    for c in out:
        ns[c["ns"]] = ns.get(c["ns"], 0) + 1
    print(f"indexed {len(out)} Production classes across {len(ns)} namespaces; "
          f"fibo-* {sum(v for k, v in ns.items() if k.startswith('fibo'))}, cmns-* {sum(v for k, v in ns.items() if k.startswith('cmns'))}, "
          f"lcc-* {sum(v for k, v in ns.items() if k.startswith('lcc'))}")


if __name__ == "__main__":
    main()

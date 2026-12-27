#!/usr/bin/env python3
"""Statistical quality review of authored specs (spot outliers without reading all of them).

Usage: review_specs.py SPEC_DIR [--chunk S1a]
"""
import argparse
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

GENERIC = re.compile(r"^(name|value|data|description|type|status|code|id|flag|info|details?)$")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec_dir")
    ap.add_argument("--chunk", default="")
    a = ap.parse_args()
    specs = L.load_specs(a.spec_dir)
    if a.chunk:
        import json
        ids = {r["id"] for r in json.load(open(os.path.join(L.SCRATCH, "spec-in", a.chunk + ".json")))}
        specs = {k: v for k, v in specs.items() if k in ids}
    tax = L.by_id(L.load_taxonomy())
    n = len(specs)
    print(f"specs reviewed: {n}")
    if not n:
        return

    def dist(key, f=lambda s: s):
        c = collections.Counter(f(s[key]) if isinstance(key, str) else f(s) for s in specs.values())
        return dict(sorted(c.items(), key=lambda kv: -kv[1]))

    print("kind      :", dist("kind"))
    print("latency   :", dist("latency"))
    print("class     :", dist("class"))
    print("ai        :", dist("ai"))
    print("juris     :", dist("juris"))
    print("xborder   :", dist("xborder"))
    print("retention :", dist("retention"))
    ncols = [len(s["cols"]) for s in specs.values()]
    print(f"columns/product: min {min(ncols)} / mean {sum(ncols) / n:.1f} / max {max(ncols)}")
    rules = [sum(1 for c in s["cols"] if len(c) == 7) for s in specs.values()]
    print(f"rules/product  : min {min(rules)} / mean {sum(rules) / n:.1f} / max {max(rules)}")
    meas = [sum(1 for c in s["cols"] if str(c[3]).startswith("measure:")) for s in specs.values()]
    print(f"measures/prod. : zero-measure products {sum(1 for m in meas if m == 0)} / mean {sum(meas) / n:.1f}")
    pii = [sum(1 for c in s["cols"] if c[4] == "pii") for s in specs.values()]
    print(f"pii columns    : products with pii {sum(1 for p in pii if p)} / total pii cols {sum(pii)}")
    print("sensitivity    :", dict(collections.Counter(c[4] for s in specs.values() for c in s["cols"]).most_common()))
    print("types          :", dict(collections.Counter(re.sub(r'\(.*', '', c[1]) for s in specs.values() for c in s["cols"]).most_common()))
    print("roles          :", dict(collections.Counter(re.sub(r':.*', ':*', c[3]) for s in specs.values() for c in s["cols"]).most_common()))
    print("subdomains     :", dist("subdomain"))
    print("regs (top)     :", dict(collections.Counter(r for s in specs.values() for r in s["regs"]).most_common(15)))

    print("\nOUTLIER CHECKS")
    flags = []
    for pid, s in sorted(specs.items()):
        t = tax[pid]
        # subdomain vs section
        if s["subdomain"] not in L.SUBDOMAINS[t["section_no"]]:
            flags.append(f"{pid}: subdomain '{s['subdomain']}' is outside section {t['section_no']}'s list")
        if any(GENERIC.match(c[0]) for c in s["cols"]):
            flags.append(f"{pid}: generic column name(s) {[c[0] for c in s['cols'] if GENERIC.match(c[0])]}")
        if s["ai"] == "open" and s["class"] not in ("public", "internal"):
            flags.append(f"{pid}: ai open with class {s['class']}")
        if t["layer"] == "gold" and meas[list(specs).index(pid)] == 0 and t["section_no"] in (6, 7):
            flags.append(f"{pid}: gold risk/regulatory product with no measure columns")
        if s["kind"] in ("stream", "time_series") and s["latency"] == "periodic":
            flags.append(f"{pid}: {s['kind']} with periodic latency")
        if s["juris"] != "EU":
            flags.append(f"{pid}: juris {s['juris']} ({t['name']}) - confirm")
        if s.get("note"):
            flags.append(f"{pid}: NOTE - {s['note']}")
        # column-name reuse sanity: shared keys must keep type
        for c in s["cols"]:
            if c[0] in ("currency_code", "country_code") and c[1] != "STRING":
                flags.append(f"{pid}: {c[0]} should be STRING")
            if c[0] == "lei" and c[1] != "STRING":
                flags.append(f"{pid}: lei should be STRING")
    for f in flags:
        print(" -", f)
    print(f"{len(flags)} flags")


if __name__ == "__main__":
    main()

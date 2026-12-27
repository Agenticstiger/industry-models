#!/usr/bin/env python3
"""Apply documented corrections to authored specs, in place, and log every change.

Each rule: (ids, field, new_value, reason). Existing value is recorded as 'from'.
Usage: curate_specs.py SPEC_DIR LOG.json
"""
import glob
import json
import os
import runpy
import sys

RULES = []


def rule(ids, field, value, reason):
    RULES.append((ids, field, value, reason))


def rng(a, b):
    return [f"DP{n:03d}" for n in range(a, b + 1)]


# --- cross-border flags: only genuine movement OUTSIDE the declared jurisdiction ---------------
rule(rng(439, 446), "xborder", False,
     "ECB statistical reporting (IReF, AnaCredit, SHS) moves data between EU member states; the EU jurisdiction already spans them, so no cross-border transfer outside the jurisdiction.")
rule(["DP458"], "xborder", False,
     "EMIR reports go to EU-domiciled trade repositories, inside the EU jurisdiction.")

# additional rules are appended by the review pass (see bottom of file)
EXTRA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "curate_extra.py")
if os.path.exists(EXTRA):
    runpy.run_path(EXTRA, init_globals={"rule": rule, "rng": rng})  # local, author-controlled rule additions; no exec of a read string


def main():
    spec_dir, log_path = sys.argv[1], sys.argv[2]
    changes = []
    for f in sorted(glob.glob(os.path.join(spec_dir, "*.json"))):
        data = json.load(open(f))
        dirty = False
        for s in data:
            for ids, field, value, reason in RULES:
                if s["id"] in ids and s.get(field) != value:
                    changes.append({"id": s["id"], "field": field, "from": s.get(field), "to": value, "reason": reason})
                    s[field] = value
                    dirty = True
        if dirty:
            json.dump(data, open(f, "w"), indent=1)
    json.dump(changes, open(log_path, "w"), indent=1)
    print(f"{len(changes)} corrections applied ->", log_path)
    for c in changes:
        print(f"  {c['id']} {c['field']}: {c['from']} -> {c['to']}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Normalise the validation rule of standard-identifier columns to one canonical pattern across the whole catalogue.

Usage: apply_canon.py [--apply] [--keep DP021:currency_code,...]
Dry run by default: lists every divergence. --apply rewrites rev-out/DPxxx.json (originals backed up to rev-out-backup/).
Only columns whose NAME is exactly a canonical identifier and whose current rule is a regex are touched; examples are re-checked afterwards.
"""
import argparse
import glob
import json
import os
import re
import shutil
import sys

S = os.environ.get("FS_SCRATCH") or sys.exit("set FS_SCRATCH to your scratch directory (no shared default under /tmp)")
CANON = {
    "bic": r"^[A-Z0-9]{4}[A-Z]{2}[A-Z0-9]{2}([A-Z0-9]{3})?$",
    "lei": r"^[A-Z0-9]{18}[0-9]{2}$",
    "isin": r"^[A-Z]{2}[A-Z0-9]{9}[0-9]$",
    "venue_mic": r"^[A-Z0-9]{4}$",
    "mic": r"^[A-Z0-9]{4}$",
    "iban": r"^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$",
    "currency_code": r"^[A-Z]{3}$",
    "country_code": r"^[A-Z]{2}$",
    "uetr": r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--keep", default="DP021:currency_code")
    a = ap.parse_args()
    keep = set(filter(None, a.keep.split(",")))
    changed, log = 0, []
    for f in sorted(glob.glob(f"{S}/rev-out/DP*.json")):
        d = json.load(open(f))
        o = d[0]
        pid = o["id"]
        dirty = False
        for r in o["spec"]["cols"]:
            name = r[0]
            if name not in CANON or f"{pid}:{name}" in keep:
                continue
            want = "regex:" + CANON[name]
            cur = r[6] if len(r) > 6 else ""
            if cur.startswith("enum:") or cur.startswith("range:"):
                continue
            if cur == want:
                continue
            ex = o["cols"][name]["ex"]
            cand = ex.replace(" ", "") if name == "iban" else ex  # IBANs are stored compact; spaces are a print format
            ok = re.match(CANON[name], cand) is not None
            log.append({"id": pid, "col": name, "was": cur or "(none)", "now": want, "example": ex, "example_fits": ok})
            if a.apply and ok:
                if cand != ex:
                    o["cols"][name]["ex"] = cand
                if len(r) > 6:
                    r[6] = want
                else:
                    r.append(want)
                dirty = True
        if dirty:
            os.makedirs(f"{S}/rev-out-backup", exist_ok=True)
            shutil.copyfile(f, f"{S}/rev-out-backup/{pid}.json")
            json.dump(d, open(f, "w"), indent=1)
            changed += 1
    for e in log:
        print(f"{e['id']:6s} {e['col']:14s} {e['was'][:60]:60s} -> {e['now'][:50]}  example {'ok' if e['example_fits'] else 'DOES NOT FIT: ' + e['example']}")
    print(f"{len(log)} divergences; {changed} files rewritten" if a.apply else f"{len(log)} divergences (dry run)")


if __name__ == "__main__":
    main()

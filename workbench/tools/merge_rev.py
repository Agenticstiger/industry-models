#!/usr/bin/env python3
"""Merge the per-product review outputs (rev-out/DPxxx.json) into the enrichment directory the generator reads.

Usage: merge_rev.py [--out enrich] [--allow-partial]
- every output is re-checked with enrich_check against its chunk input (pilots use rev-in/RP*.json);
- writes enrich/<layer-section>.json arrays (one file per taxonomy section) and enrich/_manifest.json;
- refuses to write if any product is missing or failing unless --allow-partial.
"""
import argparse
import collections
import json
import os
import subprocess
import sys

S = os.environ.get("FS_SCRATCH") or sys.exit("set FS_SCRATCH to your scratch directory (no shared default under /tmp)")
sys.path.insert(0, S + "/tools")
import fslib as L  # noqa: E402

PY = sys.executable
PILOT_IN = {"DP247": "RP2", "DP361": "RP4"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=S + "/enrich")
    ap.add_argument("--allow-partial", action="store_true")
    a = ap.parse_args()
    chunks = json.load(open(f"{S}/rev-chunks.json"))
    chunk_of = {pid: n for n, ids in chunks.items() for pid in ids}
    # products added after the review (the taxonomy-review additions) are authored in add-out against add-in
    add_chunks = json.load(open(f"{S}/add-chunks.json")) if os.path.exists(f"{S}/add-chunks.json") else {}
    add_chunk_of = {pid: n for n, ids in add_chunks.items() for pid in ids}
    taxo = L.load_taxonomy()
    by_sec = collections.defaultdict(list)
    missing, failing = [], {}
    for t in taxo:
        pid = t["id"]
        if pid in add_chunk_of:
            f, inp = f"{S}/add-out/{pid}.json", f"{S}/add-in/{add_chunk_of[pid]}.json"
        else:
            f = f"{S}/rev-out/{pid}.json"
            inp = f"{S}/rev-in/{chunk_of[pid]}.json" if pid in chunk_of else f"{S}/rev-in/{PILOT_IN[pid]}.json"
        if not os.path.exists(f):
            missing.append(pid)
            continue
        r = subprocess.run([PY, f"{S}/tools/enrich_check.py", f, "--in", inp, "--only", pid], capture_output=True, text=True)
        if r.returncode != 0:
            failing[pid] = r.stdout.strip().splitlines()[:4]
            continue
        by_sec[t["section_no"]].append(json.load(open(f))[0])
    print(f"merged {sum(len(v) for v in by_sec.values())} products; missing {len(missing)}; failing {len(failing)}")
    for k, v in list(failing.items())[:15]:
        print("  FAIL", k, v)
    if (missing or failing) and not a.allow_partial:
        print("refusing to write (use --allow-partial)")
        return 1
    os.makedirs(a.out, exist_ok=True)
    for fn in os.listdir(a.out):
        if fn.endswith(".json"):
            os.remove(os.path.join(a.out, fn))
    for sec, items in by_sec.items():
        json.dump(items, open(f"{a.out}/section{sec}.json", "w"), indent=1)
    json.dump({"missing": missing, "failing": sorted(failing)}, open(f"{a.out}/_manifest.json.txt", "w"))
    return 0


if __name__ == "__main__":
    sys.exit(main())

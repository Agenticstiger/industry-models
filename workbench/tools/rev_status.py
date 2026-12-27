#!/usr/bin/env python3
"""Progress of the review program: which products have a passing per-product output, which chunks are complete.

Usage: rev_status.py [--check]   (--check re-runs the checker on every output file; slower but authoritative)
Prints a compact summary plus the list of incomplete chunks (for relaunching stalled agents).
"""
import argparse
import json
import os
import subprocess
import sys

S = os.environ.get("FS_SCRATCH") or sys.exit("set FS_SCRATCH to your scratch directory (no shared default under /tmp)")
PY = sys.executable


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    chunks = json.load(open(f"{S}/rev-chunks.json"))
    done, bad, missing = set(), {}, set()
    for name, ids in chunks.items():
        for pid in ids:
            f = f"{S}/rev-out/{pid}.json"
            if not os.path.exists(f):
                missing.add(pid)
                continue
            if a.check:
                r = subprocess.run([PY, f"{S}/tools/enrich_check.py", f, "--in", f"{S}/rev-in/{name}.json", "--only", pid], capture_output=True, text=True)
                if r.returncode != 0:
                    bad[pid] = r.stdout.strip().splitlines()[:3]
                    continue
            done.add(pid)
    total = sum(len(v) for v in chunks.values())
    incomplete = {n: [p for p in ids if p not in done] for n, ids in chunks.items() if any(p not in done for p in ids)}
    print(f"products with output: {len(done)} / {total} (+2 pilots)   missing: {len(missing)}   failing checker: {len(bad)}")
    print(f"chunks complete: {len(chunks) - len(incomplete)} / {len(chunks)}")
    if bad:
        for k, v in list(bad.items())[:10]:
            print("  BAD", k, v)
    lo = sorted(incomplete)
    print("incomplete chunks:", ", ".join(f"{n}({len(incomplete[n])})" for n in lo[:60]) + (" ..." if len(lo) > 60 else ""))


if __name__ == "__main__":
    main()

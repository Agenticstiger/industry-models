#!/usr/bin/env python3
"""Run `fluid validate <file>` (the Forge loop gate) over every contract under a root.

Usage:
  validate_all.py ROOT --log LOG.jsonl [--strict] [--jobs 8] [--only DP001,DP002] [--attempt N]
Each record: id, path, attempt, mode, exit_code, valid, warnings[], errors[], seconds, raw (on failure).
"""
import argparse
import concurrent.futures as cf
import glob
import json
import os
import re
import subprocess
import sys
import time

SCRATCH = os.environ.get("FS_SCRATCH") or sys.exit("set FS_SCRATCH to your scratch directory (no shared default under /tmp)")
FLUID = SCRATCH + "/forge-venv/bin/fluid"
NOISE = re.compile(r"NotOpenSSL|warnings\.warn|model catalog|^Metric:|^Starting validate|^Completed validate")


def parse(out):
    lines = [l for l in out.splitlines() if not NOISE.search(l)]
    text = "\n".join(lines)
    valid = "Valid FLUID contract" in text
    warnings, errors, cur = [], [], None
    buf = []
    for l in lines:
        if l.strip().startswith("Validation Errors:"):
            cur = errors
            continue
        if l.strip().startswith("Validation Warnings:"):
            cur = warnings
            continue
        if re.match(r"^\s*=+\s*$", l):
            continue
        if cur is not None:
            m = re.match(r"^\s*\d+\.\s+(.*)$", l)
            if m:
                cur.append(m.group(1).strip())
            elif l.strip() and cur:
                cur[-1] += " " + l.strip()
    return valid, warnings, errors, text


def run_one(path, strict, attempt):
    cmd = [FLUID, "validate", path]
    if strict:
        cmd.append("--strict")
    env = dict(os.environ, PYTHONWARNINGS="ignore")
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=120)
    dt = time.time() - t0
    valid, warnings, errors, text = parse(p.stdout + "\n" + p.stderr)
    m = re.search(r"/(dp\d{3})_", path)
    rec = {
        "id": m.group(1).upper() if m else os.path.basename(path),
        "path": path, "attempt": attempt, "mode": "strict" if strict else "default",
        "exit_code": p.returncode, "valid": valid and p.returncode == 0,
        "warnings": warnings, "errors": errors, "seconds": round(dt, 2),
    }
    if p.returncode != 0 or errors:
        rec["raw"] = text[-3000:]
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--log", required=True)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--only", default="")
    ap.add_argument("--attempt", type=int, default=1)
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(args.root, "financial-services", "*", "*.fluid.yaml")))
    if args.only:
        want = {x.lower() for x in args.only.split(",")}
        files = [f for f in files if re.search(r"/(dp\d{3})_", f).group(1) in want]
    recs = []
    t0 = time.time()
    with cf.ThreadPoolExecutor(max_workers=args.jobs) as ex, open(args.log, "a") as log:
        futs = {ex.submit(run_one, f, args.strict, args.attempt): f for f in files}
        for i, fu in enumerate(cf.as_completed(futs), 1):
            r = fu.result()
            recs.append(r)
            log.write(json.dumps(r) + "\n")
            log.flush()
            if i % 50 == 0:
                print(f"  ... {i}/{len(files)} validated", flush=True)
    recs.sort(key=lambda r: r["id"])
    ok = [r for r in recs if r["valid"]]
    warn = [r for r in ok if r["warnings"]]
    bad = [r for r in recs if not r["valid"]]
    mode = "strict" if args.strict else "default"
    print(f"[{mode}] {len(recs)} files in {time.time() - t0:.1f}s: {len(ok)} valid "
          f"({len(ok) - len(warn)} clean, {len(warn)} with warnings), {len(bad)} failed")
    for r in bad:
        print(f"  FAIL {r['id']} {os.path.basename(r['path'])}")
        for e in (r["errors"] or [r.get("raw", "")[-600:]])[:6]:
            print("      -", e[:400])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

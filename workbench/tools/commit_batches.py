#!/usr/bin/env python3
"""Commit validated contracts to the local repo in (section x layer) batches (Step 5 of the prompt).

Usage: commit_batches.py --log FINAL_VALIDATION.jsonl [--dry-run]
Only contracts whose latest default-mode validation record is valid are committed.
"""
import argparse
import collections
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

TRAILER = "Co-Authored-By: AI agent <noreply@example.invalid>"
DOMAIN_PHRASE = {
    1: "reference data", 2: "open banking and retail channels", 3: "payments and cash management",
    4: "capital markets and trading", 5: "securities finance and collateral",
    6: "risk and data governance", 7: "regulatory reporting and financial control",
}
LAYER_PHRASE = {"bronze": "source-aligned", "silver": "domain-aggregated", "gold": "consumer-aligned"}


def git(*args, input_=None):
    r = subprocess.run(["git", "-C", L.REPO, *args], capture_output=True, text=True, input=input_)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    latest = {}
    for line in open(a.log):
        r = json.loads(line)
        if r["mode"] == "default":
            latest[r["id"]] = r  # later records override earlier attempts
    tax = L.load_taxonomy()
    batches = collections.OrderedDict()
    skipped = []
    for t in tax:
        rec = latest.get(t["id"])
        if not rec or not rec["valid"]:
            skipped.append(t["id"])
            continue
        batches.setdefault((t["section_no"], t["layer"]), []).append(t)
    n_commits = 0
    for (sn, layer), items in batches.items():
        first, last = items[0]["id"], items[-1]["id"]
        n = len(items)
        subject = f"feat(fs-{layer}): add {n} validated {DOMAIN_PHRASE[sn]} {LAYER_PHRASE[layer]} data products"
        body = (
            f"Taxonomy section {sn}: {items[0]['section']} ({first}-{last} range, tier "
            f"{items[0]['tier']} -> {layer}).\n"
            f"Each contract passed `fluid validate` (data-product-forge 0.8.0, schema v0.7.2) before commit: "
            f"{n}/{n} passed.\n\n"
            + "\n".join(f"- {t['id']} {t['name']}" for t in items)
        )
        msg = f"{subject}\n\n{body}\n\n{TRAILER}\n"
        if a.dry_run:
            print(f"[dry-run] {subject}")
            continue
        paths = [t["relpath"] for t in items]
        git("add", "--", *paths)
        git("commit", "-q", "-F", "-", input_=msg)
        n_commits += 1
        print(f"committed: {subject}")
    if skipped:
        print(f"NOT committed (no passing validation record): {skipped}")
    print(f"{n_commits} commits created" if not a.dry_run else "dry run complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())

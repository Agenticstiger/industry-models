#!/usr/bin/env python3
"""Publish the v2 build into the repository in validated batches.

Usage: commit_v2.py --gen GEN_DIR --extras repo-extras --log vlog.jsonl [--dry-run] [--only infra,contracts,semantic,docs]

Order: (1) infra: CI workflow, governance gate, tools, pre-commit hook; (2) contracts in (section x layer) batches, each staged file
validated by the pre-commit hook (`fluid validate`); (3) the enterprise semantic model; (4) documentation (READMEs, catalogue, review log).
Only files whose latest default-mode validation record is valid are committed.
"""
import argparse
import collections
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

TRAILER = "Co-Authored-By: AI agent <noreply@example.invalid>"
DOMAIN_PHRASE = {8: "lending and credit", 9: "wealth, asset management and insurance", 10: "treasury, ALM and capital",
                 11: "financial crime, conduct and the customer lifecycle", 12: "cards and merchant acquiring",
                 13: "post-trade, clearing and settlement", 14: "ESG, sustainable finance and climate",
                 1: "reference data", 2: "open banking and retail channels", 3: "payments and cash management", 4: "capital markets and trading",
                 5: "securities finance and collateral", 6: "risk and data governance", 7: "regulatory reporting and financial control"}
LAYER_PHRASE = {"bronze": "source-aligned", "silver": "domain-aggregated", "gold": "consumer-aligned"}


def git(*args, input_=None, check=True):
    env = dict(os.environ, PATH=(os.environ["FLUID_VENV_BIN"] + os.pathsep if os.environ.get("FLUID_VENV_BIN") else "") + os.environ.get("PATH", ""))
    r = subprocess.run(["git", "-C", L.REPO, *args], capture_output=True, text=True, input=input_, env=env)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed:\n{r.stdout}\n{r.stderr}")
    return r.stdout


def commit(paths, subject, body=""):
    git("add", "--", *paths)
    if not git("diff", "--cached", "--name-only").strip():
        print(f"nothing to commit: {subject}")
        return False
    git("commit", "-q", "-F", "-", input_=f"{subject}\n\n{body}\n\n{TRAILER}\n" if body else f"{subject}\n\n{TRAILER}\n")
    print(f"committed: {subject}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", required=True)
    ap.add_argument("--extras", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default="infra,contracts,semantic,docs")
    ap.add_argument("--ids", default="", help="file with one product id per line: restrict the contracts stage to these")
    ap.add_argument("--ossie-from-repo", action="store_true", help="semantic stage: regenerate the Ossie model from the contracts now in the repository (matches what CI checks)")
    a = ap.parse_args()
    stages = set(a.only.split(","))
    latest = {}
    for line in open(a.log):
        r = json.loads(line)
        latest[r["id"]] = r
    tax = L.load_taxonomy()
    if a.ids:
        keep = {l.strip() for l in open(a.ids) if l.strip()}
        tax = [t for t in tax if t["id"] in keep]

    if "infra" in stages:
        for rel in (".github", ".githooks", "tools"):
            src, dst = os.path.join(a.extras, rel), os.path.join(L.REPO, rel)
            if not a.dry_run:
                if os.path.exists(dst):
                    shutil.rmtree(dst)
                shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
        if not a.dry_run:
            shutil.copyfile(os.path.join(a.extras, ".gitignore"), os.path.join(L.REPO, ".gitignore"))
        if not a.dry_run:
            os.chmod(os.path.join(L.REPO, ".githooks", "pre-commit"), 0o755)
            git("config", "core.hooksPath", ".githooks")
            commit([".github", ".githooks", "tools", ".gitignore"], "chore(ci): validate every contract with the FLUID Forge CLI on each commit",
                   "Adds the GitHub Actions workflow (fluid validate on every contract, governance-policy gate, semantic-model checks),\n"
                   "the pre-commit hook that runs `fluid validate` on every staged contract, and the Ossie export and semantic-integrity tools.")

    if "contracts" in stages:
        batches = collections.OrderedDict()
        skipped = []
        for t in tax:
            rec = latest.get(t["id"])
            if not rec or not rec["valid"]:
                skipped.append(t["id"])
                continue
            batches.setdefault((t["section_no"], t["layer"]), []).append(t)
        def same(a_, b_):
            return os.path.exists(b_) and open(a_, "rb").read() == open(b_, "rb").read()

        for (sn, layer), items in batches.items():
            items = [t for t in items if not same(os.path.join(a.gen, t["relpath"]), os.path.join(L.REPO, t["relpath"]))]
            if not items:
                continue
            n = len(items)
            subject = f"feat(fs-{layer}): expert-reviewed, OSI-aligned contracts for {DOMAIN_PHRASE[sn]} ({n} {LAYER_PHRASE[layer]} data products)"
            body = (f"Taxonomy section {sn}: {items[0]['section']} ({items[0]['id']}-{items[-1]['id']}, tier {items[0]['tier']} -> {layer}).\n"
                    "Each contract was corrected by the expert review, carries business definitions and example values for every column, an Open Semantic Interchange\n"
                    f"(Apache Ossie) aligned semantic model, references and lineage, and passed `fluid validate` (data-product-forge 0.8.0, schema v0.7.2): {n}/{n} passed.\n\n"
                    + "\n".join(f"- {t['id']} {t['name']}" for t in items))
            if a.dry_run:
                print("[dry-run]", subject)
                continue
            for t in items:
                dst = os.path.join(L.REPO, t["relpath"])
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copyfile(os.path.join(a.gen, t["relpath"]), dst)
            commit([t["relpath"] for t in items], subject, body)
        if skipped:
            print("NOT committed (no passing validation record):", skipped)

    if "semantic" in stages and not a.dry_run:
        rel = "financial-services/semantic-models/financial-services.ossie.yaml"
        os.makedirs(os.path.join(L.REPO, os.path.dirname(rel)), exist_ok=True)
        if a.ossie_from_repo:
            wb = os.path.join(L.REPO, "workbench", "osi")
            r = subprocess.run([sys.executable, os.path.join(L.REPO, "tools", "export_ossie.py"), "--root", L.REPO, "--out", os.path.join(L.REPO, rel), "--per-contract",
                                "--validator", os.path.join(wb, "ossie_validate39.py"), "--schema", os.path.join(wb, "apache_ossie__core-spec_ossie-schema.json")],
                               capture_output=True, text=True)
            print(r.stdout[-600:], r.stderr[-600:])
            if r.returncode != 0:
                raise RuntimeError("export_ossie failed")
        else:
            shutil.copyfile(os.path.join(a.gen, rel), os.path.join(L.REPO, rel))
        commit([rel], "feat(fs-semantic): enterprise Open Semantic Interchange (Apache Ossie) model for all data products",
               "One Ossie 0.2.0.dev0 semantic model generated from the contracts: datasets, fields, key-checked relationships and metrics.\n"
               "Validated with the official Ossie validator; CI regenerates and diffs it on every push.")

    if "docs" in stages and not a.dry_run:
        docs = ["README.md", "financial-services/README.md", "financial-services/REVIEW-LOG.md", "financial-services/catalogue.csv",
                "financial-services/semantic-models/README.md"] + [f"financial-services/{l}/README.md" for l in ("bronze", "silver", "gold")]
        for rel in docs:
            shutil.copyfile(os.path.join(a.gen, rel), os.path.join(L.REPO, rel))
        commit(docs, "docs: client-ready README, catalogue, layer guides, semantic-model guide and expert review log")
    return 0


if __name__ == "__main__":
    sys.exit(main())

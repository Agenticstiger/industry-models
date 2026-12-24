#!/usr/bin/env python3
"""Write authored use cases (<workdir>/repo_authoring/batch*.json) as fluid.dev/optimizer/v2 YAML in the house style.

Usage: emit_usecases.py --workdir workbench/<pack>/usecases --repo . --pack <pack> [--dry-run | --check]

Problem text comes from the authoring item (or problems*.json rewrites), else from the research (merged/library.json).
Product names come from the pack catalogue, so they always match what tools/check_packs.py expects. Each file gets a
second header comment naming its sector, area and evidence tier. It refuses to overwrite a hand-written file (one
without that comment). --check compares what it would write with the files on disk and exits 1 on any difference.
"""
import argparse, csv, glob, json, os, re, sys, textwrap

ap = argparse.ArgumentParser()
ap.add_argument("--workdir", required=True)
ap.add_argument("--repo", required=True)
ap.add_argument("--pack", required=True)
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--check", action="store_true")
A = ap.parse_args()
HERE = os.path.abspath(A.workdir)
repo, PACK = os.path.abspath(A.repo), A.pack
dry = A.dry_run or A.check
lib = json.load(open(os.path.join(HERE, "merged", "library.json")))
U = {u["slug"]: u for u in lib["use_cases"]}
SEG, DOM = lib["segments"], lib["domains"]
CURRENCY = lib.get("currency", "EUR")  # the value-model currency, from industry.yaml `currency` via build_library_data.py
cat = {r["id"]: r["name"] for r in csv.DictReader(open(os.path.join(repo, PACK, "catalogue.csv"), encoding="utf-8"))}
PLAIN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ,.()/&+'’\-]*$")


def q(s):
    s = str(s)
    if PLAIN.match(s) and not re.search(r":\s|\s#|^(yes|no|true|false|null|on|off)$", s, re.I) and not s.endswith(":"):
        return s
    return "'" + s.replace("'", "''") + "'"


def num(x):
    if isinstance(x, bool):
        raise ValueError("boolean where a number was expected")
    if isinstance(x, int) or (isinstance(x, float) and x.is_integer() and abs(x) >= 1):
        return str(int(x))
    s = f"{x:.8f}".rstrip("0").rstrip(".")
    return s


def block(text, indent):
    pad = " " * indent
    lines = textwrap.wrap(" ".join(str(text).split()), width=104 - indent, break_long_words=False, break_on_hyphens=False)
    return ">-\n" + "\n".join(pad + l for l in lines)


def emit(slug, a):
    r = U[slug]
    name = a["name"]
    out = [f"# {name}",
           f"# Business type: {SEG[r['segment']][0]}. Domain: {DOM[r['domain']][0]}. Evidence tier {r['tier']} (score {r['evidence']:.1f});"
           f" dated drivers and sources in {PACK}/use-case-research/.",
           "apiVersion: fluid.dev/optimizer/v2", "kind: UseCase", "metadata:", f"  slug: {slug}", f"  name: {q(name)}",
           f"  function: {a['fn']}", "spec:", f"  sponsor: {q(a['sponsor'])}",
           f"  problem: {block(a.get('problem') or r['problem'], 4)}", f"  businessContext: {block(a['ctx'], 4)}", "  dataProducts:"]
    for ref, crit, role in a["dps"]:
        out += [f"  - ref: {ref}", f"    name: {q(cat[ref])}", f"    role: {q(role)}", f"    criticality: {crit}"]
    out.append("  metrics:")
    for mname, prod, metric, unit, direction in a["metrics"]:
        out += [f"  - name: {q(mname)}", f"    from: {{product: {prod}, metric: {metric}}}", f"    unit: {q(unit)}", f"    direction: {direction}"]
    vtype, horizon, conf, drivers, formula = a["value"]
    out += ["  value:", f"    type: {vtype}", f"    currency: {CURRENCY}", f"    horizonMonths: {horizon}", f"    confidence: {num(conf)}", "    drivers:"]
    for d in drivers:
        out += [f"    - id: {d[0]}", f"      label: {q(d[1])}", f"      unit: {q(d[2])}"]
        if isinstance(d[3], list):
            lo, li, hi = d[3]
            out += [f"      typical: {{low: {num(lo)}, likely: {num(li)}, high: {num(hi)}}}", f"      basisType: {d[4]}", f"      basis: {block(d[5], 8)}"]
        else:
            out.append(f"      example: {num(d[3])}")
    out.append(f"    formula: {block(formula, 6)}" if len(formula) > 70 else f"    formula: {formula}")
    if a.get("regs"):
        out.append("  regulations:")
        out += [f"  - {q(x)}" for x in a["regs"]]
    out += ["import:", "  initialStage: idea", ""]
    return "\n".join(out)


def main():
    authored = {}
    for f in sorted(glob.glob(os.path.join(HERE, "repo_authoring", "batch*.json"))):
        for slug, a in json.load(open(f)).items():
            if slug.startswith("_"):
                continue
            if slug in authored:
                raise SystemExit(f"{slug} authored twice")
            authored[slug] = a
    rewrites = {}
    for f in sorted(glob.glob(os.path.join(HERE, "repo_authoring", "problems*.json"))):
        rewrites.update(json.load(open(f)))
    for slug, a in authored.items():
        if not a.get("problem") and slug in rewrites:
            a["problem"] = rewrites[slug]
    written = []
    for slug, a in authored.items():
        if slug not in U:
            raise SystemExit(f"{slug} is not in the library")
        if U[slug]["existing"]:
            raise SystemExit(f"{slug} already exists in the repository; it is not a new use case")
        path = os.path.join(repo, PACK, "use-cases", a["fn"], f"{slug}.usecase.yaml")
        if os.path.exists(path) and not dry:
            existing = open(path).read()
            if "# Business type:" not in existing:
                raise SystemExit(f"refusing to overwrite a hand-written file: {path}")
        text = emit(slug, a)
        if A.check:
            if not os.path.exists(path) or open(path).read() != text:
                written.append(path)
            continue
        if not dry:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w").write(text)
        written.append(path)
    if A.check:
        print(f"{len(authored)} use cases compared; {len(written)} differ from the files on disk")
        for p in written[:10]:
            print("  DIFFERS", os.path.relpath(p, repo))
        sys.exit(1 if written else 0)
    print(f"{len(written)} use cases {'checked' if dry else 'written'}")


if __name__ == "__main__":
    main()

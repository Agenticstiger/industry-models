#!/usr/bin/env python3
"""Check use-case authoring batches before emit_usecases.py writes them (the per-item checker for Phase 6).

    python skills/industry-model-builder/scripts/check_usecase_batch.py --workdir workbench/<pack>/usecases \
        --repo . --pack <pack> workbench/<pack>/usecases/repo_authoring/batch07.json [more batch files]

For every use case in the batch it checks what tools/check_packs.py and the Command Centre importer will check later,
plus the house style in reference/06 section 8:
- the slug is in merged/library.json, is not an existing repository use case, and is authored once across all batches;
- `fn` is a slug (a warning when it differs from the lane's function: fn decides the folder);
- 3 to 6 `dps` rows [ref, required|optional, role], at least one required, every ref in the pack catalogue;
- every metric [name, product, metric, unit, up|down] names one of the use case's products and a metric that product's
  generated contract declares (packlib.product_metrics);
- the value model: a known type, horizon 6 to 36 months, confidence 0.3 to 0.8, at least one example driver, every
  driver used in the formula and every formula name a driver, low <= likely <= high, and a positive, ordered estimate;
- `problem` at most 35 words and in the third person; `ctx` two sentences; a sponsor role; regulations named.
In a horizontal pack (`kind: horizontal` in industry.yaml, found next to the workdir or given with --industry) a
universal use case's ctx carries a third, required "Industry nuance:" sentence (reference/11 section 6): it is not
counted, and the two sentences before it are (1.7.0, cyber-resilience: 52 false warnings).
Counting (1.7.0): every batch file is counted once, a file that cannot be read or that repeats a slug key is an error
with its own line, and the summary names the files read and the use cases authored in repo_authoring/, so a
multi-file run cannot silently undercount (the cyber run reported 95 for 100).
Exit code 1 on any error. Warnings (no regulations, long text) never fail.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import sys
from decimal import Decimal
from pathlib import Path

VTYPES = {"revenue", "cost_saving", "risk_reduction", "productivity"}
BASIS = {"assumption", "published", "observed"}
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FIRST_PERSON = re.compile(r"\b(we|our|us|i)\b", re.I)
NUANCE = re.compile(r"\bIndustry nuance:")


def is_horizontal(industry: str, workdir: str, repo: Path, pack: str) -> bool:
    """True when the pack's industry.yaml says `kind: horizontal` (--industry, else beside the workdir or in the pack)."""
    cands = [industry] if industry else [os.path.join(workdir, "..", "industry.yaml"), str(repo / pack / "industry.yaml"),
                                         str(repo / "workbench" / pack / "industry.yaml")]
    for f in cands:
        if f and os.path.exists(f):
            return bool(re.search(r"^kind:\s*['\"]?horizontal\b", open(f, encoding="utf-8").read(), re.M))
    return False


def load_batch(path: str):
    """A batch file as a dict, refusing a slug key written twice (json.load would keep only the last one)."""
    dup = []

    def pairs(kv):
        seen = set()
        for k, _ in kv:
            if k in seen:
                dup.append(k)
            seen.add(k)
        return dict(kv)
    return json.load(open(path, encoding="utf-8"), object_pairs_hook=pairs), dup


def sentences(text: str) -> int:
    return len([s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pack", required=True)
    ap.add_argument("--products", action="append", default=[],
                    help="product definition folders (DPnnn.json); used for products whose contract is not generated yet")
    ap.add_argument("--industry", default="", help="industry.yaml (default: beside the workdir); a horizontal allows the nuance sentence")
    ap.add_argument("batches", nargs="+")
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    sys.path.insert(0, str(repo / "tools"))
    import packlib  # noqa: E402

    pack = repo / a.pack
    horizontal = is_horizontal(a.industry, a.workdir, repo, a.pack)
    lib = json.load(open(os.path.join(a.workdir, "merged", "library.json"), encoding="utf-8"))
    U = {u["slug"]: u for u in lib["use_cases"]}
    # a new pack has no catalogue until the generator runs: the definitions (--products) stand in for it
    cat_file = pack / "catalogue.csv"
    cat = {r["id"]: r for r in csv.DictReader(open(cat_file, encoding="utf-8"))} if cat_file.exists() else {}
    spec = {}  # definitions not yet generated into contracts (later folders win)
    for d in a.products:
        for f in sorted(Path(d).glob("DP[0-9][0-9][0-9].json")):
            try:
                spec[f.stem] = json.loads(f.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                pass
    for ref, x in spec.items():
        cat.setdefault(ref, {"id": ref, "name": x.get("name", "")})
    metrics_cache: dict = {}

    def metrics_of(ref: str) -> set:
        if ref not in metrics_cache:
            if ref in spec:  # the definition is newer than any generated contract
                have = {m.get("name") for m in spec[ref].get("metrics") or []}
            else:
                have = set(packlib.product_metrics(pack, ref)) if pack.exists() else set()
            metrics_cache[ref] = have
        return metrics_cache[ref]

    # authored-once across every batch in the workdir, not only the ones being checked
    seen: dict = {}
    authored = 0
    for f in sorted(glob.glob(os.path.join(a.workdir, "repo_authoring", "batch*.json"))):
        try:
            for slug in load_batch(f)[0]:
                if not slug.startswith("_"):
                    seen.setdefault(slug, []).append(os.path.basename(f))
                    authored += 1
        except (OSError, json.JSONDecodeError):
            pass
    nerr = nwarn = n = 0
    files_read, files_bad = 0, []
    done = set()
    for bf in a.batches:
        key = os.path.realpath(bf)
        if key in done:  # the same file named twice (overlapping globs) is checked once
            continue
        done.add(key)
        try:
            batch, dup = load_batch(bf)
        except (OSError, json.JSONDecodeError) as e:
            print(f"FAIL file {bf}: cannot be read ({e}); its use cases are not counted")
            files_bad.append(os.path.basename(bf))
            continue
        if not isinstance(batch, dict):
            print(f"FAIL file {bf}: a batch is a JSON object of slug -> use case")
            files_bad.append(os.path.basename(bf))
            continue
        files_read += 1
        if dup:
            print(f"FAIL file {bf}: slug keys written twice (only the last copy is read): {', '.join(sorted(set(dup)))}")
            files_bad.append(os.path.basename(bf))
        for slug, x in batch.items():
            if slug.startswith("_"):
                continue
            n += 1
            E, W = [], []
            u = U.get(slug)
            if not u:
                E.append("slug is not in merged/library.json")
            elif u.get("existing"):
                E.append("already a repository use case: do not author it")
            if len(seen.get(slug, [])) > 1:
                E.append(f"authored in more than one batch: {', '.join(seen[slug])}")
            for k in ("name", "fn", "sponsor", "ctx", "dps", "metrics", "value", "problem"):
                if not x.get(k):
                    E.append(f"missing '{k}'")
            if E:
                print(f"FAIL {slug}")
                for m in E:
                    print(f"    error: {m}")
                nerr += 1
                continue
            folder = (u.get("repo_path") or "").split("/")[0]
            if not SLUG.match(x["fn"]):
                E.append(f"fn '{x['fn']}' must be a slug")
            elif folder and x["fn"] != folder:
                W.append(f"fn '{x['fn']}' differs from the lane's function '{folder}' (fine when deliberate: fn decides the folder)")
            if x["name"][:1] != x["name"][:1].upper() or re.search(r" [A-Z][a-z]+ [A-Z][a-z]+", x["name"]) and len(x["name"].split()) > 3:
                W.append("name should be sentence case (\"Fuel theft detection and dispatch\")")
            words = len(x["problem"].split())
            if words > 35:
                E.append(f"problem has {words} words (at most 35)")
            if FIRST_PERSON.search(x["problem"]) or FIRST_PERSON.search(x["ctx"]):
                E.append("problem and ctx are written in the third person (no we, our, us)")
            ctx = x["ctx"].strip()
            m = NUANCE.search(ctx)
            if horizontal and m:  # reference/11 section 6: the nuance sentence is required, not extra
                nsent = sentences(ctx[:m.start()])
                if nsent != 2:
                    W.append(f"ctx has {nsent} sentences before 'Industry nuance:' (two: what the model holds, then how combining it creates value)")
                if len(ctx[m.end():].split()) < 8:
                    W.append("the 'Industry nuance:' sentence should say what changes in each industry the use case serves")
            else:
                nsent = sentences(ctx)
                if nsent != 2:
                    W.append(f"ctx has {nsent} sentences (two: what the model holds, then how combining it creates value)")
            dps = x["dps"]
            refs = []
            if not 3 <= len(dps) <= 6:
                E.append(f"{len(dps)} dps rows (3 to 6)")
            for row in dps:
                if not (isinstance(row, list) and len(row) == 3):
                    E.append(f"dps row {row!r} must be [ref, required|optional, role]")
                    continue
                ref, crit, role = row
                refs.append(ref)
                if ref not in cat:
                    E.append(f"dps {ref} is not in the pack catalogue")
                if crit not in ("required", "optional"):
                    E.append(f"dps {ref}: criticality must be required or optional")
                if len(str(role)) < 8:
                    W.append(f"dps {ref}: say what the product supplies (role)")
            if not any(r[1] == "required" for r in dps if isinstance(r, list) and len(r) == 3):
                E.append("at least one product must be required")
            if len(set(refs)) != len(refs):
                E.append("a product is listed twice")
            if not x["metrics"]:
                E.append("needs at least one metric")
            for row in x["metrics"]:
                if not (isinstance(row, list) and len(row) == 5):
                    E.append(f"metric row {row!r} must be [name, product, metric, unit, up|down]")
                    continue
                mname, prod, metric, unit, direction = row
                if prod not in refs:
                    E.append(f"metric '{mname}': product {prod} is not one of this use case's products")
                elif metric not in metrics_of(prod):
                    have = ", ".join(sorted(metrics_of(prod))) or "none"
                    E.append(f"metric '{mname}': {prod} declares no metric '{metric}' (it has: {have[:200]})")
                if direction not in ("up", "down"):
                    E.append(f"metric '{mname}': direction must be up or down")
            v = x["value"]
            if not (isinstance(v, list) and len(v) == 5):
                E.append("value must be [type, horizonMonths, confidence, drivers, formula]")
            else:
                vtype, horizon, conf, drivers, formula = v
                if vtype not in VTYPES:
                    E.append(f"value type '{vtype}' must be one of {sorted(VTYPES)}")
                if not (isinstance(horizon, int) and 6 <= horizon <= 36):
                    E.append("horizonMonths must be a whole number from 6 to 36 (12 is usual, 18 for remediation)")
                if not (isinstance(conf, (int, float)) and 0.3 <= conf <= 0.8):
                    E.append("confidence must be 0.3 to 0.8 (0.4 to 0.6 is usual)")
                ids, examples, doc = [], 0, {"formula": formula, "drivers": []}
                for d in drivers:
                    if not isinstance(d, list) or len(d) not in (4, 6):
                        E.append(f"driver {d!r} must be [id, label, unit, example] or [id, label, unit, [low, likely, high], basisType, basis]")
                        continue
                    ids.append(d[0])
                    if not re.match(r"^[a-z][a-z0-9_]*$", str(d[0])):
                        E.append(f"driver id '{d[0]}' must be snake_case")
                    if len(d) == 4:
                        examples += 1
                        if not isinstance(d[3], (int, float)) or isinstance(d[3], bool) or d[3] <= 0:
                            E.append(f"driver {d[0]}: example must be a positive number")
                        doc["drivers"].append({"id": d[0], "example": d[3]})
                    else:
                        lo, li, hi = (d[3] + [None, None, None])[:3] if isinstance(d[3], list) else (None, None, None)
                        if not all(isinstance(t, (int, float)) and not isinstance(t, bool) for t in (lo, li, hi)) or not (0 < lo <= li <= hi):
                            E.append(f"driver {d[0]}: typical must be positive [low, likely, high] in order")
                        if d[4] not in BASIS:
                            E.append(f"driver {d[0]}: basisType must be one of {sorted(BASIS)}")
                        if len(str(d[5])) < 30:
                            E.append(f"driver {d[0]}: basis must say where the range comes from")
                        if d[4] == "published" and not re.search(r"\d", str(d[5])):
                            W.append(f"driver {d[0]}: a published basis should name the source and its figure")
                        doc["drivers"].append({"id": d[0], "typical": {"low": lo, "likely": li, "high": hi}})
                if examples == 0:
                    E.append("at least one driver must be an example the organisation supplies")
                if len(set(ids)) != len(ids):
                    E.append("driver ids repeat")
                try:
                    names = set(packlib.formula_names(formula))
                    unused = set(ids) - names
                    unknown = names - set(ids)
                    if unused:
                        E.append(f"drivers not used in the formula: {', '.join(sorted(unused))}")
                    if unknown:
                        E.append(f"formula names unknown drivers: {', '.join(sorted(unknown))}")
                    if not unused and not unknown and not E:
                        est = packlib.illustrative_estimate(doc)
                        lo, li, hi = (est.get(k) for k in ("low", "mostLikely", "high"))
                        if not (lo is not None and Decimal(0) < lo <= li <= hi):
                            E.append(f"estimate must be positive and ordered (low {lo}, likely {li}, high {hi})")
                except Exception as e:  # noqa: BLE001 - a malformed formula is reported, not raised
                    E.append(f"formula does not parse: {e}")
            if not x.get("regs"):
                W.append("no regulations named (the bar is 80% of use cases; name the binding instrument if there is one)")
            status = "FAIL" if E else "WARN" if W else "PASS"
            print(f"{status} {slug}")
            for m in E:
                print(f"    error: {m}")
            for m in W:
                print(f"    warn:  {m}")
            nerr += bool(E)
            nwarn += bool(W) and not E
    print(f"use cases {n} | pass {n - nerr - nwarn} | warn {nwarn} | fail {nerr}"
          + (f" | files failed {len(files_bad)}" if files_bad else ""))
    print(f"files {files_read} read of {len(done)} named" + (f" | unreadable or with repeated slugs: {', '.join(files_bad)}" if files_bad else "")
          + f" | authored in repo_authoring/: {authored}")
    return 1 if nerr or files_bad else 0


if __name__ == "__main__":
    sys.exit(main())

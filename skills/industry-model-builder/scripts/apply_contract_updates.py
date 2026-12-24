#!/usr/bin/env python3
"""Add the measures and metrics in <workdir>/contract_updates.json to the semantics block of each contract, as text,
so the rest of the file is untouched, and prove that nothing else changed. Idempotent: a product that already has one
of the names is skipped.

Usage: apply_contract_updates.py --workdir workbench/<pack>/usecases --repo . --pack <pack>

contract_updates.json: {"DPnnn": {"why": "...", "measures": [{name, description, agg, expr, createMetric, aggTimeDimension}],
                                  "metrics": [{name, description, type, measure|numerator+denominator, filter?}]}}
House rules: agg is one of sum avg min max count_distinct median (no plain count); boolean filters are lower case
(`flag = true`); every metric gets the contract's owner team. Afterwards: update catalogue.csv measures/kpi_metrics,
regenerate the OSI model and re-run every contract gate.
"""
import argparse, glob, json, os, re, sys, textwrap
import yaml

ap = argparse.ArgumentParser()
ap.add_argument("--workdir", required=True)
ap.add_argument("--repo", required=True)
ap.add_argument("--pack", required=True)
A = ap.parse_args()
repo, PACK = os.path.abspath(A.repo), A.pack
U = json.load(open(os.path.join(os.path.abspath(A.workdir), "contract_updates.json")))
ALLOWED_AGG = {"sum", "avg", "min", "max", "count_distinct", "median"}
for dp, upd in U.items():
    for m in upd.get("measures", []):
        if m.get("agg") not in ALLOWED_AGG:
            raise SystemExit(f"{dp}: measure {m.get('name')} agg {m.get('agg')!r} is not one of {sorted(ALLOWED_AGG)}")
    for m in upd.get("metrics", []):
        if re.search(r"=\s*(TRUE|FALSE)\b", str(m.get("filter", ""))):
            raise SystemExit(f"{dp}: metric {m['name']} filter must use lower-case true/false")


def scalar(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    s = str(v)
    if re.search(r"[:#'\"{}\[\],&*?|>%@`]|^\s|\s$|^(true|false|yes|no|null)$", s) or s[:1] in "-!":
        return "'" + s.replace("'", "''") + "'"
    return s


def item(d, indent=4):
    pad = " " * indent
    lines = []
    for i, (k, v) in enumerate(d.items()):
        lead = pad + ("- " if i == 0 else "  ")
        if k == "description":
            wrapped = textwrap.wrap(str(v), width=100 - indent - 2 - len(k) - 2, break_long_words=False, break_on_hyphens=False)
            first, rest = wrapped[0], wrapped[1:]
            lines.append(f"{lead}{k}: {first}" if not re.search(r"[:#]|^['\"]", " ".join(wrapped)) else f"{lead}{k}: {scalar(' '.join(wrapped))}")
            if not re.search(r"[:#]|^['\"]", " ".join(wrapped)):
                lines += [pad + "    " + r for r in rest]
        else:
            lines.append(f"{lead}{k}: {scalar(v)}")
    return lines


for dp, upd in U.items():
    f = glob.glob(os.path.join(repo, PACK, "*", f"{dp.lower()}_*.fluid.yaml"))[0]
    text = open(f).read().split("\n")
    doc = yaml.safe_load("\n".join(text))
    owner = doc.get("metadata", {}).get("owner-team") or (doc.get("labels") or {}).get("owner-team")
    sem = doc["exposes"][0]["semantics"]
    have = {m["name"] for m in sem.get("measures", [])} | {m["name"] for m in sem.get("metrics", [])}
    clash = [x["name"] for x in upd["measures"] + upd["metrics"] if x["name"] in have]
    if clash:
        print(f"{dp}: already has {clash}; skipped")
        continue
    s = next(i for i, l in enumerate(text) if l == "  semantics:")
    e = next(i for i in range(s + 1, len(text)) if text[i] and not text[i].startswith("   "))  # next key at indent <= 2
    keys = {text[i].strip()[:-1]: i for i in range(s + 1, e) if re.match(r"^    [a-zA-Z]+:$", text[i]) or re.match(r"^    [a-zA-Z]+: ", text[i])}
    def end_of(key):
        start = keys[key]
        return next(i for i in range(start + 1, e + 1) if i == e or re.match(r"^    [a-zA-Z]", text[i]))
    meas_lines = [l for m in upd["measures"] for l in item(m)]
    met_lines = [l for m in upd["metrics"] for l in item(dict(m, owner=owner) if owner else m)]
    # insert metrics first (later in the file) so earlier indexes stay valid
    if "metrics" in keys:
        at = end_of("metrics"); text[at:at] = met_lines
    else:
        anchor = keys.get("tags", keys.get("labels", e)); text[anchor:anchor] = ["    metrics:"] + met_lines
    keys = {text[i].strip()[:-1]: i for i in range(s + 1, e + len(met_lines) + 1) if re.match(r"^    [a-zA-Z]+:", text[i])}
    if "measures" in keys:
        at = next(i for i in range(keys["measures"] + 1, len(text)) if re.match(r"^    [a-zA-Z]", text[i])); text[at:at] = meas_lines
    else:
        anchor = keys["metrics"]; text[anchor:anchor] = ["    measures:"] + meas_lines
    new = "\n".join(text)
    d2 = yaml.safe_load(new)
    sem2 = d2["exposes"][0]["semantics"]
    got = {m["name"] for m in sem2.get("measures", [])} | {m["name"] for m in sem2.get("metrics", [])}
    missing = [x["name"] for x in upd["measures"] + upd["metrics"] if x["name"] not in got]
    if missing:
        raise SystemExit(f"{dp}: insertion failed, missing {missing}")
    # everything else in the document must be unchanged
    sem2_clean = dict(sem2); sem_clean = dict(sem)
    for k in ("measures", "metrics"):
        sem2_clean[k] = [m for m in sem2.get(k, []) if m["name"] not in {x["name"] for x in upd["measures"] + upd["metrics"]}]
        sem_clean[k] = sem.get(k, [])
        if not sem2_clean[k] and not sem_clean[k]:
            sem2_clean.pop(k); sem_clean.pop(k, None)
    d2["exposes"][0]["semantics"] = sem2_clean; doc["exposes"][0]["semantics"] = sem_clean
    if d2 != doc:
        raise SystemExit(f"{dp}: something other than semantics measures/metrics changed")
    open(f, "w").write(new)
    print(f"{dp}: +{len(upd['measures'])} measures, +{len(upd['metrics'])} metrics -> {os.path.relpath(f, repo)}")

#!/usr/bin/env python3
"""Export the FLUID contracts in this repository to one Open Semantic Interchange (Apache Ossie) semantic model,
and validate it with the official Ossie validator.

  python tools/export_ossie.py --fetch            # regenerate financial-services/semantic-models/financial-services.ossie.yaml and validate it
  python tools/export_ossie.py --fetch --check    # CI mode: fail if the committed model differs from what the contracts produce
  python tools/export_ossie.py --fetch --per-contract   # also validate one model per contract (does not write them)

Mapping (FLUID contract -> Ossie): data product -> dataset (source from its binding); column -> field (multi-dialect expression, is_time,
label, definition, datatype, synonyms); primary/unique entities -> primary_key/unique_keys; foreign entity resolved to another product's
key -> relationship; measure and KPI metric -> metric (aggregate SQL); semi-additive measure -> ai_context.instructions;
semantics labels -> ai_context; classification, jurisdiction and AI-access tier -> custom_extensions (vendor FLUID).
Ossie core specification: 0.2.0.dev0 (Apache Ossie, pinned commit below).
"""
import argparse
import glob
import hashlib
import importlib.util
import json
import os
import re
import sys
import urllib.request

import yaml

VERSION = "0.2.0.dev0"
OSSIE_SHA = "939a3061e53e11c82a347fcaed9b050f275990b9"  # pinned Apache Ossie commit the model is validated against
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT = os.path.join(ROOT, "financial-services", "semantic-models", "financial-services.ossie.yaml")
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "industry-models", "ossie-" + OSSIE_SHA[:8])

AGG = {"sum": "SUM({})", "avg": "AVG({})", "min": "MIN({})", "max": "MAX({})", "count_distinct": "COUNT(DISTINCT {})", "median": "MEDIAN({})"}
DTYPE = {"STRING": "String", "INTEGER": "Integer", "BIGINT": "Integer", "DOUBLE": "Float", "BOOLEAN": "Boolean", "DATE": "Date", "TIMESTAMP": "DateTimeTz"}
HEADER = ("# Apache Ossie (Open Semantic Interchange) semantic model - generated from the FLUID data contracts in this repository.\n"
          f"# Spec: Apache Ossie core metadata specification {VERSION}. Regenerate with: python tools/export_ossie.py --fetch\n")


class Q(str):
    """String forced into double quotes in the YAML output."""


class NoAliasDumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


NoAliasDumper.add_representer(Q, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", str(v), style='"'))


def dump(doc):
    return yaml.dump(doc, Dumper=NoAliasDumper, sort_keys=False, allow_unicode=True, width=100, default_flow_style=False, indent=2)


def ossie_type(t):
    if t in DTYPE:
        return DTYPE[t]
    return "Decimal" if t.startswith("DECIMAL") else "Opaque"


def source_of(b):
    loc, fmt = b["location"], b["format"]
    if fmt == "snowflake_table":
        return f"{loc['database']}.{loc['schema']}.{loc['table']}"
    if fmt == "bigquery_table":
        return f"{loc['project']}.{loc['dataset']}.{loc['table']}"
    if fmt == "iceberg":
        return f"{loc['database']}.{loc['table']}"
    if fmt == "kafka_topic":
        return f"kafka://{loc['topic']}"
    if fmt == "s3_file":
        return f"s3://{loc['bucket']}/{loc['path']}"
    if fmt == "gcs_file":
        return f"gs://{loc['bucket']}/{loc['path']}"
    return loc.get("baseUrl", "")


def ansi(expr):
    return {"dialects": [{"dialect": "ANSI_SQL", "expression": expr}]}


def qualify(expr, ds, colnames):
    """Qualify bare column names in a predicate with the dataset name, leaving string literals untouched."""
    out = []
    for p in re.split(r"('(?:[^']|'')*')", expr):
        out.append(p if p.startswith("'") else re.sub(
            r"(?<![\w.])([a-z_][a-z0-9_]*)(?![\w(])", lambda m: f"{ds}.{m.group(1)}" if m.group(1) in colnames else m.group(1), p))
    return "".join(out)


def pk_of(sem):
    prim = next(e for e in sem["entities"] if e["type"] == "primary")
    m = re.match(r"CONCAT_WS\('\|',\s*(.*)\)$", prim["expr"])
    return [c.strip() for c in m.group(1).split(",")] if m else [prim["expr"]]


def synonyms(c):
    return [x.strip() for x in c.get("labels", {}).get("synonyms", "").split(";") if x.strip()]


def dataset_and_metrics(d):
    ex = d["exposes"][0]
    sem = ex["semantics"]
    ds = ex["exposeId"]
    cols = ex["contract"]["schema"]
    colnames = {c["name"] for c in cols}
    time_dims = {x["name"] for x in sem.get("dimensions", []) if x["type"] == "time"}
    lab = sem["labels"]
    pk = pk_of(sem)
    uniq = [pk] + [[e["expr"]] for e in sem["entities"] if e["type"] == "unique"]
    fields = []
    for c in cols:
        dt = ossie_type(c["type"])
        f = {"name": c["name"], "expression": ansi(c["name"]),
             "dimension": {"is_time": bool(c["name"] in time_dims or (dt in ("Date", "DateTimeTz") and not c["name"].startswith("_")))},
             "label": c["businessName"], "description": c.get("businessDefinition") or c["description"], "datatype": dt}
        if synonyms(c):
            f["ai_context"] = {"synonyms": synonyms(c)}
        if (c.get("labels") or {}).get("fibo"):
            f.setdefault("custom_extensions", []).append({"vendor_name": "FIBO", "data": json.dumps({"class": c["labels"]["fibo"]})})
        if dt == "Opaque":
            f["custom_extensions"] = [{"vendor_name": "COMMON", "data": json.dumps({"fluid_type": c["type"]})}]
        fields.append(f)
    dataset = {
        "name": ds, "source": source_of(ex["binding"]), "primary_key": pk, "unique_keys": uniq,
        "description": f"{d['description']} Grain: {lab['grain']}",
        "ai_context": {"instructions": lab["ai-instructions"],
                       "synonyms": [x.strip() for x in lab["ai-synonyms"].split(";") if x.strip()],
                       "examples": [q.strip() for q in lab["ai-example-questions"].split("|")]},
        "fields": fields,
        "custom_extensions": ([{"vendor_name": "FIBO", "data": json.dumps({
            "release": lab.get("fibo-release", ""), "alignment": lab.get("fibo-alignment", ""),
            "classes": [x.strip() for x in lab.get("fibo-classes", "").split(";") if x.strip()],
            "review": lab.get("fibo-review", "")})}] if lab.get("fibo-classes") else []) + [{"vendor_name": "FLUID", "data": json.dumps({
            "contract_id": d["id"], "layer": d["metadata"]["layer"].lower(), "classification": ex["policy"]["classification"],
            "jurisdiction": d["sovereignty"]["jurisdiction"], "ai_access_tier": ex["policy"]["agentPolicy"]["labels"]["ai-access-tier"]})}],
    }
    metrics, expr_of = [], {}
    coltype = {c["name"]: c["type"] for c in cols}
    for m in sem.get("measures", []):
        col = m["expr"]
        e = AGG[m["agg"]].format(f"{ds}.{col}")
        expr_of[m["name"]] = e
        mt = {"name": f"{ds}__{m['name']}", "expression": ansi(e), "description": m["description"],
              "datatype": "Integer" if m["agg"] == "count_distinct" or coltype[col] in ("INTEGER", "BIGINT") else ("Float" if coltype[col] == "DOUBLE" else "Decimal")}
        ctx = {}
        syn = synonyms(next(c for c in cols if c["name"] == col))
        if syn:
            ctx["synonyms"] = syn
        na = m.get("nonAdditiveDimension")
        if na:
            ctx["instructions"] = (f"Semi-additive over {na['name']}: aggregate a single snapshot (the {'latest' if na['windowChoice'] == 'max' else 'earliest'} "
                                   f"{na['name']}); never sum this measure across dates.")
        if ctx:
            mt["ai_context"] = ctx
        metrics.append(mt)
    for m in sem.get("metrics", []):
        if m["type"] == "simple":
            base = next(x for x in sem["measures"] if x["name"] == m["measure"])
            inner = f"{ds}.{base['expr']}"
            if m.get("filter"):
                inner = f"CASE WHEN {qualify(m['filter'], ds, colnames)} THEN {inner} END"
            e = AGG[base["agg"]].format(inner)
        elif m["type"] == "ratio":
            e = f"({expr_of[m['numerator']]}) / NULLIF(({expr_of[m['denominator']]}), 0)"
        else:
            e = m["expr"]
            for inp in sorted(m["inputMetrics"], key=len, reverse=True):
                e = re.sub(r"\b" + re.escape(inp) + r"\b", "(" + expr_of[inp] + ")", e)
        expr_of[m["name"]] = e
        metrics.append({"name": f"{ds}__{m['name']}", "expression": ansi(e), "description": m["description"], "datatype": "Decimal"})
    return dataset, metrics


def relationships_for(d, datasets, contract_to_ds, partial=None):
    """Relationships from the declared foreign keys.

    A reference resolves to a relationship when the source carries the whole key of the target: the single key column,
    or every column of a composite key (OSI relationships take column lists on both sides). A source that carries only
    part of a composite key cannot state a unique join, so it is recorded in `partial` for the owner to resolve.
    """
    ex = d["exposes"][0]
    ds = ex["exposeId"]
    have = {c["name"] for c in ex["contract"]["schema"]}
    rels, skipped = [], 0
    seen = set()
    for c in ex["contract"]["schema"]:
        ref = c.get("labels", {}).get("references")
        if not ref:
            continue
        cid, _, col = ref.rpartition(".")
        to = contract_to_ds.get(cid)
        if not to:
            skipped += 1
            continue
        tgt = datasets[to]
        if [col] in [tgt["primary_key"]] + tgt.get("unique_keys", []):
            rels.append({"name": f"{ds}__{col}__to__{to}", "from": ds, "to": to, "from_columns": [c["name"]], "to_columns": [col]})
            continue
        key = tgt["primary_key"]
        if len(key) > 1 and col in key and all(k in have for k in key):
            if (to, tuple(key)) in seen:
                continue
            seen.add((to, tuple(key)))
            rels.append({"name": f"{ds}__{'_'.join(key)}__to__{to}", "from": ds, "to": to,
                         "from_columns": list(key), "to_columns": list(key)})
            continue
        skipped += 1
        if partial is not None and len(key) > 1 and col in key:
            partial.append({"from": ds, "column": c["name"], "to": to, "target_key": key,
                            "missing": [k for k in key if k not in have]})
    return rels, skipped


def build(root):
    docs = [yaml.safe_load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(root, "financial-services", "*", "*.fluid.yaml")))]
    def has_model(d):  # an OSI-aligned semantics block carries the labels the export needs
        sem = d["exposes"][0].get("semantics")
        return bool(sem) and "labels" in sem

    without = [d["id"] for d in docs if not has_model(d)]
    if without:  # every data product must carry an OSI-aligned semantic model
        raise SystemExit(f"{len(without)} contract(s) have no OSI-aligned semantics block: "
                         + ", ".join(sorted(without)[:8]) + (" ..." if len(without) > 8 else ""))
    datasets, metrics_all, per = {}, [], {}
    contract_to_ds = {d["id"]: d["exposes"][0]["exposeId"] for d in docs}
    for d in docs:
        ds, mts = dataset_and_metrics(d)
        datasets[ds["name"]] = ds
        per[ds["name"]] = (d, ds, mts)
        metrics_all += mts
    rels, skipped, partial = [], 0, []
    for d in docs:
        r, s = relationships_for(d, datasets, contract_to_ds, partial)
        rels += r
        skipped += s
    ent = {"version": Q(VERSION), "name": "financial_services_data_mesh",
           "description": (f"Enterprise semantic model of the Financial Services data product taxonomy: {len(datasets)} datasets, "
                           f"{len(rels)} key-checked relationships and {len(metrics_all)} metrics, exported from FLUID v0.7.6 contracts."),
           "ai_context": {"instructions": ("Use this model to discover financial-services data products, join them through their declared keys, and compute governed metrics. "
                                            "Respect each dataset's grain, semi-additive measures and the AI-access tier in its FLUID custom extension; never join or expose personal data to an AI agent unless the tier allows it."),
                          "synonyms": ["financial data mesh", "financial services data products", "banking data catalogue"]},
           "datasets": list(datasets.values()), "relationships": rels, "metrics": metrics_all,
           "custom_extensions": [{"vendor_name": "FLUID", "data": json.dumps({"source": "industry-models", "fluid_schema": "0.7.6", "generator": "tools/export_ossie.py"})}]}
    return ent, per, {"datasets": len(datasets), "relationships": len(rels), "metrics": len(metrics_all), "not_expressible": skipped, "partial_key_references": partial,
                      "fields": sum(len(x["fields"]) for x in datasets.values())}


# sha256 of each file at OSSIE_SHA. The validator is executed, so a download or a cached copy is used only when it matches.
# Bumping OSSIE_SHA means recomputing these from the new commit.
OSSIE_FILES = (
    ("core-spec/ossie-schema.json", "ossie-schema.json", "3132a62a77db1a05437c40513d3ec3682017ec674f89c845c693c4bfc8ffa632"),
    ("validation/validate.py", "validate.py", "334f6a6038ca75c1f10cf178b70f97ab76169ec81f3cd266064dea80dcd4e780"),
)


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def fetch(dest):
    """Return (validator, schema) paths in dest, downloading what is missing. Every file, fresh or cached, must match its pin;
    a mismatch deletes the file and stops."""
    os.makedirs(dest, exist_ok=True)
    base = f"https://raw.githubusercontent.com/apache/ossie/{OSSIE_SHA}"
    for rel, name, want in OSSIE_FILES:
        target = os.path.join(dest, name)
        if os.path.exists(target):
            with open(target, "rb") as f:
                data = f.read()
            if _sha256(data) != want:
                os.remove(target)
                sys.exit(f"ERROR: cached {name} does not match its pinned sha256 (deleted {target}); run the command again to download it afresh")
            continue
        with urllib.request.urlopen(f"{base}/{rel}", timeout=60) as r:  # noqa: S310 - fixed https URL
            data = r.read()
        if _sha256(data) != want:
            sys.exit(f"ERROR: {rel} at {OSSIE_SHA[:8]} does not match its pinned sha256 (got {_sha256(data)}); nothing was saved")
        tmp = target + ".part"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, target)
    return os.path.join(dest, "validate.py"), os.path.join(dest, "ossie-schema.json")


def load_validator(path):
    spec = importlib.util.spec_from_file_location("ossie_validate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def validate_doc(V, data, schema):
    errs = list(V.validate_schema(data, schema))
    if not errs:
        errs += V.validate_unique_names(data)
        errs += V.validate_references(data)
        errs += V.validate_relationship_column_arity(data)
        errs += V.validate_sql(data)
    return [e for e in errs if not isinstance(e, V.ValidationWarning)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--check", action="store_true", help="do not write; fail if the committed model differs from the contracts")
    ap.add_argument("--per-contract", action="store_true", help="also validate one model per contract")
    ap.add_argument("--fetch", action="store_true", help=f"download the pinned Ossie validator and schema (commit {OSSIE_SHA[:8]}) into {CACHE}")
    ap.add_argument("--validator", default="")
    ap.add_argument("--schema", default="")
    a = ap.parse_args()
    validator, schema_path = (a.validator, a.schema)
    if a.fetch or not (validator and schema_path):
        validator, schema_path = fetch(CACHE)
    V = load_validator(validator)
    schema = json.load(open(schema_path))
    ent, per, stats = build(a.root)
    failures = []
    if a.per_contract:
        for name, (d, ds, mts) in per.items():
            doc = {"version": VERSION, "name": f"{name}_semantic_model", "description": f"OSI semantic model of {d['id']}.",
                   "ai_context": {"instructions": ds["ai_context"]["instructions"]}, "datasets": [ds], "metrics": mts}
            errs = validate_doc(V, json.loads(json.dumps(doc, default=str)), schema)
            if errs:
                failures.append((name, errs[:2]))
    errs = validate_doc(V, json.loads(json.dumps(ent, default=str)), schema)
    text = HEADER + dump(ent)
    print(f"datasets {stats['datasets']} | fields {stats['fields']} | relationships {stats['relationships']} | metrics {stats['metrics']} "
          f"| references not expressible as relationships {stats['not_expressible']}")
    if stats.get("partial_key_references"):
        print(f"of those, {len(stats['partial_key_references'])} reference only part of a composite key "
              f"(the owner must add the rest of the key, or the target must expose a single-column key)")
    print("enterprise model:", "VALID (official Ossie validator)" if not errs else f"{len(errs)} ERRORS")
    for e in errs[:10]:
        print("   ", str(e)[:200])
    if a.per_contract:
        print(f"per-contract models: {stats['datasets'] - len(failures)} / {stats['datasets']} valid")
        for name, e in failures[:10]:
            print("   ", name, str(e)[:200])
    rc = 1 if errs or failures else 0
    if a.check:
        current = open(a.out, encoding="utf-8").read() if os.path.exists(a.out) else ""
        if current != text:
            print(f"DRIFT: {os.path.relpath(a.out, a.root)} does not match the contracts; run: python tools/export_ossie.py --fetch")
            rc = 1
        else:
            print("committed model matches the contracts")
    else:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote", os.path.relpath(a.out, a.root))
    return rc


if __name__ == "__main__":
    sys.exit(main())

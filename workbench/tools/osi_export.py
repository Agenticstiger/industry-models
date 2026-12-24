#!/usr/bin/env python3
"""Export FLUID v0.7.2 contracts to Open Semantic Interchange (Apache Ossie 0.2.0.dev0) semantic models and validate them
with the OFFICIAL Ossie checks (JSON schema, unique names, references, relationship arity, SQL parse per dialect).

Usage:
  osi_export.py ROOT [--enterprise-out FILE] [--per-contract-dir DIR] [--report FILE.json]
"""
import argparse
import glob
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fslib as L  # noqa: E402
import generate as G  # noqa: E402

OSI_DIR = os.path.join(L.SCRATCH, "osi")
sys.path.insert(0, OSI_DIR)
import ossie_validate39 as V  # noqa: E402  (official validator, Python-3.9 shim)

VERSION = "0.2.0.dev0"
AGG = {"sum": "SUM({})", "avg": "AVG({})", "min": "MIN({})", "max": "MAX({})",
       "count_distinct": "COUNT(DISTINCT {})", "median": "MEDIAN({})"}
DTYPE = {"STRING": "String", "INTEGER": "Integer", "BIGINT": "Integer", "DOUBLE": "Float", "BOOLEAN": "Boolean",
         "DATE": "Date", "TIMESTAMP": "DateTimeTz"}


def ossie_type(t):
    if t in DTYPE:
        return DTYPE[t]
    if t.startswith("DECIMAL"):
        return "Decimal"
    return "Opaque"  # JSON, BINARY, ARRAY<STRING>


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
    if fmt in ("s3_file",):
        return f"s3://{loc['bucket']}/{loc['path']}"
    if fmt == "gcs_file":
        return f"gs://{loc['bucket']}/{loc['path']}"
    return loc.get("baseUrl", "")


def ansi(expr):
    return {"dialects": [{"dialect": "ANSI_SQL", "expression": expr}]}


def qualify(expr, ds, colnames):
    """Qualify bare column names in a predicate with the dataset name, leaving string literals untouched."""
    parts = re.split(r"('(?:[^']|'')*')", expr)
    out = []
    for p in parts:
        if p.startswith("'"):
            out.append(p)
        else:
            out.append(re.sub(r"(?<![\w.])([a-z_][a-z0-9_]*)(?![\w(])",
                              lambda m: f"{ds}.{m.group(1)}" if m.group(1) in colnames else m.group(1), p))
    return "".join(out)


def pk_of(sem):
    prim = next(e for e in sem["entities"] if e["type"] == "primary")
    m = re.match(r"CONCAT_WS\('\|',\s*(.*)\)$", prim["expr"])
    if m:
        return [c.strip() for c in m.group(1).split(",")]
    return [prim["expr"]]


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
        f = {"name": c["name"], "expression": ansi(c["name"])}
        dt = ossie_type(c["type"])
        is_time = (c["name"] in time_dims) or (dt in ("Date", "DateTimeTz") and not c["name"].startswith("_"))
        f["dimension"] = {"is_time": bool(is_time)}
        f["label"] = c["businessName"]
        f["description"] = c.get("businessDefinition") or c["description"]
        f["datatype"] = dt
        syn = [x.strip() for x in c.get("labels", {}).get("synonyms", "").split(";") if x.strip()]
        if syn:
            f["ai_context"] = {"synonyms": syn}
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
        "custom_extensions": [{"vendor_name": "FLUID", "data": json.dumps({
            "contract_id": d["id"], "layer": d["metadata"]["layer"], "classification": ex["policy"]["classification"],
            "jurisdiction": d["sovereignty"]["jurisdiction"], "ai_access_tier": ex["policy"]["agentPolicy"]["labels"]["ai-access-tier"]})}],
    }
    # ---- metrics -------------------------------------------------------------------------------
    metrics, expr_of = [], {}
    coltype = {c["name"]: c["type"] for c in cols}
    syn_of = {c["name"]: [x.strip() for x in c.get("labels", {}).get("synonyms", "").split(";") if x.strip()] for c in cols}
    for m in sem.get("measures", []):
        col = m["expr"]
        e = AGG[m["agg"]].format(f"{ds}.{col}")
        expr_of[m["name"]] = e
        mt = {"name": f"{ds}__{m['name']}", "expression": ansi(e), "description": m["description"],
              "datatype": "Integer" if m["agg"] == "count_distinct" or coltype[col] in ("INTEGER", "BIGINT") else ("Float" if coltype[col] == "DOUBLE" else "Decimal")}
        ctx = {}
        if syn_of.get(col):
            ctx["synonyms"] = syn_of[col]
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
                cond = qualify(m["filter"], ds, colnames)
                inner = f"CASE WHEN {cond} THEN {inner} END"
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


def relationships_for(d, datasets, contract_to_ds):
    ex = d["exposes"][0]
    ds = ex["exposeId"]
    rels, skipped = [], 0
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
        keys = [tgt["primary_key"]] + tgt.get("unique_keys", [])
        if [col] in keys:
            rels.append({"name": f"{ds}__{col}__to__{to}", "from": ds, "to": to, "from_columns": [c["name"]], "to_columns": [col]})
        else:
            skipped += 1
    return rels, skipped


def validate_doc(data, schema):
    errs = list(V.validate_schema(data, schema))
    if not errs:
        errs += V.validate_unique_names(data)
        errs += V.validate_references(data)
        errs += V.validate_relationship_column_arity(data)
        errs += V.validate_sql(data)
    warns = [e for e in errs if isinstance(e, V.ValidationWarning)]
    real = [e for e in errs if not isinstance(e, V.ValidationWarning)]
    return real, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--enterprise-out", default="")
    ap.add_argument("--per-contract-dir", default="")
    ap.add_argument("--report", default="")
    a = ap.parse_args()
    schema = json.load(open(os.path.join(OSI_DIR, "apache_ossie__core-spec_ossie-schema.json")))
    docs = []
    for f in sorted(glob.glob(os.path.join(a.root, "financial-services", "*", "*.fluid.yaml"))):
        docs.append(yaml.safe_load(open(f, encoding="utf-8")))
    datasets, metrics_all, per = {}, [], {}
    contract_to_ds = {d["id"]: d["exposes"][0]["exposeId"] for d in docs}
    for d in docs:
        ds, mts = dataset_and_metrics(d)
        datasets[ds["name"]] = ds
        per[ds["name"]] = (d, ds, mts)
        metrics_all += mts
    rels, skipped = [], 0
    for d in docs:
        r, s = relationships_for(d, datasets, contract_to_ds)
        rels += r
        skipped += s

    report = {"contracts": len(docs), "datasets": len(datasets), "fields": sum(len(x["fields"]) for x in datasets.values()),
              "metrics": len(metrics_all), "relationships": len(rels), "refs_not_expressible_as_relationship": skipped,
              "per_contract": {"validated": 0, "failed": []}, "enterprise": {}}
    # ---- per-contract documents -------------------------------------------------------------------
    for name, (d, ds, mts) in per.items():
        doc = {"version": G.Q(VERSION), "name": f"{name}_semantic_model",
               "description": f"OSI semantic model exported from FLUID data contract {d['id']}.",
               "ai_context": {"instructions": ds["ai_context"]["instructions"]}, "datasets": [ds], "metrics": mts}
        errs, warns = validate_doc(json.loads(json.dumps(doc, default=str)), schema)
        if errs:
            report["per_contract"]["failed"].append({"dataset": name, "errors": errs[:5]})
        else:
            report["per_contract"]["validated"] += 1
        if a.per_contract_dir:
            os.makedirs(a.per_contract_dir, exist_ok=True)
            open(os.path.join(a.per_contract_dir, f"{name}.ossie.yaml"), "w").write(G.dump(doc))
    # ---- enterprise model ------------------------------------------------------------------------
    ent = {"version": G.Q(VERSION), "name": "financial_services_data_mesh",
           "description": (f"Enterprise semantic model of the Financial Services data product taxonomy: {len(datasets)} datasets, "
                           f"{len(rels)} key-checked relationships and {len(metrics_all)} metrics, exported from FLUID v0.7.2 contracts."),
           "ai_context": {"instructions": ("Use this model to discover financial-services data products, join them through their declared keys, and compute governed metrics. "
                                            "Respect each dataset's grain, semi-additive measures and the AI-access tier in its FLUID custom extension; never join or expose personal data to an AI agent unless the tier allows it."),
                          "synonyms": ["financial data mesh", "financial services data products", "banking data catalogue"]},
           "datasets": list(datasets.values()), "relationships": rels, "metrics": metrics_all,
           "custom_extensions": [{"vendor_name": "FLUID", "data": json.dumps({"source": "industry-models", "fluid_schema": "0.7.2", "generator": "industry-models/osi_export"})}]}
    ent_plain = json.loads(json.dumps(ent, default=str))
    errs, warns = validate_doc(ent_plain, schema)
    report["enterprise"] = {"errors": errs[:20], "n_errors": len(errs), "warnings": [str(w) for w in warns[:10]]}
    if a.enterprise_out:
        os.makedirs(os.path.dirname(a.enterprise_out), exist_ok=True)
        with open(a.enterprise_out, "w", encoding="utf-8") as f:
            f.write("# Apache Ossie (Open Semantic Interchange) semantic model - generated from the FLUID data contracts in this repository.\n"
                    "# Spec: Apache Ossie core metadata specification 0.2.0.dev0. Validated with the official Ossie validator.\n")
            f.write(G.dump(ent))
    if a.report:
        json.dump(report, open(a.report, "w"), indent=1)
    print(f"contracts {report['contracts']} | datasets {report['datasets']} | fields {report['fields']} | metrics {report['metrics']} | "
          f"relationships {report['relationships']} (refs not expressible: {skipped})")
    print(f"per-contract OSI documents valid: {report['per_contract']['validated']} / {len(per)}; failures: {len(report['per_contract']['failed'])}")
    print(f"enterprise model: {'VALID' if not errs else str(len(errs)) + ' ERRORS'}" + (f" ({len(warns)} warnings)" if warns else ""))
    for e in errs[:8]:
        print("   ", str(e)[:220])
    for f in report["per_contract"]["failed"][:5]:
        print("   ", f["dataset"], f["errors"][:2])
    return 1 if errs or report["per_contract"]["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())

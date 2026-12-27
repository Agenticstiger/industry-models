#!/usr/bin/env python3
"""Generate FLUID 0.7.2 data product contracts from the taxonomy + authored specs.

Usage:
  generate.py --specs DIR --out ROOT [--only DP001,DP002] [--report FILE]
Writes  ROOT/financial-services/<layer>/<dpNNN>_<slug>.fluid.yaml
"""
import argparse
import collections
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

CREATED_AT = "2026-09-21T09:00:00Z"
EXAMPLE_DOMAIN = "example.com"  # RFC 2606 reserved: every URL / mailbox below is a placeholder


class Q(str):
    """String forced into double quotes in the YAML output."""


class NoAliasDumper(yaml.SafeDumper):
    """SafeDumper that never emits &anchors / *aliases (contracts must be plain, tool-friendly YAML)."""

    def ignore_aliases(self, data):
        return True


NoAliasDumper.add_representer(
    Q, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", str(v), style='"')
)


def dump(doc):
    return yaml.dump(doc, Dumper=NoAliasDumper, sort_keys=False, allow_unicode=True,
                     width=100, default_flow_style=False, indent=2)


# ------------------------------------------------------------------------------------------------
# column-level helpers
# ------------------------------------------------------------------------------------------------
SEM_RULES = [
    (r"(^|_)email(_|$)", "email"), (r"(^|_)phone(_|$)|(^|_)msisdn(_|$)", "phone"),
    (r"(^|_)iban(_|$)", "iban"), (r"^lei$|_lei$", "lei"), (r"^isin$|_isin$", "isin"),
    (r"(^|_)bic(_|$)", "bic"), (r"(^|_)mic(_|$)", "mic"),
    (r"currency", "currency_code"), (r"country|jurisdiction_code", "country_code"),
    (r"(^|_)(url|uri)(_|$)", "url"),
    (r"(amount|notional|balance|principal|exposure|value|cost|fee|proceeds|collateral|limit|margin|loss|capital|income|revenue)", "amount"),
    (r"(price|quote|bid|ask|strike)", "price"),
    (r"(rate|ratio|pct|percent|yield|spread|bps|haircut|weight|probability|score)", "rate"),
    (r"(quantity|volume|shares|units|count|size|lots)", "quantity"),
]


def semantic_type(name, typ, role):
    if role in ("key", "fk") and (name.endswith("_id") or name.endswith("_ref") or name.endswith("_key")):
        return "identifier"
    if role == "time":
        return "timestamp" if typ == "TIMESTAMP" else "date"
    if typ == "BOOLEAN":
        return "flag"
    for pat, st in SEM_RULES:
        if re.search(pat, name):
            if st in ("amount", "price", "rate", "quantity") and not L.NUMERIC_TYPE_RE.match(typ):
                continue
            return st
    return None


def col_tags(role, sens):
    tags = []
    if role == "key":
        tags.append("primary-key")
    elif role == "fk":
        tags.append("foreign-key")
    elif role == "time":
        tags.append("time-dimension")
    elif role == "dim":
        tags.append("dimension")
    elif role.startswith("measure:"):
        tags.append("measure")
    if sens in ("pii", "restricted", "confidential", "tokenized", "encrypted", "anonymized"):
        tags.append(sens)
    return tags


TECH_COLS = {
    "bronze": [
        ("_ingested_at", "TIMESTAMP", "Platform ingestion timestamp (UTC), assigned when the record landed in the source-aligned layer."),
        ("_source_system", "STRING", "Identifier of the operational system or external feed that emitted the record."),
    ],
    "silver": [
        ("_processed_at", "TIMESTAMP", "Timestamp (UTC) at which the domain pipeline conformed the record."),
        ("_lineage_run_id", "STRING", "Identifier of the pipeline run that produced the record, used for lineage and replay."),
    ],
    "gold": [
        ("_published_at", "TIMESTAMP", "Timestamp (UTC) at which the record was published to consumers."),
        ("_contract_version", "STRING", "Version of this data contract in force when the record was published."),
    ],
}


def build_columns(spec, layer):
    cols = []
    for row in spec["cols"]:
        name, typ, req, role, sens, desc = row[:6]
        c = {"name": name, "type": typ, "required": bool(req), "description": desc, "sensitivity": sens}
        st = semantic_type(name, typ, role)
        if st:
            c["semanticType"] = st
        c["businessName"] = L.title_from_col(name)
        if len(row) == 7:
            c["validationRules"] = [L.parse_rule(row[6])]
        tags = col_tags(role, sens)
        if tags:
            c["tags"] = tags
        cols.append(c)
    for name, typ, desc in TECH_COLS[layer]:
        cols.append({
            "name": name, "type": typ, "required": True, "description": desc, "sensitivity": "internal",
            "businessName": L.title_from_col(name.lstrip("_")), "tags": ["technical-metadata"],
        })
    return cols


# ------------------------------------------------------------------------------------------------
# block builders
# ------------------------------------------------------------------------------------------------
def team_of(spec):
    return "fs-" + L.kebab(spec["subdomain"])


def binding_for(t, spec):
    layer, kind, j = t["layer"], spec["kind"], L.JURIS[spec["juris"]]
    dom, slug, gov = t["domain_slug"], t["slug"], j["gov"]
    labels = {"deployment-mode": "mock", "environment": "reference"}
    if kind == "api":
        b = {"platform": "aws", "format": "http_api", "location": {
            "gateway": f"fs-{dom.replace('_', '-')}-gateway-{gov}",
            "baseUrl": f"https://api.{gov}.fs.{EXAMPLE_DOMAIN}/{dom.replace('_', '-')}/{slug.replace('_', '-')}/v1",
            "region": j["aws"]}}
    elif kind == "stream":
        b = {"platform": "aws", "format": "kafka_topic", "location": {
            "topic": f"fs.{layer}.{dom}.{slug}.v1", "region": j["aws"]}}
    elif layer == "bronze":
        if kind == "file":
            b = {"platform": "aws", "format": "s3_file", "location": {
                "bucket": f"amzn-s3-demo-fs-{gov}-bronze-landing", "path": f"{dom}/{slug}/", "region": j["aws"]}}
        else:
            b = {"platform": "aws", "format": "iceberg", "location": {
                "bucket": f"amzn-s3-demo-fs-{gov}-bronze-lakehouse", "path": f"{dom}/{slug}/",
                "database": f"fs_bronze_{dom}", "table": slug, "region": j["aws"]},
                "icebergConfig": {
                    "writeVersion": 2, "fileFormat": "parquet",
                    "partitionSpec": [{"name": f"{spec['time']}_day", "sourceColumn": spec["time"], "transform": "day"}],
                    "sortOrder": [{"column": spec["pk"][0], "direction": "asc", "nullOrder": "nulls-last"}],
                    "properties": {"write.metadata.delete-after-commit.enabled": "true",
                                   "history.expire.min-snapshots-to-keep": "10"}}}
    elif layer == "silver":
        if kind == "file":
            b = {"platform": "aws", "format": "s3_file", "location": {
                "bucket": f"fs-{gov}-silver-curated", "path": f"{dom}/{slug}/", "region": j["aws"]}}
        else:
            b = {"platform": "snowflake", "format": "snowflake_table", "location": {
                "account": f"fluidfs-{gov}", "database": "FS_SILVER", "schema": dom.upper(),
                "table": slug.upper(), "region": j["aws"]}}
    else:  # gold
        if kind == "file":
            b = {"platform": "gcp", "format": "gcs_file", "location": {
                "project": f"example-google-fs-gold-{gov}", "bucket": f"example-google-fs-{gov}-gold-publish",
                "path": f"{dom}/{slug}/", "region": j["gcp"]}}
        else:
            b = {"platform": "gcp", "format": "bigquery_table", "location": {
                "project": f"example-google-fs-gold-{gov}", "dataset": dom, "table": slug, "region": j["gcp"]}}
    b["labels"] = labels
    return b


def resource_ref(b):
    loc, fmt = b["location"], b["format"]
    if fmt == "iceberg" or fmt == "s3_file":
        return f"s3://{loc['bucket']}/{loc['path']}"
    if fmt == "gcs_file":
        return f"gs://{loc['bucket']}/{loc['path']}"
    if fmt == "kafka_topic":
        return f"kafka://{loc['topic']}"
    if fmt == "snowflake_table":
        return f"{loc['database']}.{loc['schema']}.{loc['table']}"
    if fmt == "bigquery_table":
        return f"{loc['project']}.{loc['dataset']}.{loc['table']}"
    return loc.get("baseUrl", "")


def build_dq(t, spec, cols, team):
    layer, lat, slug = t["layer"], spec["latency"], t["slug"]
    fresh = spec.get("fresh") or L.FRESHNESS[lat]
    pk = spec["pk"]
    rules = [{
        "id": f"{slug}_key_unique", "type": "uniqueness", "selector": ",".join(pk),
        "threshold": 1.0, "operator": ">=", "severity": "critical",
        "description": f"Business key ({', '.join(pk)}) must be unique per record.",
    }]
    req = [c["name"] for c in cols if c["required"] and c["name"] not in pk and not c["name"].startswith("_")]
    if req:
        rules.append({
            "id": f"{slug}_required_complete", "type": "completeness", "selector": ",".join(req[:12]),
            "threshold": 1.0, "operator": ">=", "severity": "error",
            "description": "All mandatory attributes must be populated.",
        })
    tech_ts = TECH_COLS[layer][0][0]
    rules.append({
        "id": f"{slug}_freshness", "type": "freshness", "selector": tech_ts, "window": fresh,
        "operator": "<=", "severity": "error" if lat in ("realtime", "near_realtime") else "warn",
        "description": f"Latest record must be no older than {fresh} ({lat.replace('_', '-')} refresh class).",
    })
    n_valid = 0
    for row in spec["cols"]:
        if len(row) == 7 and n_valid < 4:
            pr = L.parse_rule(row[6])
            rules.append({
                "id": f"{slug}_{row[0]}_valid", "type": "valid_values", "selector": row[0],
                "threshold": 1.0, "operator": ">=", "severity": "error", "description": pr["message"] + ".",
            })
            n_valid += 1
    if layer == "bronze":
        rules.append({
            "id": f"{slug}_schema_conformance", "type": "schema", "selector": "*", "severity": "error",
            "description": "Payloads must conform to the registered contract schema; incompatible changes are rejected at ingestion.",
        })
        if spec["kind"] in ("stream", "time_series"):
            rules.append({
                "id": f"{slug}_volume_anomaly", "type": "anomaly_detection", "selector": "record_count",
                "threshold": 3.0, "operator": "<=", "window": "PT1H", "severity": "warn",
                "description": "Hourly record volume must stay within 3 standard deviations of the trailing 30-day baseline.",
            })
    return {"rules": rules, "monitoring": {"enabled": True, "window": L.MONITOR_WINDOW[lat], "owner": team}}


def build_qos(t, spec):
    lat = spec["latency"]
    avail = L.AVAILABILITY[lat]
    loss = {
        "realtime": "RPO 0 (no acknowledged message loss)", "near_realtime": "RPO <= 1 minute",
        "intraday": "RPO <= 15 minutes", "daily": "RPO <= 24 hours", "periodic": "RPO <= 24 hours",
    }[lat]
    comp = {"bronze": 0.995, "silver": 0.998, "gold": 0.999}[t["layer"]]
    return {
        "availability": avail, "freshnessSLO": spec.get("fresh") or L.FRESHNESS[lat],
        "dataLossSLO": loss, "latencyP95": L.LATENCY_P95[lat], "completenessTarget": comp,
        "errorBudget": round((100 - float(avail.rstrip("%"))) / 100, 5),
    }


AI_TEMPLATES = {
    "open": dict(
        canReason=True, canStore=True, maxRetentionDays=30, requireDeletion=True,
        allowed=["inference", "reasoning", "analysis", "summarization", "classification", "embedding", "search", "qa", "rag"],
        denied=["training", "fine_tuning"], perReq=16384, perDay=2000000, models=None),
    "controlled": dict(
        canReason=True, canStore=False, maxRetentionDays=0, requireDeletion=True,
        allowed=["inference", "reasoning", "analysis", "summarization", "classification", "qa", "rag"],
        denied=["training", "fine_tuning", "embedding"], perReq=8192, perDay=1000000, models=None),
    "restricted": dict(
        canReason=False, canStore=False, maxRetentionDays=0, requireDeletion=True,
        allowed=["inference", "classification", "summarization", "qa"],
        denied=["training", "fine_tuning", "embedding", "code_generation"], perReq=4096, perDay=250000,
        models=["approved-model-a", "approved-model-b"]),
    "none": dict(
        canReason=False, canStore=False, maxRetentionDays=0, requireDeletion=True,
        allowed=None,
        denied=["inference", "reasoning", "analysis", "summarization", "classification", "embedding", "search",
                "qa", "code_generation", "fine_tuning", "training", "rag"],
        perReq=None, perDay=None, models=[]),
}


def build_agent_policy(t, spec):
    a = AI_TEMPLATES[spec["ai"]]
    p = {}
    if a["models"] is not None:
        p["allowedModels"] = list(a["models"])
    if a["perReq"]:
        p["maxTokensPerRequest"] = a["perReq"]
        p["maxTokensPerDay"] = a["perDay"]
    if a["allowed"]:
        p["allowedUseCases"] = list(a["allowed"])
    p["deniedUseCases"] = list(a["denied"])
    p["canReason"] = a["canReason"]
    p["canStore"] = a["canStore"]
    p["retentionPolicy"] = {"maxRetentionDays": a["maxRetentionDays"], "requireDeletion": a["requireDeletion"]}
    p["auditRequired"] = True
    purpose = spec["purpose"].strip()
    p["purposeLimitation"] = ("AI access prohibited. " + purpose) if spec["ai"] == "none" else purpose
    p["tags"] = ["ai-governed", f"ai-tier-{spec['ai']}"]
    labels = {"ai-access-tier": spec["ai"], "audit-reasoning-traces": "required" if a["canReason"] else "not-applicable",
              "training-permitted": "false"}
    if spec["ai"] in ("restricted", "none"):
        labels["human-review"] = "required"
    p["labels"] = labels
    return p


def mask_strategy(name, sens, role):
    if sens == "restricted":
        return "encrypt"
    if re.search(r"(_id_?number|national|passport|tax_?id|ssn|iban|account_number|card|pan|licen[cs]e|_ref$|_no$)", name):
        return "tokenize"
    if re.search(r"(birth|dob|age)", name):
        return "k_anonymity"
    return "mask"


def build_policy(t, spec, cols_spec, binding):
    layer, kind, team = t["layer"], spec["kind"], team_of(spec)
    classification = spec["class"].capitalize()
    sens_cols = [(r[0], r[4], r[3]) for r in cols_spec if r[4] in ("pii", "restricted")]
    mask_cols = [(n, s_, r_) for n, s_, r_ in sens_cols
                 if s_ == "pii" or r_ in ("key", "fk", "attr")]
    readers = [f"group:{team}-consumers", "group:fs-data-stewards"]
    if spec["ai"] != "none":
        readers.append("serviceaccount:fs-ai-agent-gateway")
    policy = {
        "authn": "oauth2" if kind == "api" else ("iam" if layer == "bronze" else "oidc"),
        "authz": {
            "readers": readers,
            "writers": [f"serviceaccount:fs-{layer}-{t['domain_slug'].replace('_', '-')}-pipeline"],
        },
    }
    if sens_cols:
        names = [n for n, _, _ in sens_cols]
        policy["authz"]["columnRestrictions"] = [
            {"principal": "group:fs-general-consumers", "columns": names, "access": "deny",
             "tags": ["sensitive-columns"]},
            {"principal": "group:fs-sensitive-data-approved", "columns": names, "access": "allow",
             "tags": ["sensitive-columns"]},
        ]
        if mask_cols:
            policy["privacy"] = {"masking": [
                {"column": n, "strategy": mask_strategy(n, s_, r_), "tags": [s_]} for n, s_, r_ in mask_cols
            ]}
    policy["classification"] = classification
    policy["agentPolicy"] = build_agent_policy(t, spec)
    return policy


def build_semantics(t, spec, cols):
    slug, team = t["slug"], team_of(spec)
    lat = spec["latency"]
    colspec = {r[0]: r for r in spec["cols"]}
    pk = spec["pk"]
    entities, dims, measures = [], [], []
    if len(pk) == 1:
        entities.append({"name": pk[0], "type": "primary", "expr": pk[0],
                         "description": colspec[pk[0]][5]})
    else:
        entities.append({"name": f"{slug}_key", "type": "primary",
                         "expr": "CONCAT_WS('|', " + ", ".join(pk) + ")",
                         "description": "Composite business key: " + ", ".join(pk) + "."})
    for r in spec["cols"]:
        name, typ, role = r[0], r[1], r[3]
        if role == "fk":
            entities.append({"name": name, "type": "foreign", "expr": name, "description": r[5]})
        elif role == "dim" and len(dims) < 8:
            dims.append({"name": name, "type": "categorical", "expr": name, "description": r[5]})
        elif role == "time":
            gran = "day" if typ == "DATE" else ("minute" if lat in ("realtime", "near_realtime") else "hour")
            dims.append({"name": name, "type": "time", "expr": name, "description": r[5],
                         "typeParams": {"timeGranularity": gran}})
        elif role.startswith("measure:") and len(measures) < 8:
            agg = role.split(":", 1)[1]
            m = {"name": name, "description": r[5], "agg": agg, "expr": name, "createMetric": True}
            if spec["time"]:
                m["aggTimeDimension"] = spec["time"]
            measures.append(m)
    sem = {"name": f"{slug}_semantic_model",
           "description": f"Semantic model for {t['name']} ({t['id']}); definitions are machine-readable so agents do not have to infer business meaning.",
           "defaultAggTimeDimension": spec["time"], "entities": entities}
    if dims:
        sem["dimensions"] = dims
    if measures:
        sem["measures"] = measures
    metrics = []
    for m in spec.get("metrics", []):
        e = {"name": m["name"], "description": m["description"], "type": m["type"]}
        if m["type"] == "simple":
            e["measure"] = m["measure"]
        else:
            e["numerator"], e["denominator"] = m["numerator"], m["denominator"]
        e["owner"] = team
        metrics.append(e)
    if metrics:
        sem["metrics"] = metrics
    sem["tags"] = ["semantic-model", "agent-consumable"]
    return sem


def build_sovereignty(t, spec, has_pii):
    j = L.JURIS[spec["juris"]]
    sov = {"jurisdiction": spec["juris"], "allowedRegions": list(j["allowed"]), "deniedRegions": list(j["denied"]),
           "dataResidency": not spec["xborder"], "crossBorderTransfer": bool(spec["xborder"])}
    if spec["xborder"]:
        sov["transferMechanisms"] = list(j["mechanisms"])
    if has_pii:
        sov["regulatoryFramework"] = list(j["fw"])
    sov["enforcementMode"] = "strict"
    sov["validationRequired"] = True
    tags = [f"jurisdiction-{j['gov']}"] + list(spec["regs"])
    sov["tags"] = list(dict.fromkeys(tags))
    labels = {"residency-model": "cross-border-permitted" if spec["xborder"] else "in-jurisdiction-only"}
    if spec["regs"]:
        labels["regulatory-scope"] = ",".join(spec["regs"])
    sov["labels"] = labels
    return sov


def impact_of(token):
    tl = token.lower()
    if re.search(r"regulat|ecb|eba|fincen|sec\b|finra|repositor|nca|fca|boe|srb|tax authority|central bank|sdr|dtcc|pillar 3|public|investors", tl):
        return "critical"
    if re.search(r"engine|hub|ledger|core banking|settlement|clearing|payment|risk|treasury|compliance|aml|control|audit|custod|ccp|csm|rtgs|dashboard", tl):
        return "high"
    return "medium"


def slug_token(tok):
    s = re.sub(r"[^a-z0-9]+", "_", tok.lower()).strip("_")
    return s or "consumer"


def build_lineage(t, taxo, consumers_of):
    up = []
    rel = "aggregation" if t["tier"] == "Aggregate" else "direct_consumption"
    for u in t["up_dp"]:
        up.append({"productId": taxo[u]["contract_id"], "exposeId": taxo[u]["expose_id"], "relationship": rel,
                   "tags": ["taxonomy-declared"]})
    down = []
    seen = set()
    for tok in t["down_tokens"]:
        c = slug_token(tok)
        if c not in seen:
            seen.add(c)
            down.append({"consumer": c, "impact": impact_of(tok), "labels": {"source": "taxonomy-lineage"}})
    for d in consumers_of.get(t["id"], []):
        down.append({"consumer": taxo[d]["contract_id"], "impact": "high", "labels": {"source": "taxonomy-lineage"}})
    lin = {"granularity": "table_level"}
    if up:
        lin["upstream"] = up
    if down:
        lin["downstream"] = down
    lin["labels"] = {"upstream-systems": "; ".join(t["up_sys"]) if t["up_sys"] else "none-declared",
                     "taxonomy-lineage": t["lineage"]}
    return lin


def build_contract(t, spec, taxo, consumers_of):
    layer, team = t["layer"], team_of(spec)
    cols = build_columns(spec, layer)
    binding = binding_for(t, spec)
    has_pii = any(r[4] == "pii" for r in spec["cols"])
    crit = "high" if spec["class"] in ("confidential", "restricted") or spec["regs"] else "medium"
    if spec["class"] == "public":
        crit = "low"
    ret = spec["retention"]
    lat_tag = {"realtime": "real-time", "near_realtime": "near-real-time", "intraday": "intraday",
               "daily": "daily-batch", "periodic": "periodic"}[spec["latency"]]
    fs_tags = ["financial-services", layer, L.LAYER_ROLE[layer], t["domain_slug"].replace("_", "-"),
               f"class-{spec['class']}", lat_tag] + list(spec["regs"]) + (["pii"] if has_pii else [])
    fs_tags = list(dict.fromkeys(fs_tags))
    slug_dash = t["domain_slug"].replace("_", "-")
    docs_base = f"https://data-products.{EXAMPLE_DOMAIN}/financial-services/{layer}/{t['slug'].replace('_', '-')}"

    desc_core = t["description"].rstrip(".") + "."
    doc = {}
    doc["fluidVersion"] = Q("0.7.2")
    doc["kind"] = "DataProduct"
    doc["id"] = t["contract_id"]
    doc["name"] = t["name"]
    doc["description"] = (f"{desc_core} {t['tier']}-tier data product ({L.LAYER_ROLE[layer]}, {layer} layer) in the "
                          f"{spec['subdomain']} subdomain, taxonomy reference {t['id']}.")
    doc["domain"] = t["section"]
    doc["tags"] = fs_tags
    doc["labels"] = {
        "taxonomy-id": t["id"].lower(), "taxonomy-section": str(t["section_no"]), "taxonomy-tier": t["tier"].lower(),
        "industry": "financial-services", "layer": layer, "criticality": crit,
        "data-classification": spec["class"], "jurisdiction": spec["juris"],
        "retention": ret, "owner-team": team, "generated-by": "fluid-industry-accelerators",
    }
    doc["metadata"] = {
        "layer": layer,
        "owner": {"team": team, "email": f"{team}@{EXAMPLE_DOMAIN}", "slack": f"#{team}", "oncall": f"{team}-oncall"},
        "createdAt": CREATED_AT,
        "businessContext": {"domain": t["section"], "subdomain": spec["subdomain"],
                            "businessCapability": spec["capability"], "valueStream": t["value_stream"]},
    }
    if t["up_dp"]:
        doc["consumes"] = [{
            "productId": taxo[u]["contract_id"], "exposeId": taxo[u]["expose_id"], "versionConstraint": "^1.0.0",
            "qosExpectations": {"freshnessMax": spec.get("fresh") or L.FRESHNESS[spec["latency"]], "minCompleteness": 0.99},
            "purpose": f"{taxo[u]['name']} ({u}) is a declared upstream of {t['name']} in the taxonomy lineage.",
        } for u in t["up_dp"]]

    expose = {}
    expose["exposeId"] = t["expose_id"]
    expose["title"] = t["name"]
    expose["description"] = f"{desc_core} Serves {spec['capability'].lower()}."
    expose["version"] = "1.0.0"
    expose["kind"] = spec["kind"]
    expose["tags"] = fs_tags[:]
    expose["labels"] = {"sensitivity": spec["class"], "retention": ret, "data-category": L.LAYER_ROLE[layer],
                        "refresh-class": spec["latency"].replace("_", "-")}
    expose["binding"] = binding
    guarantees = {"compatibility": "strict" if (layer == "gold" and t["section_no"] == 7) else "backward",
                  "evolution": ["additive_columns", "nullable_to_required_disallowed", "field_removal_with_notice"]}
    expose["contract"] = {"schema": cols, "guarantees": guarantees, "dq": build_dq(t, spec, cols, team)}
    expose["qos"] = build_qos(t, spec)
    expose["policy"] = build_policy(t, spec, spec["cols"], binding)
    expose["semantics"] = build_semantics(t, spec, cols)
    expose["lifecycle"] = {"state": "preview", "retention": ret}
    expose["observability"] = {
        "defaultSLIs": {
            "enabled": True,
            "freshness": {"enabled": True, "threshold": spec.get("fresh") or L.FRESHNESS[spec["latency"]], "severity": "warning"},
            "completeness": {"enabled": True, "threshold": 0.995, "severity": "warning"},
            "latency": {"enabled": True, "threshold": L.LATENCY_P95[spec["latency"]], "percentile": 95, "severity": "warning"},
        },
        "metrics": [
            {"name": "record_count", "source": "platform.table_stats.record_count"},
            {"name": "max_data_age_seconds", "source": "platform.table_stats.max_data_age", "sli": "freshness"},
        ],
        "onBreach": [
            {"type": "slack", "channel": f"#{team}", "severity": "warning"},
            {"type": "pagerduty", "target": f"{team}-oncall", "severity": "critical"},
        ],
    }
    expose["docs"] = {"homepage": docs_base, "dictionary": docs_base + "/dictionary"}
    doc["exposes"] = [expose]
    doc["lineage"] = build_lineage(t, taxo, consumers_of)
    doc["schemaEvolution"] = {
        "strategy": "semantic_versioning", "compatibility": "backward_compatible",
        "changePolicy": {"changeWindowDays": {"bronze": 14, "silver": 30, "gold": 60}[layer],
                         "approvalRequired": True, "approvers": [team, "fs-data-governance-council"]},
    }
    doc["lifecycle"] = {"state": "preview", "retention": ret,
                        "deprecationPolicy": {"noticePeriod": "P90D", "contact": f"{team}@{EXAMPLE_DOMAIN}"}}
    doc["docs"] = {"homepage": docs_base, "runbook": docs_base + "/runbook", "dictionary": docs_base + "/dictionary",
                   "changeLog": docs_base + "/changelog"}
    doc["sovereignty"] = build_sovereignty(t, spec, has_pii)
    res = resource_ref(binding)
    doc["accessPolicy"] = {"grants": [
        {"principal": f"group:{team}-consumers", "permissions": ["read", "select", "query"], "resources": [res]},
        {"principal": f"serviceaccount:fs-{layer}-{slug_dash}-pipeline",
         "permissions": ["write", "insert", "update"], "resources": [res]},
    ]}
    header = (
        "# FLUID data product contract - Financial Services industry accelerator (schema v0.7.2)\n"
        f"# Taxonomy : {t['id']} | Section {t['section_no']}: {t['section']}\n"
        f"# Tier     : {t['tier']} -> layer: {layer} ({L.LAYER_ROLE[layer]})\n"
        f"# Lineage  : {t['lineage']}\n"
        "# Bindings, owners, URLs and mailboxes are illustrative placeholders (example.com); replace before deployment.\n"
    )
    return doc, header


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--report", default="")
    args = ap.parse_args()

    taxo_list = L.load_taxonomy()
    taxo = L.by_id(taxo_list)
    specs = L.load_specs(args.specs)
    only = set(args.only.split(",")) if args.only else None

    consumers_of = collections.defaultdict(list)
    for p in taxo_list:
        for u in p["up_dp"]:
            consumers_of[u].append(p["id"])

    written, missing = [], []
    for t in taxo_list:
        if only and t["id"] not in only:
            continue
        spec = specs.get(t["id"])
        if not spec:
            missing.append(t["id"])
            continue
        doc, header = build_contract(t, spec, taxo, consumers_of)
        path = os.path.join(args.out, t["relpath"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(header)
            f.write(dump(doc))
        written.append({"id": t["id"], "path": path, "layer": t["layer"], "contract_id": t["contract_id"]})
    if args.report:
        json.dump({"written": written, "missing_specs": missing}, open(args.report, "w"), indent=1)
    print(f"wrote {len(written)} contracts; {len(missing)} taxonomy items without a spec (skipped)")


if __name__ == "__main__":
    main()

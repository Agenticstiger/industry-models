#!/usr/bin/env python3
"""Generator for the Finance and Procurement (finance-procurement) industry horizontal (copied from the shipping-logistics generator, skill 1.10.0).

Emits one FLUID data-product contract (fluidVersion 0.7.6) per definition in
products/DPnnn.json, and the catalogue.csv, in the same style as the
Financial Services pack: Databricks Unity Catalog delta_table bindings,
Redpanda Kafka acquisition builds on event-sourced products, derived DQ
rules, OSI-aligned semantics, AI-agent policy and EU data residency.
Check each definition first with check_product.py.

    python skills/industry-model-builder/scripts/check_product.py --products workbench/finance-procurement/products --industry workbench/finance-procurement/industry.yaml --all
    python workbench/finance-procurement/generate.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from forge_policy import forge_027, forge_050  # noqa: E402  (Forge 0.27.0 policy rules and the 0.50.3 strict adapter, shared by every pack)
from products import PRODUCTS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "finance-procurement"
REPO_URL = "https://github.com/Agenticstiger/industry-models/blob/main"
FLUID_VERSION = "0.7.6"
CREATED_AT = "2026-12-14T00:00:00Z"
REGION = "eu-central-1"
ALLOWED_REGIONS = ["eu-central-1", "eu-west-1"]
DENIED_REGIONS = ["us-east-1", "us-west-2", "ap-southeast-1"]

QOS = {
    "streaming": {
        "availability": "99.9%", "freshnessSLO": "PT15M", "dataLossSLO": "RPO <= 15 minutes",
        "latencyP95": "PT5S", "completenessTarget": 0.98, "errorBudget": 0.02,
        "freshness_window": "PT15M", "dq_freshness": "Latest record must be no older than PT15M (streaming refresh class).",
    },
    "hourly": {
        "availability": "99.5%", "freshnessSLO": "PT2H", "dataLossSLO": "RPO <= 2 hours",
        "latencyP95": "PT10S", "completenessTarget": 0.99, "errorBudget": 0.01,
        "freshness_window": "PT2H", "dq_freshness": "Latest record must be no older than PT2H (hourly refresh class).",
    },
    "daily": {
        "availability": "99.5%", "freshnessSLO": "PT26H", "dataLossSLO": "RPO <= 24 hours",
        "latencyP95": "PT10S", "completenessTarget": 0.995, "errorBudget": 0.005,
        "freshness_window": "PT26H", "dq_freshness": "Latest record must be no older than PT26H (daily refresh class).",
    },
    "monthly": {
        "availability": "99.0%", "freshnessSLO": "P35D", "dataLossSLO": "RPO <= 24 hours",
        "latencyP95": "PT30S", "completenessTarget": 0.995, "errorBudget": 0.005,
        "freshness_window": "P35D", "dq_freshness": "Latest record must be no older than P35D (monthly refresh class).",
    },
}

# FLUID 0.7.3+ Data Mesh product type; must agree with metadata.layer.
PRODUCT_TYPE = {"bronze": "SDP", "silver": "ADP", "gold": "CDP"}

AI_TIERS = {
    "open": {
        "maxTokensPerRequest": 16384, "maxTokensPerDay": 2000000,
        "allowed": ["inference", "reasoning", "analysis", "summarization", "classification", "qa", "rag"],
    },
    "controlled": {
        "maxTokensPerRequest": 8192, "maxTokensPerDay": 1000000,
        "allowed": ["inference", "reasoning", "analysis", "summarization", "classification", "qa", "rag"],
    },
    "restricted": {
        "maxTokensPerRequest": 4096, "maxTokensPerDay": 250000,
        "allowed": ["inference", "reasoning", "analysis", "qa"],
    },
    # reference/05 section 5: tier none (biometrics, secrets, card data) - agents may do nothing; the AI agent gateway is
    # neither a reader nor a grantee (added in the contact-centre run: voiceprint consent register)
    "none": {"allowed": []},
}
ALL_USES = ["inference", "reasoning", "analysis", "summarization", "classification", "embedding", "search", "qa",
            "code_generation", "fine_tuning", "training", "rag"]


class _Dumper(yaml.SafeDumper):
    pass


def _str_representer(dumper, data):
    if "\n" in data:
        return dumper.represent_scalar("tag:yaml.org,2002:str", data, style="|")
    return dumper.represent_scalar("tag:yaml.org,2002:str", data)


_Dumper.add_representer(str, _str_representer)


def by_ref(ref: str) -> dict:
    for p in PRODUCTS:
        if p["ref"] == ref:
            return p
    raise KeyError(ref)


def product_id(p: dict) -> str:
    # Namespaced by pack (fp_), as the horizontals are: vertical product names (Legal Entity Register) recur across packs and
    # design, and contract ids must be unique across the repository (check_repo found 11 collisions). Skill 1.6.0 rule.
    return f"{p['layer']}.fp_{p['schema_name']}.{p['table']}_v1"


def expose_id(p: dict) -> str:
    return p["table"]


def owner(p: dict) -> dict:
    team = p["owner_team"]
    return {
        "team": team,
        # Set by the environment that emails it, never a placeholder address (forge_policy.forge_050 writes the same).
        "email": "{{ env.FLUID_OWNER_EMAIL }}",
        "slack": f"#{team}",
        "oncall": f"{team}-oncall",
    }


def base_tags(p: dict) -> list:
    tags = [
        "finance-procurement", p["layer"],
        {"bronze": "source-aligned", "silver": "domain-aggregated", "gold": "consumer-aligned"}[p["layer"]],
        p["schema_name"].replace("_", "-"),
        f"class-{p['classification']}",
        f"{p['refresh']}-refresh",
        "databricks", "unity-catalog",
    ]
    if p.get("topic"):
        tags += ["redpanda", "kafka-sourced", "event-driven"]
    if p.get("product_kind"):  # horizontal pack (reference/11): anchor, core or overlay, and the industry it serves
        tags += [f"kind-{p['product_kind']}", f"scope-{p.get('industry_scope', 'universal')}"]
    tags += [t.lower().replace(" ", "-").replace(";", "") for t in p.get("standard_tags", [])]
    return tags


def labels(p: dict) -> dict:
    return {
        "taxonomy-id": p["ref"].lower(),
        "taxonomy-domain": p["domain_code"],
        "industry": "finance-procurement",
        "layer": p["layer"],
        "criticality": p["criticality"],
        "data-classification": p["classification"],
        "jurisdiction": "EU",
        "retention": p["retention"],
        "owner-team": p["owner_team"],
        "business-value": p["business_value"],
        "grain": p["grain"],
        "consumers": ", ".join(p["consumers"]),
        "generated-by": "industry-models",
        "standards": "; ".join(p["standards"]),
        "source-platform": "redpanda-kafka" if p.get("topic") else "databricks-lakehouse",
        **({"product-kind": p["product_kind"], "industry-scope": p.get("industry_scope", "universal")}
           if p.get("product_kind") else {}),
        **({"binds-to": "; ".join(p["binds_to"])} if p.get("binds_to") else {}),
    }


def column_yaml(p: dict, c: dict) -> dict:
    out = {
        "name": c["name"],
        "type": c["type"],
        "required": bool(c.get("req")),
        "description": c["desc"],
        "sensitivity": c.get("sens", "none"),
    }
    if c.get("semanticType"):
        out["semanticType"] = c["semanticType"]
    out["businessName"] = c.get("bn") or c["name"].replace("_", " ").title().replace("Id", "ID").replace("Kwh", "kWh").replace("Pct", "%").replace("Co2", "CO2").replace("Mla", "MLA").replace("Sla", "SLA").strip()
    if c.get("bd"):
        out["businessDefinition"] = c["bd"]
    rules = []
    if c.get("enum"):
        rules.append({
            "type": "enum",
            "constraint": ",".join(c["enum"]),
            "message": "Value must be one of: " + ", ".join(c["enum"]),
        })
    if c.get("regex"):
        rules.append({
            "type": "regex",
            "constraint": c["regex"],
            "message": f"Value must match pattern {c['regex']}",
        })
    if c.get("range"):
        rules.append({
            "type": "range",
            "constraint": c["range"],
            "message": c.get("range_msg") or f"Value must be {c['range']}",
        })
    if rules:
        out["validationRules"] = rules
    tags = []
    if c.get("pk"):
        tags.append("primary-key")
    if c.get("fk"):
        tags.append("foreign-key")
    if c.get("dim"):
        tags.append("dimension")
    if c.get("tdim"):
        tags.append("time-dimension")
    if c.get("tech"):
        tags.append("technical-metadata")
    if tags:
        out["tags"] = tags
    lbl = {}
    if c.get("example") is not None:
        lbl["example"] = str(c["example"])
    if c.get("syn"):
        lbl["synonyms"] = c["syn"]
    if c.get("fk"):
        ref_p = by_ref(c["fk"].split(".")[0])
        lbl["references"] = f"{product_id(ref_p)}.{c['fk'].split('.', 1)[1]}"
    if lbl:
        out["labels"] = lbl
    return out


def tech_columns() -> list:
    return [
        {"name": "_ingested_at", "type": "TIMESTAMP", "req": True, "sens": "internal", "tech": True,
         "desc": "Platform ingestion timestamp (UTC), assigned when the record landed in the lakehouse layer.",
         "bd": "When the platform received this record version; drives freshness checks and is never a business event time.",
         "bn": "Ingested At"},
        {"name": "_source_system", "type": "STRING", "req": True, "sens": "internal", "tech": True,
         "desc": "Identifier of the operational system or Redpanda topic that emitted the record.",
         "bd": "The system of record this row came from, so a steward can trace any value back to its source.",
         "bn": "Source System"},
    ]


def dq_rules(p: dict) -> dict:
    t = expose_id(p)
    cols = p["columns"]
    pk = [c["name"] for c in cols if c.get("pk")]
    required = [c["name"] for c in cols if c.get("req") and not c.get("pk") and not c.get("tech")]
    names = {c["name"] for c in cols}
    if p.get("unique"):
        # the declared business key at the grain (for example account, definition version and change time)
        key, what = list(p["unique"]), "per record"
    elif p.get("acquisition_mode") == "cdc" and "changed_at" in names:
        # a CDC stream carries one row per version: the key repeats, the key and the change time do not
        key, what = pk + ["changed_at"], "per record version (CDC)"
    else:
        key, what = pk, "per record"
    rules = [{
        "id": f"{t}_key_unique", "type": "uniqueness", "selector": ",".join(key),
        "threshold": 1.0, "operator": ">=", "severity": "critical",
        "description": f"Business key ({', '.join(key)}) must be unique {what}.",
    }]
    if required:
        rules.append({
            "id": f"{t}_required_complete", "type": "completeness", "selector": ",".join(required),
            "threshold": 1.0, "operator": ">=", "severity": "error",
            "description": "All mandatory attributes must be populated.",
        })
    rules.append({
        "id": f"{t}_freshness", "type": "freshness", "selector": "_ingested_at",
        "window": QOS[p["refresh"]]["freshness_window"], "operator": "<=", "severity": "warn",
        "description": QOS[p["refresh"]]["dq_freshness"],
    })
    for c in cols:
        if c.get("enum"):
            rules.append({
                "id": f"{t}_{c['name']}_valid", "type": "valid_values", "selector": c["name"],
                "threshold": 1.0, "operator": ">=", "severity": "error",
                "description": "Value must be one of: " + ", ".join(c["enum"]) + ".",
            })
        elif c.get("regex"):
            rules.append({
                "id": f"{t}_{c['name']}_valid", "type": "valid_values", "selector": c["name"],
                "threshold": 1.0, "operator": ">=", "severity": "error",
                "description": f"Value must match pattern {c['regex']}.",
            })
    rules.append({
        "id": f"{t}_schema_conformance", "type": "schema", "selector": "*", "severity": "error",
        "description": "Payloads must conform to the registered contract schema; incompatible changes are rejected at ingestion.",
    })
    for c in cols:
        if c.get("fk"):
            ref_p = by_ref(c["fk"].split(".")[0])
            rules.append({
                "id": f"{t}_{c['name']}_ref", "type": "valid_values", "selector": c["name"],
                "threshold": 1.0, "operator": ">=", "severity": "warn",
                "description": f"Every non-null {c['name']} must exist in {ref_p['name']} ({ref_p['ref']}).",
            })
    for extra in p.get("extra_dq", []):
        rules.append(extra)
    return {
        "rules": rules,
        "monitoring": {"enabled": True, "window": "P1D", "owner": p["owner_team"]},
    }


def binding(p: dict) -> dict:
    catalog = f"fp_{p['layer']}"
    b = {
        "platform": "databricks",
        "format": "delta_table",
        "location": {
            "database": catalog,
            "schema": p["schema_name"],
            "table": p["table"],
            "region": REGION,
        },
        "labels": {
            "deployment-mode": "mock",
            "environment": "reference",
            "unity-catalog": catalog,
        },
    }
    if p.get("partition_by"):
        b["location"]["partitionBy"] = p["partition_by"]
    return b


def builds(p: dict) -> list | None:
    t = expose_id(p)
    if p.get("topic"):
        mode = p.get("acquisition_mode", "streaming")
        build = {
            "id": f"ingest-{t.replace('_', '-')}",
            "description": (
                f"Continuously lands {p['topic']} events from the Redpanda Kafka cluster into the "
                f"governed Delta table fp_{p['layer']}.{p['schema_name']}.{t} on Databricks."
            ),
            "pattern": "acquisition",
            "engine": "kafka-connect",
            "outputs": [t],
            "execution": {
                "trigger": {"type": "continuous"},
                "runtime": {"platform": "databricks"},
            },
            "properties": {
                "source": {
                    "kind": "kafka",
                    "mode": mode,
                    "connection": {
                        "host": "${REDPANDA_BOOTSTRAP_SERVERS}",
                        "secretRef": "env://REDPANDA_SASL_CREDENTIALS",
                    },
                    "streams": [p["topic"]],
                    "reader": {"format": "json"},
                },
                "sink": {
                    "format": "delta",
                    "catalog": "unity",
                    **({"partitionBy": p["partition_by"]} if p.get("partition_by") else {}),
                },
                "delivery": {
                    "guarantee": "at_least_once",
                    "dlq": {
                        "enabled": True,
                        "sink": {
                            "format": "ndjson",
                            "location": f"/Volumes/fp_{p['layer']}/{p['schema_name']}/dlq/{t}",
                        },
                        "alertOn": ["schema_violation"],
                    },
                },
            },
            "tags": ["redpanda", "kafka", "streaming-ingest"],
            "labels": {
                "kafka-topic": p["topic"],
                "kafka-cluster": "fp-redpanda-events",
                "consumer-group": f"forge-fp-{t.replace('_', '-')}-v1",
            },
        }
        return [build]
    if p.get("build_sql"):
        return [{
            "id": f"build-{t.replace('_', '-')}",
            "description": p["build_desc"],
            "pattern": "embedded-logic",
            "engine": "spark",
            "outputs": [t],
            "execution": {
                "trigger": {"type": "continuous"},
                "runtime": {"platform": "databricks"},
            },
            "properties": {
                "language": "sql",
                "sql": p["build_sql"],
            },
            "tags": ["spark-structured-streaming", "databricks"],
        }]
    if p.get("build_schedule"):
        return [{
            "id": f"build-{t.replace('_', '-')}",
            "description": p["build_desc"],
            "pattern": "hybrid-reference",
            "engine": "dbt-databricks",
            "repository": "https://github.com/reference-fp/fp-lakehouse-dbt.git?tag=v1.0.0",
            "outputs": [t],
            "execution": {
                "trigger": {"type": "schedule", "schedule": p["build_schedule"]},
                "runtime": {"platform": "databricks"},
            },
            "properties": {"model": t},
            "tags": ["dbt", "databricks"],
        }]
    return None


def qos(p: dict) -> dict:
    q = QOS[p["refresh"]]
    return {
        "availability": q["availability"],
        "freshnessSLO": q["freshnessSLO"],
        "dataLossSLO": q["dataLossSLO"],
        "latencyP95": q["latencyP95"],
        "completenessTarget": q["completenessTarget"],
        "errorBudget": q["errorBudget"],
    }


def policy(p: dict) -> dict:
    """The expose policy, rewritten for the Forge Engine 0.27.0 Databricks rules (workbench/tools/forge_policy.py)."""
    return forge_027(_policy_raw(p))[0]


def _policy_raw(p: dict) -> dict:
    tier = p["ai_tier"]
    cfg = AI_TIERS[tier]
    readers = [f"group:fp-{c}" for c in p["consumers"] if not (tier == "none" and c == "ai-agents")] + [
        "group:fp-data-stewards"] + ([] if tier == "none" else ["group:fp-ai-agent-gateway"])
    out = {
        "authn": "iam",
        "authz": {
            "readers": readers,
            "writers": [f"group:fp-{p['layer']}-{p['schema_name']}-pipeline"],
        },
        "classification": p["classification"].capitalize(),
        "agentPolicy": {
            **({} if tier == "none" else {"maxTokensPerRequest": cfg["maxTokensPerRequest"],
                                          "maxTokensPerDay": cfg["maxTokensPerDay"]}),
            "allowedUseCases": cfg["allowed"],
            "deniedUseCases": ALL_USES if tier == "none" else ["training", "fine_tuning", "embedding"],
            "canReason": tier != "none",
            "canStore": False,
            "retentionPolicy": {"maxRetentionDays": 0, "requireDeletion": True},
            "auditRequired": True,
            "purposeLimitation": (
                f"{p['capability'][0].upper()}{p['capability'][1:]} within the {p['domain']} domain only; "
                "outputs must respect the product's classification and sovereignty policy, and no "
                "customer-facing generation, model training or fine-tuning is permitted."
            ),
            "tags": ["ai-governed", f"ai-tier-{tier}"],
            "labels": {
                "ai-access-tier": tier,
                "audit-reasoning-traces": "required",
                "training-permitted": "false",
            },
        },
    }
    masked = {m["column"] for m in p.get("masking") or []}
    # Finance and Procurement: preparers, approvers, sole traders and expense claimants are pii; bank details, inside
    # information, screening and fraud detail are restricted.
    pii = [c["name"] for c in p["columns"] if c.get("sens") in ("pii", "phi") and c["name"] not in masked]
    if pii:
        # Column-level access for personal and health data that lands unmasked (FLUID 0.7.6
        # policy.authz.columnRestrictions, enforced by `fluid apply`): only the data stewards and the personas a definition
        # names in pii_readers may read these columns; every other reader, and the AI agent gateway, sees the product
        # without them.
        kinds = sorted({c["sens"] for c in p["columns"] if c["name"] in pii})
        allow = ["data-stewards"] + [r for r in p.get("pii_readers") or [] if r != "data-stewards"]
        out["authz"]["columnRestrictions"] = [
            {"principal": f"group:fp-{r}", "columns": list(pii), "access": "allow", "tags": list(kinds)} for r in allow
        ] + [{"principal": "group:fp-ai-agent-gateway", "columns": list(pii), "access": "deny", "tags": kinds + ["ai-agents"]}]
        # (fresh lists per entry, so the YAML writer emits no &anchors)
    sec = [c["name"] for c in p["columns"] if c.get("sens") == "restricted" and c["name"] not in masked]
    if sec:
        # Restricted columns (insurance numbers, security detail, payment-integrity scores): column-restricted like
        # personal data, to the data stewards and the personas a definition names in restricted_readers (skill 1.7.0,
        # as the cyber-resilience horizontal does); the AI agent gateway is denied them.
        allow = ["data-stewards"] + [r for r in p.get("restricted_readers") or [] if r != "data-stewards"]
        out["authz"].setdefault("columnRestrictions", [])
        out["authz"]["columnRestrictions"] += [
            {"principal": f"group:fp-{r}", "columns": list(sec), "access": "allow", "tags": ["restricted"]} for r in allow
        ] + [{"principal": "group:fp-ai-agent-gateway", "columns": list(sec), "access": "deny",
              "tags": ["restricted", "ai-agents"]}]
    if p.get("masking"):
        # Pseudonymised personal data at the output port: hash keeps joins (same salt, FLUID_PII_HASH_SECRET by default),
        # and the agent (MCP) gateway drops masked columns from what it serves. The Forge Engine's policy check treats
        # personal data with no masking rule as a critical finding.
        sens = {c["name"]: c.get("sens", "pii") for c in p["columns"]}
        controller = "group"

        def rule(m: dict) -> dict:
            r = {"column": m["column"], "strategy": m.get("strategy", "hash"), "tags": [sens.get(m["column"], "pii")]}
            if r["strategy"] == "tokenize":
                r["params"] = {"key_ref": f"FLUID_TOKEN_KEY_{controller.upper()}"}
                r["labels"] = {"key-scope": "per-controller", "controller": controller}
            return r
        out["privacy"] = {"masking": [rule(m) for m in p["masking"]]}
    if p["ref"] in CONTROLLER_ROW_POLICY:
        # Registers that hold both controllers' rows (declared exceptions): each reader sees only the rows of the
        # legal entities it acts for.
        out.setdefault("privacy", {})["rowLevelPolicy"] = {
            "expression": "legal_entity_id IN (:reader_legal_entity_ids)",
            "tags": ["two-controllers"], "labels": {"rule": "row-per-legal-entity"}}
    if p["ref"] in PREPUB_ROW_GATE and any(c["name"] == "pre_publication_restricted_flag" for c in p["columns"]):
        # The PREPUB row gate (14 Dec 2026): unpublished results, forecasts and guidance
        # are possible inside information (Regulation (EU) No 596/2014 Art 7 and 18). Forge 0.27.0 maps only
        # policy.authz.rowFilters with a fixed predicate per reader (it drops privacy.rowLevelPolicy, see
        # workbench/tools/forge_policy.py), so the gate is written per reader: every reader outside the finance roles
        # that prepare, audit or announce results (INSIDER_PERSONAS, who sit on the insider lists of DP169), and the AI
        # agent gateway, reads published periods only. A persona-level approximation of the insider list until FLUID
        # maps a session check; the lists themselves live in DP166 and DP169.
        gated = [r for r in out["authz"].get("readers", [])
                 if r == "group:fp-ai-agent-gateway"
                 or (r.startswith("group:fp-") and r[len("group:fp-"):] not in INSIDER_PERSONAS
                     and r != "group:fp-data-stewards")]
        if gated:
            out["authz"]["rowFilters"] = [
                {"principal": r, "name": ("published_only_" + r.split("group:fp-")[-1].replace("-", "_"))[:63],
                 "where": "pre_publication_restricted_flag = false",
                 "description": "Insider-list row gate (MAR Art 7 and 18): unpublished results rows are hidden from readers "
                                "outside the finance roles on the insider lists (DP169 Insider List Entry, DP166 matter)."}
                for r in gated]
    return out


# No two-controller registers in this pack (the health-care rule does not apply).
CONTROLLER_ROW_POLICY: set = set()
# The 26 PREPUB products of the S1 lens review : unpublished group results,
# forecasts and guidance. Detail products that carry the flag only to inform agents (DP007 journal lines, DP112 revenue
# schedule) are not row-gated: one line is not inside information .
# Finance roles that prepare, audit or announce results and sit on the insider lists (DP169): not row-gated.
INSIDER_PERSONAS = {"chief-financial-officer", "financial-controllers", "group-reporting-teams", "accounting-teams",
                    "fpa-analysts", "tax-teams", "treasury-teams", "investor-relations", "audit-committee",
                    "internal-auditors", "external-auditors", "regulatory-finance-teams", "compliance-officers",
                    "asset-accountants"}  # S3 (R09): they prepare DP154 and DP161
PREPUB_ROW_GATE = {"DP029", "DP208", "DP209", "DP154", "DP066", "DP010", "DP025", "DP026", "DP027", "DP033", "DP034", "DP035", "DP036", "DP037", "DP042", "DP044", "DP046", "DP048", "DP050", "DP052", "DP064", "DP071", "DP072", "DP085", "DP086", "DP087", "DP095", "DP119", "DP121", "DP161", "DP166"}


def semantics(p: dict) -> dict:
    cols = {c["name"]: c for c in p["columns"]}
    entities = []
    for c in p["columns"]:
        if c.get("pk"):
            entities.append({
                "name": c["name"], "type": "primary", "expr": c["name"],
                "description": f"Primary key. {p['grain']}",
            })
        elif c.get("fk"):
            ref_p = by_ref(c["fk"].split(".")[0])
            entities.append({
                "name": c["name"], "type": "foreign", "expr": c["name"],
                "description": f"References {ref_p['name']} ({ref_p['ref']}); joins to its primary entity of the same name. {c['desc']}",
            })
    dims = []
    tdim = None
    for c in p["columns"]:
        if c.get("tdim"):
            tdim = c["name"]
            dims.append({
                "name": c["name"], "type": "time", "expr": c["name"],
                "description": c["desc"],
                "typeParams": {"timeGranularity": c.get("granularity", "day")},
            })
        elif c.get("dim"):
            dims.append({
                "name": c["name"], "type": "categorical", "expr": c["name"],
                "description": c["desc"],
            })
    measures = []
    for m in p.get("measures", []):
        mm = {
            "name": m["name"],
            "description": m["desc"],
            "agg": m["agg"],
            "expr": m.get("expr", m["name"]),
            "createMetric": False,
        }
        if tdim:
            mm["aggTimeDimension"] = tdim
        # A distinct count is never summed, so it needs no non-additive window; on a CDC or event table the window
        # would count only the entities that changed on the last date. Only sums of stocks take it.
        if m.get("non_additive") and tdim and m["agg"] != "count_distinct":
            mm["nonAdditiveDimension"] = {"name": tdim, "windowChoice": "max"}
        measures.append(mm)
    metrics = []
    for m in p.get("metrics", []):
        mm = {"name": m["name"], "description": m["desc"], "type": m.get("type", "simple")}
        if mm["type"] == "simple":
            mm["measure"] = m["measure"]
            if m.get("filter"):
                mm["filter"] = m["filter"]
        elif mm["type"] == "ratio":
            mm["numerator"] = m["numerator"]
            mm["denominator"] = m["denominator"]
        mm["owner"] = p["owner_team"]
        metrics.append(mm)
    sem = {
        "name": f"{expose_id(p)}_semantic_model",
        "description": (
            f"Business semantics of {p['name']} ({p['ref']}) for analysts, BI tools and AI agents. "
            f"Grain: {p['grain']} Exports to an Open Semantic Interchange (Apache Ossie 0.2.0.dev0 compatible) model."
        ),
    }
    if tdim:
        sem["defaultAggTimeDimension"] = tdim
    if entities:
        sem["entities"] = entities
    if dims:
        sem["dimensions"] = dims
    if measures:
        sem["measures"] = measures
    if metrics:
        sem["metrics"] = metrics
    sem["tags"] = ["semantic-model", "agent-consumable", "ossie-aligned"]
    sem["labels"] = {
        "ossie-version": "0.2.0.dev0",
        "grain": p["grain"],
        "ai-instructions": p["ai_instructions"],
        "ai-example-questions": p["ai_questions"],
        "ai-synonyms": p["ai_synonyms"],
    }
    return sem


def observability(p: dict) -> dict:
    q = QOS[p["refresh"]]
    return {
        "defaultSLIs": {
            "enabled": True,
            "freshness": {"enabled": True, "threshold": q["freshnessSLO"], "severity": "warning"},
            "completeness": {"enabled": True, "threshold": q["completenessTarget"], "severity": "warning"},
            "latency": {"enabled": True, "threshold": q["latencyP95"], "percentile": 95, "severity": "warning"},
        },
        "metrics": [
            {"name": "record_count", "source": "platform.table_stats.record_count"},
            {"name": "max_data_age_seconds", "source": "platform.table_stats.max_data_age", "sli": "freshness"},
        ],
        "onBreach": [
            {"type": "slack", "channel": f"#{p['owner_team']}", "severity": "warning"},
            {"type": "pagerduty", "target": f"{p['owner_team']}-oncall", "severity": "critical"},
        ],
    }


def consumes(p: dict) -> list | None:
    # A source-aligned product with an acquisition build is an SDP: the Forge
    # composition rules refuse upstream products on it, so bronze declares its
    # joins only as column-level references and DQ checks.
    if p["layer"] == "bronze":
        return None
    out = []
    seen = set()
    fk_targets = {c["fk"].split(".")[0]: c for c in p["columns"] if c.get("fk")}
    for ref, purpose in p.get("consumes", []):
        ref_p = by_ref(ref)
        entry = {
            "productId": product_id(ref_p),
            "exposeId": expose_id(ref_p),
            "versionConstraint": "^1.0.0",
            "purpose": purpose,
        }
        entry["tags"] = ["reference-join"] if ref in fk_targets and not p.get("derived") else ["derivation-input"]
        out.append(entry)
        seen.add(ref)
    for ref, c in fk_targets.items():
        if ref not in seen and ref != p["ref"]:
            ref_p = by_ref(ref)
            out.append({
                "productId": product_id(ref_p),
                "exposeId": expose_id(ref_p),
                "versionConstraint": "^1.0.0",
                "purpose": f"Column {c['name']} is a foreign key into {ref_p['ref']}, so this product reads that port to resolve and validate it.",
                "tags": ["reference-join"],
            })
    return out or None


def lineage(p: dict, downstream_map: dict) -> dict:
    lin = {"granularity": "table_level"}
    down = []
    for ref in downstream_map.get(p["ref"], []):
        down.append({
            "consumer": product_id(by_ref(ref)),
            "impact": "high",
            "labels": {"source": "taxonomy-lineage"},
        })
    if down:
        lin["downstream"] = down
    ups = []
    entries = consumes(p) or []
    for e in entries:
        ups.append({
            "productId": e["productId"],
            "exposeId": e["exposeId"],
            "relationship": "lookup_enrichment" if "reference-join" in e["tags"] else "aggregation",
            "tags": list(e["tags"]),
        })
    if ups:
        lin["upstream"] = ups
    lin["labels"] = {
        "upstream-systems": p["upstream_systems"],
        "taxonomy-lineage": p["taxonomy_lineage"],
    }
    return lin


def sovereignty() -> dict:
    return {
        "jurisdiction": "EU",
        "allowedRegions": list(ALLOWED_REGIONS),
        "deniedRegions": list(DENIED_REGIONS),
        "dataResidency": True,
        "crossBorderTransfer": False,
        "enforcementMode": "strict",
        "validationRequired": True,
        "tags": ["jurisdiction-eu", "data-residency"],
        "labels": {
            "residency-model": "in-region-only",
            "regulatory-scope": "eu-accounting-tax-payments-procurement-and-ai-rules,gdpr-data-residency",
        },
    }


def access_policy(p: dict) -> dict:
    # Unity Catalog grants carry neither resource scoping nor conditions, and
    # have no serviceAccount counterpart: group principals, whole-product scope.
    grants = []
    for c in p["consumers"]:
        grants.append({
            "principal": f"group:fp-{c}",
            "permissions": ["read", "select", "query"],
        })
    if p["ai_tier"] != "none":
        grants.append({
            "principal": "group:fp-ai-agent-gateway",
            "permissions": ["read", "select", "query"],
        })
    grants.append({
        "principal": "group:fp-data-stewards",
        "permissions": ["read", "manage"],
    })
    grants.append({
        "principal": f"group:fp-{p['layer']}-{p['schema_name']}-pipeline",
        "permissions": ["write", "insert", "update"],
    })
    return {"grants": grants}


def contract_doc(p: dict, downstream_map: dict) -> dict:
    t = expose_id(p)
    file_rel = f"finance-procurement/{p['layer']}/{p['ref'].lower()}_{t}.fluid.yaml"
    docs = {
        "homepage": f"{REPO_URL}/{file_rel}",
        "dictionary": f"{REPO_URL}/finance-procurement/{p['layer']}/README.md",
    }
    cols = [column_yaml(p, c) for c in p["columns"]] + [column_yaml(p, c) for c in tech_columns()]
    expose = {
        "exposeId": t,
        "title": p["name"],
        "description": f"{p['business_value']} Grain: {p['grain']}",
        "version": "1.0.0",
        "kind": "table",
        "tags": base_tags(p),
        "labels": {
            "sensitivity": p["classification"],
            "retention": p["retention"],
            "data-category": {"bronze": "source-aligned", "silver": "domain-aggregated", "gold": "consumer-aligned"}[p["layer"]],
            "refresh-class": p["refresh"],
        },
        "binding": binding(p),
        "contract": {
            "schema": cols,
            "guarantees": {
                "compatibility": "backward",
                "evolution": ["additive_columns", "nullable_to_required_disallowed", "field_removal_with_notice"],
            },
            "dq": dq_rules(p),
        },
        "qos": qos(p),
        "policy": policy(p),
        "semantics": semantics(p),
        "lifecycle": {"state": "preview", "retention": p["retention"]},
        "observability": observability(p),
        "docs": docs,
    }
    doc = {
        "fluidVersion": FLUID_VERSION,
        "kind": "DataProduct",
        "id": product_id(p),
        "name": p["name"],
        "description": p["description"],
        "domain": p["domain"],
        "tags": base_tags(p),
        "labels": labels(p),
        "metadata": {
            "layer": p["layer"].capitalize(),
            "productType": PRODUCT_TYPE[p["layer"]],
            "owner": owner(p),
            "createdAt": CREATED_AT,
            "businessContext": {
                "domain": p["domain"],
                "subdomain": p["subdomain"],
                "businessCapability": p["capability"],
                "valueStream": p["value_stream"],
            },
        },
        "exposes": [expose],
    }
    b = builds(p)
    if b:
        doc["builds"] = b
    cons = consumes(p)
    if cons:
        doc["consumes"] = cons
    doc["lineage"] = lineage(p, downstream_map)
    doc["schemaEvolution"] = {
        "strategy": "semantic_versioning",
        "compatibility": "backward_compatible",
        "changePolicy": {
            "changeWindowDays": 14,
            "approvalRequired": True,
            "approvers": [p["owner_team"], "fp-data-governance-council"],
        },
    }
    doc["lifecycle"] = {
        "state": "preview",
        "retention": p["retention"],
        # No contact, for the same reason as metadata.owner.email (see owner()).
        "deprecationPolicy": {"noticePeriod": "P90D"},
    }
    doc["docs"] = {**docs, "changeLog": f"https://github.com/Agenticstiger/industry-models/commits/main/{file_rel}"}
    doc["sovereignty"] = sovereignty()
    doc["accessPolicy"] = access_policy(p)
    return forge_050(doc)


def header(p: dict) -> str:
    source = f"Redpanda Kafka topic {p['topic']}" if p.get("topic") else "Databricks lakehouse (derived)"
    return "\n".join([
        f"# FLUID data product contract - Finance and Procurement industry horizontal (schema v{FLUID_VERSION})",
        f"# Taxonomy  : {p['ref']} | {p['domain']}",
        f"# Tier      : {'Source' if p['layer'] == 'bronze' else 'Domain' if p['layer'] == 'silver' else 'Consumer/Agent'} -> layer: {p['layer']}",
        f"# Source    : {source} -> Databricks Unity Catalog fp_{p['layer']}.{p['schema_name']}.{p['table']} (Delta)",
        f"# Lineage   : {p['taxonomy_lineage']}",
        f"# Grain     : {p['grain']}",
        f"# Standards : {'; '.join(p['standards'])}",
        "# Semantics : OSI-aligned (Apache Ossie 0.2.0.dev0 compatible) - see exposes[0].semantics",
    ]) + "\n"


def write_catalogue(docs: dict) -> None:
    rows = []
    for p in PRODUCTS:
        doc = docs[p["ref"]]
        ex = doc["exposes"][0]
        sem = ex.get("semantics", {})
        upstream = len(doc.get("consumes") or [])
        rows.append({
            "id": p["ref"],
            "name": p["name"],
            "layer": p["layer"],
            "domain": p["domain"],
            "subdomain": p["subdomain"],
            "kind": "table",
            "refresh": p["refresh"],
            "classification": p["classification"],
            "ai_tier": p["ai_tier"],
            "jurisdiction": "EU",
            "retention": p["retention"],
            "columns": len(ex["contract"]["schema"]),
            "measures": len(sem.get("measures", [])),
            "kpi_metrics": len(sem.get("metrics", [])),
            "upstream_products": upstream,
            "grain": p["grain"],
            "standards": "; ".join(p["standards"]),
            "consumers": "; ".join(p["consumers"]),
            "summary": p["description"],
            "contract": f"finance-procurement/{p['layer']}/{p['ref'].lower()}_{p['table']}.fluid.yaml",
        })
    with (PACK / "catalogue.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


LAYER_INTRO = {
    "bronze": ("# SDP: Source-aligned data products\n\n"
               "The `bronze/` folder holds the pack's source-aligned data products (SDPs). Immutable events and mastered records as emitted by the operational systems, the master-data hub and the "
               "industry books of record (through anchors) (taxonomy tier: **Source**), accepted from Redpanda Kafka topics (`builds[].pattern: acquisition`, "
               "`source.kind: kafka`, continuous, at-least-once with a DLQ) and landed as governed Delta tables in Databricks "
               "Unity Catalog (`fp_bronze`)."),
    "silver": ("# ADP: Aggregate data products\n\n"
               "The `silver/` folder holds the pack's aggregate data products (ADPs). Conformed domain truth (taxonomy tier: **Domain**): operational event feeds from Redpanda joined to the SDP "
               "spines and masters, mastered per business entity, or derived with dbt. Governed Delta tables in Databricks "
               "Unity Catalog (`fp_silver`)."),
    "gold": ("# CDP: Consumer-aligned data products\n\n"
             "The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured "
             "Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`fp_gold`)."),
}


def write_layer_readmes() -> None:
    ind = yaml.safe_load((Path(__file__).parent / "industry.yaml").read_text(encoding="utf-8"))
    order = [d["title"] for d in ind.get("domains", [])]
    for layer in ("bronze", "silver", "gold"):
        ps = [p for p in PRODUCTS if p["layer"] == layer]
        lines = [LAYER_INTRO[layer], "", f"{len(ps)} data products. Back to the [pack](../README.md).", ""]
        doms = sorted({p["domain"] for p in ps}, key=lambda d: order.index(d) if d in order else 99)
        for d in doms:
            dp = [p for p in ps if p["domain"] == d]
            lines += [f"## {d} ({len(dp)})", "", "| ID | Data product | Grain | Refresh | Class | AI tier |", "|---|---|---|---|---|---|"]
            for p in dp:
                f = f"{p['ref'].lower()}_{p['table']}.fluid.yaml"
                lines.append(f"| {p['ref']} | [{p['name']}]({f}) | {p['grain']} | {p['refresh']} | {p['classification']} | {p['ai_tier']} |")
            lines.append("")
        (PACK / layer / "README.md").write_text("\n".join(lines), encoding="utf-8")
        print(f"wrote {(PACK / layer / 'README.md').relative_to(ROOT)}")


def write_pack_readme() -> None:
    """The pack README from README_TEMPLATE.md, with every count and the domain table taken from the definitions."""
    here = Path(__file__).parent
    ind = yaml.safe_load((here / "industry.yaml").read_text(encoding="utf-8"))
    tpl = (here / "README_TEMPLATE.md").read_text(encoding="utf-8")
    n_uc = len(list((PACK / "use-cases").glob("*/*.usecase.yaml")))
    rows = []
    for d in ind.get("domains", []):
        ps = [p for p in PRODUCTS if p["domain"] == d["title"]]
        if ps:
            c = {l: sum(1 for p in ps if p["layer"] == l) for l in ("bronze", "silver", "gold")}
            rows.append(f"| {d['title']} | {c['bronze']} | {c['silver']} | {c['gold']} |")
    sectors = ", ".join(s_["name"] for s_ in ind.get("sectors", []))
    text = tpl.format(
        n_products=len(PRODUCTS), n_use_cases=n_uc, fluid_version=FLUID_VERSION,
        forge_version=ind.get("forge_version_pinned", "0.27.0"), sectors=sectors, n_domains=len(rows),
        n_bronze=sum(1 for p in PRODUCTS if p["layer"] == "bronze"), n_silver=sum(1 for p in PRODUCTS if p["layer"] == "silver"),
        n_gold=sum(1 for p in PRODUCTS if p["layer"] == "gold"), domain_table="\n".join(rows))
    (PACK / "README.md").write_text(text, encoding="utf-8")
    print(f"wrote {(PACK / 'README.md').relative_to(ROOT)}")


def main() -> None:
    downstream_map: dict[str, list] = {}
    for p in PRODUCTS:
        for ref, _ in p.get("consumes", []):
            downstream_map.setdefault(ref, []).append(p["ref"])
        for c in p["columns"]:
            if c.get("fk"):
                ref = c["fk"].split(".")[0]
                if p["ref"] not in downstream_map.get(ref, []):
                    downstream_map.setdefault(ref, []).append(p["ref"])
    docs = {}
    for p in PRODUCTS:
        doc = contract_doc(p, downstream_map)
        docs[p["ref"]] = doc
        out = PACK / p["layer"] / f"{p['ref'].lower()}_{p['table']}.fluid.yaml"
        out.parent.mkdir(parents=True, exist_ok=True)
        body = yaml.dump(doc, Dumper=_Dumper, sort_keys=False, allow_unicode=True, width=110, default_flow_style=False)
        out.write_text(header(p) + body, encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")
    write_catalogue(docs)
    print(f"wrote {(PACK / 'catalogue.csv').relative_to(ROOT)}")
    write_layer_readmes()
    if "--readme" in sys.argv:  # after the use cases are emitted, so the use-case count is right
        write_pack_readme()


if __name__ == "__main__":
    main()

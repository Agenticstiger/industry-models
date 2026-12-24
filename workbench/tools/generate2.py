#!/usr/bin/env python3
"""Generator v2: spec + expert-review enrichment -> client-grade FLUID v0.7.2 contracts.

Usage:
  generate2.py --specs DIR --enrich DIR --out ROOT [--only DP001,DP002] [--catalog catalog.json] [--drop-log log.json]

- Uses the REVISED spec from the enrichment when a product was reviewed, else the original spec.
- Adds: business definitions, column definitions/examples/synonyms, OSI-aligned semantic model (entities, dimensions,
  measures with semi-additive handling, KPI metrics, AI context), lineage + consumes (taxonomy-declared and proposed),
  referential labels and DQ rules, persona-based access, real repo documentation links, sample record header.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402
import generate as G  # noqa: E402

REPO_URL = os.environ.get("FS_REPO_URL", "https://github.com/Agenticstiger/industry-models")
OSSIE_VERSION = "0.2.0.dev0"
RANK = {"bronze": 0, "silver": 1, "gold": 2}


# --------------------------------------------------------------------------------------------------
def load_enrichment(enrich_dir):
    out = {}
    for f in sorted(glob.glob(os.path.join(enrich_dir, "*.json"))):
        for o in json.load(open(f)):
            out[o["id"]] = o
    return out


def build_edges(taxo_list, taxo, enrich, drop_log):
    """Merge taxonomy-declared and proposed upstream edges; drop any proposed edge that would create a cycle."""
    edges = {t["id"]: [] for t in taxo_list}
    adj = collections.defaultdict(set)  # upstream -> set(downstream)

    def reaches(a, b):  # does a reach b through downstream links?
        seen, stack = set(), [a]
        while stack:
            x = stack.pop()
            if x == b:
                return True
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        return False

    upward = []
    for t in taxo_list:  # taxonomy edges first (known acyclic)
        for u in t["up_dp"]:
            if RANK[taxo[u]["layer"]] > RANK[t["layer"]]:  # a product never consumes a higher layer, whoever declared it
                upward.append(f"{t['id']}<-{u}")
                continue
            edges[t["id"]].append({"id": u, "why": f"{taxo[u]['name']} ({u}) is a declared upstream of {t['name']} in the taxonomy lineage.", "basis": "taxonomy"})
            adj[u].add(t["id"])
    if upward:
        print(f"dropped {len(upward)} taxonomy-declared edges that point at a higher layer: {', '.join(upward[:8])}")
    for t in taxo_list:
        e = enrich.get(t["id"])
        if not e:
            continue
        have = {x["id"] for x in edges[t["id"]]}
        for u in e["upstream"]:
            uid = u["id"]
            if uid in have:
                continue
            if RANK[taxo[uid]["layer"]] > RANK[t["layer"]]:
                drop_log.append({"id": t["id"], "upstream": uid, "reason": "upstream layer is higher than the product's layer"})
                continue
            if reaches(t["id"], uid):
                drop_log.append({"id": t["id"], "upstream": uid, "reason": "would create a lineage cycle"})
                continue
            edges[t["id"]].append({"id": uid, "why": u["why"], "basis": "proposed"})
            adj[uid].add(t["id"])
            have.add(uid)
    return edges


def emit_type(typ):
    """Column type as the released schema spells it: the enum has `array`, not the parameterised ARRAY<...> form."""
    return "array" if typ.upper().startswith("ARRAY") else typ


def typed_example(typ, ex):
    if typ in ("INTEGER", "BIGINT"):
        return int(ex)
    if typ == "DOUBLE" or typ.startswith("DECIMAL"):
        return float(ex) if re.fullmatch(r"-?\d+\.\d+", ex) else int(ex)
    if typ == "BOOLEAN":
        return ex == "true"
    if typ in ("JSON", "ARRAY<STRING>"):
        try:
            return json.loads(ex)
        except Exception:  # noqa: BLE001
            return ex
    return ex


def semantics_v2(t, spec, E, taxo, refs, contract_ids):
    slug, team = t["slug"], G.team_of(spec)
    colspec = {r[0]: r for r in spec["cols"]}
    ecols = E["cols"]
    pk = spec["pk"]
    grain = E["grain"]
    entities, dims, measures = [], [], []
    if len(pk) == 1:
        entities.append({"name": pk[0], "type": "primary", "expr": pk[0], "description": f"Primary key. {grain}"})
        prim_name = pk[0]
    else:
        entities.append({"name": f"{slug}_key", "type": "primary",
                         "expr": "CONCAT_WS('|', " + ", ".join(pk) + ")", "description": f"Composite primary key ({', '.join(pk)}). {grain}"})
        prim_name = f"{slug}_key"
    for u in spec.get("unique", []):
        if len(u) == 1 and u[0] != prim_name and u[0] not in [e["name"] for e in entities]:
            entities.append({"name": u[0], "type": "unique", "expr": u[0], "description": f"Unique key: {ecols[u[0]]['def']}"})
    for r in spec["cols"]:
        name, typ, role = r[0], r[1], r[3]
        d = ecols[name]["def"]
        if role == "fk":
            rid = refs.get(name)
            desc = (f"References {taxo[rid]['name']} ({rid}); joins to its primary entity of the same name. {d}" if rid else d)
            same = next((e for e in entities if e["name"] == name), None)
            if same:  # a key that is also a foreign key (e.g. a unique lei that references the LEI directory): one entity, both facts
                if same["type"] == "unique" and rid:
                    same["description"] = f"Unique key, and a reference to {taxo[rid]['name']} ({rid}). {d}"[:400]
                continue
            entities.append({"name": name, "type": "foreign", "expr": name, "description": desc[:400]})
        elif role == "dim":
            dims.append({"name": name, "type": "categorical", "expr": name, "description": d})
        elif role == "time":
            gran = "day" if typ == "DATE" else ("minute" if spec["latency"] in ("realtime", "near_realtime") else "hour")
            dims.append({"name": name, "type": "time", "expr": name, "description": d, "typeParams": {"timeGranularity": gran}})
    nonadd = {n["measure"]: n for n in E["nonadd"]}
    for r in spec["cols"]:
        name, role = r[0], r[3]
        if role.startswith("measure:"):
            m = {"name": name, "description": ecols[name]["def"], "agg": role.split(":", 1)[1], "expr": name, "createMetric": True}
            if spec["time"]:
                m["aggTimeDimension"] = spec["time"]
            if name in nonadd:
                m["nonAdditiveDimension"] = {"name": nonadd[name]["dim"], "windowChoice": nonadd[name]["window"]}
            measures.append(m)
    sem = {"name": f"{slug}_semantic_model",
           "description": (f"Business semantics of {t['name']} ({t['id']}) for analysts, BI tools and AI agents. "
                           f"Grain: {grain} Exports to an Open Semantic Interchange (Apache Ossie {OSSIE_VERSION}) model."),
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
            if m.get("filter"):
                e["filter"] = m["filter"]
        elif m["type"] == "ratio":
            e["numerator"], e["denominator"] = m["numerator"], m["denominator"]
        else:
            e["inputMetrics"], e["expr"] = m["inputs"], m["expr"]
        e["owner"] = team
        metrics.append(e)
    if metrics:
        sem["metrics"] = metrics
    ai = E["ai"]
    sem["tags"] = ["semantic-model", "agent-consumable", "ossie-aligned"]
    sem["labels"] = {
        "ossie-version": OSSIE_VERSION, "grain": grain, "ai-instructions": ai["instructions"],
        "ai-example-questions": " | ".join(ai["questions"]), "ai-synonyms": "; ".join(ai["synonyms"]),
    }
    return sem


def build_columns2(spec, layer, E, refs, contract_ids, taxo):
    cols = []
    for row in spec["cols"]:
        name, typ, req, role, sens, desc = row[:6]
        ec = E["cols"][name]
        c = {"name": name, "type": emit_type(typ), "required": bool(req), "description": desc, "sensitivity": sens}
        st = G.semantic_type(name, typ, role)
        if st:
            c["semanticType"] = st
        c["businessName"] = L.title_from_col(name)
        c["businessDefinition"] = ec["def"]
        if len(row) == 7:
            c["validationRules"] = [L.parse_rule(row[6])]
        tags = G.col_tags(role, sens)
        if tags:
            c["tags"] = tags
        labels = {"example": ec["ex"]}
        if ec.get("syn"):
            labels["synonyms"] = "; ".join(ec["syn"])
        if role == "fk" and refs.get(name):
            labels["references"] = f"{contract_ids[refs[name]]}.{name}"
        c["labels"] = labels
        cols.append(c)
    for name, typ, desc in G.TECH_COLS[layer]:
        cols.append({"name": name, "type": emit_type(typ), "required": True, "description": desc, "sensitivity": "internal",
                     "businessName": L.title_from_col(name.lstrip("_")), "tags": ["technical-metadata"]})
    return cols


def build_contract2(t, spec, E, taxo, edges, consumers_of, contract_ids):
    layer, team = t["layer"], G.team_of(spec)
    j = L.JURIS[spec["juris"]]
    refs = {k: v for k, v in E["refs"].items() if v in taxo}
    cols = build_columns2(spec, layer, E, refs, contract_ids, taxo)
    binding = G.binding_for(t, spec)
    has_pii = any(r[4] == "pii" for r in spec["cols"])
    crit = "high" if spec["class"] in ("confidential", "restricted") or spec["regs"] else "medium"
    if spec["class"] == "public":
        crit = "low"
    ret = spec["retention"]
    lat_tag = {"realtime": "real-time", "near_realtime": "near-real-time", "intraday": "intraday",
               "daily": "daily-batch", "periodic": "periodic"}[spec["latency"]]
    std_tags = [L.kebab(s) for s in E["standards"] if L.KEBAB_RE.match(L.kebab(s) or "x")]
    fs_tags = list(dict.fromkeys(["financial-services", layer, L.LAYER_ROLE[layer], t["domain_slug"].replace("_", "-"),
                                  f"class-{spec['class']}", lat_tag] + list(spec["regs"]) + std_tags + (["pii"] if has_pii else [])))
    file_url = f"{REPO_URL}/blob/main/{t['relpath']}"
    layer_readme = f"{REPO_URL}/blob/main/financial-services/{layer}/README.md"
    commits_url = f"{REPO_URL}/commits/main/{t['relpath']}"

    doc = {}
    doc["fluidVersion"] = G.Q("0.7.2")
    doc["kind"] = "DataProduct"
    doc["id"] = t["contract_id"]
    doc["name"] = t["name"]
    doc["description"] = E["summary"]
    doc["domain"] = t["section"]
    doc["tags"] = fs_tags
    doc["labels"] = {
        "taxonomy-id": t["id"].lower(), "taxonomy-section": str(t["section_no"]), "taxonomy-tier": t["tier"].lower(),
        "industry": "financial-services", "layer": layer, "criticality": crit,
        "data-classification": spec["class"], "jurisdiction": spec["juris"], "retention": ret, "owner-team": team,
        "business-value": E["why"], "grain": E["grain"], "consumers": ", ".join(E["consumers"]),
        "generated-by": "industry-models",
    }
    if E["standards"]:
        doc["labels"]["standards"] = "; ".join(E["standards"])
    doc["metadata"] = {
        "layer": layer.capitalize(),
        "owner": {"team": team, "email": f"{team}@{G.EXAMPLE_DOMAIN}", "slack": f"#{team}", "oncall": f"{team}-oncall"},
        "createdAt": G.CREATED_AT,
        "businessContext": {"domain": t["section"], "subdomain": spec["subdomain"], "businessCapability": spec["capability"],
                            "valueStream": t["value_stream"]},
    }
    ed = edges[t["id"]]
    if ed:
        doc["consumes"] = [{
            "productId": contract_ids[u["id"]], "exposeId": taxo[u["id"]]["expose_id"], "versionConstraint": "^1.0.0",
            "qosExpectations": {"freshnessMax": spec.get("fresh") or L.FRESHNESS[spec["latency"]], "minCompleteness": 0.99},
            "purpose": u["why"], "labels": {"lineage-basis": u["basis"]},
        } for u in ed]

    expose = {}
    expose["exposeId"] = t["expose_id"]
    expose["title"] = t["name"]
    expose["description"] = f"{E['why']} Grain: {E['grain']}"
    expose["version"] = "1.0.0"
    expose["kind"] = spec["kind"]
    expose["tags"] = fs_tags[:]
    expose["labels"] = {"sensitivity": spec["class"], "retention": ret, "data-category": L.LAYER_ROLE[layer],
                        "refresh-class": spec["latency"].replace("_", "-")}
    expose["binding"] = binding
    guarantees = {"compatibility": "strict" if (layer == "gold" and t["section_no"] == 7) else "backward",
                  "evolution": ["additive_columns", "nullable_to_required_disallowed", "field_removal_with_notice"]}
    dq = G.build_dq(t, spec, cols, team)
    # referential integrity + reviewer-proposed rules
    for cname, rid in refs.items():
        dq["rules"].append({
            "id": f"{t['slug']}_{cname}_ref", "type": "valid_values", "selector": cname, "threshold": 1.0, "operator": ">=",
            "severity": "warn", "description": f"Every non-null {cname} must exist in {taxo[rid]['name']} ({rid}).",
        })
    for i, x in enumerate(E["dq_extra"], 1):
        r = {"id": f"{t['slug']}_check_{i}", "type": x["type"], "selector": x["selector"], "severity": x["severity"],
             "description": x["description"]}
        if x["type"] in ("accuracy", "completeness"):
            r["threshold"], r["operator"] = 0.999, ">="
        dq["rules"].append(r)
    expose["contract"] = {"schema": cols, "guarantees": guarantees, "dq": dq}
    expose["qos"] = G.build_qos(t, spec)
    policy = G.build_policy(t, spec, spec["cols"], binding)
    pers = [f"group:fs-{p}" for p in E["consumers"]]
    if spec["ai"] != "none":
        pers_ai = []
    else:
        pers_ai = []
    policy["authz"]["readers"] = list(dict.fromkeys(policy["authz"]["readers"] + pers))
    expose["policy"] = policy
    expose["semantics"] = semantics_v2(t, spec, E, taxo, refs, contract_ids)
    expose["lifecycle"] = {"state": "preview", "retention": ret}
    expose["observability"] = {
        "defaultSLIs": {
            "enabled": True,
            "freshness": {"enabled": True, "threshold": spec.get("fresh") or L.FRESHNESS[spec["latency"]], "severity": "warning"},
            "completeness": {"enabled": True, "threshold": 0.995, "severity": "warning"},
            "latency": {"enabled": True, "threshold": L.LATENCY_P95[spec["latency"]], "percentile": 95, "severity": "warning"},
        },
        "metrics": [{"name": "record_count", "source": "platform.table_stats.record_count"},
                    {"name": "max_data_age_seconds", "source": "platform.table_stats.max_data_age", "sli": "freshness"}],
        "onBreach": [{"type": "slack", "channel": f"#{team}", "severity": "warning"},
                     {"type": "pagerduty", "target": f"{team}-oncall", "severity": "critical"}],
    }
    expose["docs"] = {"homepage": file_url, "dictionary": layer_readme}
    doc["exposes"] = [expose]

    up = [{"productId": contract_ids[u["id"]], "exposeId": taxo[u["id"]]["expose_id"],
           "relationship": "aggregation" if t["tier"] == "Aggregate" else "direct_consumption",
           "tags": ["taxonomy-declared" if u["basis"] == "taxonomy" else "proposed"]} for u in ed]
    down, seen = [], set()
    for tok in t["down_tokens"]:
        c = G.slug_token(tok)
        if c not in seen:
            seen.add(c)
            down.append({"consumer": c, "impact": G.impact_of(tok), "labels": {"source": "taxonomy-lineage"}})
    for d in consumers_of.get(t["id"], []):
        down.append({"consumer": contract_ids[d["id"]], "impact": "high",
                     "labels": {"source": "taxonomy-lineage" if d["basis"] == "taxonomy" else "proposed-lineage"}})
    lin = {"granularity": "table_level"}
    if up:
        lin["upstream"] = up
    if down:
        lin["downstream"] = down
    lin["labels"] = {"upstream-systems": "; ".join(t["up_sys"]) if t["up_sys"] else "none-declared", "taxonomy-lineage": t["lineage"]}
    doc["lineage"] = lin
    doc["schemaEvolution"] = {
        "strategy": "semantic_versioning", "compatibility": "backward_compatible",
        "changePolicy": {"changeWindowDays": {"bronze": 14, "silver": 30, "gold": 60}[layer], "approvalRequired": True,
                         "approvers": [team, "fs-data-governance-council"]},
    }
    doc["lifecycle"] = {"state": "preview", "retention": ret,
                        "deprecationPolicy": {"noticePeriod": "P90D", "contact": f"{team}@{G.EXAMPLE_DOMAIN}"}}
    doc["docs"] = {"homepage": file_url, "dictionary": layer_readme, "changeLog": commits_url}
    doc["sovereignty"] = G.build_sovereignty(t, spec, has_pii)
    res = G.resource_ref(binding)
    slug_dash = t["domain_slug"].replace("_", "-")
    grants = [
        {"principal": f"group:{team}-consumers", "permissions": ["read", "select", "query"], "resources": [res]},
    ]
    sensitive = spec["class"] in ("confidential", "restricted") or has_pii
    for p in E["consumers"]:
        g = {"principal": f"group:fs-{p}", "permissions": ["read", "select", "query"], "resources": [res]}
        if sensitive:
            g["conditions"] = {"requires": ["approved-purpose", "mfa"]}
        grants.append(g)
    grants.append({"principal": "group:fs-data-stewards", "permissions": ["read", "manage"], "resources": [res]})
    grants.append({"principal": f"serviceaccount:fs-{layer}-{slug_dash}-pipeline", "permissions": ["write", "insert", "update"], "resources": [res]})
    doc["accessPolicy"] = {"grants": grants}

    sample = {}
    for r in spec["cols"]:
        try:
            sample[r[0]] = typed_example(r[1], E["cols"][r[0]]["ex"])
        except Exception:  # noqa: BLE001
            sample[r[0]] = E["cols"][r[0]]["ex"]
    header = (
        "# FLUID data product contract - Financial Services industry accelerator (schema v0.7.2)\n"
        f"# Taxonomy  : {t['id']} | Section {t['section_no']}: {t['section']}\n"
        f"# Tier      : {t['tier']} -> layer: {layer} ({L.LAYER_ROLE[layer]})\n"
        f"# Lineage   : {t['lineage']}\n"
        f"# Grain     : {E['grain']}\n"
        + (f"# Standards : {'; '.join(E['standards'])}\n" if E["standards"] else "")
        + f"# Semantics : OSI-aligned (Apache Ossie {OSSIE_VERSION} compatible) - see exposes[0].semantics\n"
        "# Example   : " + json.dumps(sample, ensure_ascii=False, separators=(", ", ": ")).replace("\n", " ") + "\n"
        "# Owners, mailboxes and bindings are illustrative placeholders (example.com / mock); replace before deployment.\n"
    )
    # wrap the long Example line into comment lines
    wrapped = []
    for ln in header.splitlines():
        if len(ln) <= 118:
            wrapped.append(ln)
        else:
            prefix = ln[:12]
            body = ln[12:]
            parts, cur = [], ""
            for tok in re.split(r"(?<=, )", body):
                if len(cur) + len(tok) > 100:
                    parts.append(cur)
                    cur = tok
                else:
                    cur += tok
            parts.append(cur)
            wrapped.append(prefix + parts[0])
            for p in parts[1:]:
                wrapped.append("#             " + p)
    return doc, "\n".join(wrapped) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--specs", required=True)
    ap.add_argument("--enrich", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--catalog", default="")
    ap.add_argument("--drop-log", default="")
    a = ap.parse_args()

    taxo_list = L.load_taxonomy()
    taxo = L.by_id(taxo_list)
    specs = L.load_specs(a.specs)
    enrich = load_enrichment(a.enrich)
    for pid, e in enrich.items():  # reviewed specs replace the originals
        specs[pid] = e["spec"]
    only = set(a.only.split(",")) if a.only else None
    contract_ids = {t["id"]: t["contract_id"] for t in taxo_list}
    drop_log = []
    edges = build_edges(taxo_list, taxo, enrich, drop_log)
    consumers_of = collections.defaultdict(list)
    for pid, lst in edges.items():
        for u in lst:
            consumers_of[u["id"]].append({"id": pid, "basis": u["basis"]})

    missing, written, catalog = [], 0, []
    for t in taxo_list:
        pid = t["id"]
        if only and pid not in only:
            continue
        E = enrich.get(pid)
        if not E:
            missing.append(pid)
            continue
        spec = specs[pid]
        doc, header = build_contract2(t, spec, E, taxo, edges, consumers_of, contract_ids)
        path = os.path.join(a.out, t["relpath"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(header)
            f.write(G.dump(doc))
        written += 1
        catalog.append({
            "id": pid, "name": t["name"], "tier": t["tier"], "layer": t["layer"], "section": t["section_no"],
            "relpath": t["relpath"], "contract_id": t["contract_id"], "subdomain": spec["subdomain"], "kind": spec["kind"],
            "juris": spec["juris"], "class": spec["class"], "ai": spec["ai"], "latency": spec["latency"],
            "summary": E["summary"], "why": E["why"], "grain": E["grain"], "standards": E["standards"],
            "consumers": E["consumers"], "cols": len(spec["cols"]), "taxonomy_description": t["description"],
            "upstream": [{"id": u["id"], "basis": u["basis"]} for u in edges[pid]],
            "n_metrics": len(spec.get("metrics", [])),
            "n_measures": sum(1 for r in spec["cols"] if r[3].startswith("measure:")),
        })
    if a.catalog:
        json.dump(catalog, open(a.catalog, "w"), indent=1)
    if a.drop_log:
        json.dump(drop_log, open(a.drop_log, "w"), indent=1)
    print(f"wrote {written} contracts; {len(missing)} products without enrichment (skipped); {len(drop_log)} proposed edges dropped")


if __name__ == "__main__":
    main()

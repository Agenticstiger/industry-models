#!/usr/bin/env python3
"""JSON Schemas (draft 2020-12) for site contract v1.

Every object sets additionalProperties: false, so the schema is also the public-field allowlist: a field nobody listed
here cannot reach the website. Changing this file changes what may be published, so it needs a maintainer's review.

    python tools/site_export/schemas.py     # writes tools/site_export/schema/v1/*.schema.json
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://fluidfabric.eu/schema/industries/v1/"
DP = {"type": "string", "pattern": "^DP\\d{3}$"}
ID = {"type": "string", "pattern": "^[a-z0-9][a-z0-9_-]{0,63}$"}
SLUG = {"type": "string", "pattern": "^[a-z0-9][a-z0-9-]{1,95}$"}
GAP = {"type": "string", "pattern": "^G\\d{2}$"}
INT = {"type": "integer", "minimum": 0}
VERSION = {"type": "string", "pattern": "^1\\.\\d+$"}
STATUS = {"enum": ["enforced", "partial", "declared", "roadmap"]}
GROUP = {"enum": ["vertical", "horizontal"]}  # an industry, or a horizontal (such as CVM and Marketing) that runs across industries


def TEXT(n: int) -> dict:
    return {"type": "string", "maxLength": n}


STRS = {"type": "array", "items": TEXT(200)}


def obj(props: dict, required: list | None = None, **extra) -> dict:
    o = {"type": "object", "additionalProperties": False, "properties": props}
    if required:
        o["required"] = required
    o.update(extra)
    return o


def doc(name: str, title: str, props: dict, required: list, **extra) -> dict:
    return {"$schema": "https://json-schema.org/draft/2020-12/schema", "$id": BASE + name, "title": title, **obj(props, required, **extra)}


TIERS = obj({t: obj({"abbr": TEXT(8), "name": TEXT(60), "medal": TEXT(20), "count": INT}, ["abbr", "name", "medal", "count"]) for t in "SAC"}, list("SAC"))
COUNT = obj({"S": INT, "A": INT, "C": INT}, list("SAC"))
COPY = obj({
    "notice": TEXT(240), "searchHint": TEXT(120), "deepDiveLabel": TEXT(40), "deepDiveShort": TEXT(40), "deepDiveFeature": TEXT(80),
    "deepDiveStat": TEXT(60), "deepDiveSelf": TEXT(40), "deepDiveIcon": ID, "ladderNote": TEXT(320), "readsLine": TEXT(160),
    "ddCtaLead": TEXT(120), "ucCtaLead": TEXT(120), "referenceInstitution": TEXT(40), "residencyLabel": TEXT(40),
    "modelPaper": SLUG, "modelPaperLabel": TEXT(80), "compliancePaper": SLUG, "compliancePaperLabel": TEXT(80), "complianceLead": TEXT(240),
})

INDEX = doc("index.schema.json", "Industry registry", {
    "schemaVersion": VERSION,
    "source": obj({"repo": TEXT(100), "commit": {"type": "string", "pattern": "^[0-9a-f]{7,40}$"}}, ["repo", "commit"]),
    "industries": {"type": "array", "items": obj({
        "id": ID, "slug": SLUG, "name": TEXT(60), "group": GROUP, "status": {"enum": ["teaser", "preview", "live"]},
        "badge": {"enum": ["In progress", "Under construction", "On request"]}, "order": {"type": "integer"},
        "icon": ID, "line": TEXT(160),
        "stats": obj({"products": INT, "domains": INT, "sectors": INT, "useCases": INT}, ["products", "domains", "sectors", "useCases"]),
        "files": {"type": "object", "additionalProperties": {"type": "string", "pattern": "^[0-9a-f]{8}$"},
                  "propertyNames": {"pattern": "^((industry|products|usecases|regulations|gaps)\\.json|deepdive/DP\\d{3}\\.json)$"}},
    }, ["id", "name", "status", "order"],
        allOf=[{"if": {"properties": {"status": {"enum": ["live", "preview"]}}}, "then": {"required": ["slug", "icon", "line", "stats", "files"]}},
               {"if": {"properties": {"status": {"const": "teaser"}}}, "then": {"required": ["badge", "icon", "line"]}}])},
}, ["schemaVersion", "source", "industries"])

INDUSTRY = doc("industry.schema.json", "One industry: copy, search titles, taxonomy and featured items", {
    "schemaVersion": VERSION, "id": ID, "name": TEXT(60), "group": GROUP, "currency": {"type": "string", "pattern": "^[A-Z]{3}$"},
    # Horizontals only: false keeps the library to the Core and Rings landing, with no customer lifecycle ring view
    # (#<id>--lifecycle). The compiler writes true when site.lifecycle_view is absent; a vertical carries nothing.
    "lifecycleView": {"type": "boolean"},
    "seo": obj({"title": TEXT(90), "description": TEXT(200)}),
    "copy": COPY,
    "tiers": TIERS,
    "sectors": {"type": "array", "items": obj({
        "id": ID, "name": TEXT(80), "short": TEXT(40), "icon": ID,
        "useCases": obj({"primary": {"type": "array", "items": SLUG}, "also": {"type": "array", "items": SLUG}}, ["primary", "also"]),
        "products": INT,
        "domains": {"type": "array", "items": obj({"domain": ID, "S": INT, "A": INT, "C": INT, "products": {"type": "array", "items": DP}},
                                                  ["domain", "S", "A", "C", "products"])},
        "gap": {"oneOf": [{"type": "null"}, obj({"id": GAP, "text": TEXT(260), "blocked": {"type": ["integer", "null"], "minimum": 0}}, ["id", "text"])]},
    }, ["id", "name", "short", "useCases", "products", "domains"])},
    "domains": {"type": "array", "items": obj({
        "id": ID, "name": TEXT(100), "short": TEXT(40), "icon": ID, "summary": TEXT(600), "products": COUNT, "total": INT,
        "subdomains": {"type": "array", "items": obj({"name": TEXT(100), "products": {"type": "array", "items": DP}}, ["name", "products"])},
    }, ["id", "name", "products", "total", "subdomains"])},
    "areas": {"type": "array", "items": obj({"id": ID, "label": TEXT(80), "short": TEXT(40), "abbr": TEXT(12)}, ["id"])},
    "featured": obj({"deepDives": {"type": "array", "items": DP}}, ["deepDives"]),
    "regulations": {"type": "array", "items": ID},
    "papers": {"type": "array", "items": SLUG},
    # Merged use cases: the retired slug, then the industry and slug of its new home. Old links open the new home.
    "movedUseCases": {"type": "object", "propertyNames": SLUG,
                      "additionalProperties": obj({"industry": ID, "slug": SLUG}, ["industry", "slug"])},
    "source": obj({"pack": ID, "useCaseLibrary": TEXT(120)}, ["pack"]),
}, ["schemaVersion", "id", "name", "currency", "tiers", "sectors", "domains", "featured", "copy"],
    allOf=[{"if": {"required": ["lifecycleView"]}, "then": {"required": ["group"], "properties": {"group": {"const": "horizontal"}}}}])

PRODUCTS = doc("products.schema.json", "One industry's data products", {
    "schemaVersion": VERSION, "industry": ID,
    "products": {"type": "object", "propertyNames": {"pattern": "^DP\\d{3}$"}, "additionalProperties": obj({
        "name": TEXT(120), "tier": {"enum": ["S", "A", "C"]}, "domain": ID, "subdomain": {"type": ["string", "null"], "maxLength": 120},
        "summary": TEXT(200), "upstream": {"type": "array", "items": DP, "maxItems": 10}, "upstreamCount": INT,
        "downstream": {"type": "array", "items": DP, "maxItems": 10}, "downstreamCount": INT,
        "useCases": {"type": "array", "items": SLUG}, "refresh": TEXT(40), "classification": TEXT(40),
        # Horizontal packs only: an anchor reads an industry's own book of record, an overlay holds data only one industry
        # has, the core serves every industry; scope is universal or the sector (industry) id the product belongs to.
        "kind": {"enum": ["anchor", "core", "overlay"]}, "scope": ID,
    }, ["name", "tier", "domain", "summary", "upstream", "upstreamCount", "downstream", "downstreamCount", "useCases"])},
}, ["schemaVersion", "industry", "products"])

USECASES = doc("usecases.schema.json", "One industry's ranked use cases", {
    "schemaVersion": VERSION, "industry": ID,
    "useCases": {"type": "array", "items": obj({
        "slug": SLUG, "name": TEXT(140), "rank": {"type": "integer", "minimum": 1}, "tier": {"type": "integer", "minimum": 1, "maximum": 3},
        "sector": ID, "also": {"type": "array", "items": ID}, "area": ID, "sponsor": TEXT(160), "maturity": TEXT(40),
        "problem": TEXT(270), "value": TEXT(270),
        "products": {"type": "array", "items": obj({"id": DP, "role": TEXT(200)}, ["id"])},
        "missingProducts": INT, "gaps": {"type": "array", "items": GAP},
        "worth": {"oneOf": [{"type": "null"}, obj({"low": {"type": "number"}, "likely": {"type": "number"}, "high": {"type": "number"},
                                                   "currency": {"type": "string", "pattern": "^[A-Z]{3}$"}}, ["currency"])]},
    }, ["slug", "name", "rank", "tier", "sector", "also", "area", "problem", "value", "products", "missingProducts", "gaps", "worth"])},
}, ["schemaVersion", "industry", "useCases"])

PRINCIPAL = TEXT(120)
DEEPDIVE = doc("deepdive.schema.json", "A featured product's deep dive (featured products only)", {
    "schemaVersion": VERSION, "industry": ID, "id": DP, "name": TEXT(140), "contractId": TEXT(160), "version": TEXT(20),
    "lifecycle": TEXT(30), "description": TEXT(2000), "grain": TEXT(400), "capability": TEXT(120), "valueStream": TEXT(120),
    "businessValue": TEXT(400), "criticality": TEXT(30),
    "owner": obj({"team": TEXT(80), "slack": TEXT(80), "oncall": TEXT(80)}, ["team"]),
    "standards": STRS, "tags": STRS, "platform": TEXT(40), "refresh": TEXT(40), "classification": TEXT(40), "retention": TEXT(40),
    "qos": {"type": "object", "additionalProperties": {"type": ["string", "number"]}},
    "readers": {"type": "array", "items": PRINCIPAL},
    "columnRestrictions": {"type": "array", "items": obj({"who": PRINCIPAL, "columns": STRS, "access": TEXT(20)})},
    "conditions": STRS,
    "columns": {"type": "array", "items": obj({"name": TEXT(80), "type": TEXT(60), "required": {"type": "boolean"}, "description": TEXT(160),
                                               "tag": TEXT(80), "sensitivity": TEXT(40)}, ["name", "required", "description", "sensitivity"])},
    "compliance": obj({
        "authn": {"type": ["string", "null"], "maxLength": 40}, "writers": {"type": "array", "items": PRINCIPAL},
        "masking": {"type": "array", "items": obj({"column": TEXT(80), "how": TEXT(40)})},
        # Columns policy.authz.columnRestrictions keeps to named readers (an allow rule, or a deny of the AI agent gateway),
        # enforced as column grants by fluid apply: protected without masking.
        "restricted": {"type": "array", "items": TEXT(80)},
        "grants": {"type": "array", "items": obj({"who": PRINCIPAL, "permissions": STRS, "requires": STRS})},
        "sovereignty": {"oneOf": [{"type": "null"}, obj({"jurisdiction": TEXT(40), "allowed": STRS, "denied": STRS, "residency": {"type": "boolean"},
                                                         "crossBorder": {"type": "boolean"}, "enforcement": TEXT(30), "frameworks": STRS, "scope": TEXT(120)})]},
        "region": {"type": ["string", "null"], "maxLength": 40},
        "agent": {"oneOf": [{"type": "null"}, obj({"models": STRS, "allow": STRS, "deny": STRS, "canStore": {"type": "boolean"}, "audit": {"type": "boolean"},
                                                   "humanReview": {"type": "boolean"}, "tier": TEXT(30), "purpose": TEXT(600)})]},
        "change": {"oneOf": [{"type": "null"}, obj({"strategy": TEXT(40), "compat": TEXT(40), "windowDays": INT, "approval": {"type": "boolean"},
                                                    "approvers": STRS, "notice": {"type": ["string", "null"], "maxLength": 20}})]},
        "alerts": {"type": "array", "items": obj({"type": TEXT(40), "severity": TEXT(20)})},
    }),
    "dq": {"type": "array", "items": obj({"type": TEXT(60), "severity": TEXT(20), "description": TEXT(130)})},
    "semantics": obj({k: {"type": "array", "items": obj({"name": TEXT(80), "type": TEXT(40), "description": TEXT(130)})}
                      for k in ("entities", "dimensions", "measures")}),
    "upstream": {"type": "array", "items": obj({"id": DP, "purpose": TEXT(150)}, ["id"])},
    "downstream": {"type": "array", "items": DP},
}, ["schemaVersion", "industry", "id", "name", "description", "owner", "columns", "compliance", "dq", "semantics", "upstream", "downstream"])

REGULATIONS = doc("regulations.schema.json", "Regulations an industry cites, with the evidence its featured deep dive gives", {
    "schemaVersion": VERSION, "industry": ID,
    "regulations": {"type": "array", "items": obj({
        "id": ID, "canon": {"type": "boolean"}, "short": TEXT(80), "scope": TEXT(200),
        "asks": {"type": "array", "items": obj({"ref": TEXT(80), "ask": TEXT(240), "status": STATUS, "evidence": TEXT(300)}, ["ref", "evidence"])},
    }, ["id", "canon", "asks"],
        allOf=[{"if": {"properties": {"canon": {"const": False}}}, "then": {"required": ["short", "scope"],
               "properties": {"asks": {"items": {"required": ["ref", "ask", "status", "evidence"]}}}}}])},
}, ["schemaVersion", "industry", "regulations"])

GAPS = doc("gaps.schema.json", "The public part of an industry's gap register", {
    "schemaVersion": VERSION, "industry": ID,
    "gaps": {"type": "array", "items": obj({"id": GAP, "theme": TEXT(120), "gap": TEXT(260), "status": TEXT(80),
                                            "blocked": {"type": ["integer", "null"], "minimum": 0}}, ["id", "gap"])},
}, ["schemaVersion", "industry", "gaps"])

SCHEMAS = {"index.json": INDEX, "industry.json": INDUSTRY, "products.json": PRODUCTS, "usecases.json": USECASES,
           "regulations.json": REGULATIONS, "gaps.json": GAPS, "deepdive": DEEPDIVE}


def schema_for(rel: str) -> dict:
    """The schema for a path relative to data/industries/ (index.json, fs/products.json, fs/deepdive/DP512.json)."""
    return DEEPDIVE if "/deepdive/" in f"/{rel}" else SCHEMAS[rel.split("/")[-1]]


if __name__ == "__main__":
    out = HERE / "schema" / "v1"
    out.mkdir(parents=True, exist_ok=True)
    for s in SCHEMAS.values():
        (out / s["$id"].rsplit("/", 1)[1]).write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", len(SCHEMAS), "schemas to", out)

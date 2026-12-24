#!/usr/bin/env python3
"""Migrate the financial-services contracts from FLUID 0.7.2 to 0.7.6 so they pass `fluid validate --strict` on
Forge Engine 0.50.3 (first run: 2026-12-17).

The contracts are the source of truth (their generator, generate2.py with fslib.py, reads private inputs that do not
ship), so this script rewrites the YAML itself. It is deterministic and idempotent: a second run changes nothing, and
`--check` exits 1 if a run would change a file.

    python workbench/tools/migrate_fs_076.py [--check] [contract.fluid.yaml ...]     (default: every financial-services contract)

What it changes, and why (each item is a finding class of Forge 0.50.3 strict mode, or a schema change 0.7.2 -> 0.7.6):

1. `fluidVersion` 0.7.6, the header comment, and `metadata.productType` (SDP, ADP, CDP from the layer).
2. `metadata.owner.email` and `lifecycle.deprecationPolicy.contact` are `{{ env.FLUID_OWNER_EMAIL }}`: example.com is a
   placeholder address (validate_contracts.sh sets the variable to a reserved, undeliverable one).
3. `accessPolicy.grants[].resources` named the physical location (s3://, kafka://, gs://, a table path) and so named no
   expose, which `fluid policy compile` binds to nothing. Each grant now names its expose by id.
4. A bronze product is a source-aligned product (SDP), and the composition rules refuse upstream products on it. Its
   `consumes` (all 440 are `reference-join` entries that mirror a column's `labels.references`) and the matching
   `lineage.upstream` are dropped; the joins stay as the column references and the reference data-quality rules, as in
   the other 0.7.6 packs (see workbench/tower-management/generate.py `consumes`).
5. AWS exposes: `binding.principals` maps each logical principal to an IAM role ARN, and
   `binding.governance.lakeFormation.grants` is the AWS form of who may read (the AWS emitter does not write
   accessPolicy). `registerLocation` is set where the binding has an S3 path. The account id 123456789012 is AWS's
   documentation account: an adopting environment replaces the whole `principals` map in its overlay.
6. GCP exposes: `binding.principals` maps each logical principal to an IAM member (a group in a reference domain, a
   service account in the binding's project).
7. A column restriction that the binding cannot enforce (the AWS emitter enforces it through Lake Formation on a Glue
   table, and the GCP emitter only on a BigQuery table, so Kafka, HTTP API, S3 file and GCS file bindings refuse it)
   moves word for word to `extensions.declaredNotEnforced`. `policy.privacy.masking` and the per-column `sensitivity`
   stay.
8. An `array` column on a Glue or BigQuery table has no element type in 0.7.6 (that needs 0.7.7), and Glue has no json
   type, so an `array` (or, on Glue, `JSON`) column of an AWS Iceberg or BigQuery table is declared `STRING` (it holds
   the JSON text, as the engine says). The column's description says so in one sentence (HELD_AS_STRING below lists
   the 39 columns: 37 `array`, 2 `JSON`; every array holds strings).
9. `<template>` text in a description or business definition is written as a `code span`: a bare <...> reads as a
   placeholder to fill (the same rule as workbench/tools/forge_policy.py).
10. A data-quality rule that no engine can run as written (an accuracy or anomaly bound over a column that is not
   numeric, an anomaly check over a column list or with a window, since Forge keeps no record of earlier loads) moves word
   for word to `extensions.declaredNotRun.rules` with `notRunBecause`, as workbench/tower-management/generate.py does.

11. `financial-services/catalogue.csv`: the `columns`, `measures`, `kpi_metrics` and `upstream_products` counts of each
   row equal the contract the row names (len of the schema, `semantics.measures`, `semantics.metrics`, `consumes`),
   as write_catalogue in workbench/telecom/generate.py defines them. Nothing else in the file changes.

12. Placeholder names nobody can register (see `_PLACEHOLDERS`): S3 buckets get the AWS-reserved `amzn-s3-demo-` prefix,
   GCP project ids and GCS bucket names contain `google` (Google Cloud refuses it), the example regulator domain moves to
   the reserved `.example` TLD, and `agentPolicy.allowedModels` names `approved-model-a` and `approved-model-b` instead
   of real AI models.

Not changed: product ids, expose ids, columns, semantics, remaining quality rules, `consumes` of silver and gold,
governance, agent policy, labels.
"""
from __future__ import annotations

import argparse
import copy
import csv
import glob
import io
import os
import re
import sys

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PACK = "financial-services"
VERSION = "0.7.6"
OWNER_EMAIL = "{{ env.FLUID_OWNER_EMAIL }}"
PRODUCT_TYPE = {"bronze": "SDP", "silver": "ADP", "gold": "CDP"}

#: AWS's documentation account: a stand-in an adopting environment replaces in its overlay's `binding.principals`.
AWS_ACCOUNT = "123456789012"
#: The reference domain of the GCP group principals (the project of a service account comes from the binding).
GCP_GROUP_DOMAIN = "fs-reference.example.com"

HELD_NOTE = {
    "array": "Held as a JSON array of strings: FLUID 0.7.6 declares no element type.",
    "JSON": "Held as JSON text: the Glue catalogue has no JSON type.",
}
#: The columns that were `array` (or `JSON`) before this script made them STRING, by product id: their description says
#: how the value is held. (Found by comparing with the 0.7.2 contracts on origin/main, 2026-12-17.)
HELD_AS_STRING = {
    "DP002": {"other_names": "array"},
    "DP005": {"ccp_ids": "array"},
    "DP006": {"supervision_scope": "array"},
    "DP021": {"legal_tender_country_codes": "array"},
    "DP037": {"affected_settlement_systems": "array"},
    "DP046": {"smart_contract_abi": "JSON"},
    "DP049": {"alias_names": "array", "sanctions_programme": "array"},
    "DP051": {"approved_fund_ids": "array"},
    "DP055": {"documentation_required": "array"},
    "DP057": {"permitted_purposes": "array"},
    "DP058": {"consent_scope": "array", "permitted_channels": "array"},
    "DP060": {"settlement_currency_codes": "array", "linked_venue_codes": "array"},
    "DP061": {"asset_classes_cleared": "array"},
    "DP069": {"regulatory_report_codes": "array"},
    "DP105": {"requested_scopes": "array", "redirect_uris": "array"},
    "DP180": {"applicable_scheme_codes": "array"},
    "DP207": {"supported_message_types": "array"},
    "DP255": {"execution_factor_priority": "array", "eligible_venue_mics": "array"},
    "DP285": {"enum_values": "array"},
    "DP408": {"data_categories": "array"},
    "DP498": {"input_document": "JSON"},
    "DP513": {"name_aliases": "array"},
    "DP546": {"predecessor_nace_codes": "array"},
    "DP558": {"transparency_flags": "array"},
    "DP567": {"book_ids": "array"},
    "DP569": {"art50_obligations": "array"},
    "DP574": {"upstream_dependency_asset_ids": "array"},
    "DP579": {"upstream_model_ids": "array"},
    "DP052": {"taxonomy_node_path": "array"},
    "DP359": {"source_columns": "array", "target_columns": "array"},
    "DP442": {"counterparty_roles": "array"},
    "DP549": {"esg_terms_in_name": "array"},
    "DP562": {"transitional_provisions": "array"},
}


def note_held_columns(expose: dict, product: str) -> None:
    held = HELD_AS_STRING.get(product, {})
    for col in expose["contract"]["schema"]:
        kind = held.get(col["name"])
        if kind and col["type"] == "STRING" and HELD_NOTE[kind] not in col["description"]:
            text = col["description"].rstrip()
            col["description"] = text + ("" if text[-1:] in ".!?" else ".") + " " + HELD_NOTE[kind]


CONDITION_ISSUE = "https://github.com/Agenticstiger/forge-cli/issues/1270"

# ---- the engine's reading of a rule that it cannot run (fluid_build.providers.quality_engine.rule_not_executed) -------
_NUMERIC = set(
    "int integer int2 int4 int8 int16 int32 int64 tinyint smallint mediumint bigint long longint serial bigserial float "
    "float4 float8 float32 float64 double real decimal dec numeric number bignumeric money double precision".split()
) | {"double precision"}
_KINDS = {
    "text": "string text varchar varchar2 nvarchar char nchar character clob uuid uniqueidentifier guid enum".split(),
    "boolean": ["bool", "boolean"],
    "date": ["date"],
    "time": ["time"],
    "timestamp": ("datetime datetime2 smalldatetime timestamp timestamptz timestamp_tz timestamp_ntz timestamp_ltz "
                  "timestampntz").split() + ["timestamp with time zone", "timestamp without time zone"],
    "binary": "binary varbinary bytes blob bytea raw".split(),
}
_FAMILY = {name: kind for kind, names in _KINDS.items() for name in names}
_FAMILY.update({name: "numeric" for name in _NUMERIC})
_SAFE_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\Z")


def _family(type_text) -> str | None:
    if not isinstance(type_text, str):
        return None
    base = " ".join(type_text.split("(")[0].lower().split())
    return _FAMILY.get(base)


def _parts(selector) -> list[str]:
    return [p.strip() for p in selector.split(",") if p.strip()] if isinstance(selector, str) else []


def not_run_reason(rule: dict, columns: list[dict]) -> str | None:
    """Why no engine can run this rule as written, or None. Mirrors the engine's `rule_not_executed` for the rule
    types the pack uses (uniqueness, bounds, windows)."""
    selector = rule.get("selector")
    if not selector or not isinstance(selector, str):
        return None
    kind = str(rule.get("type") or "").lower()
    window = rule.get("window", rule.get("freshness"))
    if kind == "anomaly_detection" and window is not None and not (isinstance(window, str) and not window.strip()):
        what = "row count" if selector.strip() in ("*", "") else "values"
        return (f"an anomaly check with a window ({window}): Forge keeps no record of earlier loads to judge this "
                f"load's {what} against")
    if kind in ("accuracy", "anomaly_detection"):
        text = selector.strip()
        if not text or text == "*":
            return None
        names = _parts(text)
        if kind == "anomaly_detection" and "," in text:
            return "an anomaly check over a column list (a sequence per key needs an order column the contract cannot declare)"
        if "," in text:
            if any(not p.strip() for p in text.split(",")):
                return "an accuracy bound with an empty column name in its selector"
            for part in names:
                if not _SAFE_IDENT.match(part):
                    return f"an accuracy bound whose selector lists {part!r}, which is not a plain column name"
        types = {c["name"].lower(): c["type"] for c in columns}
        other = []
        for name in names:
            fam = _family(types.get(name.lower()))
            if fam is not None and fam != "numeric":
                other.append(f"{name} ({fam})")
        if other:
            label = "an accuracy bound" if kind == "accuracy" else "an anomaly check"
            return f"{label} over columns that are not numeric: " + ", ".join(other)
    return None


# ---- principals ---------------------------------------------------------------------------------------------------
def _name(principal: str) -> str:
    return principal.split(":", 1)[1]


def aws_arn(principal: str) -> str:
    return f"arn:aws:iam::{AWS_ACCOUNT}:role/{_name(principal)}"


def gcp_member(principal: str, project: str | None) -> str:
    kind, name = principal.split(":", 1)
    if kind == "serviceaccount":
        return f"serviceAccount:{name}@{project}.iam.gserviceaccount.com"
    return f"{kind}:{name}@{GCP_GROUP_DOMAIN}"


def logical_principals(doc: dict) -> list[str]:
    expose = doc["exposes"][0]
    out: list[str] = []
    for g in doc["accessPolicy"]["grants"]:
        out.append(g["principal"])
    authz = expose["policy"]["authz"]
    for r in authz.get("columnRestrictions") or []:
        out.append(r["principal"])
    out.extend(authz.get("readers") or [])
    out.extend(authz.get("writers") or [])
    seen, ordered = set(), []
    for p in sorted(out):  # sorted: the map reads the same whatever order the contract lists them in
        if p not in seen:
            seen.add(p)
            ordered.append(p)
    return ordered


#: accessPolicy permission -> Lake Formation permissions (the engine's own Spark writer grant is ALTER, DESCRIBE, INSERT,
#: SELECT, plus DELETE for a job that overwrites).
LF_PERMISSIONS = {
    "read": ["DESCRIBE", "SELECT"],
    "select": ["DESCRIBE", "SELECT"],
    "query": ["DESCRIBE", "SELECT"],
    "manage": ["ALTER", "DESCRIBE", "SELECT"],
    "write": ["ALTER", "DESCRIBE", "INSERT", "SELECT"],
    "insert": ["ALTER", "DESCRIBE", "INSERT", "SELECT"],
    "update": ["ALTER", "DELETE", "DESCRIBE", "INSERT", "SELECT"],
}

GLUE_FORMATS = {"iceberg"}  # the formats of the pack that sit on a Glue table
BQ_FORMATS = {"bigquery_table"}


def _insert_before_labels(binding: dict, items: dict) -> dict:
    out = {}
    for key, value in binding.items():
        if key == "labels":
            out.update(items)
        if key not in items:
            out[key] = value
    for key, value in items.items():
        out.setdefault(key, value)
    return out


def migrate_aws(doc: dict, expose: dict) -> None:
    binding = expose["binding"]
    principals = {p: aws_arn(p) for p in logical_principals(doc)}
    grants, seen = [], {}
    for g in doc["accessPolicy"]["grants"]:
        perms = sorted({lf for p in g["permissions"] for lf in LF_PERMISSIONS[p]})
        arn = aws_arn(g["principal"])
        if arn in seen:  # one LF grant per principal and permission set
            continue
        seen[arn] = True
        grants.append({"principal": arn, "permissions": perms})
    lake = {}
    loc = binding.get("location") or {}
    if loc.get("bucket") and loc.get("path"):
        lake["registerLocation"] = True
    lake["grants"] = grants
    binding = _insert_before_labels(binding, {"principals": principals, "governance": {"lakeFormation": lake}})
    expose["binding"] = binding
    if binding["format"] in GLUE_FORMATS:
        for col in expose["contract"]["schema"]:
            if col["type"] in ("array", "JSON"):  # Glue has no json type and 0.7.6 no element type: the text, as string
                col["type"] = "STRING"


def migrate_gcp(doc: dict, expose: dict) -> None:
    binding = expose["binding"]
    project = (binding.get("location") or {}).get("project")
    principals = {p: gcp_member(p, project) for p in logical_principals(doc)}
    expose["binding"] = _insert_before_labels(binding, {"principals": principals})
    if binding["format"] in BQ_FORMATS:
        for col in expose["contract"]["schema"]:
            if col["type"] == "array":  # BigQuery needs the element type, which 0.7.6 cannot declare: the JSON text, as string
                col["type"] = "STRING"


#: A bare `<template>` in text reads as a gap to fill (forge_policy.py `_TEMPLATE`): write it as a `code span`.
_TEMPLATE = re.compile(r"(?<![`\w])((?:[A-Za-z0-9_]+[-_])*<[A-Za-z][^<>`]{0,60}>(?:[-_.A-Za-z0-9]*<[A-Za-z][^<>`]{0,60}>|[-_.A-Za-z0-9]+)*)(?![`\w])")
TEXT_KEYS = ("description", "businessDefinition")


def code_templates(node) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key in TEXT_KEYS and isinstance(value, str):
                node[key] = _TEMPLATE.sub(r"`\1`", value)
            else:
                code_templates(value)
    elif isinstance(node, list):
        for value in node:
            code_templates(value)


def enforceable_column_restrictions(expose: dict) -> bool:
    b = expose["binding"]
    if b["platform"] == "aws":
        return b["format"] in GLUE_FORMATS
    if b["platform"] == "gcp":
        return b["format"] in BQ_FORMATS
    return True  # snowflake: enforced by masking and row access policies on the table


def extension(doc: dict) -> dict:
    ext = doc.setdefault("extensions", {})
    return ext


def park_rules(doc: dict, expose: dict) -> None:
    rules = expose["contract"]["dq"]["rules"]
    columns = expose["contract"]["schema"]
    keep, parked = [], []
    for rule in rules:
        why = not_run_reason(rule, columns)
        if why:
            parked.append({**rule, "notRunBecause": why})
        else:
            keep.append(rule)
    if not parked:
        return
    expose["contract"]["dq"]["rules"] = keep
    ext = extension(doc)
    block = ext.setdefault("declaredNotRun", {
        "issue": CONDITION_ISSUE,
        "why": ("Business conditions this product declares but no Forge release can run as written: an accuracy or "
                "anomaly bound over a column that is not numeric, an anomaly check over a column list, or one with a "
                "window (Forge keeps no record of earlier loads). Kept word for word; when `type: condition` "
                "(forge-cli #1270) is released each is rewritten as a condition rule and moved back to "
                "exposes[0].contract.dq.rules."),
        "expose": expose["exposeId"],
        "rules": [],
    })
    block["rules"].extend(parked)


def park_restrictions(doc: dict, expose: dict) -> None:
    authz = expose["policy"]["authz"]
    rules = authz.get("columnRestrictions")
    if not rules or enforceable_column_restrictions(expose):
        return
    b = expose["binding"]
    del authz["columnRestrictions"]
    extension(doc)["declaredNotEnforced"] = {
        "why": (f"Column restrictions this product declares on an expose whose {b['platform']} {b['format']} binding "
                f"cannot enforce them: the {'AWS' if b['platform'] == 'aws' else 'GCP'} emitter enforces them "
                f"{'through Lake Formation on a Glue table' if b['platform'] == 'aws' else 'on a BigQuery table only'}. "
                "Kept word for word; they move back to exposes[0].policy.authz.columnRestrictions when the expose is "
                "bound to a table that can enforce them. policy.privacy.masking and each column's sensitivity stay."),
        "expose": expose["exposeId"],
        "columnRestrictions": rules,
    }


# ---- reserved placeholder names ------------------------------------------------------------------------------------
#: Names that nobody can register, so an example never points at a real bucket, project or domain:
#: AWS reserves the `amzn-s3-demo-` bucket prefix, Google Cloud refuses `google` in project ids and bucket names, and
#: `.example` is a reserved top-level domain (RFC 2606). Each pattern is anchored so a second run changes nothing.
S3_PREFIX = "amzn-s3-demo-"
_S3_NAMES = ("fs-eu-bronze-lakehouse", "fs-uk-bronze-lakehouse", "fs-us-bronze-lakehouse", "fs-eu-bronze-landing",
             "fs-uk-bronze-landing", "stmt-archive", "pay-ops-logs")
_GCS_NAMES = ("fs-eu-gold-publish", "fs-us-gold-publish")
_GCP_PROJECTS = ("fluid-fs-gold-eu", "fluid-fs-gold-us", "fluid-fs-gold-uk")
_PLACEHOLDERS = (
    [(re.compile(r"(?<![\w.-])" + re.escape(n) + r"(?![\w-])"), S3_PREFIX + n) for n in _S3_NAMES]
    + [(re.compile(r"(?<![\w.-])" + re.escape(n) + r"(?![\w-])"), "example-google-" + n) for n in _GCS_NAMES]
    + [(re.compile(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])"), "example-google-" + n[len("fluid-"):])
       for n in _GCP_PROJECTS]
    + [(re.compile(r"\bexample-regulator\.de\b"), "regulator.example"),
       (re.compile(r"(?<![\w-])llama-3-70b(?![\w-])"), "approved-model-a"),
       (re.compile(r"(?<![\w-])mistral-large(?![\w-])"), "approved-model-b")]
)


def placeholders(node):
    """The document with every reserved placeholder name applied to its strings (and keys)."""
    if isinstance(node, str):
        for rx, new in _PLACEHOLDERS:
            node = rx.sub(new, node)
        return node
    if isinstance(node, dict):
        return {placeholders(k): placeholders(v) for k, v in node.items()}
    if isinstance(node, list):
        return [placeholders(v) for v in node]
    return node


def migrate(doc: dict, layer: str, product: str = "") -> dict:
    doc = copy.deepcopy(doc)
    expose = doc["exposes"][0]
    doc["fluidVersion"] = VERSION
    meta = doc["metadata"]
    meta["productType"] = PRODUCT_TYPE[layer]
    meta["owner"]["email"] = OWNER_EMAIL
    if "deprecationPolicy" in doc.get("lifecycle", {}):
        doc["lifecycle"]["deprecationPolicy"]["contact"] = OWNER_EMAIL
    # metadata: layer, then productType (the order the other 0.7.6 packs write)
    ordered = {}
    for key, value in meta.items():
        if key != "productType":
            ordered[key] = value
        if key == "layer":
            ordered["productType"] = meta["productType"]
    doc["metadata"] = ordered
    # grants name their expose
    for g in doc["accessPolicy"]["grants"]:
        g["resources"] = [f"$.exposes[?(@.exposeId=='{expose['exposeId']}')]"]
    # a source-aligned product accepts no upstream products
    if layer == "bronze":
        doc.pop("consumes", None)
        lineage = doc.get("lineage") or {}
        lineage.pop("upstream", None)
    # per platform
    park_restrictions(doc, expose)
    platform = expose["binding"]["platform"]
    if platform == "aws":
        migrate_aws(doc, expose)
    elif platform == "gcp":
        migrate_gcp(doc, expose)
    park_rules(doc, expose)
    note_held_columns(expose, product)
    code_templates(expose)
    if "extensions" in doc:  # extensions closes the document, after accessPolicy
        ext = doc.pop("extensions")
        doc["extensions"] = ext
    return placeholders(doc)


def dump(doc: dict) -> str:
    return yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100)


def process(path: str) -> tuple[str, str]:
    """(old text, new text) of one contract."""
    text = open(path, encoding="utf-8").read()
    cut = text.index("fluidVersion:")
    head, body = text[:cut], text[cut:]
    head = re.sub(r"\(schema v0\.7\.\d\)", f"(schema v{VERSION})", head)
    layer = path.replace(os.sep, "/").split("/")[-2]
    doc = yaml.safe_load(body)
    new = migrate(doc, layer, os.path.basename(path)[:5].upper())
    # idempotent by construction: migrate() of a migrated contract returns the same document
    return text, head + dump(new)


def catalogue_counts(path: str) -> tuple[int, int, int, int]:
    body = open(path, encoding="utf-8").read()
    doc = yaml.safe_load(body[body.index("fluidVersion:"):])
    ex = doc["exposes"][0]
    sem = ex.get("semantics") or {}
    return (len(ex["contract"]["schema"]), len(sem.get("measures") or []), len(sem.get("metrics") or []),
            len(doc.get("consumes") or []))


def sync_catalogue() -> tuple[str, str]:
    """(old text, new text) of catalogue.csv with the four count columns taken from the contract each row names."""
    path = os.path.join(ROOT, PACK, "catalogue.csv")
    with open(path, encoding="utf-8", newline="") as fh:
        old = fh.read()
    rows = list(csv.reader(io.StringIO(old, newline="")))
    head = rows[0]
    at = [head.index(c) for c in ("columns", "measures", "kpi_metrics", "upstream_products")]
    contract = head.index("contract")
    for row in rows[1:]:
        for i, n in zip(at, catalogue_counts(os.path.join(ROOT, row[contract]))):
            row[i] = str(n)
    out = io.StringIO()
    csv.writer(out, lineterminator="\r\n" if "\r\n" in old else "\n").writerows(rows)
    return old, out.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="change nothing; exit 1 if a file would change")
    ap.add_argument("files", nargs="*")
    args = ap.parse_args()
    files = args.files or sorted(glob.glob(os.path.join(ROOT, PACK, "*", "*.fluid.yaml")))
    changed = 0
    for f in files:
        old, new = process(f)
        if old != new:
            changed += 1
            if not args.check:
                with open(f, "w", encoding="utf-8") as fh:
                    fh.write(new)
    old, new = sync_catalogue()
    cat = int(old != new)
    if cat and not args.check:
        with open(os.path.join(ROOT, PACK, "catalogue.csv"), "w", encoding="utf-8", newline="") as fh:
            fh.write(new)
    print(f"{len(files)} contracts, {changed} {'would change' if args.check else 'rewritten'}; "
          f"catalogue.csv {'would change' if args.check and cat else 'rewritten' if cat else 'current'}")
    return 1 if (args.check and (changed or cat)) else 0


if __name__ == "__main__":
    sys.exit(main())

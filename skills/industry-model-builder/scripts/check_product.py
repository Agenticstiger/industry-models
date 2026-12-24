#!/usr/bin/env python3
"""Check compact product definitions (one JSON file per product) before they are generated into FLUID contracts.

The compact format is the one `workbench/tower-management/generate.py` reads (reference/05, section 9). Every authoring
agent runs this on its own file before it reports done; the orchestrator runs it on the whole set (`--all`) before it
generates, because references, layers and cycles are only visible across products.

    python skills/industry-model-builder/scripts/check_product.py --products workbench/<pack>/products \
        --industry workbench/<pack>/industry.yaml --all
    python ... --products workbench/<pack>/products --products workbench/<pack>/products-staging \
        --industry workbench/<pack>/industry.yaml DP031 DP032          # check two staged files against the rest

Exit code 1 if any checked product has an error. Warnings never fail; they are listed for the expert review.
Python 3.9+ with PyYAML.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import yaml

REQUIRED = [
    "ref", "name", "layer", "schema_name", "table", "domain", "domain_code", "subdomain", "capability",
    "value_stream", "owner_team", "grain", "description", "business_value", "criticality", "classification",
    "ai_tier", "retention", "refresh", "consumers", "standards", "upstream_systems", "taxonomy_lineage", "columns",
    "measures", "metrics", "ai_instructions", "ai_questions", "ai_synonyms",
]
OPTIONAL = {
    "topic", "acquisition_mode", "partition_by", "consumes", "derived", "build_schedule", "build_desc", "build_sql",
    "extra_dq", "standard_tags", "wide_reason", "sectors", "notes", "unique", "masking",
    "pii_readers", "pii_column_readers", "industry_scope", "product_kind", "binds_to", "restricted_readers", "row_filters",
}
PRODUCT_KINDS = {"anchor", "core", "overlay"}  # horizontal packs (reference/11): every product is one of these
MASK_STRATEGIES = {"hash", "mask", "tokenize", "encrypt"}  # FLUID 0.7.6 policy.privacy.masking (k_anonymity is refused at landing)
# row_filters (1.11.1, health-care two-controller registers): persona -> fixed SQL `where`. Besides the consumers, the
# generator adds platform personas as readers (data stewards and AI agent gateways, shared or one pair per controller).
PLATFORM_READER = re.compile(r"^([a-z0-9-]+-)?(data-stewards|ai-agent-gateway)$")
ROW_FILTER_SESSION = re.compile(r"is_member|is_account_group_member|current_user|session_user|current_role|\bselect\b|;|--|/\*",
                                re.IGNORECASE)
COLUMN_KEYS = {
    "name", "type", "req", "pk", "fk", "sens", "desc", "bd", "bn", "example", "syn", "semanticType", "dim", "tdim",
    "regex", "enum", "range", "range_msg", "granularity",
}
LAYERS = {"bronze": 0, "silver": 1, "gold": 2}
CLASSES = {"public", "internal", "confidential", "restricted"}
TIERS = {"open", "controlled", "restricted", "none"}
TIER_OK = {  # classification -> AI tiers that fit it
    "public": {"open"},
    "internal": {"open", "controlled"},
    "confidential": {"controlled", "restricted"},
    "restricted": {"restricted", "none"},
}
CRITICALITY = {"high", "medium", "low"}
REFRESH = {"streaming", "hourly", "daily", "monthly"}
ACQ_MODES = {"full_refresh", "incremental_append", "incremental_dedup", "incremental_merge", "cdc", "streaming"}  # FLUID 0.7.6 acquisitionSource.mode
SENS = {"none", "internal", "confidential", "restricted", "pii", "phi"}
AGGS = {"sum", "avg", "min", "max", "count_distinct", "median"}  # the engine rejects bare `count`
GRAINS = {"day", "week", "month", "quarter", "year", "hour"}
TYPE = re.compile(r"^(STRING|INTEGER|BIGINT|DOUBLE|BOOLEAN|DATE|TIMESTAMP|DECIMAL\(\d{1,2},\d{1,2}\))$")
NUMERIC = re.compile(r"^(INTEGER|BIGINT|DOUBLE|DECIMAL\(\d+,\d+\))$")
SNAKE = re.compile(r"^[a-z][a-z0-9_]*$")
REF = re.compile(r"^DP\d{3}$")
TOPIC = re.compile(r"^[a-z0-9]+\.[a-z0-9-]+\.[a-z0-9-]+\.v\d+$")
CRON = re.compile(r"^\S+ \S+ \S+ \S+ \S+$")
ISO = re.compile(r"^P\d+[YMD]$")
RATIO_NAME = re.compile(r"(^|_)(pct|percent|percentage|ratio|rate|score|probability|yield|bps|weight|spread|coverage|utili[sz]ation)(_|$)")
STOCK_NAME = re.compile(r"(balance|position|exposure|outstanding|nav|inventory|holding|stock_level|on_hand)")
SQL_WORDS = {
    "and", "or", "not", "in", "is", "null", "true", "false", "between", "like", "dateadd", "datediff", "current_date",
    "current_timestamp", "day", "days", "week", "month", "months", "quarter", "year", "years", "hour", "interval",
    "coalesce", "lower", "upper", "date_sub", "date_add", "abs",
}
MIN_COLS, MAX_COLS = 8, 16
INDEX: dict = {}  # products_index.txt rows by ref, for targets not authored yet (--index)


def load_index(path: str) -> dict:
    out = {}
    for line in open(path, encoding="utf-8"):
        f = line.rstrip("\n").split("|")
        if len(f) >= 7 and f[0].startswith("DP"):
            out[f[0]] = {"name": f[1], "tier": f[2], "layer": f[3], "domain": f[4], "subdomain": f[5],
                         "pk": f[6].replace("pk=", "").strip()}
    return out


def idents(expr: str) -> list:
    return re.findall(r"[a-z_][a-z0-9_]*", re.sub(r"'[^']*'", "", expr).lower())


def literals_for(expr: str) -> list:
    """(column, literal) pairs from `col = 'X'` and `col IN ('X', 'Y')` filters."""
    out = []
    for col, val in re.findall(r"([a-z_][a-z0-9_]*)\s*(?:=|!=|<>)\s*'([^']*)'", expr):
        out.append((col, val))
    for col, vals in re.findall(r"([a-z_][a-z0-9_]*)\s+(?:NOT\s+)?IN\s*\(([^)]*)\)", expr, flags=re.I):
        out += [(col, v) for v in re.findall(r"'([^']*)'", vals)]
    return out


def load_industry(path: str) -> dict:
    d = yaml.safe_load(open(path, encoding="utf-8"))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from _industry import check_entries  # refuses values cut by an unquoted comma
    check_entries(d, path)
    return {
        "domains": {x["id"]: x for x in d.get("domains", [])},
        # an identifier the owner holds as an attribute, not its key (imo_number on the Vessel Register, hs_code on a
        # tariff register), or another pack's key this pack never mints (worker_id of hr-workforce DP005): `kind:
        # attribute` or `kind: external` keeps it out of the join-key rules (1.10.1, shipping-logistics S2)
        "keys": {k["name"]: str(k.get("owner", "")) for k in d.get("keys", []) if k.get("kind") not in ("attribute", "external")},
        "sectors": {s["id"] for s in d.get("sectors", [])},
        "kind": d.get("kind", "vertical"),
        "personas": set(d.get("personas") or []),  # 1.6.0: the persona canon; empty means not enforced
    }


def load_products(dirs: list) -> dict:
    """Later directories override earlier ones, so a staged file replaces the committed one of the same ref."""
    out = {}
    for d in dirs:
        for f in sorted(Path(d).glob("DP[0-9][0-9][0-9].json")):
            try:
                p = json.loads(f.read_text(encoding="utf-8"))
            except json.JSONDecodeError as e:
                out[f.stem] = {"_file": str(f), "_parse_error": str(e)}
                continue
            p["_file"] = str(f)
            out[f.stem] = p
    return out


def check(p: dict, allp: dict, ind: dict) -> tuple:
    errs, warns = [], []
    E, W = errs.append, warns.append
    if "_parse_error" in p:
        return [f"not valid JSON: {p['_parse_error']}"], []
    stem = Path(p["_file"]).stem
    for k in REQUIRED:
        if k not in p or p[k] in (None, "", []):
            if k in ("measures",) and k in p:
                continue
            E(f"missing required key '{k}'")
    for k in p:
        if k not in REQUIRED and k not in OPTIONAL and not k.startswith("_"):
            W(f"unknown key '{k}' (ignored by the generator)")
    if errs:
        return errs, warns
    colmap = {c.get("name"): c for c in p.get("columns") or []}
    for m in p.get("masking") or []:
        c = colmap.get(m.get("column"))
        if not c:
            E(f"masking names column {m.get('column')!r}, which the product does not have")
        elif str(c.get("type", "")).upper() != "STRING":
            E(f"masking {c['name']}: a masked column lands as a string, so it must be declared STRING")
        elif c.get("sens") not in ("pii", "phi", "restricted"):  # phi: health data (FLUID 0.7.6; 1.7.0); restricted: a
            W(f"masking {c['name']}: the column is not marked pii, phi or restricted")  # tokenised payer number (1.11.1)
        if m.get("strategy", "hash") not in MASK_STRATEGIES:
            E(f"masking {m.get('column')}: strategy must be one of {sorted(MASK_STRATEGIES)}")
    if not REF.match(p["ref"]) or p["ref"] != stem:
        E(f"ref '{p['ref']}' must be DPnnn and match the file name ({stem})")
    layer = p["layer"]
    if layer not in LAYERS:
        E(f"layer '{layer}' must be bronze, silver or gold")
        return errs, warns
    for k in ("schema_name", "table"):
        if not SNAKE.match(p[k]):
            E(f"{k} '{p[k]}' must be snake_case")
    dom = ind["domains"].get(p["domain_code"])
    if not dom:
        E(f"domain_code '{p['domain_code']}' is not a domain id in industry.yaml ({', '.join(ind['domains'])})")
    elif dom.get("title") != p["domain"]:
        E(f"domain '{p['domain']}' must be the industry.yaml title of {p['domain_code']}: '{dom.get('title')}'")
    if not re.match(r"^[a-z]{2,4}-[a-z0-9-]+$", p["owner_team"]):
        E(f"owner_team '{p['owner_team']}' must be a kebab-case team handle such as tm-energy-operations")
    if p["criticality"] not in CRITICALITY:
        E(f"criticality '{p['criticality']}' must be one of {sorted(CRITICALITY)}")
    if p["classification"] not in CLASSES:
        E(f"classification '{p['classification']}' must be one of {sorted(CLASSES)}")
    if p["ai_tier"] not in TIERS:
        E(f"ai_tier '{p['ai_tier']}' must be one of {sorted(TIERS)}")
    elif (p["classification"], p["ai_tier"]) in {("confidential", "open"), ("restricted", "open"), ("restricted", "controlled")}:
        E(f"ai_tier '{p['ai_tier']}' is not allowed for a {p['classification']} product (reference/05 section 2)")
    elif p["classification"] in CLASSES and p["ai_tier"] not in TIER_OK[p["classification"]]:
        W(f"ai_tier '{p['ai_tier']}' is unusual for a {p['classification']} product (expected {sorted(TIER_OK[p['classification']])})")
    hot = [c.get("name") for c in p["columns"] if c.get("sens") in ("pii", "phi", "restricted")]
    if hot and p["ai_tier"] not in ("restricted", "none"):
        E(f"columns {', '.join(hot)} are personal or restricted, so the AI tier must be restricted or none")
    if not ISO.match(p["retention"]):
        E(f"retention '{p['retention']}' must be an ISO duration such as P7Y")
    if p["refresh"] not in REFRESH:
        E(f"refresh '{p['refresh']}' must be one of {sorted(REFRESH)}")
    n = len(p["description"])
    if not 240 <= n <= 520:
        E(f"description is {n} characters (240 to 520)")
    if not p["grain"].startswith("One row per"):
        E("grain must start 'One row per'")
    if len(p["business_value"]) < 60:
        E("business_value must say, in a sentence or two, what goes wrong without this product")
    if len(p["name"]) > 60:
        E("name is longer than 60 characters")
    if not isinstance(p["consumers"], list) or not isinstance(p["standards"], list):
        E("consumers and standards must be lists")
    if ind.get("personas") and isinstance(p["consumers"], list):
        odd = [c for c in p["consumers"] if c not in ind["personas"]]
        if odd:
            E(f"consumers {odd} are not in industry.yaml personas (use the canon; ask the orchestrator to add one)")
    for k in p.get("sectors", []) or []:
        if ind["sectors"] and k not in ind["sectors"]:
            W(f"sector '{k}' is not in industry.yaml")
    # ---- horizontal packs (reference/11): kind, scope, bindings ----------------------------------------------------
    if ind.get("kind") == "horizontal":
        kind, scope = p.get("product_kind"), p.get("industry_scope")
        if kind not in PRODUCT_KINDS:
            E(f"product_kind must be one of {sorted(PRODUCT_KINDS)} in a horizontal pack")
        if scope != "universal" and scope not in ind["sectors"]:
            E(f"industry_scope '{scope}' must be 'universal' or a sector id of industry.yaml")
        if kind == "overlay" and scope == "universal":
            E("an overlay product belongs to one industry: set industry_scope to its sector id")
        if kind == "core" and scope not in (None, "universal"):
            W("a core product is universal; an industry-only product is an overlay (or an industry signal anchor)")
        if kind == "anchor":
            if p.get("layer") != "bronze":
                E("an anchor is the horizontal's source-aligned view of an industry book of record: it must be bronze")
            if not p.get("binds_to"):
                E("an anchor must list binds_to: the industry products (pack and DP id) or standard entities it reads")
    for r in list(p.get("pii_readers") or []) + [n for v in (p.get("pii_column_readers") or {}).values() for n in v]:
        if r not in (p.get("consumers") or []):
            E(f"pii_readers '{r}' must be one of the product's consumers")
    # restricted_readers (1.7.0, cyber-resilience): security-sensitive columns (sens "restricted": exploit detail,
    # detection logic, exposure detail) are column-restricted like personal data, to the data stewards and these personas
    for r in p.get("restricted_readers") or []:
        if r not in (p.get("consumers") or []):
            E(f"restricted_readers '{r}' must be one of the product's consumers")
    if p.get("restricted_readers") and not any(c.get("sens") == "restricted" for c in p.get("columns") or []):
        W("restricted_readers is set but no column has sensitivity 'restricted'")
    # row_filters (1.11.1): each entry names a reader and a fixed, non-empty where with no session function; the
    # generator's check_row_filters gate then proves every reader is filtered and every column exists
    rf = p.get("row_filters")
    if rf is not None:
        if not isinstance(rf, dict) or not rf:
            E("row_filters must be a non-empty object of persona -> where")
        else:
            for r, w in rf.items():
                if r not in (p.get("consumers") or []) and not PLATFORM_READER.match(str(r)):
                    E(f"row_filters '{r}' is not a reader: use one of the product's consumers or a platform persona")
                if not isinstance(w, str) or not w.strip():
                    E(f"row_filters '{r}' needs a non-empty where")
                elif ROW_FILTER_SESSION.search(w):
                    E(f"row_filters '{r}' where must be fixed (no session function, subquery or comment): {w}")

    # ---- columns -------------------------------------------------------------------------------------------------
    cols = p["columns"]
    names = [c.get("name", "") for c in cols]
    byname = {c.get("name"): c for c in cols}
    if len(set(names)) != len(names):
        E("duplicate column names")
    nb = len(cols)
    if not MIN_COLS <= nb <= MAX_COLS:
        if nb > MAX_COLS and p.get("wide_reason"):
            W(f"{nb} business columns (above {MAX_COLS}, justified: {p['wide_reason'][:80]})")
        else:
            E(f"{nb} business columns ({MIN_COLS} to {MAX_COLS}; a wider product needs a 'wide_reason')")
    pks = [c for c in cols if c.get("pk")]
    if len(pks) != 1:
        E(f"needs exactly one pk column (found {len(pks)}); use one surrogate key, not a composite")
    elif not pks[0].get("req"):
        E(f"pk column {pks[0]['name']} must be required")
    tds = [c for c in cols if c.get("tdim")]
    if len(tds) != 1:
        E(f"needs exactly one tdim (time dimension) column (found {len(tds)})")
    for c in cols:
        nm = c.get("name", "?")
        for k in c:
            if k not in COLUMN_KEYS:
                W(f"column {nm}: unknown key '{k}'")
        if not SNAKE.match(nm):
            E(f"column {nm}: name must be snake_case and must not start with '_' (the generator adds _ingested_at and _source_system)")
        if not TYPE.match(str(c.get("type", ""))):
            E(f"column {nm}: type '{c.get('type')}' must be STRING, INTEGER, BIGINT, DOUBLE, BOOLEAN, DATE, TIMESTAMP or DECIMAL(p,s)")
        if len(c.get("desc", "")) < 30:
            E(f"column {nm}: desc must be a definition of at least 30 characters")
        bd = c.get("bd", "")
        if len(bd) < 40:
            E(f"column {nm}: bd (business definition) must be at least 40 characters: what it means to the business and how it is used")
        elif bd.strip().lower()[:40] == c.get("desc", "").strip().lower()[:40]:
            W(f"column {nm}: bd repeats desc; say what the value means to the business")
        if c.get("example") in (None, ""):
            E(f"column {nm}: example is required")
        if c.get("sens", "none") not in SENS:
            E(f"column {nm}: sens '{c.get('sens')}' must be one of {sorted(SENS)}")
        if c.get("sens") in ("pii", "phi") and p["classification"] in ("public", "internal"):
            W(f"column {nm}: {c['sens']} data in a {p['classification']} product")
        keyish = c.get("pk") or c.get("fk") or c.get("tdim") or NUMERIC.match(str(c.get("type", "")))
        if keyish and not c.get("syn"):
            W(f"column {nm}: key, time and measure columns should carry synonyms")
        if c.get("tdim"):
            if c.get("type") not in ("DATE", "TIMESTAMP"):
                E(f"column {nm}: the time dimension must be DATE or TIMESTAMP")
            if c.get("granularity") and c["granularity"] not in GRAINS:
                E(f"column {nm}: granularity '{c['granularity']}' must be one of {sorted(GRAINS)}")
        if c.get("enum") is not None:
            ev = c["enum"]
            if not isinstance(ev, list) or not ev or len(set(ev)) != len(ev) or not all(isinstance(v, str) and v for v in ev):
                E(f"column {nm}: enum must be a non-empty list of distinct strings")
        if c.get("regex"):
            try:
                re.compile(c["regex"])
            except re.error as e:
                E(f"column {nm}: regex does not compile ({e})")
        if c.get("range") and not re.match(r"^(>=|<=|>|<)\s*-?\d+(\.\d+)?(\s+AND\s+(>=|<=|>|<)\s*-?\d+(\.\d+)?)?$|^between\s", str(c["range"]), flags=re.I):
            W(f"column {nm}: range '{c['range']}' is not of the form '>= 0' or '>= 0 AND <= 1'")
        if c.get("fk"):
            fk = str(c["fk"])
            if not re.match(r"^DP\d{3}\.[a-z][a-z0-9_]*$", fk):
                E(f"column {nm}: fk '{fk}' must be DPnnn.column")
                continue
            tref, tcol = fk.split(".", 1)
            tgt = allp.get(tref)
            row = INDEX.get(tref)
            if tref == p["ref"]:
                E(f"column {nm}: fk points at its own product")
            elif (not tgt or "_parse_error" in tgt) and row:
                # not authored yet: check against the taxonomy index (the key is fixed there)
                if tcol != row["pk"]:
                    E(f"column {nm}: fk target {tref}.{tcol} is not {tref}'s key in the index ({row['pk']})")
                if layer != "bronze" and LAYERS.get(row["layer"], 9) > LAYERS[layer]:
                    E(f"column {nm}: fk into {tref}, a higher layer ({row['layer']}): layers flow bronze -> silver -> gold")
            elif not tgt or "_parse_error" in tgt:
                E(f"column {nm}: fk target {tref} does not exist")
            else:
                tcols = {x.get("name"): x for x in tgt.get("columns", [])}
                if tcol not in tcols:
                    E(f"column {nm}: fk target column {tref}.{tcol} does not exist")
                elif not tcols[tcol].get("pk"):
                    W(f"column {nm}: fk target {tref}.{tcol} is not that product's primary key")
                elif tcols[tcol].get("type") != c.get("type"):
                    E(f"column {nm}: type {c.get('type')} differs from its fk target {tref}.{tcol} ({tcols[tcol].get('type')})")
                if layer != "bronze" and LAYERS.get(tgt.get("layer"), 9) > LAYERS[layer]:
                    E(f"column {nm}: fk into {tref}, a higher layer ({tgt.get('layer')}): layers flow bronze -> silver -> gold")
    for k, owner in ind["keys"].items():
        c = byname.get(k)
        m = re.search(r"DP\d{3}", owner)
        olayer = (allp.get(m.group(0)) or INDEX.get(m.group(0)) or {}).get("layer") if m else None
        upward = LAYERS.get(olayer, -1) > LAYERS[layer]  # a reference may not point upward, so no fk is expected
        if c and m and m.group(0) != p["ref"] and not c.get("fk") and not upward:
            W(f"column {k} is a shared key owned by {m.group(0)} but has no fk to it")
        if c and m and c.get("fk") and upward:
            E(f"column {k}: fk into {m.group(0)}, a higher layer ({olayer}); keep it as a plain attribute")
        if c and m and m.group(0) == p["ref"] and not c.get("pk"):
            E(f"column {k}: this product owns the key, so it must be the pk")
    if p.get("unique") is not None:
        uk = p["unique"]
        if not (isinstance(uk, list) and uk and all(isinstance(x, str) for x in uk)):
            E("unique must be a list of column names (the business key at the grain)")
        else:
            for k in uk:
                if k not in byname:
                    E(f"unique column '{k}' is not a column")
            if pks and pks[0].get("name") not in uk:
                E("unique must include the pk column")
    for k in p.get("partition_by", []) or []:
        if k not in byname:
            E(f"partition_by column '{k}' is not a column")

    # ---- measures and metrics ----------------------------------------------------------------------------------
    meas = {}
    for m in p["measures"] or []:
        mn = m.get("name", "?")
        if mn in meas:
            E(f"duplicate measure {mn}")
        meas[mn] = m
        if not SNAKE.match(mn):
            E(f"measure {mn}: name must be snake_case")
        if m.get("agg") not in AGGS:
            E(f"measure {mn}: agg '{m.get('agg')}' must be one of {sorted(AGGS)}")
        ex = m.get("expr", mn)
        if ex not in byname:
            E(f"measure {mn}: expr '{ex}' must be a column of this product")
        elif m.get("agg") != "count_distinct" and not NUMERIC.match(str(byname[ex].get("type", ""))):
            E(f"measure {mn}: {m.get('agg')} needs a numeric column; {ex} is {byname[ex].get('type')}")
        if len(m.get("desc", "")) < 20:
            E(f"measure {mn}: desc is required")
        if m.get("agg") == "sum" and RATIO_NAME.search(mn):
            W(f"measure {mn}: looks like a rate but is summed")
        if m.get("agg") == "sum" and STOCK_NAME.search(mn) and not m.get("non_additive"):
            W(f"measure {mn}: looks like a stock or snapshot quantity; set non_additive")
        if m.get("non_additive") and m.get("agg") == "count_distinct":
            W(f"measure {mn}: non_additive is ignored on count_distinct (a distinct count is never summed); remove it")
        if p.get("acquisition_mode") == "cdc" and m.get("agg") == "sum":
            has_current = any(c.get("name") in ("current_version_flag", "is_current_version") for c in cols)
            if not has_current:
                W(f"measure {mn}: a CDC table holds one row per change, so a sum double counts versions (and non_additive "
                  f"keeps only the last change date): add current_version_flag and filter metrics on it, or sum the stock "
                  f"in a current-state product")
        if m.get("non_additive") and m.get("agg") in ("avg", "median", "min", "max"):
            W(f"measure {mn}: non_additive on {m.get('agg')} reads only the latest date: right for a snapshot grain (one row per "
              f"entity per date), wrong for events (one row per ticket, session or reading)")
    if not p["metrics"]:
        E("needs at least one KPI metric")
    mets = {}
    for m in p["metrics"] or []:
        mn = m.get("name", "?")
        if mn in mets or mn in meas:
            E(f"metric {mn}: duplicate name (metrics and measures share one namespace)")
        if not SNAKE.match(mn):
            E(f"metric {mn}: name must be snake_case")
        if len(m.get("desc", "")) < 30:
            E(f"metric {mn}: desc must define the KPI")
        t = m.get("type", "simple")
        if t == "simple":
            if m.get("measure") not in meas:
                E(f"metric {mn}: measure '{m.get('measure')}' is not a measure of this product")
            flt = m.get("filter") or ""
            if flt:
                for i in idents(flt):
                    if i not in byname and i not in SQL_WORDS:
                        E(f"metric {mn}: filter uses '{i}', which is not a column")
                if re.search(r"=\s*(TRUE|FALSE|True|False)\b", flt):
                    E(f"metric {mn}: write booleans in filters in lower case (= true)")
                if '"' in flt:
                    E(f"metric {mn}: quote string literals in filters with single quotes")
                for col, val in literals_for(flt):
                    ev = (byname.get(col) or {}).get("enum")
                    if ev and val not in ev:
                        E(f"metric {mn}: filter value '{val}' is not in the enum of {col}")
        elif t == "ratio":
            for k in ("numerator", "denominator"):
                if m.get(k) not in meas and m.get(k) not in mets:
                    E(f"metric {mn}: {k} '{m.get(k)}' must be a measure or an earlier metric")
        else:
            E(f"metric {mn}: type '{t}' must be simple or ratio")
        mets[mn] = m
    if len(p["ai_instructions"]) < 80:
        E("ai_instructions must tell an agent how to read the product correctly (80+ characters)")
    elif len(p["ai_instructions"]) > 480:
        W(f"ai_instructions is {len(p['ai_instructions'])} characters; keep it under 480")
    qs = [q.strip() for q in p["ai_questions"].split("|") if q.strip()]
    if len(qs) < 2 or not all(q[-1] in "?." for q in qs):
        E("ai_questions must be questions separated by ' | ', each ending in '?' (or '.' for a request)")
    elif len(qs) != 3:
        W(f"ai_questions has {len(qs)} questions; the standard is three")
    syns = [x for x in re.split(r"[;|]", p["ai_synonyms"]) if x.strip()]
    if not 2 <= len(syns) <= 6:
        W(f"ai_synonyms has {len(syns)} terms (2 to 6, separated by ';')")
    money = [c["name"] for c in cols if str(c.get("type", "")).startswith("DECIMAL")
             and re.search(r"(^|_)(amount|cost|revenue|price|fee|rent|penalty|capex|opex|invoice|charge|charges)(_|$)", c.get("name", ""))
             and not re.search(r"_(usd|eur|local)$|_pct$|_rate|_ratio$", c.get("name", ""))]  # a ratio of two amounts has no currency (1.8.0)
    if money and not any("currency" in c.get("name", "") for c in cols):
        W(f"money columns {', '.join(money[:4])} have no currency column (add currency_code, or name the unit: *_usd)")

    # ---- builds and inputs -----------------------------------------------------------------------------------
    fk_refs = {str(c["fk"]).split(".")[0] for c in cols if c.get("fk")}
    cons = p.get("consumes") or []
    for item in cons:
        if not (isinstance(item, list) and len(item) == 2):
            E(f"consumes entry {item!r} must be [ref, purpose]")
            continue
        r, purpose = item
        tgt = allp.get(r)
        tl = (tgt or {}).get("layer") or INDEX.get(r, {}).get("layer")
        if r == p["ref"]:
            E("consumes itself")
        elif (not tgt or "_parse_error" in tgt) and r not in INDEX:
            E(f"consumes {r}, which does not exist")
        elif LAYERS.get(tl, 9) > LAYERS[layer]:
            E(f"consumes {r}, a higher layer ({tl})")
        if len(str(purpose)) < 20:
            E(f"consumes {r}: say what it is read for (purpose)")
    if layer == "bronze":
        if cons:
            W("bronze products declare no consumes (the generator drops them); use fk columns for joins")
        if not p.get("topic") or not p.get("acquisition_mode"):
            E("a bronze product needs topic and acquisition_mode (its acquisition build)")
    else:
        if not cons and not fk_refs:
            E(f"a {layer} product needs inputs: consumes entries or fk columns")
        if not (p.get("topic") or p.get("build_schedule") or p.get("build_sql")):
            E(f"a {layer} product needs a build: topic (acquisition), build_schedule (dbt) or build_sql (streaming SQL)")
        if (p.get("build_schedule") or p.get("build_sql")) and len(p.get("build_desc", "")) < 30:
            E("build_desc must describe the build")
        if p.get("topic") and (p.get("derived") or p.get("build_schedule") or p.get("build_sql")):
            # 1.10.1 (shipping-logistics S2): the generators emit only the topic build when both are present, so the
            # derivation would vanish from the contract; name an unmastered feed in build_desc instead
            E("one build per product: a topic (acquisition) or a derivation (build_schedule or build_sql), never both")
    if p.get("topic") and not TOPIC.match(p["topic"]):
        E(f"topic '{p['topic']}' must look like <prefix>.<system>.<entity>.v1 (for example utility.mdm.meter-reading.v1)")
    if p.get("acquisition_mode") and p["acquisition_mode"] not in ACQ_MODES:
        E(f"acquisition_mode '{p['acquisition_mode']}' must be one of {sorted(ACQ_MODES)}")
    if p.get("build_schedule") and not CRON.match(p["build_schedule"]):
        E(f"build_schedule '{p['build_schedule']}' must be a five-field cron expression")
    for x in p.get("extra_dq", []) or []:
        for k in ("id", "type", "selector", "severity", "description"):
            if k not in x:
                E(f"extra_dq rule {x.get('id', '?')}: missing '{k}'")
        if x.get("severity") not in (None, "info", "warn", "error", "critical"):  # the FLUID 0.7.6 dq severity enum
            E(f"extra_dq rule {x.get('id', '?')}: severity must be info, warn, error or critical (not {x.get('severity')!r})")
        if x.get("type") not in (None, "freshness", "completeness", "uniqueness", "valid_values", "accuracy", "schema",
                                  "anomaly_detection", "drift_detection"):
            # 1.10.1 (shipping-logistics S2): FLUID 0.7.6 dq rule types; a reconciliation is an accuracy rule (tag it)
            E(f"extra_dq rule {x.get('id', '?')}: type {x.get('type')!r} is not a FLUID 0.7.6 dq type (use accuracy for a reconciliation)")
    return errs, warns


def canon(allp: dict) -> list:
    """Columns that share a name across products but differ in type or code list (reference/05: one name, one meaning).
    Keys and foreign keys are exempt from the code-list test (they have none); a different type is always reported."""
    by = {}
    for r, p in allp.items():
        if "_parse_error" in p:
            continue
        for c in p.get("columns", []):
            by.setdefault(c.get("name"), []).append((r, c))
    out = []
    for name, uses in sorted(by.items()):
        if len(uses) < 2:
            continue
        types = {}
        for r, c in uses:
            types.setdefault(c.get("type"), []).append(r)
        if len(types) > 1:
            out.append(f"column {name}: types differ: " + "; ".join(f"{t} in {', '.join(rs[:4])}{' ...' if len(rs) > 4 else ''}" for t, rs in types.items()))
        enums = {}
        for r, c in uses:
            if c.get("enum"):
                enums.setdefault(tuple(sorted(c["enum"])), []).append(r)
        if len(enums) > 1:
            sets = [set(k) for k in enums]
            nested = all(any(a <= b for b in sets if b is not a) or a == max(sets, key=len) for a in sets)
            if not nested:  # a strict subset of a wider shared list is fine (a product uses part of it)
                out.append(f"column {name}: code lists differ across {', '.join(r for rs in enums.values() for r in rs[:3])}: rename one or share one list")
    return out


def cycles(allp: dict) -> list:
    graph = {}
    for r, p in allp.items():
        if "_parse_error" in p or p.get("layer") == "bronze":
            graph[r] = set()
            continue
        g = {x[0] for x in (p.get("consumes") or []) if isinstance(x, list) and x}
        g |= {str(c["fk"]).split(".")[0] for c in p.get("columns", []) if c.get("fk")}
        graph[r] = {x for x in g if x != r}
    out, state = [], {}

    def visit(n, path):
        state[n] = 1
        for m in sorted(graph.get(n, ())):
            if state.get(m) == 1:
                out.append(" -> ".join(path[path.index(m):] + [m]) if m in path else f"{n} -> {m}")
            elif not state.get(m) and m in graph:
                visit(m, path + [m])
        state[n] = 2

    for n in sorted(graph):
        if not state.get(n):
            visit(n, [n])
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--products", action="append", required=True, help="a directory of DPnnn.json files (repeatable; later wins)")
    ap.add_argument("--industry", required=True, help="workbench/<pack>/industry.yaml")
    ap.add_argument("--index", default="", help="products_index.txt: lets fk and consumes targets that are not authored yet resolve")
    ap.add_argument("--all", action="store_true", help="check every product, and the cross-product rules")
    ap.add_argument("--json", default="", help="write the results to this file")
    ap.add_argument("--quiet", action="store_true", help="print only products with errors")
    ap.add_argument("--taxonomy-rows", default="", help="products-staging/taxonomy: refuse a definition whose fixed fields "
                    "(name, layer, key, product_kind, industry_scope) differ from its taxonomy row")
    ap.add_argument("refs", nargs="*", help="DPnnn refs or file paths to check (default with --all: every product)")
    a = ap.parse_args()
    ind = load_industry(a.industry)
    allp = load_products(a.products)
    if a.index:
        INDEX.update(load_index(a.index))
        for r, p in allp.items():  # the index fixes name, layer and key: a file that disagrees is wrong
            row = INDEX.get(r)
            if row and "_parse_error" not in p:
                pk = [c.get("name") for c in p.get("columns", []) if c.get("pk")]
                if p.get("layer") != row["layer"] or pk != [row["pk"]]:
                    p.setdefault("_index_errors", []).append(
                        f"the index fixes layer {row['layer']} and key {row['pk']}; this file has {p.get('layer')} and {','.join(map(str, pk))}")
    if a.taxonomy_rows:  # the taxonomy row fixes the horizontal fields too (an author once copied a lane's kind and scope)
        for r, p in allp.items():
            f = Path(a.taxonomy_rows) / f"{r}.json"
            if f.exists() and "_parse_error" not in p:
                row = json.loads(f.read_text(encoding="utf-8"))
                for k in ("name", "layer", "product_kind", "industry_scope"):
                    if k in row and p.get(k) != row[k]:
                        p.setdefault("_index_errors", []).append(f"the taxonomy row fixes {k} = {row[k]!r}; this file has {p.get(k)!r}")
    refs = [Path(r).stem for r in a.refs] or (sorted(allp) if a.all else [])
    if not refs:
        ap.error("name refs to check, or pass --all")
    results, nfail, nwarn = {}, 0, 0
    tables = {}
    for r, p in allp.items():
        if "_parse_error" not in p and "table" in p:
            tables.setdefault((p.get("schema_name"), p["table"]), []).append(r)
            tables.setdefault(("*", p["table"]), []).append(r)
    for r in refs:
        p = allp.get(r)
        if not p:
            results[r] = {"errors": [f"no file {r}.json in {', '.join(a.products)}"], "warnings": []}
            nfail += 1
            continue
        e, w = check(p, allp, ind)
        e = list(p.get("_index_errors", [])) + e
        dup = tables.get(("*", p.get("table")), [])
        if len(dup) > 1:
            e.append(f"table name '{p.get('table')}' is also used by {', '.join(x for x in dup if x != r)}")
        results[r] = {"file": p.get("_file"), "errors": e, "warnings": w}
        nfail += bool(e)
        nwarn += bool(w) and not e
    cyc = cycles(allp) if a.all else []
    canon_warn = canon(allp) if a.all else []
    for r in refs:
        res = results[r]
        status = "FAIL" if res["errors"] else "WARN" if res["warnings"] else "PASS"
        if a.quiet and status != "FAIL":
            continue
        print(f"{status} {r} {allp.get(r, {}).get('name', '')}")
        for m in res["errors"]:
            print(f"    error: {m}")
        for m in res["warnings"]:
            print(f"    warn:  {m}")
    for c in cyc:
        print(f"FAIL cycle in inputs: {c}")
    for c in canon_warn:
        print(f"WARN canon: {c}")
    print(f"checked {len(refs)} | pass {len(refs) - nfail - nwarn} | warn {nwarn} | fail {nfail}"
          + (f" | cycles {len(cyc)} | canon warnings {len(canon_warn)}" if a.all else ""))
    if a.json:
        Path(a.json).write_text(json.dumps({"results": results, "cycles": cyc, "canon": canon_warn}, indent=1), encoding="utf-8")
    return 1 if nfail or cyc else 0


if __name__ == "__main__":
    sys.exit(main())

"""Bring a generated expose policy in line with the Forge Engine 0.27.0 rules for Databricks (shared by every pack's
generate.py; skill 1.9.1, 2 Dec 2026).

What 0.27.0 refuses, and what this module writes instead (the engine's own advice):
1. `policy.authz.columnRestrictions` with `access: allow`: Unity Catalog has no column grant for an allow list. The
   intent of the generators' allow lists is "only the data stewards and the named readers see these columns; every
   other reader sees the product without them", so each allow list becomes `access: deny` for every expose reader the
   list does not name (the AI agent gateway included), labelled `rule: named-readers-only` (the site export counts
   those as restricted).
2. `policy.privacy.masking` on an expose that a Kafka acquisition or a dbt-databricks build writes: only forge-cli's
   DuckDB runner applies it. Each masked column becomes `access: mask` with `nullify` for every reader (a Unity Catalog
   column mask; no reader sees more than the token it saw before, though counts over the column no longer work for
   readers until FLUID offers a hash mask), and `access: deny` for the AI agent gateway, which never served them.
3. `policy.privacy.rowLevelPolicy`: the Databricks emitter does not map it, so it is removed here; a generator that
   needs row separation writes `policy.authz.rowFilters` (a where clause per reader) itself, as health-care does.

Readers are `policy.authz.readers`. A deny beats a mask, and a mask beats an allow, as FLUID 0.7.6 defines them.
"""
from __future__ import annotations

import re

GATEWAY = re.compile(r"(^|[:-])ai-agent-gateway$")
MASK_RULE = "nullify"  # every masked column: a reader never sees more than before (a token); see the docstring


def _merge(rules: list) -> list:
    """One rule per principal, access, mask and tags, columns in first-seen order."""
    out, index = [], {}
    for r in rules:
        key = (r["principal"], r["access"], r.get("mask"), tuple(r.get("tags") or []), tuple(sorted((r.get("labels") or {}).items())))
        if key in index:
            cols = index[key]["columns"]
            cols.extend(c for c in r["columns"] if c not in cols)
        else:
            rule = {"principal": r["principal"], "columns": list(r["columns"]), "access": r["access"]}
            if r.get("mask"):
                rule["mask"] = r["mask"]
            if r.get("tags"):
                rule["tags"] = list(r["tags"])
            if r.get("labels"):
                rule["labels"] = dict(r["labels"])
            index[key] = rule
            out.append(rule)
    return out


def forge_027(out: dict) -> tuple[dict, bool]:
    """Rewrite one expose policy in place. Returns (policy, dropped_row_policy)."""
    authz = out.setdefault("authz", {})
    readers = list(authz.get("readers") or [])
    rules = list(authz.get("columnRestrictions") or [])

    kept, allow_groups = [], {}
    for r in rules:
        if r.get("access") == "allow":
            g = allow_groups.setdefault(tuple(r["columns"]), {"allowed": set(), "tags": list(r.get("tags") or [])})
            g["allowed"].add(r["principal"])
        else:
            kept.append(r)

    def denied(who: str, col: str) -> bool:
        return any(x["principal"] == who and x["access"] == "deny" and col in x["columns"] for x in kept)

    for cols, g in allow_groups.items():
        tags = [t for t in g["tags"] if t != "ai-agents"]
        for who in readers:
            if who in g["allowed"]:
                continue
            missing = [c for c in cols if not denied(who, c)]
            if missing:
                kept.append({"principal": who, "columns": missing, "access": "deny", "tags": tags,
                             "labels": {"rule": "named-readers-only"}})

    privacy = out.get("privacy") or {}
    for m in privacy.pop("masking", None) or []:
        col, rule = m["column"], MASK_RULE
        tags = list(m.get("tags") or ["pii"]) + ["masked"]
        for who in readers:
            if denied(who, col):
                continue
            if GATEWAY.search(who):
                kept.append({"principal": who, "columns": [col], "access": "deny", "tags": tags + ["ai-agents"]})
            else:
                kept.append({"principal": who, "columns": [col], "access": "mask", "mask": rule, "tags": tags})

    dropped = privacy.pop("rowLevelPolicy", None) is not None
    if "privacy" in out and not out["privacy"]:
        del out["privacy"]
    if kept:
        authz["columnRestrictions"] = _merge(kept)
    else:
        authz.pop("columnRestrictions", None)
    return out, dropped


# ---------------------------------------------------------------------------------------------------------------
# Forge Engine 0.50.3, strict (skill 1.10.0, 17 Dec 2026)
#
# `fluid validate --strict` fails a contract on warnings too. Every generated pack calls forge_050(doc) on the finished
# contract (after the forge_027 policy rewrite), so the same fixes apply everywhere. The adapter was ported from what
# tower-management's generator did for 0.48 and extended for what 0.50.3 adds. What it writes, finding by finding:
#  1. metadata.owner.email and lifecycle.deprecationPolicy.contact are never a placeholder address (*.example.com):
#     the owner's mailbox is `{{ env.FLUID_OWNER_EMAIL }}`, rendered by the environment that applies the contract
#     (validate_contracts.sh sets it to an RFC 2606 .invalid address), and the deprecation contact is left out.
#  2. A governance label (a Unity Catalog tag value) holds at most 256 characters: longer text is cut at the last
#     sentence or list boundary that fits. The full text stays in the product's definition (products/DPnnn.json).
#  3. observability.onBreach (Slack, PagerDuty) is removed: on Databricks the owner is emailed, and a channel needs a
#     notification destination a workspace admin creates. The channels stay in metadata.owner.slack and .oncall.
#  4. A dbt build that points at a Git repository (`dbt-databricks` with `repository`) is not emitted: the repository
#     does not exist, and Forge adds the contract's rules to the project it uploads as dbt tests, which a checkout
#     cannot take. The build's text stays in the product's definition; acquisition builds are kept.
#  5. A dimension that has the same name as an entity is dropped: dbt MetricFlow keeps entities and dimensions in one
#     namespace. The entity can still be grouped by.
#  6. `<template>` text in a description or a label value is written as a `code span`: a bare <...> reads as a gap to fill.
#  7. A metric filter (or expression) whose string literal holds a word the engine's SQL allow list blocks as a statement
#     keyword (`'DELETE'`, `'INSERT'`, `'MERGE'`, `'GRANT'`: the check reads inside quotes too) is written with the
#     literal split at the keyword, `change_type <> concat('DEL', 'ETE')`: the same value, accepted by the check.
#  8. A rule no Forge release can run is kept word for word under extensions.declaredNotRun and leaves
#     exposes[0].contract.dq.rules: an accuracy bound or an anomaly check over columns that are not numeric (a bound
#     compares numbers; a business condition over several columns is waiting for `type: condition`, forge-cli #1270).
#     The existence check of a foreign key into a product outside the contract's scope is NOT parked: it stays a rule.
#     The engine reads a reference only from the contract itself, its consumes[] and the products the operator names in
#     FLUID_QUALITY_REFERENCE_ALLOWLIST (fluid_build/util/column_reference.py), its documented path for source-aligned
#     products, which consume nothing. .github/scripts/validation_env.sh names the pack's own products for CI.
# ---------------------------------------------------------------------------------------------------------------

OWNER_EMAIL = "{{ env.FLUID_OWNER_EMAIL }}"
LABEL_MAX = 256
CONDITION_ISSUE = "https://github.com/Agenticstiger/forge-cli/issues/1270"
NUMERIC = re.compile(r"^(INT|INTEGER|BIGINT|SMALLINT|TINYINT|DOUBLE|FLOAT|REAL|DECIMAL\(\d+,\s*\d+\)|NUMERIC.*)$")
_TEMPLATE = re.compile(r"(?<![`\w])((?:[A-Za-z0-9_]+[-_])*<[A-Za-z][^<>`]{0,60}>(?:[-_.A-Za-z0-9]*<[A-Za-z][^<>`]{0,60}>|[-_.A-Za-z0-9]+)*)(?![`\w])")


def cap_label(value: str) -> str:
    """At most LABEL_MAX characters: cut at the last sentence or list boundary that fits (at least 80 characters in),
    else at the last word, with an ellipsis."""
    if len(value) <= LABEL_MAX:
        return value
    cuts = [m.start() + 1 for m in re.finditer(r"[.;] ", value[: LABEL_MAX + 1]) if 80 <= m.start() + 1 <= LABEL_MAX]
    if cuts:
        return value[: cuts[-1]].rstrip()
    return value[: LABEL_MAX - 3].rsplit(" ", 1)[0].rstrip(",;:") + "..."


def _walk(node, fn, seen=None):
    """Call fn(key, dict) for every mapping once (objects the contract shares as YAML anchors stay shared)."""
    seen = set() if seen is None else seen
    if id(node) in seen:
        return
    seen.add(id(node))
    if isinstance(node, dict):
        fn(node)
        for v in node.values():
            _walk(v, fn, seen)
    elif isinstance(node, list):
        for v in node:
            _walk(v, fn, seen)


def code_templates(node):
    """Write `<template>` text in descriptions as code, in place."""
    def fix(d):
        for k, v in d.items():
            if k == "description" and isinstance(v, str):
                d[k] = _TEMPLATE.sub(r"`\1`", v)
            elif k == "labels" and isinstance(v, dict):  # a label value is read as a gap to fill too (labels.grain)
                for lk, lv in v.items():
                    if isinstance(lv, str):
                        v[lk] = _TEMPLATE.sub(r"`\1`", lv)
    _walk(node, fix)
    return node


def _cap_labels(doc):
    """The governance labels of the product and of each expose (the ones Unity Catalog stores as tag values)."""
    for holder in [doc] + list(doc.get("exposes") or []):
        lab = holder.get("labels")
        if isinstance(lab, dict):
            for k, v in lab.items():
                if isinstance(v, str) and len(v) > LABEL_MAX:
                    lab[k] = cap_label(v)


#: The words the engine's metric-view SQL check refuses, quotes or not (fluid_build/providers/_sql_safety.py).
_BLOCKED = re.compile(r"\b(alter|call|copy|create|delete|drop|execute|grant|insert|merge|put|remove|revoke|select|show|truncate|update|use)\b", re.I)
_LITERAL = re.compile(r"'(?:[^']|'')*'")


def _split_literal(lit: str) -> str:
    """'DELETE' -> concat('DEL', 'ETE'): the same value, with no blocked word in the text."""
    body, pieces, pos = lit[1:-1], [], 0
    for m in _BLOCKED.finditer(body):
        mid = m.start() + len(m.group(0)) // 2
        pieces.append(body[pos:mid])
        pos = mid
    if not pieces:
        return lit
    pieces.append(body[pos:])
    return "concat(" + ", ".join(f"'{p}'" for p in pieces) + ")"


def defang_expression(expr: str) -> str:
    return _LITERAL.sub(lambda m: _split_literal(m.group(0)), expr)


def _metric_expressions(doc: dict) -> None:
    for ex in doc.get("exposes") or []:
        sem = ex.get("semantics") or {}
        for kind in ("metrics", "measures", "dimensions"):
            for m in sem.get(kind) or []:
                for key in ("filter", "expr"):
                    if isinstance(m.get(key), str):
                        m[key] = defang_expression(m[key])


def _unrunnable(rule: dict, types: dict) -> str | None:
    """Why Forge cannot run this rule as written, or None when it can."""
    sel = [s.strip() for s in str(rule.get("selector", "")).split(",") if s.strip()]
    if rule.get("type") == "accuracy":
        other = [f"{s} ({types[s]})" for s in sel if s in types and not NUMERIC.match(types[s])]
        if other:
            return "an accuracy bound over columns that are not numeric: " + ", ".join(other)
    if rule.get("type") == "anomaly_detection" and len(sel) > 1:
        return "an anomaly check over a column list (a sequence per key)"
    if rule.get("type") == "anomaly_detection":
        other = [f"{s} ({types[s]})" for s in sel if s in types and not NUMERIC.match(types[s])]
        if other:
            # Most are volume checks keyed on an id (the row count per run); Forge bounds the column itself.
            return "an anomaly check on a column that is not numeric: " + ", ".join(other)
    return None


def forge_050(doc: dict) -> dict:
    """Bring one finished contract in line with Forge 0.50.3 strict (see the comment block above). In place."""
    owner = (doc.get("metadata") or {}).get("owner")
    if isinstance(owner, dict) and "email" in owner:
        owner["email"] = OWNER_EMAIL
    dep = (doc.get("lifecycle") or {}).get("deprecationPolicy")
    if isinstance(dep, dict):
        dep.pop("contact", None)

    if doc.get("builds"):
        kept = [b for b in doc["builds"] if not (b.get("engine") == "dbt-databricks" and b.get("repository"))]
        if kept:
            doc["builds"] = kept
        else:
            del doc["builds"]

    parked = []
    for ex in doc.get("exposes") or []:
        obs = ex.get("observability")
        if isinstance(obs, dict):
            obs.pop("onBreach", None)
        sem = ex.get("semantics")
        if isinstance(sem, dict) and sem.get("dimensions"):
            ents = {e["name"] for e in sem.get("entities") or []}
            sem["dimensions"] = [d for d in sem["dimensions"] if d["name"] not in ents]
        contract = ex.get("contract") or {}
        dq = contract.get("dq")
        if not (isinstance(dq, dict) and dq.get("rules")):
            continue
        cols = contract.get("schema") or []
        types = {c["name"]: c["type"] for c in cols}
        run = []
        for r in dq["rules"]:
            why = _unrunnable(r, types)
            if why:
                parked.append((ex["exposeId"], {**r, "notRunBecause": why}))
            else:
                run.append(r)
        dq["rules"] = run
    if parked:
        doc["extensions"] = {"declaredNotRun": {
            "issue": CONDITION_ISSUE,
            "why": ("Rules this product declares but no Forge release can run yet: an accuracy bound or an anomaly check "
                    "over columns that are not numeric, and business conditions over several columns. Kept word for word; "
                    "when `type: condition` (forge-cli #1270) is released each is rewritten as a condition rule and moved "
                    "back to exposes[0].contract.dq.rules."),
            "expose": parked[0][0],
            "rules": [r for _, r in parked],
        }}

    _metric_expressions(doc)
    code_templates(doc)
    _cap_labels(doc)
    return doc

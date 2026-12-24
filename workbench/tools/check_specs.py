#!/usr/bin/env python3
"""Validate authored product specs against the FS accelerator spec format.

Usage:
  check_specs.py <spec.json> [more.json ...] [--expect DP001,DP002 | --expect-file chunk_in.json]
Exit 0 = clean, 1 = errors.
"""
import json
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import fslib as L  # noqa: E402

REQUIRED_KEYS = [
    "id", "subdomain", "capability", "kind", "latency", "class", "ai", "juris", "regs",
    "retention", "xborder", "pk", "time", "purpose", "cols",
]
CLASS_RANK = {"public": 0, "internal": 1, "confidential": 2, "restricted": 3}
SENS_RANK = {
    "none": 0, "internal": 1, "confidential": 2, "tokenized": 2, "encrypted": 2,
    "anonymized": 1, "pii": 2, "restricted": 3,
}


def check_spec(s, tax):
    errs, warns = [], []
    pid = s.get("id", "?")

    def E(msg):
        errs.append(f"{pid}: {msg}")

    def W(msg):
        warns.append(f"{pid}: {msg}")

    for k in REQUIRED_KEYS:
        if k not in s:
            E(f"missing key '{k}'")
    if errs:
        return errs, warns
    extra = set(s) - set(REQUIRED_KEYS) - {"metrics", "fresh", "note", "unique"}
    if extra:
        E(f"unknown keys {sorted(extra)}")
    if pid not in tax:
        E("id not in taxonomy")
        return errs, warns
    if s["kind"] not in L.KINDS:
        E(f"kind '{s['kind']}' not in {sorted(L.KINDS)}")
    if s["latency"] not in L.LATENCY:
        E(f"latency '{s['latency']}' not in {sorted(L.LATENCY)}")
    if s["class"] not in L.CLASSES:
        E(f"class '{s['class']}' not in {sorted(L.CLASSES)}")
    if s["ai"] not in L.AI_TIERS:
        E(f"ai '{s['ai']}' not in {sorted(L.AI_TIERS)}")
    if s["juris"] not in L.JURISDICTIONS:
        E(f"juris '{s['juris']}' not in {sorted(L.JURISDICTIONS)}")
    if not L.ISO_RETENTION_RE.match(str(s["retention"])):
        E(f"retention '{s['retention']}' must look like P7Y / P90D / P18M")
    if not isinstance(s["xborder"], bool):
        E("xborder must be true/false")
    if "fresh" in s and not re.match(r"^P(T?\d+[SMHD]|\d+[DWMY]|T\d+[HMS])$", str(s["fresh"])):
        E(f"fresh '{s['fresh']}' must be an ISO-8601 duration such as PT30S, PT2H, P1D, P31D")
    if not isinstance(s["regs"], list) or len(s["regs"]) > 6 or any(not L.KEBAB_RE.match(str(r)) for r in s["regs"]):
        E("regs must be a list (<=6) of lowercase-kebab tokens, e.g. ['gdpr','mifid-ii']")
    if s["subdomain"] not in L.ALL_SUBDOMAINS:
        E(f"subdomain '{s['subdomain']}' is not in the controlled list (see BRIEF.md)")
    for k in ("subdomain", "capability"):
        if not isinstance(s[k], str) or not (3 <= len(s[k]) <= 70):
            E(f"{k} must be a 3-70 char string")
    if re.search(r"[\"']|:\s", str(s["subdomain"]) + str(s["capability"])):
        E("subdomain/capability must not contain quotes or ': '")
    if not isinstance(s["purpose"], str) or not (25 <= len(s["purpose"]) <= 260):
        E("purpose must be a 25-260 char sentence")

    cols = s["cols"]
    if not isinstance(cols, list) or not (8 <= len(cols) <= 16):
        E(f"cols must be a list of 8-16 columns (got {len(cols) if isinstance(cols, list) else type(cols)})")
        return errs, warns

    names, colmap = [], {}
    sens_max = 0
    has_pii = False
    for i, c in enumerate(cols):
        if not isinstance(c, list) or len(c) not in (6, 7):
            E(f"col[{i}] must be [name,type,required,role,sens,desc(,rule)]")
            continue
        name, typ, req, role, sens, desc = c[:6]
        rule = c[6] if len(c) == 7 else None
        if not isinstance(name, str) or not L.COL_RE.match(name):
            E(f"col[{i}] name '{name}' must be snake_case (^[a-z][a-z0-9_]{{0,47}}$, no leading underscore)")
            continue
        if name in colmap:
            E(f"duplicate column '{name}'")
            continue
        names.append(name)
        colmap[name] = c
        if not L.TYPE_RE.match(str(typ)):
            E(f"col '{name}' type '{typ}' not allowed (STRING INTEGER BIGINT DOUBLE BOOLEAN DATE TIMESTAMP JSON BINARY ARRAY<STRING> DECIMAL(p,s))")
        if req not in (0, 1, True, False):
            E(f"col '{name}' required must be 1/0")
        m = re.fullmatch(r"measure:(\w+)", str(role))
        if m:
            if m.group(1) not in L.MEASURE_AGGS:
                E(f"col '{name}' measure agg '{m.group(1)}' not in {sorted(L.MEASURE_AGGS)}")
            elif m.group(1) != "count_distinct" and not L.NUMERIC_TYPE_RE.match(str(typ)):
                E(f"col '{name}' is a numeric measure but type is {typ}")
        elif role not in L.ROLES_SIMPLE:
            E(f"col '{name}' role '{role}' invalid (key fk dim time attr measure:<agg>)")
        if role == "time" and typ not in L.TIME_TYPES:
            E(f"col '{name}' role time must be DATE or TIMESTAMP")
        if role == "key" and req not in (1, True):
            E(f"key col '{name}' must be required=1")
        if sens not in L.SENSITIVITIES:
            E(f"col '{name}' sens '{sens}' not in {sorted(L.SENSITIVITIES)}")
        else:
            sens_max = max(sens_max, SENS_RANK[sens])
            if sens == "pii":
                has_pii = True
        if not isinstance(desc, str) or not (8 <= len(desc) <= 170):
            E(f"col '{name}' description must be 8-170 chars")
        elif re.search(r"[\"\\]", desc):
            E(f"col '{name}' description must not contain double quotes or backslashes")
        if rule is not None:
            try:
                L.parse_rule(rule)
            except Exception as ex:  # noqa: BLE001
                E(f"col '{name}' rule '{rule}': {ex}")

    # keys / time
    pk = s["pk"]
    if not isinstance(pk, list) or not pk:
        E("pk must be a non-empty list of column names")
    else:
        for p in pk:
            if p not in colmap:
                E(f"pk column '{p}' not among cols")
            elif colmap[p][3] not in ("key", "time"):
                E(f"pk column '{p}' must have role 'key' (or 'time' for an as-of/business date)")
            elif colmap[p][2] not in (1, True):
                E(f"pk column '{p}' must be required=1")
        keys = [n for n, c in colmap.items() if c[3] == "key"]
        if not set(keys) <= set(pk):
            E(f"every column with role 'key' {keys} must be listed in pk {pk}")
        if not any(colmap[p][3] == "key" for p in pk if p in colmap):
            E("pk must contain at least one column with role 'key'")
    t = s["time"]
    if t not in colmap:
        E(f"time column '{t}' not among cols")
    elif colmap[t][3] != "time":
        E(f"time column '{t}' must have role 'time'")

    # sensitivity / class / ai coherence
    cls_rank = CLASS_RANK.get(s["class"], 0)
    if cls_rank < min(sens_max, 3):
        E(f"class '{s['class']}' is lower than the most sensitive column (rank {sens_max}); raise class")
    if has_pii and s["ai"] not in ("restricted", "none"):
        E("product has pii columns so ai must be 'restricted' or 'none'")
    if sens_max == 3 and s["ai"] not in ("restricted", "none"):
        E("product has restricted columns so ai must be 'restricted' or 'none'")
    if s["class"] in ("confidential", "restricted") and s["ai"] == "open":
        E(f"class {s['class']} cannot have ai 'open'")
    if s["class"] == "restricted" and s["ai"] == "controlled":
        E("class restricted cannot have ai 'controlled'")
    if s["class"] == "public" and sens_max > 0:
        W("class public but some columns are not sensitivity none")

    if s["kind"] == "stream" and s["latency"] in ("daily", "periodic"):
        W("kind stream with latency daily/periodic - a stream should be realtime/near_realtime/intraday")
    if "note" in s and (not isinstance(s["note"], str) or len(s["note"]) > 200):
        E("note must be a string of at most 200 chars")
    # unique keys (optional): list of column-name lists, each column present
    for uk in s.get("unique", []):
        if not isinstance(uk, list) or not uk or any(c not in colmap for c in uk):
            E(f"unique key {uk} must be a non-empty list of existing column names")
    # metrics: simple / ratio / derived, names unique and distinct from measure names
    measures = {n for n, c in colmap.items() if str(c[3]).startswith("measure:")}
    seen_metric = set()
    for m in s.get("metrics", []):
        if not isinstance(m, dict) or not {"name", "type", "description"} <= set(m):
            E("metric must be {name,type,description,...}")
            continue
        nm = m["name"]
        if not re.fullmatch(r"[a-z][a-z0-9_]{2,60}", nm):
            E(f"metric name '{nm}' invalid (snake_case, 3-61 chars)")
        if nm in measures:
            E(f"metric name '{nm}' collides with a measure column name (measures auto-create metrics of that name)")
        if nm in seen_metric:
            E(f"duplicate metric name '{nm}'")
        if not (20 <= len(str(m["description"])) <= 220) or re.search(r'["\\]', str(m["description"])):
            E(f"metric '{nm}' description must be 20-220 chars without quotes/backslashes")
        avail = measures | seen_metric
        t = m["type"]
        if t == "simple":
            if m.get("measure") not in measures:
                E(f"metric '{nm}' measure must be one of {sorted(measures)}")
            if "filter" in m and not (isinstance(m["filter"], str) and 3 <= len(m["filter"]) <= 160):
                E(f"metric '{nm}' filter must be a 3-160 char SQL predicate string")
        elif t == "ratio":
            for k in ("numerator", "denominator"):
                if m.get(k) not in avail:
                    E(f"metric '{nm}' {k} must be a measure or an earlier metric: {sorted(avail)}")
        elif t == "derived":
            ins = m.get("inputs")
            if not isinstance(ins, list) or not ins or any(i not in avail for i in ins):
                E(f"metric '{nm}' inputs must be measures or earlier metrics: {sorted(avail)}")
            if not (isinstance(m.get("expr"), str) and 3 <= len(m["expr"]) <= 160):
                E(f"metric '{nm}' derived needs expr (3-160 chars) over its inputs")
            elif isinstance(ins, list) and not any(re.search(r"\b" + re.escape(i) + r"\b", m["expr"]) for i in ins):
                E(f"metric '{nm}' expr must reference at least one of its inputs")
        else:
            E(f"metric '{nm}' type must be simple, ratio or derived")
        if "dtype" in m and m["dtype"] not in ("Decimal", "Integer", "Float"):
            E(f"metric '{nm}' dtype must be Decimal, Integer or Float")
        seen_metric.add(nm)
    return errs, warns


def main(argv):
    tax = L.by_id(L.load_taxonomy())
    files, expect = [], None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--expect":
            expect = set(argv[i + 1].split(","))
            i += 2
            continue
        if a == "--expect-file":
            expect = {r["id"] for r in json.load(open(argv[i + 1]))}
            i += 2
            continue
        files.append(a)
        i += 1
    all_errs, all_warns, seen = [], [], {}
    for f in files:
        try:
            data = json.load(open(f))
        except Exception as ex:  # noqa: BLE001
            all_errs.append(f"{f}: not valid JSON ({ex})")
            continue
        items = data if isinstance(data, list) else data.get("products", [])
        for s in items:
            if s.get("id") in seen:
                all_errs.append(f"{s.get('id')}: duplicate across {seen[s['id']]} and {f}")
            seen[s.get("id")] = f
            e, w = check_spec(s, tax)
            all_errs += e
            all_warns += w
    if expect is not None:
        missing = sorted(expect - set(seen))
        unexpected = sorted(set(seen) - expect)
        if missing:
            all_errs.append(f"missing products: {missing}")
        if unexpected:
            all_errs.append(f"unexpected products: {unexpected}")
    for w in all_warns:
        print("WARN ", w)
    for e in all_errs:
        print("ERROR", e)
    print(f"checked {len(seen)} specs: {len(all_errs)} errors, {len(all_warns)} warnings")
    return 1 if all_errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

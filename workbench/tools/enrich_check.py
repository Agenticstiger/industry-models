#!/usr/bin/env python3
"""Validate expert-review output (revised spec + enrichment) for one chunk.

Usage: enrich_check.py OUT.json --in IN.json
Exit 0 = clean. Errors must be fixed by the reviewer; warnings are advisory.
"""
import argparse
import datetime
import decimal
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402
from check_specs import check_spec  # noqa: E402

RANK = {"bronze": 0, "silver": 1, "gold": 2}
PROTECTED = ("id", "subdomain", "juris", "xborder")
KEBAB = re.compile(r"^[a-z0-9][a-z0-9-]{1,38}[a-z0-9]$")
RATIO_ERR = re.compile(r"(^|_)(pct|percent|percentage|ratio|rate|probability|yield|bps|score|correlation|multiple)(_|$)")
RATIO_WARN = re.compile(r"(^|_)(weight|spread|coverage|utili[sz]ation|elasticity)(_|$)")
STOCK_ERR = re.compile(r"(balance|exposure|outstanding|inventory|encumbrance|collateral_value|market_value|expected_shortfall|(^|_)(holding|holdings|nav|var|es|delta|gamma|vega|theta|rho|dv01|pv01|cs01)(_|$))")
TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,9})?Z$")


def load_index():
    idx = {}
    for line in open(os.path.join(L.SCRATCH, "products_index.txt")):
        parts = line.rstrip("\n").split("|")
        if len(parts) < 7:
            continue
        pid, name, _tier, layer, sec, sub, pk = parts[:7]
        idx[pid] = {"name": name, "layer": layer, "pk": pk.replace("pk=", "").split(","), "sec": sec}
    return idx


def ex_error(typ, ex, rule):
    """Return an error string if the example value cannot be a value of this column."""
    if not isinstance(ex, str) or not ex.strip():
        return "example must be a non-empty string"
    if len(ex) > 48:
        return "example longer than 48 chars"
    if re.search(r"[\n\r\t\\]", ex):
        return "example must not contain newlines, tabs or backslashes"
    kind, _, body = (rule or "").partition(":")
    try:
        if typ == "STRING":
            pass
        elif typ in ("INTEGER", "BIGINT"):
            int(ex)
        elif typ == "DOUBLE":
            float(ex)
        elif typ.startswith("DECIMAL"):
            p, s = map(int, re.match(r"DECIMAL\((\d+),(\d+)\)", typ).groups())
            d = decimal.Decimal(ex)
            sign, digits, exp = d.as_tuple()
            scale = max(0, -exp)
            intdigits = max(0, len(digits) + exp) if exp < 0 else len(digits) + exp
            if scale > s or intdigits > p - s:
                return f"{ex} does not fit {typ}"
        elif typ == "BOOLEAN":
            if ex not in ("true", "false"):
                return "BOOLEAN example must be true or false"
        elif typ == "DATE":
            datetime.date.fromisoformat(ex)
        elif typ == "TIMESTAMP":
            if not TS_RE.match(ex):
                return "TIMESTAMP example must look like 2026-03-31T14:05:22Z"
            datetime.datetime.strptime(ex[:19], "%Y-%m-%dT%H:%M:%S")
        elif typ == "JSON":
            json.loads(ex)
        elif typ == "BINARY":
            if not re.fullmatch(r"0x[0-9a-fA-F]{2,}", ex):
                return "BINARY example must be 0x-prefixed hex"
        elif typ == "ARRAY<STRING>":
            v = json.loads(ex)
            if not isinstance(v, list) or any(not isinstance(i, str) for i in v):
                return "ARRAY<STRING> example must be a JSON array of strings"
    except Exception as e:  # noqa: BLE001
        return f"example does not parse as {typ}: {e}"
    if kind == "enum" and ex not in body.split("|"):
        return f"example {ex!r} is not one of the enum values"
    if kind == "regex" and not re.fullmatch(body, ex):
        return f"example {ex!r} does not match regex {body}"
    if kind == "range":
        m = re.fullmatch(r"(-?\d+(?:\.\d+)?)?\.\.(-?\d+(?:\.\d+)?)?", body)
        v = float(ex)
        if m.group(1) is not None and v < float(m.group(1)):
            return f"example {ex} below range minimum"
        if m.group(2) is not None and v > float(m.group(2)):
            return f"example {ex} above range maximum"
    return None


def check_item(o, old, tax, idx, errs, warns):
    pid = o.get("id", "?")

    def E(m):
        errs.append(f"{pid}: {m}")

    def W(m):
        warns.append(f"{pid}: {m}")

    need = ["id", "verdict", "changes", "spec", "summary", "why", "standards", "consumers", "grain", "ai", "cols",
            "nonadd", "upstream", "refs", "dq_extra", "open_questions"]
    miss = [k for k in need if k not in o]
    if miss:
        E(f"missing keys {miss}")
        return
    extra = set(o) - set(need)
    if extra:
        E(f"unknown keys {sorted(extra)}")
    spec = o["spec"]
    if spec.get("id") != pid:
        E("spec.id must equal id")
        return
    t = tax[pid]
    layer = t["layer"]

    # ---- spec ------------------------------------------------------------------------------
    e, w = check_spec(spec, {pid: t})
    errs.extend(e)
    warns.extend(w)
    if o["verdict"] not in ("keep", "revised"):
        E("verdict must be keep or revised")
    for f in PROTECTED:
        if spec.get(f) != old.get(f):
            E(f"protected field '{f}' changed ({old.get(f)!r} -> {spec.get(f)!r}); it was curated and must not change")
    same = json.dumps(spec, sort_keys=True) == json.dumps(old, sort_keys=True)
    if o["verdict"] == "keep" and not same:
        E("verdict is keep but spec differs from the input spec")
    if o["verdict"] == "revised":
        if same:
            E("verdict is revised but spec is identical to the input spec")
        if not (isinstance(o["changes"], list) and 1 <= len(o["changes"]) <= 8
                and all(isinstance(c, str) and 10 <= len(c) <= 200 for c in o["changes"])):
            E("revised needs 1-8 change sentences of 10-200 chars")
    elif o["changes"] != []:
        E("keep must have changes = []")

    cols = {c[0]: c for c in spec["cols"]}
    colnames = list(cols)

    # ---- text fields ------------------------------------------------------------------------
    def text(name, lo, hi):
        v = o[name]
        if not isinstance(v, str) or not (lo <= len(v) <= hi):
            E(f"{name} must be {lo}-{hi} chars")
        elif re.search(r'["\\\n\r]', v):
            E(f"{name} must not contain double quotes, backslashes or newlines")
        return v

    summ = text("summary", 240, 520)
    if isinstance(summ, str) and summ.strip().rstrip(".") == t["description"].strip().rstrip("."):
        E("summary just repeats the taxonomy description")
    text("why", 50, 200)
    g = text("grain", 25, 160)
    if isinstance(g, str) and not g.startswith("One row per"):
        E("grain must start with 'One row per'")
    if not (isinstance(o["standards"], list) and len(o["standards"]) <= 4
            and all(isinstance(x, str) and 2 <= len(x) <= 48 and '"' not in x for x in o["standards"])):
        E("standards must be a list of <=4 strings of <=48 chars")
    cons = o["consumers"]
    if not (isinstance(cons, list) and 2 <= len(cons) <= 4 and all(isinstance(x, str) and KEBAB.match(x) for x in cons)):
        E("consumers must be 2-4 kebab-case tokens (3-40 chars)")

    # ---- ai context ---------------------------------------------------------------------------
    ai = o["ai"]
    if not isinstance(ai, dict) or set(ai) != {"instructions", "questions", "synonyms"}:
        E("ai must be {instructions, questions, synonyms}")
    else:
        ins = ai["instructions"]
        if not (isinstance(ins, str) and 40 <= len(ins) <= 320) or re.search(r'["\\\n]', ins):
            E("ai.instructions must be 40-320 chars, no quotes/backslashes/newlines")
        qs = ai["questions"]
        if not (isinstance(qs, list) and len(qs) == 3 and all(isinstance(q, str) and 25 <= len(q) <= 160
                                                            and q.strip().endswith("?") and '"' not in q and "|" not in q for q in qs)):
            E("ai.questions must be exactly 3 questions (25-160 chars, end with ?, no quotes or |)")
        sy = ai["synonyms"]
        if not (isinstance(sy, list) and 2 <= len(sy) <= 6 and all(isinstance(x, str) and 2 <= len(x) <= 40 and '"' not in x and ";" not in x for x in sy)):
            E("ai.synonyms must be 2-6 terms (<=40 chars, no quotes or ;)")

    # ---- columns ------------------------------------------------------------------------------
    oc = o["cols"]
    if not isinstance(oc, dict) or set(oc) != set(colnames):
        E(f"cols keys must equal the spec columns exactly; missing {sorted(set(colnames) - set(oc or {}))} extra {sorted(set(oc or {}) - set(colnames))}")
        oc = {k: v for k, v in (oc or {}).items() if k in cols}
    for name, v in oc.items():
        row = cols[name]
        if not isinstance(v, dict) or not {"def", "ex"} <= set(v) or set(v) - {"def", "ex", "syn"}:
            E(f"col '{name}' needs {{def, ex}} (optional syn)")
            continue
        d = v["def"]
        if not isinstance(d, str) or not (30 <= len(d) <= 220) or re.search(r'["\\\n\r]', d):
            E(f"col '{name}' def must be 30-220 chars without quotes/backslashes/newlines")
        elif d.strip().rstrip(".").lower() == row[5].strip().rstrip(".").lower():
            E(f"col '{name}' def repeats the short description; add substance (units, conventions, source)")
        rule = row[6] if len(row) == 7 else None
        er = ex_error(row[1], v["ex"], rule)
        if er:
            E(f"col '{name}': {er}")
        if "syn" in v and not (isinstance(v["syn"], list) and 1 <= len(v["syn"]) <= 3
                               and all(isinstance(x, str) and 2 <= len(x) <= 32 and '"' not in x and ";" not in x for x in v["syn"])):
            E(f"col '{name}' syn must be 1-3 short terms")
    for name, row in cols.items():
        if row[3] in ("key", "time") or str(row[3]).startswith("measure:"):
            if not (name in oc and isinstance(oc[name], dict) and oc[name].get("syn")):
                W(f"col '{name}' ({row[3]}) has no synonyms - add 1-3 terms agents/analysts use")

    # ---- non-additive measures --------------------------------------------------------------------
    measures = {n for n, c in cols.items() if str(c[3]).startswith("measure:")}
    times = {n for n, c in cols.items() if c[3] == "time"}
    seen = set()
    if not isinstance(o["nonadd"], list):
        E("nonadd must be a list")
    else:
        for na in o["nonadd"]:
            if not (isinstance(na, dict) and set(na) == {"measure", "dim", "window"}):
                E("nonadd items must be {measure, dim, window}")
                continue
            if na["measure"] not in measures:
                E(f"nonadd measure '{na['measure']}' is not a measure column")
            if na["dim"] not in times:
                E(f"nonadd dim '{na['dim']}' must be a time-role column: {sorted(times)}")
            if na["window"] not in ("max", "min"):
                E("nonadd window must be max or min")
            if na["measure"] in seen:
                E(f"duplicate nonadd for {na['measure']}")
            seen.add(na["measure"])
            if na["measure"] in measures and spec_agg(cols[na["measure"]]) == "sum" and na["dim"] == spec["time"] and False:
                pass

    # ---- aggregation semantics (deterministic domain rules) ---------------------------------------
    for m in sorted(measures):
        agg = spec_agg(cols[m])
        if agg != "sum":
            continue
        if RATIO_ERR.search(m):
            E(f"measure '{m}' is a ratio/rate/score but is summed; sums of ratios are meaningless - store numerator and denominator as measures and define a ratio metric, or use avg/min/max")
        elif RATIO_WARN.search(m):
            W(f"measure '{m}' looks like a weight/spread/coverage figure but is summed; confirm it is additive")
        if STOCK_ERR.search(m) and m not in seen:
            E(f"measure '{m}' is a stock/snapshot quantity (balance, exposure, VaR, Greek, NAV...) summed with no nonadd entry; declare it non-additive over the time column {sorted(times)}")
    for na in o["nonadd"] if isinstance(o["nonadd"], list) else []:
        if isinstance(na, dict) and na.get("dim") in times and na.get("dim") != spec["time"]:
            W(f"nonadd for '{na.get('measure')}' uses time column '{na.get('dim')}' but the product's main time column is '{spec['time']}'")

    # ---- upstream ---------------------------------------------------------------------------------
    up = o["upstream"]
    if not isinstance(up, list) or len(up) > 4:
        E("upstream must be a list of <=4 items")
    else:
        if layer == "bronze" and up:
            E("bronze products must have upstream = [] (their sources are external systems)")
        ids = set()
        for u in up:
            if not (isinstance(u, dict) and set(u) == {"id", "why"}):
                E("upstream items must be {id, why}")
                continue
            uid = u["id"]
            if uid not in idx:
                E(f"upstream {uid} not in the product index")
                continue
            if uid == pid:
                E("upstream must not be self")
            if uid in ids:
                E(f"duplicate upstream {uid}")
            ids.add(uid)
            if RANK[idx[uid]["layer"]] > RANK[layer]:
                E(f"upstream {uid} is layer {idx[uid]['layer']}, higher than this product's {layer}")
            if not (isinstance(u["why"], str) and 20 <= len(u["why"]) <= 160) or '"' in u["why"]:
                E(f"upstream {uid} why must be 20-160 chars without double quotes")
        for d in t["up_dp"]:
            if d not in ids and layer != "bronze":
                W(f"taxonomy names upstream {d} but it is not in your upstream list")

    # ---- refs ---------------------------------------------------------------------------------------
    fks = [n for n, c in cols.items() if c[3] == "fk"]
    refs = o["refs"]
    if not isinstance(refs, dict):
        E("refs must be an object")
        refs = {}
    for k, v in refs.items():
        if k not in fks:
            E(f"refs key '{k}' is not an fk column ({fks})")
        elif v not in idx:
            E(f"refs '{k}' -> {v} not in the product index")
        elif v == pid:
            E(f"refs '{k}' must not point at itself")
        elif k not in idx[v]["pk"]:
            E(f"refs '{k}' -> {v}: that product's pk {idx[v]['pk']} does not contain '{k}'")
    for k in fks:
        if k not in refs:
            W(f"fk column '{k}' has no refs entry")

    # ---- dq_extra / questions -------------------------------------------------------------------------
    dq = o["dq_extra"]
    if not isinstance(dq, list) or len(dq) > 2:
        E("dq_extra must be a list of <=2 items")
    else:
        for r in dq:
            if not (isinstance(r, dict) and set(r) == {"type", "selector", "severity", "description"}):
                E("dq_extra items must be {type, selector, severity, description}")
                continue
            if r["type"] not in ("accuracy", "anomaly_detection", "drift_detection", "completeness"):
                E("dq_extra type must be accuracy|anomaly_detection|drift_detection|completeness")
            if r["severity"] not in ("info", "warn", "error", "critical"):
                E("dq_extra severity invalid")
            if not (isinstance(r["selector"], str) and 1 <= len(r["selector"]) <= 120):
                E("dq_extra selector must be 1-120 chars")
            if not (isinstance(r["description"], str) and 20 <= len(r["description"]) <= 200) or '"' in r["description"]:
                E("dq_extra description must be 20-200 chars, no double quotes")
    oq = o["open_questions"]
    if not (isinstance(oq, list) and len(oq) <= 2 and all(isinstance(q, str) and 10 <= len(q) <= 160 and '"' not in q for q in oq)):
        E("open_questions must be <=2 strings of 10-160 chars")

    # ---- semantic richness (advisory) -----------------------------------------------------------------
    if measures and not spec.get("metrics"):
        W("product has measures but no semantic metrics; add 1-4 KPI metrics where meaningful")
    stock = [m for m in measures if re.search(r"(balance|position|exposure|outstanding|(^|_)nav(_|$)|inventory|(^|_)holding(s)?(_|$)|stock|limit|utili[sz]ation|encumbrance|collateral_value)", m)]
    for m in stock:
        if m not in seen:
            W(f"measure '{m}' looks like a stock/snapshot quantity - consider a nonadd entry (semi-additive over time)")


def spec_agg(row):
    return str(row[3]).split(":", 1)[1] if str(row[3]).startswith("measure:") else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--only", default="", help="comma-separated product ids: check just these (per-product output files)")
    a = ap.parse_args()
    tax = L.by_id(L.load_taxonomy())
    idx = load_index()
    errs, warns = [], []
    try:
        out = json.load(open(a.out))
    except Exception as ex:  # noqa: BLE001
        print(f"ERROR {a.out}: not valid JSON ({ex})")
        return 1
    inp = json.load(open(a.inp))
    old = {r["spec"]["id"]: r["spec"] for r in inp}
    want = [r["spec"]["id"] for r in inp]
    if a.only:
        keep = set(a.only.split(","))
        want = [i for i in want if i in keep]
        if isinstance(out, list):
            out = [o for o in out if isinstance(o, dict) and o.get("id") in keep]
    got = [o.get("id") for o in out] if isinstance(out, list) else []
    if got != want:
        errs.append(f"products must match the input in order: expected {want}, got {got}")
    for o in out if isinstance(out, list) else []:
        if o.get("id") in old:
            check_item(o, old[o["id"]], tax, idx, errs, warns)
    for w in warns:
        print("WARN ", w)
    for e in errs:
        print("ERROR", e)
    print(f"checked {len(got)} products: {len(errs)} errors, {len(warns)} warnings")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())

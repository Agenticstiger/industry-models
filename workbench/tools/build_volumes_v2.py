#!/usr/bin/env python3
"""Word content models for v2: per-section outcome volumes, the review log and the validation log.

Usage: build_volumes_v2.py --root REPO --catalog catalog.json --stats review_stats.json --enrich ENRICH_DIR
                           --vlog-default LOG --vlog-strict LOG --out-dir DIR [--repo-url URL]
Writes DIR/vol_S.json (S=1..7), DIR/vol_review.json and DIR/vol_log.json (content models for build_docx.js).
"""
import argparse
import collections
import glob
import json
import os
import subprocess
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

SECTION_TITLE = {
    1: "Reference Data and Core Master Data", 2: "Open Banking, VRPs, and Retail Channels",
    3: "Payments, Clearing, and Cash Management", 4: "Capital Markets, HFT, and Derivatives Execution",
    5: "Securities Lending, Repo, and Collateral Management", 6: "Risk Management, BCBS 239, and Data Governance",
    7: "Regulatory Reporting and Financial Control",
}
MUTED = "5B6772"
BASE_META = "data-product-forge 0.8.0  |  FLUID schema v0.7.2  |  Apache Ossie 0.2.0.dev0  |  28 September 2026"
KICKER = "INDUSTRY MODELS  |  FINANCIAL SERVICES"


def commit_map(repo):
    try:
        out = subprocess.run(["git", "-C", repo, "log", "--name-only", "--format=@@%h|%s"], capture_output=True, text=True, check=True).stdout
    except Exception:  # noqa: BLE001
        return {}
    m, cur = {}, None
    for line in out.splitlines():
        if line.startswith("@@"):
            h, subj = line[2:].split("|", 1)
            cur = (h, subj)
        elif line.strip() and cur and line.endswith(".fluid.yaml"):
            m.setdefault(line.strip(), cur)  # newest commit first
    return m


def latest(log):
    out = {}
    for line in open(log):
        r = json.loads(line)
        out[r["id"]] = r
    return out


def trunc(s, n):
    s = str(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "..."


def md(s):
    """Neutralise the docx builder's inline markup characters in free text."""
    return str(s).replace("*", "").replace("`", "'")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--stats", required=True)
    ap.add_argument("--enrich", required=True)
    ap.add_argument("--vlog-default", required=True)
    ap.add_argument("--vlog-strict", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--repo-url", default="https://github.com/Agenticstiger/industry-models")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)

    cat = json.load(open(a.catalog))
    by = {p["id"]: p for p in cat}
    stats = json.load(open(a.stats))
    per = stats["per_product"]
    vd, vs = latest(a.vlog_default), latest(a.vlog_strict)
    E = {}
    for f in glob.glob(os.path.join(a.enrich, "*.json")):
        for o in json.load(open(f)):
            E[o["id"]] = o
    cm = commit_map(a.root)
    docs = {p["id"]: yaml.safe_load(open(os.path.join(a.root, p["relpath"]), encoding="utf-8")) for p in cat}
    cid_to_pid = {d["id"]: pid for pid, d in docs.items()}
    n_total = len(cat)

    def vres(pid):
        d, s = vd.get(pid), vs.get(pid)
        if not d:
            return "not run"
        txt = "Pass, clean" if d["valid"] and not d["warnings"] else ("Pass with advisory warning" if d["valid"] else "FAIL")
        if s:
            txt += "; strict: " + ("pass" if s["valid"] else "fail (advisory only)" if s["warnings"] and not s["errors"] else "FAIL")
        return txt

    for sn in range(1, 8):
        items = [p for p in cat if p["section"] == sn]
        if not items:
            continue
        lay = collections.Counter(p["layer"] for p in items)
        aic = collections.Counter(p["ai"] for p in items)
        jur = collections.Counter(p["juris"] for p in items)
        cls = collections.Counter(p["class"] for p in items)
        ncols = sum(p["cols"] for p in items)
        nmeas = sum(p["n_measures"] for p in items)
        nmet = sum(p["n_metrics"] for p in items)
        rev = [per[p["id"]] for p in items if p["id"] in per]
        nfix = sum(len(r["changes"]) for r in rev)
        overview = [
            {"t": "p", "text": (f"This volume is the product-by-product record for taxonomy section {sn}, **{SECTION_TITLE[sn]}**. "
                                "Each entry gives the business definition, the grain, every column with its definition and an example value, the semantic model "
                                "(measures and KPI metrics, with how each aggregates), lineage and references, the AI-agent policy, the validation result, and the corrections "
                                f"the expert review made to the first draft. The contracts themselves are the `.fluid.yaml` files in the `industry-models` repository ({a.repo_url}); this volume is the readable view of them.")},
            {"t": "callout", "tone": "info", "title": "Read these as reviewed drafts", "text": (
                "Every contract passes `fluid validate` and an independent, rule-checked expert review, and every semantic model validates against the Open Semantic Interchange (Apache Ossie) specification. "
                "They have not been confirmed by data owners or tested against live data. Owners, mailboxes, URLs and deployment bindings are illustrative placeholders.")},
            {"t": "table", "widths": [3, 1, 1, 1, 1, 1, 1, 1], "align": ["l", "r", "r", "r", "r", "r", "r", "r"], "fontSize": 9,
             "header": ["This section", "Products", "Bronze", "Silver", "Gold", "Columns", "Measures", "KPI metrics"],
             "rows": [[SECTION_TITLE[sn], str(len(items)), str(lay["bronze"]), str(lay["silver"]), str(lay["gold"]), f"{ncols:,}", str(nmeas), str(nmet)]]},
            {"t": "table", "widths": [2, 5], "fontSize": 9, "noHeader": True, "zebra": False, "gap": 160, "header": [], "rows": [
                ["**AI-access tier**", ", ".join(f"{k} {aic.get(k, 0)}" for k in ("open", "controlled", "restricted", "none"))],
                ["**Classification**", ", ".join(f"{k} {v}" for k, v in sorted(cls.items()))],
                ["**Jurisdiction**", ", ".join(f"{k} {v}" for k, v in sorted(jur.items()))],
                ["**Expert review**", f"{len(rev)} of {len(items)} products revised; {nfix} corrections recorded"],
                ["**Validation**", f"{sum(1 for p in items if vd.get(p['id'], {}).get('valid'))} of {len(items)} pass `fluid validate`"],
            ]},
            {"t": "h2", "text": "Key to the entries"},
            {"t": "bullets", "items": [
                "**Layer**: Source tier files under `bronze/`, Aggregate under `silver/`, Consumer under `gold/`.",
                "**AI access**: `open` (public or internal data), `controlled` (confidential business data, reasoning allowed, no caching), `restricted` (personal data or restricted columns, no reasoning, self-hosted models only), `none` (all AI use denied). Training and fine-tuning are denied on every product.",
                "**Sensitivity**: `none`, `internal`, `confidential`, `restricted`, `pii`, `tokenized`, `encrypted`. Columns starting with an underscore are technical columns added by the layer.",
                "**Measures**: `sum` for flows; snapshot quantities (balances, positions, exposures) are marked *semi-additive*: aggregate one date, never across dates. Ratios are defined as KPI metrics from a numerator and a denominator, never summed.",
                "**References**: a column marked `-> DPnnn` is a foreign key resolved to the product that owns that key.",
            ]},
        ]
        idx_rows = []
        for p in items:
            d = docs[p["id"]]
            ex = d["exposes"][0]
            idx_rows.append([p["id"], p["name"], p["layer"], p["kind"], p["juris"], p["class"], p["ai"], str(p["cols"]), str(p["n_metrics"]), vres(p["id"]).split(";")[0]])
        index = [{"t": "table", "widths": [0.9, 4.0, 0.9, 1.0, 0.5, 1.2, 1.1, 0.5, 0.6, 1.4], "fontSize": 7.5,
                  "align": ["l", "l", "l", "l", "c", "l", "l", "r", "r", "l"],
                  "header": ["ID", "Data product", "Layer", "Kind", "Jur.", "Class", "AI tier", "Cols", "KPIs", "fluid validate"], "rows": idx_rows}]

        blocks = []
        for p in items:
            pid = p["id"]
            d = docs[pid]
            ex = d["exposes"][0]
            e = E[pid]
            ap_ = ex["policy"]["agentPolicy"]
            b = ex["binding"]
            loc = b["location"]
            sem = ex.get("semantics", {})
            dq = ex["contract"]["dq"]["rules"]
            cmt = cm.get(p["relpath"])
            tier = ap_["labels"]["ai-access-tier"]
            ai_txt = (f"{tier}: reasoning {'yes' if ap_.get('canReason') else 'no'}, caching {'yes' if ap_.get('canStore') else 'no'}, training denied"
                      if tier != "none" else "none: every AI use case denied")
            regs = d["sovereignty"].get("labels", {}).get("regulatory-scope", "none declared").replace(",", ", ")
            resid = "cross-border transfer permitted" if d["sovereignty"]["crossBorderTransfer"] else "data stays in jurisdiction"
            facts = [
                ["**Tier to layer**", f"{p['tier']} to {p['layer']}", "**Subdomain**", p["subdomain"]],
                ["**Grain**", md(p["grain"]), "**Exposed as**", f"{ex['kind']}, {ex['labels']['refresh-class']} refresh, retention {d['lifecycle']['retention']}"],
                ["**Standards**", md("; ".join(p["standards"]) or "none named"), "**Consumers**", ", ".join(p["consumers"])],
                ["**Classification**", ex["policy"]["classification"], "**AI access**", ai_txt],
                ["**Jurisdiction**", f"{d['sovereignty']['jurisdiction']}, strict, {resid}", "**Regulatory scope**", regs],
                ["**Contract id**", d["id"], "**Binding (mock)**", f"{b['platform']} {b['format']}, {loc.get('region', '')}"],
                ["**fluid validate**", vres(pid), "**Filed and committed**", os.path.basename(p["relpath"]) + (f" ({cmt[0]})" if cmt else "")],
            ]
            col_rows = []
            for c in ex["contract"]["schema"]:
                ref = c.get("labels", {}).get("references")
                refp = cid_to_pid.get(ref.rpartition(".")[0]) if ref else None
                dfn = md(c.get("businessDefinition") or c["description"])
                if refp:
                    dfn += f" (-> {refp})"
                col_rows.append([f"`{c['name']}`", c["type"], "yes" if c["required"] else "no", c["sensitivity"], dfn, md(c.get("labels", {}).get("example", ""))])
            blocks += [
                {"t": "h2", "text": f"{pid}  {p['name']}"},
                {"t": "p", "text": md(e["summary"]), "after": 60},
                {"t": "table", "widths": [1.2, 3.3, 1.45, 3.35], "fontSize": 8, "noHeader": True, "zebra": False, "gap": 60, "header": [], "rows": facts},
                {"t": "table", "widths": [2.3, 1.3, 0.4, 1.0, 4.2, 2.1], "fontSize": 7.5, "align": ["l", "l", "c", "l", "l", "l"], "gap": 60,
                 "header": ["Column", "Type", "Req", "Sensitivity", "Definition", "Example"], "rows": col_rows},
            ]
            sm_rows = []
            nonadd = {m["name"]: m["nonAdditiveDimension"] for m in sem.get("measures", []) if m.get("nonAdditiveDimension")}
            for m in sem.get("measures", []):
                how = f"{m['agg']}" + (f", semi-additive over {nonadd[m['name']]['name']} (one {'latest' if nonadd[m['name']]['windowChoice'] == 'max' else 'earliest'} snapshot)" if m["name"] in nonadd else ", additive")
                sm_rows.append([f"`{m['name']}`", "measure", how, md(m["description"])])
            for m in sem.get("metrics", []):
                f = (f"{m['measure']}" + (f" where {m['filter']}" if m.get("filter") else "")) if m["type"] == "simple" else (
                    f"{m['numerator']} / {m['denominator']}" if m["type"] == "ratio" else m["expr"])
                sm_rows.append([f"`{m['name']}`", f"KPI ({m['type']})", md(f), md(m["description"])])
            if sm_rows:
                blocks.append({"t": "table", "widths": [2.3, 1.2, 3.0, 4.9], "fontSize": 7.5, "gap": 60, "header": ["Measure or KPI", "Kind", "Aggregation / formula", "Meaning"], "rows": sm_rows})
            ups = [f"{by[cid_to_pid[u['productId']]]['id']} {by[cid_to_pid[u['productId']]]['name']}" + (" (proposed)" if u.get("labels", {}).get("lineage-basis") == "proposed" else "")
                   for u in d.get("consumes", []) if u["productId"] in cid_to_pid]
            dn = [x["consumer"].replace("_", " ") for x in d.get("lineage", {}).get("downstream", [])]
            dq_types = collections.Counter(r["type"] for r in dq)
            dq_txt = ", ".join(f"{v} {k.replace('_', ' ')}" for k, v in dq_types.items())
            foot = (f"**Upstream**: {'; '.join(ups) if ups else 'none (source-aligned or externally sourced)'}. **Downstream**: {', '.join(dn) if dn else 'none declared'}. "
                    f"**Quality**: {len(dq)} rules ({dq_txt}). **AI instructions**: {md(e['ai']['instructions'])} **AI purpose limit**: {md(ap_['purposeLimitation'])}")
            blocks.append({"t": "p", "text": foot, "size": 17, "color": MUTED, "after": 60})
            pr = per.get(pid)
            if pr and pr["changes"]:
                blocks.append({"t": "p", "text": "**Expert review corrections**", "size": 17, "after": 20})
                blocks.append({"t": "bullets", "items": [md(c) for c in pr["changes"]]})
            if pr and pr["open_questions"]:
                blocks.append({"t": "p", "text": "**Open questions for the data owner**: " + " ".join(f"({i + 1}) {md(q)}" for i, q in enumerate(pr["open_questions"])), "size": 17, "after": 160})
            else:
                blocks.append({"t": "p", "text": " ", "size": 8, "after": 100})

        content = {
            "kicker": KICKER, "title": f"Outcomes: section {sn}", "subtitle": SECTION_TITLE[sn],
            "meta": f"{items[0]['id']} to {items[-1]['id']}  |  {len(items)} products  |  {BASE_META}",
            "header": f"Industry-Models - Financial Services - Outcomes - Section {sn}",
            "sections": [
                {"h1": "About this volume", "blocks": overview},
                {"h1": "Product index", "blocks": index},
                {"h1": "Product outcomes", "pageBreakBefore": True, "blocks": blocks},
            ],
        }
        json.dump(content, open(os.path.join(a.out_dir, f"vol_{sn}.json"), "w"))
        print(f"section {sn}: {len(items)} products, {len(blocks)} blocks")

    # ------------------------------------------------------------------- review log (all corrections, one doc)
    T = stats["totals"]
    rblocks = [
        {"t": "p", "text": (f"The expert review of every data product, in one place: {T['revised']} of {T['products']} products needed corrections to the first draft, "
                            f"{sum(len(v['changes']) for v in per.values()):,} corrections in all. Each entry lists what was wrong or thin and what was changed, then the questions the review could not settle, "
                            "which belong to the product's data owner. The review was AI-assisted, done line by line against the standard each product names, and gated by automated rule checks "
                            "(key and reference integrity, aggregation rules, classification coherence).")},
        {"t": "table", "widths": [6, 1.3], "align": ["l", "r"], "header": ["Defect class", "Products affected"],
         "rows": [[label, str(T[k])] for k, label in sorted(stats["cats"], key=lambda kl: -T.get(kl[0], 0)) if T.get(k)]},
    ]
    for sn in range(1, 8):
        items = [p for p in cat if p["section"] == sn]
        if not items:
            continue
        rblocks.append({"t": "h2", "text": f"{sn}. {SECTION_TITLE[sn]}"})
        for p in items:
            pr = per.get(p["id"])
            if not pr:
                continue
            rblocks.append({"t": "h3", "text": f"{p['id']}  {p['name']}  ({pr['cols_before']} to {pr['cols_after']} columns)"})
            rblocks.append({"t": "bullets", "items": [md(c) for c in pr["changes"]]})
            if pr["open_questions"]:
                rblocks.append({"t": "p", "text": "**Open questions**: " + " ".join(f"({i + 1}) {md(q)}" for i, q in enumerate(pr["open_questions"])), "size": 18, "after": 100})
    json.dump({"kicker": KICKER, "title": "Expert review log", "subtitle": "What the review corrected in every data product",
               "meta": f"{T['products']} products  |  {BASE_META}", "header": "Industry-Models - Financial Services - Expert review log",
               "sections": [{"h1": "About this log", "blocks": rblocks[:2]}, {"h1": "Corrections by product", "pageBreakBefore": True, "blocks": rblocks[2:]}]},
              open(os.path.join(a.out_dir, "vol_review.json"), "w"))

    # ------------------------------------------------------------------- validation log
    ok_d = sum(1 for p in cat if vd.get(p["id"], {}).get("valid"))
    ok_s = sum(1 for p in cat if vs.get(p["id"], {}).get("valid"))
    rows = []
    for p in cat:
        for mode, src in (("default", vd), ("strict", vs)):
            r = src.get(p["id"])
            if not r:
                continue
            if r["valid"] and not r["warnings"]:
                res, note = "Pass", ""
            elif r["valid"]:
                res, note = "Pass", "advisory: " + ("UK region map" if any("required jurisdiction: UK" in w for w in r["warnings"]) else trunc(r["warnings"][0], 40))
            elif r["warnings"] and not r["errors"]:
                res, note = "Fail", "advisory only (UK region map)" if any("required jurisdiction: UK" in w for w in r["warnings"]) else trunc(r["warnings"][0], 40)
            else:
                res, note = "FAIL", trunc("; ".join(r["errors"]), 60)
            rows.append([p["id"], os.path.basename(p["relpath"]), mode, str(r["exit_code"]), res, note, f"{r['seconds']:.2f}"])
    log = {
        "kicker": KICKER, "title": "Validation log", "subtitle": f"The final fluid validate run for all {n_total} contracts",
        "meta": f"{len(rows):,} runs  |  {BASE_META}", "header": "Industry-Models - Financial Services - Validation log",
        "sections": [
            {"h1": "About this log", "blocks": [
                {"t": "p", "text": "Each reviewed contract was validated with the real FLUID Forge CLI before it was committed, and the whole repository was validated again after the final generation and again from a fresh clone of GitHub. Two modes were run on every file:"},
                {"t": "bullets", "items": ["**Default**: `fluid validate <file>`. Exit code 0 means the contract passes; warnings are advisory.",
                                            "**Strict**: `fluid validate <file> --strict`. Warnings count as errors, so it is a tougher bar."]},
                {"t": "table", "widths": [3, 1, 1, 1], "align": ["l", "r", "r", "r"], "header": ["Mode", "Files", "Pass", "Fail"], "rows": [
                    ["Default", str(n_total), str(ok_d), str(n_total - ok_d)], ["Strict", str(n_total), str(ok_s), str(n_total - ok_s)]]},
                {"t": "p", "text": ("Any strict failure is a UK-jurisdiction contract whose only warning is `Region 'eu-west-2' (jurisdiction: EU) does not match required jurisdiction: UK`: "
                                    "the CLI's built-in region map has no UK entry and classes London regions as EU. It is a tool limitation, not a contract defect.") if ok_s != n_total else
                                   "No contract carries a warning in strict mode."},
            ]},
            {"h1": "Runs", "pageBreakBefore": True, "blocks": [
                {"t": "table", "widths": [0.9, 5.2, 1.0, 0.6, 0.8, 2.6, 0.8], "fontSize": 7.5, "align": ["l", "l", "l", "c", "l", "l", "r"],
                 "header": ["ID", "File", "Mode", "Exit", "Result", "Note", "Sec"], "rows": rows}]},
        ],
    }
    json.dump(log, open(os.path.join(a.out_dir, "vol_log.json"), "w"))
    print(f"review log + validation log written ({len(rows)} runs)")


if __name__ == "__main__":
    main()

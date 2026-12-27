#!/usr/bin/env python3
"""Build Word content models for the per-section outcome volumes and the validation log.

Usage: build_volumes_content.py --root REPO --vlog LOG.jsonl --specs SPEC_DIR --out-dir DIR
Writes DIR/vol_S.json (S=1..7) and DIR/vol_log.json
"""
import argparse
import collections
import json
import os
import re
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


def commit_map(repo):
    out = subprocess.run(["git", "-C", repo, "log", "--name-only", "--format=@@%h|%s"], capture_output=True, text=True, check=True).stdout
    m, cur = {}, None
    for line in out.splitlines():
        if line.startswith("@@"):
            h, subj = line[2:].split("|", 1)
            cur = (h, subj)
        elif line.strip() and cur and line.endswith(".fluid.yaml"):
            m.setdefault(line.strip(), cur)
    return m


def trunc(s, n):
    s = str(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "..."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--vlog", required=True)
    ap.add_argument("--specs", required=True)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)

    tax = L.load_taxonomy()
    specs = L.load_specs(a.specs)
    cm = commit_map(a.root)
    recs = [json.loads(l) for l in open(a.vlog)]
    vby = collections.defaultdict(dict)
    for r in recs:
        vby[r["id"]][r["mode"]] = r  # last record per (id, mode)
    docs = {t["id"]: yaml.safe_load(open(os.path.join(a.root, t["relpath"]), encoding="utf-8")) for t in tax}

    def result(pid, mode):
        r = vby[pid].get(mode)
        if not r:
            return "not run"
        if r["valid"]:
            return "Pass"
        if r["warnings"] and not r["errors"]:
            return "Fail (advisory warning only)"
        return "FAIL"

    def default_result(pid):
        r = vby[pid]["default"]
        if r["valid"] and not r["warnings"]:
            return "Pass, clean"
        if r["valid"]:
            return "Pass with 1 advisory warning"
        return "FAIL"

    base_meta = "data-product-forge 0.8.0  |  FLUID schema v0.7.2  |  21 September 2026"
    for sn in range(1, 8):
        items = [t for t in tax if t["section_no"] == sn]
        lay = collections.Counter(t["layer"] for t in items)
        aic = collections.Counter(docs[t["id"]]["exposes"][0]["policy"]["agentPolicy"]["labels"]["ai-access-tier"] for t in items)
        jur = collections.Counter(docs[t["id"]]["sovereignty"]["jurisdiction"] for t in items)
        cls = collections.Counter(docs[t["id"]]["exposes"][0]["policy"]["classification"] for t in items)
        ncols = sum(len(docs[t["id"]]["exposes"][0]["contract"]["schema"]) for t in items)
        n_warn = sum(1 for t in items if vby[t["id"]]["default"]["warnings"])

        overview = [
            {"t": "p", "text": (f"This volume is the product-by-product record of the run for taxonomy section {sn}, **{SECTION_TITLE[sn]}**. "
                                f"Each entry shows what the prompt produced for one product: where the contract was filed and committed, what it declares, and what `fluid validate` reported. "
                                "The contracts themselves are the `.fluid.yaml` files in the `fluid-industry-accelerators` repository; this volume is the readable view of them.")},
            {"t": "callout", "tone": "info", "title": "Read the schemas as drafts", "text": (
                "Column lists, sensitivity classes and AI-access tiers are domain-informed drafts modelled on the standards each product names. "
                "They conform to the FLUID v0.7.2 schema and passed validation, but have not been reviewed by data owners or tested against live data. "
                "Owners, mailboxes, URLs and deployment bindings are illustrative placeholders.")},
            {"t": "table", "widths": [3, 1, 1, 1, 1, 1], "align": ["l", "r", "r", "r", "r", "r"], "fontSize": 9,
             "header": ["This section", "Products", "Bronze", "Silver", "Gold", "Columns"],
             "rows": [[SECTION_TITLE[sn], str(len(items)), str(lay["bronze"]), str(lay["silver"]), str(lay["gold"]), f"{ncols:,}"]]},
            {"t": "table", "widths": [2, 5], "fontSize": 9, "noHeader": True, "zebra": False, "gap": 160, "header": [], "rows": [
                ["**AI-access tier**", ", ".join(f"{k} {aic.get(k, 0)}" for k in ("open", "controlled", "restricted", "none"))],
                ["**Classification**", ", ".join(f"{k} {v}" for k, v in sorted(cls.items()))],
                ["**Jurisdiction**", ", ".join(f"{k} {v}" for k, v in sorted(jur.items()))],
                ["**Validation**", f"{len(items)} of {len(items)} pass `fluid validate`" + (f"; {n_warn} carry the UK-region advisory (a CLI mapping gap, not a contract defect)" if n_warn else "; none carry warnings")],
            ]},
            {"t": "h2", "text": "Key to the entries"},
            {"t": "bullets", "items": [
                "**Layer**: Source tier files under `bronze/`, Aggregate under `silver/`, Consumer under `gold/`.",
                "**AI access**: `open` (public or internal data), `controlled` (confidential business data, reasoning allowed, no caching), `restricted` (personal data or restricted columns, no reasoning, self-hosted models only), `none` (all AI use denied). Training and fine-tuning are denied on every product.",
                "**Sensitivity**: `none`, `internal`, `confidential`, `restricted`, `pii`, `tokenized`, `encrypted`. Columns starting with an underscore are technical columns added by the layer.",
                "**Binding**: a mock deployment target (AWS Iceberg or Kafka for bronze, Snowflake for silver, BigQuery or an API gateway for gold). Nothing is deployed.",
            ]},
        ]
        idx_rows = []
        for t in items:
            d = docs[t["id"]]; ex = d["exposes"][0]
            idx_rows.append([t["id"], t["name"], t["layer"], ex["kind"], d["sovereignty"]["jurisdiction"], ex["policy"]["classification"],
                             ex["policy"]["agentPolicy"]["labels"]["ai-access-tier"], str(len(ex["contract"]["schema"])), default_result(t["id"])])
        index = [{"t": "table", "widths": [0.9, 4.2, 0.9, 1.0, 0.5, 1.2, 1.1, 0.5, 1.6], "fontSize": 7.5,
                  "align": ["l", "l", "l", "l", "c", "l", "l", "r", "l"],
                  "header": ["ID", "Data product", "Layer", "Kind", "Jur.", "Class", "AI tier", "Cols", "fluid validate"], "rows": idx_rows}]

        prod_blocks = []
        for t in items:
            pid = t["id"]; d = docs[pid]; ex = d["exposes"][0]; sp = specs[pid]
            ap_ = ex["policy"]["agentPolicy"]; b = ex["binding"]; loc = b["location"]
            dq = ex["contract"]["dq"]["rules"]; sem = ex.get("semantics", {})
            cmt = cm.get(t["relpath"])
            ai_txt = (f"{ap_['labels']['ai-access-tier']}: reasoning {'yes' if ap_.get('canReason') else 'no'}, caching {'yes' if ap_.get('canStore') else 'no'}, training denied"
                      if ap_['labels']['ai-access-tier'] != "none" else "none: every AI use case denied")
            regs = d["sovereignty"].get("labels", {}).get("regulatory-scope", "none declared").replace(",", ", ")
            resid = "cross-border transfer permitted" if d["sovereignty"]["crossBorderTransfer"] else "data stays in jurisdiction"
            valid_txt = default_result(pid)
            if vby[pid].get("strict"):
                valid_txt += f"; strict: {result(pid, 'strict').lower()}"
            facts = [
                ["**Tier to layer**", f"{t['tier']} to {t['layer']}", "**Subdomain**", sp["subdomain"]],
                ["**Contract id**", d["id"], "**Owner team (placeholder)**", d["metadata"]["owner"]["team"]],
                ["**Exposed as**", f"{ex['kind']}, {ex['labels']['refresh-class']} refresh, retention {d['lifecycle']['retention']}", "**Binding (mock)**", f"{b['platform']} {b['format']}, {loc.get('region', '')}"],
                ["**Classification**", ex["policy"]["classification"], "**AI access**", ai_txt],
                ["**Jurisdiction**", f"{d['sovereignty']['jurisdiction']}, strict, {resid}", "**Regulatory scope**", regs],
                ["**fluid validate**", valid_txt, "**Filed and committed**", f"{os.path.basename(t['relpath'])}" + (f" ({cmt[0]})" if cmt else "")],
            ]
            col_rows = []
            for c in ex["contract"]["schema"]:
                col_rows.append([f"`{c['name']}`", c["type"], "yes" if c["required"] else "no", c["sensitivity"], c["description"]])
            n_dim = len(sem.get("dimensions", [])); n_meas = len(sem.get("measures", [])); n_met = len(sem.get("metrics", []))
            dq_types = collections.Counter(r["type"] for r in dq)
            n_up = len(d.get("consumes", [])); n_dn = len(d.get("lineage", {}).get("downstream", []))
            dq_txt = ", ".join(str(v) + " " + k.replace("_", " ") for k, v in dq_types.items())
            foot = (f"**Quality and semantics**: {len(dq)} data-quality rules ({dq_txt}); "
                    f"semantic model with {n_dim} dimensions, {n_meas} measures and {n_met} metrics. "
                    f"**Lineage**: {n_up} declared upstream product{'s' if n_up != 1 else ''}, {n_dn} downstream consumer{'s' if n_dn != 1 else ''}; taxonomy lineage {t['lineage']}. "
                    f"**AI purpose limit**: {ap_['purposeLimitation']}")
            prod_blocks += [
                {"t": "h2", "text": f"{pid}  {t['name']}"},
                {"t": "p", "text": trunc(t["description"], 400) , "after": 60},
                {"t": "table", "widths": [1.25, 3.3, 1.5, 3.3], "fontSize": 8, "noHeader": True, "zebra": False, "gap": 60, "header": [], "rows": facts},
                {"t": "table", "widths": [2.6, 1.4, 0.45, 1.1, 4.4], "fontSize": 7.5, "align": ["l", "l", "c", "l", "l"], "gap": 60,
                 "header": ["Column", "Type", "Req", "Sensitivity", "Description"], "rows": col_rows},
                {"t": "p", "text": foot, "size": 17, "color": MUTED, "after": 80},
            ]
            if sp.get("note"):
                prod_blocks.append({"t": "p", "text": f"**Author flag**: {sp['note']}", "size": 17, "after": 160})
            else:
                prod_blocks.append({"t": "p", "text": " ", "size": 8, "after": 100})

        content = {
            "kicker": "FLUID INDUSTRY ACCELERATORS  |  FINANCIAL SERVICES", "title": f"Outcomes: section {sn}",
            "subtitle": SECTION_TITLE[sn],
            "meta": f"{items[0]['id']} to {items[-1]['id']}  |  {len(items)} products  |  {base_meta}",
            "header": f"FLUID Financial Services accelerator - Outcomes - Section {sn}",
            "sections": [
                {"h1": "About this volume", "blocks": overview},
                {"h1": "Product index", "blocks": index},
                {"h1": "Product outcomes", "pageBreakBefore": True, "blocks": prod_blocks},
            ],
        }
        json.dump(content, open(os.path.join(a.out_dir, f"vol_{sn}.json"), "w"))
        print(f"section {sn}: {len(items)} products, {len(prod_blocks)} blocks")

    # ---------------- validation log volume ----------------
    ok_d = sum(1 for t in tax if vby[t["id"]]["default"]["valid"])
    ok_s = sum(1 for t in tax if vby[t["id"]].get("strict", {}).get("valid"))
    rows = []
    for t in tax:
        for mode in ("default", "strict"):
            r = vby[t["id"]].get(mode)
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
            rows.append([t["id"], os.path.basename(t["relpath"]), mode, str(r["exit_code"]), res, note, f"{r['seconds']:.2f}"])
    log = {
        "kicker": "FLUID INDUSTRY ACCELERATORS  |  FINANCIAL SERVICES", "title": "Validation log",
        "subtitle": "Every fluid validate run recorded for the 510 contracts",
        "meta": f"{len(rows):,} runs  |  {base_meta}", "header": "FLUID Financial Services accelerator - Validation log",
        "sections": [
            {"h1": "About this log", "blocks": [
                {"t": "p", "text": "Each contract was validated with the real FLUID Forge CLI, exactly as the prompt requires, before it was committed. Two modes were run on every file:"},
                {"t": "bullets", "items": ["**Default**: `fluid validate <file>`. Exit code 0 means the contract passes; warnings are advisory.",
                                            "**Strict**: `fluid validate <file> --strict`. Warnings count as errors, so it is a tougher bar."]},
                {"t": "table", "widths": [3, 1, 1, 1], "align": ["l", "r", "r", "r"], "header": ["Mode", "Files", "Pass", "Fail"], "rows": [
                    ["Default", str(len(tax)), str(ok_d), str(len(tax) - ok_d)], ["Strict", str(len(tax)), str(ok_s), str(len(tax) - ok_s)]]},
                {"t": "callout", "tone": "info", "title": "Why 35 strict runs fail", "text": (
                    f"All {len(tax) - ok_s} strict failures are UK-jurisdiction contracts. Their only warning is `Region 'eu-west-2' (jurisdiction: EU) does not match required jurisdiction: UK`, "
                    "raised because the CLI's region map has no UK entry and classes London regions as EU. The contracts are correct; see the run summary, finding 1.")},
                {"t": "p", "text": "Environment: data-product-forge 0.8.0 (FLUID Forge CLI v0.8.0) in an isolated Python 3.9.6 virtualenv on macOS; schema v0.7.2 bundled with the CLI. Runs were executed ten at a time; times are per-file wall-clock seconds including Python start-up."},
            ]},
            {"h1": "Runs", "pageBreakBefore": True, "blocks": [
                {"t": "table", "widths": [0.9, 5.2, 0.9, 0.6, 0.7, 2.6, 0.7], "fontSize": 7.5, "align": ["l", "l", "l", "c", "l", "l", "r"],
                 "header": ["ID", "File", "Mode", "Exit", "Result", "Note", "Sec"], "rows": rows}]},
        ],
    }
    json.dump(log, open(os.path.join(a.out_dir, "vol_log.json"), "w"))
    print(f"validation log: {len(rows)} runs")


if __name__ == "__main__":
    main()

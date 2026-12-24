#!/usr/bin/env python3
"""Build the taxonomy-review deliverables (Word content model + HTML Artifact page) from research/proposal.json and hand-written findings.

Usage: build_taxreview.py [--proposal research/proposal.json] [--narrative research/narrative.json] [--out-dir research/out]
narrative.json (written by hand after the lenses finish) holds: headline, strengths[], gaps[], domain_scorecard[], structural[], domain_map[], calendar[], method[].
"""
import argparse
import collections
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

PRI_LABEL = {"P1": "P1 - must have", "P2": "P2 - clearly valuable", "P3": "P3 - nice to have"}
KICKER = "INDUSTRY MODELS  |  FINANCIAL SERVICES"


def dom_label(d):
    d = str(d)
    return d[5:].strip() if d.startswith("NEW:") else {"1": "1 Reference data", "2": "2 Open banking and retail", "3": "3 Payments and cash", "4": "4 Markets and derivatives",
                                                       "5": "5 Securities finance and collateral", "6": "6 Risk and governance", "7": "7 Regulatory reporting and finance"}.get(d, d)


def md(s):
    return str(s).replace("*", "").replace("`", "'")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proposal", default=os.path.join(L.SCRATCH, "research", "proposal.json"))
    ap.add_argument("--narrative", default=os.path.join(L.SCRATCH, "research", "narrative.json"))
    ap.add_argument("--out-dir", default=os.path.join(L.SCRATCH, "research", "out"))
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    P = json.load(open(a.proposal))
    N = json.load(open(a.narrative)) if os.path.exists(a.narrative) else {}
    adds, tweaks, cov = P["additions"], P["tweaks"], P["coverage"]
    pri = collections.Counter(x["priority"] for x in adds)
    cs = collections.Counter(c["status"] for c in cov)
    tw = collections.Counter(t["action"] for t in tweaks)
    taxo = L.by_id(L.load_taxonomy())
    n_gaps = cs["missing"] + cs["partial"]

    # ------------------------------------------------------------------------------- Word content model
    sec = []
    blocks = [
        {"t": "kpis", "items": [
            {"value": "510", "label": "Products reviewed", "note": f"against {len(P['lenses'])} expert lenses"},
            {"value": str(n_gaps), "label": "Capability gaps", "note": f"{cs['missing']} missing, {cs['partial']} partial of {len(cov)} mapped"},
            {"value": f"+{len(adds)}", "label": "Products to add", "note": f"{pri['P1']} P1, {pri['P2']} P2, {pri['P3']} P3"},
            {"value": str(len(tweaks)), "label": "Tweaks", "note": ", ".join(f"{v} {k}" for k, v in tw.most_common(4))}]},
    ]
    if N.get("headline"):
        blocks.append({"t": "p", "text": N["headline"]})
    if N.get("top_moves"):
        blocks += [{"t": "h2", "text": "Ten moves that matter most"},
                   {"t": "table", "widths": [2.4, 6.4, 3.4], "fontSize": 7.5, "header": ["Move", "Products to add first", "Why"],
                    "rows": [[md(x[0]), md(x[1]), md(x[2])] for x in N["top_moves"]]}]
    if N.get("strengths"):
        blocks += [{"t": "h2", "text": "Where the 510 are strong"}, {"t": "bullets", "items": N["strengths"]}]
    if N.get("gaps"):
        blocks += [{"t": "h2", "text": "Where they are thin or missing"}, {"t": "bullets", "items": N["gaps"]}]
    sec.append({"h1": "The verdict", "blocks": blocks})
    if N.get("domain_scorecard"):
        sec.append({"h1": "Domain scorecard", "blocks": [{"t": "table", "widths": [2.6, 0.7, 1.2, 3.6, 3.4], "fontSize": 8,
                                                          "header": ["Domain", "Products", "Verdict", "What it covers well", "Main gaps and structural issues"],
                                                          "rows": [[md(x) for x in r] for r in N["domain_scorecard"]]}]})
    if N.get("structural"):
        sec.append({"h1": "Structural findings", "blocks": [{"t": "numbered", "ref": "num", "items": [md(x) for x in N["structural"]]}]})
    if N.get("domain_map"):
        sec.append({"h1": "Proposed domain map", "blocks": [{"t": "table", "widths": [3, 1, 6], "fontSize": 8.5, "header": ["Domain", "Products", "Scope and rationale"],
                                                             "rows": [[md(x) for x in r] for r in N["domain_map"]]}]})
    add_blocks = [{"t": "p", "text": (f"{len(adds)} proposed data products, ranked. Each is a governed table, stream or API with an owner, a grain and consumers; none duplicates an existing product. "
                                     "IDs from DP511 are provisional. Priority P1 marks a regulatory or board-level need, or a foundation that many existing products already join to.")}]
    for p in ("P1", "P2", "P3"):
        rows = [x for x in adds if x["priority"] == p]
        if not rows:
            continue
        add_blocks.append({"t": "h2", "text": f"{PRI_LABEL[p]} ({len(rows)})"})
        if p == "P1":
            add_blocks.append({"t": "table", "widths": [0.8, 3.0, 2.0, 0.8, 4.4, 2.6], "fontSize": 7.5, "header": ["ID", "Product", "Domain", "Layer", "Why", "Driver"],
                               "rows": [[x["id"], md(x["name"]), md(dom_label(x["domain"])), x["layer"], md(x["why"]), md("; ".join(x.get("drivers", [])[:2]))] for x in rows]})
        else:
            add_blocks.append({"t": "table", "widths": [0.8, 3.2, 2.2, 0.8, 5.6], "fontSize": 7.5, "header": ["ID", "Product", "Domain", "Layer", "Why"],
                               "rows": [[x["id"], md(x["name"]), md(dom_label(x["domain"])), x["layer"], md(x["why"])] for x in rows]})
    sec.append({"h1": "What to add", "pageBreakBefore": True, "blocks": add_blocks})
    if tweaks:
        sec.append({"h1": "What to tweak", "blocks": [
            {"t": "p", "text": "Renames, re-tiers, moves, merges, splits and retirements of existing products, each with the reason."},
            {"t": "table", "widths": [0.8, 2.6, 0.9, 4.4, 4.0], "fontSize": 7.5, "header": ["ID", "Product", "Action", "Proposal", "Why"],
             "rows": [[t["id"], md(taxo[t["id"]]["name"]), t["action"], md(t["proposal"]), md(t["why"])] for t in sorted(tweaks, key=lambda t: (t["action"], t["id"]))]}]})
    if N.get("calendar"):
        sec.append({"h1": "Regulatory calendar behind the priorities", "blocks": [{"t": "table", "widths": [2.4, 6, 2.6], "fontSize": 8, "header": ["Date", "Milestone", "Effect on the taxonomy"],
                                                                                  "rows": [[md(x) for x in r] for r in N["calendar"]]}]})
    if N.get("method"):
        sec.append({"h1": "Method and caveats", "blocks": [{"t": "bullets", "items": [md(x) for x in N["method"]]}]})
    doc = {"kicker": KICKER, "title": "Taxonomy review", "subtitle": "Are these the right 510 data products?",
           "meta": f"{len(adds)} additions  |  {len(tweaks)} tweaks  |  {len(cov)} capabilities mapped  |  21 September 2026", "header": "Industry-Models - Financial Services - Taxonomy review", "sections": sec}
    json.dump(doc, open(os.path.join(a.out_dir, "taxreview_docx.json"), "w"), indent=1)

    # ------------------------------------------------------------------------------- HTML (Artifact)
    rows_js = json.dumps([{"id": x["id"], "n": x["name"], "p": x["priority"], "d": dom_label(x["domain"]), "sd": x.get("subdomain", ""), "l": x["layer"], "g": x.get("grain", ""),
                           "w": x["why"], "dr": x.get("drivers", []), "u": x.get("upstream", []), "lens": x["lens"]} for x in adds])
    tw_js = json.dumps([{"id": t["id"], "n": taxo[t["id"]]["name"], "a": t["action"], "pr": t["proposal"], "w": t["why"]} for t in tweaks])
    cov_by = collections.defaultdict(collections.Counter)
    for c in cov:
        cov_by[c["lens"]][c["status"]] += 1
    lens_js = json.dumps([{"lens": k, "v": P["lenses"][k]["verdict"], **dict(cov_by[k])} for k in sorted(P["lenses"])])
    narrative_js = json.dumps(N)
    page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "taxreview_template.html"), encoding="utf-8").read() if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "taxreview_template.html")) else ""
    if page:
        page = (page.replace("/*ADDS*/[]", rows_js).replace("/*TWEAKS*/[]", tw_js).replace("/*LENSES*/[]", lens_js).replace("/*NARR*/{}", narrative_js)
                .replace("__N_ADD__", str(len(adds))).replace("__P1__", str(pri["P1"])).replace("__P2__", str(pri["P2"])).replace("__P3__", str(pri["P3"]))
                .replace("__N_GAP__", str(n_gaps)).replace("__N_TWEAK__", str(len(tweaks))).replace("__N_CAP__", str(len(cov))))
        open(os.path.join(a.out_dir, "taxreview.html"), "w", encoding="utf-8").write(page)
    print(f"docx model + html written: {len(adds)} additions, {len(tweaks)} tweaks, {len(cov)} capabilities")


if __name__ == "__main__":
    main()

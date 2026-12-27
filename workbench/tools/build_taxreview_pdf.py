#!/usr/bin/env python3
"""Build the print version of the taxonomy review (A4 HTML for headless-Chrome PDF) from the same content model as the Word and web versions.

Usage: build_taxreview_pdf.py [--in research/out/taxreview_docx.json] [--out research/out/taxreview_print.html]
Reads research/narrative.json (evidence, gold share) and research/proposal.json (lens verdicts and coverage counts) next to it.
"""
import argparse
import collections
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

LENS_NAME = {"balance-sheet": "Balance sheet, treasury and capital", "markets": "Markets, trading and post-trade", "payments-channels": "Payments, cards and channels",
             "resilience-governance": "Operational resilience, model risk and data governance", "wealth-funds": "Wealth, asset management and insurance"}
LANDSCAPE = {"What to add", "What to tweak"}
PAGE_BREAK_BEFORE = {"Domain scorecard", "Eight lenses, one question each", "Structural findings", "Proposed domain map", "Regulatory calendar behind the priorities", "Method and caveats"}


def e(s):
    return html.escape(str(s), quote=False)


def table(b):
    w = b.get("widths") or [1] * len(b["header"])
    tot = float(sum(w))
    fs = b.get("fontSize", 8.5)
    cols = "".join(f'<col style="width:{x / tot * 100:.2f}%">' for x in w)
    head = "".join(f"<th>{e(h)}</th>" for h in b["header"])
    rows = []
    for r in b["rows"]:
        tds = []
        for i, c in enumerate(r):
            cls = ' class="id"' if (i == 0 and str(c).startswith("DP") and len(str(c)) <= 6) else (' class="lead"' if i == 0 else "")
            tds.append(f"<td{cls}>{e(c)}</td>")
        rows.append("<tr>" + "".join(tds) + "</tr>")
    return f'<table style="font-size:{fs}pt"><colgroup>{cols}</colgroup><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>'


def block(b):
    t = b["t"]
    if t == "p":
        return f'<p class="body">{e(b["text"])}</p>'
    if t == "h2":
        return f"<h2>{e(b['text'])}</h2>"
    if t == "bullets":
        return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in b["items"]) + "</ul>"
    if t == "numbered":
        return "<ol>" + "".join(f"<li>{e(x)}</li>" for x in b["items"]) + "</ol>"
    if t == "table":
        return table(b)
    if t == "kpis":
        return '<div class="kpis">' + "".join(f'<div class="kpi"><b>{e(i["value"])}</b><span>{e(i["label"])}</span><small>{e(i["note"])}</small></div>' for i in b["items"]) + "</div>"
    return ""


def evidence(N):
    cards = "".join(f'<div class="ev"><b>{e(c[0])}</b><span>{e(c[1])}</span><small>{e(c[2])}</small></div>' for c in N.get("evidence_cards", []))
    mx = max([g[1] for g in N.get("gold_share", [])] + [1])
    bars = "".join(f'<div class="bar"><span>{e(g[0])}</span><div class="track"><i style="width:{g[1] / mx * 100:.1f}%"></i></div><span class="val">{e(g[1])}% &middot; {e(g[2])}</span></div>'
                   for g in N.get("gold_share", []))
    return (f'<h2>What the evidence shows</h2><div class="evgrid">{cards}</div>'
            f'<h3>Consumer-aligned (gold) share of each domain</h3><div class="bars">{bars}</div>')


def lenses(P):
    cov = collections.defaultdict(collections.Counter)
    for c in P["coverage"]:
        cov[c["lens"]][c["status"]] += 1
    out = []
    for k in sorted(P["lenses"], key=lambda k: LENS_NAME.get(k, k)):
        c = cov[k]
        t = (c["covered"] + c["partial"] + c["missing"]) or 1
        out.append(f'<div class="lens"><h3>{e(LENS_NAME.get(k, k))}</h3>'
                   f'<div class="cov"><i style="width:{c["covered"] / t * 100:.1f}%;background:#2f7d57"></i><i style="width:{c["partial"] / t * 100:.1f}%;background:#b08a1e"></i>'
                   f'<i style="width:{c["missing"] / t * 100:.1f}%;background:#b3402f"></i></div>'
                   f'<p class="counts"><b>{c["covered"]}</b> covered &middot; <b>{c["partial"]}</b> partial &middot; <b>{c["missing"]}</b> missing</p>'
                   f'<p class="verdict">{e(P["lenses"][k]["verdict"])}</p></div>')
    return ('<h1 style="margin-top:16pt">Eight lenses, one question each</h1><p class="body">Each lens mapped the capabilities a robust bank needs against the 510 products, '
            'marking each covered, partial or missing.</p><div class="lensgrid">' + "".join(out) + "</div>")


CSS = """
@page { size: A4; margin: 17mm 15mm 18mm 15mm;
  @bottom-left { content: "Industry Models  |  Financial Services  |  Taxonomy review"; font: 7.5pt 'Helvetica Neue', Arial, sans-serif; color: #6b7785; }
  @bottom-right { content: counter(page); font: 7.5pt 'Helvetica Neue', Arial, sans-serif; color: #6b7785; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
@page land { size: A4 landscape; margin: 15mm 14mm 16mm 14mm; }
* { box-sizing: border-box; print-color-adjust: exact; -webkit-print-color-adjust: exact; }
html { font: 9.6pt/1.42 'Avenir Next', 'Helvetica Neue', Arial, sans-serif; color: #1c2733; }
body { margin: 0; }
h1 { font: 600 19pt/1.15 Charter, 'Iowan Old Style', Georgia, serif; color: #14385a; margin: 0 0 6pt; break-after: avoid; }
h1.pb { break-before: page; }
h2 { font: 600 12.5pt/1.2 Charter, 'Iowan Old Style', Georgia, serif; color: #14385a; margin: 14pt 0 5pt; break-after: avoid; }
h3 { font: 700 9.6pt/1.3 'Avenir Next', 'Helvetica Neue', Arial, sans-serif; color: #1c2733; margin: 9pt 0 4pt; break-after: avoid; }
p.body { margin: 0 0 7pt; max-width: 175mm; }
.cover { padding-top: 6mm; }
.kicker { font: 600 8pt/1 Menlo, monospace; letter-spacing: .12em; color: #a5691a; text-transform: uppercase; }
.title { font: 600 34pt/1.05 Charter, 'Iowan Old Style', Georgia, serif; color: #14385a; margin: 8pt 0 6pt; }
.subtitle { font: 400 13.5pt/1.3 Charter, 'Iowan Old Style', Georgia, serif; color: #44566a; margin: 0 0 4pt; }
.meta { font: 8.5pt Menlo, monospace; color: #6b7785; margin-bottom: 14pt; border-bottom: 1.4pt solid #14385a; padding-bottom: 9pt; }
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8pt; margin: 4pt 0 12pt; }
.kpi { border: .8pt solid #cfd8e2; border-radius: 3pt; padding: 8pt 9pt; background: #f5f8fb; }
.kpi b { display: block; font: 600 22pt/1 Charter, Georgia, serif; color: #14385a; }
.kpi span { display: block; font-weight: 700; margin-top: 4pt; font-size: 9pt; }
.kpi small { display: block; color: #5c6b7a; font-size: 7.8pt; margin-top: 1pt; }
ul, ol { margin: 3pt 0 8pt; padding-left: 15pt; } li { margin: 0 0 3.5pt; break-inside: avoid; }
table { width: 100%; border-collapse: collapse; table-layout: fixed; margin: 4pt 0 10pt; }
th { text-align: left; font: 700 6.8pt/1.2 Menlo, monospace; letter-spacing: .05em; text-transform: uppercase; color: #44566a; background: #e6edf4; padding: 4.5pt 5pt; border-bottom: .8pt solid #b8c6d4; }
td { padding: 4pt 5pt; border-bottom: .5pt solid #dbe3eb; vertical-align: top; overflow-wrap: anywhere; }
td.lead { font-weight: 700; } td.id { font: 600 0.9em Menlo, monospace; color: #4a5a6b; white-space: nowrap; }
thead { display: table-header-group; } tr { break-inside: avoid; }
.evgrid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 7pt; margin: 4pt 0 8pt; }
.ev { border: .8pt solid #cfd8e2; border-left: 3.2pt solid #a5691a; border-radius: 3pt; padding: 7pt 9pt; break-inside: avoid; }
.ev b { display: block; font: 600 17pt/1 Charter, Georgia, serif; } .ev span { display: block; font-weight: 700; margin-top: 3pt; font-size: 9pt; } .ev small { display: block; color: #5c6b7a; font-size: 7.6pt; margin-top: 2pt; line-height: 1.32; }
.bars { display: grid; gap: 3.5pt; margin: 4pt 0 8pt; } .bar { display: grid; grid-template-columns: 46mm 1fr 30mm; gap: 7pt; align-items: center; font-size: 8.4pt; }
.track { background: #e6edf4; height: 8pt; border-radius: 2pt; } .track i { display: block; height: 100%; background: #14385a; border-radius: 2pt; } .val { text-align: right; font-variant-numeric: tabular-nums; }
.lensgrid { column-count: 2; column-gap: 9pt; margin-top: 6pt; }
.lens { border: .8pt solid #cfd8e2; border-radius: 3pt; padding: 8pt 10pt; break-inside: avoid; display: inline-block; width: 100%; margin: 0 0 9pt; } .lens h3 { margin: 0 0 5pt; font-size: 9.6pt; }
.cov { display: flex; height: 6pt; border-radius: 2pt; overflow: hidden; background: #e6edf4; } .cov i { display: block; height: 100%; }
.counts { margin: 4pt 0 4pt; font-size: 8pt; color: #5c6b7a; } .counts b { color: #1c2733; } .verdict { margin: 0; font-size: 8pt; line-height: 1.36; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 12pt; break-inside: avoid; } .two > div > h2 { margin-top: 6pt; }
.land { page: land; break-before: page; } .land table td { font-size: 7.6pt; }
"""


def main():
    ap = argparse.ArgumentParser()
    base = os.path.join(L.SCRATCH, "research")
    ap.add_argument("--in", dest="inp", default=os.path.join(base, "out", "taxreview_docx.json"))
    ap.add_argument("--out", default=os.path.join(base, "out", "taxreview_print.html"))
    a = ap.parse_args()
    D = json.load(open(a.inp))
    N = json.load(open(os.path.join(base, "narrative.json")))
    P = json.load(open(os.path.join(base, "proposal.json")))
    secs = {s["h1"]: s for s in D["sections"]}
    out = ['<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Taxonomy review</title><style>' + CSS + "</style></head><body>"]
    # cover + verdict
    v = secs["The verdict"]["blocks"]
    kp = next(b for b in v if b["t"] == "kpis")
    headline = next(b for b in v if b["t"] == "p")
    out.append(f'<div class="cover"><div class="kicker">{e(D["kicker"])}</div><div class="title">{e(D["title"])}</div><div class="subtitle">{e(D["subtitle"])}</div>'
               f'<div class="meta">{e(D["meta"])}</div>{block(kp)}<h1>The verdict</h1>{block(headline)}</div>')
    out.append(evidence(N))
    # remaining verdict blocks: ten moves, strengths and gaps
    rest = [b for b in v if b not in (kp, headline)]
    i = 0
    moves = []
    while i < len(rest) and not (rest[i]["t"] == "h2" and rest[i]["text"].startswith("Where the 510")):
        moves.append(rest[i])
        i += 1
    out.append('<h1 class="pb" style="margin-top:0">The ten moves that matter most</h1>' + "".join(block(b) for b in moves if b["t"] != "h2"))
    tail = rest[i:]
    out.append('<div class="two"><div>' + "".join(block(b) for b in tail[:2]) + "</div><div>" + "".join(block(b) for b in tail[2:4]) + "</div></div>")
    # domain scorecard, lenses, structural, domain map
    sc = secs["Domain scorecard"]["blocks"]
    for b in sc:
        if b["t"] == "table":
            b["widths"] = [2.3, 1.05, 1.1, 3.45, 3.6]
    out.append('<h1 style="margin-top:14pt">Domain scorecard</h1>' + "".join(block(b) for b in sc))
    out.append(lenses(P))
    out.append('<h1 style="margin-top:16pt">Structural findings</h1>' + "".join(block(b) for b in secs["Structural findings"]["blocks"]))
    out.append('<h2>Proposed domain map</h2>' + "".join(block(b) for b in secs["Proposed domain map"]["blocks"]))
    # additions and tweaks in landscape
    out.append('<div class="land"><h1>What to add</h1>' + "".join(block(b) for b in secs["What to add"]["blocks"]) + "</div>")
    out.append('<div class="land"><h1>What to tweak</h1>' + "".join(block(b) for b in secs["What to tweak"]["blocks"]) + "</div>")
    cal = "Regulatory calendar behind the priorities"
    out.append('<h1 class="pb">' + e(cal) + "</h1>" + "".join(block(b) for b in secs[cal]["blocks"]))
    out.append("<h2>Method and caveats</h2>" + "".join(block(b) for b in secs["Method and caveats"]["blocks"]))
    out.append("</body></html>")
    open(a.out, "w", encoding="utf-8").write("\n".join(out))
    print("wrote", a.out, os.path.getsize(a.out), "bytes")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Render the run-summary content model (content_html.json) into a self-contained HTML artifact page.

Usage: build_html.py content_html.json out.html
The page is complete without JavaScript; JS only powers the register filter.
"""
import html
import json
import re
import sys

C = json.load(open(sys.argv[1]))
OUT = sys.argv[2]

esc = html.escape


def inline(text):
    """Small inline markup: **bold**, *italic*, `code`."""
    s = esc(str(text), quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*\s][^*]*)\*(?![\w*])", r"<em>\1</em>", s)
    return s


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def render_table(b):
    align = b.get("align", [])
    small = " small" if (b.get("fontSize") or 9) <= 8.5 else ""
    ths = "".join(f'<th class="{"r" if align[i:i+1] == ["r"] else "c" if align[i:i+1] == ["c"] else ""}">{inline(h)}</th>' for i, h in enumerate(b["header"]))
    rows = []
    for r in b["rows"]:
        tds = "".join(f'<td class="{"r" if align[i:i+1] == ["r"] else "c" if align[i:i+1] == ["c"] else ""}">{inline(c)}</td>' for i, c in enumerate(r))
        rows.append(f"<tr>{tds}</tr>")
    return f'<div class="tablewrap"><table class="data{small}"><thead><tr>{ths}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def render_callout(b):
    tone = b.get("tone", "info")
    label = {"warn": "Needs you", "info": "Note", "ok": "Good news", "bad": "Problem"}[tone]
    texts = b["text"] if isinstance(b["text"], list) else [b["text"]]
    body = "".join(f"<p>{inline(t)}</p>" for t in texts)
    title = f'<h4>{inline(b["title"])}</h4>' if b.get("title") else ""
    return f'<aside class="callout {tone}"><span class="chip">{label}</span>{title}{body}</aside>'


def render_kpis(b):
    cells = []
    for k in b["items"]:
        bad = " bad" if k.get("color") == "B3261E" else ""
        cells.append(f'<div class="kpi{bad}"><div class="kv">{esc(k["value"])}</div><div class="kl">{esc(k["label"])}</div><div class="kn">{esc(k.get("note", ""))}</div></div>')
    return f'<div class="kpis">{"".join(cells)}</div>'


def render_steps(b):
    lab = {"done": "Done", "partial": "Partly done", "blocked": "Blocked"}
    out = []
    for i in b["items"]:
        out.append(
            f'<li class="step {i["status"]}"><div class="stephead"><span class="stepn">Step {i["n"]}</span>'
            f'<span class="pill {i["status"]}">{lab[i["status"]]}</span></div>'
            f'<div class="stept">{esc(i["title"])}</div><p>{inline(i["note"])}</p></li>')
    return f'<ol class="steps" aria-label="Prompt steps and their outcome">{"".join(out)}</ol>'


def render_stackset(b):
    leg = "".join(f'<span class="lg"><i class="sw {esc(l["key"])}"></i>{esc(l["label"])}</span>' for l in b["legend"])
    mx = max(sum(s["value"] for s in r["segments"]) for r in b["rows"]) or 1
    rows = []
    for r in b["rows"]:
        tot = sum(s["value"] for s in r["segments"])
        segs = "".join(
            f'<span class="seg {esc(s["key"])}" style="flex:{s["value"]} 1 0" title="{esc(s["key"])}: {s["value"]}">{s["value"] if s["value"] >= 3 else ""}</span>'
            for s in r["segments"] if s["value"] > 0)
        rows.append(f'<div class="srow"><div class="slabel">{esc(r["label"])}</div>'
                    f'<div class="sbarwrap"><div class="sbar" style="width:{100 * tot / mx:.1f}%">{segs}</div></div>'
                    f'<div class="stotal">{tot}</div></div>')
    return f'<figure class="stackset"><figcaption>{esc(b["title"])}</figcaption><div class="legend">{leg}</div>{"".join(rows)}</figure>'


def render_block(b):
    t = b["t"]
    if t == "p":
        return f'<p>{inline(b["text"])}</p>'
    if t == "h2":
        return f'<h3 id="{slug(b["text"])}">{inline(b["text"])}</h3>'
    if t == "h3":
        return f'<h4>{inline(b["text"])}</h4>'
    if t == "bullets":
        return "<ul>" + "".join(f"<li>{inline(i)}</li>" for i in b["items"]) + "</ul>"
    if t == "numbered":
        return "<ol class=\"num\">" + "".join(f"<li>{inline(i)}</li>" for i in b["items"]) + "</ol>"
    if t == "table":
        return render_table(b)
    if t == "callout":
        return render_callout(b)
    if t == "kpis":
        return render_kpis(b)
    if t == "steps":
        return render_steps(b)
    if t == "code":
        return f'<pre class="code"><code>{esc(b["text"])}</code></pre>'
    if t == "stackset":
        return render_stackset(b)
    raise ValueError("unknown block " + t)


def render_register():
    rows = C["register"]
    secs = sorted({r["section"] for r in rows})
    sec_names = {1: "Reference data", 2: "Open banking and retail", 3: "Payments and cash", 4: "Capital markets",
                 5: "Securities finance", 6: "Risk and governance", 7: "Regulatory reporting"}
    opts = '<option value="">All sections</option>' + "".join(f'<option value="{s}">{s}. {esc(sec_names[s])}</option>' for s in secs)
    trs = []
    for r in rows:
        stat_cls = "ok" if r["status"] == "pass" else ("warn" if r["status"].startswith("pass") else "bad")
        trs.append(
            f'<tr data-sec="{r["section"]}" data-layer="{r["layer"]}" data-q="{esc((r["id"] + " " + r["name"] + " " + r["ai"] + " " + r["juris"]).lower())}">'
            f'<td class="mono">{r["id"]}</td><td>{esc(r["name"])}</td>'
            f'<td><span class="tag {r["layer"]}">{r["layer"]}</span></td><td class="c">{r["juris"]}</td>'
            f'<td>{r["ai"]}</td><td class="r">{r["cols"]}</td><td><span class="dot {stat_cls}"></span>{esc(r["status"])}</td></tr>')
    return f'''
<div class="regtools">
  <label class="fld"><span>Search</span><input id="q" type="search" placeholder="ID, name, AI tier, jurisdiction" autocomplete="off"></label>
  <label class="fld"><span>Section</span><select id="sec">{opts}</select></label>
  <label class="fld"><span>Layer</span><select id="lyr"><option value="">All layers</option><option value="bronze">Bronze</option><option value="silver">Silver</option><option value="gold">Gold</option></select></label>
  <div class="count" id="cnt" aria-live="polite">{len(rows)} of {len(rows)} products</div>
</div>
<div class="tablewrap reg"><table class="data small" id="reg"><thead><tr><th>ID</th><th>Data product</th><th>Layer</th><th class="c">Jur.</th><th>AI tier</th><th class="r">Cols</th><th>fluid validate</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>
'''


CSS = """
:root{
  --bg:#F2F5F8; --surface:#FFFFFF; --ink:#12202B; --muted:#52616D; --rule:#D5DEE6; --rule-strong:#B7C4D0;
  --accent:#0E67B3; --accent-soft:#E4F0FA; --accent-ink:#FFFFFF;
  --ok:#17784A; --ok-soft:#E3F4EB; --warn:#9E5A00; --warn-soft:#FFF1DA; --bad:#B0241C; --bad-soft:#FBE8E6;
  --code-bg:#EBF0F5; --code-ink:#1A2733; --head-bg:#EAF0F5;
  --bronze:#A9682B; --silver:#7C8B99; --gold:#C7A027; --seg-ink:#FFFFFF;
  --shadow:0 1px 2px rgba(18,32,43,.05),0 8px 22px rgba(18,32,43,.05);
  --mono:"IBM Plex Mono",ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  --sans:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --bg:#0C1319; --surface:#131D25; --ink:#E6EEF4; --muted:#9BABB8; --rule:#25333E; --rule-strong:#3A4B58;
    --accent:#5BB0EE; --accent-soft:#12293B; --accent-ink:#0A1620;
    --ok:#4FC98F; --ok-soft:#0F281C; --warn:#E9AB4E; --warn-soft:#2A2010; --bad:#F27D74; --bad-soft:#2E1513;
    --code-bg:#0F1A22; --code-ink:#D6E3ED; --head-bg:#182632;
    --bronze:#C98543; --silver:#95A4B2; --gold:#DDB93E; --seg-ink:#0C1319;
    --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 22px rgba(0,0,0,.35);
  }
}
:root[data-theme="dark"]{
  --bg:#0C1319; --surface:#131D25; --ink:#E6EEF4; --muted:#9BABB8; --rule:#25333E; --rule-strong:#3A4B58;
  --accent:#5BB0EE; --accent-soft:#12293B; --accent-ink:#0A1620;
  --ok:#4FC98F; --ok-soft:#0F281C; --warn:#E9AB4E; --warn-soft:#2A2010; --bad:#F27D74; --bad-soft:#2E1513;
  --code-bg:#0F1A22; --code-ink:#D6E3ED; --head-bg:#182632;
  --bronze:#C98543; --silver:#95A4B2; --gold:#DDB93E; --seg-ink:#0C1319;
  --shadow:0 1px 2px rgba(0,0,0,.4),0 8px 22px rgba(0,0,0,.35);
}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font-family:var(--sans);font-size:15px;line-height:1.6;
  padding-inline:clamp(16px,4vw,40px);padding-block:0 64px;-webkit-font-smoothing:antialiased}
.wrap{max-width:1040px;margin:0 auto}
a{color:var(--accent)}
code{font-family:var(--mono);font-size:.86em;background:var(--code-bg);color:var(--code-ink);padding:.1em .38em;border-radius:4px;overflow-wrap:anywhere}
.mono{font-family:var(--mono);font-size:.86em}
header.top{padding-block:44px 22px}
.kicker{font-size:12px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:0 0 10px}
h1{font-size:clamp(28px,4.6vw,42px);line-height:1.12;letter-spacing:-.02em;font-weight:600;margin:0 0 10px;text-wrap:balance}
.sub{font-size:clamp(16px,2vw,19px);color:var(--muted);margin:0 0 18px;max-width:60ch}
.meta{display:flex;flex-wrap:wrap;gap:8px}
.meta span{font-family:var(--mono);font-size:12px;color:var(--muted);border:1px solid var(--rule);background:var(--surface);padding:3px 9px;border-radius:999px}
nav.toc{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);
  border-block:1px solid var(--rule);margin-inline:calc(-1 * clamp(16px,4vw,40px));padding-inline:clamp(16px,4vw,40px)}
nav.toc ul{list-style:none;margin:0;padding:0;max-width:none;display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
nav.toc li{margin:0}
nav.toc a{display:block;white-space:nowrap;padding:11px 12px;font-size:13px;color:var(--muted);text-decoration:none;font-weight:500}
nav.toc a:hover,nav.toc a:focus-visible{color:var(--ink);outline:none;box-shadow:inset 0 -2px 0 var(--accent)}
section{padding-block:34px 4px}
h2{font-size:clamp(21px,2.6vw,26px);letter-spacing:-.01em;font-weight:600;margin:0 0 16px;text-wrap:balance;scroll-margin-top:60px}
h3{font-size:17px;font-weight:600;margin:28px 0 10px;color:var(--ink);scroll-margin-top:60px}
h4{font-size:15px;font-weight:600;margin:0 0 6px}
p{margin:0 0 12px;max-width:72ch}
ul,ol.num{margin:0 0 14px;padding-left:22px;max-width:76ch}
li{margin-bottom:6px}
ul li::marker{color:var(--accent)}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:0 0 22px}
.kpi{background:var(--surface);border:1px solid var(--rule);border-radius:10px;padding:16px 18px;box-shadow:var(--shadow)}
.kv{font-size:clamp(28px,3.4vw,36px);font-weight:600;letter-spacing:-.02em;line-height:1.1;color:var(--accent);font-variant-numeric:tabular-nums}
.kpi.bad .kv{color:var(--bad)}
.kl{font-size:13px;font-weight:600;margin-top:6px}
.kn{font-size:12.5px;color:var(--muted);margin-top:2px;line-height:1.4}
.callout{background:var(--surface);border:1px solid var(--rule-strong);border-radius:8px;padding:16px 18px 8px;margin:0 0 20px;position:relative}
.callout .chip{display:inline-block;font-size:11px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;padding:2px 8px;border-radius:999px;margin-bottom:8px}
.callout.warn{background:var(--warn-soft);border-color:color-mix(in srgb,var(--warn) 45%,var(--rule))}
.callout.warn .chip{background:var(--warn);color:var(--surface)}
.callout.info{background:var(--accent-soft);border-color:color-mix(in srgb,var(--accent) 35%,var(--rule))}
.callout.info .chip{background:var(--accent);color:var(--accent-ink)}
.callout.ok{background:var(--ok-soft)}.callout.ok .chip{background:var(--ok);color:var(--surface)}
.callout.bad{background:var(--bad-soft)}.callout.bad .chip{background:var(--bad);color:var(--surface)}
.callout p{max-width:none}
ol.steps{list-style:none;margin:0 0 24px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;max-width:none}
.step{background:var(--surface);border:1px solid var(--rule);border-radius:10px;padding:14px 16px;margin:0;box-shadow:var(--shadow);display:flex;flex-direction:column}
.stephead{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px}
.stepn{font-family:var(--mono);font-size:12px;color:var(--muted)}
.stept{font-weight:600;margin-bottom:4px}
.step p{font-size:13px;color:var(--muted);margin:0;line-height:1.5}
.pill{font-size:11px;font-weight:600;padding:2px 9px;border-radius:999px;white-space:nowrap}
.pill.done{background:var(--ok-soft);color:var(--ok)}.pill.partial{background:var(--warn-soft);color:var(--warn)}.pill.blocked{background:var(--bad-soft);color:var(--bad)}
.tablewrap{overflow-x:auto;margin:0 0 18px;border:1px solid var(--rule);border-radius:10px;background:var(--surface)}
table.data{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}
table.data.small{font-size:12.5px}
table.data th{background:var(--head-bg);text-align:left;font-weight:600;font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted);padding:9px 12px;border-bottom:1px solid var(--rule-strong);white-space:nowrap}
table.data td{padding:9px 12px;border-bottom:1px solid var(--rule);vertical-align:top}
table.data tr:last-child td{border-bottom:0}
table.data .r{text-align:right}table.data .c{text-align:center}
table.data td:first-child{min-width:5.5em}
.reg{max-height:640px;overflow:auto}
.reg thead th{position:sticky;top:0;z-index:1}
.tag{font-size:11.5px;font-weight:600;padding:1px 8px;border-radius:999px;color:var(--seg-ink);text-transform:capitalize}
.tag.bronze{background:var(--bronze)}.tag.silver{background:var(--silver)}.tag.gold{background:var(--gold)}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:7px;background:var(--muted)}
.dot.ok{background:var(--ok)}.dot.warn{background:var(--warn)}.dot.bad{background:var(--bad)}
pre.code{background:var(--code-bg);color:var(--code-ink);border:1px solid var(--rule);border-radius:8px;padding:14px 16px;overflow-x:auto;font-family:var(--mono);font-size:13px;line-height:1.55;margin:0 0 18px}
pre.code code{background:none;padding:0;font-size:inherit}
figure.stackset{margin:0 0 22px;background:var(--surface);border:1px solid var(--rule);border-radius:10px;padding:16px 18px}
figure.stackset figcaption{font-weight:600;margin-bottom:8px}
.legend{display:flex;flex-wrap:wrap;gap:14px;margin-bottom:12px;font-size:12.5px;color:var(--muted)}
.lg{display:inline-flex;align-items:center;gap:6px}
.sw{width:11px;height:11px;border-radius:3px;display:inline-block}
.sw.bronze,.seg.bronze{background:var(--bronze)}.sw.silver,.seg.silver{background:var(--silver)}.sw.gold,.seg.gold{background:var(--gold)}
.sw.open,.seg.open{background:var(--ok)}.sw.controlled,.seg.controlled{background:var(--accent)}.sw.restricted,.seg.restricted{background:var(--warn)}.sw.none,.seg.none{background:var(--bad)}
.sw.eu,.seg.eu{background:var(--accent)}.sw.uk,.seg.uk{background:var(--silver)}.sw.us,.seg.us{background:var(--gold)}
.srow{display:grid;grid-template-columns:minmax(120px,190px) 1fr 40px;align-items:center;gap:10px;margin-bottom:7px;font-size:13px}
.slabel{color:var(--ink)}
.sbarwrap{min-width:0}
.sbar{display:flex;height:22px;border-radius:5px;overflow:hidden;gap:2px}
.seg{display:flex;align-items:center;justify-content:center;color:var(--seg-ink);font-size:11.5px;font-weight:600;min-width:0;font-variant-numeric:tabular-nums}
.stotal{text-align:right;font-variant-numeric:tabular-nums;color:var(--muted)}
.regtools{display:flex;flex-wrap:wrap;gap:12px;align-items:flex-end;margin:0 0 12px}
.fld{display:flex;flex-direction:column;gap:4px;font-size:12px;color:var(--muted);font-weight:600;letter-spacing:.04em;text-transform:uppercase}
.fld input,.fld select{font:inherit;font-size:14px;text-transform:none;letter-spacing:0;font-weight:400;color:var(--ink);background:var(--surface);border:1px solid var(--rule-strong);border-radius:6px;padding:8px 10px;min-width:150px}
.fld input{min-width:min(280px,100%)}
.fld input:focus-visible,.fld select:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.count{font-size:13px;color:var(--muted);padding-bottom:9px}
.foot{margin-top:42px;padding-top:16px;border-top:1px solid var(--rule);font-size:12.5px;color:var(--muted)}
@media (max-width:560px){
  .srow{grid-template-columns:1fr 34px;grid-template-areas:"l t" "b b"}
  .slabel{grid-area:l}.stotal{grid-area:t}.sbarwrap{grid-area:b}
}
@media (prefers-reduced-motion:no-preference){ html{scroll-behavior:smooth} }
"""

JS = """
(function(){
  var q=document.getElementById('q'),sec=document.getElementById('sec'),lyr=document.getElementById('lyr'),
      rows=document.querySelectorAll('#reg tbody tr'),cnt=document.getElementById('cnt');
  if(!q||!rows.length)return;
  function apply(){
    var t=q.value.trim().toLowerCase(),s=sec.value,l=lyr.value,n=0;
    rows.forEach(function(r){
      var ok=(!t||r.getAttribute('data-q').indexOf(t)>-1)&&(!s||r.getAttribute('data-sec')===s)&&(!l||r.getAttribute('data-layer')===l);
      r.hidden=!ok; if(ok)n++;
    });
    cnt.textContent=n+' of '+rows.length+' products';
  }
  q.addEventListener('input',apply);sec.addEventListener('change',apply);lyr.addEventListener('change',apply);
})();
"""

parts = []
navs = []
for s in C["sections"]:
    sid = slug(s["h1"])
    label = re.sub(r"^\d+\.\s*", "", s["h1"])
    navs.append(f'<li><a href="#{sid}">{esc(label)}</a></li>')
    body = "".join(render_block(b) for b in s["blocks"])
    parts.append(f'<section id="{sid}"><h2>{esc(s["h1"])}</h2>{body}</section>')
navs.append('<li><a href="#register">Product register</a></li>')

reg = f'<section id="register"><h2>Appendix A. Product register</h2><p>All {len(C["register"])} products in taxonomy order. Columns include the two technical columns each layer adds. The last column is the result of <code>fluid validate</code>.</p>{render_register()}</section>'
notes = ""
if C.get("notes"):
    items = "".join(f'<tr><td class="mono">{esc(pid)}</td><td>{inline(nt)}</td></tr>' for pid, nt in C["notes"])
    notes = f'<section id="flags"><h2>Appendix B. Flags raised while designing the schemas</h2><p>Points the schema authors marked as taxonomy anomalies or genuine judgement calls.</p><div class="tablewrap"><table class="data small"><thead><tr><th>ID</th><th>Note</th></tr></thead><tbody>{items}</tbody></table></div></section>'
    navs.append('<li><a href="#flags">Author flags</a></li>')

corr = ""
if C.get("appendix_c"):
    ac = C["appendix_c"]
    body = "".join(render_block(b) for b in ac["blocks"])
    corr = f'<section id="corrections"><h2>{esc(ac["h1"])}</h2>{body}</section>'
    navs.append('<li><a href="#corrections">Corrections</a></li>')

meta = "".join(f"<span>{esc(x.strip())}</span>" for x in C["meta"].split("|"))

page = f"""<title>Financial Services Accelerator Run</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>{CSS}</style>
<div class="wrap">
<header class="top">
  <p class="kicker">{esc(C["kicker"])}</p>
  <h1>{esc(C["title"])}</h1>
  <p class="sub">{esc(C["subtitle"])}</p>
  <div class="meta">{meta}</div>
</header>
<nav class="toc" aria-label="Sections"><ul>{"".join(navs)}</ul></nav>
{"".join(parts)}
{reg}
{notes}
{corr}
<p class="foot">Column schemas, owners, bindings and URLs are illustrative drafts for review. Contracts are validated for schema conformance, not tested against live data or infrastructure.</p>
</div>
<script>{JS}</script>
"""
open(OUT, "w", encoding="utf-8").write(page)
print("wrote", OUT, len(page), "bytes")

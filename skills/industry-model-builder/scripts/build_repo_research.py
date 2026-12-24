#!/usr/bin/env python3
"""Write <pack>/use-case-research/ into the repository: README.md (method, matrix, changes, gaps), evidence.json,
gap-register.json and library.json (the merged library the website builder reads).

Usage: build_repo_research.py --workdir workbench/<pack>/usecases --industry workbench/<pack>/industry.yaml --repo . --pack <pack>

Inputs: merged/library.json and merged/gap_register.json (from build_library_data.py), repo_authoring/batch*.json (for
the function folder of each new use case, and its products: the library's dps become the authored ones), contract_updates.json (the metrics added to contracts) and, optionally,
research_readme_extra.md (bullets appended to the "changes" section).
"""
import argparse
import collections
import datetime
import textwrap
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _industry import Industry  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--workdir", required=True)
ap.add_argument("--industry", required=True)
ap.add_argument("--repo", required=True)
ap.add_argument("--pack", required=True)
A = ap.parse_args()
W, repo, PACK = os.path.abspath(A.workdir), os.path.abspath(A.repo), A.pack
ind = Industry(A.industry)
L = json.load(open(os.path.join(W, "merged", "library.json")))
G = L["gaps"]  # carries top100 / others lists per gap (added by build_library_data.py)
SEG, DOM, U, S = L["segments"], L["domains"], L["use_cases"], L["stats"]
try:
    _d = datetime.date.fromisoformat(L.get("generated", ""))
    WHEN = f"{_d.day} {_d.strftime('%B')} {_d.year}"
except ValueError:
    WHEN = L.get("generated", "")
NPROD = len(json.load(open(os.path.join(repo, PACK, "pack.catalogue.json")))["products"])
wrap = lambda t: textwrap.fill(" ".join(t.split()), width=118, break_long_words=False, break_on_hyphens=False)  # noqa: E731
fn, authored = {}, {}
for f in glob.glob(os.path.join(W, "repo_authoring", "batch*.json")):
    for s, a in json.load(open(f)).items():
        if s.startswith("_"):  # _about, _metric_requests: not use cases
            continue
        fn[s] = a["fn"]
        authored[s] = a.get("dps") or []
# The website shows the products each authored use case names (its reviewed, metric-backed set in the repository YAML),
# not the research lanes' first guesses: replace the library's dps for every authored use case (1.4.0).
_cat = {p["id"]: p for p in json.load(open(os.path.join(repo, PACK, "pack.catalogue.json")))["products"]}
for u in U:
    rows = authored.get(u["slug"])
    if rows:
        u["dps"] = [{"id": r[0], "name": _cat.get(r[0], {}).get("name", ""), "layer": _cat.get(r[0], {}).get("layer", ""),
                     "role": r[2] if len(r) > 2 else "", "required": len(r) > 1 and r[1] == "required"} for r in rows]
out = os.path.join(repo, PACK, "use-case-research")
os.makedirs(out, exist_ok=True)

ev = []
for u in U:
    path = u["repo_path"] if u["existing"] else f"{fn[u['slug']]}/{u['slug']}"
    ev.append({"rank": u["rank"], "slug": u["slug"], "file": f"{PACK}/use-cases/{path}.usecase.yaml",
               "status": "existing, re-evidenced" if u["existing"] else f"added {WHEN}".strip(),
               "businessType": u["segment"], "domain": u["domain"], "alsoServes": u["also"], "tier": u["tier"],
               "evidenceScore": u["evidence"], "scoreParts": u["components"], "sponsor": u["sponsor"],
               "whyItRanks": u["signals"], "drivers": [{k: d[k] for k in ("what", "date", "url")} for d in u["drivers"]],
               "sources": u["sources"], "researchLanes": u["lanes"], "modelGaps": u["gaps"]})
missing_files = [e["file"] for e in ev if not os.path.exists(os.path.join(repo, e["file"]))]
if missing_files:
    raise SystemExit("use-case files missing from the repo (emit them first):\n  " + "\n  ".join(missing_files[:10]))
json.dump({"about": f"Evidence behind the {ind.title} top {len(ev)} use cases: dated drivers with source URLs, ranking score and classification. Research date {WHEN}.",
           "useCases": ev,
           "notRanked": [{"slug": b["slug"], "name": b["name"], "businessType": b["segment"], "domain": b["domain"], "evidenceScore": b["evidence"]} for b in L["bench"]]},
          open(os.path.join(out, "evidence.json"), "w"), indent=1, ensure_ascii=False)
gaps = [{k: g.get(k) for k in ("id", "theme", "gap", "status", "business_types", "top100", "others", "backlog", "backlog_priority")} for g in G]
json.dump({"about": f"Data the top use cases need that the {ind.title} products do not yet hold, matched to the taxonomy review's unbuilt backlog.", "gaps": gaps},
          open(os.path.join(out, "gap-register.json"), "w"), indent=1, ensure_ascii=False)
json.dump(L, open(os.path.join(out, "library.json"), "w"), ensure_ascii=False, separators=(",", ":"))

AB = {a["id"]: a.get("abbr", a.get("short", a["label"])) for a in ind.areas}
rows = []
for s in SEG:
    c = collections.Counter(u["domain"] for u in U if u["segment"] == s)
    rows.append(f"| {SEG[s][0]} | " + " | ".join(str(c[d]) if c[d] else "·" for d in DOM) + f" | **{sum(c.values())}** |")
tot = collections.Counter(u["domain"] for u in U)
rows.append("| **Total** | " + " | ".join(f"**{tot[d]}**" for d in DOM) + f" | **{len(U)}** |")
order = {"new": 0, "partly in backlog": 1, "in backlog": 2, "fix existing": 3}
grows = [f"| {g['id']} | {g['theme']} | {g['gap']} | {len(g.get('top100') or [])} | {g['status']} | {'; '.join(g.get('backlog') or []) or '–'} |"
         for g in sorted(G, key=lambda g: (-len(g.get("top100") or []), order.get(g["status"], 9)))]
lane_rows = [f"| {k} | {v['use_cases']} | {v['ranked']} | {v['urls']} | {v['ok']} | {v['blocked']} | {v['dead']} |" for k, v in sorted(L["lanes"].items())]
tiers = S["tiers"]
lab = {l["id"]: l.get("label", l["id"]) for l in ind.lanes}
w1 = [lab[l["id"]] for l in ind.lanes if l.get("wave", 1) == 1]
w2 = [lab[l["id"]] for l in ind.lanes if l.get("wave", 1) == 2]
words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve",
         13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen", 17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty"}
n = lambda k: words.get(k, str(k))  # noqa: E731
listing = lambda xs: (", ".join(xs[:-1]) + ", and " + xs[-1]) if len(xs) > 2 else " and ".join(xs)  # noqa: E731
lanes_txt = f"{n(len(w1)).capitalize()} research lanes worked by function ({listing(w1)})"
if w2:
    lanes_txt = (f"{n(len(w1) + len(w2)).capitalize()} research lanes worked in parallel: {n(len(w1))} by function ({listing(w1)}) "
                 f"and {n(len(w2))} by business type ({listing(w2)})")
existing = [e for e in ev if e["status"].startswith("existing")]
cu_path = os.path.join(W, "contract_updates.json")
changes = []
if os.path.exists(cu_path):
    cu = json.load(open(cu_path))
    cat = {p["id"]: p["name"] for p in json.load(open(os.path.join(repo, PACK, "pack.catalogue.json")))["products"]}
    if cu:
        parts = [f"{dp} {cat.get(dp, '')} (" + ", ".join(f"`{m['name']}`" for m in upd["metrics"] if m.get("type") == "ratio" or m["name"].endswith(("_review", "_share"))) + ")"
                 for dp, upd in cu.items()]
        changes.append(f"- **{n(len(cu)).capitalize()} data products gained semantic metrics** so the new use cases can measure their results:\n  "
                       + "; ".join(parts) + ". Each validates with the pinned Forge Engine, and the OSI semantic model was regenerated.")
mr_path = os.path.join(W, "metric_requests_applied.json")  # generated packs add metrics to the definitions instead
if os.path.exists(mr_path):
    # "already declared": an earlier pass (or a reviewer) added the requested metric; it is declared either way
    applied = [r for r in json.load(open(mr_path)) if r.get("result") in ("applied", "already declared")]
    if applied:
        cat = {p["id"]: p["name"] for p in json.load(open(os.path.join(repo, PACK, "pack.catalogue.json")))["products"]}
        by = {}
        for r in applied:
            by.setdefault(r["product"], []).append(r["name"])
        parts = [f"{dp} {cat.get(dp, '')} (" + ", ".join(f"`{m}`" for m in ms) + ")" for dp, ms in sorted(by.items())]
        changes.append(f"- **{n(len(by)).capitalize()} data products declare {len(applied)} KPI metrics** that the use-case authors "
                       f"requested, added to the product definitions and regenerated, so every use-case metric is declared by its "
                       f"product:\n  " + "; ".join(parts) + ".")
extra = os.path.join(W, "research_readme_extra.md")
if os.path.exists(extra):
    changes.append(open(extra).read().rstrip())
md = f"""# {ind.title}: use-case research

Research date: {WHEN}. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
the {len(ev) - len(existing)} added on {WHEN}, and fresh evidence for {len(existing)} that were already there. Together they are the
**top {len(ev)}** data and AI use cases for {ind.title.lower()}, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the {len(L['bench'])} researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): {S['gaps']} gaps where the use cases need data the {NPROD} products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | {' | '.join(AB[d] for d in DOM)} | Total |
|---|{'---:|' * len(DOM)}---:|
""" + "\n".join(rows) + f"""

""" + wrap("Domains: " + " · ".join(f"{AB[d]} {DOM[d][0].lower()}" for d in DOM) + ".") + f"""

## How the {len(ev)} were chosen

""" + wrap(f"{lanes_txt}. Primary sources came first: regulators and supervisors, standard setters, company filings, enforcement records and official statistics. The lanes returned {S['candidates_raw']} use cases; merging duplicates left {S['candidates']}.") + f"""

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least {ind.ranking['segment_floor']} use cases per business type where the evidence supports it, at least {ind.ranking['domain_floor']} per domain, at most
{ind.ranking['cell_cap']} in any business type and domain cell, and at most {ind.ranking['cross_cap']} cross-industry. Tier 1 scores {ind.ranking['tier1']:g} or more ({tiers.get('1', 0)} use cases),
tier 2 from {ind.ranking['tier2']:g} to {ind.ranking['tier1'] - 0.5:g} ({tiers.get('2', 0)}), tier 3 below {ind.ranking['tier2']:g} ({tiers.get('3', 0)}). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: {S['urls']} unique sources, {S['urls_ok']} returned readable text,
{S['urls_blocked']} refused automated access and {S['urls_dead']} were dead.

| Research lane | Use cases | In top {len(ev)} | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
""" + "\n".join(lane_rows) + f"""

**Known limits.** Research lanes may share a web-search allowance or rate limit that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.
"""
if changes:
    md += "\n## Changes made to support the use cases\n\n" + "\n".join(changes) + "\n"
md += f"""
## Model gaps

{S['top100_with_gap']} of the {len(ev)} use cases name at least one dataset the model does not hold. {S['backlog_items']} items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top {len(ev)} | Status | Backlog items |
|---|---|---|---:|---|---|
""" + "\n".join(grows) + "\n"
open(os.path.join(out, "README.md"), "w").write(md)
print("wrote", os.path.relpath(out, repo), "| evidence for", len(ev), "use cases |", len(gaps), "gaps | library.json", os.path.getsize(os.path.join(out, "library.json")) // 1024, "KB")

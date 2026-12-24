#!/usr/bin/env python3
"""Assemble the library data bundle (website, Word and Artifact deliverables) and the processed gap register.

Usage: build_library_data.py --workdir workbench/<pack>/usecases --industry workbench/<pack>/industry.yaml
                             [--backlog <proposal.json>] [--today 2026-11-16]

Reads merged/*.json (from merge_usecases.py and check_sources.py), <workdir>/gap_register.json (hand-curated themes),
products_index.txt and existing_slugs.txt. Writes merged/gap_register.json (validated, with the top-100 use cases each
gap touches and the backlog priority of each matched item) and merged/library.json (the shape the website builder reads).
Each use case keeps its research lane's `industry_nuance` (1.7.0, cyber-resilience): in a horizontal, show_batch.py
prints it, so use-case authors write the "Industry nuance:" sentence from the lane's research, not from memory.
"""
import argparse
import collections
import json
import os
import re
import sys
from datetime import date
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _industry import Industry  # noqa: E402

HERE = None
TODAY = date.today()
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
TIER1, TIER2 = 18.0, 16.0
M = lambda f: json.load(open(os.path.join(HERE, "merged", f)))  # noqa: E731


def latest_date(text):
    """Latest calendar date named in a free-text driver date, or None."""
    t = str(text).lower()
    found = []
    for y, m, d in re.findall(r"\b(20\d{2})-(\d{2})-(\d{2})\b", t):
        found.append(date(int(y), int(m), int(d)))
    for d, mon, y in re.findall(r"\b(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(20\d{2})\b", t):
        found.append(date(int(y), MONTHS[mon], min(int(d), 28)))
    for mon, y in re.findall(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(20\d{2})\b", t):
        found.append(date(int(y), MONTHS[mon], 15))
    if not found:
        for y in re.findall(r"\b(20\d{2})\b", t):
            found.append(date(int(y), 6, 30))
    return max(found) if found else None


def status(text):
    t = str(text).lower()
    if "upcoming" in t:
        return "upcoming"
    d = latest_date(text)
    if d is None:
        return "in force" if re.search(r"in force|passed|since|long", t) else ""
    return "upcoming" if d > TODAY else "in force"


def nuance_lines(v):
    """A lane's industry_nuance as a list of lines (lanes wrote a string with newlines or semicolons, a list or a dict)."""
    if not v:
        return []
    if isinstance(v, dict):
        return [f"{k}: {x}" for k, x in v.items() if x]
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    t = str(v).strip()
    # one line per industry: newlines, else a label ("telco:", "Financial services:") after a full stop or semicolon
    parts = t.split("\n") if "\n" in t else re.split(r"(?<=[.;])\s+(?=[A-Za-z][A-Za-z&-]*(?: [A-Za-z&-]+){0,3}:\s)", t)
    return [x.strip() for x in parts if x.strip()]


def tier(ev):
    return 1 if ev >= TIER1 else 2 if ev >= TIER2 else 3


def process_gaps(cand, top_slugs, backlog_path):
    """Validate the hand-curated gap register and annotate it: top-100 use cases touched, backlog priorities."""
    reg = json.load(open(os.path.join(HERE, "gap_register.json")))
    known = {u["slug"] for u in cand}
    prop = {}
    if backlog_path and os.path.exists(backlog_path):
        prop = {x["name"]: x.get("priority") for x in json.load(open(backlog_path)).get("additions", [])}
    problems = []
    for g in reg:
        problems += [f"{g['id']}: unknown use case {s}" for s in g.get("use_cases", []) if s not in known]
        if prop:
            problems += [f"{g['id']}: backlog item not in the proposal: {b}" for b in g.get("backlog", []) if b not in prop]
        g["top100_blocked"] = sum(1 for s in g.get("use_cases", []) if s in top_slugs)
        g["backlog_priority"] = {b: prop.get(b) for b in g.get("backlog", [])}
    if problems:
        raise SystemExit("gap register problems:\n  " + "\n  ".join(problems))
    json.dump(reg, open(os.path.join(HERE, "merged", "gap_register.json"), "w"), indent=1)
    return reg


def main():
    global HERE, TODAY, TIER1, TIER2
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--industry", required=True)
    ap.add_argument("--backlog", default="", help="the taxonomy review proposal (additions with priorities)")
    ap.add_argument("--today", default="")
    a = ap.parse_args()
    HERE = os.path.abspath(a.workdir)
    if a.today:
        TODAY = date.fromisoformat(a.today)
    ind = Industry(a.industry)
    TIER1, TIER2 = ind.ranking["tier1"], ind.ranking["tier2"]
    SEG = {k: list(v) for k, v in ind.sector_labels().items()}
    DOM = {k: list(v) for k, v in ind.area_labels().items()}
    top, cand, sc = M("top100.json"), M("candidates.json"), M("sourcecheck.json")
    gaps = process_gaps(cand, {u["slug"] for u in top}, a.backlog)
    names = {}
    for l in open(os.path.join(HERE, "products_index.txt")):
        if l.startswith("DP"):
            f = l.rstrip("\n").split("|")
            names[f[0]] = {"name": f[1], "layer": f[3]}
    ex_path = os.path.join(HERE, "existing_slugs.txt")
    existing = [l.strip() for l in open(ex_path) if l.strip()] if os.path.exists(ex_path) else []
    top_slugs = {u["slug"] for u in top}
    dead = {u for u, m in sc["urls"].items() if m["status"] == "dead"}
    ok = {u for u, m in sc["urls"].items() if m["status"] == "ok"}
    ucs = []
    for u in top:
        drivers = [{"what": d.get("what", ""), "date": d.get("date", ""), "url": d.get("url", ""), "status": status(d.get("date", "")),
                    "fetched": d.get("url") in ok} for d in u.get("drivers", [])]
        srcs = sorted({s for s in u.get("sources", []) if str(s).startswith("http")} | {d["url"] for d in drivers if d["url"]})
        n_drv = len([d for d in u.get("drivers", []) if d.get("url") and d.get("url") not in dead and re.search(r"(19|20)\d{2}", str(d.get("date", "")))])
        comp = {"rating": float(u.get("score", 3)) * 2, "drivers": min(n_drv, 4), "sources": min(len(srcs), 6) * 0.5,
                "proven": 1.0 if u.get("maturity") == "proven" else 0.0, "corroborated": 0.5 * len(u.get("also_from_lanes", []))}
        ucs.append({"rank": u["rank"], "slug": u["slug"], "name": u["name"], "segment": u["segment"], "domain": u["domain"],
                    "also": u.get("also_serves", []), "problem": u.get("problem", ""), "value": u.get("value", ""),
                    "sponsor": u.get("sponsor", ""), "signals": u.get("signals", ""), "maturity": u.get("maturity", ""),
                    "score": u.get("score"), "evidence": u["evidence"], "tier": tier(u["evidence"]), "components": comp,
                    "drivers": drivers, "dps": [{"id": p["ref"], "name": names.get(p["ref"], {}).get("name", ""),
                                                  "layer": names.get(p["ref"], {}).get("layer", ""), "role": p.get("role", "")}
                                                 for p in u.get("data_products", [])],
                    "sources": srcs, "lanes": [u["lane"]] + u.get("also_from_lanes", []), "existing": u["in_existing_library"],
                    "repo_path": u.get("repo_path"), "selected_by": u.get("selected_by"),
                    "industry_nuance": nuance_lines(u.get("industry_nuance")),
                    "gaps": [g["id"] for g in gaps if u["slug"] in g["use_cases"]]})
    bench = [{"slug": u["slug"], "name": u["name"], "segment": u["segment"], "domain": u["domain"], "evidence": u["evidence"],
              "existing": u["in_existing_library"]} for u in sorted(cand, key=lambda x: -x["evidence"]) if u["slug"] not in top_slugs]
    slug_name = {u["slug"]: u["name"] for u in cand}
    for g in gaps:
        g["top100"] = [s for s in g["use_cases"] if s in top_slugs]
        g["others"] = [s for s in g["use_cases"] if s not in top_slugs]
    dp_use = collections.Counter(p["id"] for u in ucs for p in u["dps"])
    lanes = {}
    for lane, s in sc["lanes"].items():
        lanes[lane] = dict(s, use_cases=sum(1 for u in cand if u["lane"] == lane or lane in u.get("also_from_lanes", [])),
                           ranked=sum(1 for u in ucs if lane in u["lanes"]))
    ex_status = []
    for e in existing:
        s = e.split("/")[-1]
        hit = next((u for u in ucs if u["slug"] == s), None)
        c = next((u for u in cand if u["slug"] == s), None)
        ex_status.append({"path": e, "rank": hit["rank"] if hit else None, "evidence": (hit or c or {}).get("evidence"),
                          "note": "ranked" if hit else ("researched, ranked below the cut" if c else "not re-selected by any lane")})
    urls = sc["urls"]
    stats = {"lanes": len(lanes), "candidates_raw": sum(1 for f in os.listdir(os.path.join(HERE, "out")) for _ in json.load(open(os.path.join(HERE, "out", f)))["use_cases"]),
             "candidates": len(cand), "ranked": len(ucs), "urls": len(urls),
             "urls_ok": sum(1 for m in urls.values() if m["status"] == "ok"), "urls_blocked": sum(1 for m in urls.values() if m["status"] == "blocked"),
             "urls_dead": sum(1 for m in urls.values() if m["status"] == "dead"),
             "drivers": sum(len(u["drivers"]) for u in ucs), "dps_used": len(dp_use), "gaps": len(gaps),
             "gap_status": dict(collections.Counter(g["status"] for g in gaps)),
             "backlog_items": len({b for g in gaps for b in g["backlog"]}),
             "top100_with_gap": sum(1 for u in ucs if u["gaps"]),
             "tiers": dict(collections.Counter(u["tier"] for u in ucs)),
             "existing_ranked": sum(1 for x in ex_status if x["rank"]),
             "blocked_hosts": collections.Counter(urlparse(u).netloc for u, m in urls.items() if m["status"] == "blocked").most_common(8),
             "top_dps": [{"id": k, "name": names.get(k, {}).get("name", ""), "uses": n} for k, n in dp_use.most_common(12)]}
    out = {"generated": TODAY.isoformat(), "pack": ind.pack, "currency": ind.raw.get("currency", "EUR"),
           "segments": SEG, "domains": DOM, "use_cases": ucs, "bench": bench, "gaps": gaps,
           "slug_names": slug_name, "lanes": lanes, "existing": ex_status, "stats": stats}
    json.dump(out, open(os.path.join(HERE, "merged", "library.json"), "w"), indent=1)
    print(json.dumps(stats, indent=1)[:2500])


if __name__ == "__main__":
    main()

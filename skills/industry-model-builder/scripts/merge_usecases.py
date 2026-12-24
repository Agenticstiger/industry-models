#!/usr/bin/env python3
"""Validate, merge, classify and rank the use-case research into the top-100 library.

Usage: merge_usecases.py --workdir workbench/<pack>/usecases --industry workbench/<pack>/industry.yaml [--target N]

Reads <workdir>/out/<lane>.json, <workdir>/curation.json (hand decisions: aliases, classify, rename, drop, hold),
<workdir>/products_index.txt, <workdir>/existing_slugs.txt and, when present, <workdir>/merged/sourcecheck.json (dead links are not scored). Writes:
  merged/validation.json   per-lane problems: unknown DP ids, drivers without url or date, dead links, no source
  merged/candidates.json   every use case after merging, classified (curated > lane > heuristic > unreviewed)
  merged/top100.json       the ranked library
  merged/matrix.json       sector x area counts (owned, and also-serves)
  merged/gaps.json         every lane's could_not_verify notes (the raw material for the gap register)
Ranking: evidence score, then coverage rules from industry.yaml `ranking`: a floor per sector and per area, a cap per
sector x area cell, a cap on cross-industry. A use case with no source URL is never ranked.
`drop` retires a candidate; `hold` keeps a researched candidate out of the ranking until it is authored (a release
between authoring rounds, so the ranked library equals what is authored). `pin` (1.8.0) ranks a published use case
first, before the floors, so a later release's re-rank never silently takes a live use case off the website; pinned use
cases count towards the caps and the target, and a pin on a dropped, held or unknown slug is reported. In a merge the alias target stays the base
record on equal evidence (a higher-scoring alias source still becomes the base: rename it).
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _industry import Industry  # noqa: E402

DATE_RE = re.compile(r"\b(19|20)\d{2}\b")


def base(slug):
    return str(slug or "").strip().split("/")[-1]


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", str(s).lower()) if len(w) > 2 and w not in
            {"and", "the", "for", "with", "management", "monitoring", "data", "use", "case"}}


def jaccard(a, b):
    return len(a & b) / max(1, len(a | b))


def evidence(u, dead):
    """Evidence score: analyst rating x2 + dated drivers with live links (max 4) + live sources x0.5 (max 6)
    + 1 if proven + 0.5 per extra lane that found it."""
    drivers = [d for d in u.get("drivers", []) if isinstance(d, dict) and d.get("url") and d["url"] not in dead
               and DATE_RE.search(str(d.get("date", "")))]
    sources = {s for s in u.get("sources", []) if str(s).startswith("http") and s not in dead} | {d["url"] for d in drivers}
    agent = float(u.get("score", 3) or 3)
    return round(agent * 2 + min(len(drivers), 4) * 1.0 + min(len(sources), 6) * 0.5
                 + (1.0 if u.get("maturity") == "proven" else 0) + 0.5 * len(u.get("also_from_lanes", [])), 2)


def union_into(keep, other):
    keep.setdefault("also_from_lanes", []).append(other["lane"])
    keep.setdefault("merged_from", []).append(other.get("slug"))
    keep["sources"] = sorted(set(keep.get("sources", [])) | set(other.get("sources", [])))
    seen = {x.get("url") + "|" + x.get("what", "")[:40] for x in keep.get("drivers", [])}
    keep["drivers"] = keep.get("drivers", []) + [x for x in other.get("drivers", [])
                                                 if x.get("url") + "|" + x.get("what", "")[:40] not in seen]
    refs = {p.get("ref") for p in keep.get("data_products", [])}
    keep["data_products"] = keep.get("data_products", []) + [p for p in other.get("data_products", []) if p.get("ref") not in refs]
    keep["also_serves"] = sorted(set(keep.get("also_serves", [])) | set(other.get("also_serves", [])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--industry", required=True)
    ap.add_argument("--target", type=int, default=0)
    a = ap.parse_args()
    W = os.path.abspath(a.workdir)
    ind = Industry(a.industry)
    R = dict(ind.ranking)
    if a.target:
        R["target"] = a.target
    SEGMENTS, DOMAINS = ind.sector_ids, ind.area_ids
    FUNCTION_DOMAIN, LANE_SEG = ind.function_area(), ind.lane_default_segment()
    FMAP = ind.raw.get("function_map", {})  # lane function codes -> use-case function slugs (the repo folder)
    out_dir = os.path.join(W, "merged")
    os.makedirs(out_dir, exist_ok=True)
    known = {l.split("|")[0] for l in open(os.path.join(W, "products_index.txt")) if l.startswith("DP")}
    ex_path = os.path.join(W, "existing_slugs.txt")
    existing = {base(l): l.strip() for l in open(ex_path) if l.strip()} if os.path.exists(ex_path) else {}
    cur_path = os.path.join(W, "curation.json")
    cur = json.load(open(cur_path)) if os.path.exists(cur_path) else {}
    aliases, drops, classify, renames = cur.get("aliases", {}), cur.get("drop", {}), cur.get("classify", {}), cur.get("rename", {})
    holds = cur.get("hold", {})  # researched but not authored yet: excluded from the ranking, kept in candidates
    pins = cur.get("pin", {})  # published use cases a re-rank must keep (taken first; they count towards caps and target)
    sc_path = os.path.join(out_dir, "sourcecheck.json")
    dead = set()
    lanes_mtime = max((os.path.getmtime(f) for f in glob.glob(os.path.join(W, "out", "*.json"))), default=0)
    if not os.path.exists(sc_path):
        print("WARNING: no merged/sourcecheck.json: run check_sources.py after the last lane lands, then merge again", file=sys.stderr)
    elif os.path.getmtime(sc_path) < lanes_mtime:
        print("WARNING: merged/sourcecheck.json is older than a lane file: re-run check_sources.py, then merge again", file=sys.stderr)
    if os.path.exists(sc_path):
        dead = {u for u, m in json.load(open(sc_path)).get("urls", {}).items() if m.get("status") == "dead"}

    validation, raw, gaps = {}, [], []
    for f in sorted(glob.glob(os.path.join(W, "out", "*.json"))):
        lane = os.path.basename(f)[:-5]
        probs = []
        try:
            d = json.load(open(f))
        except Exception as e:  # noqa: BLE001
            validation[lane] = [f"invalid JSON: {e}"]
            continue
        ucs = d.get("use_cases", [])
        if not ucs:
            probs.append("no use_cases")
        for u in ucs:
            u = dict(u)
            u["lane"] = lane
            u["lane_slug"] = u.get("slug")
            u["function"] = FMAP.get(u.get("function"), u.get("function"))
            u["slug"] = base(u.get("slug"))
            bad = [p.get("ref") for p in u.get("data_products", []) if p.get("ref") not in known]
            if bad:
                probs.append(f"{u['slug']}: unknown DP ids {bad} (removed)")
                u["data_products"] = [p for p in u.get("data_products", []) if p.get("ref") in known]
            nodate = [x.get("what", "?")[:40] for x in u.get("drivers", []) if not (x.get("url") and x.get("date"))]
            if nodate:
                probs.append(f"{u['slug']}: drivers without url or date {nodate}")
            deadhere = [x.get("url") for x in u.get("drivers", []) if x.get("url") in dead] + [s for s in u.get("sources", []) if s in dead]
            if deadhere:
                probs.append(f"{u['slug']}: dead links {deadhere}")
            if not any(str(s).startswith("http") for s in u.get("sources", [])) and not any(x.get("url") for x in u.get("drivers", [])):
                probs.append(f"{u['slug']}: NO SOURCE - excluded from ranking")
                u["_excluded"] = "no source"
            raw.append(u)
        for g in d.get("could_not_verify", []):
            gaps.append({"lane": lane, "note": g})
        validation[lane] = probs

    for u in raw:
        u["evidence"] = evidence(u, dead)
    raw.sort(key=lambda u: (-u["evidence"], u["slug"] in aliases))  # on a tie the alias target is the base record
    kept, by_slug = [], {}
    for u in raw:
        target = aliases.get(u["slug"], u["slug"])
        twin = by_slug.get(target)
        if twin is None and target == u["slug"]:
            t = tokens(u.get("name", ""))
            twin = next((k for k in kept if jaccard(t, tokens(k.get("name", ""))) >= 0.6), None)
        if twin is not None:
            union_into(twin, u)
            continue
        if target != u["slug"]:
            u.setdefault("merged_from", []).append(u["slug"])
            u["slug"] = target
        kept.append(u)
        by_slug[u["slug"]] = u

    for u in kept:
        s = u["slug"]
        if s in renames:
            u["name"] = renames[s]
        text = f"{u.get('name', '')} {u.get('problem', '')}".lower()
        if s in classify:
            seg, dom, also = classify[s]
            u.update(segment=seg, domain=dom, also_serves=sorted(set(also) - {seg}), classified_by="curated")
        elif u.get("segment") in SEGMENTS and u.get("domain") in DOMAINS:
            u["classified_by"] = "lane"
            u["also_serves"] = sorted({x for x in u.get("also_serves", []) if x in SEGMENTS} - {u["segment"]})
        else:
            seg_hint = next((sg for pat, sg in ind.segment_hints if re.search(pat, text)), None)
            dom_hint = next((dm for pat, dm in ind.area_hints if re.search(pat, text)), None)
            u["segment"] = u.get("segment") if u.get("segment") in SEGMENTS else (seg_hint or LANE_SEG.get(u["lane"], "cross-industry"))
            u["domain"] = u.get("domain") if u.get("domain") in DOMAINS else (dom_hint or FUNCTION_DOMAIN.get(u.get("function"), DOMAINS[0]))
            u["classified_by"] = "heuristic" if (seg_hint or dom_hint) else "unreviewed"
        if s in drops:
            u["_excluded"] = "dropped: " + drops[s]
        elif s in holds:
            u["_excluded"] = "held: " + holds[s]
        u["in_existing_library"] = s in existing
        u["repo_path"] = existing.get(s) or f"{u.get('function', 'general')}/{s}"
        u["evidence"] = evidence(u, dead)

    eligible = sorted([u for u in kept if not u.get("_excluded")], key=lambda u: (-u["evidence"], not u["in_existing_library"], u["slug"]))
    chosen, cell, seg_n, dom_n = [], collections.Counter(), collections.Counter(), collections.Counter()

    def take(u, why):
        chosen.append(u)
        u["selected_by"] = why
        cell[(u["segment"], u["domain"])] += 1
        seg_n[u["segment"]] += 1
        dom_n[u["domain"]] += 1

    def fits(u):
        return (u not in chosen and cell[(u["segment"], u["domain"])] < R["cell_cap"]
                and (u["segment"] != "cross-industry" or seg_n["cross-industry"] < R["cross_cap"]))

    for u in eligible:
        if u["slug"] in pins:
            take(u, "pinned: " + pins[u["slug"]])
    unpinned = sorted(set(pins) - {u["slug"] for u in chosen})
    floors = {s["id"]: s.get("floor", R["segment_floor"]) for s in ind.sectors if s["id"] != "cross-industry"}
    for seg in SEGMENTS:
        if seg == "cross-industry":
            continue
        for u in [x for x in eligible if x["segment"] == seg][:floors.get(seg, R["segment_floor"])]:
            if fits(u):
                take(u, "business-type floor")
    for dom in DOMAINS:
        for u in [x for x in eligible if x["domain"] == dom]:
            if dom_n[dom] >= R["domain_floor"]:
                break
            if fits(u):
                take(u, "domain floor")
    for u in eligible:
        if len(chosen) >= R["target"]:
            break
        if fits(u):
            take(u, "evidence")
    chosen = sorted(chosen, key=lambda u: (-u["evidence"], u["slug"]))
    for i, u in enumerate(chosen, 1):
        u["rank"] = i

    matrix = {s: dict(collections.Counter(u["domain"] for u in chosen if u["segment"] == s)) for s in SEGMENTS}
    serves = {s: dict(collections.Counter(u["domain"] for u in chosen if s in u.get("also_serves", []))) for s in SEGMENTS}
    json.dump(validation, open(os.path.join(out_dir, "validation.json"), "w"), indent=1)
    json.dump(kept, open(os.path.join(out_dir, "candidates.json"), "w"), indent=1)
    json.dump(chosen, open(os.path.join(out_dir, "top100.json"), "w"), indent=1)
    json.dump({"primary": matrix, "also_serves": serves}, open(os.path.join(out_dir, "matrix.json"), "w"), indent=1)
    json.dump(gaps, open(os.path.join(out_dir, "gaps.json"), "w"), indent=1)

    lanes = sorted({u["lane"] for u in raw})
    print(f"lanes {len(lanes)}: {', '.join(lanes)}")
    print(f"candidates {len(raw)} -> {len(kept)} after merge; excluded {sum(1 for u in kept if u.get('_excluded'))}"
          f" (dropped {sum(1 for u in kept if u['slug'] in drops)}, held {sum(1 for u in kept if u['slug'] in holds and u['slug'] not in drops)}); ranked {len(chosen)}")
    if pins:
        print(f"pinned {len(pins) - len(unpinned)} of {len(pins)}" + (f"; NOT RANKED (dropped, held or unknown): {', '.join(unpinned)}" if unpinned else ""))
    print("classified: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(u['classified_by'] for u in kept).items()))
    print("problems: " + (", ".join(f"{k} {len(v)}" for k, v in validation.items() if v) or "none"))
    print("by sector: " + ", ".join(f"{s} {seg_n[s]}" for s in SEGMENTS))
    print("by area: " + ", ".join(f"{d} {dom_n[d]}" for d in DOMAINS))
    print(f"existing-library slugs ranked: {sum(1 for u in chosen if u['in_existing_library'])} of {len(existing)}")
    thin = [s for s in SEGMENTS if s != "cross-industry" and seg_n[s] < floors.get(s, R['segment_floor'])] + [d for d in DOMAINS if dom_n[d] < R["domain_floor"]]
    if thin:
        print("BELOW FLOOR: " + ", ".join(thin))
    unrev = [u["slug"] for u in kept if u["classified_by"] in ("heuristic", "unreviewed")]
    if unrev:
        print(f"NOT YET CURATED ({len(unrev)}): add them to curation.json classify: " + ", ".join(unrev[:12]) + (" ..." if len(unrev) > 12 else ""))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Compile every industry pack into the website's per-industry JSON (site contract v1).

The fluidfabric.eu industry library (/consulting/phoenix/industry-models/) renders only from these files. Each pack's
industry.yaml `site` block decides what is published and how (status, copy, featured deep dives, regulations, papers);
site/teasers.yaml holds the tiles of industries that have no pack yet.

    python tools/site_export/build_site_bundle.py --out dist/site --mode production
    python tools/site_export/build_site_bundle.py --out dist/site-preview --mode preview

Output, one folder per industry under OUT/data/industries/:
    index.json                                  the registry: tiles, status, order, counts and a hash per file
    <id>/industry.json                          copy, search titles, tiers, sectors, domains, areas, featured, papers
    <id>/products.json  <id>/usecases.json      the product map and the ranked use cases
    <id>/regulations.json  <id>/gaps.json       regulations with evidence templates; the public gap register
    <id>/deepdive/<DP>.json                     one file per featured product

Status: hidden (nothing leaves the repository), teaser (a tile), preview (all files, shown only on branch previews; a
tile on production only if a badge is set), live (all files on production). Going live needs a maintainer.
Group: vertical (an industry; the default) or horizontal (a capability such as CVM and Marketing that runs across
industries: its sectors are a universal core plus industry overlays). A horizontal's products also carry their kind
(anchor, core or overlay) and scope (universal or a sector id), from the contract labels product-kind and industry-scope.
A horizontal's industry.json also carries lifecycleView (site.lifecycle_view, true by default): false keeps its library to
the Core and Rings landing, with no customer lifecycle ring view. A vertical carries no lifecycleView.
The product, use-case, sector and deep-dive logic is a port of the website's former library builder (in the website repository);
legacy_view() rebuilds that script's single file, so parity_fs.py can prove nothing was lost.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_VERSION = "1.0"
U = object()  # JavaScript `undefined`: JSON.stringify drops the key, so clean() does too
TIER = {"bronze": "S", "silver": "A", "gold": "C"}
TIER_META = {"S": ("SDP", "Source-aligned data product", "Bronze", "bronze"),
             "A": ("ADP", "Aggregate data product", "Silver", "silver"),
             "C": ("CDP", "Consumer-aligned data product", "Gold", "gold")}
OLD_STATUS = {"in-progress": "teaser", "building": "teaser", "request": "teaser"}
GROUPS = ("vertical", "horizontal")
KINDS = ("anchor", "core", "overlay")
OVERRIDABLE = ("hidden", "teaser", "preview")  # --status-override never makes anything live
BADGE_TO_LEGACY = {"In progress": "in-progress", "Under construction": "building", "On request": "request"}
COPY_KEYS = {  # industry.yaml site.copy (snake case) -> industry.json copy (camel case)
    "notice": "notice", "search_hint": "searchHint", "deep_dive_label": "deepDiveLabel", "deep_dive_short": "deepDiveShort",
    "deep_dive_feature": "deepDiveFeature", "deep_dive_stat": "deepDiveStat", "deep_dive_self": "deepDiveSelf",
    "deep_dive_icon": "deepDiveIcon", "ladder_note": "ladderNote", "reads_line": "readsLine", "dd_cta_lead": "ddCtaLead",
    "uc_cta_lead": "ucCtaLead", "reference_institution": "referenceInstitution", "residency_label": "residencyLabel",
    "model_paper": "modelPaper", "model_paper_label": "modelPaperLabel", "compliance_paper": "compliancePaper",
    "compliance_paper_label": "compliancePaperLabel", "compliance_lead": "complianceLead",
}


# ── JavaScript semantics the port needs ────────────────────────────────────────────────────────────────────────────
def get(d, *keys):
    """d?.a?.b: U when a step is missing or null; a null at the last step stays null."""
    cur = d
    for k in keys:
        if cur is None or cur is U or not isinstance(cur, dict) or k not in cur:
            return U
        cur = cur[k]
    return cur


def nz(*vals):
    """a ?? b ?? c"""
    for v in vals[:-1]:
        if v is not U and v is not None:
            return v
    return vals[-1]


def truthy(v) -> bool:
    return v is not U and bool(v)


def arr(v) -> list:
    return v if isinstance(v, list) else []


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items() if v is not U}
    if isinstance(o, list):
        return [None if v is U else clean(v) for v in o]
    return o


def first_sentences(s, mx: int = 230) -> str:
    """Port of firstSentences() in the website's former library builder (in the website repository)."""
    t = re.sub(r"\s+", " ", "" if s in (None, U) else str(s)).strip()
    if len(t) <= mx:
        return t
    cut = t[:mx]
    end = max(cut.rfind(". "), cut.rfind("; "))
    return (cut[: end + 1] if end > 80 else re.sub(r"\s+\S*$", "", cut) + "…").strip()


def rename(o, mapping: dict):
    if o is U or not isinstance(o, dict):
        return o
    return {mapping.get(k, k): v for k, v in o.items()}


def fill(template, stats: dict):
    return template.format(**stats) if isinstance(template, str) else template


# ── Configuration ──────────────────────────────────────────────────────────────────────────────────────────────────
def config_path(repo: Path, pack: str) -> Path | None:
    for cand in (repo / pack / "industry.yaml", repo / "workbench" / pack / "industry.yaml"):
        if cand.exists():
            return cand
    return None


def load_config(repo: Path, pack: str) -> dict | None:
    path = config_path(repo, pack)
    if not path:
        return None
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    site = cfg.get("site") or {}
    site["status"] = OLD_STATUS.get(site.get("status"), site.get("status") or "hidden")
    cfg["site"] = site
    return cfg


def group_of(site: dict, where: str) -> str:
    g = site.get("group") or "vertical"
    if g not in GROUPS:
        raise SystemExit(f"{where}: site.group is {g!r}; it must be one of {list(GROUPS)}")
    return g


def lifecycle_view_of(site: dict, group: str, where: str):
    """site.lifecycle_view: whether a horizontal's library offers the customer lifecycle ring view (#<id>--lifecycle) beside
    its Core and Rings landing. True unless the pack says false; a vertical has no such view, so it carries nothing (U)."""
    v = site.get("lifecycle_view", U)
    if group != "horizontal":
        if v is not U:
            raise SystemExit(f"{where}: site.lifecycle_view applies to horizontals only; this pack's group is {group!r}")
        return U
    if v is U:
        return True
    if not isinstance(v, bool):
        raise SystemExit(f"{where}: site.lifecycle_view is {v!r}; it must be true or false")
    return v


def contract_labels(path: Path) -> dict:
    """A contract's top-level labels block, read on its own (loading every contract in full is slow)."""
    m = re.search(r"^labels:[ \t]*\n((?:[ \t]+\S.*\n|[ \t]*\n)*)", path.read_text(encoding="utf-8"), re.M)
    return ((yaml.safe_load("labels:\n" + m.group(1)) or {}).get("labels") or {}) if m else {}


def packs(repo: Path) -> list[str]:
    return sorted(p.name for p in repo.iterdir() if (p / "pack.catalogue.json").exists() and (p / "pack.yaml").exists())


def blocked(g: dict):
    """Top-100 use cases a gap holds back: the older register stores a count, the current one the list."""
    return nz(g.get("top100_blocked", U), len(g["top100"]) if isinstance(g.get("top100"), list) else None)


def regulations(site: dict) -> list[dict]:
    """site.regulations: canon ids (strings or {id, canon: true, scope, evidence: {ref: template}}) or the industry's own
    regulations ({id, short, scope, asks: [{ref, ask, status, evidence}]})."""
    out = []
    for r in site.get("regulations") or []:
        if isinstance(r, str):
            out.append({"id": r, "canon": True, "asks": []})
            continue
        item = {"id": r["id"], "canon": bool(r.get("canon")), "short": r.get("short", U), "scope": r.get("scope", U)}
        if item["canon"]:
            item["asks"] = [{"ref": ref, "evidence": text} for ref, text in (r.get("evidence") or {}).items()]
        else:
            item["asks"] = [{"ref": a["ref"], "ask": a["ask"], "status": a["status"], "evidence": a["evidence"]} for a in r.get("asks") or []]
        out.append(item)
    return out


# ── One industry ───────────────────────────────────────────────────────────────────────────────────────────────────
def moved_use_cases(repo: Path, lib_dir: Path, live: set[str]) -> dict:
    """Retired use cases and their new homes (use-case-research/moved.json: {"moved": {slug: "pack/slug"}}), so that an
    old link to a merged use case opens the one that took its place. The new home may be in another pack."""
    f = lib_dir / "moved.json"
    if not f.exists():
        return {}
    out = {}
    for slug, home in sorted(json.loads(f.read_text(encoding="utf-8"))["moved"].items()):
        pack, new = home.split("/")
        if slug in live:
            raise SystemExit(f"{f}: {slug} is still live, so it cannot have moved")
        if not list((repo / pack / "use-cases").glob(f"*/{new}.usecase.yaml")):
            raise SystemExit(f"{f}: {slug} moved to {home}, which does not exist")
        out[slug] = {"industry": load_config(repo, pack)["site"]["industry_id"], "slug": new}
    return out


def compile_industry(repo: Path, pack: str, cfg: dict, lib_dir: Path | None = None) -> dict:
    site = cfg["site"]
    ind = site["industry_id"]
    cat = json.loads((repo / pack / "pack.catalogue.json").read_text(encoding="utf-8"))["products"]
    index = next(p for p in json.loads((repo / "pack-index.json").read_text(encoding="utf-8"))["packs"] if p["name"] == pack)
    lib_dir = lib_dir or (repo / pack / "use-case-research")
    lib = json.loads((lib_dir / "library.json").read_text(encoding="utf-8"))
    gap_file = next(f for f in (lib_dir / "gap-register.json", lib_dir / "gap_register.json") if f.exists())
    gaps = json.loads(gap_file.read_text(encoding="utf-8"))
    gaps = gaps.get("gaps", gaps) if isinstance(gaps, dict) else gaps
    currency = cfg.get("currency") or lib.get("currency")
    if not currency:
        raise SystemExit(f"{pack}: no currency in industry.yaml or the use-case library")

    group = group_of(site, pack)
    lifecycle_view = lifecycle_view_of(site, group, pack)
    sector_ids = {s["id"] for s in cfg["sectors"]}
    dcfg = sorted(cfg["domains"], key=lambda d: d.get("order", 999))
    link_of = {d["title"]: d.get("link_id") or d["id"] for d in dcfg}
    order = [link_of[d["title"]] for d in dcfg]

    products: dict = {}
    for p in cat:
        if p["domain"] not in link_of:
            raise SystemExit(f"{pack}: {p['id']} names domain {p['domain']!r}, which industry.yaml does not list")
        up, dn = arr(p.get("upstream")), arr(p.get("downstream"))
        products[p["id"]] = {
            "name": p["name"], "tier": TIER[p["layer"]], "domain": link_of[p["domain"]],
            "subdomain": p["subdomain"] if "subdomain" in p else U,
            "summary": first_sentences(p.get("summary") or p.get("description"), 190),
            "upstream": up[:10], "upstreamCount": len(up), "downstream": dn[:10], "downstreamCount": len(dn),
            "useCases": [], "refresh": p["refresh"] if "refresh" in p else U,
            "classification": p["classification"] if "classification" in p else U,
        }
        if group == "horizontal":  # anchor, core or overlay, and the industry it belongs to (or universal)
            labels = contract_labels(repo / p["contract"]["path"])
            kind, scope = labels.get("product-kind", U), labels.get("industry-scope", U)
            if kind is not U and kind not in KINDS:
                raise SystemExit(f"{pack}: {p['id']} has product-kind {kind!r}; it must be one of {list(KINDS)}")
            if scope is not U and scope != "universal" and scope not in sector_ids:
                raise SystemExit(f"{pack}: {p['id']} has industry-scope {scope!r}, which is neither universal nor a sector")
            products[p["id"]]["kind"], products[p["id"]]["scope"] = kind, scope

    domains = []
    for d in dcfg:
        lid = link_of[d["title"]]
        ids = [i for i, x in products.items() if x["domain"] == lid]
        subs: dict = {}
        for i in ids:
            subs.setdefault(products[i]["subdomain"], []).append(i)
        count = {"S": 0, "A": 0, "C": 0}
        for i in ids:
            count[products[i]["tier"]] += 1
        domains.append({
            "id": lid, "name": d["title"], "short": d.get("short", U), "icon": d.get("icon", U), "summary": d.get("summary", U),
            "products": count, "total": len(ids),
            "subdomains": [{"name": n, "products": sorted(lst)} for n, lst in sorted(subs.items(), key=lambda kv: -len(kv[1]))],
        })

    illustrative = {u["slug"]: u.get("illustrative") for u in index.get("useCases") or []}
    use_cases = []
    for u in lib["use_cases"]:
        dps = [{"id": x["id"], "role": x["role"] if "role" in x else U} for x in u["dps"] if x["id"] in products]
        missing = sum(1 for x in u["dps"] if x["id"] not in products)
        for x in dps:
            products[x["id"]]["useCases"].append(u["slug"])
        v = illustrative.get(u["slug"])
        use_cases.append({
            "slug": u["slug"], "name": u["name"], "rank": u["rank"], "tier": u["tier"], "sector": u["segment"],
            "also": nz(u.get("also", U), []), "area": u["domain"], "sponsor": u.get("sponsor", U), "maturity": u.get("maturity", U),
            "problem": first_sentences(u.get("problem"), 260), "value": first_sentences(u.get("value"), 260),
            "products": dps, "missingProducts": missing, "gaps": nz(u.get("gaps", U), []),
            "worth": {"low": v.get("low", U), "likely": v.get("mostLikely", U), "high": v.get("high", U), "currency": currency} if v else None,
        })

    gap_by_id = {g["id"]: g for g in gaps}
    sectors = []
    for s in cfg["sectors"]:
        sid = s["id"]
        primary = [u["slug"] for u in use_cases if u["sector"] == sid]
        also = [u["slug"] for u in use_cases if u["sector"] != sid and sid in u["also"]]
        every = set(primary) | set(also)
        dp_order: list = []
        seen: set = set()
        for u in use_cases:
            if u["slug"] in every:
                for x in u["products"]:
                    if x["id"] not in seen:
                        seen.add(x["id"])
                        dp_order.append(x["id"])
        by_dom: dict = {}
        for i in dp_order:
            b = by_dom.setdefault(products[i]["domain"], {"S": 0, "A": 0, "C": 0, "ids": []})
            b[products[i]["tier"]] += 1
            b["ids"].append(i)
        rows = [{"domain": dom, "S": by_dom[dom]["S"], "A": by_dom[dom]["A"], "C": by_dom[dom]["C"], "products": sorted(by_dom[dom]["ids"])}
                for dom in order if dom in by_dom]  # the old script iterated integer keys in ascending order
        rows.sort(key=lambda r: -len(r["products"]))
        g = gap_by_id.get(s.get("gap")) if s.get("gap") else None
        if s.get("gap") and not g:
            raise SystemExit(f"{pack}: sector {sid} names gap {s['gap']}, which the gap register does not have")
        segment = (lib.get("segments") or {}).get(sid) or [s.get("name"), s.get("short")]
        sectors.append({
            "id": sid, "name": s.get("name") or segment[0], "short": s.get("short") or segment[1], "icon": s.get("icon", U),
            "useCases": {"primary": primary, "also": also}, "products": len(dp_order), "domains": rows,
            "gap": {"id": g["id"], "text": first_sentences(g.get("gap"), 240), "blocked": blocked(g)} if g else None,
        })

    stats = {"name": site["name"], "products": len(cat), "domains": len(domains), "sectors": len(sectors), "useCases": len(use_cases)}
    featured = list((site.get("featured") or {}).get("deep_dives") or ([site["deep_dive_product"]] if site.get("deep_dive_product") else []))
    deep_dives = {pid: deep_dive(repo, pack, cat, pid) for pid in featured}

    cited = sorted({gid for u in use_cases for gid in u["gaps"]} | {s.get("gap") for s in cfg["sectors"] if s.get("gap")})
    public_gaps = [{"id": g["id"], "theme": g.get("theme", U), "gap": first_sentences(g.get("gap"), 240),
                    "status": g.get("status", U), "blocked": blocked(g)} for g in gaps if g["id"] in cited]

    regs = regulations(site)
    copy = {COPY_KEYS[k]: v for k, v in (site.get("copy") or {}).items() if k in COPY_KEYS}
    unknown_copy = sorted(set(site.get("copy") or {}) - set(COPY_KEYS))
    if unknown_copy:
        raise SystemExit(f"{pack}: site.copy has keys the website does not read: {unknown_copy}")
    industry = {
        "schemaVersion": SCHEMA_VERSION, "id": ind, "name": site["name"], "group": group, "lifecycleView": lifecycle_view, "currency": currency,
        "seo": {k: fill(v, stats) for k, v in (site.get("seo") or {}).items()},
        "copy": copy,
        "tiers": {t: {"abbr": a, "name": n, "medal": m, "count": sum(1 for p in cat if p["layer"] == layer)}
                  for t, (a, n, m, layer) in TIER_META.items()},
        "sectors": sectors, "domains": domains,
        "areas": [{"id": a["id"], "label": a.get("label", U), "short": a.get("short", U), "abbr": a.get("abbr", U)} for a in cfg.get("areas") or []],
        "featured": {"deepDives": featured},
        "regulations": [r["id"] for r in regs],
        "papers": list(site.get("papers") or []),
        "movedUseCases": moved_use_cases(repo, lib_dir, {u["slug"] for u in use_cases}) or U,
        "source": {"pack": pack, "useCaseLibrary": site.get("use_case_library_label") or f"{site['name']} use-case library ({lib.get('generated', 'undated')})"},
    }
    files = {
        "industry.json": industry,
        "products.json": {"schemaVersion": SCHEMA_VERSION, "industry": ind, "products": products},
        "usecases.json": {"schemaVersion": SCHEMA_VERSION, "industry": ind, "useCases": use_cases},
        "regulations.json": {"schemaVersion": SCHEMA_VERSION, "industry": ind, "regulations": regs},
        "gaps.json": {"schemaVersion": SCHEMA_VERSION, "industry": ind, "gaps": public_gaps},
    }
    for pid, dd in deep_dives.items():
        files[f"deepdive/{pid}.json"] = {"schemaVersion": SCHEMA_VERSION, "industry": ind, **dd}
    entry = {"id": ind, "slug": site.get("slug", U), "name": site["name"], "group": group, "status": site["status"], "badge": site.get("badge", U),
             "order": site.get("order", 99), "icon": site.get("icon", U), "line": site.get("line", U),
             "stats": {k: v for k, v in stats.items() if k != "name"}}
    return {"entry": clean(entry), "files": {k: clean(v) for k, v in files.items()}}


# ── Deep dive: a port of the former DP512 block, for any featured product ─────────────────────────────────────────
COL = {"n": "name", "req": "required", "d": "description", "s": "sensitivity"}
RESTRICT = {"cols": "columns"}
MASK = {"col": "column"}
GRANT = {"perms": "permissions", "needs": "requires"}
SEV = {"sev": "severity"}
DQ = {"sev": "severity", "d": "description"}
SEM = {"n": "name", "d": "description"}
GATEWAY = re.compile(r"(^|[:-])ai-agent-gateway$")  # the principal AI agents read through (group: or serviceaccount:)


def restricted_columns(ex: dict) -> list:
    """Columns that policy.authz.columnRestrictions keeps to named readers: those an allow rule lists (only the named
    principals may read them), a deny rule withholds from the AI agent gateway, or a deny labelled
    rule: named-readers-only (forge_policy.py's form of an allow list, Forge 0.27.0; it covers tier-none products). fluid apply enforces both as column
    grants (FLUID 0.7.6), so such a field is protected without masking (which would hide it from the readers who need it).
    In the contract's column order."""
    rules = arr(nz(get(ex, "policy", "authz", "columnRestrictions"), []))
    covered = {c for r in rules if r.get("access") == "allow"
               or (r.get("access") == "deny" and (GATEWAY.search(str(r.get("principal", "")))
                                                  or (r.get("labels") or {}).get("rule") == "named-readers-only"))
               for c in arr(r.get("columns"))}
    return [c["name"] for c in arr(get(ex, "contract", "schema")) if c["name"] in covered and not c["name"].startswith("_")]


def masked_columns(ex: dict) -> list:
    """Masked columns: policy.privacy.masking (masked at landing) and, since the Forge 0.27.0 rules (skill 1.9.1),
    columnRestrictions `access: mask` (a Unity Catalog column mask; `how` is the mask rule). One entry per column."""
    out, seen = [], set()
    for m in arr(nz(get(ex, "policy", "privacy", "masking"), [])):
        if m.get("column") not in seen:
            seen.add(m.get("column"))
            out.append({"col": m.get("column", U), "how": m.get("strategy", U)})
    for r in arr(nz(get(ex, "policy", "authz", "columnRestrictions"), [])):
        if r.get("access") == "mask":
            for c in arr(r.get("columns")):
                if c not in seen:
                    seen.add(c)
                    out.append({"col": c, "how": r.get("mask", U)})
    return out


def deep_dive(repo: Path, pack: str, cat: list, pid: str) -> dict:
    by_expose = {re.sub(r"_v\d+$", "", x["contractId"].split(".")[-1]): x["id"] for x in cat}
    p = next(x for x in cat if x["id"] == pid)
    y = yaml.safe_load((repo / p["contract"]["path"]).read_text(encoding="utf-8"))
    ex = y["exposes"][0]
    sem = nz(ex.get("semantics", U), {})
    short = lambda s, n=150: first_sentences(s, n)  # noqa: E731
    refresh = p.get("refresh")
    alts = [re.escape(pack), "bronze", "silver", "gold", "class-"] + ([re.escape(refresh) + "$"] if refresh else [])
    drop = re.compile("^(" + "|".join(alts) + ")")
    agent = get(ex, "policy", "agentPolicy")
    sov = get(y, "sovereignty")
    evo = get(y, "schemaEvolution")

    def tag(c):
        st = c.get("semanticType", U)
        if isinstance(st, list):
            return st[0] if st else U
        if truthy(st):
            return st
        tags = c.get("tags", U)
        return (tags[0] if tags else U) if isinstance(tags, list) else ""

    return {
        "id": pid, "name": y["name"], "contractId": y["id"], "version": ex.get("version", U), "lifecycle": get(ex, "lifecycle", "state"),
        "description": re.sub(r"\s+", " ", y["description"]),
        "grain": p.get("grain", U),
        "capability": get(y, "metadata", "businessContext", "businessCapability"),
        "valueStream": get(y, "metadata", "businessContext", "valueStream"),
        "businessValue": get(y, "labels", "business-value"), "criticality": get(y, "labels", "criticality"),
        "owner": {"team": get(y, "metadata", "owner", "team"), "slack": get(y, "metadata", "owner", "slack"), "oncall": get(y, "metadata", "owner", "oncall")},
        "standards": p.get("standards", U),
        "tags": [t for t in arr(ex.get("tags")) if not drop.search(t)],
        "platform": get(ex, "binding", "platform"), "refresh": p.get("refresh", U), "classification": p.get("classification", U),
        "retention": get(y, "labels", "retention"),
        "qos": ex.get("qos", U),
        "readers": nz(get(ex, "policy", "authz", "readers"), []),
        "columnRestrictions": [rename({"who": r.get("principal", U), "cols": r.get("columns", U), "access": r.get("access", U)}, RESTRICT)
                               for r in arr(nz(get(ex, "policy", "authz", "columnRestrictions"), []))],
        "conditions": list(dict.fromkeys(c for g in arr(nz(get(y, "accessPolicy", "grants"), [])) for c in arr(nz(get(g, "conditions", "requires"), [])))),
        "columns": [rename({"n": c["name"], "type": c.get("type", U), "req": truthy(c.get("required", U)), "d": short(c.get("description"), 140),
                            "tag": tag(c), "s": nz(c.get("sensitivity", U), "none")}, COL)
                    for c in arr(get(ex, "contract", "schema")) if not c["name"].startswith("_")],
        "compliance": {
            "authn": nz(get(ex, "policy", "authn"), None),
            "writers": nz(get(ex, "policy", "authz", "writers"), []),
            "masking": [rename(m, MASK) for m in masked_columns(ex)],
            "restricted": restricted_columns(ex),
            "grants": [rename({"who": g.get("principal", U), "perms": g.get("permissions", U), "needs": nz(get(g, "conditions", "requires"), [])}, GRANT)
                       for g in arr(nz(get(y, "accessPolicy", "grants"), []))],
            "sovereignty": {
                "jurisdiction": sov.get("jurisdiction", U), "allowed": nz(sov.get("allowedRegions", U), []), "denied": nz(sov.get("deniedRegions", U), []),
                "residency": truthy(sov.get("dataResidency", U)), "crossBorder": truthy(sov.get("crossBorderTransfer", U)),
                "enforcement": sov.get("enforcementMode", U), "frameworks": nz(sov.get("regulatoryFramework", U), []),
                "scope": nz(get(sov, "labels", "regulatory-scope"), ""),
            } if truthy(sov) else None,
            "region": nz(get(ex, "binding", "location", "region"), None),
            "agent": {
                "models": nz(agent.get("allowedModels", U), []), "allow": nz(agent.get("allowedUseCases", U), []), "deny": nz(agent.get("deniedUseCases", U), []),
                "canStore": truthy(agent.get("canStore", U)), "audit": truthy(agent.get("auditRequired", U)),
                "humanReview": get(agent, "labels", "human-review") == "required", "tier": nz(get(agent, "labels", "ai-access-tier"), ""),
                "purpose": re.sub(r"\s+", " ", nz(agent.get("purposeLimitation", U), "")).strip(),
            } if truthy(agent) else None,
            "change": {
                "strategy": evo.get("strategy", U), "compat": evo.get("compatibility", U), "windowDays": get(evo, "changePolicy", "changeWindowDays"),
                "approval": truthy(get(evo, "changePolicy", "approvalRequired")), "approvers": nz(get(evo, "changePolicy", "approvers"), []),
                "notice": nz(get(y, "lifecycle", "deprecationPolicy", "noticePeriod"), None),
            } if truthy(evo) else None,
            "alerts": [rename({"type": b.get("type", U), "sev": b.get("severity", U)}, SEV) for b in arr(nz(get(ex, "observability", "onBreach"), []))],
        },
        "dq": [rename({"type": r.get("type", U), "sev": r.get("severity", U), "d": short(r.get("description"), 120)}, DQ) for r in arr(get(ex, "contract", "dq", "rules"))],
        "semantics": {
            "entities": [rename({"n": e.get("name", U), "type": e.get("type", U), "d": short(e.get("description"), 120)}, SEM) for e in arr(sem.get("entities"))],
            "dimensions": [rename({"n": e.get("name", U), "type": e.get("type", U), "d": short(e.get("description"), 120)}, SEM) for e in arr(sem.get("dimensions"))],
            "measures": [rename({"n": e.get("name", U), "d": short(e.get("description"), 120)}, SEM) for e in arr(nz(sem.get("measures", U), sem.get("metrics", U), []))],
        },
        "upstream": [u for u in ({"id": by_expose.get(c.get("exposeId")), "purpose": short(c.get("purpose"), 140)} for c in arr(nz(y.get("consumes", U), []))) if u["id"]],
        "downstream": nz(p.get("downstream", U), []),
    }


# ── The former single file, rebuilt from compiled files (for parity_fs.py) ────────────────────────────────────────
def inv(m: dict) -> dict:
    return {v: k for k, v in m.items()}


def legacy_view(registry: list, files: dict, commit: str, generated: str) -> dict:
    ind = files["industry.json"]
    pos = {d["id"]: i for i, d in enumerate(ind["domains"])}
    prods = files["products.json"]["products"]
    products = {i: clean({"n": p["name"], "t": p["tier"], "d": pos[p["domain"]], "sd": p.get("subdomain", U), "s": p["summary"],
                          "up": p["upstream"], "dn": p["downstream"], "nu": p["upstreamCount"], "nd": p["downstreamCount"],
                          "uc": p["useCases"], "r": p.get("refresh", U), "c": p.get("classification", U)}) for i, p in prods.items()}
    domains = [clean({"id": d["id"], "name": d["name"], "short": d.get("short", U), "icon": d.get("icon", U), "summary": d.get("summary", U),
                      "count": d["products"], "total": d["total"], "subdomains": [{"n": s["name"], "ids": s["products"]} for s in d["subdomains"]]})
               for d in ind["domains"]]
    use_cases = [clean({"slug": u["slug"], "name": u["name"], "rank": u["rank"], "tier": u["tier"], "sector": u["sector"], "also": u["also"],
                        "area": u["area"], "sponsor": u.get("sponsor", U), "maturity": u.get("maturity", U), "problem": u["problem"], "value": u["value"],
                        "dps": [clean({"id": x["id"], "role": x.get("role", U)}) for x in u["products"]], "missing": u["missingProducts"], "gaps": u["gaps"],
                        "worth": {k: u["worth"][k] for k in ("low", "likely", "high") if k in u["worth"]} if u.get("worth") else None})
                 for u in files["usecases.json"]["useCases"]]
    sectors = [{"id": s["id"], "name": s["name"], "short": s["short"], "icon": s["icon"], "primary": s["useCases"]["primary"], "also": s["useCases"]["also"],
                "products": s["products"], "domains": [{"d": pos[r["domain"]], "S": r["S"], "A": r["A"], "C": r["C"], "ids": r["products"]} for r in s["domains"]],
                "gap": s["gap"]} for s in ind["sectors"]]
    industries = []
    for e in registry:
        if e["status"] == "live":
            industries.append({"id": e["id"], "name": e["name"], "status": "live", "icon": e["icon"], "line": e["line"], "stats": e["stats"]})
        elif e["status"] in ("teaser", "preview") and e.get("badge"):
            industries.append({"id": e["id"], "name": e["name"], "status": BADGE_TO_LEGACY[e["badge"]], "icon": e["icon"], "line": e["line"]})
    dd = dict(files[f"deepdive/{ind['featured']['deepDives'][0]}.json"])
    dd.pop("schemaVersion", None)
    dd.pop("industry", None)
    dd["columns"] = [rename(c, inv(COL)) for c in dd["columns"]]
    dd["columnRestrictions"] = [rename(r, inv(RESTRICT)) for r in dd["columnRestrictions"]]
    comp = dict(dd["compliance"])
    comp.pop("restricted", None)  # added to site contract v1 after the former file
    comp["masking"] = [rename(m, inv(MASK)) for m in comp["masking"]]
    comp["grants"] = [rename(g, inv(GRANT)) for g in comp["grants"]]
    comp["alerts"] = [rename(a, inv(SEV)) for a in comp["alerts"]]
    dd["compliance"] = comp
    dd["dq"] = [rename(r, inv(DQ)) for r in dd["dq"]]
    dd["semantics"] = {k: [rename(e, inv(SEM)) for e in v] for k, v in dd["semantics"].items()}
    return {
        "generated": generated,
        "source": {"repo": "Agenticstiger/industry-models", "commit": commit, "useCaseLibrary": ind["source"]["useCaseLibrary"]},
        "tiers": {t: {"abbr": v["abbr"], "name": v["name"], "medal": v["medal"], "count": v["count"]} for t, v in ind["tiers"].items()},
        "industries": industries, "sectors": sectors, "domains": domains, "products": products, "useCases": use_cases, "deepDive": dd,
    }


# ── Registry and output ────────────────────────────────────────────────────────────────────────────────────────────
def canonical(o) -> bytes:
    return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def pretty(o) -> bytes:
    return (json.dumps(o, ensure_ascii=False, sort_keys=True, indent=1) + "\n").encode("utf-8")


def parse_overrides(items: list[str] | None) -> dict:
    """--status-override PACK=STATUS (repeatable): {pack or industry id: status}."""
    out = {}
    for item in items or []:
        key, _, status = item.partition("=")
        if not key or status not in OVERRIDABLE:
            raise SystemExit(f"--status-override {item!r}: write PACK=STATUS with STATUS one of {list(OVERRIDABLE)}")
        out[key] = status
    return out


def build(repo: Path, mode: str, fs_library: Path | None = None, overrides: dict | None = None) -> tuple[dict, dict]:
    """({path: object}, {industry id: compiled}) for the given mode (production or preview).

    overrides ({pack or industry id: status}) replace an industry.yaml status in preview mode only, so a hidden pack can be
    reviewed on a branch preview without editing its industry.yaml; production builds ignore them."""
    registry, compiled = [], {}
    used: set = set()
    for pack in packs(repo):
        cfg = load_config(repo, pack)
        if not cfg or not cfg.get("site"):
            continue
        site = cfg["site"]
        if mode == "preview" and overrides:
            key = pack if pack in overrides else site.get("industry_id") if site.get("industry_id") in overrides else None
            if key:
                site["status"] = overrides[key]
                used.add(key)
        if site["status"] == "hidden":
            continue
        if site["status"] in ("live", "preview"):
            c = compile_industry(repo, pack, cfg, fs_library if pack == "financial-services" else None)
            compiled[c["entry"]["id"]] = c
            registry.append(c["entry"])
        else:
            registry.append(clean({"id": site["industry_id"], "name": site["name"], "group": group_of(site, pack), "status": "teaser",
                                   "badge": site.get("badge", U), "order": site.get("order", 99), "icon": site.get("icon", U), "line": site.get("line", U)}))
    unknown = sorted(set(overrides or {}) - used) if mode == "preview" else []
    if unknown:
        raise SystemExit(f"--status-override names no pack with a site block: {unknown}")
    teasers = repo / "site" / "teasers.yaml"
    if teasers.exists():
        for t in (yaml.safe_load(teasers.read_text(encoding="utf-8")) or {}).get("teasers") or []:
            registry.append(clean({"id": t["industry_id"], "name": t["name"], "group": group_of(t, "site/teasers.yaml"), "status": "teaser",
                                   "badge": t.get("badge", U), "order": t.get("order", 99), "icon": t.get("icon", U), "line": t.get("line", U)}))
    ids = [e["id"] for e in registry]
    dupes = sorted({i for i in ids if ids.count(i) > 1})
    if dupes:
        raise SystemExit(f"industry ids used twice: {dupes}")
    registry.sort(key=lambda e: (e.get("order", 99), e["id"]))
    out: dict = {}
    shown = []
    for e in registry:
        full = e["status"] == "live" or (e["status"] == "preview" and mode == "preview")
        if full:
            hashes = {}
            for name, obj in compiled[e["id"]]["files"].items():
                out[f"{e['id']}/{name}"] = obj
                hashes[name] = hashlib.sha256(canonical(obj)).hexdigest()[:8]
            shown.append(clean({**e, "files": hashes}))
        elif e["status"] == "teaser" or e.get("badge"):
            shown.append(clean({k: e.get(k, U) for k in ("id", "name", "group", "badge", "order", "icon", "line")} | {"status": "teaser"}))
    # The last commit that changed anything published, not HEAD: a push that changes nothing public changes no file.
    inputs = [*packs(repo), "pack-index.json", "site", *[f"workbench/{p}/industry.yaml" for p in packs(repo)]]  # the data, not the compiler
    commit = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%h", "--", *inputs], capture_output=True, text=True).stdout.strip()
    out["index.json"] = {"schemaVersion": SCHEMA_VERSION, "source": {"repo": "Agenticstiger/industry-models", "commit": commit}, "industries": shown}
    return out, compiled


def write(files: dict, out_dir: Path) -> dict:
    root = out_dir / "data" / "industries"
    sizes = {}
    for rel, obj in sorted(files.items()):
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(pretty(obj))
        mini = canonical(obj)
        sizes[rel] = (len(mini), len(gzip.compress(mini, 9)))
    return sizes


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=str(ROOT))
    ap.add_argument("--out", default=str(ROOT / "dist" / "site"))
    ap.add_argument("--mode", choices=["production", "preview"], default="production")
    ap.add_argument("--fs-library", default=None, help="read the FS use-case library from this folder instead of the repo (parity checks only)")
    ap.add_argument("--status-override", action="append", metavar="PACK=STATUS",
                    help="preview mode only: treat PACK as STATUS (hidden, teaser or preview) without editing its industry.yaml; repeatable")
    a = ap.parse_args()
    overrides = parse_overrides(a.status_override)
    if overrides and a.mode != "preview":
        print(f"note: --status-override applies in --mode preview only; ignored in {a.mode} mode")
    files, _ = build(Path(a.repo), a.mode, Path(a.fs_library) if a.fs_library else None, overrides)
    sizes = write(files, Path(a.out))
    print(f"wrote {len(files)} files to {Path(a.out) / 'data' / 'industries'} ({a.mode})")
    for rel, (raw, gz) in sizes.items():
        print(f"  {rel:42s} {raw / 1024:8.1f} KB  {gz / 1024:6.1f} KB gz")


if __name__ == "__main__":
    main()

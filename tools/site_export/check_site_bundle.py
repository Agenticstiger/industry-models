#!/usr/bin/env python3
"""Stage 1 site checks: can these files be published?

Builds the site files in production and preview mode and checks: schema v1 (the public allowlist), references, a scan
for anything private, a byte-identical recompile, size budgets, readiness to go live, no preview data in production,
evidence templates that use only facts the website fills, and (with --previous, the website's current
data/industries folder) that every id a live link uses still exists. Exit code 1 on any failure.

    python tools/site_export/check_site_bundle.py
    python tools/site_export/check_site_bundle.py --previous ../website/data/industries --summary "$GITHUB_STEP_SUMMARY" --change-summary dist/summary.md
    python tools/site_export/check_site_bundle.py --status-override cvm-marketing=preview   # a hidden pack, checked as a preview
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_site_bundle as bsb  # noqa: E402
import schemas  # noqa: E402

BUDGET_KB = {"index.json": 16, "industry.json": 96, "products.json": 512, "usecases.json": 384, "regulations.json": 32, "gaps.json": 64, "deepdive": 48}
INDUSTRY_GZ_KB = 200
# The facts the website fills into evidence templates (the website's library code, in the website repository: `facts`). Keep in step.
FACTS = {"gated", "readers", "writers", "piiMasked", "pii", "columns", "jurisdiction", "denied", "allowed", "region", "years", "noticeDays",
         "classification", "criticality", "upstream", "dataLoss", "availability", "dq", "entities", "deny", "completeness", "freshHours",
         "refresh", "purposeTail"}
SCAN = [("email address", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
        ("URL", re.compile(r"https?://")),
        ("placeholder domain", re.compile(r"\bexample\.(com|org|net)\b")),
        ("cloud host", re.compile(r"\.(cloud\.databricks\.com|azuredatabricks\.net|snowflakecomputing\.com|amazonaws\.com)\b")),
        ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
        ("GitHub token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
        ("Slack token", re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}")),
        ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY")),
        ("JWT", re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"))]


def strings(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield f"{path}.{k}", str(k)
            yield from strings(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from strings(v, f"{path}[{i}]")
    elif isinstance(o, str):
        yield path, o


def ids_of(fl: dict) -> dict:
    ind = fl["industry.json"]
    return {"sector": {s["id"] for s in ind["sectors"]}, "domain": {d["id"] for d in ind["domains"]},
            "product": set(fl["products.json"]["products"]), "use case": {u["slug"] for u in fl["usecases.json"]["useCases"]}}


def load_previous(folder: Path) -> dict:
    """The live industries the website serves today: {id: files}."""
    idx = json.loads((folder / "index.json").read_text(encoding="utf-8"))
    out = {}
    for e in idx["industries"]:
        if e["status"] == "live":
            out[e["id"]] = {n: json.loads((folder / e["id"] / n).read_text(encoding="utf-8")) for n in e.get("files", {})}
    return out


def check(repo: Path, mode: str, previous: dict, overrides: dict | None = None) -> tuple[list, dict]:
    files, _ = bsb.build(repo, mode, overrides=overrides)
    again, _ = bsb.build(repo, mode, overrides=overrides)
    rows = []
    by_ind: dict = {}
    for rel, obj in files.items():
        scope, name = (rel.split("/", 1) + [""])[:2] if "/" in rel else ("registry", rel)
        by_ind.setdefault(scope, {})[name] = obj
    for scope, fl in by_ind.items():
        errs = []
        for name, obj in fl.items():
            for e in Draft202012Validator(schemas.schema_for(name if scope == "registry" else f"{scope}/{name}")).iter_errors(obj):
                errs.append(f"{name}{''.join(f'[{p}]' if isinstance(p, int) else f'.{p}' for p in e.path)}: {e.message[:120]}")
        rows.append((scope, "Schema v1 (allowlist)", not errs, "; ".join(errs[:4]) + (f" (+{len(errs) - 4} more)" if len(errs) > 4 else "") if errs else f"{len(fl)} files valid"))
    same = set(files) == set(again) and all(bsb.canonical(files[k]) == bsb.canonical(again[k]) for k in files)
    rows.append(("registry", "Byte-identical recompile", same, f"{len(files)} files, two runs" if same else "output differs between runs"))
    idx = files["index.json"]
    bad_hash = [f"{e['id']}/{n}" for e in idx["industries"] for n, h in (e.get("files") or {}).items()
                if hashlib.sha256(bsb.canonical(files[f"{e['id']}/{n}"])).hexdigest()[:8] != h]
    rows.append(("registry", "File hashes in index.json", not bad_hash, ", ".join(bad_hash) or "every hash matches its file"))
    if mode == "production":
        leak = [e["id"] for e in idx["industries"] if e["status"] not in ("live", "teaser")]
        stray = sorted({k.split("/")[0] for k in files if "/" in k} - {e["id"] for e in idx["industries"] if e["status"] == "live"})
        rows.append(("registry", "No preview data in production", not leak and not stray,
                     f"preview entries {leak}, files for {stray}" if leak or stray else "only live industries ship files; teasers are tiles only"))
    for scope, fl in by_ind.items():
        if scope == "registry":
            continue
        ind, prods = fl["industry.json"], fl["products.json"]["products"]
        ucs = {u["slug"]: u for u in fl["usecases.json"]["useCases"]}
        gap_ids = {g["id"] for g in fl["gaps.json"]["gaps"]}
        sec_ids, dom_ids, area_ids = {s["id"] for s in ind["sectors"]}, {d["id"] for d in ind["domains"]}, {a["id"] for a in ind["areas"]}
        miss = []
        for i, p in prods.items():
            miss += [f"{i}.domain {p['domain']}"] if p["domain"] not in dom_ids else []
            miss += [f"{i}.lineage {x}" for x in p["upstream"] + p["downstream"] if x not in prods]
            miss += [f"{i}.useCases {x}" for x in p["useCases"] if x not in ucs]
        for s, u in ucs.items():
            miss += [f"{s}.sector {u['sector']}"] if u["sector"] not in sec_ids else []
            miss += [f"{s}.also {x}" for x in u["also"] if x not in sec_ids]
            miss += [f"{s}.area {u['area']}"] if area_ids and u["area"] not in area_ids else []
            miss += [f"{s}.product {x['id']}" for x in u["products"] if x["id"] not in prods]
            miss += [f"{s}.gap {g}" for g in u["gaps"] if g not in gap_ids]
        for s in ind["sectors"]:
            miss += [f"sector {s['id']} domain {r['domain']}" for r in s["domains"] if r["domain"] not in dom_ids]
            miss += [f"sector {s['id']} gap {s['gap']['id']}"] if s.get("gap") and s["gap"]["id"] not in gap_ids else []
        miss += [f"featured {d}" for d in ind["featured"]["deepDives"] if d not in prods or f"deepdive/{d}.json" not in fl]
        rows.append((scope, "References resolve", not miss, "; ".join(miss[:5]) + (f" (+{len(miss) - 5})" if len(miss) > 5 else "") if miss else
                     f"{len(prods)} products, {len(ucs)} use cases, {len(sec_ids)} sectors, {len(dom_ids)} domains"))
        found = [(f"{n}{p}", label) for n, obj in fl.items() for p, s in strings(obj) for label, rx in SCAN if rx.search(s)]
        rows.append((scope, "Scan: nothing private", not found, "; ".join(f"{label} at {p}" for p, label in found[:4]) if found else "no emails, URLs, hosts, keys or tokens"))
        over, gz_total, use = [], 0, []
        for n, obj in fl.items():
            raw = len(bsb.canonical(obj))
            gz_total += len(gzip.compress(bsb.canonical(obj), 9))
            limit = BUDGET_KB["deepdive" if n.startswith("deepdive/") else n] * 1024
            if raw > limit:
                over.append(f"{n} {raw / 1024:.0f} KB > {limit // 1024} KB")
            use.append(raw / limit)
        rows.append((scope, "Size budgets", not over and gz_total <= INDUSTRY_GZ_KB * 1024,
                     "; ".join(over) if over else f"{gz_total / 1024:.0f} KB gz of {INDUSTRY_GZ_KB}; largest file at {max(use):.0%} of its budget"))
        need = [] if (ind.get("seo") or {}).get("title") and (ind.get("seo") or {}).get("description") else ["search title and description"]
        need += [] if ind["featured"]["deepDives"] else ["a featured deep dive"]
        need += [f"copy.{k}" for k in ("searchHint", "deepDiveLabel", "deepDiveShort", "deepDiveFeature", "deepDiveStat", "ladderNote") if not ind["copy"].get(k)]
        need += [f"icon for sector {s['id']}" for s in ind["sectors"] if not s.get("icon")]
        need += [f"icon or summary for domain {d['id']}" for d in ind["domains"] if not d.get("icon") or not d.get("summary")]
        rows.append((scope, "Ready to go live", not need, "; ".join(need) if need else "deep dive, copy, icons, summaries and search titles present"))
        bad = [f"{r['id']} {a['ref']}: {{{k}}}" for r in fl["regulations.json"]["regulations"] for a in r["asks"]
               for k in re.findall(r"\{(\w+)\}", a["evidence"]) if k not in FACTS]
        rows.append((scope, "Evidence templates use known facts", not bad, "; ".join(bad[:4]) if bad else
                     f"{sum(len(r['asks']) for r in fl['regulations.json']['regulations'])} evidence lines"))
        if scope in previous:
            old, new = ids_of(previous[scope]), ids_of(fl)
            moved = set(ind.get("movedUseCases") or {})  # a merged use case's old link opens its new home
            gone = [f"{kind} {x}" for kind in old for x in sorted(old[kind] - new[kind]) if not (kind == "use case" and x in moved)]
            rows.append((scope, "Live link ids still exist", not gone, "; ".join(gone[:5]) if gone else f"all {sum(len(v) for v in old.values())} live ids present"))
    return rows, files


def change_summary(files: dict, previous: dict, commit: str) -> str:
    idx = files["index.json"]
    lines = [f"Industry data compiled from industry-models `{commit}`.", "", "| Industry | Status | Products | Use cases | Change |", "|---|---|---:|---:|---|"]
    for e in idx["industries"]:
        if e["status"] != "live":
            lines.append(f"| {e['name']} | {e['status']} ({e.get('badge', '')}) | | | tile only |")
            continue
        fl = {k.split("/", 1)[1]: v for k, v in files.items() if k.startswith(e["id"] + "/")}
        if e["id"] not in previous:
            change = "**new on the site: needs approval**"
        else:
            old, new = ids_of(previous[e["id"]]), ids_of(fl)
            parts = [f"{kind}s +{len(new[kind] - old[kind])} −{len(old[kind] - new[kind])}" for kind in ("product", "use case") if new[kind] != old[kind]]
            changed = [n for n in fl if n not in previous[e["id"]] or bsb.canonical(fl[n]) != bsb.canonical(previous[e["id"]][n])]
            change = "; ".join(parts + ([f"files changed: {', '.join(sorted(changed))}"] if changed else [])) or "no change"
        lines.append(f"| {e['name']} | live | {e['stats']['products']} | {e['stats']['useCases']} | {change} |")
    lines += ["", "Approve with a maintainer. Checks: see the site-export run."]
    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(bsb.ROOT))
    ap.add_argument("--previous", help="the website's current data/industries folder, for link-id and change checks")
    ap.add_argument("--summary", help="append the results as Markdown to this file (GITHUB_STEP_SUMMARY)")
    ap.add_argument("--change-summary", help="write the data pull request's description to this file")
    ap.add_argument("--status-override", action="append", metavar="PACK=STATUS",
                    help="as build_site_bundle.py: in the preview build only, treat PACK as STATUS (hidden, teaser or preview)")
    a = ap.parse_args()
    overrides = bsb.parse_overrides(a.status_override)
    previous = load_previous(Path(a.previous)) if a.previous and (Path(a.previous) / "index.json").exists() else {}
    out, fails, prod_files = ["## Site checks", ""], 0, None
    for mode in ("production", "preview"):
        rows, files = check(Path(a.repo), mode, previous, overrides)
        prod_files = prod_files or files
        fails += sum(1 for r in rows if not r[2])
        out += [f"### {mode.capitalize()} build", "", "| Scope | Check | Result | Detail |", "|---|---|---|---|"]
        out += [f"| {s} | {c} | {'PASS' if ok else 'FAIL'} | {d.replace('|', '/')} |" for s, c, ok, d in rows] + [""]
        print(f"{mode}: {sum(1 for r in rows if r[2])} pass, {sum(1 for r in rows if not r[2])} fail")
        for s, c, ok, d in rows:
            if not ok:
                print(f"  FAIL {s} · {c}: {d[:200]}")
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as f:
            f.write("\n".join(out) + "\n")
    if a.change_summary:
        Path(a.change_summary).parent.mkdir(parents=True, exist_ok=True)
        Path(a.change_summary).write_text(change_summary(prod_files, previous, prod_files["index.json"]["source"]["commit"]), encoding="utf-8")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()

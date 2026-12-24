#!/usr/bin/env python3
"""Add the KPI metrics that use-case authors requested to the product definitions, then check them (Phase 6).

Use-case authors may only cite metrics a product declares. When none fits, they write a request under the batch key
`_metric_requests` (see the pack's USECASE_BRIEF.md):

    [{"product": "DPnnn", "name": "snake_case", "type": "simple", "measure": "<measure>", "filter": "<SQL>", "desc": "..."},
     {"product": "DPnnn", "name": "...", "type": "ratio", "numerator": "...", "denominator": "...", "desc": "..."}]

For a generated pack the metric goes into the definition (DPnnn.json), never into the contract YAML, so the next
generation keeps it. This script finds each product's definition (later --products folders win), appends the metric
when the name is new, runs check_product.py on the result and writes the product back only if it still passes.
A request that fails is reported and left out. Every decision is logged to --log.

    python skills/industry-model-builder/scripts/apply_metric_requests.py --batches workbench/<pack>/usecases/repo_authoring \
        --products workbench/<pack>/products --products workbench/<pack>/products-staging/new \
        --industry workbench/<pack>/industry.yaml --index workbench/<pack>/products_index.txt \
        --log workbench/<pack>/usecases/metric_requests_applied.json [--dry-run] [--attach]

Wiring (1.7.0, cyber-resilience: 17 of 18 applied metrics were never cited by the use case that asked for them, because
the author could not cite a metric that did not exist yet and nothing went back). A request may name its use case and
the metric row to cite: "use_case": "<slug>", "label": "<display name>", "unit": "...", "direction": "up|down" and,
optionally, "replaces": "<the stand-in metric used meanwhile>". After the products are written, every applied or
already-declared metric that no use case cites is listed as NOT CITED; with --attach, a request that names its use case
gets its row added to that use case's metrics (the stand-in replaced), keeping at most 3 metrics and the batch file's
layout. Re-run check_usecase_batch.py and emit_usecases.py after.
"""
from __future__ import annotations

import argparse
import copy
import glob
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_product as cp  # noqa: E402

KEYS = {"simple": ("measure",), "ratio": ("numerator", "denominator")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batches", required=True, help="the repo_authoring folder (batch*.json)")
    ap.add_argument("--products", action="append", required=True)
    ap.add_argument("--industry", required=True)
    ap.add_argument("--index", default="")
    ap.add_argument("--log", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--attach", action="store_true", help="add each request's metric row to the use case it names")
    a = ap.parse_args()
    ind = cp.load_industry(a.industry)
    if a.index:
        cp.INDEX.update(cp.load_index(a.index))
    allp = cp.load_products(a.products)
    log, n_ok, n_bad, n_dup = [], 0, 0, 0
    for bf in sorted(glob.glob(os.path.join(a.batches, "batch*.json"))):
        reqs = json.load(open(bf, encoding="utf-8")).get("_metric_requests") or []
        for r in reqs:
            entry = {"batch": os.path.basename(bf), **r}
            ref, name, kind = r.get("product"), r.get("name"), r.get("type", "simple")
            p = allp.get(ref)
            if not p or "_parse_error" in p:
                entry["result"] = f"no definition for {ref}"
                n_bad += 1
                log.append(entry)
                continue
            if any(m.get("name") == name for m in p.get("metrics", [])):
                entry["result"] = "already declared"
                n_dup += 1
                log.append(entry)
                continue
            if kind not in KEYS or any(not r.get(k) for k in KEYS[kind]) or len(r.get("desc", "")) < 30:
                entry["result"] = "malformed request (type, its keys, and a desc of 30+ characters are required)"
                n_bad += 1
                log.append(entry)
                continue
            trial = copy.deepcopy(p)
            m = {"name": name, "desc": r["desc"], "type": kind}
            for k in KEYS[kind]:
                m[k] = r[k]
            if kind == "simple" and r.get("filter"):
                m["filter"] = r["filter"]
            trial["metrics"] = list(trial.get("metrics", [])) + [m]
            before, _ = cp.check(p, allp, ind)
            errs, _ = cp.check(trial, allp, ind)
            new_errs = [e for e in errs if e not in before]
            if new_errs:
                entry["result"] = "rejected: " + "; ".join(new_errs)
                n_bad += 1
            else:
                entry["result"] = "applied"
                n_ok += 1
                allp[ref] = trial
                if not a.dry_run:
                    out = {k: v for k, v in trial.items() if not k.startswith("_")}
                    Path(p["_file"]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            log.append(entry)
    if not a.dry_run:
        Path(a.log).write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for e in log:
        print(f"{e['result'][:9].upper():9} {e['product']}.{e.get('name')} ({e['batch']}): {e['result']}")
    print(f"requests {len(log)} | applied {n_ok} | already declared {n_dup} | rejected {n_bad}" + (" | dry run" if a.dry_run else ""))
    n_open = wire(a.batches, [e for e in log if e["result"] in ("applied", "already declared")], a.attach and not a.dry_run)
    return 1 if n_bad else 0


def array_end(t: str, i: int) -> int:
    """Index just past the JSON array that opens at t[i] (strings may hold brackets)."""
    depth, in_str, esc = 0, False, False
    for j in range(i, len(t)):
        c = t[j]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return j + 1
    raise ValueError("unbalanced array")


def render_rows(rows: list, key_indent: int, old: str) -> str:
    """The metrics array in the layout the batch already uses (one compact row per line, or json indent)."""
    first = old.split("\n")[1] if "\n" in old else ""
    row_indent = len(first) - len(first.lstrip(" "))
    if first.strip().startswith("["):
        return "[\n" + ",\n".join(" " * row_indent + json.dumps(r, ensure_ascii=False) for r in rows) + "\n" + " " * key_indent + "]"
    return json.dumps(rows, indent=max(row_indent - key_indent, 1), ensure_ascii=False).replace("\n", "\n" + " " * key_indent)


def wire(batches: str, landed: list, attach: bool) -> int:
    """List landed metrics no use case cites; with attach, add each to the use case its request names."""
    files = sorted(glob.glob(os.path.join(batches, "batch*.json")))
    cited = set()
    for bf in files:
        for slug, x in json.load(open(bf, encoding="utf-8")).items():
            if not slug.startswith("_"):
                cited |= {(m[1], m[2]) for m in x.get("metrics") or [] if isinstance(m, list) and len(m) == 5}
    n_open = 0
    for e in landed:
        if (e["product"], e["name"]) in cited:
            continue
        slug = e.get("use_case")
        row = [e.get("label"), e["product"], e["name"], e.get("unit"), e.get("direction")]
        if not (attach and slug and all(row) and row[4] in ("up", "down")):
            n_open += 1
            print(f"NOT CITED {e['product']}.{e['name']} ({e['batch']}): no use case cites it"
                  + ("" if slug else "; the request names no use_case, so add the row by hand"))
            continue
        for bf in files:
            t = open(bf, encoding="utf-8").read()
            d = json.loads(t)
            if slug not in d:
                continue
            x = d[slug]
            if e["product"] not in {r[0] for r in x.get("dps") or []}:
                print(f"NOT CITED {e['product']}.{e['name']}: {e['product']} is not one of {slug}'s products")
                n_open += 1
                break
            rows = [m for m in x["metrics"] if m[2] != e.get("replaces")]
            if len(rows) >= 3:
                print(f"NOT CITED {e['product']}.{e['name']}: {slug} already cites 3 metrics; name one in 'replaces'")
                n_open += 1
                break
            rows.insert(0, row)
            k = re.search(r'"' + re.escape(slug) + r'"\s*:', t).start()
            b = t.index('"metrics":', k)
            i = t.index("[", b)
            j = array_end(t, i)
            key_indent = b - (t.rfind("\n", 0, b) + 1)
            t = t[:i] + render_rows(rows, key_indent, t[i:j]) + t[j:]
            json.loads(t)  # still valid JSON
            open(bf, "w", encoding="utf-8").write(t)
            cited.add((e["product"], e["name"]))
            print(f"ATTACHED  {e['product']}.{e['name']} to {slug} ({os.path.basename(bf)})")
            break
    print(f"metrics landed {len(landed)} | not cited by any use case {n_open}")
    return n_open


if __name__ == "__main__":
    sys.exit(main())

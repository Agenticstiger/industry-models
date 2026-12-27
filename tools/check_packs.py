#!/usr/bin/env python3
"""Gate for industry packs: every use case must be well formed AND true to the data products it names.

Checks, for every <industry>/pack.yaml:
  * the manifest and each use case validate against schemas/*.json;
  * file name = slug, folder = function, slugs unique;
  * every referenced data product exists in the pack's catalogue (by taxonomy id) with the name shown;
  * every metric points at a metric the named product's contract really declares, and that product is
    one of the use case's data products;
  * the value formula is plain arithmetic over declared drivers, every driver is used, and the
    illustrative estimate is positive and ordered low <= likely <= high;
  * only built-in kinds of value are used, so adoption never meets an unknown kind;
  * a range names its basis; a pack with an assumption must say it is illustrative.
Warnings (exit 0): a pack past its review date.

    python tools/check_packs.py [root]
"""
from __future__ import annotations

import datetime
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).parent))
import packlib  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def schema(name: str) -> Draft202012Validator:
    return Draft202012Validator(json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8")))


def check_pack(pack_dir: Path) -> tuple[list[str], list[str], int]:
    errors: list[str] = []
    warnings: list[str] = []
    rel = lambda p: str(p.relative_to(ROOT))  # noqa: E731
    manifest = packlib.load_yaml(pack_dir / "pack.yaml")
    for e in schema("industry-pack.v1.schema.json").iter_errors(manifest):
        errors.append(f"{rel(pack_dir / 'pack.yaml')}: {'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}")
    if errors:
        return errors, warnings, 0
    if manifest["metadata"]["name"] != pack_dir.name:
        errors.append(f"{rel(pack_dir / 'pack.yaml')}: metadata.name must equal the folder name ({pack_dir.name})")
    if datetime.date.fromisoformat(manifest["metadata"]["reviewBy"]) < datetime.date.today():
        warnings.append(f"{pack_dir.name}: review date {manifest['metadata']['reviewBy']} has passed; the owner should review the pack")
    products = packlib.catalogue(pack_dir, manifest)
    validator = schema("usecase.v2.schema.json")
    seen: dict[str, str] = {}
    files = packlib.use_case_files(pack_dir, manifest)
    if not files:
        errors.append(f"{pack_dir.name}: the pack has no use cases under {manifest['spec']['contents']['useCases']}")
    assumption = False
    for f in files:
        where = rel(f)
        doc = packlib.load_yaml(f)
        problems = [f"{where}: {'/'.join(map(str, e.absolute_path)) or '(root)'}: {e.message}" for e in validator.iter_errors(doc)]
        if problems:
            errors += problems
            continue
        meta, spec = doc["metadata"], doc["spec"]
        if f.name != f"{meta['slug']}.usecase.yaml":
            errors.append(f"{where}: file name must be <slug>.usecase.yaml ({meta['slug']})")
        if f.parent.name != meta["function"]:
            errors.append(f"{where}: lives in folder {f.parent.name!r} but metadata.function is {meta['function']!r}")
        if meta["slug"] in seen:
            errors.append(f"{where}: slug {meta['slug']!r} is also in {seen[meta['slug']]}")
        seen[meta["slug"]] = where
        refs = [p["ref"] for p in spec["dataProducts"]]
        if len(set(refs)) != len(refs):
            errors.append(f"{where}: a data product is listed twice")
        if not any(p["criticality"] == "required" for p in spec["dataProducts"]):
            errors.append(f"{where}: at least one data product must be required")
        for p in spec["dataProducts"]:
            known = products.get(p["ref"])
            if known is None:
                errors.append(f"{where}: {p['ref']} is not a product in this pack's catalogue")
            elif known["name"] != p["name"]:
                errors.append(f"{where}: {p['ref']} is named {known['name']!r} in the catalogue, not {p['name']!r}")
        for m in spec["metrics"]:
            src = m["from"]
            if src["product"] not in refs:
                errors.append(f"{where}: metric {m['name']!r} reads from {src['product']}, which is not one of the use case's data products")
            elif src["metric"] not in packlib.product_metrics(pack_dir, src["product"]):
                errors.append(f"{where}: metric {m['name']!r}: {src['product']} declares no metric named {src['metric']!r}")
        v = spec["value"]
        if v["type"] not in packlib.BUILT_IN_VALUE_TYPES:
            errors.append(f"{where}: value.type must be a built-in kind {packlib.BUILT_IN_VALUE_TYPES}")
        ids = [d["id"] for d in v["drivers"]]
        if len(set(ids)) != len(ids):
            errors.append(f"{where}: a driver id is used twice")
        try:
            used = packlib.formula_names(v["formula"])
            for n in used:
                if n not in ids:
                    errors.append(f"{where}: the formula uses {n!r}, which is not a driver")
            for i in ids:
                if i not in used:
                    errors.append(f"{where}: driver {i!r} is not used by the formula")
            for d in v["drivers"]:
                t = d.get("typical")
                if t:
                    assumption = assumption or d["basisType"] == "assumption"
                    if not t["low"] <= t["likely"] <= t["high"]:
                        errors.append(f"{where}: driver {d['id']!r}: typical must satisfy low <= likely <= high")
            if not any("example" in d for d in v["drivers"]):
                errors.append(f"{where}: at least one driver must be one the organisation supplies (an example, not a typical range)")
            est = packlib.illustrative_estimate(v)
            if not 0 < est["low"] <= est["mostLikely"] <= est["high"]:
                errors.append(f"{where}: the illustrative estimate must be positive and ordered low <= likely <= high (got {est['low']}, {est['mostLikely']}, {est['high']})")
        except packlib.FormulaError as exc:
            errors.append(f"{where}: formula: {exc}")
    if assumption and not manifest["spec"]["illustrative"]:
        errors.append(f"{rel(pack_dir / 'pack.yaml')}: a use case relies on assumptions, so spec.illustrative must be true")
    return errors, warnings, len(files)


def main() -> int:
    global ROOT
    if len(sys.argv) > 1:
        ROOT = Path(sys.argv[1]).resolve()
    packs = packlib.find_packs(ROOT)
    if not packs:
        print("no packs found (a pack is a folder with a pack.yaml)", file=sys.stderr)
        return 1
    bad = 0
    for p in packs:
        errors, warnings, n = check_pack(p)
        for w in warnings:
            print(f"::warning::{w}")
        for e in errors:
            print(f"::error::{e}")
        print(f"{p.name}: {n} use cases, {len(errors)} problem(s)")
        bad += len(errors)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

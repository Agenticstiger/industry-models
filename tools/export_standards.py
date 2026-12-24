#!/usr/bin/env python3
"""Export every FLUID contract of the given packs to the Bitol standards with the Forge Engine's own exporters, and
check each document against the official JSON Schema the engine bundles:

  - ODCS (Open Data Contract Standard) 3.1.0, one data contract per expose;
  - ODPS (Bitol Open Data Product Standard) 1.0.0, one data product per contract, with its per-port contracts.

Nothing is written: the documents are checked in memory. `fluid generate standard --format odcs|odps` writes the same
documents for one contract.

  source .github/scripts/validation_env.sh       # the stand-ins a contract needs to load (owner mailbox, ...)
  python tools/export_standards.py <pack> ...     # default: every pack; exit 1 if any document fails its schema

Needs the Forge Engine (`pip install data-product-forge==<the pinned release>`, see .github/scripts/pick_packs.py).
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAYERS = ("bronze", "silver", "gold")
SCHEMAS = {
    "odcs": "providers/odcs/odcs-schema-v3.1.0.json",
    "odps": "providers/odps_standard/schemas/odps-product-v1.0.0.json",
}
MAX_ERRORS = 5  # per document

_validators: dict = {}


def packs_with_contracts(root: Path = ROOT) -> list[str]:
    """Every top-level directory that holds contracts in a bronze, silver or gold folder."""
    return sorted(
        d.name for d in root.iterdir()
        if d.is_dir() and not d.name.startswith(".")
        and any(next((d / layer).glob("*.fluid.yaml"), None) is not None for layer in LAYERS)
    )


def contracts_of(pack: str, root: Path = ROOT) -> list[Path]:
    return sorted(p for layer in LAYERS for p in (root / pack / layer).glob("*.fluid.yaml"))


def _init() -> None:
    """Load the engine and the two schemas once per worker process."""
    import jsonschema
    import fluid_build

    logging.disable(logging.CRITICAL)
    package = Path(fluid_build.__file__).parent
    for name, rel in SCHEMAS.items():
        schema = json.loads((package / rel).read_text(encoding="utf-8"))
        _validators[name] = jsonschema.validators.validator_for(schema)(schema)


def _errors(name: str, document) -> list[str]:
    found = []
    for error in _validators[name].iter_errors(document):
        where = "/".join(str(p) for p in error.absolute_path) or "<root>"
        found.append(f"{where}: {error.message[:200]}")
        if len(found) == MAX_ERRORS:
            break
    return found


def check_contract(path: str) -> dict:
    """Export one contract to ODCS (per expose) and ODPS, and check every document against its schema."""
    if not _validators:
        _init()
    from fluid_build.cli.bootstrap import load_contract_with_overlay
    from fluid_build.providers.odcs import OdcsProvider
    from fluid_build.providers.odps_standard import BitolOdpsProvider

    result = {"contract": path, "odcs": 0, "odps": 0, "problems": []}
    try:
        contract = load_contract_with_overlay(path, None, logging.getLogger("export_standards"))
        for expose_id, document in OdcsProvider().render_all_ports(contract, out_dir=None):
            result["odcs"] += 1
            result["problems"] += [f"ODCS {expose_id}: {e}" for e in _errors("odcs", document)]
        bundle = BitolOdpsProvider().render(contract, out=None)
        result["odps"] += 1
        result["problems"] += [f"ODPS product: {e}" for e in _errors("odps", bundle["product"])]
        for port, document in (bundle.get("contracts") or {}).items():
            result["problems"] += [f"ODPS port contract {port}: {e}" for e in _errors("odcs", document)]
    except Exception as exc:  # noqa: BLE001 - an exporter failure is a finding, reported per contract
        result["problems"].append(f"export failed: {type(exc).__name__}: {str(exc)[:300]}")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("packs", nargs="*", help="pack directories (default: every pack)")
    parser.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1), help="parallel processes")
    parser.add_argument("--report", help="write the per-contract results to this JSON file")
    args = parser.parse_args(argv)

    try:
        import fluid_build  # noqa: F401
        from fluid_build.providers.odps_standard import BitolOdpsProvider  # noqa: F401
    except ImportError as exc:
        print(f"export_standards: the Forge Engine is not installed or too old ({exc}); "
              "install the release .github/scripts/pick_packs.py pins", file=sys.stderr)
        return 2
    if not os.environ.get("FLUID_OWNER_EMAIL"):
        print("export_standards: FLUID_OWNER_EMAIL is not set; run `source .github/scripts/validation_env.sh` first",
              file=sys.stderr)
        return 2

    packs = args.packs or packs_with_contracts()
    unknown = [p for p in packs if not contracts_of(p)]
    if unknown:
        print(f"export_standards: no contracts in {', '.join(unknown)}", file=sys.stderr)
        return 2

    os.chdir(ROOT)
    results = []
    failed = 0
    with ProcessPoolExecutor(max_workers=max(1, args.jobs), initializer=_init) as pool:
        for pack in packs:
            paths = [str(p.relative_to(ROOT)) for p in contracts_of(pack)]
            pack_results = list(pool.map(check_contract, paths, chunksize=8))
            results += pack_results
            bad = [r for r in pack_results if r["problems"]]
            failed += len(bad)
            print(f"{pack}: {len(paths)} contracts, {sum(r['odcs'] for r in pack_results)} ODCS 3.1.0 contracts, "
                  f"{sum(r['odps'] for r in pack_results)} ODPS 1.0.0 products: "
                  + ("ok" if not bad else f"{len(bad)} with problems"))
            for r in bad:
                for problem in r["problems"]:
                    print(f"  {r['contract']}: {problem}")
    if args.report:
        Path(args.report).write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

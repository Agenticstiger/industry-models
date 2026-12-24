#!/usr/bin/env python3
"""Validate every generated contract of one pack against the FLUID JSON Schema and, with --fluid, `fluid validate`.

    python skills/industry-model-builder/scripts/validate_pack.py <pack-dir> [--fluid]
        [--schema skills/industry-model-builder/scripts/schemas/fluid-schema-0.7.6.json]

The schema copy comes from the data-product-forge 0.30.1 wheel and is kept in the skill so it survives a scratch-folder
wipe. An older local Python can only run an older engine; CI runs the pinned engine (reference/07 section 1). Exits non-zero on the first schema failure count above zero.
Added in skill 1.6.0.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import jsonschema
import yaml

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pack", type=Path, help="the pack folder holding bronze/, silver/ and gold/")
    ap.add_argument("--schema", type=Path, default=HERE / "schemas" / "fluid-schema-0.7.6.json")
    ap.add_argument("--fluid", action="store_true", help="also run `fluid validate` on every contract")
    ap.add_argument("--fluid-bin", type=Path, default=Path("fluid"), help="the fluid executable (default: the one on PATH)")
    a = ap.parse_args()
    validator = jsonschema.Draft7Validator(json.loads(a.schema.read_text(encoding="utf-8")))
    files = sorted(a.pack.glob("*/dp*.fluid.yaml"))
    if not files:
        sys.exit(f"no contracts under {a.pack}/*/dp*.fluid.yaml")
    bad = 0
    for f in files:
        errs = sorted(validator.iter_errors(yaml.safe_load(f.read_text(encoding="utf-8"))), key=lambda e: list(e.path))
        if errs:
            bad += 1
            print(f"SCHEMA FAIL {f.relative_to(a.pack)}: {errs[0].message[:200]} at {list(errs[0].path)}")
    print(f"schema {a.schema.stem}: {len(files) - bad}/{len(files)} valid")
    fails = 0
    if a.fluid:
        for f in files:
            r = subprocess.run([str(a.fluid_bin), "validate", str(f)], capture_output=True, text=True)
            if r.returncode != 0:
                fails += 1
                print(f"FLUID FAIL {f.relative_to(a.pack)}: {(r.stdout + r.stderr).strip().splitlines()[-1][:200]}")
        print(f"fluid validate (local Forge): {len(files) - fails}/{len(files)} pass")
    sys.exit(1 if bad or fails else 0)


if __name__ == "__main__":
    main()

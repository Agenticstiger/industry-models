"""The Energy and Utilities (energy-utilities) data products, one JSON definition per product in products/.

The definition format (keys, column flags, measures and metrics) is documented in
skills/industry-model-builder/reference/05-contract-standard.md and enforced by check_product.py.

Modelled on a fictional European integrated energy and utilities group (industry.yaml reference_institution).
"""
from __future__ import annotations

import json
from pathlib import Path

PRODUCTS_DIR = Path(__file__).resolve().parent / "products"


def load_products(directory: Path = PRODUCTS_DIR) -> list:
    products = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(directory.glob("DP[0-9][0-9][0-9].json"))]
    refs = [p["ref"] for p in products]
    if len(refs) != len(set(refs)):
        raise SystemExit("duplicate product refs in products/")
    return products


PRODUCTS = load_products()

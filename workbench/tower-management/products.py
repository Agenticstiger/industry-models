"""The Telco Towers (tower-management) data products, one JSON definition per product in products/.

Every product is a file products/DPnnn.json, so authors work on one file each. generate.py turns each definition into a full FLUID 0.7.6 contract.

The definition format (keys, column flags, measures and metrics) is what generate.py in this folder reads.

The reference company is Carrowmast, a fictional independent tower company in Ireland (industry.yaml and
tower-management/pack.yaml describe it).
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

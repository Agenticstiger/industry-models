"""Shared helpers for industry packs: loading, the catalogue, and the value formula.

A use case's value is a formula over named drivers. Drivers the organisation knows (its customers, its
losses) carry an `example` for a reference institution; drivers that are assumptions carry a `typical`
low, likely and high with a stated basis. The illustrative estimate is the formula evaluated three times:
with the low, likely and high of every typical driver, and the example of every other.

Arithmetic is exact (decimals), and the formula is parsed, never executed: only numbers, driver names,
+ - * / and brackets are allowed.
"""
from __future__ import annotations

import ast
import csv
import glob
import hashlib
import re
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any, Dict, List, Tuple

import yaml

try:  # the C loader is several times faster on the large contracts
    _Loader = yaml.CSafeLoader
except AttributeError:  # pragma: no cover
    _Loader = yaml.SafeLoader

BUILT_IN_VALUE_TYPES = ("revenue", "cost_saving", "risk_reduction", "productivity")
ZERO_DECIMAL = {"JPY", "KRW", "VND", "CLP", "ISK", "HUF"}


def load_yaml(path: Path) -> Any:
    return yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader)


class FormulaError(ValueError):
    pass


def formula_names(formula: str) -> List[str]:
    return sorted({n.id for n in ast.walk(_parse(formula)) if isinstance(n, ast.Name)})


def _parse(formula: str) -> ast.AST:
    try:
        tree = ast.parse(formula, mode="eval")
    except SyntaxError as exc:
        raise FormulaError(f"not valid arithmetic: {exc.msg}") from exc
    for node in ast.walk(tree):
        if not isinstance(node, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.UAdd, ast.Load)):
            raise FormulaError(f"only numbers, driver names, + - * / and brackets are allowed (found {type(node).__name__})")
        if isinstance(node, ast.Constant) and (isinstance(node.value, bool) or not isinstance(node.value, (int, float))):
            raise FormulaError("only numeric constants are allowed")
    return tree


def evaluate(formula: str, values: Dict[str, Decimal]) -> Decimal:
    def ev(n: ast.AST) -> Decimal:
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant):
            return Decimal(str(n.value))
        if isinstance(n, ast.Name):
            if n.id not in values:
                raise FormulaError(f"unknown driver {n.id!r}")
            return values[n.id]
        if isinstance(n, ast.UnaryOp):
            return -ev(n.operand) if isinstance(n.op, ast.USub) else ev(n.operand)
        if isinstance(n, ast.BinOp):
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Add):
                return a + b
            if isinstance(n.op, ast.Sub):
                return a - b
            if isinstance(n.op, ast.Mult):
                return a * b
            if b == 0:
                raise FormulaError("division by zero")
            return a / b
        raise FormulaError("unsupported expression")

    return ev(_parse(formula))


def illustrative_estimate(value: Dict[str, Any]) -> Dict[str, Decimal]:
    """{'low','mostLikely','high'} in major units, from the drivers' examples and typical ranges."""
    out: Dict[str, Decimal] = {}
    for label, key in (("low", "low"), ("mostLikely", "likely"), ("high", "high")):
        vals: Dict[str, Decimal] = {}
        for d in value["drivers"]:
            raw = d["typical"][key] if "typical" in d else d["example"]
            vals[d["id"]] = Decimal(str(raw))
        out[label] = evaluate(value["formula"], vals).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return out


def catalogue(pack_dir: Path, manifest: Dict[str, Any]) -> Dict[str, Dict[str, str]]:
    """The products use cases may reference: id (DP363) -> {name, layer}."""
    index = pack_dir / manifest["spec"]["catalogue"]["index"]
    with index.open(encoding="utf-8") as fh:
        return {r["id"]: {"name": r["name"], "layer": r["layer"]} for r in csv.DictReader(fh)}


_METRICS: Dict[str, set] = {}


def product_metrics(pack_dir: Path, product_id: str) -> set:
    """The semantic metric names a data product's contract declares (empty when it declares none)."""
    key = f"{pack_dir}:{product_id}"
    if key not in _METRICS:
        found = glob.glob(str(pack_dir / "*" / f"{product_id.lower()}_*.fluid.yaml"))
        names: set = set()
        if found:
            doc = load_yaml(Path(found[0]))
            for ex in doc.get("exposes") or []:
                for m in (ex.get("semantics") or {}).get("metrics") or []:
                    names.add(m["name"])
        _METRICS[key] = names
    return _METRICS[key]


def use_case_files(pack_dir: Path, manifest: Dict[str, Any]) -> List[Path]:
    return sorted((pack_dir / manifest["spec"]["contents"]["useCases"]).rglob("*.usecase.yaml"))


def digest(pack_dir: Path, manifest: Dict[str, Any]) -> str:
    """sha256 over the manifest and every use case file (path and bytes), in path order."""
    h = hashlib.sha256()
    for p in [pack_dir / "pack.yaml", *use_case_files(pack_dir, manifest)]:
        h.update(str(p.relative_to(pack_dir)).encode() + b"\0" + p.read_bytes() + b"\0")
    return "sha256:" + h.hexdigest()


def find_packs(root: Path) -> List[Path]:
    return sorted(p.parent for p in root.glob("*/pack.yaml"))


SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def summary(doc: Dict[str, Any], pack_dir: Path) -> Dict[str, Any]:
    spec, v = doc["spec"], doc["spec"]["value"]
    est = illustrative_estimate(v)
    return {
        "slug": doc["metadata"]["slug"],
        "name": doc["metadata"]["name"],
        "function": doc["metadata"]["function"],
        "valueType": v["type"],
        "currency": v["currency"],
        "illustrative": {k: int(x) for k, x in est.items()},
        "confidence": v["confidence"],
        "products": [{"ref": p["ref"], "name": p["name"], "criticality": p["criticality"]} for p in spec["dataProducts"]],
        "metrics": len(spec["metrics"]),
        "regulations": spec.get("regulations", []),
    }


# ── the product catalogue: what a browser needs to search, link and import data products ──────────


def catalogue_rows(pack_dir: Path, manifest: Dict[str, Any]) -> List[Dict[str, str]]:
    index = pack_dir / manifest["spec"]["catalogue"]["index"]
    with index.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def _split(text: str, sep: str = ";") -> List[str]:
    return [t.strip() for t in (text or "").split(sep) if t.strip()]


def catalogue_document(pack_dir: Path, manifest: Dict[str, Any], cases: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Every data product with its facets, its upstream and downstream products (from the contracts' `consumes`), the
    use cases that need it, and the path and sha256 of its contract, so a reader can verify what it downloads.

    Deterministic: sorted, no timestamp. Raises ValueError for a contract that is missing or that consumes a product
    the pack does not hold, because a link that goes nowhere is worse than no link."""
    rows = catalogue_rows(pack_dir, manifest)
    by_contract: Dict[str, str] = {}
    contracts: Dict[str, Dict[str, Any]] = {}
    for r in rows:
        path = pack_dir.parent / r["contract"]
        if not path.is_file():
            raise ValueError(f"{r['id']}: contract file {r['contract']} is missing")
        doc = load_yaml(path)
        by_contract[doc["id"]] = r["id"]
        contracts[r["id"]] = {"doc": doc, "path": path}
    upstream: Dict[str, List[str]] = {}
    for pid, c in contracts.items():
        ups = []
        for dep in c["doc"].get("consumes") or []:
            target = by_contract.get(dep["productId"])
            if target is None:
                raise ValueError(f"{pid}: consumes {dep['productId']}, which is not in the pack")
            ups.append(target)
        upstream[pid] = sorted(set(ups))
    downstream: Dict[str, List[str]] = {pid: [] for pid in contracts}
    for pid, ups in upstream.items():
        for u in ups:
            downstream[u].append(pid)
    used_by: Dict[str, List[str]] = {pid: [] for pid in contracts}
    for case in cases:
        for p in case["products"]:
            used_by[p["ref"]].append(case["slug"])
    products = []
    for r in rows:
        pid = r["id"]
        raw = contracts[pid]["path"].read_bytes()
        products.append(
            {
                "id": pid,
                "name": r["name"],
                "layer": r["layer"],
                "domain": r["domain"],
                "subdomain": r["subdomain"],
                "kind": r["kind"],
                "refresh": r["refresh"],
                "classification": r["classification"],
                "aiTier": r["ai_tier"],
                "jurisdiction": r["jurisdiction"],
                "retention": r["retention"],
                "columns": int(r["columns"] or 0),
                "measures": int(r["measures"] or 0),
                "kpiMetrics": int(r["kpi_metrics"] or 0),
                "grain": r["grain"],
                "standards": _split(r["standards"]),
                "consumers": _split(r["consumers"]),
                "summary": r["summary"],
                "description": " ".join(str(contracts[pid]["doc"].get("description", "")).split()),
                "contractId": contracts[pid]["doc"]["id"],
                "contract": {"path": r["contract"], "sha256": "sha256:" + hashlib.sha256(raw).hexdigest(), "bytes": len(raw)},
                "upstream": upstream[pid],
                "downstream": sorted(downstream[pid]),
                "usedBy": sorted(used_by[pid]),
            }
        )
    products.sort(key=lambda p: p["id"])
    return {
        "apiVersion": "fluid.dev/industry/v1",
        "kind": "PackCatalogue",
        "pack": {"name": manifest["metadata"]["name"], "version": manifest["metadata"]["version"]},
        "products": products,
    }

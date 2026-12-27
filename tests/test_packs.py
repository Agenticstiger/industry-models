"""Tests for the pack tooling: the formula evaluator, the gate and the index.

The gate is tested against a COPY of the real Financial Services pack with one thing broken at a time, so
each rule is shown to fail for the right reason (and the real pack is shown to pass).
"""
import json
import shutil
import sys
from decimal import Decimal
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_index  # noqa: E402
import check_packs  # noqa: E402
import packlib  # noqa: E402

FS = ROOT / "financial-services"


@pytest.fixture
def pack(tmp_path, monkeypatch):
    """A small copy of the real pack: the manifest, the catalogue, the contracts the use cases read, and two use cases."""
    root = tmp_path / "repo"
    (root / "schemas").mkdir(parents=True)
    for s in (ROOT / "schemas").glob("*.json"):
        shutil.copy(s, root / "schemas" / s.name)
    dest = root / "financial-services"
    dest.mkdir()
    for name in ("pack.yaml", "catalogue.csv"):
        shutil.copy(FS / name, dest / name)
    for case in ("real-time-payment-fraud", "aml-alert-triage"):
        src = next((FS / "use-cases").rglob(f"{case}.usecase.yaml"))
        out = dest / "use-cases" / src.parent.name
        out.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, out / src.name)
    for pid in ("183", "195", "529", "370", "369", "522", "528", "525"):
        for layer in ("bronze", "silver", "gold"):
            for f in (FS / layer).glob(f"dp{pid}_*.fluid.yaml"):
                (dest / layer).mkdir(exist_ok=True)
                shutil.copy(f, dest / layer / f.name)
    monkeypatch.setattr(check_packs, "ROOT", root)
    packlib._METRICS.clear()
    return dest


def run(dest):
    errors, _warnings, n = check_pack(dest)
    return errors, n


def check_pack(dest):
    return check_packs.check_pack(dest)


def edit(dest, case, fn):
    f = next((dest / "use-cases").rglob(f"{case}.usecase.yaml"))
    doc = yaml.safe_load(f.read_text())
    fn(doc)
    f.write_text(yaml.safe_dump(doc, sort_keys=False))


def test_the_real_pack_passes():
    errors, _w, n = check_packs.check_pack(FS)
    assert errors == [] and n >= 30


def test_the_copy_passes(pack):
    assert run(pack) == ([], 2)


@pytest.mark.parametrize(
    "mutate, expect",
    [
        (lambda d: d["spec"]["dataProducts"][0].update(ref="DP999"), "not a product in this pack's catalogue"),
        (lambda d: d["spec"]["dataProducts"][0].update(name="Wrong Name"), "is named"),
        (lambda d: d["spec"]["metrics"][0]["from"].update(metric="no_such_metric"), "declares no metric named"),
        (lambda d: d["spec"]["metrics"][0]["from"].update(product="DP522"), "not one of the use case's data products"),
        (lambda d: d["spec"]["value"].update(formula="annual_payment_fraud_losses * ghost"), "not a driver"),
        (lambda d: d["spec"]["value"].update(formula="annual_payment_fraud_losses"), "is not used by the formula"),
        (lambda d: d["spec"]["value"].update(formula="__import__('os')"), "only numbers"),
        (lambda d: d["spec"]["value"].update(type="made_up_kind"), "is not one of"),
        (lambda d: d["spec"]["value"]["drivers"][1]["typical"].update(low=0.9), "low <= likely <= high"),
        (lambda d: d["spec"]["value"]["drivers"][1].pop("basis"), "basis"),
        (lambda d: d["metadata"].update(function="payments"), "folder"),
        (lambda d: [p.update(criticality="optional") for p in d["spec"]["dataProducts"]], "must be required"),
        (lambda d: d["spec"].pop("problem"), "problem"),
    ],
)
def test_each_rule_fails_for_the_right_reason(pack, mutate, expect):
    edit(pack, "real-time-payment-fraud", mutate)
    errors, _ = run(pack)
    assert any(expect in e for e in errors), errors


def test_an_assumption_requires_an_illustrative_pack(pack):
    m = yaml.safe_load((pack / "pack.yaml").read_text())
    m["spec"]["illustrative"] = False
    (pack / "pack.yaml").write_text(yaml.safe_dump(m, sort_keys=False))
    errors, _ = run(pack)
    assert any("illustrative must be true" in e for e in errors)


def test_a_duplicate_slug_is_refused(pack):
    src = next((pack / "use-cases").rglob("aml-alert-triage.usecase.yaml"))
    dup = pack / "use-cases" / "financial-crime" / "copy.usecase.yaml"
    dup.write_text(src.read_text())
    errors, _ = run(pack)
    assert any("also in" in e or "file name must be" in e for e in errors)


def test_formula_is_exact_and_safe():
    v = {"a": Decimal("0.1"), "b": Decimal("0.2")}
    assert packlib.evaluate("a + b", v) == Decimal("0.3")  # not 0.30000000000000004
    assert packlib.evaluate("-a * 3 + 10 / 4", v) == Decimal("2.2")
    for bad in ("a ** 2", "abs(a)", "a.real", "[a]", "'x'", "True", "a if b else a", "lambda: 1"):
        with pytest.raises(packlib.FormulaError):
            packlib.evaluate(bad, v)
    with pytest.raises(packlib.FormulaError):
        packlib.evaluate("a / (b - b)", v)


def test_estimate_uses_example_for_org_drivers_and_typical_for_assumptions():
    value = {
        "formula": "base * share",
        "drivers": [{"id": "base", "example": 1000}, {"id": "share", "typical": {"low": 0.1, "likely": 0.2, "high": 0.5}}],
    }
    assert packlib.illustrative_estimate(value) == {"low": 100, "mostLikely": 200, "high": 500}


def test_index_is_deterministic_and_current():
    a, b = build_index.build(), build_index.build()
    assert a == b
    assert (ROOT / "pack-index.json").read_text(encoding="utf-8") == json.dumps(a, indent=2, ensure_ascii=False) + "\n"
    pack = next(p for p in a["packs"] if p["name"] == "financial-services")  # packs are listed by name
    assert pack["products"] == 608 and len(pack["useCases"]) >= 30 and pack["digest"].startswith("sha256:")


def test_digest_changes_when_a_use_case_changes(pack):
    m = packlib.load_yaml(pack / "pack.yaml")
    before = packlib.digest(pack, m)
    edit(pack, "aml-alert-triage", lambda d: d["spec"].update(problem=d["spec"]["problem"] + " Edited."))
    assert packlib.digest(pack, m) != before


def test_bundle_matches_the_digest_in_the_index():
    import hashlib

    index = json.loads((ROOT / "pack-index.json").read_text(encoding="utf-8"))
    for entry in index["packs"]:
        raw = (ROOT / entry["bundle"]).read_bytes()
        assert "sha256:" + hashlib.sha256(raw).hexdigest() == entry["bundleDigest"]
        bundle = json.loads(raw)
        assert {u["metadata"]["slug"] for u in bundle["useCases"]} == {u["slug"] for u in entry["useCases"]}
        assert all(p["name"] for u in entry["useCases"] for p in u["products"])


def test_catalogue_is_consistent_with_the_index_the_contracts_and_the_use_cases():
    import hashlib

    index = json.loads((ROOT / "pack-index.json").read_text(encoding="utf-8"))
    for entry in index["packs"]:
        raw = (ROOT / entry["catalogue"]).read_bytes()
        assert "sha256:" + hashlib.sha256(raw).hexdigest() == entry["catalogueDigest"]
        assert entry["kinds"] == ["UseCase", "DataProduct"]
        catalogue = json.loads(raw)
        products = {p["id"]: p for p in catalogue["products"]}
        assert len(products) == entry["products"]
        for pid, p in products.items():
            assert hashlib.sha256((ROOT / p["contract"]["path"]).read_bytes()).hexdigest() == p["contract"]["sha256"][7:]
            for up in p["upstream"]:  # a link is the same fact seen from both ends
                assert pid in products[up]["downstream"]
            for down in p["downstream"]:
                assert pid in products[down]["upstream"]
        uses = {(ref["ref"], u["slug"]) for u in entry["useCases"] for ref in u["products"]}
        assert uses == {(pid, slug) for pid, p in products.items() for slug in p["usedBy"]}


def test_a_consumed_product_that_is_not_in_the_pack_is_refused_and_a_good_one_links_both_ways(tmp_path):
    pack = tmp_path / "mini"
    (pack / "bronze").mkdir(parents=True)

    def contract(pid, consumes):
        c = "".join(f"- productId: {c}\n  exposeId: e\n" for c in consumes)
        (pack / "bronze" / f"{pid.lower()}.fluid.yaml").write_text(f"id: bronze.t.{pid.lower()}_v1\nname: {pid}\ndescription: d\n" + (f"consumes:\n{c}" if c else ""), encoding="utf-8")

    header = "id,name,layer,domain,subdomain,kind,refresh,classification,ai_tier,jurisdiction,retention,columns,measures,kpi_metrics,upstream_products,grain,standards,consumers,summary,contract\n"
    row = lambda pid: f"{pid},{pid},bronze,D,S,table,daily,internal,open,EU,P1Y,1,0,0,0,g,A; B,x; y,s,mini/bronze/{pid.lower()}.fluid.yaml\n"  # noqa: E731
    (pack / "catalogue.csv").write_text(header + row("DP001") + row("DP002"), encoding="utf-8")
    manifest = {"metadata": {"name": "mini", "version": "1.0.0"}, "spec": {"catalogue": {"index": "./catalogue.csv"}}}
    contract("DP001", [])
    contract("DP002", ["bronze.t.dp001_v1"])
    doc = packlib.catalogue_document(pack, manifest, [{"slug": "uc", "products": [{"ref": "DP001"}]}])
    one, two = doc["products"]
    assert (one["downstream"], two["upstream"], one["usedBy"], two["usedBy"]) == (["DP002"], ["DP001"], ["uc"], [])
    assert one["standards"] == ["A", "B"] and one["consumers"] == ["x", "y"]
    contract("DP002", ["bronze.t.ghost_v1"])
    with pytest.raises(ValueError, match="ghost"):
        packlib.catalogue_document(pack, manifest, [])
    (pack / "bronze" / "dp002.fluid.yaml").unlink()
    with pytest.raises(ValueError, match="missing"):
        packlib.catalogue_document(pack, manifest, [])

"""Tests for tools/site_export: the website's per-industry JSON (site contract v1).

The real packs are compiled and must pass every stage 1 check, in production and preview mode. Then one rule at a time
is broken in a copy of the files, to show each check fails for the right reason.
"""
import copy
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "site_export"))
import build_site_bundle as bsb  # noqa: E402
import check_site_bundle as csb  # noqa: E402
import schemas  # noqa: E402
from jsonschema import Draft202012Validator  # noqa: E402


@pytest.fixture(scope="module")
def production():
    files, _ = bsb.build(ROOT, "production")
    return files


@pytest.mark.parametrize("mode", ["production", "preview"])
def test_real_packs_pass_every_check(mode):
    rows, _ = csb.check(ROOT, mode, {})
    failed = [r for r in rows if not r[2]]
    assert not failed, failed


def test_health_care_carries_its_notice(production):
    assert production["health/industry.json"]["copy"]["notice"].startswith("Not for clinical decisions. ")


def test_registry_lists_live_industries_and_tiles(production):
    reg = {e["id"]: e for e in production["index.json"]["industries"]}
    assert reg["fs"]["status"] == "live" and reg["fs"]["stats"] == {"products": 608, "domains": 14, "sectors": 13, "useCases": 120}
    assert reg["telco-towers"]["status"] == "live" and reg["telco-towers"]["stats"]["products"] == 170
    assert reg["energy-utilities"]["status"] == "live" and reg["energy-utilities"]["stats"]["products"] == 332
    # Health Care went live with its P1 release on 24 Nov 2026, so its teaser tile is gone.
    assert reg["health"]["status"] == "live" and reg["health"]["stats"]["products"] == 400
    # Telecommunications went live with its R1 release on 1 Dec 2026, so its teaser tile is gone; R2 added
    # the other 177 products and 20 use cases (120 use cases in all).
    assert reg["telco"]["status"] == "live" and reg["telco"]["group"] == "vertical"
    assert reg["telco"]["stats"]["products"] == 528 and reg["telco"]["stats"]["useCases"] == 120
    # Shipping and Logistics went live with its R1 release on 7 Dec 2026: 234 products,
    # 120 value-reviewed use cases. R2 (14 Dec 2026) adds 217 products: 451, the same 120 use cases.
    assert reg["shipping"]["status"] == "live" and reg["shipping"]["group"] == "vertical"
    assert reg["shipping"]["stats"]["products"] == 451 and reg["shipping"]["stats"]["useCases"] == 120
    # Finance and Procurement, the fifth horizontal, went live with its R1 release on 14 Dec 2026:
    # R1 139 products, 120 use cases; R2 adds 57 products and the Shipping ring (12 products, 12
    # use cases): 208 products, 132 value-reviewed use cases.
    assert reg["finance-procurement"]["status"] == "live" and reg["finance-procurement"]["group"] == "horizontal"
    assert reg["finance-procurement"]["stats"]["products"] == 208 and reg["finance-procurement"]["stats"]["useCases"] == 132
    assert {e["id"] for e in production["index.json"]["industries"] if e["status"] == "teaser"} == {"other"}
    assert [e["id"] for e in production["index.json"]["industries"]][:2] == ["fs", "telco-towers"]


def test_fs_keeps_the_ids_live_links_use(production):
    ind = production["fs/industry.json"]
    assert [d["id"] for d in ind["domains"]][:3] == ["master", "channels", "lending"]
    assert ind["featured"]["deepDives"] == ["DP512"]
    assert production["fs/products.json"]["products"]["DP512"]["domain"] == "master"
    gaps = {s["id"]: s["gap"]["id"] for s in ind["sectors"] if s.get("gap")}
    assert gaps == {"insurance-bancassurance": "G01", "leasing-asset-finance": "G03"}


def test_currency_on_every_value(production):
    for ind, cur in (("fs", "EUR"), ("telco-towers", "EUR"), ("energy-utilities", "EUR")):
        assert production[f"{ind}/industry.json"]["currency"] == cur
        assert all(u["worth"]["currency"] == cur for u in production[f"{ind}/usecases.json"]["useCases"] if u["worth"])


def test_evidence_templates_use_known_facts(production):
    for ind in ("fs", "telco-towers", "energy-utilities"):
        for r in production[f"{ind}/regulations.json"]["regulations"]:
            for a in r["asks"]:
                assert set(re.findall(r"\{(\w+)\}", a["evidence"])) <= csb.FACTS, (ind, r["id"], a["ref"])


def test_deterministic(production):
    again, _ = bsb.build(ROOT, "production")
    assert {k: bsb.canonical(v) for k, v in production.items()} == {k: bsb.canonical(v) for k, v in again.items()}


def errors(rel, obj):
    return list(Draft202012Validator(schemas.schema_for(rel)).iter_errors(obj))


def test_schema_refuses_an_unlisted_field(production):
    p = copy.deepcopy(production["fs/products.json"])
    p["products"]["DP512"]["contractPath"] = "financial-services/silver/dp512.fluid.yaml"
    assert errors("fs/products.json", p), "a field outside the allowlist must fail"


def test_schema_refuses_an_unknown_status(production):
    idx = copy.deepcopy(production["index.json"])
    idx["industries"][0]["status"] = "beta"
    assert errors("index.json", idx)


def test_own_regulation_needs_its_text(production):
    r = copy.deepcopy(production["telco-towers/regulations.json"])
    del r["regulations"][0]["asks"][0]["ask"]
    assert errors("telco-towers/regulations.json", r)


def test_scan_finds_an_email():
    hits = [label for _, s in csb.strings({"owner": {"team": "x", "contact": "someone@example.com"}}) for label, rx in csb.SCAN if rx.search(s)]
    assert "email address" in hits


def test_link_ids_check_catches_a_removed_product(production):
    fs = {k.split("/", 1)[1]: v for k, v in production.items() if k.startswith("fs/")}
    old = copy.deepcopy(fs)
    old["products.json"]["products"]["DP999"] = dict(old["products.json"]["products"]["DP512"])
    gone = {k: csb.ids_of(old)[k] - csb.ids_of(fs)[k] for k in ("product",)}
    assert gone["product"] == {"DP999"}


def test_hidden_industry_ships_nothing(tmp_path, monkeypatch):
    real = bsb.load_config

    def hide_towers(repo, pack):
        cfg = real(repo, pack)
        if pack == "tower-management":
            cfg["site"]["status"] = "hidden"
        return cfg

    monkeypatch.setattr(bsb, "load_config", hide_towers)
    files, _ = bsb.build(ROOT, "production")
    assert not any(k.startswith("telco-towers/") for k in files)
    assert "telco-towers" not in {e["id"] for e in files["index.json"]["industries"]}


def test_preview_without_badge_is_invisible_in_production(monkeypatch):
    real = bsb.load_config

    def preview_towers(repo, pack):
        cfg = real(repo, pack)
        if pack == "tower-management":
            cfg["site"]["status"] = "preview"
        return cfg

    monkeypatch.setattr(bsb, "load_config", preview_towers)
    prod, _ = bsb.build(ROOT, "production")
    prev, _ = bsb.build(ROOT, "preview")
    assert "telco-towers" not in {e["id"] for e in prod["index.json"]["industries"]}
    assert not any(k.startswith("telco-towers/") for k in prod)
    assert any(k.startswith("telco-towers/") for k in prev)


# ── Groups: verticals (industries) and horizontals (such as CVM and Marketing, which run across industries) ───────────
HORIZONTALS = {"cvm-marketing", "contact-centre", "cyber-resilience", "hr-workforce", "finance-procurement"}


@pytest.fixture(scope="module")
def horizontal_preview():
    """The preview build with the hidden CVM and Marketing pack shown, as a branch preview would show it."""
    files, _ = bsb.build(ROOT, "preview", overrides={"cvm-marketing": "preview"})
    return files


def test_every_registry_entry_and_industry_names_its_group(production):
    for e in production["index.json"]["industries"]:
        # CVM and Marketing (live 22 Nov 2026) and Contact Centre and Service (live 23 Nov 2026) are the horizontals;
        # every other industry and teaser is a vertical
        assert e["group"] == ("horizontal" if e["id"] in HORIZONTALS else "vertical"), e["id"]
    for ind in ("fs", "telco-towers", "energy-utilities"):
        assert production[f"{ind}/industry.json"]["group"] == "vertical"
        assert not any("kind" in p or "scope" in p for p in production[f"{ind}/products.json"]["products"].values())


def test_a_horizontal_carries_its_group_and_product_kinds(horizontal_preview):
    reg = {e["id"]: e for e in horizontal_preview["index.json"]["industries"]}
    cvm = reg["cvm-marketing"]
    assert cvm["group"] == "horizontal" and cvm["status"] in ("preview", "live") and cvm["slug"] == "cvm-and-marketing"
    assert horizontal_preview["cvm-marketing/industry.json"]["group"] == "horizontal"
    sectors = {s["id"] for s in horizontal_preview["cvm-marketing/industry.json"]["sectors"]}
    prods = horizontal_preview["cvm-marketing/products.json"]["products"]
    assert {p["kind"] for p in prods.values()} == set(bsb.KINDS)
    assert {p["scope"] for p in prods.values()} <= sectors | {"universal"}
    assert all(p["scope"] == "universal" for p in prods.values() if p["kind"] == "core"), "a core product serves every industry"
    for sid in sectors - {"cross-industry"}:
        assert any(p["kind"] == "overlay" and p["scope"] == sid for p in prods.values()), f"no overlay for {sid}"
    assert prods["DP059"]["kind"] == "core"  # the featured deep dive, Customer Context for Agents
    # The other industries are exactly as in a plain preview build.
    plain, _ = bsb.build(ROOT, "preview")
    assert {k: bsb.canonical(v) for k, v in plain.items() if not k.startswith("cvm-marketing/") and k != "index.json"} == \
        {k: bsb.canonical(v) for k, v in horizontal_preview.items() if not k.startswith("cvm-marketing/") and k != "index.json"}


def test_horizontal_preview_passes_every_check():
    rows, _ = csb.check(ROOT, "preview", {}, {"cvm-marketing": "preview"})
    failed = [r for r in rows if not r[2]]
    assert not failed, failed
    assert any(r[0] == "cvm-marketing" for r in rows)


def test_status_override_applies_in_preview_only():
    # A production build ignores overrides: it is byte for byte the build without one.
    prod_o, _ = bsb.build(ROOT, "production", overrides={"cvm-marketing": "preview"})
    prod, _ = bsb.build(ROOT, "production")
    assert {k: bsb.canonical(v) for k, v in prod_o.items()} == {k: bsb.canonical(v) for k, v in prod.items()}


def test_status_override_never_makes_anything_live():
    assert bsb.parse_overrides(["cvm-marketing=preview"]) == {"cvm-marketing": "preview"}
    for bad in (["cvm-marketing=live"], ["cvm-marketing"], ["=preview"]):
        with pytest.raises(SystemExit):
            bsb.parse_overrides(bad)
    with pytest.raises(SystemExit):
        bsb.build(ROOT, "preview", overrides={"no-such-pack": "preview"})


def test_schema_refuses_an_unknown_group_or_kind(horizontal_preview):
    idx = copy.deepcopy(horizontal_preview["index.json"])
    idx["industries"][0]["group"] = "diagonal"
    assert errors("index.json", idx)
    p = copy.deepcopy(horizontal_preview["cvm-marketing/products.json"])
    p["products"]["DP059"]["kind"] = "seam"
    assert errors("cvm-marketing/products.json", p)


def test_contract_labels_reads_only_the_top_level_block(tmp_path):
    f = tmp_path / "c.fluid.yaml"
    f.write_text("id: x\nlabels:\n  product-kind: overlay\n  industry-scope: telco\n  long: a value that\n    runs on\nexposes:\n- labels:\n    product-kind: core\n")
    assert bsb.contract_labels(f) == {"product-kind": "overlay", "industry-scope": "telco", "long": "a value that runs on"}


# ── The lifecycle view: a horizontal's second view (the customer lifecycle ring, #<id>--lifecycle) beside Core and Rings.
# On by default (CVM and Marketing keeps it); site.lifecycle_view: false keeps a horizontal to Core and Rings alone (the
# contact-centre horizontal). The website reads industry.json lifecycleView; verticals carry nothing.
def with_site(monkeypatch, pack, **site):
    real = bsb.load_config

    def patched(repo, p):
        cfg = real(repo, p)
        if p == pack:
            cfg["site"].update(site)
        return cfg

    monkeypatch.setattr(bsb, "load_config", patched)


def test_cvm_keeps_the_lifecycle_view_by_default(production):
    assert production["cvm-marketing/industry.json"]["lifecycleView"] is True  # its industry.yaml says nothing: the default
    for ind in ("fs", "telco-towers", "energy-utilities"):
        assert "lifecycleView" not in production[f"{ind}/industry.json"], f"{ind}: a vertical has no lifecycle view"
    assert not any("lifecycleView" in e for e in production["index.json"]["industries"]), "the registry does not carry it"


def test_lifecycle_view_true_compiles_exactly_the_default(monkeypatch, production):
    with_site(monkeypatch, "cvm-marketing", lifecycle_view=True)
    on, _ = bsb.build(ROOT, "production")
    assert {k: bsb.canonical(v) for k, v in on.items()} == {k: bsb.canonical(v) for k, v in production.items()}


def test_a_horizontal_without_the_lifecycle_view_compiles_it_and_nothing_else_changes(monkeypatch, production):
    # CVM's pack stands in for a horizontal that sets site.lifecycle_view: false, as the contact centre does.
    with_site(monkeypatch, "cvm-marketing", lifecycle_view=False)
    off, _ = bsb.build(ROOT, "production")
    assert off["cvm-marketing/industry.json"]["lifecycleView"] is False
    changed = sorted(k for k in production if bsb.canonical(production[k]) != bsb.canonical(off[k]))
    assert set(off) == set(production) and changed == ["cvm-marketing/industry.json", "index.json"], changed
    a, b = copy.deepcopy(production["cvm-marketing/industry.json"]), copy.deepcopy(off["cvm-marketing/industry.json"])
    a.pop("lifecycleView"), b.pop("lifecycleView")
    assert bsb.canonical(a) == bsb.canonical(b), "only the flag differs"
    ia, ib = copy.deepcopy(production["index.json"]), copy.deepcopy(off["index.json"])
    for idx in (ia, ib):
        next(e for e in idx["industries"] if e["id"] == "cvm-marketing")["files"].pop("industry.json")
    assert bsb.canonical(ia) == bsb.canonical(ib), "the registry differs only in that file's hash"
    rows, _ = csb.check(ROOT, "production", {})
    failed = [r for r in rows if not r[2]]
    assert not failed, failed


def test_lifecycle_view_is_a_horizontal_boolean():
    assert bsb.lifecycle_view_of({}, "horizontal", "x") is True
    assert bsb.lifecycle_view_of({"lifecycle_view": False}, "horizontal", "x") is False
    assert bsb.lifecycle_view_of({}, "vertical", "x") is bsb.U
    for site, group in (({"lifecycle_view": False}, "vertical"), ({"lifecycle_view": "no"}, "horizontal"), ({"lifecycle_view": None}, "horizontal")):
        with pytest.raises(SystemExit):
            bsb.lifecycle_view_of(site, group, "x")


def test_schema_holds_lifecycle_view_to_a_horizontal_boolean(production):
    fs = copy.deepcopy(production["fs/industry.json"])
    fs["lifecycleView"] = True
    assert errors("fs/industry.json", fs), "a vertical has no lifecycle view"
    cvm = copy.deepcopy(production["cvm-marketing/industry.json"])
    cvm["lifecycleView"] = False
    assert not errors("cvm-marketing/industry.json", cvm)
    cvm["lifecycleView"] = "false"
    assert errors("cvm-marketing/industry.json", cvm)


# ── Deep dives: personal data kept to named readers by column restrictions (enforced by fluid apply), not only masking ──
def test_restricted_columns_reads_allow_lists_and_gateway_denials():
    ex = {"contract": {"schema": [{"name": n} for n in ("a", "b", "c", "d", "e", "_audit")]},
          "policy": {"authz": {"columnRestrictions": [
              {"principal": "group:x-general-consumers", "columns": ["a"], "access": "deny"},  # one group denied: others still read
              {"principal": "group:x-data-stewards", "columns": ["e", "c", "_audit"], "access": "allow"},
              {"principal": "serviceaccount:x-ai-agent-gateway", "columns": ["b"], "access": "deny"},
              {"principal": "group:x-ai-agent-gateway", "columns": ["zz"], "access": "deny"}]}}}
    assert bsb.restricted_columns(ex) == ["b", "c", "e"], "contract column order; unknown and system columns left out"
    assert bsb.restricted_columns({"contract": {"schema": [{"name": "a"}]}}) == []


def test_every_deep_dive_lists_its_restricted_columns(production):
    for k, dd in production.items():
        if "/deepdive/" not in k:
            continue
        cols = {c["name"] for c in dd["columns"]}
        assert isinstance(dd["compliance"]["restricted"], list) and set(dd["compliance"]["restricted"]) <= cols, k
    dd = production["cvm-marketing/deepdive/DP059.json"]
    pii = [c["name"] for c in dd["columns"] if c["sensitivity"] == "pii"]
    masked = {m["column"] for m in dd["compliance"]["masking"]}
    assert pii and all(c in masked or c in dd["compliance"]["restricted"] for c in pii), "DP059 keeps every personal-data field to named readers"
    assert production["fs/deepdive/DP512.json"]["compliance"]["restricted"] == ["customer_id", "person_id", "contact_id", "merged_into_customer_id"]
    bad = copy.deepcopy(dd)
    bad["compliance"]["restricted"] = "person_id"
    assert errors("cvm-marketing/deepdive/DP059.json", bad)

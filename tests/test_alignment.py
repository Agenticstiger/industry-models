"""Tests of the standards-alignment tools (tools/align): the gate, the proposer, AI-assisted curation and the stable rule."""
import importlib.util
import json
import os
import sys

import pytest
import yaml

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALIGN = os.path.join(REPO, "tools", "align")
sys.path.insert(0, ALIGN)
import alignlib as A  # noqa: E402
import check_alignment as C  # noqa: E402
import propose as P  # noqa: E402

PRODUCTS = {  # id -> (name, subdomain, standards, columns)
    "DP001": ("Customer Account", "Accounts", "TM Forum TMF666 Account Management", ["customer_id", "balance"]),
    "DP002": ("Invoice Register", "Billing", "", ["invoice_id", "amount"]),
    "DP003": ("Network Weather Log", "Network", "", ["cell_id"]),
}
TERMS = [
    {"id": "tstd:Account", "label": "Account", "kind": "class", "parent": None, "iri": "https://x.test/Account"},
    {"id": "tstd:Invoice", "label": "Invoice", "kind": "class", "parent": None, "iri": "https://x.test/Invoice"},
    {"id": "tstd:Customer", "label": "Customer", "kind": "class", "parent": None, "iri": "https://x.test/Customer"},
    {"id": "tstd:Customer.id", "label": "Customer.id", "kind": "property", "parent": "tstd:Customer",
     "iri": "https://x.test/Customer.id"},
]
TMF_TERMS = [{"id": "tmf666:BillingAccount", "label": "Billing Account", "kind": "class", "parent": None,
              "iri": "https://x.test/BillingAccount"},
             {"id": "tmf666:BillingAccountEvent", "label": "Billing Account Event", "kind": "class", "parent": None,
              "iri": "https://x.test/BillingAccountEvent"}]


def make_root(tmp_path, rows=None, terms=TERMS, config_extra=None):
    root = tmp_path / "root"
    pack = root / "demo"
    (pack / "bronze").mkdir(parents=True)
    (pack / "alignment").mkdir()
    for pid, (name, sub, std, cols) in PRODUCTS.items():
        d = {"id": f"bronze.demo.{pid.lower()}_v1", "name": name, "labels": {"taxonomy-id": pid.lower(), "standards": std},
             "metadata": {"businessContext": {"subdomain": sub}},
             "exposes": [{"exposeId": name, "contract": {"schema": [{"name": c} for c in cols]}}]}
        (pack / "bronze" / f"{pid.lower()}.fluid.yaml").write_text(yaml.safe_dump(d))
    std = {"id": "tstd", "role": "primary", "file": "tstd.sssom.tsv",
           "column_map": {"customer_id": "tstd:Customer.id", "invoice_id": "tstd:Invoice.id"},
           "anchors": {}}
    std.update(config_extra or {})
    cfg = {"pack": "demo", "subject_prefix": "dm", "standards": [std]}
    (pack / "alignment" / "config.yaml").write_text(yaml.safe_dump(cfg))
    sd = root / "standards" / "tstd"
    sd.mkdir(parents=True)
    (sd / "index.json").write_text(json.dumps({"standard": "tstd", "prefixes": {"tstd": "https://x.test/", "tmf666": "https://x.test/"},
                                                "terms": terms}))
    if rows is None:
        rows = valid_rows()
    meta = A.make_meta(cfg, std, {"tstd": "https://x.test/"})
    A.write_sssom(str(pack / "alignment" / "tstd.sssom.tsv"), meta, rows)
    return root


def valid_rows():
    r = A.row
    return [r("dm:DP001", "Customer Account", "product", "skos:exactMatch", "tstd:Account", "Account",
              "semapv:ManualMappingCuration", 1.0, "curated"),
            r("dm:DP001.customer_id", "customer_id", "column", "skos:closeMatch", "tstd:Customer.id", "Customer.id",
              "semapv:LexicalMatching", 0.8, "column map"),
            r("dm:DP002", "Invoice Register", "product", "skos:closeMatch", "tstd:Invoice", "Invoice",
              "semapv:LexicalMatching", 0.8, "key column"),
            r("dm:DP003", "Network Weather Log", "product", "skos:exactMatch", A.NO_TERM, "", "semapv:LexicalMatching",
              "", "nothing matches")]


def run(root, write=False):
    return C.check_pack(str(root), "demo", None, write)


def test_valid_set_passes_and_coverage_roundtrips(tmp_path):
    root = make_root(tmp_path)
    errs, _, doc = run(root, write=True)
    assert errs == []
    cov = doc["standards"]["tstd"]
    assert (cov["in_scope"], cov["aligned"], cov["no_term_found"]) == (3, 2, 1)
    assert cov["by_predicate"] == {"exactMatch": 1, "closeMatch": 1} and cov["related"] == 0
    assert cov["status"] == "preview" and doc["status"] == "preview"       # decided, but never reviewed
    assert run(root)[0] == []                       # check mode: coverage.json is current
    cov_path = root / "demo" / "alignment" / "coverage.json"
    stale = json.loads(cov_path.read_text())
    stale["standards"]["tstd"]["aligned"] = 3
    cov_path.write_text(json.dumps(stale))
    assert any("stale" in e for e in run(root)[0])  # and a stale one fails


def test_unknown_object_fails(tmp_path):
    rows = valid_rows()
    rows[2]["object_id"] = "tstd:Nope"
    errs = run(make_root(tmp_path, rows))[0]
    assert any("tstd:Nope" in e and "not a term" in e for e in errs)


def test_missing_product_fails(tmp_path):
    errs = run(make_root(tmp_path, valid_rows()[:3]))[0]
    assert any("DP003" in e and "no row" in e for e in errs)


def test_unknown_subject_and_column_fail(tmp_path):
    rows = valid_rows() + [A.row("dm:DP009", "x", "product", "skos:closeMatch", "tstd:Account", "Account",
                                 "semapv:LexicalMatching", 0.5, ""),
                           A.row("dm:DP001.ghost", "ghost", "column", "skos:closeMatch", "tstd:Account", "Account",
                                 "semapv:LexicalMatching", 0.5, "")]
    errs = run(make_root(tmp_path, rows))[0]
    assert any("DP009" in e for e in errs) and any("ghost" in e for e in errs)


def test_double_exact_match_fails(tmp_path):
    rows = valid_rows() + [A.row("dm:DP001", "Customer Account", "product", "skos:exactMatch", "tstd:Invoice", "Invoice",
                                 "semapv:LexicalMatching", 0.9, "")]
    errs = run(make_root(tmp_path, rows))[0]
    assert any("skos:exactMatch to 2 terms" in e for e in errs)


def test_duplicate_row_fails(tmp_path):
    rows = valid_rows()
    errs = run(make_root(tmp_path, rows + [dict(rows[2])]))[0]
    assert any("duplicate" in e for e in errs)


def test_incomplete_header_fails(tmp_path):
    root = make_root(tmp_path)
    p = root / "demo" / "alignment" / "tstd.sssom.tsv"
    p.write_text("\n".join(l for l in p.read_text().splitlines() if not l.startswith("# license")) + "\n")
    assert any("license" in e for e in run(root)[0])


def test_packs_without_config_are_not_errors(tmp_path, capsys):
    root = make_root(tmp_path)
    (root / "other" / "bronze").mkdir(parents=True)
    (root / "other" / "bronze" / "a.fluid.yaml").write_text(yaml.safe_dump({"labels": {"taxonomy-id": "dp1"}}))
    run(root, write=True)
    assert C.main(["--root", str(root)]) == 0
    out = capsys.readouterr().out
    assert "other" in out and "not yet aligned" in out


def triples(rows, subject=None):
    return [(r["subject_id"], r["predicate_id"], r["object_id"]) for r in rows
            if subject is None or r["subject_id"] == subject]


def test_curated_row_survives_propose(tmp_path):
    root = make_root(tmp_path)
    std, meta, rows, stat, bad, path, nkept = P.propose(str(root), "demo", "tstd")
    assert nkept == 1
    cur = [r for r in rows if r["mapping_justification"] == "semapv:ManualMappingCuration"]
    assert triples(cur) == [("dm:DP001", "skos:exactMatch", "tstd:Account")]
    # DP001 is curated: nothing else is proposed for the product itself, though its column still is
    assert triples(rows, "dm:DP001") == [("dm:DP001", "skos:exactMatch", "tstd:Account")]
    assert triples(rows, "dm:DP001.customer_id") == [("dm:DP001.customer_id", "skos:exactMatch", "tstd:Customer.id")]
    # uncurated products are proposed afresh: DP002 by its label, DP003 has no evidence
    assert triples(rows, "dm:DP002") == [("dm:DP002", "skos:exactMatch", "tstd:Invoice")]
    assert triples(rows, "dm:DP003") == [("dm:DP003", "skos:exactMatch", A.NO_TERM)]
    assert "tstd:Invoice.id" in bad          # a curated term the index does not hold is reported, not used
    P.main(["--pack", "demo", "--standard", "tstd", "--root", str(root)])
    assert run(root, write=True)[0] == []   # the written proposal is itself a valid alignment
    meta2, rows2, _ = A.read_sssom(str(root / "demo" / "alignment" / "tstd.sssom.tsv"))
    assert ("dm:DP001", "skos:exactMatch", "tstd:Account") in triples(rows2)


def test_curated_survives_even_when_evidence_disagrees(tmp_path):
    rows = valid_rows()
    rows[3] = A.row("dm:DP003", "Network Weather Log", "product", "skos:relatedMatch", "tstd:Customer", "Customer",
                    "semapv:MappingReview", 0.9, "reviewed")
    root = make_root(tmp_path, rows, config_extra={"anchors": {"Network": "tstd:Account"}})
    _, _, out, _, _, _, nkept = P.propose(str(root), "demo", "tstd")
    assert nkept == 2 and triples(out, "dm:DP003") == [("dm:DP003", "skos:relatedMatch", "tstd:Customer")]


def test_propose_citation_evidence(tmp_path):
    root = make_root(tmp_path, terms=TERMS + TMF_TERMS,
                     config_extra={"citations": [{"match": r"TMF\s?(\d{3})", "prefix": "tmf{1}"}]})
    _, _, rows, _, _, _, _ = P.propose(str(root), "demo", "tstd")
    # DP001 is curated in the fixture; blank the file to see the proposal
    p = root / "demo" / "alignment" / "tstd.sssom.tsv"
    meta, _, _ = A.read_sssom(str(p))
    A.write_sssom(str(p), meta, [])
    _, _, rows, stat, _, _, _ = P.propose(str(root), "demo", "tstd")
    got = triples(rows, "dm:DP001")
    # customer_id is not the product's own key (no primary-key tag): no product-level Customer row
    assert not any(o == "tstd:Customer" for _, _, o in got)
    assert got == [("dm:DP001", "skos:relatedMatch", "tmf666:BillingAccount")]  # cited TMF666, not the Event class
    assert P.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--dry-run"]) == 0
    assert A.read_sssom(str(p))[1] == []                                      # dry run wrote nothing


def test_propose_anchor_and_label(tmp_path):
    root = make_root(tmp_path, config_extra={"anchors": {"Network": "tstd:Account"}})
    p = root / "demo" / "alignment" / "tstd.sssom.tsv"
    meta, _, _ = A.read_sssom(str(p))
    A.write_sssom(str(p), meta, [])
    _, _, rows, _, _, _, _ = P.propose(str(root), "demo", "tstd")
    assert triples(rows, "dm:DP002") == [("dm:DP002", "skos:exactMatch", "tstd:Invoice")]
    assert triples(rows, "dm:DP003") == [("dm:DP003", "skos:broadMatch", "tstd:Account")]
    assert all(r["mapping_justification"] == "semapv:LexicalMatching" for r in rows)


# ------------------------------------------------------------------ the evidence rules: a product matches what one row IS
KEY_TERMS = [
    {"id": "tstd:Customer", "label": "Customer", "kind": "class", "parent": None, "iri": "https://x.test/Customer"},
    {"id": "tstd:Customer.id", "label": "id", "kind": "property", "parent": "tstd:Customer", "iri": None},
    {"id": "tstd:Account", "label": "Account", "kind": "class", "parent": None, "iri": "https://x.test/Account"},
    {"id": "tstd:Account.id", "label": "id", "kind": "property", "parent": "tstd:Account", "iri": None},
    {"id": "tstd:Milestone", "label": "Milestone", "kind": "class", "parent": None, "iri": "https://x.test/Milestone"},
    {"id": "tstd:Milestone.id", "label": "id", "kind": "property", "parent": "tstd:Milestone", "iri": None},
    {"id": "tmf666:BillingAccount", "label": "Billing Account", "kind": "class", "parent": None, "iri": None},
    {"id": "tmf666:Milestone", "label": "Milestone", "kind": "class", "parent": None, "iri": None},
    {"id": "tmf666:Note", "label": "Note", "kind": "class", "parent": None, "iri": None},
]
# id -> (name, layer, grain, standards, [(column, tag)], uniqueness selector)
KEY_PRODUCTS = {
    "DP001": ("Social Tariff Enrolment", "bronze", "One row per enrolment", "", [("enrolment_id", "primary-key"), ("customer_id", "foreign-key")], ""),
    "DP002": ("Customer Profile Record", "bronze", "One row per customer", "", [("customer_id", "primary-key")], ""),
    "DP003": ("Customer Spend Monthly", "silver", "One row per customer per month", "", [("customer_id", "primary-key")], ""),
    "DP004": ("Customer Churn Propensity", "gold", "One row per customer", "", [("customer_id", "primary-key")], ""),
    "DP005": ("Customer Account Link", "bronze", "One row per link", "", [("link_ref", None), ("customer_id", None), ("account_id", None)], "customer_id,account_id,changed_at"),
    "DP006": ("Customer Versions", "bronze", "One row per customer version", "", [("customer_id", None), ("changed_at", None)], "customer_id,changed_at"),
    "DP007": ("Customer Loads", "bronze", "One row per load", "", [("customer_id", None), ("load_ts", None)], "customer_id,load_ts"),
    "DP008": ("Billing Notes Archive", "bronze", "One row per note", "TM Forum TMF666 Account Management",
              [("note_id", "primary-key"), ("account_id", "foreign-key")], ""),
    "DP009": ("Milestone Plan", "bronze", "One row per plan", "TM Forum TMF666 Milestone Management", [("plan_id", "primary-key")], ""),
    "DP010": ("Account", "bronze", "One row per account", "", [("account_id", "primary-key")], ""),
    "DP011": ("Milestone", "bronze", "One row per milestone", "", [("milestone_ref", "primary-key")], ""),
    "DP012": ("Billing Account Register", "bronze", "One row per billing account", "TM Forum TMF666 Account Management",
              [("customer_id", "primary-key")], ""),
}


def make_key_root(tmp_path):
    root = tmp_path / "kroot"
    pack = root / "demo"
    (pack / "alignment").mkdir(parents=True)
    for pid, (name, layer, grain, std, cols, uniq) in KEY_PRODUCTS.items():
        (pack / layer).mkdir(exist_ok=True)
        schema = [{"name": c, **({"tags": [t]} if t else {})} for c, t in cols]
        contract = {"schema": schema}
        if uniq:
            contract["dq"] = {"rules": [{"id": "u", "type": "uniqueness", "selector": uniq}]}
        d = {"id": f"{layer}.demo.{pid.lower()}_v1", "name": name,
             "labels": {"taxonomy-id": pid.lower(), "layer": layer, "grain": grain, "standards": std},
             "metadata": {"businessContext": {"subdomain": "S"}},
             "exposes": [{"exposeId": name, "contract": contract}]}
        (pack / layer / f"{pid.lower()}.fluid.yaml").write_text(yaml.safe_dump(d))
    cfg = {"pack": "demo", "subject_prefix": "dm", "standards": [{
        "id": "tstd", "role": "primary", "file": "tstd.sssom.tsv",
        "citations": [{"match": r"TMF\s?(\d{3})", "prefix": "tmf{1}"}],
        "resources": {"tstd": ["Customer", "Account"], "tmf666": ["BillingAccount"]},
        "column_map": {"customer_id": "tstd:Customer.id", "account_id": "tstd:Account.id"}, "anchors": {}}]}
    (pack / "alignment" / "config.yaml").write_text(yaml.safe_dump(cfg))
    sd = root / "standards" / "tstd"
    sd.mkdir(parents=True)
    (sd / "index.json").write_text(json.dumps({"standard": "tstd", "prefixes": {"tstd": "https://x.test/", "tmf666": "https://y.test/"},
                                                "terms": KEY_TERMS}))
    return root


def key_rows(tmp_path):
    root = make_key_root(tmp_path)
    _, _, rows, stat, _, _, _ = P.propose(str(root), "demo", "tstd")
    return root, rows, stat


def prod_triples(rows, pid):
    return [(r["predicate_id"], r["object_id"], r["confidence"]) for r in rows
            if r["subject_id"] == f"dm:{pid}"]


def test_foreign_key_gives_column_row_only(tmp_path):
    _, rows, _ = key_rows(tmp_path)
    assert prod_triples(rows, "DP001") == [("skos:exactMatch", A.NO_TERM, "")]   # customer_id is a foreign key here
    col = [r for r in rows if r["subject_id"] == "dm:DP001.customer_id"]
    assert [(r["predicate_id"], r["object_id"], r["confidence"]) for r in col] == [
        ("skos:exactMatch", "tstd:Customer.id", "0.90")]


def test_single_business_key_is_close_match(tmp_path):
    _, rows, _ = key_rows(tmp_path)
    assert prod_triples(rows, "DP002") == [("skos:closeMatch", "tstd:Customer", "0.80")]


def test_aggregate_is_broad_match(tmp_path):
    _, rows, _ = key_rows(tmp_path)
    assert prod_triples(rows, "DP003") == [("skos:broadMatch", "tstd:Customer", "0.50")]   # "per month"
    assert prod_triples(rows, "DP004") == [("skos:broadMatch", "tstd:Customer", "0.50")]   # gold layer


def test_composite_key_is_broad_and_technical_columns_do_not_count(tmp_path):
    _, rows, _ = key_rows(tmp_path)
    assert sorted(prod_triples(rows, "DP005")) == [("skos:broadMatch", "tstd:Account", "0.50"),
                                                   ("skos:broadMatch", "tstd:Customer", "0.50")]
    assert prod_triples(rows, "DP006") == [("skos:closeMatch", "tstd:Customer", "0.80")]   # changed_at dropped
    assert prod_triples(rows, "DP007") == [("skos:closeMatch", "tstd:Customer", "0.80")]   # *_ts dropped


def test_citation_alone_is_related_never_close_nor_sub_object(tmp_path):
    _, rows, _ = key_rows(tmp_path)
    assert prod_triples(rows, "DP008") == [("skos:relatedMatch", "tmf666:BillingAccount", "0.30")]
    # the Milestone and Note sub-objects are never a citation target: no overlap with a top-level resource, no row
    assert prod_triples(rows, "DP009") == [("skos:exactMatch", A.NO_TERM, "")]
    assert not any(r["object_id"] in ("tmf666:Milestone", "tmf666:Note") for r in rows)


def test_label_match_is_exact_only_for_top_level_resources(tmp_path):
    _, rows, _ = key_rows(tmp_path)
    assert ("skos:exactMatch", "tstd:Account", "0.95") in prod_triples(rows, "DP010")
    assert prod_triples(rows, "DP011") == [("skos:closeMatch", "tstd:Milestone", "0.80")]   # embedded sub-object


def test_stronger_evidence_wins_over_citation_for_the_same_term(tmp_path):
    _, rows, _ = key_rows(tmp_path)
    got = prod_triples(rows, "DP012")       # named like the cited API's resource: exact beats the citation's related
    assert ("skos:exactMatch", "tmf666:BillingAccount", "0.95") in got
    assert not any(p == "skos:relatedMatch" for p, _, _ in got)
    assert ("skos:closeMatch", "tstd:Customer", "0.80") in got


def test_related_is_not_aligned_in_coverage(tmp_path):
    root, rows, _ = key_rows(tmp_path)
    cfg = A.load_config(str(root), "demo")
    std = cfg["standards"][0]
    products = A.load_pack(str(root), "demo")
    in_scope = sorted(products, key=A.natkey)
    meta = A.make_meta(cfg, std, {"tstd": "https://x.test/", "tmf666": "https://y.test/"})
    cov = A.compute_coverage(std, in_scope, rows, meta)
    assert (cov["related"], cov["no_term_found"], cov["aligned"]) == (1, 2, 9)   # DP008 related only; DP001, DP009 none


# ---------------------------------------------------------------- AI-assisted curation, dossier, stable rule

import apply_curation as AC  # noqa: E402
import dossier as DS  # noqa: E402


def jl(path, items):
    path.write_text("".join(json.dumps(i) + "\n" for i in items))
    return str(path)


def dec(pid, pred, obj, ev="the contract says so", conf=0.9, cur="agent-1"):
    return {"product_id": pid, "predicate": pred, "object_id": obj, "confidence": conf, "evidence": ev, "curator": cur}


def empty_root(tmp_path, **extra):
    return make_root(tmp_path, rows=[], config_extra=extra)


def read_rows(root):
    return A.read_sssom(str(root / "demo" / "alignment" / "tstd.sssom.tsv"))


def test_apply_curation_roundtrip_is_idempotent_and_keeps_column_and_human_rows(tmp_path):
    root = make_root(tmp_path)        # DP001 human exactMatch + a column row, DP002 lexical, DP003 NoTermFound
    d = jl(tmp_path / "d.jsonl", [dec("DP001", "skos:closeMatch", "tstd:Customer"),
                                  dec("DP002", "skos:exactMatch", "tstd:Invoice", "invoice register is the Invoice"),
                                  dec("DP003", "skos:exactMatch", A.NO_TERM, "weather, nothing in the standard", "")])
    assert AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--decisions", d]) == 0
    meta, rows, probs = read_rows(root)
    assert probs == [] and "pending subject-matter-expert review" in meta["comment"]
    by = {(r["subject_id"], r["object_id"]): r for r in rows}
    assert by[("dm:DP001", "tstd:Account")]["mapping_justification"] == "semapv:ManualMappingCuration"   # human kept
    assert ("dm:DP001", "tstd:Customer") not in by                                                       # and the decision skipped
    assert ("dm:DP001.customer_id", "tstd:Customer.id") in by                                             # column row kept
    r2 = by[("dm:DP002", "tstd:Invoice")]
    assert (r2["mapping_justification"], r2["mapping_tool"], r2["author_label"], r2["comment"], r2["predicate_id"]) == (
        "semapv:BackgroundKnowledgeBasedMatching", "AI-assisted curation", "agent-1", "invoice register is the Invoice",
        "skos:exactMatch")
    r3 = by[("dm:DP003", A.NO_TERM)]
    assert r3["confidence"] == "" and r3["mapping_tool"] == "AI-assisted curation"
    assert C.check_pack(str(root), "demo", None, True)[0] == []          # still a valid set
    before = (root / "demo" / "alignment" / "tstd.sssom.tsv").read_text()
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--decisions", d])
    assert (root / "demo" / "alignment" / "tstd.sssom.tsv").read_text() == before


def test_apply_curation_rejects_unknown_product_object_and_predicate(tmp_path, capsys):
    root = make_root(tmp_path)
    path = root / "demo" / "alignment" / "tstd.sssom.tsv"
    before = path.read_text()
    d = jl(tmp_path / "d.jsonl", [dec("DP999", "skos:exactMatch", "tstd:Invoice"), dec("DP002", "skos:exactMatch", "tstd:Nope"),
                                  dec("DP003", "skos:sameAs", "tstd:Invoice"), dec("DP003", "skos:exactMatch", A.NO_TERM, ev="")])
    assert AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--decisions", d]) == 1
    out = capsys.readouterr().out
    assert "DP999" in out and "tstd:Nope" in out and "skos:sameAs" in out and "evidence is empty" in out
    assert path.read_text() == before                                     # nothing written


def test_review_marks_agreed_disagreed_and_judge_only(tmp_path):
    root = empty_root(tmp_path)
    d = jl(tmp_path / "d.jsonl", [dec("DP001", "skos:exactMatch", "tstd:Account"), dec("DP002", "skos:closeMatch", "tstd:Invoice"),
                                  dec("DP003", "skos:relatedMatch", "tstd:Customer")])
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--decisions", d])
    rv = jl(tmp_path / "r.jsonl", [
        {"product_id": "DP001", "verdict": "agree", "proposed": {"predicate": "skos:exactMatch", "object_id": "tstd:Account"}},
        {"product_id": "DP002", "verdict": "disagree", "note": "it is a register of bills",
         "proposed": {"predicate": "skos:broadMatch", "object_id": "tstd:Account"},
         "final": {"predicate": "skos:broadMatch", "object_id": "tstd:Account", "confidence": 0.6, "evidence": "judge: bills belong to accounts"}},
        {"product_id": "DP003", "verdict": "disagree", "note": "not a customer"}])
    assert AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--review", rv]) == 0
    _, rows, _ = read_rows(root)
    lab = {r["subject_id"]: (r["reviewer_label"], r["object_id"], r["predicate_id"]) for r in rows}
    assert lab["dm:DP001"][0] == "AI verifier"
    assert lab["dm:DP002"] == ("AI verifier (disagreed; judge final)", "tstd:Account", "skos:broadMatch")
    assert lab["dm:DP003"][0] == "AI verifier (disagreed)" and "not a customer" in [r for r in rows if r["subject_id"] == "dm:DP003"][0]["comment"]
    rev = run(root, write=True)[2]["standards"]["tstd"]["review"]
    assert (rev["aligned_reviewed"], rev["aligned_total"]) == (2, 2)
    assert (rev["rest_reviewed"], rev["rest_total"]) == (0, 1)             # a disagreement without a judge final is not reviewed
    assert (rev["agreement_aligned"], rev["judge_settled"]) == (0.5, 1)    # 1 of the 2 verifier verdicts agreed
    # a judge-only verdict: no verifier saw it, the judge's decision is written and labelled "AI judge"
    rv2 = jl(tmp_path / "r2.jsonl", [{"product_id": "DP003", "verdict": "judge", "note": "sampled by the judge",
                                      "final": {"predicate": "skos:relatedMatch", "object_id": "tstd:Customer", "confidence": 0.5,
                                                "evidence": "judge: related to the customer"}}])
    assert AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--review", rv2]) == 0
    _, rows2, _ = read_rows(root)
    r3 = [r for r in rows2 if r["subject_id"] == "dm:DP003"][0]
    assert (r3["reviewer_label"], r3["comment"]) == ("AI judge", "judge: related to the customer")
    cov = run(root, write=True)[2]["standards"]["tstd"]
    assert (cov["review"]["rest_reviewed"], cov["review"]["judge_only"], cov["review"]["agreement_rest"]) == (1, 1, None)
    assert cov["status"] == "stable"                                       # aligned all reviewed, rest 1 >= min(30, 1)
    assert AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--review",
                    jl(tmp_path / "r3.jsonl", [{"product_id": "DP003", "verdict": "judge"}])]) == 1   # judge needs a final
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--decisions", d])   # same decisions again:
    _, rows3, _ = read_rows(root)
    assert {r["subject_id"]: r["reviewer_label"] for r in rows3}["dm:DP001"] == "AI verifier"   # an identical row keeps its verdict


def test_stable_needs_decided_every_aligned_reviewed_and_a_rest_sample(tmp_path):
    root = empty_root(tmp_path)
    d = jl(tmp_path / "d.jsonl", [dec("DP001", "skos:exactMatch", "tstd:Account"), dec("DP002", "skos:closeMatch", "tstd:Invoice"),
                                  dec("DP003", "skos:exactMatch", A.NO_TERM)])
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--decisions", d])
    cov = run(root)[2]["standards"]["tstd"]
    assert cov["decided"] == 3 and cov["status"] == "preview" and cov["review"]["aligned_reviewed"] == 0
    assert "stable_min_coverage" not in cov
    agree = lambda pids: jl(tmp_path / "r.jsonl", [{"product_id": p, "verdict": "agree"} for p in pids])
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--review", agree(["DP001"])])
    assert run(root)[2]["standards"]["tstd"]["status"] == "preview"          # DP002 is aligned and not reviewed
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--review", agree(["DP001", "DP002"])])
    assert run(root)[2]["standards"]["tstd"]["status"] == "preview"          # the one other decision is not reviewed
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--review", agree(["DP001", "DP002", "DP003"])])
    cov = run(root)[2]["standards"]["tstd"]
    assert (cov["review"]["agreement_aligned"], cov["review"]["agreement_rest"], cov["status"]) == (1.0, 1.0, "stable")
    assert cov["coverage"] < 1                                                # aligned % is information only


def test_rest_sample_is_min_30_of_their_count(tmp_path):
    rows = [A.row(f"dm:DP{i:03d}", "n", "product", "skos:exactMatch", A.NO_TERM, "", A.AI_JUSTIFICATION, "", "x")
            for i in range(1, 41)]
    for r in rows[:29]:
        r["mapping_tool"], r["reviewer_label"] = A.AI_TOOL, "AI verifier"
    scope = [f"DP{i:03d}" for i in range(1, 41)]
    std = {"role": "primary"}
    assert A.compute_coverage(std, scope, rows, {})["status"] == "preview"       # 29 < min(30, 40)
    rows[29]["mapping_tool"], rows[29]["reviewer_label"] = A.AI_TOOL, "AI judge"
    cov = A.compute_coverage(std, scope, rows, {})
    assert cov["status"] == "stable" and cov["review"]["rest_required"] == 30


def test_scope_decisions_limits_a_standard_to_the_products_it_lists(tmp_path):
    root = empty_root(tmp_path, scope="decisions")
    d = jl(tmp_path / "d.jsonl", [dec("DP001", "skos:exactMatch", "tstd:Account")])
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--decisions", d,
             "--review", jl(tmp_path / "r.jsonl", [{"product_id": "DP001", "verdict": "agree"}])])
    errs, _, doc = run(root, write=True)
    cov = doc["standards"]["tstd"]
    assert errs == [] and (cov["in_scope"], cov["decided"], cov["status"]) == (1, 1, "stable")
    assert doc["in_scope"] == 3                                            # the pack still has three products


def test_undecided_product_is_an_error_and_never_stable(tmp_path):
    root = empty_root(tmp_path)
    d = jl(tmp_path / "d.jsonl", [dec("DP001", "skos:exactMatch", "tstd:Account")])
    AC.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--decisions", d])
    errs, _, doc = run(root)
    assert any("DP002" in e and "no row" in e for e in errs)
    assert doc["standards"]["tstd"]["decided"] == 1 and doc["standards"]["tstd"]["status"] == "preview"


def test_pending_standard_only_warns_and_writes_no_coverage(tmp_path):
    root = make_root(tmp_path, config_extra={"pending": True})
    (root / "demo" / "alignment" / "tstd.sssom.tsv").unlink()
    errs, warns, doc = run(root, write=True)
    assert errs == [] and any("pending" in w for w in warns) and doc["standards"] == {}
    assert not (root / "demo" / "alignment" / "coverage.json").exists()


def test_dossier_fields(tmp_path):
    root = make_root(tmp_path)
    pack = root / "demo" / "bronze"
    d = yaml.safe_load((pack / "dp001.fluid.yaml").read_text())
    d["description"] = "Accounts of customers. Second sentence is dropped."
    d["labels"].update({"grain": "One row per account.", "layer": "bronze", "standards": "Acme Std; TSTD Account Model"})
    d["exposes"][0]["contract"]["schema"] = [{"name": "surrogate_id", "tags": ["primary-key"]}, {"name": "customer_id"},
                                             {"name": "valid_from"}, {"name": "balance"}]
    d["exposes"][0]["contract"]["dq"] = {"rules": [{"type": "uniqueness", "selector": "customer_id,valid_from"}]}
    (pack / "dp001.fluid.yaml").write_text(yaml.safe_dump(d))
    cfg = yaml.safe_load((root / "demo" / "alignment" / "config.yaml").read_text())
    cfg["standards"][0]["cite_match"] = "TSTD"
    (root / "demo" / "alignment" / "config.yaml").write_text(yaml.safe_dump(cfg))
    lines, cands, scope = DS.build(str(root), "demo", "tstd")
    l1 = next(l for l in lines if l["product_id"] == "DP001")
    assert l1["description"] == "Accounts of customers." and l1["grain"] == "One row per account."
    assert l1["business_key"] == ["surrogate_id", "customer_id"]        # surrogate pk unknown to column_map: add uniqueness, minus valid_from
    assert l1["key_terms"] == {"customer_id": "tstd:Customer.id"} and l1["fk_terms"] == {}
    assert l1["cited"] == ["TSTD Account Model"] and "heuristic" in l1
    assert [t["id"] for t in cands] == ["tstd:Account", "tstd:Invoice", "tstd:Customer"] and scope == "all classes"
    assert DS.first_sentence("x" * 300).endswith("...") and len(DS.first_sentence("x" * 300)) == 200
    assert main_dossier(tmp_path, root) == 0


def main_dossier(tmp_path, root):
    out = tmp_path / "dossier"
    rc = DS.main(["--pack", "demo", "--standard", "tstd", "--root", str(root), "--out", str(out)])
    assert (out / "demo.tstd.dossier.jsonl").exists() and (out / "demo.tstd.terms.tsv").read_text().startswith("id\tlabel\n")
    return rc


def test_dossier_terms_filter_keeps_roots_and_subclasses(tmp_path, monkeypatch):
    parents = {"tstd:Account": [], "tstd:Invoice": ["tstd:Account"], "tstd:Customer": [], "tstd:VipCustomer": ["tstd:Customer"],
               "tstd:Credit": ["tstd:Invoice", "tstd:Customer"]}
    assert DS.subclass_closure(parents, ["tstd:Account"]) == {"tstd:Account", "tstd:Invoice", "tstd:Credit"}
    assert DS.subclass_closure(parents, ["tstd:Customer", "tstd:Invoice"]) == {
        "tstd:Customer", "tstd:VipCustomer", "tstd:Invoice", "tstd:Credit"}
    with pytest.raises(SystemExit):
        DS.subclass_closure(parents, ["tstd:Nope"])
    root = make_root(tmp_path, config_extra={"terms_filter": ["tstd:Customer"]})
    monkeypatch.setattr(DS, "class_parents", lambda r, s: parents)
    _, cands, scope = DS.build(str(root), "demo", "tstd")
    assert [t["id"] for t in cands] == ["tstd:Customer"] and "terms_filter" in scope

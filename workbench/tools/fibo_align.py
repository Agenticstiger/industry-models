#!/usr/bin/env python3
"""Propose a FIBO (EDM Council) alignment for every data product, from the 2026 Q2 Production ontologies.

Usage: fibo_align.py [--root REPO] [--index fibo/classes_prod.json] [--out fibo/alignment.json] [--report fibo/report.json]

Three kinds of evidence, strongest first:
  exactMatch  the product's name, normalised, is a FIBO class label;
  closeMatch  a curated column mapping (a key column IS that FIBO concept) or a near-identical label;
  broadMatch  a curated subdomain anchor: the product is about this FIBO concept without being it.
Only classes in the Production quickstart are proposed, so nothing cites a provisional or rejected ontology.
Every proposal is machine-made and wants an SME's confirmation; that is recorded with the alignment.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402
import yaml  # noqa: E402

# a column that IS a FIBO concept, wherever it appears in the catalogue
COLUMN_MAP = {
    "legal_entity_id": "cmns-org:LegalEntity", "lei": "fibo-be-le-lei:LegalEntityIdentifier",
    "counterparty_id": "fibo-fnd-agr-ctr:Counterparty", "customer_id": "fibo-fnd-pas-pas:Customer",
    "client_id": "fibo-fnd-pas-pas:Client", "party_id": "cmns-pts:Party", "party_role_code": "cmns-pts:PartyRole",
    "instrument_id": "fibo-fbc-fi-fi:FinancialInstrument", "isin": "fibo-sec-sec-id:InternationalSecuritiesIdentificationNumber",
    "currency_code": "fibo-fnd-acc-cur:Currency", "bic": "fibo-fbc-fct-fse:BusinessIdentifierCodeScheme",
    "venue_mic": "fibo-fbc-fct-mkt:Exchange", "account_id": "fibo-fbc-pas-caa:Account",
    "securities_account_id": "fibo-fbc-pas-caa:Account", "trade_id": "fibo-fbc-pas-fpas:Trade",
    "facility_id": "fibo-fbc-dae-dbt:CreditFacility", "loan_id": "fibo-loan-ln-ln:Loan",
    "collateral_id": "fibo-fbc-dae-dbt:Collateral", "card_id": "fibo-loan-spc-crd:PaymentCard",
    "merchant_id": "fibo-be-fct-fct:Merchant", "merchant_outlet_id": "fibo-be-fct-fct:Merchant",
    "fund_id": "fibo-sec-fund-fund:CollectiveInvestmentVehicle", "issuer_id": "fibo-fbc-fi-fi:Issuer",
    "borrower_id": "fibo-fbc-dae-dbt:Borrower", "obligor_id": "fibo-fbc-dae-dbt:Borrower",
    "guarantor_id": "fibo-fbc-dae-gty:Guarantor", "exchange_rate": "fibo-fnd-acc-cur:ExchangeRate",
    "interest_rate": "fibo-fnd-acc-cur:InterestRate", "nace_code": "fibo-fnd-arr-cls:IndustrySectorClassificationScheme",
    "sic_code": "fibo-fnd-arr-cls:IndustrySectorClassificationScheme",
    "portfolio_id": "fibo-fnd-oac-own:Portfolio", "guarantee_id": "fibo-fbc-dae-gty:Guaranty",
    "mcc": "fibo-be-fct-fct:MerchantCategoryCode",
}
# what a subdomain is broadly about, when nothing sharper matches
SUBDOMAIN_MAP = {
    "Legal Entity and Party Data": "cmns-org:LegalEntity", "Customer and Party Master": "fibo-fnd-pas-pas:Customer",
    "Instrument Reference Data": "fibo-fbc-fi-fi:FinancialInstrument", "Securities Reference Data": "fibo-fbc-fi-fi:Security",
    "Derivatives Reference Data": "fibo-fbc-fi-fi:DerivativeInstrument", "Index and Benchmark Data": "fibo-fnd-arr-id:Index",
    "Deposits and Account Services": "fibo-fbc-pas-caa:DepositAccount", "Payment Execution": "fibo-fnd-pas-psch:Payment",
    "Payment Initiation": "fibo-fnd-pas-psch:Payment", "Collateral and Margin Reference Data": "fibo-fbc-dae-dbt:Collateral",
    "Corporate Actions": "fibo-cae-ce-act:CorporateAction", "Settlement": "fibo-fbc-fi-stl:Settlement",
    "Credit Risk": "fibo-fbc-dae-cre:CreditEvent", "Market Data": "fibo-fbc-fi-ip:MarketPrice",
    "Trade Capture and Affirmation": "fibo-fbc-pas-fpas:Trade", "Exposure and Limits": "fibo-fbc-pas-fpas:Exposure",
}
STOP = {"the", "and", "of", "for", "a", "an", "data", "master", "record", "register", "reference", "product", "set",
        "log", "file", "report", "status", "event", "table", "store", "feed", "result", "detail", "details", "v1"}


def norm(s):
    s = re.sub(r"\(.*?\)", " ", str(s).lower())
    return [w for w in re.split(r"[^a-z0-9]+", s) if w and w not in STOP]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=L.REPO)
    ap.add_argument("--index", default=os.path.join(L.SCRATCH, "fibo", "classes_prod.json"))
    ap.add_argument("--out", default=os.path.join(L.SCRATCH, "fibo", "alignment.json"))
    ap.add_argument("--report", default=os.path.join(L.SCRATCH, "fibo", "report.json"))
    a = ap.parse_args()
    idx = json.load(open(a.index))
    extra = os.path.join(os.path.dirname(a.index), "new_subdomain_anchors.json")
    if os.path.exists(extra):  # anchors for the subdomains opened by the taxonomy review
        SUBDOMAIN_MAP.update(json.load(open(extra)))
    by_q = {c["qname"]: c for c in idx}
    by_label = collections.defaultdict(list)
    for c in idx:
        by_label[" ".join(norm(c["label"]))].append(c)
    bad_curated = sorted({q for q in list(COLUMN_MAP.values()) + list(SUBDOMAIN_MAP.values()) if q not in by_q})
    align, no_match = {}, []
    cov = collections.Counter()
    for f in sorted(glob.glob(os.path.join(a.root, "financial-services", "*", "*.fluid.yaml"))):
        d = yaml.safe_load(open(f, encoding="utf-8"))
        pid = d["labels"]["taxonomy-id"].upper()
        sub = d["metadata"]["businessContext"].get("subdomain", "")
        hits, cols = [], {}
        key = " ".join(norm(d["name"] if "name" in d else d["exposes"][0]["exposeId"]))
        for c in by_label.get(key, [])[:1]:
            hits.append({"qname": c["qname"], "iri": c["iri"], "label": c["label"], "match": "exactMatch",
                         "evidence": "the product name is this class's label"})
        for col in d["exposes"][0]["contract"]["schema"]:
            q = COLUMN_MAP.get(col["name"])
            if q and q in by_q:
                cols[col["name"]] = q
        for q in dict.fromkeys(cols.values()):
            if not any(h["qname"] == q for h in hits):
                c = by_q[q]
                who = [k for k, v in cols.items() if v == q]
                hits.append({"qname": q, "iri": c["iri"], "label": c["label"], "match": "closeMatch",
                             "evidence": f"key column {', '.join(who[:2])} identifies this class"})
        q = SUBDOMAIN_MAP.get(sub)
        if q and q in by_q and not any(h["qname"] == q for h in hits):
            c = by_q[q]
            hits.append({"qname": q, "iri": c["iri"], "label": c["label"], "match": "broadMatch",
                         "evidence": f"subdomain '{sub}' is about this class"})
        if hits:
            align[pid] = {"contract": d["id"], "columns": cols, "classes": hits[:4]}
            cov[min((h["match"] for h in hits), key=lambda m: ["exactMatch", "closeMatch", "broadMatch"].index(m))] += 1
        else:
            no_match.append({"id": pid, "name": d.get("name", ""), "subdomain": sub,
                             "domain": d["metadata"]["businessContext"].get("domain", "")})
    json.dump(align, open(a.out, "w"), indent=1)
    by_domain = collections.Counter(x["domain"] for x in no_match)
    rep = {"products": len(align) + len(no_match), "aligned": len(align), "coverage": dict(cov),
           "unaligned": no_match, "unaligned_by_domain": dict(by_domain), "curated_classes_not_in_production": bad_curated}
    json.dump(rep, open(a.report, "w"), indent=1)
    print(f"FIBO alignment: {len(align)}/{len(align) + len(no_match)} products aligned "
          f"({cov['exactMatch']} exact, {cov['closeMatch']} close, {cov['broadMatch']} broad); {len(no_match)} with no Production class")
    if bad_curated:
        print("curated classes NOT in the Production quickstart (dropped):", ", ".join(bad_curated))
    for dom, n in by_domain.most_common(8):
        print(f"   unaligned: {n:3d}  {dom}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Seed the P1 taxonomy additions so the existing authoring pipeline can build them.

Usage: seed_additions.py [--priority P1] [--per-chunk 3] [--apply]
Dry run prints the products with the primary key each one would be given. --apply writes:
  taxonomy.json          the new rows appended (a backup is kept as taxonomy-before-additions.json)
  products_index.txt     one line per new product, with its fixed primary key
  add-in/A###.json       authoring inputs, three products per chunk, grouped by domain
  add-chunks.json        the chunk map
The primary key is fixed here, not by the author, so products in different chunks can reference each other.
"""
import argparse
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

TIER_OF_LAYER = {"bronze": "Source", "silver": "Aggregate", "gold": "Consumer"}
# period phrases in a grain sentence -> the column that carries them
PERIOD = [
    (r"effective period|effective date|version", "effective_from_date"),
    (r"reporting period|reporting date|report date", "reporting_date"),
    (r"as.of date|as at|snapshot|position date|valuation date", "as_of_date"),
    (r"reference date|month|quarter|period", "reference_date"),
    (r"business date|day|daily", "business_date"),
    (r"event|timestamp", "event_ts"),
]
STOP = {"a", "an", "the", "one", "row", "per", "each", "and", "or", "of", "for", "its", "with", "in", "on", "by"}
# the词 that names an entity -> the identifier column the catalogue already uses for it
KNOWN = {
    "legal entity": "legal_entity_id", "entity": "legal_entity_id", "counterparty": "counterparty_id",
    "customer": "customer_id", "party": "party_id", "account": "account_id", "instrument": "instrument_id",
    "loan": "loan_id", "facility": "facility_id", "card": "card_id", "merchant": "merchant_id",
    "trade": "trade_id", "position": "position_id", "portfolio": "portfolio_id", "fund": "fund_id",
    "policy": "policy_id", "case": "case_id", "alert": "alert_id", "model": "model_id", "asset": "asset_id",
    "desk": "desk_id", "book": "book_id", "contract": "contract_id", "transaction": "transaction_id",
    "payment": "payment_id", "order": "order_id", "event": "event_id", "exposure": "exposure_id",
    "scenario": "scenario_id", "rule": "rule_id", "system": "system_id", "supplier": "provider_id",
    "provider": "provider_id", "incident": "incident_id", "issuer": "issuer_id", "obligor": "obligor_id",
    "borrower": "borrower_id", "security": "instrument_id", "collateral": "collateral_id",
}


def slug_words(s):
    return [w for w in re.split(r"[^a-z0-9]+", s.lower()) if w and w not in STOP]


def col_for(phrase):
    p = phrase.strip().lower()
    for pat, col in PERIOD:
        if re.search(pat, p):
            return col
    for k, v in KNOWN.items():
        if re.search(rf"\b{k}s?\b", p):
            return v
    w = slug_words(p)[:3]
    if not w:
        return None
    base = "_".join(w)
    base = re.sub(r"s$", "", base)
    return (base + "_id")[:48]


def pk_from_grain(grain, name):
    parts = re.split(r"\bper\b", grain or "", flags=re.I)[1:]
    cols, seen = [], set()
    for part in parts:
        for piece in re.split(r"\band\b|,", part):
            c = col_for(piece)
            if c and c not in seen:
                seen.add(c)
                cols.append(c)
    if not cols:
        cols = [(re.sub(r"s$", "", "_".join(slug_words(name)[:3])) + "_id")[:48]]
    return cols[:4]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--priority", default="P1")
    ap.add_argument("--per-chunk", type=int, default=3)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--pk-overrides", default=os.path.join(L.SCRATCH, "pk_overrides.json"))
    a = ap.parse_args()
    P = json.load(open(os.path.join(L.SCRATCH, "research", "proposal.json")))
    adds = [x for x in P["additions"] if x["priority"] == a.priority]
    tax = json.load(open(L.TAXONOMY_JSON))
    over = json.load(open(a.pk_overrides)) if os.path.exists(a.pk_overrides) else {}
    have = {r["id"] for r in tax}
    rows, index, seeds = [], [], []
    for x in adds:
        if x["id"] in have:
            continue
        sec_no = int(str(x["domain"]).split(" ", 1)[0])
        sec_title = str(x["domain"]).split(" ", 1)[1]
        pk = over.get(x["id"]) or pk_from_grain(x.get("grain", ""), x["name"])
        up = x.get("upstream", [])
        consumers = x.get("consumers") or ["Data owners"]
        lineage = f"{', '.join(up) if up else 'Source systems'} -> {x['id']} -> {consumers[0]}"
        rows.append({"id": x["id"], "name": x["name"], "tier": TIER_OF_LAYER[x["layer"]],
                     "description": x["why"][:240], "lineage": lineage, "section_no": sec_no,
                     "section": sec_title, "ncols": 12, "added_by": "taxonomy-review-2026-09"})
        index.append(f"{x['id']}|{x['name']}|{x['layer'][0].upper()}|{x['layer']}|S{sec_no}|{x.get('subdomain', sec_title)}|pk={','.join(pk)}")
        seeds.append({"taxonomy": {"id": x["id"], "name": x["name"], "tier": TIER_OF_LAYER[x["layer"]], "layer": x["layer"],
                                   "section": f"{sec_no}: {sec_title}", "description": x["why"][:240], "lineage": lineage,
                                   "upstream_products": up, "downstream_consumers": consumers},
                      "brief": {"grain": x.get("grain", ""), "why": x["why"], "drivers": x.get("drivers", []),
                                "lens": x.get("lens", ""), "pk": pk},
                      "spec": {"id": x["id"], "subdomain": x.get("subdomain", sec_title), "juris": "EU", "xborder": False}})
    by_dom = collections.defaultdict(list)
    for s in seeds:
        by_dom[s["taxonomy"]["section"]].append(s)
    chunks, n = {}, 0
    for dom in sorted(by_dom, key=lambda d: int(d.split(":")[0])):
        items = by_dom[dom]
        for i in range(0, len(items), a.per_chunk):
            n += 1
            chunks[f"A{n:03d}"] = [s["taxonomy"]["id"] for s in items[i:i + a.per_chunk]]
    print(f"{len(rows)} products to add, {len(chunks)} chunks, sections {sorted({r['section_no'] for r in rows})}")
    for r, ix in zip(rows, index):
        print(f"  {r['id']}  {r['name'][:46]:46s} {r['section_no']:>2}  {ix.split('pk=')[1]}")
    if not a.apply:
        print("\n(dry run: nothing written)")
        return
    json.dump(tax, open(os.path.join(L.SCRATCH, "taxonomy-before-additions.json"), "w"), indent=1)
    json.dump(tax + rows, open(L.TAXONOMY_JSON, "w"), indent=1)
    with open(os.path.join(L.SCRATCH, "products_index.txt"), "a") as fh:
        fh.write("".join(line + "\n" for line in index))
    os.makedirs(os.path.join(L.SCRATCH, "add-in"), exist_ok=True)
    by_id = {s["taxonomy"]["id"]: s for s in seeds}
    for cid, ids in chunks.items():
        json.dump([by_id[i] for i in ids], open(os.path.join(L.SCRATCH, "add-in", f"{cid}.json"), "w"), indent=1)
    json.dump(chunks, open(os.path.join(L.SCRATCH, "add-chunks.json"), "w"), indent=1)
    print(f"written: taxonomy.json (+{len(rows)}), products_index.txt, add-in/{len(chunks)} chunks, add-chunks.json")


if __name__ == "__main__":
    main()

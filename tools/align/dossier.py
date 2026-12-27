#!/usr/bin/env python3
"""Write a curation dossier of one pack against one standard, for AI agents (or people) that curate each product.

Usage: dossier.py --pack P --standard S --out DIR [--root DIR] [--standards-dir DIR]

Writes DIR/<pack>.<standard>.dossier.jsonl (one compact JSON line per in-scope product) and
DIR/<pack>.<standard>.terms.tsv (the candidate classes: id, label), then prints the size of both in tokens (chars/4).
Product line: product_id, name, layer, grain and description (first sentence, at most 200 characters), business_key
(primary-key columns; when the primary key is a surrogate that column_map does not know, also the uniqueness-rule
columns minus version and timestamp columns), key_terms (column_map hits on business-key columns), fk_terms (column_map
hits on the other columns), cited (the contract's `standards:` entries that name this standard) and heuristic (what
propose.py suggests now: predicate and object, or null for no term).
Candidate classes: for tmf-openapi only the `resources:` map of the pack's config.yaml (see tmf_resources.py); for the
other standards every `kind: class` term (every term when a standard has no classes, e.g. the ATT&CK and CSF codes).
A standard's config entry may carry `terms_filter: [<class id>, ...]`: the candidate classes are then those roots and all
their subclasses (only for a standard whose class hierarchy tools/standards/build_index.py can read: schemaorg).
Curated rows go back with apply_curation.py.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alignlib as A  # noqa: E402
import propose as P  # noqa: E402

MAX_TEXT = 200
# how a contract's `standards:` label names a standard (config `cite_match` overrides)
CITE = {"tmf-openapi": r"TMF\s?\d{3}", "fhir-r5": r"FHIR", "omop-cdm-54": r"OMOP|OHDSI",
        "cgmes-3": r"CGMES|\bCIM\b|IEC\s?6(1970|1968|2325)|61970", "ocsf": r"OCSF", "attack-enterprise": r"ATT&CK|ATTACK",
        "nist-csf-2": r"NIST\s?CSF|Cybersecurity Framework", "one-record": r"ONE Record|IATA",
        "en16931": r"16931|Peppol|UBL|CII", "fibo": r"FIBO", "schemaorg": r"schema\.org"}
TECH_SUFFIX = ("_ts", "_to")


def first_sentence(text, limit=MAX_TEXT):
    t = re.sub(r"\s+", " ", str(text or "")).strip()
    m = re.search(r"(?<=[.!?])\s", t)
    if m:
        t = t[:m.start()]
    return t if len(t) <= limit else t[:limit - 3].rstrip() + "..."


def technical(col):
    return col in A.TECHNICAL_KEY or col.endswith(TECH_SUFFIX)


def key_columns(p, column_map):
    """Primary-key columns; plus the uniqueness-rule columns when the pk is a surrogate column_map does not know."""
    pk = list(p["pk"])
    uniq = [c for c in p["unique"] if not technical(c)]
    if not pk:
        return [c for c in uniq]
    if not any(c in column_map for c in pk):
        return pk + [c for c in uniq if c not in pk]
    return pk


def cited(p, std):
    rx = re.compile(std.get("cite_match") or CITE.get(std["id"], re.escape(std["id"])), re.I)
    return [c.strip() for c in str(p["standards"]).split(";") if c.strip() and rx.search(c)]


def class_parents(root, std_id):
    """Class id -> direct superclass ids, read from the cached source through tools/standards/build_index.py."""
    path = os.path.join(root, "tools", "standards")
    sys.path.insert(0, path)
    try:
        import build_index as BI  # noqa: PLC0415
        import std_common as SC  # noqa: PLC0415
        fn = BI.CLASS_PARENTS.get(std_id)
        if fn is None:
            raise SystemExit(f"terms_filter: no class hierarchy reader for {std_id}")
        return fn(SC.entry(SC.load_registry(), std_id))
    finally:
        sys.path.remove(path)


def subclass_closure(parents, roots):
    """The roots and every class that has one of them among its ancestors; unknown roots are an error."""
    missing = [r for r in roots if r not in parents]
    if missing:
        raise SystemExit(f"terms_filter: unknown class id(s) {missing}")
    memo = {}

    def under(c, seen=()):
        if c in memo:
            return memo[c]
        res = c in roots or any(under(p, seen + (c,)) for p in parents.get(c, []) if p not in seen)
        memo[c] = res
        return res

    return {c for c in parents if under(c)}


def candidate_terms(index, std, root=None):
    terms = A.terms_by_id(index)
    if std["id"] == "tmf-openapi":
        res = std.get("resources") or {}
        if not res:
            raise SystemExit("config.yaml has no `resources:` for tmf-openapi; build it with tools/align/tmf_resources.py")
        out = [terms[f"{pref}:{n}"] for pref, names in sorted(res.items()) for n in names if f"{pref}:{n}" in terms]
        return out, "the `resources:` map"
    cls = [t for t in index["terms"] if t["kind"] == "class"]
    if std.get("terms_filter"):
        keep = subclass_closure(class_parents(root, std["id"]), list(std["terms_filter"]))
        return [t for t in cls if t["id"] in keep], f"classes under {len(std['terms_filter'])} root classes (terms_filter)"
    if cls:
        return cls, "all classes"
    return list(index["terms"]), "all terms (the standard has no classes)"


def heuristics(root, pack, std_id, standards_dir):
    """Product id -> (predicate, object) of the best machine proposal; None when it proposes no term."""
    _, _, rows, _, _, _, _ = P.propose(root, pack, std_id, standards_dir)
    best = {}
    for r in rows:
        if r["subject_category"] != "product" or r["mapping_justification"] != "semapv:LexicalMatching":
            continue
        pid = r["subject_id"].split(":", 1)[1]
        if r["object_id"] == A.NO_TERM:
            best.setdefault(pid, None)
        else:
            cur = best.get(pid)
            rank = A.PREDICATES.index(r["predicate_id"])
            if cur is None or rank < cur[2]:
                best[pid] = (r["predicate_id"].split(":")[1], r["object_id"], rank)
    return {k: (None if v is None else {"predicate": v[0], "object": v[1]}) for k, v in best.items()}


def build(root, pack, std_id, standards_dir=None):
    cfg = A.load_config(root, pack)
    std = next((s for s in cfg["standards"] if s["id"] == std_id), None)
    if std is None:
        raise SystemExit(f"{pack}/alignment/config.yaml does not list standard {std_id}")
    index = A.load_index(root, std_id, standards_dir)
    cands, scope = candidate_terms(index, std, root)
    products = A.load_pack(root, pack)
    out_of_scope = {str(x).upper() for x in cfg["out_of_scope"]}
    heur = heuristics(root, pack, std_id, standards_dir)
    cmap = {c: q for c, q in std["column_map"].items()}
    lines = []
    for pid in sorted((p for p in products if p not in out_of_scope), key=A.natkey):
        p = products[pid]
        key = key_columns(p, cmap)
        lines.append({"product_id": pid, "name": p["name"], "layer": p["layer"],
                      "grain": first_sentence(p["grain"]), "description": first_sentence(p["description"]),
                      "business_key": key,
                      "key_terms": {c: cmap[c] for c in key if c in cmap},
                      "fk_terms": {c: cmap[c] for c in p["columns"] if c in cmap and c not in key},
                      "cited": cited(p, std), "heuristic": heur.get(pid)})
    return lines, cands, scope


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pack", required=True)
    ap.add_argument("--standard", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--root", default=A.REPO)
    ap.add_argument("--standards-dir")
    a = ap.parse_args(argv)
    lines, cands, scope = build(os.path.abspath(a.root), a.pack, a.standard, a.standards_dir)
    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, f"{a.pack}.{a.standard}")
    dpath, tpath = base + ".dossier.jsonl", base + ".terms.tsv"
    dtxt = "".join(json.dumps(l, ensure_ascii=False, separators=(",", ":")) + "\n" for l in lines)
    ttxt = "id\tlabel\n" + "".join(f"{t['id']}\t{A.clean(t['label'])}\n" for t in cands)
    with open(dpath, "w", encoding="utf-8") as fh:
        fh.write(dtxt)
    with open(tpath, "w", encoding="utf-8") as fh:
        fh.write(ttxt)
    print(f"{a.pack} / {a.standard}: {len(lines)} in-scope products, {len(cands)} candidate terms ({scope})")
    print(f"  {dpath}: {len(dtxt)} chars, ~{len(dtxt) // 4} tokens")
    print(f"  {tpath}: {len(ttxt)} chars, ~{len(ttxt) // 4} tokens")
    return 0


if __name__ == "__main__":
    sys.exit(main())

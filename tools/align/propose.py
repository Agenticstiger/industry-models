#!/usr/bin/env python3
"""Propose an alignment of one pack to one standard (the generic form of workbench/tools/fibo_align.py).

Usage: propose.py --pack P --standard S [--root DIR] [--standards-dir DIR] [--dry-run]

A product only matches what one row of it IS (its grain), so product-level evidence comes from the product's OWN
business key: its primary-key columns, else the columns of its uniqueness rule, minus the technical version columns
(changed_at, valid_from, effective_from, version, *_ts). Foreign keys never give a product-level row.
  exactMatch    the product name, normalised, is the label of a top-level resource of the standard (closeMatch when the
                class is an embedded sub-object);
  closeMatch    a single business-key column maps (column_map) to a resource's id, and the product is not an aggregate;
  broadMatch    the business key is composite, or the product is an aggregate (gold layer, "per month", "snapshot",
                "summary", "score"), and a key column maps to a resource: the product is about that resource;
  broadMatch    a curated subdomain anchor;
  relatedMatch  the contract's `standards:` citation names the API; at most skos:relatedMatch to the API's main
                resource, never a sub-object such as Milestone or Note. Related is not aligned.
Column rows: every column of column_map gets skos:exactMatch to its term (key or foreign key alike).
Proposals are semapv:LexicalMatching with a confidence. Rows marked semapv:ManualMappingCuration,
semapv:MappingReview or semapv:BackgroundKnowledgeBasedMatching (AI curation, tools/align/apply_curation.py) are never touched, and a subject that has one is not proposed for again. A product with no
evidence gets sssom:NoTermFound. Every proposal is machine-made and wants a subject-matter expert's review.
`resources` in config.yaml (prefix -> top-level resource names, read from each API's paths) says which classes are
top-level resources; without it every class that is not a Create/Update/Event/Ref/... payload counts as one.
"""
import argparse
import collections
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alignlib as A  # noqa: E402

MAX_PRODUCT_ROWS = 4
NOISE = re.compile(r"(Create|Update|Event|Ref|Value|Patch|Notification|Fvo|Mvo|_FVO|_MVO)$")
SUB_OBJECTS = {"Note", "Milestone", "Characteristic", "RelatedParty", "Attachment", "Place", "TimePeriod", "Money"}
RANK = {p: i for i, p in enumerate(A.PREDICATES)}


def _owner(term, terms):
    """The class a product should map to for a term: a property maps via its parent class."""
    if term["kind"] == "class":
        return term
    return terms.get(term.get("parent") or "", term)


def _top_level(std, terms):
    """Predicate: is this term a top-level resource of the standard (not an embedded sub-object or payload type)."""
    named = {f"{p}:{n}" for p, ns in (std.get("resources") or {}).items() for n in ns}

    def top(t):
        if t["kind"] != "class" or t.get("parent"):
            return False
        local = t["id"].split(":", 1)[1]
        if "." in local or local in SUB_OBJECTS:
            return False
        return t["id"] in named if named else not NOISE.search(local)
    return top


def _citation_terms(products_std, std, terms, by_prefix, top):
    """(citation title tokens, [candidate class terms]) per citation that names a prefix of this index."""
    out = []
    for cit in (p.strip() for p in str(products_std).split(";") if p.strip()):
        for rule in std["citations"]:
            m = re.search(rule["match"], cit)
            if not m:
                continue
            pref = rule["prefix"]
            for i, g in enumerate(m.groups(), start=1):
                pref = pref.replace("{%d}" % i, g.lower())
            cands = [t for t in by_prefix.get(pref, []) if top(t)]
            title = [w for w in A.norm(cit[m.end():]) if not w.startswith("tmf")]
            if cands:
                out.append((cit, title, cands))
    return out


def propose(root, pack, std_id, standards_dir=None):
    cfg = A.load_config(root, pack)
    std = next((s for s in cfg["standards"] if s["id"] == std_id), None)
    if std is None:
        raise SystemExit(f"{pack}/alignment/config.yaml does not list standard {std_id}")
    index = A.load_index(root, std_id, standards_dir)
    terms = A.terms_by_id(index)
    products = A.load_pack(root, pack)
    prefix = cfg["subject_prefix"]
    out_of_scope = {str(x).upper() for x in cfg["out_of_scope"]}
    by_label = collections.defaultdict(list)
    by_prefix = collections.defaultdict(list)
    top = _top_level(std, terms)
    for t in terms.values():
        by_prefix[A.curie_prefix(t["id"])].append(t)
        if t["kind"] == "class":
            by_label[" ".join(A.norm(t["label"]))].append(t)
    bad = sorted({q for q in list(std["column_map"].values()) + list(std["anchors"].values()) if q not in terms})
    path = os.path.join(root, pack, "alignment", std["file"])
    old_meta, old_rows = {}, []
    if os.path.exists(path):
        old_meta, old_rows, _ = A.read_sssom(path)
    kept = [r for r in old_rows if r["mapping_justification"] in A.CURATED or r["mapping_justification"] == A.AI_JUSTIFICATION]
    curated_subjects = {r["subject_id"] for r in kept}
    rows = list(kept)
    stat = collections.Counter()
    for pid in sorted(products, key=A.natkey):
        if pid in out_of_scope:
            continue
        p = products[pid]
        subj = f"{prefix}:{pid}"
        hits, cols = [], {}   # hits: (term, predicate, conf, evidence)

        def add(term, pred, conf, ev):
            for i, h in enumerate(hits):
                if h[0]["id"] == term["id"]:
                    if RANK[pred] < RANK[h[1]]:
                        hits[i] = (term, pred, conf, ev)
                    return
            hits.append((term, pred, conf, ev))

        for c in p["columns"]:
            q = std["column_map"].get(c)
            if q and q in terms:
                cols[c] = terms[q]
        # 1. the product name is a class label
        cands = sorted(by_label.get(" ".join(A.norm(p["name"])), []), key=lambda t: (not top(t), bool(NOISE.search(t["id"]))))
        if cands:
            if top(cands[0]):
                add(cands[0], "skos:exactMatch", A.CONF["label"], "the product name is this resource's label")
            else:
                add(cands[0], "skos:closeMatch", A.CONF["label-close"],
                    "the product name is this class's label, but the class is an embedded sub-object")
        # 2. the product's own business key
        key = A.business_key(p)
        mapped = [c for c in key if c in cols]
        if mapped:
            if len(key) == 1 and not A.is_aggregate(p):
                owner = _owner(cols[mapped[0]], terms)
                add(owner, "skos:closeMatch", A.CONF["key"],
                    f"business key {mapped[0]} identifies this resource (one row per {owner['label']})")
            else:
                why = "the business key is composite" if len(key) > 1 else "the product is an aggregate"
                owners = {}
                for c in mapped:
                    owners.setdefault(_owner(cols[c], terms)["id"], []).append(c)
                for q, who in owners.items():
                    add(terms[q], "skos:broadMatch", A.CONF["key-broad"],
                        f"{why}; key column {', '.join(who[:2])} makes it about this resource")
        # 3. a cited API gives at most a relatedMatch to its main resource
        pname = set(A.norm(p["name"]))
        for cit, title, cands in _citation_terms(p["standards"], std, terms, by_prefix, top):
            def score(t):
                lab = set(A.norm(t["label"]))
                return (2 * len(lab & pname) + len(lab & set(title)), len(lab & pname))
            best = max(cands, key=score)
            if score(best)[0] > 0:
                add(best, "skos:relatedMatch", A.CONF["citation"],
                    f"the contract cites '{cit}', whose main resource is this term; a citation alone is not a match")
        # 4. a curated subdomain anchor
        sub = p["subdomain"]
        q = std["anchors"].get(sub)
        if q and q in terms:
            add(terms[q], "skos:broadMatch", A.CONF["anchor"], f"subdomain '{sub}' is about this class")
        hits.sort(key=lambda h: (RANK[h[1]], -h[2]))
        if subj not in curated_subjects:
            if hits:
                for t, pred, conf, ev in hits[:MAX_PRODUCT_ROWS]:
                    rows.append(A.row(subj, p["name"], "product", pred, t["id"], t["label"], "semapv:LexicalMatching",
                                      conf, ev))
                stat[A.strongest(h[1] for h in hits[:MAX_PRODUCT_ROWS]).split(":")[1]] += 1
            else:
                rows.append(A.row(subj, p["name"], "product", "skos:exactMatch", A.NO_TERM, "", "semapv:LexicalMatching",
                                  "", "no class label, key column, cited standard or subdomain anchor matches"))
                stat["NoTermFound"] += 1
        else:
            stat["curated (kept)"] += 1
        for c, t in cols.items():
            csubj = f"{subj}.{c}"
            if csubj in curated_subjects:
                continue
            role = "business key" if c in A.business_key(p) else "foreign key or attribute"
            rows.append(A.row(csubj, c, "column", "skos:exactMatch", t["id"], t["label"], "semapv:LexicalMatching",
                              A.CONF["column"], f"column map: {c} ({role}) is this term"))
            stat["column rows"] += 1
    used = {A.curie_prefix(r["object_id"]) for r in rows if r["object_id"] != A.NO_TERM}
    pref = {k: v for k, v in (index.get("prefixes") or {}).items() if k in used}
    meta = A.make_meta(cfg, std, pref, str(index.get("version", "")))
    if any(r.get("mapping_tool") == A.AI_TOOL for r in rows):
        meta["comment"] = A.PENDING_SME
    if old_meta.get("mapping_date") and rows == old_rows:
        meta["mapping_date"] = old_meta["mapping_date"]
    return std, meta, rows, stat, bad, path, len(kept)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pack", required=True)
    ap.add_argument("--standard", required=True)
    ap.add_argument("--root", default=A.REPO)
    ap.add_argument("--standards-dir")
    ap.add_argument("--dry-run", action="store_true", help="print the statistics, write nothing")
    a = ap.parse_args(argv)
    std, meta, rows, stat, bad, path, nkept = propose(os.path.abspath(a.root), a.pack, a.standard, a.standards_dir)
    total = sum(stat[k] for k in ("exactMatch", "closeMatch", "broadMatch", "narrowMatch", "relatedMatch", "NoTermFound",
                                  "curated (kept)"))
    aligned = total - stat["NoTermFound"] - stat["relatedMatch"]
    print(f"{a.pack} -> {a.standard}: {aligned}/{total} products aligned "
          f"({stat['exactMatch']} exact, {stat['closeMatch']} close, {stat['broadMatch']} broad, "
          f"{stat['curated (kept)']} curated kept); {stat['relatedMatch']} related only (not aligned); "
          f"{stat['NoTermFound']} NoTermFound; {stat['column rows']} column rows")
    if bad:
        print("curated terms NOT in the index (ignored):", ", ".join(bad))
    if a.dry_run:
        print("dry run: nothing written")
        return 0
    A.write_sssom(path, meta, rows)
    print("wrote", os.path.relpath(path, os.path.abspath(a.root)), f"({len(rows)} rows, {nkept} curated rows kept)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

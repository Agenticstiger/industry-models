#!/usr/bin/env python3
"""The standards-alignment gate.

Usage: check_alignment.py [--pack P] [--root DIR] [--standards-dir DIR] [--write]

For every pack with `<pack>/alignment/config.yaml` it checks each SSSOM file: header and columns complete, every object
in the pinned standard index (or sssom:NoTermFound), every subject in the pack, every in-scope product decided, no
double exactMatch, no duplicate rows. It computes coverage (a product is aligned only by an exact, close, narrow or
broad match; relatedMatch counts as "related, not aligned"; `decided` = aligned + related + NoTermFound, `review` =
the AI-verifier sample) and writes `coverage.json` with --write; without --write a stale coverage.json is an error.
A standard is `stable` when all gates pass, decided is 100% of its in-scope products, every aligned product has a
review row (AI verifier agreed, verifier disagreed with the judge's final decision, or judge only) and the other decided
products have a review sample of at least min(30, their count). Verifier agreement and the judge-settled count are
information only. With `scope: decisions` in the standard's config only the products with an AI-curated or human row
are in scope. Packs without a config are reported as "not yet aligned". Exit 1 on any error.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alignlib as A  # noqa: E402


def check_standard(root, pack, cfg, std, products, in_scope, standards_dir):
    """Returns (errors, warnings, coverage-or-None)."""
    errs, warns = [], []
    tag = f"{pack}/{std['id']}"
    path = os.path.join(root, pack, "alignment", std["file"])
    if not os.path.exists(path):
        if std.get("pending"):
            return [], [f"{tag}: pending, {std['file']} not generated yet (remove `pending` from config.yaml once it is)"], None
        return [f"{tag}: {std['file']} is missing"], warns, None
    if std["role"] not in A.ROLES:
        errs.append(f"{tag}: role must be primary or secondary, not {std['role']!r}")
    meta, rows, problems = A.read_sssom(path)
    errs += [f"{tag}: {p}" for p in problems]
    miss = [k for k in A.HEADER_KEYS if not meta.get(k)]
    if miss:
        errs.append(f"{tag}: header misses " + ", ".join(miss))
    cm = meta.get("curie_map") or {}
    if not isinstance(cm, dict):
        errs.append(f"{tag}: curie_map is not a mapping")
        cm = {}
    if meta.get("license") and meta["license"] != A.LICENSE:
        errs.append(f"{tag}: license is {meta['license']!r}, expected {A.LICENSE}")
    try:
        index = A.load_index(root, std["id"], standards_dir)
    except Exception as exc:  # noqa: BLE001
        return errs + [f"{tag}: cannot load the term index: {exc}"], warns, None
    terms = A.terms_by_id(index)
    iv = str(index.get("version", ""))
    if iv and meta.get("object_source_version") and iv != str(meta["object_source_version"]):
        warns.append(f"{tag}: header pins {meta['object_source_version']}, the index says {iv}")
    prefix = cfg["subject_prefix"]
    seen, exact, by_subject_prod = set(), {}, {}
    for n, r in enumerate(rows, start=1):
        where = f"{tag} row {n} ({r['subject_id']} -> {r['object_id']})"
        if r["predicate_id"] not in A.PREDICATES:
            errs.append(f"{where}: unknown predicate {r['predicate_id']!r}")
        if r["mapping_justification"] not in A.JUSTIFICATIONS:
            errs.append(f"{where}: unknown justification {r['mapping_justification']!r}")
        if r["mapping_justification"] == A.AI_JUSTIFICATION and not r.get("mapping_tool"):
            errs.append(f"{where}: an AI-curated row must carry mapping_tool")
        if r.get("reviewer_label") and not r.get("mapping_tool"):
            errs.append(f"{where}: reviewer_label without mapping_tool")
        if r["subject_category"] not in A.CATEGORIES:
            errs.append(f"{where}: unknown subject_category {r['subject_category']!r}")
        if r["confidence"]:
            try:
                if not 0 <= float(r["confidence"]) <= 1:
                    raise ValueError
            except ValueError:
                errs.append(f"{where}: confidence {r['confidence']!r} is not a number from 0 to 1")
        # subject
        sp, _, rest = r["subject_id"].partition(":")
        pid, _, col = rest.partition(".")
        if sp != prefix or not rest:
            errs.append(f"{where}: subject is not a '{prefix}:' CURIE")
        elif pid not in products:
            errs.append(f"{where}: product {pid} is not in the pack")
        elif r["subject_category"] == "column":
            if not col:
                errs.append(f"{where}: a column subject must be <product>.<column>")
            elif col not in products[pid]["columns"]:
                errs.append(f"{where}: column {col} is not in contract {pid}")
        elif col:
            errs.append(f"{where}: a product subject must not carry a column")
        # object
        if r["object_id"] != A.NO_TERM:
            if r["object_id"] not in terms:
                errs.append(f"{where}: object is not a term of the pinned {std['id']} index")
            elif A.curie_prefix(r["object_id"]) not in cm:
                errs.append(f"{where}: prefix {A.curie_prefix(r['object_id'])} is not in curie_map")
        # duplicates and double exactMatch
        key = (r["subject_id"], r["predicate_id"], r["object_id"])
        if key in seen:
            errs.append(f"{where}: duplicate row")
        seen.add(key)
        if r["predicate_id"] == "skos:exactMatch" and r["object_id"] != A.NO_TERM:
            exact.setdefault(r["subject_id"], set()).add(r["object_id"])
        if r["subject_category"] == "product":
            by_subject_prod.setdefault(rest, []).append(r)
    for s, objs in sorted(exact.items()):
        if len(objs) > 1:
            errs.append(f"{tag}: {s} has skos:exactMatch to {len(objs)} terms ({', '.join(sorted(objs))})")
    in_scope = A.standard_scope(std, in_scope, rows)
    for pid in in_scope:
        rs = by_subject_prod.get(pid)
        if not rs:
            errs.append(f"{tag}: in-scope product {pid} ({products[pid]['name']}) has no row")
        elif any(x["object_id"] == A.NO_TERM for x in rs) and any(x["object_id"] != A.NO_TERM for x in rs):
            errs.append(f"{tag}: {pid} is both aligned and sssom:NoTermFound")
    return errs, warns, A.compute_coverage(std, in_scope, rows, meta, gates_ok=not errs)


def _stale(have, doc):
    """A coverage.json is stale when it differs from the computed one."""
    return have is None or have != doc


def check_pack(root, pack, standards_dir=None, write=False):
    """Returns (errors, warnings, coverage-document)."""
    errs, warns = [], []
    cfg = A.load_config(root, pack)
    stds = cfg.get("standards") or []
    if not stds:
        return [f"{pack}: config.yaml lists no standards"], warns, None
    products = A.load_pack(root, pack)
    out_of_scope = {str(x).upper() for x in cfg["out_of_scope"]}
    for x in sorted(out_of_scope - set(products)):
        errs.append(f"{pack}: out_of_scope lists {x}, which is not a product of the pack")
    in_scope = sorted((p for p in products if p not in out_of_scope), key=A.natkey)
    doc = {"pack": pack, "products": len(products), "in_scope": len(in_scope), "standards": {}}
    for std in stds:
        e, w, cov = check_standard(root, pack, cfg, std, products, in_scope, standards_dir)
        errs += e
        warns += w
        if cov is not None:
            doc["standards"][std["id"]] = cov
    prim = [c for c in doc["standards"].values() if c["role"] == "primary"]
    doc["status"] = "stable" if prim and all(c["status"] == "stable" for c in prim) else "preview"
    cpath = os.path.join(root, pack, "alignment", "coverage.json")
    if not errs and doc["standards"]:   # a pack whose standards are all pending has no coverage yet
        if write:
            with open(cpath, "w", encoding="utf-8") as fh:
                json.dump(doc, fh, indent=1)
                fh.write("\n")
        else:
            try:
                with open(cpath, encoding="utf-8") as fh:
                    have = json.load(fh)
            except (OSError, ValueError):
                have = None
            if _stale(have, doc):
                errs.append(f"{pack}: alignment/coverage.json is {'missing' if have is None else 'stale'}; "
                            "run tools/align/check_alignment.py --write")
    return errs, warns, doc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pack")
    ap.add_argument("--root", default=A.REPO)
    ap.add_argument("--standards-dir", help="directory holding <id>/index.json (default <root>/standards)")
    ap.add_argument("--write", action="store_true", help="write coverage.json")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    aligned = A.packs_with_config(root)
    if a.pack:
        packs = [a.pack]
    else:
        packs = A.all_packs(root)
    failed = 0
    for pack in packs:
        if pack not in aligned:
            print(f"{pack:24s} not yet aligned")
            continue
        errs, warns, doc = check_pack(root, pack, a.standards_dir, a.write)
        for w in warns:
            print("warning:", w)
        for e in errs:
            print("ERROR:", e)
        failed += bool(errs)
        for sid, c in (doc or {}).get("standards", {}).items():
            bp = ", ".join(f"{n} {k}" for k, n in c["by_predicate"].items())
            rv = c["review"]
            pc = lambda x: "n/a" if x is None else f"{x:.0%}"
            extra = (f"; review aligned {rv['aligned_reviewed']}/{rv['aligned_total']}, rest {rv['rest_reviewed']}/"
                     f"{rv['rest_total']} (needs {rv['rest_required']}); verifier agreement {pc(rv['agreement_aligned'])} aligned,"
                     f" {pc(rv['agreement_rest'])} rest; {rv['judge_settled']} judge-settled, {rv['judge_only']} judge-only")
            print(f"{pack:24s} {sid} ({c['role']}): {c['aligned']}/{c['in_scope']} aligned = {c['coverage']:.1%}"
                  f" [{bp}]; {c['related']} related (not aligned); {c['no_term_found']} no term; {c['column_mappings']} column mappings;"
                  f" decided {c['decided']}/{c['in_scope']}{extra}; {c['status']}")
    print("alignment check:", "FAILED" if failed else "ok")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

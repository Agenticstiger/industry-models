#!/usr/bin/env python3
"""Write AI-assisted curation decisions, and AI-verifier results, into a pack's SSSOM file.

Usage: apply_curation.py --pack P --standard S [--decisions FILE] [--review FILE] [--root DIR] [--standards-dir DIR] [--dry-run]

--decisions: JSONL, one decision per line (a product may have several lines):
    {"product_id", "predicate": skos:exactMatch|closeMatch|broadMatch|narrowMatch|relatedMatch,
     "object_id": <term of the pinned index> | "sssom:NoTermFound", "confidence", "evidence", "curator"}
  Every product_id must be in the pack and every object_id in the index. The product's product-level rows are replaced
  by the decision rows (semapv:BackgroundKnowledgeBasedMatching, mapping_tool "AI-assisted curation", comment = the
  evidence, author_label = curator). Column-level rows stay, and so does any human row (semapv:ManualMappingCuration or
  semapv:MappingReview): a product that has one is skipped and reported. The mapping set's `comment` says the AI rows are
  pending subject-matter-expert review. Applying the same file twice gives the same file.
--review: JSONL of verifier results {"product_id", "verdict": agree|disagree|judge, "proposed": {...}, "note",
  "final": {predicate, object_id, confidence, evidence, curator}}. judge: no verifier saw the product and the judge
  reviewed it; `final` is the judge's decision and the rows are labelled "AI judge". agree: the product's AI rows get reviewer_label
  "AI verifier". disagree: with a judge-final value (`final`, or `judge_final`) the rows are replaced by it and labelled
  "AI verifier (disagreed; judge final)"; without one the rows stay, labelled "AI verifier (disagreed)" with the note
  added to the comment (such rows do not count as reviewed until a judge final is applied).
  A standard configured with `scope: decisions` keeps product-level rows only for the products its decisions list.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alignlib as A  # noqa: E402

HUMAN = A.CURATED
LABEL_AGREE = A.AI_VERIFIER
LABEL_DISAGREE = A.AI_VERIFIER + " (disagreed)"
LABEL_FINAL = A.AI_VERIFIER_FINAL
LABEL_JUDGE = A.AI_JUDGE


def read_jsonl(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, start=1):
            if line.strip():
                try:
                    out.append((n, json.loads(line)))
                except ValueError as exc:
                    raise SystemExit(f"{path} line {n}: not JSON ({exc})")
    return out


def check_decision(n, d, products, terms, where, errs):
    """Validate one decision (or judge-final value), appending problems to errs; returns its normalised form."""
    pid = str(d.get("product_id", "")).upper()
    pred, obj = d.get("predicate"), d.get("object_id")
    tag = f"{where} line {n} ({pid})"
    if pid not in products:
        errs.append(f"{tag}: product {pid or '?'} is not in the pack")
    if pred not in A.PREDICATES:
        errs.append(f"{tag}: predicate {pred!r} is not one of {', '.join(A.PREDICATES)}")
    if obj != A.NO_TERM and obj not in terms:
        errs.append(f"{tag}: object {obj!r} is not a term of the pinned index")
    if not str(d.get("evidence", "")).strip():
        errs.append(f"{tag}: evidence is empty")
    conf = d.get("confidence")
    conf_out = ""
    if conf not in (None, ""):
        try:
            conf_out = float(conf)
            if not 0 <= conf_out <= 1:
                raise ValueError
        except (TypeError, ValueError):
            conf_out = ""
            errs.append(f"{tag}: confidence {conf!r} is not a number from 0 to 1")
    return {"pid": pid, "pred": "skos:exactMatch" if obj == A.NO_TERM else pred, "obj": obj, "conf": conf_out,
            "evidence": str(d.get("evidence", "")).strip(), "curator": str(d.get("curator", "")).strip()}


def make_row(prefix, products, terms, d, label=""):
    p = products[d["pid"]]
    r = A.row(f"{prefix}:{d['pid']}", p["name"], "product", d["pred"], d["obj"],
              "" if d["obj"] == A.NO_TERM else terms[d["obj"]]["label"], A.AI_JUSTIFICATION, d["conf"], d["evidence"])
    r["mapping_tool"] = A.AI_TOOL
    r["author_label"] = d["curator"]
    r["reviewer_label"] = label
    return r


def is_product_row(r, subj):
    return r["subject_category"] == "product" and r["subject_id"] == subj


def apply(root, pack, std_id, decisions=None, review=None, standards_dir=None):
    """Returns (path, meta, rows, report, errors)."""
    cfg = A.load_config(root, pack)
    std = next((s for s in cfg["standards"] if s["id"] == std_id), None)
    if std is None:
        raise SystemExit(f"{pack}/alignment/config.yaml does not list standard {std_id}")
    index = A.load_index(root, std_id, standards_dir)
    terms = A.terms_by_id(index)
    products = A.load_pack(root, pack)
    out_of_scope = {str(x).upper() for x in cfg["out_of_scope"]}
    prefix = cfg["subject_prefix"]
    path = os.path.join(root, pack, "alignment", std["file"])
    old_meta, rows = {}, []
    if os.path.exists(path):
        old_meta, rows, probs = A.read_sssom(path)
        if probs:
            raise SystemExit(f"{path}: " + "; ".join(probs))
    old_rows = [dict(r) for r in rows]
    errs, rep = [], {"decided": 0, "rows_written": 0, "replaced_rows": 0, "no_term_found": 0,
                     "skipped_human": [], "by_predicate": {}, "agreed": 0, "disagreed": 0, "judge_final": 0, "judge_only": 0, "dropped_out_of_scope": 0,
                     "review_unmatched": []}

    def human(pid):
        return any(r["mapping_justification"] in HUMAN for r in rows if is_product_row(r, f"{prefix}:{pid}"))

    if decisions:
        by_prod = {}
        for n, d in read_jsonl(decisions):
            nd = check_decision(n, d, products, terms, "decisions", errs)
            if nd["pid"] in out_of_scope:
                errs.append(f"decisions line {n} ({nd['pid']}): product is out of scope in config.yaml")
            by_prod.setdefault(nd["pid"], []).append((n, nd))
        for pid, ds in by_prod.items():
            objs = [d["obj"] for _, d in ds]
            if len(set(objs)) != len(objs):
                errs.append(f"decisions ({pid}): the same object twice")
            if A.NO_TERM in objs and len(objs) > 1:
                errs.append(f"decisions ({pid}): sssom:NoTermFound together with a term")
            if len({d["obj"] for _, d in ds if d["pred"] == "skos:exactMatch" and d["obj"] != A.NO_TERM}) > 1:
                errs.append(f"decisions ({pid}): skos:exactMatch to more than one term")
        if errs:
            return path, None, None, rep, errs
        for pid, ds in sorted(by_prod.items(), key=lambda kv: A.natkey(kv[0])):
            subj = f"{prefix}:{pid}"
            if human(pid):
                rep["skipped_human"].append(pid)
                continue
            keep_label = {(r["predicate_id"], r["object_id"]): r.get("reviewer_label", "")
                          for r in rows if is_product_row(r, subj) and r.get("mapping_tool") == A.AI_TOOL}
            before = len(rows)
            rows = [r for r in rows if not is_product_row(r, subj)]
            rep["replaced_rows"] += before - len(rows)
            for _, d in ds:
                lab = keep_label.get((d["pred"], d["obj"]), "")   # an identical row keeps the verdict it earned
                rows.append(make_row(prefix, products, terms, d, lab))
                rep["rows_written"] += 1
                if d["obj"] == A.NO_TERM:
                    rep["no_term_found"] += 1
                else:
                    k = d["pred"].split(":")[1]
                    rep["by_predicate"][k] = rep["by_predicate"].get(k, 0) + 1
            rep["decided"] += 1
        if std.get("scope") == "decisions":   # the other products are out of this standard's scope
            keep = {f"{prefix}:{pid}" for pid in by_prod}
            before = len(rows)
            rows = [r for r in rows if r["subject_category"] != "product" or r["subject_id"] in keep
                    or r["mapping_justification"] in HUMAN]
            rep["dropped_out_of_scope"] = before - len(rows)
    if review:
        for n, v in read_jsonl(review):
            pid = str(v.get("product_id", "")).upper()
            subj = f"{prefix}:{pid}"
            mine = [r for r in rows if is_product_row(r, subj) and r.get("mapping_tool") == A.AI_TOOL]
            verdict = v.get("verdict")
            if verdict not in ("agree", "disagree", "judge"):
                errs.append(f"review line {n} ({pid}): verdict must be agree, disagree or judge")
                continue
            if not mine:
                rep["review_unmatched"].append(pid)
                continue
            if verdict == "agree":
                for r in mine:
                    r["reviewer_label"] = LABEL_AGREE
                rep["agreed"] += 1
                continue
            judge_only = verdict == "judge"
            rep["judge_only" if judge_only else "disagreed"] += 1
            fin = v.get("final") or v.get("judge_final")
            note = str(v.get("note", "")).strip()
            if judge_only and not fin:
                errs.append(f"review line {n} ({pid}): verdict judge needs a final decision")
                continue
            if not fin:
                for r in mine:
                    r["reviewer_label"] = LABEL_DISAGREE
                    if note and "verifier disagreed" not in r["comment"]:
                        r["comment"] = A.clean(f"{r['comment']} | verifier disagreed: {note}")
                continue
            finals = []
            for fd in (fin if isinstance(fin, list) else [fin]):
                fd = dict(fd)
                fd["product_id"] = pid
                fd.setdefault("evidence", note)
                fd.setdefault("curator", "AI judge")
                finals.append(check_decision(n, fd, products, terms, "review final", errs))
            if errs:
                continue
            rows = [r for r in rows if not is_product_row(r, subj)]
            for d in finals:
                rows.append(make_row(prefix, products, terms, d, LABEL_JUDGE if judge_only else LABEL_FINAL))
            rep["judge_final"] += 1
    if errs:
        return path, None, None, rep, errs
    used = {A.curie_prefix(r["object_id"]) for r in rows if r["object_id"] != A.NO_TERM}
    pref = {k: v for k, v in (index.get("prefixes") or {}).items() if k in used}
    meta = A.make_meta(cfg, std, pref, str(index.get("version", "")))
    if any(r.get("mapping_tool") == A.AI_TOOL for r in rows):
        meta["comment"] = A.PENDING_SME
    if old_meta.get("mapping_date") and _norm(rows) == _norm(old_rows):
        meta["mapping_date"] = old_meta["mapping_date"]
    return path, meta, rows, rep, errs


def _norm(rows):
    return sorted(json.dumps({k: A.clean(v) for k, v in r.items() if v not in ("", None)}, sort_keys=True) for r in rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pack", required=True)
    ap.add_argument("--standard", required=True)
    ap.add_argument("--decisions")
    ap.add_argument("--review")
    ap.add_argument("--root", default=A.REPO)
    ap.add_argument("--standards-dir")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    if not (a.decisions or a.review):
        ap.error("give --decisions and/or --review")
    root = os.path.abspath(a.root)
    path, meta, rows, rep, errs = apply(root, a.pack, a.standard, a.decisions, a.review, a.standards_dir)
    if errs:
        for e in errs:
            print("ERROR:", e)
        print(f"{len(errs)} problem(s); nothing written")
        return 1
    if a.decisions:
        bp = ", ".join(f"{n} {k}" for k, n in sorted(rep["by_predicate"].items(), key=lambda kv: -kv[1])) or "none"
        print(f"decisions: {rep['decided']} products decided ({rep['rows_written']} rows: {bp}; "
              f"{rep['no_term_found']} NoTermFound); {rep['replaced_rows']} old product rows replaced")
        if rep["dropped_out_of_scope"]:
            print(f"  dropped {rep['dropped_out_of_scope']} product-level rows of products outside the decisions (scope: decisions)")
        if rep["skipped_human"]:
            print(f"  skipped {len(rep['skipped_human'])} product(s) with a human row: {', '.join(rep['skipped_human'])}")
    if a.review:
        print(f"review: {rep['agreed']} agreed, {rep['disagreed']} disagreed, {rep['judge_only']} judge-only "
              f"({rep['judge_final']} judge decisions applied)")
        if rep["review_unmatched"]:
            print(f"  {len(rep['review_unmatched'])} verdict(s) for products with no AI row: "
                  f"{', '.join(rep['review_unmatched'])}")
    if a.dry_run:
        print("dry run: nothing written")
        return 0
    A.write_sssom(path, meta, rows)
    print("wrote", os.path.relpath(path, root), f"({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

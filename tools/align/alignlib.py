"""Shared helpers for the standards-alignment tools: pack loading, SSSOM reading and writing, term indexes, coverage.

Alignments are stored as SSSOM (Simple Standard for Sharing Ontological Mappings): one TSV per pack and standard, with
an embedded YAML metadata header. Only PyYAML is needed; sssom-py is an extra validation step in CI.
"""
from __future__ import annotations

import csv
import datetime
import glob
import importlib.util
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

import yaml

try:  # the C loader is several times faster on the large contracts
    _Loader = yaml.CSafeLoader
except AttributeError:  # pragma: no cover
    _Loader = yaml.SafeLoader

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

NO_TERM = "sssom:NoTermFound"
PREDICATES = ["skos:exactMatch", "skos:closeMatch", "skos:narrowMatch", "skos:broadMatch", "skos:relatedMatch"]
CURATED = {"semapv:ManualMappingCuration", "semapv:MappingReview"}
AI_JUSTIFICATION = "semapv:BackgroundKnowledgeBasedMatching"
AI_TOOL = "AI-assisted curation"
AI_VERIFIER = "AI verifier"
AI_JUDGE = "AI judge"
AI_VERIFIER_FINAL = AI_VERIFIER + " (disagreed; judge final)"
REST_SAMPLE = 30   # the review sample the non-aligned decisions need: min(30, their count)
PENDING_SME = ("Rows made by AI-assisted curation (mapping_tool \"AI-assisted curation\") are pending "
               "subject-matter-expert review.")
JUSTIFICATIONS = ["semapv:LexicalMatching", "semapv:ManualMappingCuration", "semapv:MappingReview", AI_JUSTIFICATION]
CATEGORIES = ["product", "column"]
COLUMNS = ["subject_id", "subject_label", "subject_category", "predicate_id", "object_id", "object_label",
           "mapping_justification", "confidence", "comment"]
# optional columns, written only when a row carries them (older files have none)
OPTIONAL_COLUMNS = ["mapping_tool", "author_label", "reviewer_label"]
HEADER_KEYS = ["curie_map", "mapping_set_id", "license", "mapping_date", "subject_source", "object_source",
               "object_source_version"]
LICENSE = "Apache-2.0"
REPO_URL = "https://github.com/Agenticstiger/industry-models/tree/main"
BASE_CURIES = {"semapv": "https://w3id.org/semapv/vocab/", "skos": "http://www.w3.org/2004/02/skos/core#",
               "sssom": "https://w3id.org/sssom/"}
# the confidence a machine proposal carries, by kind of evidence
CONF = {"label": 0.95, "label-close": 0.8, "key": 0.8, "key-broad": 0.5, "column": 0.9, "citation": 0.3, "anchor": 0.5}
# predicates that count a product as aligned; relatedMatch is "related, not aligned"
ALIGNING = ("skos:exactMatch", "skos:closeMatch", "skos:narrowMatch", "skos:broadMatch")
# columns that version a row rather than identify it: never part of the business key
TECHNICAL_KEY = {"changed_at", "valid_from", "effective_from", "version"}
AGGREGATE = re.compile(r"\b(per\s+(hour|day|week|month|quarter|year|period)|hourly|daily|weekly|monthly|quarterly|"
                       r"annual|snapshot|summary|score)\b", re.I)
STOP = {"the", "and", "of", "for", "a", "an", "data", "master", "record", "register", "reference", "product", "set",
        "log", "file", "report", "status", "event", "table", "store", "feed", "result", "detail", "details", "v1"}
ROLES = ("primary", "secondary")


def load_yaml(path: str) -> Any:
    with open(path, encoding="utf-8") as fh:
        return yaml.load(fh.read(), Loader=_Loader)


def today() -> str:
    return datetime.date.today().isoformat()


def norm(s: Any) -> List[str]:
    s = re.sub(r"\(.*?\)", " ", str(s).lower())
    return [w for w in re.split(r"[^a-z0-9]+", s) if w and w not in STOP]


def natkey(s: str):
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", s)]


def clean(s: Any) -> str:
    """One cell of a TSV: no tabs, line breaks or double quotes."""
    return re.sub(r"\s+", " ", str(s if s is not None else "")).replace('"', "'").strip()


# ---------------------------------------------------------------- packs

def load_pack(root: str, pack: str) -> Dict[str, dict]:
    """Every contract of a pack, by product id (the contract's taxonomy-id, upper case)."""
    out: Dict[str, dict] = {}
    for f in sorted(glob.glob(os.path.join(root, pack, "*", "*.fluid.yaml"))):
        d = load_yaml(f)
        if not isinstance(d, dict):
            continue
        labels = d.get("labels") or {}
        pid = str(labels.get("taxonomy-id", "")).upper()
        if not pid:
            continue
        bc = (d.get("metadata") or {}).get("businessContext") or {}
        exposes = d.get("exposes") or [{}]
        contract = exposes[0].get("contract") or {}
        schema = contract.get("schema") or []
        layer = str(labels.get("layer") or (d.get("metadata") or {}).get("layer") or os.path.basename(os.path.dirname(f)))
        out[pid] = {"contract": d.get("id", ""), "name": d.get("name") or exposes[0].get("exposeId", ""),
                    "subdomain": bc.get("subdomain", ""), "domain": bc.get("domain", ""),
                    "standards": labels.get("standards") or bc.get("standards") or "",
                    "columns": [c["name"] for c in schema if isinstance(c, dict) and "name" in c],
                    "layer": layer.lower(), "grain": str(labels.get("grain") or ""),
                    "description": str(d.get("description") or ""),
                    "pk": [c["name"] for c in schema if isinstance(c, dict) and "name" in c
                           and "primary-key" in (c.get("tags") or [])],
                    "unique": _uniqueness_columns(contract),
                    "file": os.path.relpath(f, root)}
    return out


def _uniqueness_columns(contract: Any) -> List[str]:
    """The columns of the first `type: uniqueness` quality rule of a contract (its selector), in order."""
    def walk(o):
        if isinstance(o, dict):
            if o.get("type") == "uniqueness" and o.get("selector"):
                yield o
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)
    for rule in walk(contract):
        return [c.strip() for c in str(rule["selector"]).split(",") if c.strip()]
    return []


def business_key(p: dict) -> List[str]:
    """The columns that identify one row of a product: its primary-key columns, else its uniqueness-rule columns,
    minus the technical version columns (changed_at, valid_from, effective_from, version, *_ts)."""
    raw = p.get("pk") or p.get("unique") or []
    return [c for c in raw if c not in TECHNICAL_KEY and not c.endswith("_ts")]


def is_aggregate(p: dict) -> bool:
    """A gold product, or one whose grain (or name) says it summarises: per month, per day, snapshot, summary, score."""
    return p.get("layer") == "gold" or bool(AGGREGATE.search(f"{p.get('grain', '')} {p.get('name', '')}"))


def load_config(root: str, pack: str) -> dict:
    cfg = load_yaml(os.path.join(root, pack, "alignment", "config.yaml")) or {}
    cfg.setdefault("pack", pack)
    cfg.setdefault("subject_prefix", pack.replace("-", "_"))
    cfg.setdefault("out_of_scope", [])
    for s in cfg.get("standards") or []:
        s.setdefault("role", "primary")
        s.setdefault("scope", "pack")   # "decisions": in scope are only the products the standard's decisions list
        s.setdefault("file", f"{s['id']}.sssom.tsv")
        s.setdefault("column_map", {})
        s.setdefault("anchors", {})
        s.setdefault("citations", [])
        s.setdefault("resources", {})
        if s["id"] == "tmf-openapi" and not s["citations"]:
            s["citations"] = [{"match": r"TMF\s?(\d{3})", "prefix": "tmf{1}"}]
    return cfg


def packs_with_config(root: str) -> List[str]:
    return sorted(os.path.basename(os.path.dirname(os.path.dirname(p)))
                  for p in glob.glob(os.path.join(root, "*", "alignment", "config.yaml")))


def all_packs(root: str) -> List[str]:
    return sorted(os.path.basename(p) for p in glob.glob(os.path.join(root, "*"))
                  if glob.glob(os.path.join(p, "*", "*.fluid.yaml")))


# ---------------------------------------------------------------- term indexes

def load_index(root: str, standard_id: str, standards_dir: Optional[str] = None) -> dict:
    """The pinned term index of a standard: the shared loader when it exists, else standards/<id>/index.json."""
    loader = os.path.join(root, "tools", "standards", "load.py")
    if standards_dir is None and os.path.exists(loader):
        spec = importlib.util.spec_from_file_location("_standards_load", loader)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["_standards_load"] = mod
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
        return mod.load_index(standard_id)
    path = os.path.join(standards_dir or os.path.join(root, "standards"), standard_id, "index.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"no term index for standard '{standard_id}' at {path}")
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def terms_by_id(index: dict) -> Dict[str, dict]:
    return {t["id"]: t for t in index.get("terms", [])}


# ---------------------------------------------------------------- SSSOM

def read_sssom(path: str) -> Tuple[dict, List[dict], List[str]]:
    """Returns (metadata, rows, problems). Problems are structural: the caller reports them."""
    problems: List[str] = []
    meta_lines: List[str] = []
    body: List[str] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh.read().splitlines():
            if line.startswith("#") and not body:
                meta_lines.append(line[2:] if line.startswith("# ") else line[1:])
            elif line.strip():
                body.append(line)
    try:
        meta = yaml.safe_load("\n".join(meta_lines)) or {}
        if not isinstance(meta, dict):
            raise ValueError("header is not a mapping")
    except Exception as exc:  # noqa: BLE001
        problems.append(f"metadata header is not valid YAML: {exc}")
        meta = {}
    rows: List[dict] = []
    if not body:
        problems.append("no table header row")
        return meta, rows, problems
    rd = csv.reader(body, delimiter="\t", quoting=csv.QUOTE_NONE)
    head = next(rd)
    missing = [c for c in COLUMNS if c not in head]
    if missing:
        problems.append("table header misses columns: " + ", ".join(missing))
    for n, r in enumerate(rd, start=2):
        if len(r) != len(head):
            problems.append(f"table row {n} has {len(r)} cells, header has {len(head)}")
            continue
        rows.append(dict(zip(head, r)))
    return meta, rows, problems


def row_sort_key(r: dict):
    pred = PREDICATES.index(r["predicate_id"]) if r["predicate_id"] in PREDICATES else 99
    return (natkey(r["subject_id"].split(".", 1)[0]), r["subject_category"] != "product", r["subject_id"], pred,
            r["object_id"])


def write_sssom(path: str, meta: dict, rows: List[dict]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    head = yaml.safe_dump(meta, sort_keys=False, default_flow_style=False, allow_unicode=True, width=10000)
    lines = [("# " + l) if l else "#" for l in head.splitlines()]
    cols = COLUMNS + [c for c in OPTIONAL_COLUMNS if any(r.get(c) for r in rows)]
    out = ["\n".join(lines), "\t".join(cols)]
    for r in sorted(rows, key=row_sort_key):
        out.append("\t".join(clean(r.get(c, "")) for c in cols))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")


def make_meta(cfg: dict, std: dict, curie_map_extra: Dict[str, str], version: str = "") -> dict:
    pack = cfg["pack"]
    cm = dict(BASE_CURIES)
    cm[cfg["subject_prefix"]] = f"urn:industry-models:{pack}:"
    cm.update(curie_map_extra)
    return {"curie_map": cm,
            "mapping_set_id": f"{REPO_URL}/{pack}/alignment/{std['file']}",
            "mapping_set_title": f"{pack} data products aligned to {std.get('title', std['id'])}",
            "license": LICENSE, "mapping_date": today(),
            "subject_source": f"{REPO_URL}/{pack}",
            "object_source": std.get("object_source", f"{REPO_URL}/standards/{std['id']}"),
            "object_source_version": str(std.get("object_source_version") or version or "unversioned")}


def row(subject: str, label: str, category: str, predicate: str, obj: str, obj_label: str, just: str,
        conf: Any, comment: str) -> dict:
    return {"subject_id": subject, "subject_label": label, "subject_category": category, "predicate_id": predicate,
            "object_id": obj, "object_label": obj_label, "mapping_justification": just,
            "confidence": "" if conf == "" else f"{conf:.2f}", "comment": comment}


def curie_prefix(curie: str) -> str:
    return curie.split(":", 1)[0]


# ---------------------------------------------------------------- coverage

def strongest(preds) -> str:
    return min(preds, key=lambda p: PREDICATES.index(p))


def is_ai_verified(label: str) -> bool:
    return str(label).startswith(AI_VERIFIER)


def review_kind(label: str) -> str:
    """How a row's reviewer_label counts: agree, settled (verifier disagreed, judge final), judge (judge only, no
    verifier saw it), or "" (not reviewed; a plain "AI verifier (disagreed)" has no settlement yet)."""
    if label == AI_VERIFIER:
        return "agree"
    if label == AI_VERIFIER_FINAL:
        return "settled"
    if label == AI_JUDGE:
        return "judge"
    return ""


def standard_scope(std: dict, in_scope: List[str], rows: List[dict]) -> List[str]:
    """The products a standard covers: the pack's in-scope products, or with `scope: decisions` only those that carry
    an AI-curated or human product-level row (the products listed in the standard's decisions)."""
    if std.get("scope") != "decisions":
        return in_scope
    have = {r["subject_id"].split(":", 1)[-1] for r in rows if r["subject_category"] == "product"
            and (r.get("mapping_tool") == AI_TOOL or r["mapping_justification"] in CURATED)}
    return [p for p in in_scope if p in have]


def _ratio(num: int, den: int):
    return round(num / den, 4) if den else None


def compute_coverage(std: dict, in_scope: List[str], rows: List[dict], meta: dict, gates_ok: bool = True) -> dict:
    """aligned = products with an exact, close, narrow or broad match; related = products whose best evidence is only
    skos:relatedMatch ("related, not aligned"); no_term_found = products with only sssom:NoTermFound;
    decided = aligned + related + no_term_found (every in-scope product that has a row).

    A product is reviewed when one of its rows carries reviewer_label "AI verifier" (agreed), "AI verifier
    (disagreed; judge final)" (settled by the judge) or "AI judge" (no verifier saw it).

    stable = every gate passes AND (a) decided is 100% of the in-scope products AND (b) every aligned product is
    reviewed AND (c) the other decided products (related and no term found) have at least min(30, their count) reviewed.
    The agreement of the verifiers before the judge (agreement_aligned, agreement_rest) and the judge-settled count are
    information only."""
    by_prod: Dict[str, List[dict]] = {}
    ncol = 0
    for r in rows:
        if r["subject_category"] == "product":
            by_prod.setdefault(r["subject_id"].split(":", 1)[-1], []).append(r)
        else:
            ncol += r["object_id"] != NO_TERM
    aligned: Dict[str, int] = {}
    no_term: List[str] = []
    n_related = 0
    # per bucket (aligned, rest): products, reviewed, verifier agreed, verifier disagreed, judge-only
    st = {b: {"n": 0, "reviewed": 0, "agree": 0, "settled": 0, "judge": 0} for b in ("aligned", "rest")}
    for pid in in_scope:
        rs = by_prod.get(pid, [])
        real = [r for r in rs if r["object_id"] != NO_TERM]
        strong = [r for r in real if r["predicate_id"] in ALIGNING]
        if strong:
            p = strongest(r["predicate_id"] for r in strong).split(":")[1]
            aligned[p] = aligned.get(p, 0) + 1
        elif real:
            n_related += 1
        elif rs:
            no_term.append(pid)
        if not rs:
            continue
        b = st["aligned" if strong else "rest"]
        b["n"] += 1
        kinds = {review_kind(r.get("reviewer_label", "")) for r in rs} - {""}
        if kinds:
            b["reviewed"] += 1
            # the verdict that counts is the weakest: settled < judge < agree
            b["settled" if "settled" in kinds else ("judge" if "judge" in kinds else "agree")] += 1
    n_al = sum(aligned.values())
    n_dec = n_al + n_related + len(no_term)
    cov = n_al / len(in_scope) if in_scope else 0.0
    doc = {"role": std["role"], "object_source_version": meta.get("object_source_version", ""),
           "in_scope": len(in_scope), "aligned": n_al, "related": n_related, "no_term_found": len(no_term),
           "decided": n_dec, "decided_ratio": round(n_dec / len(in_scope), 4) if in_scope else 0.0,
           "coverage": round(cov, 4), "by_predicate": dict(sorted(aligned.items(), key=lambda kv: -kv[1])),
           "column_mappings": ncol}
    a, rest = st["aligned"], st["rest"]
    need = min(REST_SAMPLE, rest["n"])
    seen = lambda b: b["agree"] + b["settled"]       # products a verifier saw
    doc["review"] = {
        "aligned_reviewed": a["reviewed"], "aligned_total": a["n"],
        "rest_reviewed": rest["reviewed"], "rest_total": rest["n"], "rest_required": need,
        "agreement_aligned": _ratio(a["agree"], seen(a)), "agreement_rest": _ratio(rest["agree"], seen(rest)),
        "judge_settled": a["settled"] + rest["settled"], "judge_only": a["judge"] + rest["judge"]}
    all_decided = bool(in_scope) and n_dec == len(in_scope)
    ok = all_decided and a["reviewed"] == a["n"] and rest["reviewed"] >= need
    doc["status"] = "stable" if gates_ok and ok else "preview"
    doc["no_term_found_products"] = no_term
    return doc

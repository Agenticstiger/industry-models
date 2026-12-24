#!/usr/bin/env python3
"""Build the uniform term index (names and ids only) for each registered standard.

  build_index.py [--only id ...] [--check]

Reads the cached sources (run fetch.py first) and writes standards/<id>/index.json when the
registry says redistribute: true, else <cache>/<id>/index.json. --check rebuilds in memory and
fails when a committed index differs. Descriptions and definitions are never copied.
"""
from __future__ import annotations

import argparse
import csv
import fnmatch
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import std_common as common  # noqa: E402

GENERATED_BY = "tools/standards/build_index.py"
STANDARDS_DIR = common.REPO / "standards"


class MissingSource(Exception):
    pass


def term(id_, label, kind, parent=None, iri=None):
    return {"id": id_, "label": label, "kind": kind, "parent": parent, "iri": iri}


def files_of(e, src):
    fs = common.source_files(e, src)
    if not fs or not all(f.exists() for f in fs):
        raise MissingSource(f"{e['id']}: cached source missing for {src.get('url') or src.get('local')}; run fetch.py --only {e['id']}")
    return fs


def flatten(parents: dict[str, list[str]]):
    """Return {cls: [ancestors incl. itself, nearest first]} for a class -> direct parents map."""
    out = {}

    def walk(c, seen):
        res = [c]
        for p in parents.get(c, []):
            if p not in seen:
                res += [x for x in walk(p, seen | {p}) if x not in res]
        return res

    for c in parents:
        out[c] = walk(c, {c})
    return out


# ------------------------------------------------------------------ TM Forum
def parse_tmf(e):
    import yaml

    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    terms, prefixes = [], {}
    for src in e["sources"]:
        p = src["prefix"]
        prefixes[p] = src["prefix_iri"]
        (f,) = files_of(e, src)
        text = f.read_text(encoding="utf-8")
        doc = json.loads(text) if f.suffix == ".json" else yaml.load(text, Loader=loader)
        schemas = (doc.get("components") or {}).get("schemas") or doc.get("definitions") or {}

        def own_props(name, seen=()):
            s = schemas.get(name) or {}
            props = list((s.get("properties") or {}).keys())
            for part in s.get("allOf") or []:
                if "$ref" in part:
                    ref = part["$ref"].rsplit("/", 1)[-1]
                    if ref not in seen and ref in schemas:
                        props += own_props(ref, seen + (name,))
                else:
                    props += list((part.get("properties") or {}).keys())
            return props

        for name in sorted(schemas):
            cid = f"{p}:{name}"
            terms.append(term(cid, name, "class"))
            seen = set()
            for prop in own_props(name):
                if prop.startswith("@") or prop in seen:
                    continue
                seen.add(prop)
                terms.append(term(f"{cid}.{prop}", prop, "property", cid))
    return terms, prefixes


# ------------------------------------------------------------------ HL7 FHIR
def parse_fhir(e):
    (f,) = files_of(e, e["sources"][0])
    bundle = json.loads(f.read_text(encoding="utf-8"))
    terms = []
    for ent in bundle["entry"]:
        r = ent["resource"]
        if r.get("resourceType") != "StructureDefinition" or r.get("kind") != "resource":
            continue
        name = r["name"]
        cid = f"fhir:{name}"
        terms.append(term(cid, name, "class", None, r.get("url")))
        for el in (r.get("snapshot") or {}).get("element", []):
            path = el["path"]
            if path == name:
                continue
            terms.append(term(f"fhir:{path}", path.rsplit(".", 1)[-1], "property", cid))
    return terms, {"fhir": e["prefix_iri"]}


# ------------------------------------------------------------------ OMOP
def parse_omop(e):
    (f,) = files_of(e, e["sources"][0])
    terms, tables = [], set()
    with open(f, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            t, c = row["cdmTableName"].strip(), row["cdmFieldName"].strip()
            if t not in tables:
                tables.add(t)
                terms.append(term(f"omop:{t}", t, "class"))
            terms.append(term(f"omop:{t}.{c}", c, "property", f"omop:{t}"))
    return terms, {"omop": e["prefix_iri"]}


# ------------------------------------------------------------------ CGMES (RDFS)
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
RDFS = "{http://www.w3.org/2000/01/rdf-schema#}"
CIM = "http://iec.ch/TC57/CIM100#"


def parse_cgmes(e):
    classes, props, members, labels = {}, {}, [], {}
    subclass: dict[str, list[str]] = {}

    def local(ref: str) -> str:
        return ref.rsplit("#", 1)[-1]

    for src in e["sources"]:
        for f in files_of(e, src):
            root = ET.parse(f).getroot()
            for d in root.findall(f"{RDF}Description"):
                about = d.get(f"{RDF}about", "")
                if "#" not in about or about.startswith("http://iec.ch/TC57/ns/CIM/") and "Package_" in about or about.endswith("#Ontology"):
                    continue
                name = local(about)
                typ = d.find(f"{RDF}type")
                t = local(typ.get(f"{RDF}resource", "")) if typ is not None else ""
                lab = d.find(f"{RDFS}label")
                label = (lab.text or name) if lab is not None else name
                if t == "Class":
                    classes[name] = label
                    subclass.setdefault(name, [])
                    for sc in d.findall(f"{RDFS}subClassOf"):
                        subclass[name].append(local(sc.get(f"{RDF}resource", "")))
                elif t == "Property":
                    dom = d.find(f"{RDFS}domain")
                    if dom is not None:
                        props[name] = (local(dom.get(f"{RDF}resource", "")), label)
                elif t and "." in name:
                    members.append((name, t, label))
    anc = flatten({c: [p for p in ps if p in classes] for c, ps in subclass.items()})
    terms = [term(f"cim:{c}", c, "class", None, CIM + c) for c in sorted(classes)]
    seen = set()
    for pname, (dom, _label) in sorted(props.items()):
        attr = pname.split(".", 1)[1] if "." in pname else pname
        subs = [c for c in classes if dom in anc.get(c, [])]
        for c in sorted(subs or [dom]):
            tid = f"cim:{c}.{attr}"
            if tid in seen or c not in classes:
                continue
            seen.add(tid)
            terms.append(term(tid, attr, "property", f"cim:{c}", CIM + pname if c == dom else None))
    for name, t, label in sorted(members):
        if t in classes:
            tid = f"cim:{name}"
            if tid not in seen:
                seen.add(tid)
                terms.append(term(tid, name.split(".", 1)[1], "code", f"cim:{t}", CIM + name))
    return terms, {"cim": CIM}


# ------------------------------------------------------------------ OCSF
def parse_ocsf(e):
    events, objects = {}, {}
    for src in e["sources"]:
        for f in files_of(e, src):
            rel = f.as_posix()
            d = json.loads(f.read_text(encoding="utf-8"))
            if "/events/" in rel:
                events[d["name"]] = d
            elif "/objects/" in rel:
                objects[d["name"]] = d

    def attrs(name, pool, base=None):
        chain, seen, cur = [], set(), name
        while cur in pool and cur not in seen:
            seen.add(cur)
            chain.append(pool[cur])
            cur = pool[cur].get("extends")
        if base and base in pool and base not in seen:
            chain.append(pool[base])
        out = []
        for d in chain:
            for a in (d.get("attributes") or {}):
                if not a.startswith("$") and a not in out:
                    out.append(a)
        return out

    terms = []
    for pool, base in ((events, "base_event"), (objects, None)):
        for name in sorted(pool):
            if name.startswith("_"):
                continue
            # an object sharing its name with an event class gets the id ocsf:object/<name>
            cid = f"ocsf:object/{name}" if pool is objects and name in events else f"ocsf:{name}"
            terms.append(term(cid, pool[name].get("caption") or name, "class"))
            for a in attrs(name, pool, base):
                terms.append(term(f"{cid}.{a}", a, "property", cid))
    return terms, {"ocsf": e["prefix_iri"]}


# ------------------------------------------------------------------ MITRE ATT&CK
def parse_attack(e):
    (f,) = files_of(e, e["sources"][0])
    data = json.loads(f.read_text(encoding="utf-8"))
    terms = []
    for o in data["objects"]:
        if o.get("revoked") or o.get("x_mitre_deprecated"):
            continue
        if o["type"] not in {"attack-pattern", "x-mitre-tactic", "intrusion-set", "malware", "tool",
                             "course-of-action", "campaign", "x-mitre-data-source"}:
            continue
        for ref in o.get("external_references", []):
            if ref.get("source_name") == "mitre-attack" and ref.get("external_id"):
                terms.append(term(f"attack:{ref['external_id']}", o["name"], "code", None, ref.get("url")))
                break
    return terms, {"attack": e["prefix_iri"]}


# ------------------------------------------------------------------ ONE Record (Turtle)
SUBJECT = re.compile(r"^(:[\w.-]+|<[^>]+>)\s")


def _blocks(text: str):
    cur = None
    for line in text.splitlines():
        if line and not line[0].isspace() and not line.startswith(("#", "@")):
            if cur:
                yield "\n".join(cur)
            cur = [line]
        elif cur is not None:
            cur.append(line)
    if cur:
        yield "\n".join(cur)


def _top_level_objects(block: str, predicate: str) -> list[str]:
    """Named :Class tokens of `predicate` at bracket depth 0 (stops at the next ';' at depth 0)."""
    i = block.find(predicate)
    if i < 0:
        return []
    out, depth, tok = [], 0, ""
    for ch in block[i + len(predicate):]:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth -= 1
        elif depth == 0 and ch in ";.":
            if ch == "." and tok and tok[-1:].isalnum() and not tok.startswith(":"):
                pass
            break
        if depth == 0:
            tok += ch
    return re.findall(r":([A-Za-z_][\w-]*)", tok)


def parse_onerecord(e):
    (f,) = files_of(e, e["sources"][0])
    base = e["prefix_iri"]
    classes, props, domain, subclass = {}, {}, {}, {}
    for b in _blocks(f.read_text(encoding="utf-8")):
        m = SUBJECT.match(b)
        if not m:
            continue
        subj = m.group(1)
        name = subj[1:] if subj.startswith(":") else subj.strip("<>").rsplit("#", 1)[-1]
        t = re.search(r"rdf:type\s+owl:(Class|ObjectProperty|DatatypeProperty)\b", b)
        if not t:
            continue
        lab = re.search(r'rdfs:label\s+"([^"]*)"', b)
        label = lab.group(1) if lab else name
        if t.group(1) == "Class":
            classes[name] = label
            subclass[name] = _top_level_objects(b, "rdfs:subClassOf")
            for p in re.findall(r"owl:onProperty\s+:([A-Za-z_][\w-]*)", b):
                domain.setdefault(p, [])
                if name not in domain[p]:
                    domain[p].append(name)
        else:
            props[name] = label
            for d in re.findall(r'owl:comment\s+"Domain\s+:([A-Za-z_][\w-]*)"', b):
                domain.setdefault(name, [])
                if d not in domain[name]:
                    domain[name].append(d)
    anc = flatten({c: [p for p in ps if p in classes] for c, ps in subclass.items()})
    terms = [term(f"cargo:{c}", label, "class", None, base + c) for c, label in sorted(classes.items())]
    seen = set()
    for p, label in sorted(props.items()):
        doms = [d for d in domain.get(p, []) if d in classes]
        if not doms:
            terms.append(term(f"cargo:{p}", label, "property", None, base + p))
            continue
        for c in sorted(classes):
            if any(d in anc.get(c, []) for d in doms):
                tid = f"cargo:{c}.{p}"
                if tid not in seen:
                    seen.add(tid)
                    terms.append(term(tid, label, "property", f"cargo:{c}", base + p))
    return terms, {"cargo": base}


# ------------------------------------------------------------------ NIST CSF 2.0 (OSCAL)
def parse_csf(e):
    (f,) = files_of(e, e["sources"][0])
    cat = json.loads(f.read_text(encoding="utf-8"))["catalog"]
    terms = []

    def walk(nodes):
        for n in nodes:
            terms.append(term(f"csf:{n['id']}", n["title"], "code"))
            walk(n.get("groups", []))
            walk(n.get("controls", []))

    walk(cat.get("groups", []))
    return terms, {"csf": e["prefix_iri"]}


# ------------------------------------------------------------------ EN 16931 via Peppol BIS structure files
NS = "{urn:fdc:difi.no:2017:vefa:structure-1}"


def parse_en16931(e):
    terms: dict[str, dict] = {}

    def walk(node, bg):
        refs = [r.text.strip() for r in node.findall(f"{NS}Reference") if r.get("type") == "BUSINESS_TERM" and r.text]
        ids = [i.strip() for r in refs for i in r.split(",") if i.strip()]
        name_el = node.find(f"{NS}Name")
        name = (name_el.text or "").strip() if name_el is not None else ""
        here = bg
        for i in ids:
            if i.startswith("BG-"):
                terms.setdefault(f"en16931:{i}", term(f"en16931:{i}", name or i, "class"))
                here = f"en16931:{i}"
            elif i.startswith("BT-"):
                terms.setdefault(f"en16931:{i}", term(f"en16931:{i}", name or i, "property", bg))
        for child in list(node):
            if child.tag in (NS + "Element", NS + "Attribute", NS + "Document"):
                walk(child, here)

    for src in e["sources"]:
        (f,) = files_of(e, src)
        root = ET.parse(f).getroot()
        walk(root, None)
    return list(terms.values()), {"en16931": e["prefix_iri"]}


# ------------------------------------------------------------------ FIBO (existing workbench file)
FIBO_PREFIX = re.compile(r"^(fibo|cmns|lcc)-[a-z0-9-]+$")


def parse_fibo(e):
    """One CURIE prefix per FIBO module, classic style (fibo-be-le-lei:LegalEntityIdentifier).

    The module prefix is the `ns` of the workbench row; its IRI base is the class IRI minus the local name, so every
    term id expands, through `prefixes`, to exactly its `iri`.
    """
    (f,) = files_of(e, e["sources"][0])
    rows = json.loads(f.read_text(encoding="utf-8"))
    terms, prefixes = [], {}
    for r in rows:
        ns, local = r["qname"].split(":", 1)
        iri = r["iri"]
        if ns != r["ns"] or not FIBO_PREFIX.match(ns) or not iri.endswith(local):
            raise SystemExit(f"fibo: {r['qname']} does not fit its module prefix ({r['ns']}) or its IRI ({iri})")
        base = iri[: -len(local)]
        if prefixes.setdefault(ns, base) != base:
            raise SystemExit(f"fibo: prefix {ns} has two IRI bases ({prefixes[ns]} and {base})")
        terms.append(term(r["qname"], r["label"], "class", None, iri))
    return terms, prefixes


# ------------------------------------------------------------------ Schema.org (JSON-LD)
def _types(node) -> list[str]:
    t = node.get("@type", [])
    return t if isinstance(t, list) else [t]


def _first_id(value) -> str | None:
    if isinstance(value, list):
        value = value[0] if value else None
    return value.get("@id") if isinstance(value, dict) else None


def schemaorg_class_parents(e) -> dict[str, list[str]]:
    """Class id -> direct superclass ids (schema: namespace only). The index keeps no class hierarchy (a class has
    parent null), so tools that need subclasses (tools/align/dossier.py `terms_filter`) read it from the cached source."""
    (f,) = files_of(e, e["sources"][0])
    out: dict[str, list[str]] = {}
    for n in json.loads(f.read_text(encoding="utf-8"))["@graph"]:
        if n.get("@id", "").startswith("schema:") and "rdfs:Class" in _types(n):
            sup = n.get("rdfs:subClassOf", [])
            sup = sup if isinstance(sup, list) else [sup]
            out[n["@id"]] = [x["@id"] for x in sup if isinstance(x, dict) and x.get("@id", "").startswith("schema:")]
    return out


CLASS_PARENTS = {"schemaorg": schemaorg_class_parents}


def parse_schemaorg(e):
    """Classes (rdfs:Class) and properties (rdf:Property) of the schema: namespace, names and IRIs only.

    A property is one global term `schema:<name>`; its parent is the first schema:domainIncludes class. The IRI base
    is the registry prefix_iri, so every id expands to its `iri`.
    """
    (f,) = files_of(e, e["sources"][0])
    graph = json.loads(f.read_text(encoding="utf-8"))["@graph"]
    base = e["prefix_iri"]
    terms = []
    for n in graph:
        nid = n.get("@id", "")
        if not nid.startswith("schema:"):
            continue
        local = nid[len("schema:"):]
        types = _types(n)
        if "rdfs:Class" in types:
            terms.append(term(nid, local, "class", None, base + local))
        elif "rdf:Property" in types:
            dom = _first_id(n.get("schema:domainIncludes"))
            terms.append(term(nid, local, "property", dom if dom and dom.startswith("schema:") else None, base + local))
    return terms, {"schema": base}


PARSERS = {
    "tmf-openapi": parse_tmf,
    "fhir-r5": parse_fhir,
    "omop-cdm-54": parse_omop,
    "cgmes-3": parse_cgmes,
    "ocsf": parse_ocsf,
    "attack-enterprise": parse_attack,
    "one-record": parse_onerecord,
    "nist-csf-2": parse_csf,
    "en16931": parse_en16931,
    "fibo": parse_fibo,
    "schemaorg": parse_schemaorg,
}


def build(e) -> dict:
    terms, prefixes = PARSERS[e["id"]](e)
    ids = [t["id"] for t in terms]
    if len(ids) != len(set(ids)):
        dups = sorted({i for i in ids if ids.count(i) > 1})[:5]
        raise SystemExit(f"{e['id']}: duplicate term ids, e.g. {dups}")
    terms.sort(key=lambda t: t["id"])
    sources = []
    for s in e["sources"]:
        d = {"url": s["url"]} if "url" in s else {"local": s["local"]}
        d["sha256"] = s["sha256"]
        if "member" in s:
            d["member"] = s["member"]
        sources.append(d)
    return {
        "standard": e["id"],
        "name": e["name"],
        "version": e["version"],
        "publisher": e["publisher"],
        "licence": e["licence"],
        "attribution": e["attribution"],
        "sources": sources,
        "generated_by": GENERATED_BY,
        "prefixes": dict(sorted(prefixes.items())),
        "terms": terms,
    }


def dump(index: dict) -> str:
    head = {k: v for k, v in index.items() if k != "terms"}
    body = ",\n".join("    " + json.dumps(t, ensure_ascii=False) for t in index["terms"])
    head_txt = json.dumps(head, indent=2, ensure_ascii=False)
    return head_txt[:-2] + ',\n  "terms": [\n' + body + "\n  ]\n}\n"


def committed_path(e) -> Path:
    return STANDARDS_DIR / e["id"] / "index.json"


def cache_path(e) -> Path:
    return common.cache_dir() / e["id"] / "index.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", nargs="+", metavar="ID")
    ap.add_argument("--check", action="store_true", help="fail if a committed index differs from a fresh build")
    args = ap.parse_args(argv)
    reg = common.load_registry()
    bad = 0
    for e in reg["standards"]:
        if args.only and e["id"] not in args.only:
            continue
        try:
            idx = build(e)
        except MissingSource as exc:
            print(f"SKIP {exc}")
            bad += 1
            continue
        text = dump(idx)
        n_cls = sum(t["kind"] == "class" for t in idx["terms"])
        n_prop = sum(t["kind"] == "property" for t in idx["terms"])
        n_code = sum(t["kind"] == "code" for t in idx["terms"])
        stat = f"{n_cls} classes, {n_prop} properties, {n_code} codes"
        if args.check:
            if e["redistribute"]:
                cp = committed_path(e)
                if not cp.exists():
                    print(f"DIFF {e['id']}: committed index missing")
                    bad += 1
                elif cp.read_text() != text:
                    print(f"DIFF {e['id']}: committed index differs from fresh build")
                    bad += 1
                else:
                    print(f"ok   {e['id']}: {stat}")
            else:
                if committed_path(e).exists():
                    print(f"DIFF {e['id']}: redistribute is false but an index is committed")
                    bad += 1
                else:
                    print(f"ok   {e['id']}: {stat} (cache-only)")
            continue
        out = committed_path(e) if e["redistribute"] else cache_path(e)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text)
        print(f"wrote {out}  ({stat})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

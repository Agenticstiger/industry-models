"""Tests for the standards layer: registry, term indexes and the check mode.

Indexes are committed only for redistributable standards. Tests that need the download cache
(rebuilding an index) skip a standard whose sources are not cached.
"""
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools" / "standards"
STD = ROOT / "standards"
sys.path.insert(0, str(TOOLS))
import std_common  # noqa: E402
import load  # noqa: E402


def _load(name, filename):
    spec = importlib.util.spec_from_file_location(name, TOOLS / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


build = _load("standards_build_index", "build_index.py")
REG = std_common.load_registry()
SCHEMA = json.loads((STD / "index.schema.json").read_text())


def test_registry_parses():
    ids = [e["id"] for e in REG["standards"]]
    assert len(ids) == len(set(ids))
    assert {"tmf-openapi", "fhir-r5", "omop-cdm-54", "cgmes-3", "ocsf", "attack-enterprise",
            "one-record", "nist-csf-2", "en16931", "fibo", "schemaorg"} <= set(ids)
    for e in REG["standards"]:
        for k in ("name", "publisher", "version", "licence", "attribution", "prefix", "prefix_iri"):
            assert e[k], (e["id"], k)
        assert isinstance(e["redistribute"], bool)
        assert e["sources"], e["id"]
        for s in e["sources"]:
            assert ("url" in s) != ("local" in s)
            assert len(s["sha256"]) == 64, f"{e['id']}: unpinned source, run fetch.py --pin"
            if "url" in s:
                assert s["url"].startswith("https://")


def test_registry_matches_pyyaml():
    import yaml

    assert yaml.safe_load((STD / "registry.yaml").read_text()) == REG


def test_unredistributable_standards_are_flagged():
    flags = {e["id"]: e["redistribute"] for e in REG["standards"]}
    assert flags["omop-cdm-54"] is False
    assert flags["schemaorg"] is False
    assert flags["fibo"] is True and flags["ocsf"] is True


def test_tmf_has_forty_apis_with_prefixes():
    tmf = std_common.entry(REG, "tmf-openapi")
    prefixes = [s["prefix"] for s in tmf["sources"]]
    assert len(prefixes) == 40 and len(set(prefixes)) == 40
    assert all(p.startswith("tmf") for p in prefixes)


def test_mini_yaml_roundtrip_of_pin_lines():
    text = 'a: 1\nl:\n  - x: "q"\n    y: true\n  - x: "r"\n    y: false\n'
    assert std_common.parse_registry_text(text) == {"a": 1, "l": [{"x": "q", "y": True}, {"x": "r", "y": False}]}


COMMITTED = sorted(p.parent.name for p in STD.glob("*/index.json"))


def test_committed_only_when_redistributable():
    allowed = {e["id"] for e in REG["standards"] if e["redistribute"]}
    assert set(COMMITTED) <= allowed
    assert set(COMMITTED) == allowed, "every redistributable standard should have a committed index"


@pytest.mark.parametrize("sid", COMMITTED)
def test_committed_index_valid(sid):
    idx = json.loads((STD / sid / "index.json").read_text())
    jsonschema.validate(idx, SCHEMA)
    assert idx["standard"] == sid
    assert idx["terms"], sid
    ids = [t["id"] for t in idx["terms"]]
    assert len(ids) == len(set(ids)), "duplicate term ids"
    idset = set(ids)
    for t in idx["terms"]:
        assert t["id"].split(":", 1)[0] in idx["prefixes"], t["id"]
        if t["parent"] is not None:
            assert t["parent"] in idset, (t["id"], t["parent"])
        if t["kind"] == "property":
            assert t["parent"] is None or t["id"].startswith(t["parent"] + ".")


@pytest.mark.parametrize("sid", COMMITTED)
def test_no_descriptions(sid):
    idx = json.loads((STD / sid / "index.json").read_text())
    banned = {"description", "definition", "comment", "summary", "documentation", "userGuidance"}
    assert not banned & set(idx)
    for t in idx["terms"]:
        assert set(t) == {"id", "label", "kind", "parent", "iri"}, t


def test_loader():
    ids = load.term_ids("fhir-r5")
    assert "fhir:Patient" in ids and "fhir:Patient.identifier" in ids
    assert load.load_index("ocsf")["standard"] == "ocsf"
    assert "attack:T1078" in load.term_ids("attack-enterprise")
    with pytest.raises(FileNotFoundError):
        load.load_index("no-such-standard")


def _cached(e):
    try:
        for s in e["sources"]:
            if not std_common.source_files(e, s) or not all(f.exists() for f in std_common.source_files(e, s)):
                return False
        return True
    except Exception:
        return False


def test_check_is_clean():
    ready = [e["id"] for e in REG["standards"] if e["redistribute"] and _cached(e)]
    if not ready:
        pytest.skip("standards cache is empty; run tools/standards/fetch.py")
    r = subprocess.run([sys.executable, str(TOOLS / "build_index.py"), "--check", "--only", *ready],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_fetch_refuses_unregistered_url(tmp_path):
    fetch = _load("standards_fetch", "fetch.py")
    with pytest.raises(SystemExit):
        fetch.download("https://example.com/x.json", tmp_path / "x", std_common.allowed_urls(REG))


def test_fibo_ids_expand_to_their_iris():
    idx = json.loads((STD / "fibo" / "index.json").read_text())
    pref = idx["prefixes"]
    assert "fibo" not in pref and "fibo-be-le-lei" in pref and "cmns-org" in pref
    for t in idx["terms"]:
        p, _, local = t["id"].partition(":")
        assert pref[p] + local == t["iri"], t["id"]
    ids = {t["id"] for t in idx["terms"]}
    assert "fibo-be-le-lei:LegalEntityIdentifier" in ids and "cmns-org:LegalEntity" in ids


def test_attack_technique_ids_expand_to_their_urls():
    idx = json.loads((STD / "attack-enterprise" / "index.json").read_text())
    base = idx["prefixes"]["attack"]
    tech = {t["id"]: t for t in idx["terms"] if re.fullmatch(r"attack:T\d{4}", t["id"])}
    assert tech and all(base + t["id"].split(":", 1)[1] == t["iri"] for t in tech.values())
    assert tech["attack:T1078"]["iri"] == "https://attack.mitre.org/techniques/T1078"


def test_schemaorg_parser(tmp_path, monkeypatch):
    graph = {"@graph": [
        {"@id": "schema:Thing", "@type": "rdfs:Class"},
        {"@id": "schema:Person", "@type": "rdfs:Class", "rdfs:subClassOf": {"@id": "schema:Thing"}},
        {"@id": "schema:Text", "@type": ["rdfs:Class", "schema:DataType"]},
        {"@id": "schema:birthDate", "@type": "rdf:Property",
         "schema:domainIncludes": [{"@id": "schema:Person"}, {"@id": "schema:Thing"}]},
        {"@id": "schema:name", "@type": "rdf:Property"},
        {"@id": "foaf:Person", "@type": "rdfs:Class"},
        {"@id": "schema:Monday", "@type": "schema:DayOfWeek"}]}
    f = tmp_path / "s.jsonld"
    f.write_text(json.dumps(graph))
    e = {"id": "schemaorg", "prefix_iri": "https://schema.org/", "sources": [{"url": "https://x.test/s.jsonld", "sha256": ""}]}
    monkeypatch.setattr(build, "files_of", lambda *_: [f])
    terms, prefixes = build.parse_schemaorg(e)
    by = {t["id"]: t for t in terms}
    assert prefixes == {"schema": "https://schema.org/"}
    assert set(by) == {"schema:Thing", "schema:Person", "schema:Text", "schema:birthDate", "schema:name"}
    assert by["schema:birthDate"]["parent"] == "schema:Person" and by["schema:birthDate"]["kind"] == "property"
    assert by["schema:name"]["parent"] is None and by["schema:Person"]["parent"] is None
    assert by["schema:Person"]["iri"] == "https://schema.org/Person"
    assert build.schemaorg_class_parents(e)["schema:Person"] == ["schema:Thing"]

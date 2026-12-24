# Standards layer

Pinned, machine-readable industry standards and a uniform term index built from them. The
alignment check compares the data-product contracts in each pack with these indexes. Only
names and identifiers are indexed; no descriptions or definitions are copied.

- `registry.yaml`: one entry per standard (publisher, version, licence, attribution, `redistribute`,
  CURIE prefix, and pinned sources with sha256).
- `<id>/index.json`: the term index, committed only when the licence allows (`redistribute: true`).
- `index.schema.json`: JSON Schema for every index.
- `tools/standards/`: `fetch.py`, `build_index.py`, `load.py`.

## Standards

| id | Standard | Publisher | Licence | Redistribute | Index terms |
|---|---|---|---|---|---|
| `tmf-openapi` | TM Forum Open APIs (40 APIs, one prefix each: `tmf620` ... `tmf699`) | TM Forum | Apache-2.0 | yes | schemas as classes, schema properties |
| `fhir-r5` | HL7 FHIR R5 (`profiles-resources.json`) | HL7 International | CC0-1.0 | yes | resources, element paths |
| `omop-cdm-54` | OMOP CDM 5.4 field-level CSV | OHDSI | unconfirmed | no (cache only) | tables, fields |
| `cgmes-3` | CGMES 3.0 RDFS vocabulary (IEC 61970-600-2) | ENTSO-E | Apache-2.0 | yes | classes, attributes and associations, enumeration members |
| `ocsf` | Open Cybersecurity Schema Framework 1.10 | OCSF | Apache-2.0 | yes | event classes, objects, attributes |
| `attack-enterprise` | MITRE ATT&CK Enterprise 20.1 | MITRE | MITRE terms of use | yes (ids and names only) | technique, tactic, group, software, mitigation, campaign, data source ids |
| `one-record` | IATA ONE Record data model ontology 3.3 | IATA | MIT | yes | classes, properties |
| `nist-csf-2` | NIST CSF 2.0 (OSCAL catalog) | NIST | US Government work | yes | functions, categories, subcategories |
| `en16931` | EN 16931 business terms via Peppol BIS Billing 3.0 | OpenPeppol / CEN | unconfirmed | no (cache only) | BG groups, BT terms |
| `fibo` | FIBO 2026 Q2 Production (wraps `fibo/source/classes_prod.json`) | EDM Council | MIT | yes | classes |
| `schemaorg` | Schema.org vocabulary v30.1 (`schemaorg-current-https.jsonld`) | Schema.org | CC-BY-SA-3.0 | no (cache only) | classes, properties (a property is one global term `schema:<name>`, parent = its first `domainIncludes` class) |

Not included: DCSA Track and Trace, Booking and eBL (no official machine-readable source could be
resolved). Add an entry to the registry when one is confirmed.

Licences: each index's `licence` field names the licence of the upstream standard. `REUSE.toml` gives the licence of the
committed file itself and its upstream holder: the FHIR (CC0-1.0) and NIST CSF (US Government work) indexes are our own
compilations of public-domain material and stay Apache-2.0, while the ATT&CK index follows the MITRE Terms of Use
(`LICENSES/LicenseRef-MITRE-ATTACK-TOU.txt`) and the FIBO and ONE Record files are MIT. The Apache-2.0 upstream NOTICE
lines are in `NOTICE`; `THIRD-PARTY-NOTICES.md` lists every standard.

## Term ids

`id` is a CURIE: `<prefix>:<Class>` for classes and `<prefix>:<Class>.<property>` for properties
(`tmf637:Product.id`, `fhir:Patient.identifier`, `omop:condition_occurrence.person_id`,
`ocsf:authentication`, `cim:ACLineSegment.r`, `cargo:Piece.grossWeight`). Codes use their own
identifier (`attack:T1078`, `csf:GV.OC-01`, `en16931:BT-1`).

Conventions: inherited properties are flattened onto the subclass (TMF `allOf`, CGMES and ONE Record
subclassing, OCSF `extends`). OCSF objects that share a name with an event class are `ocsf:object/<name>`.
FIBO ids use the ontology's module prefix (`fibo-be-le-lei:LegalEntityIdentifier`, `fibo-fnd-acc-cur:Currency`,
`cmns-bauth:Authorization` for the OMG Commons ontologies): `<module prefix>:<local name>`, with the 140 module
prefixes listed under `prefixes` in `fibo/index.json`. Every FIBO id expands to its IRI (prefix IRI + local name; the
`iri` field of the term holds it), so ids are unambiguous even when a local name occurs in more than one module.
Prefix IRIs for TMF, OMOP, OCSF, ATT&CK, CSF and EN 16931 are namespace tokens, not dereferenceable.

## Refresh

```
python tools/standards/fetch.py [--only ID ...]          # download into the cache and verify sha256
python tools/standards/fetch.py --pin [--only ID ...]    # after changing a URL in registry.yaml: record sha256
python tools/standards/build_index.py [--only ID ...]    # write the indexes
python tools/standards/build_index.py --check            # fail if a committed index is stale
```

The cache is `~/.cache/industry-models/standards` (override with `IM_STANDARDS_CACHE`). Downloaded files
are never written into the repo. `fetch.py` refuses URLs that are not in the registry. To bump a
standard, change its pinned URL (commit SHA or tag) in `registry.yaml`, run `fetch --pin`, then
`build_index`, and commit the registry and the regenerated index.

From Python: `from load import load_index, term_ids` (with `tools/standards` on `sys.path`).

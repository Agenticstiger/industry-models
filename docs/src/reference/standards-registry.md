---
title: Standards registry
description: The pinned industry standards the alignment check compares contracts with, and their licences.
---

# Standards registry

`standards/` holds pinned, machine-readable industry standards and a uniform term index built from them. The alignment
check compares each pack's contracts with these indexes. Only names and identifiers are indexed. No descriptions or
definitions are copied.

- `standards/registry.yaml`: one entry per standard, with publisher, version, licence, attribution, whether the index
  may be redistributed, the CURIE prefix and pinned sources with sha256.
- `standards/<id>/index.json`: the term index, committed only when the licence allows.
- `standards/index.schema.json`: the JSON Schema for every index.

## Standards

| Id | Standard | Publisher | Licence | Index committed |
|---|---|---|---|---|
| `tmf-openapi` | TM Forum Open APIs (40 APIs) | TM Forum | Apache-2.0 | yes |
| `fhir-r5` | HL7 FHIR R5 | HL7 International | CC0-1.0 | yes |
| `omop-cdm-54` | OMOP CDM 5.4 | OHDSI | unconfirmed | no (cache only) |
| `cgmes-3` | CGMES 3.0 RDFS vocabulary (IEC 61970-600-2) | ENTSO-E | Apache-2.0 | yes |
| `ocsf` | Open Cybersecurity Schema Framework 1.10 | OCSF | Apache-2.0 | yes |
| `attack-enterprise` | MITRE ATT&CK Enterprise 20.1 | MITRE | MITRE terms of use | yes (ids and names only) |
| `one-record` | IATA ONE Record data model ontology 3.3 | IATA | MIT | yes |
| `nist-csf-2` | NIST CSF 2.0 (OSCAL catalog) | NIST | US Government work | yes |
| `en16931` | EN 16931 business terms via Peppol BIS Billing 3.0 | OpenPeppol / CEN | unconfirmed | no (cache only) |
| `fibo` | FIBO 2026 Q2 Production | EDM Council | MIT | yes |
| `schemaorg` | Schema.org vocabulary v30.1 | Schema.org | CC-BY-SA-3.0 | no (cache only) |

The register in [`standards/README.md`](https://github.com/Agenticstiger/industry-models/blob/main/standards/README.md) is
the source of this table. The owner, terms and use of every cited standard are in
[`THIRD-PARTY-NOTICES.md`](https://github.com/Agenticstiger/industry-models/blob/main/THIRD-PARTY-NOTICES.md).

## Term ids

A term id is a CURIE: `<prefix>:<Class>` for classes and `<prefix>:<Class>.<property>` for properties, for example
`tmf637:Product.id` or `fhir:Patient.identifier`. Codes use their own identifier, for example `attack:T1078` or
`csf:GV.OC-01`.

## Refresh

```bash
python tools/standards/fetch.py [--only ID ...]
python tools/standards/build_index.py [--only ID ...]
python tools/standards/build_index.py --check
```

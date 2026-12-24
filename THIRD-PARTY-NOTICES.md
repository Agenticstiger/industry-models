<!--
SPDX-FileCopyrightText: 2026 Agentics Transformation Ltd and the Industry Models contributors
SPDX-License-Identifier: Apache-2.0
Format adapted from THIRD_PARTY_LICENSES.md in Agenticstiger/forge-cli and THIRD-PARTY.md in Agenticstiger/fluid-fabric-lab.
-->

# Third-party notices

This repository cites the standards below by name and identifier and, where a licence allows, maps product and column
names to their published identifiers. It does not reproduce their text.

Names of standards and organisations are trademarks or registered trademarks of their owners, cited for identification
only. No endorsement is implied. Where a row says "names only", the repository uses the standard's names and identifiers
and copies none of its text. Where the repository commits a file derived from a standard, `REUSE.toml` records the
upstream holder and the file's own licence.

| Standard | Owner | Terms | How used here |
|---|---|---|---|
| TM Forum Open APIs (TMF6xx) | TM Forum | Apache-2.0 (github.com/tmforum-apis; the pinned repositories carry no NOTICE file) | identifiers of API resources and properties in mappings; `standards/tmf-openapi/index.json` lists schema and property names only |
| TM Forum Information Framework (SID, GB922) | TM Forum | member terms | SID entity names only, never GB922 text |
| FIBO | EDM Council | MIT, Copyright (c) 2020 Enterprise Data Management Council (the FIBO repository LICENSE). 161 of the classes are OMG Commons Ontology Library classes (`cmns-*`, `omg.org` IRIs): Object Management Group, Inc., MIT as the ontologies' own licence metadata states | ontology IRIs in mappings; the class list `standards/fibo/source/classes_prod.json` and its index are committed |
| BIAN | BIAN | Apache-2.0 (github.com/bian-official/public) | names cited |
| HL7 FHIR R5 | HL7 International | CC0 1.0 | resource and element paths in mappings |
| OMOP Common Data Model 5.4 | OHDSI | the OHDSI/CommonDataModel repository declares Apache-2.0 in its R package `DESCRIPTION` and has no separate LICENSE file; not confirmed beyond that | table and field names only; no text or file is copied or committed |
| Schema.org vocabulary | Schema.org | CC BY-SA 3.0 | class and property IRIs in mappings (hr-workforce) |
| SNOMED CT | SNOMED International | licensed code system (affiliate licence) | named only; example values are synthetic, not SNOMED CT identifiers |
| LOINC | Regenstrief Institute | LOINC licence (royalty-free, notice required) | a few codes cited in column descriptions to identify a measurement; see the notice below |
| ICD-10 and ICD-11 | World Health Organization | WHO licence terms | named, with chapter ranges cited (for example X60-X84); example values are synthetic; no mappings |
| MedDRA | ICH | licensed terminology | named only; example values are synthetic |
| IEC CIM via ENTSO-E CGMES profiles | IEC / ENTSO-E | Apache-2.0 (github.com/entsoe/CGMES-AP); its NOTICE is carried in `NOTICE` | class and property IRIs; IEC 61970/61968/62325 identifiers are used by name only |
| DCSA standards | DCSA | licence not confirmed (no machine-readable source resolved) | names and identifiers only; nothing is copied |
| IATA ONE Record | IATA | MIT, Copyright (c) 2025 IATA-Cargo (github.com/IATA-Cargo/ONE-Record) | class and property IRIs |
| UN/CEFACT and UN/LOCODE | UNECE | cited | cited |
| GS1 EPCIS / CBV | GS1 | cited | cited |
| OASIS UBL 2.x; STIX 2.1 | OASIS | cited | cited |
| Peppol BIS Billing 3.0 / EN 16931 | OpenPeppol / CEN | EN 16931 is Copyright CEN; the OpenPeppol peppol-bis-invoice-3 repository has no licence file at the pinned commit, so no terms are confirmed | business-term identifiers (BT-n, BG-n) and names only; no text is copied, and the index is not committed |
| XBRL and IFRS Taxonomy | XBRL International / IFRS Foundation | cited | named only |
| ISO 20022, ISO 3166, ISO 4217 and other ISO standards | ISO | cited | cited by name and code |
| MITRE ATT&CK® | The MITRE Corporation | ATT&CK Terms of Use: royalty-free licence; the copyright designation and the licence must be reproduced in any copy (`LICENSES/LicenseRef-MITRE-ATTACK-TOU.txt`) | technique, tactic, group, software and mitigation IDs and names in `standards/attack-enterprise/index.json` |
| OCSF | OCSF project (a Series of LF Projects, LLC) | Apache-2.0; its NOTICE is carried in `NOTICE` | class and attribute names |
| NIST CSF 2.0 | NIST | US Government work | function and category IDs |
| CIS Controls v8.1 | Center for Internet Security | CC BY-NC-ND 4.0 | named only, no control text |
| ESCO; ISCO-08; O*NET | European Commission; ILO; US Department of Labor | ESCO reuse with attribution; O*NET CC BY 4.0 | cited |
| EU legislation (EUR-Lex) | European Union | reuse permitted with source acknowledgement | cited by number |
| FLUID Spec JSON Schema (0.7.6) | The FLUID Authors (github.com/open-data-protocol/fluid) | Apache-2.0, Copyright 2025 The FLUID Authors; no NOTICE file | vendored unchanged as `skills/industry-model-builder/scripts/schemas/fluid-schema-0.7.6.json` (with copies under `workbench/`) |
| Standards cited by name or number only: COSO, PCI DSS, SWIFT CBPR+, EPC SEPA rulebooks, ISDA CDM and CSA, Adobe XDM, IMO IMDG, ITU-T E.164, IEEE 1366, OWASP, FIRST TLP, ITIL, TM Forum GB941, eTOM and ODA, WHO ATC, InEK G-DRG | their respective owners | their owners' terms; none is licensed to this repository | named only; no text is copied. Example code values drawn on WHO ATC, G-DRG and SNOMED CT are synthetic, not real codes |

## Attributions

HL7® and FHIR® are registered trademarks of Health Level Seven International.

© 2026 The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation.
MITRE ATT&CK® is a registered trademark of The MITRE Corporation. The ATT&CK Terms of Use are in
`LICENSES/LicenseRef-MITRE-ATTACK-TOU.txt`.

Source acknowledgement for EU legislation: © European Union, https://eur-lex.europa.eu/, cited by act number.

The Code of Conduct (`CODE_OF_CONDUCT.md`) is adapted from the Contributor Covenant, version 2.1
(https://www.contributor-covenant.org), licensed under CC BY 4.0 (`LICENSES/CC-BY-4.0.txt`).

## LOINC notice

This material contains content from LOINC (https://loinc.org). LOINC is copyright Regenstrief Institute, Inc. and the Logical Observation Identifiers Names and Codes (LOINC) Committee and is available at no cost under the license at https://loinc.org/license. LOINC is a registered United States trademark of Regenstrief Institute, Inc.

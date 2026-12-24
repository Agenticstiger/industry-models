# Cyber Resilience industry horizontal

**175 pre-built, validated FLUID data products and 100 business use cases for cyber security and
digital operational resilience in any essential or important entity**, with overlays for telecommunications, financial
services, energy and utilities and health care, defined with the [FLUID](https://open-data-protocol.github.io/fluid/)
data-product standard at **schema v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). This is
the third **industry horizontal** of the library, after [CVM and Marketing](../cvm-marketing/README.md) and
[Contact Centre and Customer Service](../contact-centre/README.md): one capability every regulated organisation runs,
modelled once as a universal core and bound to each industry's books of record. Version 1 (November 2026).

## How this horizontal is built

- **Two spines.** `ict_asset_id` is the spine of security records (findings, alerts, access, encryption, changes);
  each asset maps to a `business_service_id`, the spine of resilience records (impact analyses and tolerances, plans,
  tests, downtime, the register of information). A business service is flagged where it is a DORA critical or
  important function, a NIS2 or CER essential service or an important business service. Incidents are
  `security_incident_id`, the same key and meaning as the Energy and Utilities and Health Care incident registers.
- **Sectors are industries; the lifecycle is NIST CSF 2.0.** The universal core (`cross-industry`) plus one overlay
  per industry: telco, financial services, energy and utilities, and health care. The functional areas are Govern, the
  supply chain (GV.SC drawn out of Govern), Identify, Protect, Detect, Respond and Recover.
- **Three kinds of product.** *Anchors* (SDP, source-aligned, the `bronze/` folder) read each industry's book of record without re-mastering it:
  operational assets, regulated services, sites, suppliers, workers and legal entities, service disruptions and their
  daily impact, usage baselines, safety incidents, maintenance windows, protected record access and account takeover
  signals, telco alarms, topology and roaming partners, and bank loss events and market infrastructure connections.
  *Core* products hold what security and resilience systems own: the asset, service and dependency inventory,
  identities and entitlements, vulnerabilities and exposure, data security and cryptography, detections, threat
  intelligence, incidents and their regulatory notifications, backup, continuity and testing, the ICT third-party
  register, and controls and ICT risk. *Overlays* hold only what one industry's rules or signals add: signalling
  firewall events, network DDoS mitigation, lawful interception access audit and telecom incident impact for telco;
  DORA function assessments, the register of information return, major-incident reports, TLPT and payment continuity
  for banks; the electricity network code's processes, perimeters and risk assessments, safety-system checks, setpoint
  changes, smart metering events and DER remote access for energy; patient record access, vigilance reports,
  patient-safety impact, clinical downtime readiness and EHR conformity for health care. Contract ids carry the `cr_`
  prefix.
- **One incident, many regimes.** An incident is classified against each regime's criteria; the Notification Clock
  Ledger runs every regime, authority and stage clock (NIS2, DORA, CER, the Cyber Resilience Act, the GDPR, the
  telecom breach rule and the electricity network code) under the rule version in force, and the Regulatory
  Notification Record holds what was filed and when.
- **Bindings.** [`bindings.yaml`](bindings.yaml) maps every anchor to the vertical product it reads (the
  [Financial Services](../financial-services/README.md), [Energy and Utilities](../energy-utilities/README.md),
  [Telecommunications](../telecom/README.md), [Telco Towers](../tower-management/README.md) and
  [Shipping and Logistics](../shipping-logistics/README.md) packs, the [HR and Workforce](../hr-workforce/README.md)
  Worker Master for telco and shipping workers and the [Contact Centre](../contact-centre/README.md)'s contact fraud
  alerts for energy and shipping customers; the Health Care pack, still in build, as pending), lists the gaps and the
  verticals' own cyber products that this pack's products feed or replace, and the links to the Contact Centre, CVM,
  HR and [Finance and Procurement](../finance-procurement/README.md) horizontals; the Supplier Anchor reads the
  Finance and Procurement Supplier Master for every industry.
- **Defend, never profile.** Staff monitoring serves security investigations only, under a register of permitted
  purposes; insider-risk signals carry a keyed hash and a risk band. Exploit detail and detection logic are restricted
  to security personas, secret values never enter a product (only their metadata), and threat intelligence keeps its
  TLP sharing label.

## The model

| | |
|---|---|
| Sectors (industries) | Universal cyber resilience core, Telecommunications, Financial Services, Energy and Utilities, Health Care |
| Data domains | 11 |
| Data products | 175 (115 SDP, 34 ADP, 26 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 100 in `fluid.dev/optimizer/v2`, the top 100 ranked from nine research lanes, values in EUR for the reference organisations |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Assets, Services and Dependencies | 15 | 6 | 3 |
| Identity and Access | 9 | 0 | 1 |
| Vulnerability and Exposure Management | 7 | 5 | 4 |
| Data Security and Cryptography | 5 | 2 | 0 |
| Security Monitoring and Detection | 12 | 4 | 2 |
| Threat Intelligence and Information Sharing | 5 | 0 | 0 |
| Incident Response and Reporting | 7 | 8 | 5 |
| Continuity, Recovery and Resilience Testing | 6 | 4 | 2 |
| ICT Third-Party and Supply-Chain Risk | 9 | 2 | 5 |
| Cyber Governance, Controls and Risk | 19 | 3 | 4 |
| Industry Anchors and Reference Data | 21 | 0 | 0 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP accepts events from a Redpanda Kafka estate: the CMDB and asset
  discovery, cloud security posture, identity governance and privileged access, vulnerability scanners, the SIEM, EDR
  and SOAR platforms, threat intelligence platforms, incident and ticketing tools, backup and continuity tools,
  contract and third-party risk registers, the GRC platform, and the binding layer that publishes the anchors from
  each industry's book of record. The acquisition is declared in each contract's `builds` block.
- **Lakehouse**: every product is a governed Delta table in Databricks Unity Catalog (`binding.platform: databricks`),
  in catalogs `cr_bronze`, `cr_silver` and `cr_gold`, workspace region `eu-central-1`. ADPs and CDPs
  build with `dbt-databricks` (scheduled) or Spark Structured Streaming (continuous). Platform bindings are
  `deployment-mode: mock`.
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Personal and security-sensitive data**: raw personal identifiers are hashed in the source feed (`policy.privacy.masking`);
  every other personal-data column, and every security-sensitive column (exploit detail, detection logic, exposure
  detail), is restricted to the data stewards and the personas named for it (`policy.authz.columnRestrictions`), and
  the AI agent gateway is denied those columns.
- **AI governance**: every product carries an `agentPolicy` (open, controlled or restricted); training, fine-tuning
  and embedding are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI
  instructions, example questions and synonyms for agents.

## Use cases

The top 100 use cases come from nine research lanes (method and foundations, regulation, identify and protect,
detect, respond and recover, supply chain and governance, and the telco, financial services, energy and health care
overlays), checked against their sources, merged, ranked by evidence with floors per industry and per lifecycle
stage, and written as `fluid.dev/optimizer/v2` files. Universal use cases say, industry by industry, what changes.
See [`use-cases/README.md`](use-cases/README.md) and
[`use-case-research/README.md`](use-case-research/README.md).

## Load into a Command Center

Import the use cases with the Command Center's catalogue importer (the command is in
[`use-cases/README.md`](use-cases/README.md)) and `fluid publish` the contracts in layer order (SDP, then ADP,
then CDP). Needs the `fluid` CLI (data-product-forge 0.27 or later).

## Validation

```bash
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh cyber-resilience
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

The contracts are generated from one definition per product in
[`workbench/cyber-resilience/products/`](../workbench/cyber-resilience/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/cyber-resilience/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md), chapter 11 for horizontals.

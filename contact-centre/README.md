# Contact Centre and Customer Service (B2C) industry horizontal

**148 pre-built, validated FLUID data products and 106 business use cases for contact centres and
customer service in any B2C business**, with overlays for telecommunications, financial services and energy and
utilities, defined with the [FLUID](https://open-data-protocol.github.io/fluid/) data-product standard at **schema
v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). This is the second **industry
horizontal** of the library, after [CVM and Marketing](../cvm-marketing/README.md): one capability every consumer
business runs, modelled once as a universal core and bound to each industry's books of record. Version 1 (November 2026).

## How this horizontal is built

- **The case is the spine.** `case_id` is one customer need from first contact to resolution; every call, chat,
  message, email or video session is an `interaction_id` (the same key and meaning as CVM and Marketing) and every leg
  of it an `interaction_segment_id`. Case Contact Links tie contacts to cases; Case External Record Links tie cases to
  the industry records behind them (tickets, appointments, disputes, bills).
- **Sectors are industries.** The universal service core (`cross-industry`) plus one overlay per industry: telco,
  financial services, energy and utilities.
- **Three kinds of product.** *Anchors* (SDP, source-aligned, the `bronze/` folder) read each industry's book of record (customer, account, holding,
  offering, bill, arrears, orders, switching, disruptions, appointments, fraud cases, protection flags) and its
  industry-only signals without re-mastering them; *core* products hold what service systems own (contacts, routing,
  bots and AI agents, cases, complaints, verification, support needs, workforce, recordings, quality, knowledge,
  surveys, the service AI inventory and four models: a driver-based forecast and contact-propensity, repeat-contact and
  complaint-escalation scores); *overlays* hold only what one industry's rules or signals add (telco porting, faults and
  speed remedies; bank refund clocks, scam reports and MiFID recordings; energy priority contacts and pre-disconnection
  evidence). Contract ids carry the `cc_` prefix because the shared anchors keep CVM's names.
- **Bindings.** [`bindings.yaml`](bindings.yaml) maps every anchor to the vertical product it reads (the
  [Financial Services](../financial-services/README.md), [Energy and Utilities](../energy-utilities/README.md),
  [Telecommunications](../telecom/README.md) and [Shipping and Logistics](../shipping-logistics/README.md) packs; for
  shipping, the consumer parcel accounts), lists the gaps, the vertical equivalents, the CVM and Marketing
  products that can bind to this pack, and the [Finance and Procurement](../finance-procurement/README.md) ledger
  that reads its collection steps.
- **Protection, never targeting.** Support needs, vulnerability, financial difficulty and bereavement reach other
  products only through the Customer Protection Signal Anchor, as flags that route, support or suppress selling; no
  product infers an agent's emotion, and automated agent scoring always has human review (AI Act Article 5(1)(f) and
  Annex III).
- **Unbundling.** A supplier's service desk never reads distribution-network products; network outage, impact and
  appointment rows carry `operator_role` and are filtered for supplier readers.

## The model

| | |
|---|---|
| Sectors (industries) | Universal service core, Telecommunications, Financial Services, Energy and Utilities |
| Data domains | 11 |
| Data products | 148 (99 SDP, 24 ADP, 25 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 100 in `fluid.dev/optimizer/v2`, the top 100 ranked from seven research lanes, values in EUR for the reference businesses |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Contacts and Routing | 6 | 1 | 1 |
| Self-Service and Conversational AI | 6 | 1 | 1 |
| Cases and Back Office | 6 | 7 | 1 |
| Complaints and Redress | 7 | 2 | 5 |
| Verification and Customer Protection | 12 | 2 | 3 |
| Workforce Management | 10 | 2 | 2 |
| Quality and Conversation Analytics | 6 | 4 | 0 |
| Knowledge and Agent Assist | 4 | 3 | 2 |
| Service Performance and Feedback | 2 | 1 | 7 |
| Service Governance and AI Oversight | 7 | 1 | 3 |
| Industry Anchors and Reference Data | 33 | 0 | 0 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP accepts events from a Redpanda Kafka estate: contact records from
  the contact-centre platform, IVR and bot platforms, CRM case and complaint management, workforce management,
  recording, quality and speech analytics, knowledge and survey tools, the binding layer that publishes the anchors
  from each industry's book of record, and periodic merges from outsourcing partners. The acquisition is declared in
  each contract's `builds` block.
- **Lakehouse**: every product is a governed Delta table in Databricks Unity Catalog (`binding.platform: databricks`),
  in catalogs `cc_bronze`, `cc_silver` and `cc_gold`, workspace region `eu-central-1`. ADPs and CDPs
  build with `dbt-databricks` (scheduled) or Spark Structured Streaming (continuous). Platform bindings are
  `deployment-mode: mock`.
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Personal data**: raw contact values and device identifiers are hashed in the source feed (`policy.privacy.masking`); every
  other personal-data column is restricted to the data stewards and the personas named for it
  (`policy.authz.columnRestrictions`), and the AI agent gateway is denied those columns.
- **AI governance**: every product carries an `agentPolicy` (open, controlled, restricted or none: voiceprint consent
  records are closed to AI agents); training, fine-tuning and embedding are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI
  instructions, example questions and synonyms for agents.

## Use cases

The 106 use cases come from nine research lanes (method and foundations, regulation, operations and workforce,
resolution and experience, and the telco, financial services and energy overlays), checked against their sources,
merged, ranked by evidence with floors per industry and per service-lifecycle stage, and written as `fluid.dev/optimizer/v2`
files. Universal use cases say, industry by industry, what changes. See
[`use-cases/README.md`](use-cases/README.md) and [`use-case-research/README.md`](use-case-research/README.md).

## Validation

```bash
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh contact-centre
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

The contracts are generated from one definition per product in
[`workbench/contact-centre/products/`](../workbench/contact-centre/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/contact-centre/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md), chapter 11 for horizontals.

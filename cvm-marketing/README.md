# CVM and Marketing (B2C) industry horizontal

**162 pre-built, validated FLUID data products and 98 business use cases for customer value management
and consumer marketing in any B2C business**, with overlays for telecommunications, financial services and energy and
utilities, defined with the [FLUID](https://open-data-protocol.github.io/fluid/) data-product standard at **schema
v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). This is the first **industry
horizontal** of the library: one capability that every consumer business runs, modelled once as a universal core and
bound to each industry's own books of record through anchors. Version 1 (November 2026).

## How a horizontal is built

- **Sectors are industries.** The universal B2C core (`cross-industry`) plus one overlay per industry: telco, financial
  services, energy and utilities.
- **Three kinds of product.** *Anchors* (SDP, source-aligned, the `bronze/` folder) read each industry's book of record (customer, account, product
  holding, offering and price, bill and usage, orders, switching, complaints, protection flags) and its industry-only
  signals (telco usage and network experience, bank cash flow and balances, smart-meter consumption) without
  re-mastering them; *core* products hold what marketing's own systems own (identity graph, consent, profiles,
  campaigns, offers, decisions, media, loyalty, surveys, scores, experiments, governance registers); *overlays* hold
  only what one industry's rules or signals add (the telco commitment register and best-tariff advice, bank target
  markets, energy dynamic-tariff suitability and smart-meter features). Every contract carries `product-kind` and
  `industry-scope` labels.
- **Industry signals feed universal models.** One feature product per industry (Telco Subscriber Feature Snapshot,
  Bank Customer Feature Snapshot, Energy Switching Risk Features) carries its signals into the universal churn and uplift
  scores (and, through churn, lifetime value), so the models stay universal; telco traffic data and smart-meter data enter marketing only
  under their own consent.
- **Bindings.** [`bindings.yaml`](bindings.yaml) maps every anchor to the vertical product it reads: the
  [Financial Services](../financial-services/README.md), [Energy and Utilities](../energy-utilities/README.md) and
  [Telecommunications](../telecom/README.md) packs, the [Shipping and Logistics](../shipping-logistics/README.md) pack for
  consumer parcel shippers (never parcel recipients), and for telco and shipping calls, chats and complaints the
  [Contact Centre and Service](../contact-centre/README.md) horizontal, which masters them. Each telco and shipping row
  maps the anchor's keys to the source's (a telecom `subscription_id` becomes `product_holding_id` with a TEL prefix, a
  consumer parcel `shipper_account_id` becomes `customer_id` with an SL prefix). It
  lists the ports a vertical still lacks as gaps, and the vertical products that already do part of a horizontal
  product's job as equivalents. Replace the sources to deploy on your own estate.
- **Protection, never targeting.** Vulnerability, financial difficulty and special-category signals reach marketing
  only as suppression or support flags (AI Act Article 5(1)(b), GDPR Article 9); early-warning support triggers pause
  selling while a customer is helped.

## The model

| | |
|---|---|
| Sectors (industries) | Universal B2C core, Telecommunications, Financial Services, Energy and Utilities |
| Data domains | 11 |
| Data products | 162 (85 SDP, 47 ADP, 30 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 98 in `fluid.dev/optimizer/v2`, ranked on evidence from nine research lanes, values in EUR for the reference businesses |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Customer Identity and Consent | 9 | 4 | 1 |
| Customer Profile and Segments | 3 | 9 | 1 |
| Digital Engagement and Interactions | 2 | 3 | 1 |
| Campaigns and Journeys | 6 | 7 | 2 |
| Offers and Decisioning | 5 | 6 | 5 |
| Paid Media and Acquisition | 10 | 5 | 1 |
| Loyalty and Rewards | 3 | 1 | 1 |
| Customer Experience and Voice | 2 | 2 | 1 |
| Customer Value Analytics | 3 | 5 | 12 |
| Marketing Governance and Content | 10 | 5 | 5 |
| Industry Anchors and Reference Data | 32 | 0 | 0 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP accepts events from a Redpanda Kafka estate: CDC topics from the
  customer data platform, consent management platform, marketing automation, decisioning and loyalty systems, the
  binding layer that publishes the anchors from each industry's book of record, and periodic merges from ad platforms,
  partners and survey tools. The acquisition is declared in each contract's `builds` block.
- **Lakehouse**: every product is a governed Delta table in Databricks Unity Catalog (`binding.platform: databricks`),
  in catalogs `cvm_bronze`, `cvm_silver` and `cvm_gold`, workspace region `eu-central-1`. ADPs and CDPs
  build with `dbt-databricks` (scheduled) or Spark Structured Streaming (continuous). Platform bindings are
  `deployment-mode: mock`.
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Personal data**: raw contact values and device identifiers are hashed in the source feed (`policy.privacy.masking`); every
  other personal-data column is restricted to the data stewards and the personas named for it
  (`policy.authz.columnRestrictions`), and the AI agent gateway is denied those columns.
- **AI governance**: every product carries an `agentPolicy` (open, controlled or restricted tier); training,
  fine-tuning and embedding are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI
  instructions, example questions and synonyms for agents.

## Use cases

The 98 use cases come from nine research lanes (method and data foundations, trust and regulation, acquisition
and media, lifecycle CVM, and the telco, financial services and energy overlays), checked against their sources,
merged, ranked by evidence with floors per industry and per lifecycle stage, and written as `fluid.dev/optimizer/v2`
files. Universal use cases say, industry by industry, what changes. See
[`use-cases/README.md`](use-cases/README.md) and [`use-case-research/README.md`](use-case-research/README.md).

## Validation

```bash
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh cvm-marketing
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

The contracts are generated from one definition per product in
[`workbench/cvm-marketing/products/`](../workbench/cvm-marketing/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/cvm-marketing/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md), chapter 11 for horizontals.

# HR and Workforce industry horizontal

**111 pre-built, validated FLUID data products and 100 business use cases for the people function of
any EU employer**, with overlays for telecommunications, financial services, energy and utilities and health care,
defined with the [FLUID](https://open-data-protocol.github.io/fluid/) data-product standard at **schema
v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). This is the fourth **industry
horizontal** of the library, after [CVM and Marketing](../cvm-marketing/README.md), [Contact Centre and Customer
Service](../contact-centre/README.md) and [Cyber Resilience](../cyber-resilience/README.md). Release 1 (November 2026)
holds the products a first website release needs in every domain and industry ring; Release 2 adds 35 more (the ids
are frozen, so nothing moves).

## How this horizontal is built

- **One spine.** `worker_id` is one person for life across rehires (the key cyber-resilience's Worker Anchor already
  uses); each `engagement_id` is an employment contract, agency assignment, contractor engagement, traineeship or
  board appointment with one legal employer; positions, organisation units and job profiles (mapped to ISCO-08 and
  ESCO) place it. A Worker Identity Crosswalk maps the verticals' own staff keys to it.
- **Sectors are industries; the lifecycle is the worker's.** The universal core (`cross-industry`) plus one overlay per
  industry: telco, financial services, energy and utilities, and health care. The functional areas run from planning
  through hiring, joining, deployment, reward, development, performance, safety and wellbeing, voice and the extended
  workforce to governance and reporting.
- **Three kinds of product.** *Anchors* (SDP, source-aligned, the `bronze/` folder) read each industry's book of record without re-mastering it: legal
  entities, sites, cost centres, suppliers, work orders, field assignments, permits to work, operational emergencies,
  safety incidents, care settings and ward staffing, the institution's prudential profile, AI systems and authorities.
  Cost centres and suppliers are read from the masters of the [Finance and Procurement](../finance-procurement/README.md)
  horizontal, for every industry.
  *Core* products hold what the people function's systems own. *Overlays* hold only what one industry's rules add:
  suitability assessments, statements of responsibilities, identified staff and their pay compliance for banks;
  fitness-to-practise restrictions and sharps injuries for health care; unbundled staff assignments and separation
  evidence for energy network operators; lawful-interception cell membership for telcos. Contract ids carry the
  `hr_` prefix.
- **Equivalents.** Where a vertical already holds HR records (Energy and Utilities DP261, DP262, DP265, DP271, DP273
  and DP279; Health Care DP358, DP361, DP369, DP370, DP371, DP373 and DP378; Telco Towers DP149, DP150 and DP151), this
  pack's core product is their equivalent and keeps their key names; [`bindings.yaml`](bindings.yaml) records each one.
- **Support people, never covertly score them.** No product infers emotions at work or scores a person from
  monitoring data; every AI output about a worker or candidate is logged with the accountable human decision;
  occupational health outcomes are coded results only; aggregates reaching managers suppress small groups.

## The model

| | |
|---|---|
| Sectors (industries) | Universal HR and workforce core, Telecommunications, Financial Services, Energy and Utilities, Health Care |
| Data domains | 12 |
| Data products | 111 (82 SDP, 13 ADP, 16 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 100 in `fluid.dev/optimizer/v2`, the top 100 ranked from nine research lanes, values in EUR for the reference employers |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Workforce Core and Organisation | 14 | 0 | 2 |
| Recruiting and Onboarding | 3 | 0 | 1 |
| Pay, Reward and Benefits | 7 | 3 | 2 |
| Time, Attendance and Absence | 4 | 4 | 0 |
| Workforce Planning and Scheduling | 3 | 0 | 2 |
| Skills, Learning and Credentials | 8 | 2 | 2 |
| Performance, Talent and Succession | 2 | 0 | 1 |
| Employee Voice, Relations and Conduct | 6 | 0 | 0 |
| Occupational Health, Safety and Wellbeing | 5 | 1 | 1 |
| Contingent Workforce and Labour Suppliers | 7 | 2 | 1 |
| Workforce Reporting and People Governance | 6 | 1 | 4 |
| Industry Anchors and Reference Data | 17 | 0 | 0 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP accepts events from a Redpanda Kafka estate: core HR, applicant
  tracking, payroll, compensation, time and attendance, workforce management and rostering, learning and credential
  systems, talent, case management and the whistleblowing channel, occupational health, the vendor management system,
  surveys, and the binding layer that publishes the anchors from each industry's book of record. The acquisition is
  declared in each contract's `builds` block.
- **Lakehouse**: every product is a governed Delta table in Databricks Unity Catalog (`binding.platform: databricks`),
  in catalogs `hr_bronze`, `hr_silver` and `hr_gold`, workspace region `eu-central-1`. ADPs and CDPs build
  with `dbt-databricks` (scheduled) or Spark Structured Streaming (continuous). Platform bindings are
  `deployment-mode: mock`.
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Personal data**: identifiers a product only joins on are hashed in the source feed (`policy.privacy.masking`); every other
  personal-data column (pay, health outcomes, case outcomes, vetting results) is restricted to the data stewards and the
  personas named for it (`policy.authz.columnRestrictions`), and the AI agent gateway is denied those columns.
- **AI governance**: every product carries an `agentPolicy` (open, controlled, restricted or none); training,
  fine-tuning and embedding are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI
  instructions, example questions and synonyms for agents.

## Use cases

The top 100 use cases come from nine research lanes (method and foundations, regulation, hire to pay, develop and protect, the contingent
workforce and reporting, health care, financial services, the field workforce, and a telco and energy top-up), checked against their sources, merged, ranked by evidence with floors per industry and per lifecycle
stage, and written as `fluid.dev/optimizer/v2` files. Universal use cases say, industry by industry, what changes.
See [`use-cases/README.md`](use-cases/README.md) and
[`use-case-research/README.md`](use-case-research/README.md).

## Load into a Command Center

Import the use cases with the Command Center's catalogue importer (the command is in
[`use-cases/README.md`](use-cases/README.md)) and `fluid publish` the contracts in layer order (SDP, then ADP,
then CDP). Needs the `fluid` CLI (data-product-forge 0.27 or later).

## Validation

```bash
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh hr-workforce
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

The contracts are generated from one definition per product in
[`workbench/hr-workforce/products/`](../workbench/hr-workforce/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/hr-workforce/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md), chapter 11 for horizontals.

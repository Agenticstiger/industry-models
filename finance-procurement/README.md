# Finance and Procurement industry horizontal

**208 pre-built, validated FLUID data products and 132 business use cases for the finance and
procurement function of any EU group**, with overlays for telecommunications, financial services, energy and
utilities, health care, and shipping and logistics, defined with the [FLUID](https://open-data-protocol.github.io/fluid/) data-product standard
at **schema v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). This is the fifth **industry
horizontal** of the library, after [CVM and Marketing](../cvm-marketing/README.md), [Contact Centre and Customer
Service](../contact-centre/README.md), [Cyber Resilience](../cyber-resilience/README.md) and [HR and
Workforce](../hr-workforce/README.md). Release 1 (December 2026) held the products a first website release needs in
every domain and industry ring; Release 2 adds 57 more and the Shipping and Logistics ring adds 12 (the ids are frozen,
so nothing moves).

## How this horizontal is built

- **One set of books.** The ledger (`ledger_id`: one ledger of one legal entity, leading IFRS or local), the group chart
  of accounts, the accounting periods, cost and profit centres, journal headers and lines and the balances they build
  are mastered here; so are the supplier master with its sites and verified bank accounts, the group's own bank
  accounts and the group exchange rates. The verticals' own copies (general ledgers, charts of accounts, cost centres,
  supplier lists, purchase orders) become equivalents that map to them.
- **Sectors are industries; the functional areas are the finance cycle.** The universal core (`cross-industry`) plus
  one overlay per industry: telco, financial services, energy and utilities, health care, and shipping and logistics. The areas run from plan,
  source, onboard, buy and pay through earn and collect, account and close, consolidate and report, fund, comply on
  tax and invest, to control and assure.
- **Three kinds of product.** *Anchors* (SDP, source-aligned, the `bronze/` folder) read each industry's book of record without re-mastering it: legal
  entities, customer accounts and invoices, collections protection holds, physical assets, sites, work orders, capital
  projects, items bought, regulated activities, workforce cost, care activity and funder contracts, and a bank's
  instrument accounting. *Core* products hold what the finance and procurement function's own systems master.
  *Overlays* hold only what one industry's rules add: FINREP mapping and the outsourcing register for banks; unbundled
  activity accounts and the regulatory asset base for energy networks; separated regulatory accounts and wholesale
  settlements for telcos; patient-level costing and funder income for health systems; tonnage tax, voyage revenue,
  maritime emissions and customs duty for shipping and logistics groups. Contract ids carry the `fp_`
  prefix.
- **Equivalents.** Where a vertical already holds finance records (Energy and Utilities, Health Care, Telecommunications,
  Telco Towers and Financial Services each keep a general ledger, a chart of accounts, cost centres or a supplier list),
  this pack's core product is their equivalent and keeps their key names; [`bindings.yaml`](bindings.yaml) records each one.
- **Books you can sign, people you protect.** Every approval-bearing record names its preparer and a different approver;
  no AI agent posts, approves, locks a period or releases a payment, and every AI suggestion is logged with the human
  decision; bank account numbers appear in clear only in their two masters and are hashed everywhere else; unpublished
  results are restricted as possible inside information until they are published; customers in difficulty reach
  collections only as protection holds, never as a score.

## The model

| | |
|---|---|
| Sectors (industries) | Universal finance and procurement core, Telecommunications, Financial Services, Energy and Utilities, Health Care, Shipping and Logistics |
| Data domains | 12 |
| Data products | 208 (98 SDP, 78 ADP, 32 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 132 in `fluid.dev/optimizer/v2`, ranked from eleven research lanes, values in EUR for the reference groups |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| General Ledger and Close | 9 | 8 | 1 |
| Consolidation and External Reporting | 4 | 10 | 7 |
| Planning, Budgeting and Performance | 3 | 5 | 3 |
| Treasury, Cash and Payments | 10 | 8 | 2 |
| Tax and E-invoicing | 9 | 13 | 7 |
| Accounts Payable and Expenses | 5 | 3 | 2 |
| Revenue, Receivables and Credit | 1 | 12 | 3 |
| Sourcing, Contracts and Purchasing | 8 | 2 | 2 |
| Supplier Master and Risk | 8 | 1 | 2 |
| Fixed Assets, Capital Projects and Leases | 4 | 10 | 1 |
| Internal Controls, Audit and Finance Fraud | 10 | 6 | 2 |
| Industry Anchors and Reference Data | 27 | 0 | 0 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP accepts events from a Redpanda Kafka estate: the ERP general ledger,
  payables, receivables and asset modules, procure-to-pay and sourcing, master-data governance, the treasury management
  system and the bank channel (ISO 20022), the tax engine and the e-invoicing gateway, consolidation, planning,
  governance, risk and compliance, close management, disclosure, and the binding layer that publishes the anchors from
  each industry's book of record. The acquisition is declared in each contract's `builds` block.
- **Lakehouse**: every product is a governed Delta table in Databricks Unity Catalog (`binding.platform: databricks`),
  in catalogs `fp_bronze`, `fp_silver` and `fp_gold`, workspace region `eu-central-1`. ADPs and CDPs build
  with `dbt-databricks` (scheduled) or Spark Structured Streaming (continuous). Platform bindings are
  `deployment-mode: mock`.
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Restricted and personal data**: identifiers a product only joins on are hashed or tokenised in the source feed
  (`policy.privacy.masking`); bank details, inside information and screening detail are restricted to the data stewards
  and the personas named for them (`policy.authz.columnRestrictions`), and the AI agent gateway is denied those columns.
- **AI governance**: every product carries an `agentPolicy` (open, controlled, restricted or none); training,
  fine-tuning and embedding are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI
  instructions, example questions and synonyms for agents.

## Use cases

The use cases come from eleven research lanes (method and foundations, cross-industry regulation, tax, record to report,
planning and treasury, source to pay, revenue and assets, financial services, networks, health care, and a gap pass)
and the Shipping and Logistics ring's own research,
checked against their sources, merged, ranked by evidence with floors per industry, written as
`fluid.dev/optimizer/v2` files and value-reviewed by an expert before publication. Universal use cases say, industry by
industry, what changes. See [`use-cases/README.md`](use-cases/README.md) and
[`use-case-research/README.md`](use-case-research/README.md).

## Load into a Command Center

Import the use cases with the Command Center's catalogue importer (the command is in
[`use-cases/README.md`](use-cases/README.md)) and `fluid publish` the contracts in layer order (SDP, then ADP,
then CDP). Needs the `fluid` CLI (data-product-forge 0.27 or later).

## Validation

```bash
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh finance-procurement
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

The contracts are generated from one definition per product in
[`workbench/finance-procurement/products/`](../workbench/finance-procurement/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/finance-procurement/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md), chapter 11 for horizontals.

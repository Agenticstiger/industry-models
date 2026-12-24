# Telecommunications industry pack

**528 pre-built, validated FLUID data products and 120 business use cases for an integrated
telecoms operator**, defined with the [FLUID](https://open-data-protocol.github.io/fluid/) data-product standard at
**schema v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). The pack models a fictional
converged operator in two EU member states under the European Electronic Communications Code: consumer mobile and home
broadband, converged households, business and public sector, wholesale and carrier, IoT, TV and digital services, and
the network that serves them all. The pack is built in numbered releases. Release 1 (December 2026) holds the products the top 100 use cases need, with every
domain and business type populated; Release 2 adds 177 more and five sit in the backlog (the ids are frozen, so nothing
moves).

## How this pack is built

- **The operator's book of record.** Customers and accounts, the product catalogue, orders, the installed base of
  subscriptions, numbers and SIMs, usage and charging, billing and collections, revenue assurance and fraud, service
  fulfilment, the network's resources, operations and planning, wholesale and roaming, enterprise and IoT, devices, and
  the records telecoms law asks for. Keys follow TM Forum Open API entities (party, customer, customer account, product
  offering, product order, service, resource) and keep the library's shared names (`customer_id`,
  `customer_account_id`, `household_id`, `site_id`, `device_model_id`, `work_order_id`); each key has one owning
  product. Contract ids carry the `tc_` prefix.
- **Read, never re-mastered.** Households come from the [CVM and Marketing](../cvm-marketing/README.md) horizontal,
  interactions and service cases from [Contact Centre and Customer Service](../contact-centre/README.md), security
  incidents from [Cyber Resilience](../cyber-resilience/README.md), workers from [HR and
  Workforce](../hr-workforce/README.md) and passive towers from [Telco Towers](../tower-management/README.md), each
  through an anchor in the Data Governance, Anchors and Links domain. Telecoms fraud and revenue assurance stay here:
  they are commercial controls, not security operations.
- **Consent for traffic data.** Per-line traffic, location, usage and roaming data reach marketing, the CVM horizontal
  or a churn or retention score only where the Telecoms Consent and Preference Position (DP021) records the ePrivacy
  traffic-data consent for that purpose; marketing channel permission alone is not enough.
- **The deep dive.** Household Holdings and Revenue Monthly (DP024) joins the lines, bundles, bills and partner
  entitlements of every home into one governed row per household each month.

## The model

| | |
|---|---|
| Sectors (business types) | Consumer mobile, Consumer broadband and converged homes, Business and public sector, Wholesale and carrier, IoT and connected things, TV and digital services, Network and shared operations |
| Data domains | 16 |
| Data products | 528 (278 SDP, 150 ADP, 100 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 120 in `fluid.dev/optimizer/v2`, the top 100 ranked from seventeen research lanes, values in EUR for the reference operator |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Customer and Party | 15 | 6 | 5 |
| Product Catalogue, Content and Offers | 15 | 2 | 5 |
| Sales, Channels and Orders | 12 | 3 | 3 |
| Subscriptions, Numbers and SIMs | 23 | 6 | 6 |
| Usage, Mediation and Charging | 15 | 13 | 3 |
| Billing, Revenue and Collections | 21 | 11 | 7 |
| Revenue Assurance and Fraud | 11 | 16 | 3 |
| Service Fulfilment, Inventory and Field Work | 21 | 7 | 6 |
| Network Resources and Topology | 23 | 9 | 4 |
| Network Operations and Assurance | 17 | 20 | 8 |
| Network Planning, Spectrum and Investment | 21 | 15 | 14 |
| Wholesale, Interconnect and Roaming | 20 | 12 | 5 |
| Enterprise and IoT Solutions | 18 | 10 | 6 |
| Devices, Supply Chain and Customer Equipment | 21 | 6 | 7 |
| Regulatory and Lawful Compliance | 14 | 7 | 17 |
| Data Governance, Anchors and Links | 11 | 7 | 1 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP **accepts events from a Redpanda Kafka estate**: CDC topics for the
  systems of record (party and customer management, the product catalogue, order management, product and resource
  inventory, charging and billing, the fraud and revenue assurance tools, field service, finance and the regulatory
  registers), event topics for mediation, network telemetry, alarms and CPE management, and periodic merges from
  reference registers and the library's bindings. The acquisition is declared in each contract's `builds` block.
- **Lakehouse**: every product is a **governed Delta table in Databricks Unity Catalog** (`binding.platform:
  databricks`), in catalogs `tc_bronze`, `tc_silver` and `tc_gold`, workspace region `eu-central-1`. ADP and CDP
  products build with `dbt-databricks` (scheduled) or Spark Structured Streaming (continuous). Platform bindings are
  `deployment-mode: mock`.
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Personal and restricted data**: where a product only joins on a personal identifier, it is hashed in the source feed
  (`policy.privacy.masking`); other personal data (names, contact points, numbers, per-line usage, traffic and
  location, credit and payment data, vulnerability flags) is restricted to the data stewards and the personas named for
  it (`policy.authz.columnRestrictions`), and so are security-sensitive and legally secret records such as lawful
  requests. The AI agent gateway is denied those columns.
- **AI governance**: every product carries an `agentPolicy` (open, controlled, restricted or none); training,
  fine-tuning and embedding are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI
  instructions, example questions and synonyms for agents.

## Use cases

The top 100 use cases come from seventeen research lanes across the seven business types and the operator's
functions, checked against their sources, merged, ranked by evidence with floors per business type and per
function, reviewed by two independent reviewers, and written as `fluid.dev/optimizer/v2` files that name the products they
need, the product metrics that show they work and a value model sized for the reference operator. See the generated
catalogue in [`use-cases/README.md`](use-cases/README.md) and the method, matrix and gaps in
[`use-case-research/README.md`](use-case-research/README.md).

## Equivalents in the Finance and Procurement horizontal

The [Finance and Procurement](../finance-procurement/README.md) horizontal (Release 1, December 2026) masters the
group's finance records: the chart of accounts, the general ledger, cost and profit centres, the supplier master and
the books of group reporting, treasury, tax, payables, receivables and revenue, procurement, and assets and leases.
**24 products of this pack keep part of those records**, so the horizontal holds an equivalent of each (the
`equivalents` list of [`finance-procurement/bindings.yaml`](../finance-procurement/bindings.yaml), 26 pairs). In
a group that runs both packs the horizontal's product masters the record and replaces or is fed by the product here;
nothing in this pack changes (no contract, column, key, metric or use case). Where a source key's name differs, the
horizontal maps it through its Finance Source Key Crosswalk
([DP183](../finance-procurement/bronze/dp183_finance_source_key_crosswalk.fluid.yaml)); keys it mints for derived
rows are its own. Brackets name the part of a product that the horizontal holds.

| Product in this pack | Finance and Procurement product that masters the record | Keys |
|---|---|---|
| DP137 [Cost Centre Register](bronze/dp137_cost_centre_register.fluid.yaml) | DP004 [Cost Centre Hierarchy](../finance-procurement/bronze/dp004_cost_centre_hierarchy.fluid.yaml) | `cost_centre_id`, same name |
| DP137 [Cost Centre Register](bronze/dp137_cost_centre_register.fluid.yaml) (`operating_segment_code`) | DP005 [Profit Centre and Segment Hierarchy](../finance-procurement/bronze/dp005_profit_centre_and_segment_hierarchy.fluid.yaml) | segment codes map to `profit_centre_id` |
| DP142 [E-invoice Transmission Log](bronze/dp142_e_invoice_transmission_log.fluid.yaml) | DP077 [E-invoice Exchange Log](../finance-procurement/bronze/dp077_e_invoice_exchange_log.fluid.yaml) | `einvoice_transmission_id` maps to `einvoice_exchange_id`; `invoice_id` stays the bill key |
| DP143 [General Ledger Account Register](bronze/dp143_general_ledger_account_register.fluid.yaml) | DP002 [Group Chart of Accounts](../finance-procurement/bronze/dp002_group_chart_of_accounts.fluid.yaml) | `gl_account_id`, same name; the GL- form passes unchanged |
| DP144 [General Ledger Journal Lines](bronze/dp144_general_ledger_journal_lines.fluid.yaml) (`journal_entry_id`, `posting_source_code`, `source_run_ref`) | DP006 [Journal Entry Header](../finance-procurement/bronze/dp006_journal_entry_header.fluid.yaml) | `journal_entry_id`, in both |
| DP144 [General Ledger Journal Lines](bronze/dp144_general_ledger_journal_lines.fluid.yaml) | DP007 [General Ledger Journal Line](../finance-procurement/bronze/dp007_general_ledger_journal_line.fluid.yaml) | `journal_line_id`, same name |
| DP145 [Payment Allocation Events](bronze/dp145_payment_allocation_events.fluid.yaml) | DP114 [Cash Application Match Ledger](../finance-procurement/silver/dp114_cash_application_match_ledger.fluid.yaml) | `payment_allocation_id`, same name |
| DP148 [Payment Register](bronze/dp148_payment_register.fluid.yaml) | DP110 [Customer Payment and Remittance Register](../finance-procurement/bronze/dp110_customer_payment_and_remittance_register.fluid.yaml) | `payment_id` maps to `customer_payment_id` |
| DP149 [Standalone Selling Price Reference](bronze/dp149_standalone_selling_price_reference.fluid.yaml) | DP111 [Revenue Contract and Performance Obligation Register](../finance-procurement/silver/dp111_revenue_contract_and_performance_obligation_register.fluid.yaml) | `ssp_id` here, `performance_obligation_id` there |
| DP150 [Accounts Receivable Open Item Ledger](silver/dp150_accounts_receivable_open_item_ledger.fluid.yaml) | DP109 [Receivable Open Item Ledger](../finance-procurement/silver/dp109_receivable_open_item_ledger.fluid.yaml) | `ar_item_id`, same name |
| DP151 [Billing to Ledger Reconciliation](silver/dp151_billing_to_ledger_reconciliation.fluid.yaml) | DP012 [Account Reconciliation Certification](../finance-procurement/silver/dp012_account_reconciliation_certification.fluid.yaml) | `ledger_recon_id` here, `account_reconciliation_id` there |
| DP155 [IFRS 15 Performance Obligation Register](silver/dp155_ifrs_15_performance_obligation_register.fluid.yaml) | DP111 [Revenue Contract and Performance Obligation Register](../finance-procurement/silver/dp111_revenue_contract_and_performance_obligation_register.fluid.yaml) | `performance_obligation_id`, same name |
| DP156 [IFRS 15 Revenue Schedule](silver/dp156_ifrs_15_revenue_schedule.fluid.yaml) | DP112 [Revenue Schedule](../finance-procurement/silver/dp112_revenue_schedule.fluid.yaml) | `revenue_schedule_line_id`, same name |
| DP157 [Inter-company Billing Ledger](silver/dp157_inter_company_billing_ledger.fluid.yaml) | DP024 [Intercompany Transaction Match](../finance-procurement/silver/dp024_intercompany_transaction_match.fluid.yaml) | `intercompany_charge_id` here, `intercompany_match_id` there |
| DP165 [Receivables Expected Credit Loss Provision](gold/dp165_receivables_expected_credit_loss_provision.fluid.yaml) | DP121 [Trade Receivables Expected Credit Loss](../finance-procurement/gold/dp121_trade_receivables_expected_credit_loss.fluid.yaml) | `ecl_provision_id`, same name |
| DP311 [Capital Project Cost Postings](bronze/dp311_capital_project_cost_postings.fluid.yaml) | DP152 [Capital Cost and Capitalisation Ledger](../finance-procurement/silver/dp152_capital_cost_and_capitalisation_ledger.fluid.yaml) | `posting_line_id` maps to `capital_cost_line_id` |
| DP382 [Partner Settlement Ledger](silver/dp382_partner_settlement_ledger.fluid.yaml) | DP118 [Wholesale Settlement Accrual Ledger](../finance-procurement/silver/dp118_wholesale_settlement_accrual_ledger.fluid.yaml) | `partner_settlement_id`, same name |
| DP383 [Roaming Discount Settlement Position](silver/dp383_roaming_discount_settlement_position.fluid.yaml) (accrual columns) | DP118 [Wholesale Settlement Accrual Ledger](../finance-procurement/silver/dp118_wholesale_settlement_accrual_ledger.fluid.yaml) | `discount_position_id` here, `partner_settlement_id` there |
| DP431 [Purchase Order Lines](bronze/dp431_purchase_order_lines.fluid.yaml) | DP126 [Purchase Order Lines](../finance-procurement/bronze/dp126_purchase_order_lines.fluid.yaml) | `purchase_order_line_id`, same name |
| DP437 [Supplier Delivery and Goods Receipt Lines](bronze/dp437_supplier_delivery_and_goods_receipt_lines.fluid.yaml) | DP131 [Goods and Service Receipt Lines](../finance-procurement/bronze/dp131_goods_and_service_receipt_lines.fluid.yaml) | `goods_receipt_line_id`, same name |
| DP438 [Supplier Register](bronze/dp438_supplier_register.fluid.yaml) | DP136 [Supplier Master](../finance-procurement/bronze/dp136_supplier_master.fluid.yaml) | `supplier_id`, same name |
| DP513 [Offering and Segment Contribution Margin Monthly](gold/dp513_offering_and_segment_contribution_margin_monthly.fluid.yaml) | DP050 [Line Profitability Monthly](../finance-procurement/gold/dp050_line_profitability_monthly.fluid.yaml) | `offering_margin_month_id` here, `line_profitability_id` there |
| DP517 [Network Site Lease and Access Rights Register](bronze/dp517_network_site_lease_and_access_rights_register.fluid.yaml) (leases only) | DP149 [Lease Contract Register](../finance-procurement/bronze/dp149_lease_contract_register.fluid.yaml) | `site_right_id` maps to `lease_id` |
| DP523 [Network Fixed Asset Register](bronze/dp523_network_fixed_asset_register.fluid.yaml) | DP148 [Fixed Asset Register](../finance-procurement/bronze/dp148_fixed_asset_register.fluid.yaml) | `fixed_asset_id`, same name |
| DP536 [Supplier Invoice Lines](bronze/dp536_supplier_invoice_lines.fluid.yaml) | DP099 [Supplier Invoice Lines](../finance-procurement/bronze/dp099_supplier_invoice_lines.fluid.yaml) | `supplier_invoice_line_id`, same name |
| DP541 [Regulatory Accounting Separation Return](gold/dp541_regulatory_accounting_separation_return.fluid.yaml) | DP039 [Telco Separated Regulatory Accounts](../finance-procurement/gold/dp039_telco_separated_regulatory_accounts.fluid.yaml) | `separated_account_line_id`, same name |

## Load into a Command Center

Import the use cases with the Command Center's catalogue importer (the command is in
[`use-cases/README.md`](use-cases/README.md)) and `fluid publish` the contracts in layer order (SDP, then ADP,
then CDP). Needs the `fluid` CLI (data-product-forge 0.27 or later).

## Validation

```bash
# every contract (the Databricks provider requires a warehouse id in the environment; no workspace is touched)
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh telecom

# the pack gates
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

CI re-runs every gate on every commit. The contracts are generated from one definition per product in
[`workbench/telecom/products/`](../workbench/telecom/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/telecom/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md).

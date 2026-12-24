# Telco Towers (Tower Management) industry pack

**170 pre-built, validated FLUID data products and 100 business use cases for tower companies
(TowerCos)**, defined with the [FLUID](https://open-data-protocol.github.io/fluid/) data-product standard at **schema
v0.7.6** and validated by the Forge Engine (the `fluid` CLI, v0.50.3 in CI). The pack models
**Carrowmast**, a fictional independent tower company in Ireland (any resemblance to a real one is unintended): about 1,600 sites in
four operating regions, three fictional mobile operators and other network users as tenants, grid power with batteries and standby
generators, and Atlantic storms as the main hazard. It covers the whole TowerCo: seven business types (sectors), eleven data
domains and 100 use cases.

## The model

| | |
|---|---|
| Sectors (business types) | Macro towers and rooftops, Build-to-suit and site development, In-building and small cells, Fibre and backhaul, Edge data centres, Energy services, Cross-industry functions |
| Data domains | 11 |
| Data products | 170 (72 SDP, 66 ADP, 32 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 100 in `fluid.dev/optimizer/v2`, with dated, sourced evidence and illustrative values in EUR for the reference TowerCo |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Asset and Infrastructure Management | 3 | 3 | 1 |
| Tenancy and Commercial | 6 | 7 | 6 |
| Real Estate and Permitting | 9 | 5 | 3 |
| Energy and Fuel Logistics | 6 | 10 | 5 |
| Operations and AI Uptime | 8 | 10 | 2 |
| Finance and Expansion | 7 | 11 | 5 |
| Connectivity and Edge Services | 13 | 8 | 6 |
| Health, Safety, Environment and EMF | 4 | 5 | 2 |
| Field Workforce and Supply Chain | 5 | 1 | 1 |
| Reference and Master Data | 7 | 0 | 0 |
| Risk, Governance and Corporate Functions | 4 | 6 | 1 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP **accepts events from a Redpanda Kafka estate**: CDC topics for the
  systems of record and master-data hub (sites, contracts, leases, tenants, landlords, vendors), telemetry topics for
  the IoT estate (meters, alarms, power and environment sensors, locks), and periodic merges from ERP, CPQ and partner
  systems. The acquisition is declared in each contract's `builds` block (`pattern: acquisition`, `source.kind: kafka`).
- **Lakehouse**: every product is a **governed Delta table in Databricks Unity Catalog** (`binding.platform:
  databricks`, `format: delta_table`), in catalogs `towerco_bronze`, `towerco_silver` and `towerco_gold`, workspace region
  `eu-west-1`. ADPs and CDPs build with `dbt-databricks` (scheduled) or Spark Structured Streaming
  (continuous), or conform operational event feeds joined to the masters.
- **Residency**: strict sovereignty on every product: `eu-west-1` and `eu-central-1` only, no cross-border transfer,
  `enforcementMode: strict`.
- **AI governance**: every product carries an `agentPolicy` (open, controlled or restricted tier, chosen from the
  product's classification and any personal or security-sensitive column); training and fine-tuning are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI instructions,
  example questions and synonyms for agents.

## Use cases

The 100 use cases cover commercial and colocation, site development, operations and uptime, energy and sustainability,
finance, HSE and regulation, small cells and DAS, fibre and edge, and corporate functions. Each is a `fluid.dev/optimizer/v2`
file that names the products it needs, the product metrics that show it works and an illustrative value model sized for
Carrowmast. See the generated catalogue in [`use-cases/README.md`](use-cases/README.md), and the evidence, method and gaps in
[`use-case-research/README.md`](use-case-research/README.md).

## Equivalents in the Finance and Procurement horizontal

The [Finance and Procurement](../finance-procurement/README.md) horizontal (Release 1, December 2026) masters the
group's finance records: the chart of accounts, the general ledger, cost and profit centres, the supplier master and
the books of group reporting, treasury, tax, payables, receivables and revenue, procurement, and assets and leases.
**15 products of this pack keep part of those records**, so the horizontal holds an equivalent of each (the
`equivalents` list of [`finance-procurement/bindings.yaml`](../finance-procurement/bindings.yaml), 20 pairs). In
a group that runs both packs the horizontal's product masters the record and replaces or is fed by the product here;
nothing in this pack changes (no contract, column, key, metric or use case). Where a source key's name differs, the
horizontal maps it through its Finance Source Key Crosswalk
([DP183](../finance-procurement/bronze/dp183_finance_source_key_crosswalk.fluid.yaml)); keys it mints for derived
rows are its own. Brackets name the part of a product that the horizontal holds.

| Product in this pack | Finance and Procurement product that masters the record | Keys |
|---|---|---|
| DP004 [Master Lease Agreements](bronze/dp004_master_lease_agreements.fluid.yaml) (lessor role) | DP149 [Lease Contract Register](../finance-procurement/bronze/dp149_lease_contract_register.fluid.yaml) | `mla_id` here, `lease_id` there |
| DP018 [Site Profitability](gold/dp018_site_profitability.fluid.yaml) | DP050 [Line Profitability Monthly](../finance-procurement/gold/dp050_line_profitability_monthly.fluid.yaml) | `profitability_record_id` here, `line_profitability_id` there |
| DP022 [Vendor and Contractor Master](bronze/dp022_vendor_contractor_master.fluid.yaml) | DP136 [Supplier Master](../finance-procurement/bronze/dp136_supplier_master.fluid.yaml) | `vendor_id` maps to `supplier_id` |
| DP022 [Vendor and Contractor Master](bronze/dp022_vendor_contractor_master.fluid.yaml) (`payee_account_token`, `payee_account_changed_at`) | DP137 [Supplier Bank Account](../finance-procurement/bronze/dp137_supplier_bank_account.fluid.yaml) | `payee_account_token` maps to `iban_hash`, on rows keyed `supplier_bank_account_id` |
| DP056 [Ground Lease Position](silver/dp056_ground_lease_position.fluid.yaml) | DP149 [Lease Contract Register](../finance-procurement/bronze/dp149_lease_contract_register.fluid.yaml) | `ground_lease_id` maps to `lease_id` |
| DP094 [General Ledger Journal Lines](bronze/dp094_gl_journal_lines.fluid.yaml) (`journal_entry_id`, `journal_source`) | DP006 [Journal Entry Header](../finance-procurement/bronze/dp006_journal_entry_header.fluid.yaml) | `journal_entry_id`, in both |
| DP094 [General Ledger Journal Lines](bronze/dp094_gl_journal_lines.fluid.yaml) | DP007 [General Ledger Journal Line](../finance-procurement/bronze/dp007_general_ledger_journal_line.fluid.yaml) | `journal_line_id`, same name |
| DP095 [Receivables Sub-ledger Documents](bronze/dp095_receivables_documents.fluid.yaml) | DP109 [Receivable Open Item Ledger](../finance-procurement/silver/dp109_receivable_open_item_ledger.fluid.yaml) | `ar_document_id` maps to `ar_item_id` |
| DP096 [Supplier Invoices and Payments](bronze/dp096_supplier_invoices.fluid.yaml) (invoice headers) | DP098 [Supplier Invoices](../finance-procurement/bronze/dp098_supplier_invoices.fluid.yaml) | `supplier_invoice_id`, in both |
| DP096 [Supplier Invoices and Payments](bronze/dp096_supplier_invoices.fluid.yaml) | DP099 [Supplier Invoice Lines](../finance-procurement/bronze/dp099_supplier_invoice_lines.fluid.yaml) | `supplier_invoice_line_id`, same name |
| DP098 [Debt Facility Register](bronze/dp098_debt_facility_register.fluid.yaml) | DP059 [Debt Facility and Guarantee Register](../finance-procurement/bronze/dp059_debt_facility_and_guarantee_register.fluid.yaml) | `facility_id`, same name and form |
| DP102 [Tenant Lease Revenue Schedule](silver/dp102_tenant_lease_revenue_schedule.fluid.yaml) (lessor income) | DP153 [IFRS 16 Lease Ledger](../finance-procurement/silver/dp153_ifrs_16_lease_ledger.fluid.yaml) | `revenue_schedule_line_id` here, `lease_accounting_line_id` there |
| DP103 [Ground Lease IFRS 16 Ledger](silver/dp103_ground_lease_ifrs16_ledger.fluid.yaml) | DP153 [IFRS 16 Lease Ledger](../finance-procurement/silver/dp153_ifrs_16_lease_ledger.fluid.yaml) | `lease_accounting_line_id`, same name |
| DP107 [Group Cash Transfer Register](silver/dp107_group_cash_transfer_register.fluid.yaml) (agreement terms) | DP020 [Intercompany Agreement Register](../finance-procurement/bronze/dp020_intercompany_agreement_register.fluid.yaml) | `transfer_request_id` here, `intercompany_agreement_id` there |
| DP108 [Net Debt and Liquidity Position](silver/dp108_net_debt_liquidity.fluid.yaml) | DP071 [Net Debt and Liquidity Headroom](../finance-procurement/gold/dp071_net_debt_and_liquidity_headroom.fluid.yaml) | `liquidity_position_id`, same name and form |
| DP110 [Management Performance Measures](gold/dp110_management_performance_measures.fluid.yaml) | DP035 [Management Performance Measure Reconciliation](../finance-procurement/gold/dp035_management_performance_measure_reconciliation.fluid.yaml) | `mpm_reconciliation_id`, same name |
| DP152 [Purchase Orders and Receipts](bronze/dp152_purchase_orders.fluid.yaml) | DP126 [Purchase Order Lines](../finance-procurement/bronze/dp126_purchase_order_lines.fluid.yaml) | `po_line_id` maps to `purchase_order_line_id` |
| DP152 [Purchase Orders and Receipts](bronze/dp152_purchase_orders.fluid.yaml) (receipt fields) | DP131 [Goods and Service Receipt Lines](../finance-procurement/bronze/dp131_goods_and_service_receipt_lines.fluid.yaml) | `po_line_id` here, `goods_receipt_line_id` there |
| DP167 [Chart of Accounts and Management Mapping](bronze/dp167_chart_of_accounts_mapping.fluid.yaml) (account columns) | DP002 [Group Chart of Accounts](../finance-procurement/bronze/dp002_group_chart_of_accounts.fluid.yaml) | `gl_account_id`, same name |
| DP167 [Chart of Accounts and Management Mapping](bronze/dp167_chart_of_accounts_mapping.fluid.yaml) (`management_line_code`, `ifrs18_category`) | DP008 [Chart of Accounts Mapping](../finance-procurement/bronze/dp008_chart_of_accounts_mapping.fluid.yaml) | `account_mapping_id` there, carrying `gl_account_id` |

## Validation

```bash
# every contract, as CI runs it (strict; the script sets the stand-ins validation needs, such as the warehouse id)
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh tower-management

# one contract: source the same stand-ins and name the pack's products for its foreign-key checks
source .github/scripts/validation_env.sh
export FLUID_QUALITY_REFERENCE_ALLOWLIST="$(fluid_pack_product_ids tower-management)"
fluid validate --strict tower-management/bronze/dp001_site_master.fluid.yaml

# the pack gates
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

CI re-runs every gate on every commit. The contracts are generated from one definition per product in
[`workbench/tower-management/products/`](../workbench/tower-management/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/tower-management/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md).

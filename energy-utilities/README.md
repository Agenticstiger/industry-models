# Energy and Utilities industry pack

**332 pre-built, validated FLUID data products and 120 business use cases for integrated energy and
utility groups**, defined with the [FLUID](https://open-data-protocol.github.io/fluid/) data-product standard at
**schema v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). The pack models a fictional
European multi-utility under EU law: generation (thermal, nuclear and renewable), an independent transmission operator,
electricity and gas distribution with smart metering, gas storage and LNG, water and wastewater, district heating,
public EV charging, a trading desk and energy retail, with the regulated and competitive businesses kept apart as
unbundling requires. Version 1 (November 2026) is the first model of the whole industry: ten business types (sectors)
plus the corporate functions, fifteen data domains and the top 100 use cases of the industry.

## The model

| | |
|---|---|
| Sectors (business types) | Thermal and nuclear generation, Renewable generation, Electricity transmission and system operation, Electricity distribution and metering, Gas networks, storage and hydrogen, Water and wastewater, District heating and cooling, Energy retail and customer services, Energy trading and wholesale markets, E-mobility and distributed energy services, Cross-industry functions |
| Data domains | 15 |
| Data products | 332 (184 SDP, 82 ADP, 66 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 120 in `fluid.dev/optimizer/v2`, the top 100 ranked from fourteen research lanes, values in EUR for the reference group |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Customer and Retail Energy | 16 | 2 | 8 |
| Metering and Meter Data | 13 | 8 | 3 |
| Electricity Grid and System Operations | 16 | 13 | 4 |
| Network Planning and Connections | 3 | 4 | 4 |
| Asset Management | 8 | 10 | 2 |
| Generation and Plant Operations | 17 | 7 | 4 |
| Energy Trading and Risk | 17 | 10 | 8 |
| Gas and Hydrogen Networks | 14 | 2 | 3 |
| Water and Wastewater | 16 | 2 | 4 |
| Heat, E-Mobility and Distributed Energy | 19 | 4 | 6 |
| Work Management and Supply Chain | 10 | 2 | 1 |
| Health, Safety and Security | 4 | 4 | 3 |
| Sustainability and Environment | 7 | 7 | 10 |
| Finance, Regulation and Governance | 11 | 7 | 6 |
| Reference and Master Data | 13 | 0 | 0 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP **accepts events from a Redpanda Kafka estate**: CDC topics for the
  systems of record and master-data hubs (customers, contracts, metering points, assets, sites, units, counterparties),
  telemetry topics for meters, SCADA and charge points, and periodic merges from ERP, trading, billing and permit
  systems. The acquisition is declared in each contract's `builds` block (`pattern: acquisition`, `source.kind: kafka`).
- **Lakehouse**: every product is a **governed Delta table in Databricks Unity Catalog** (`binding.platform:
  databricks`, `format: delta_table`), in catalogs `util_bronze`, `util_silver` and `util_gold`, workspace region
  `eu-central-1`. ADPs and CDPs build with `dbt-databricks` (scheduled) or Spark Structured Streaming
  (continuous), or conform operational event feeds joined to the masters.
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Unbundling**: network products (transmission, distribution, metering, gas networks) never list retail or trading
  readers, retail products carry metering points as plain attributes, and transmission products see third-party units
  without a key into the group's own generation register.
- **AI governance**: every product carries an `agentPolicy` (open, controlled or restricted tier, chosen from the
  product's classification and any personal or security-sensitive column); training and fine-tuning are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI instructions,
  example questions and synonyms for agents.

## Use cases

The top 100 use cases come from fourteen research lanes across the ten business types and the corporate functions,
checked against their sources, merged, ranked by evidence with coverage rules per business type and functional area,
and written as `fluid.dev/optimizer/v2` files that name the products they need, the product metrics that show they
work and a value model sized for the reference group. See the generated catalogue in
[`use-cases/README.md`](use-cases/README.md) and the method, matrix and gaps in
[`use-case-research/README.md`](use-case-research/README.md).

## Equivalents in the Finance and Procurement horizontal

The [Finance and Procurement](../finance-procurement/README.md) horizontal (Release 1, December 2026) masters the
group's finance records: the chart of accounts, the general ledger, cost and profit centres, the supplier master and
the books of group reporting, treasury, tax, payables, receivables and revenue, procurement, and assets and leases.
**13 products of this pack keep part of those records**, so the horizontal holds an equivalent of each (the
`equivalents` list of [`finance-procurement/bindings.yaml`](../finance-procurement/bindings.yaml), 18 pairs). In
a group that runs both packs the horizontal's product masters the record and replaces or is fed by the product here;
nothing in this pack changes (no contract, column, key, metric or use case). Where a source key's name differs, the
horizontal maps it through its Finance Source Key Crosswalk
([DP183](../finance-procurement/bronze/dp183_finance_source_key_crosswalk.fluid.yaml)); keys it mints for derived
rows are its own. Brackets name the part of a product that the horizontal holds.

| Product in this pack | Finance and Procurement product that masters the record | Keys |
|---|---|---|
| DP003 [Exchange Rate and Price Index Series](bronze/dp003_exchange_rate_and_price_index_series.fluid.yaml) (rate observations) | DP054 [Group Exchange Rate Register](../finance-procurement/bronze/dp054_group_exchange_rate_register.fluid.yaml) | `rate_observation_id` here, `exchange_rate_id` there |
| DP004 [Legal Entity Register](bronze/dp004_legal_entity_register.fluid.yaml) (`ownership_pct` and `consolidation_method`) | DP019 [Consolidation Perimeter and Ownership](../finance-procurement/bronze/dp019_consolidation_perimeter_and_ownership.fluid.yaml) | `legal_entity_id` stays this pack's key; the perimeter rows (`perimeter_entry_id`) carry it |
| DP263 [Vendor Register](bronze/dp263_vendor_register.fluid.yaml) | DP136 [Supplier Master](../finance-procurement/bronze/dp136_supplier_master.fluid.yaml) | `vendor_id` maps to `supplier_id` |
| DP269 [Procurement Contract Register](bronze/dp269_procurement_contract_register.fluid.yaml) (procedure, CPV, value and FSR fields keep their names) | DP124 [Sourcing Event Register](../finance-procurement/bronze/dp124_sourcing_event_register.fluid.yaml) | `procurement_contract_id` here, `sourcing_event_id` there |
| DP269 [Procurement Contract Register](bronze/dp269_procurement_contract_register.fluid.yaml) | DP125 [Supplier Contract Register](../finance-procurement/bronze/dp125_supplier_contract_register.fluid.yaml) | `procurement_contract_id`, same name; the contract numbers map through DP183 |
| DP270 [Purchase Order Lines](bronze/dp270_purchase_order_lines.fluid.yaml) | DP126 [Purchase Order Lines](../finance-procurement/bronze/dp126_purchase_order_lines.fluid.yaml) | `po_line_id` maps to `purchase_order_line_id` |
| DP308 [Chart of Accounts](bronze/dp308_chart_of_accounts.fluid.yaml) | DP002 [Group Chart of Accounts](../finance-procurement/bronze/dp002_group_chart_of_accounts.fluid.yaml) | `gl_account_id`, same name |
| DP308 [Chart of Accounts](bronze/dp308_chart_of_accounts.fluid.yaml) (`ifrs_line_item`, `consolidation_account_number`) | DP008 [Chart of Accounts Mapping](../finance-procurement/bronze/dp008_chart_of_accounts_mapping.fluid.yaml) | `account_mapping_id` there, carrying `gl_account_id` |
| DP309 [Cost Centre and Organisation Hierarchy](bronze/dp309_cost_centre_and_organisation_hierarchy.fluid.yaml) | DP004 [Cost Centre Hierarchy](../finance-procurement/bronze/dp004_cost_centre_hierarchy.fluid.yaml) | `cost_centre_id`, same name |
| DP309 [Cost Centre and Organisation Hierarchy](bronze/dp309_cost_centre_and_organisation_hierarchy.fluid.yaml) (`operating_segment`) | DP005 [Profit Centre and Segment Hierarchy](../finance-procurement/bronze/dp005_profit_centre_and_segment_hierarchy.fluid.yaml) | segment codes map to `profit_centre_id` |
| DP312 [Fixed Asset Register](bronze/dp312_fixed_asset_register.fluid.yaml) | DP148 [Fixed Asset Register](../finance-procurement/bronze/dp148_fixed_asset_register.fluid.yaml) | `fixed_asset_id`, same name |
| DP312 [Fixed Asset Register](bronze/dp312_fixed_asset_register.fluid.yaml) (period values) | DP151 [Fixed Asset Period Ledger](../finance-procurement/silver/dp151_fixed_asset_period_ledger.fluid.yaml) | `asset_period_line_id` there, built from `fixed_asset_id` |
| DP313 [General Ledger Journal Lines](bronze/dp313_general_ledger_journal_lines.fluid.yaml) | DP007 [General Ledger Journal Line](../finance-procurement/bronze/dp007_general_ledger_journal_line.fluid.yaml) | `journal_line_id`, same name |
| DP317 [Treasury Position](bronze/dp317_treasury_position.fluid.yaml) | DP063 [Daily Cash and Treasury Position](../finance-procurement/silver/dp063_daily_cash_and_treasury_position.fluid.yaml) | `treasury_position_id`, same name |
| DP323 [Regulatory Cost Allocation Ledger](silver/dp323_regulatory_cost_allocation_ledger.fluid.yaml) (rule columns) | DP043 [Cost Allocation Rule Register](../finance-procurement/bronze/dp043_cost_allocation_rule_register.fluid.yaml) | `allocation_line_id` here, `allocation_rule_id` there |
| DP323 [Regulatory Cost Allocation Ledger](silver/dp323_regulatory_cost_allocation_ledger.fluid.yaml) | DP045 [Cost Allocation Ledger](../finance-procurement/silver/dp045_cost_allocation_ledger.fluid.yaml) | `allocation_line_id`, same name |
| DP325 [Work Order Cost Lines](silver/dp325_work_order_cost_lines.fluid.yaml) | DP152 [Capital Cost and Capitalisation Ledger](../finance-procurement/silver/dp152_capital_cost_and_capitalisation_ledger.fluid.yaml) | `wo_cost_line_id` maps to `capital_cost_line_id` |
| DP330 [Retail Receivables Expected Credit Loss](gold/dp330_retail_receivables_expected_credit_loss.fluid.yaml) | DP121 [Trade Receivables Expected Credit Loss](../finance-procurement/gold/dp121_trade_receivables_expected_credit_loss.fluid.yaml) | `ecl_row_id` here, `ecl_provision_id` there |

## Validation

```bash
# every contract (the Databricks provider requires a warehouse id in the environment; no workspace is touched)
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh energy-utilities

# the pack gates
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

CI re-runs every gate on every commit. The contracts are generated from one definition per product in
[`workbench/energy-utilities/products/`](../workbench/energy-utilities/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/energy-utilities/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md).

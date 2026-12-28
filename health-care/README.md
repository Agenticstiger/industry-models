# Health Care industry pack

**400 pre-built, validated FLUID data products and 131 business use cases for public health systems
and the statutory insurers that fund them**, defined with the [FLUID](https://open-data-protocol.github.io/fluid/)
data-product standard at **schema v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). The pack
models a fictional European regional health system under EU law: hospitals, emergency and ambulance care, primary,
community and mental health care, long-term and home care, laboratory and imaging diagnostics, pharmacy, public health
and research, and the statutory insurer that pays for them, with the two controllers kept apart. The pack is
built in two releases (both December 2026): Release 1 holds the 289 products the top use cases need most, and Release 2
adds 111 further products and completes the planned set; 4 more are held in the Backlog.

## Not for clinical decisions

**This pack is a reference model for data. Do not use it to diagnose, treat, triage or monitor a patient, or to delay or
refuse care.**

- It describes data products and use cases. It holds no patient data, no trained model and no clinical advice.
- No clinician has reviewed it yet. Scores, thresholds, time targets and example values are illustrations for a fictional
  health system, not clinical standards.
- Clinicians decide, under their own protocols and national rules.
- Software that you build from this pack can be a medical device under Regulation (EU) 2017/745 or (EU) 2017/746, and its
  AI can be high-risk under Regulation (EU) 2024/1689, for example in emergency triage. Check both before you build.

## Synthetic example codes

The pack names real classification systems, but its example values for three of them are not real codes: ATC examples start with `Z`, which is not an ATC anatomical group (for example
`Z01CR02`); DRG examples read `SYN62A`; SNOMED CT examples use the `999NNN10x` form, whose check digit fails the
Verhoeff test, so none is a real concept id. A reference to a whole ATC group such as `J01` names the real group. Load
the real codes from the licensed source when you adopt a product.

## The model

| | |
|---|---|
| Sectors (business types) | Acute hospital care, Emergency and urgent care, Primary and community care, Specialist outpatient and day care, Mental health services, Long-term, home and social care, Laboratory, imaging and pathology, Pharmacy and medicines, Health insurance and payers, Public and population health, Clinical research and secondary use, Cross-industry functions |
| Data domains | 15 |
| Data products | 400 (172 SDP, 135 ADP, 93 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 131 in `fluid.dev/optimizer/v2`, ranked from fifteen research lanes, values in EUR for the reference health system |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Patient Identity and Consent | 10 | 4 | 3 |
| Patient Access and Flow | 18 | 11 | 13 |
| Emergency, Urgent and Ambulance Care | 14 | 6 | 6 |
| Clinical Records and Care | 21 | 17 | 10 |
| Medicines and Pharmacy | 15 | 7 | 5 |
| Laboratory, Imaging and Pathology | 15 | 6 | 6 |
| Community and Long-Term Care | 4 | 6 | 3 |
| Quality, Safety and Outcomes | 7 | 11 | 7 |
| Population and Public Health | 8 | 11 | 9 |
| Research and Secondary Use | 9 | 15 | 6 |
| Clinical Coding, Costing and Revenue | 8 | 14 | 9 |
| Coverage, Claims and Reimbursement | 12 | 13 | 9 |
| Workforce, Equipment and Supply | 14 | 5 | 3 |
| Finance, Governance and Resilience | 9 | 9 | 4 |
| Reference Data and Terminology | 8 | 0 | 0 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP **accepts events from a Redpanda Kafka estate**: CDC topics for the
  systems of record (patient administration, electronic health record, laboratory, radiology, pharmacy, rostering,
  finance and the insurer's member and claims systems), event topics for devices and monitoring, and periodic merges
  from registries and national services. The acquisition is declared in each contract's `builds` block
  (`pattern: acquisition`, `source.kind: kafka`).
- **Lakehouse**: every product is a **governed Delta table in Databricks Unity Catalog** (`binding.platform:
  databricks`, `format: delta_table`), in catalogs `hc_bronze`, `hc_silver` and `hc_gold`, workspace region
  `eu-central-1`. ADPs and CDPs build with `dbt-databricks` (scheduled) or Spark Structured Streaming
  (continuous).
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Two controllers**: the health system's `patient_id` and the insurer's `member_id` are never the same value; they
  meet only in the Member Patient Identity Crosswalk (DP019). Identifier tokens are issued under a separate key per
  legal entity, and registers that hold both controllers' rows carry a row policy by legal entity.
- **Health data**: personal data (`pii`) and health data (`phi`) are hashed, tokenised or column-restricted to named
  readers; security and insurance-number columns (`restricted`) likewise. Patient restrictions and sensitive care
  (mental health, sexual and reproductive health, substance use, genetics) are governed by the Sensitive Record Segment
  Register (DP022) and the consent register (DP011) without a flag that shows a restriction exists (EHDS Art 8).
- **AI governance**: every product carries an `agentPolicy` (open, controlled or restricted tier); the AI agent gateway
  is denied every personal, health and restricted column; training and fine-tuning are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI instructions,
  example questions and synonyms for agents; aggregates suppress counts below 10.

## Use cases

The top 100 use cases come from fifteen research lanes across the eleven business types and the corporate functions,
checked against their sources, merged, ranked by evidence with coverage rules per business type and functional area,
and written as `fluid.dev/optimizer/v2` files that name the products they need, the product metrics that show they
work and a value model sized for the reference health system. See the generated catalogue in
[`use-cases/README.md`](use-cases/README.md) and the method, matrix and gaps in
[`use-case-research/README.md`](use-case-research/README.md).

## Equivalents in the Finance and Procurement horizontal

The [Finance and Procurement](../finance-procurement/README.md) horizontal (December 2026) masters a group's finance
records: the chart of accounts, the general ledger, cost centres, budgets, cost allocation, receivables, funder income
and the supplier master. **10 products of this pack keep part of those records**, so the horizontal holds an
equivalent of each (the `equivalents` list of [`finance-procurement/bindings.yaml`](../finance-procurement/bindings.yaml),
18 pairs).

**This pack stands on its own and keeps all of them.** Its costing and income products feed the
[National Cost Collection Return](gold/dp320_national_cost_collection_return.fluid.yaml) (DP320), the
[Public Service Compensation Check](gold/dp404_public_service_compensation_check.fluid.yaml) (DP404) and the
[patient-level costing and service-line margin](use-cases/revenue/patient-level-costing-service-line-margin.usecase.yaml)
use case, so a health system can run this pack alone. In a group that runs both packs, the horizontal's product
masters the finance record and the product here is mapped to it. Where a key's name or format differs, the
mapping goes through the horizontal's Finance Source Key Crosswalk
([DP183](../finance-procurement/bronze/dp183_finance_source_key_crosswalk.fluid.yaml)); keys the horizontal mints for
derived rows are its own. Brackets name the part of a product that the horizontal holds.

| Product in this pack | Equivalent in Finance and Procurement | Keys |
|---|---|---|
| DP300 [Payer Remittance Advice Feed](bronze/dp300_payer_remittance_advice_feed.fluid.yaml) | DP110 [Customer Payment and Remittance Register](../finance-procurement/bronze/dp110_customer_payment_and_remittance_register.fluid.yaml) | `remittance_line_id` here, `customer_payment_id` there |
| DP306 [Costing Ledger Reconciliation](silver/dp306_costing_ledger_reconciliation.fluid.yaml) | DP045 [Cost Allocation Ledger](../finance-procurement/silver/dp045_cost_allocation_ledger.fluid.yaml) | `costing_reconciliation_id` here (one row per year, cost centre and account), `allocation_line_id` there (one per amount allocated) |
| DP308 [Income Accrual and Receivables Position](silver/dp308_income_accrual_and_receivables_position.fluid.yaml) (open receivables) | DP109 [Receivable Open Item Ledger](../finance-procurement/silver/dp109_receivable_open_item_ledger.fluid.yaml) | `income_position_id` here, `ar_item_id` there |
| DP308 [Income Accrual and Receivables Position](silver/dp308_income_accrual_and_receivables_position.fluid.yaml) (month-end income of funder contracts) | DP117 [Funder Income Reconciliation](../finance-procurement/silver/dp117_funder_income_reconciliation.fluid.yaml) | `income_position_id` here (one row per income item), `funder_income_position_id` there (one per funder contract) |
| DP312 [Patient-Level Cost Record](silver/dp312_patient_level_cost_record.fluid.yaml) | DP049 [Patient-Level Cost Record](../finance-procurement/silver/dp049_patient_level_cost_record.fluid.yaml) | `patient_cost_line_id`, same name, own format |
| DP323 [Service-Line Profitability View](gold/dp323_service_line_profitability_view.fluid.yaml) | DP051 [Service-Line Cost per Weighted Case](../finance-procurement/gold/dp051_service_line_cost_per_weighted_case.fluid.yaml) | `service_line_result_id`, same name, own format; yearly here, monthly there |
| DP362 [Supplier Register](bronze/dp362_supplier_register.fluid.yaml) (`staffing_framework_flag`) | DP125 [Supplier Contract Register](../finance-procurement/bronze/dp125_supplier_contract_register.fluid.yaml) | `vendor_id` here, `procurement_contract_id` there; the flag becomes a framework agreement |
| DP362 [Supplier Register](bronze/dp362_supplier_register.fluid.yaml) | DP136 [Supplier Master](../finance-procurement/bronze/dp136_supplier_master.fluid.yaml) | `vendor_id` maps to `supplier_id` |
| DP384 [Cost Centre Register](bronze/dp384_cost_centre_register.fluid.yaml) | DP004 [Cost Centre Hierarchy](../finance-procurement/bronze/dp004_cost_centre_hierarchy.fluid.yaml) | `cost_centre_id`, same name, own format |
| DP384 [Cost Centre Register](bronze/dp384_cost_centre_register.fluid.yaml) (`icha_hc_function`) | DP008 [Chart of Accounts Mapping](../finance-procurement/bronze/dp008_chart_of_accounts_mapping.fluid.yaml) | `account_mapping_id` there, carrying `cost_centre_id` |
| DP385 [General Ledger Account Register](bronze/dp385_general_ledger_account_register.fluid.yaml) | DP002 [Group Chart of Accounts](../finance-procurement/bronze/dp002_group_chart_of_accounts.fluid.yaml) | `gl_account_id`, same name |
| DP385 [General Ledger Account Register](bronze/dp385_general_ledger_account_register.fluid.yaml) (`national_chart_code`, `icha_fp_factor`) | DP008 [Chart of Accounts Mapping](../finance-procurement/bronze/dp008_chart_of_accounts_mapping.fluid.yaml) | `account_mapping_id` there, carrying `gl_account_id` |
| DP389 [General Ledger Journal Line](bronze/dp389_general_ledger_journal_line.fluid.yaml) (`journal_document_number`, `source_module`, `entered_at`) | DP006 [Journal Entry Header](../finance-procurement/bronze/dp006_journal_entry_header.fluid.yaml) | `journal_entry_id` there, one per document |
| DP389 [General Ledger Journal Line](bronze/dp389_general_ledger_journal_line.fluid.yaml) | DP007 [General Ledger Journal Line](../finance-procurement/bronze/dp007_general_ledger_journal_line.fluid.yaml) | `journal_line_id`, same name, own format; `vendor_id` maps to `supplier_id`, `asset_id` to `fixed_asset_id` |
| DP389 [General Ledger Journal Line](bronze/dp389_general_ledger_journal_line.fluid.yaml) (`invoice_received_date`, `payment_date`) | DP105 [Supplier Payment Timeliness Ledger](../finance-procurement/silver/dp105_supplier_payment_timeliness_ledger.fluid.yaml) | `payment_timeliness_id` there, one per supplier invoice and calculation date |
| DP394 [Cost Centre Budget and Actuals](silver/dp394_cost_centre_budget_and_actuals.fluid.yaml) (planned amounts) | DP044 [Budget and Forecast Line](../finance-procurement/bronze/dp044_budget_and_forecast_line.fluid.yaml) | `budget_position_id` here, `plan_line_id` there |
| DP394 [Cost Centre Budget and Actuals](silver/dp394_cost_centre_budget_and_actuals.fluid.yaml) | DP046 [Plan, Forecast and Actual Variance](../finance-procurement/silver/dp046_plan_forecast_and_actual_variance.fluid.yaml) | `budget_position_id` here, `variance_line_id` there |
| DP394 [Cost Centre Budget and Actuals](silver/dp394_cost_centre_budget_and_actuals.fluid.yaml) (budget versions) | DP047 [Public Budget Commitment Ledger](../finance-procurement/silver/dp047_public_budget_commitment_ledger.fluid.yaml) | `budget_position_id` here, `budget_commitment_id` there |

## Validation

```bash
# every contract (the Databricks provider requires a warehouse id in the environment; no workspace is touched)
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh health-care

# the pack gates
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

CI re-runs every gate on every commit. The contracts are generated from one definition per product in
[`workbench/health-care/products/`](../workbench/health-care/products/): edit those and re-run
`python workbench/health-care/generate.py`, never the YAML by hand.

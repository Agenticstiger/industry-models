# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`fp_gold`).

32 data products. Back to the [pack](../README.md).

## General Ledger and Close (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP018 | [Close Readiness Snapshot](dp018_close_readiness_snapshot.fluid.yaml) | One row per legal entity, ledger_id, accounting period and close working day (the entity's country calendar), from the period's first due close task until a controller locks it: counts and statuses of close tasks, reconciliations, journals and their risk flags, subledger links, estimates, depreciation and lease runs, closing rates, intercompany pairs, data controls and master changes; no amounts. | hourly | internal | open |

## Consolidation and External Reporting (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP034 | [Financial Statement Line](dp034_financial_statement_line.fluid.yaml) | One row per reporting entity, statements scope (group consolidated, separate or an entity's individual statutory accounts), presentation basis, reporting period end, statement version, statement or note and line item: the value presented and the iXBRL tag it carries. | hourly | confidential | controlled |
| DP035 | [Management Performance Measure Reconciliation](dp035_management_performance_measure_reconciliation.fluid.yaml) | One row per management-defined performance measure, reporting entity and statements scope, period end, definition version, statement version and bridge line: the IFRS subtotal the measure is reconciled to, each reconciling item with its income tax and non-controlling interest effects, and the measure. | hourly | confidential | controlled |
| DP036 | [Operating Segment Disclosure Line](dp036_operating_segment_disclosure_line.fluid.yaml) | One row per reporting entity, statements scope, period end, statement version, disclosed segment item and bridge line: a reportable operating segment's amount, an inter-segment elimination, an unallocated or measurement-difference item, or the consolidated total the segments reconcile to. | hourly | confidential | controlled |
| DP037 | [ESEF Filing Package](dp037_esef_filing_package.fluid.yaml) | One row per version of an issuer's ESEF annual financial report package for one financial year, at its latest state: taxonomy edition, package hash, tag and extension counts, the counts by severity of its validation run's findings, status and approval. | hourly | restricted | restricted |
| DP038 | [Unbundled Activity Accounts](dp038_unbundled_activity_accounts.fluid.yaml) | One row per legal entity, unbundled activity (split by regulated licence or concession where the activity holds one), financial year, account line (a group chart account) and version of the separate balance sheet and profit and loss account; open-year versions hold the year to date. | daily | confidential | controlled |
| DP039 | [Telco Separated Regulatory Accounts](dp039_telco_separated_regulatory_accounts.fluid.yaml) | One row per legal entity, regulated market (the SMP obligation of one market, or the rest of the business), separation category, cost standard, financial year and version of the separated accounts; open-year versions hold the year to date. | daily | confidential | controlled |
| DP041 | [SGEI Compensation Statement](dp041_sgei_compensation_statement.fluid.yaml) | One row per entrusted legal entity, entrustment act (a PUBLIC_SERVICE_ENTRUSTMENT row of the Regulated Activity Anchor), financial year and statement version: the public service's costs and revenues, the compensation received, the reasonable profit and any overcompensation. | daily | confidential | controlled |

## Planning, Budgeting and Performance (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP050 | [Line Profitability Monthly](dp050_line_profitability_monthly.fluid.yaml) | One row per legal entity, profitability object (the entity itself; a profit centre such as a tower site, offering family or customer segment; a business line such as a product, network, licence, bank product or hospital service line; or an IFRS 8 operating segment), industry, income or cost category and month, after management allocations (long format: profitability_object_type_code names the view). | daily | confidential | controlled |
| DP051 | [Service-Line Cost per Weighted Case](dp051_service_line_cost_per_weighted_case.fluid.yaml) | One row per hospital, service line, grouper version, DRG and costing month for inpatient episodes (DRG cells under 5 episodes folded into one residual row per hospital, service line, grouper version and month): cases, case-mix points, cost, funder income and margin per weighted case. | monthly | confidential | controlled |
| DP052 | [Working Capital Position Monthly](dp052_working_capital_position_monthly.fluid.yaml) | One row per legal entity, industry (the entity's DP184 industry_code) and month, stated at the month end: receivables, payables, inventory and contract balances, with the daily flows behind days outstanding, the cash conversion cycle and the share of supplier payments made late. | daily | confidential | controlled |

## Treasury, Cash and Payments (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP071 | [Net Debt and Liquidity Headroom](dp071_net_debt_and_liquidity_headroom.fluid.yaml) | One row per legal entity, currency and position date (business day): cash by class, third-party debt drawn and due within a year, committed undrawn facilities, IFRS 16 lease liabilities, supplier finance and intercompany loans, with net debt and liquidity headroom, all in EUR. | daily | confidential | controlled |
| DP072 | [Covenant Test Result](dp072_covenant_test_result.fluid.yaml) | One row per facility, covenant, test date and basis: the ACTUAL test of a past test date from the books, or a PROJECTED test of a future test date on one approved plan version (base, downside or stress), with its figures, threshold, headroom and breach. | daily | confidential | controlled |

## Tax and E-invoicing (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP092 | [Input VAT Recovery Ratio](dp092_input_vat_recovery_ratio.fluid.yaml) | One row per partially exempt VAT registration (a VAT group is one registration), VAT sector where separate proportions apply, year and calculation stage (PROVISIONAL or FINAL), at its latest calculation: taxed, total and excluded turnover, the method, the proportion, the mixed-use input VAT and the annual adjustment. | daily | restricted | restricted |
| DP093 | [VAT Return Line](dp093_vat_return_line.fluid.yaml) | One row per VAT return, box and version: one box of one version (the original or an amendment) of a periodic, annual or special scheme return of one group registration and tax period, from preparation to filing, merged to its latest state. | daily | restricted | restricted |
| DP094 | [VAT Return Ledger Reconciliation](dp094_vat_return_ledger_reconciliation.fluid.yaml) | One row per VAT return line, VAT control account and reconciliation run: one VAT-due or deductible box of one return version paired with one control account its tax codes post to, compared in one run. | daily | restricted | restricted |
| DP095 | [Pillar Two Jurisdictional ETR Computation](dp095_pillar_two_jurisdictional_etr_computation.fluid.yaml) | One row per jurisdiction, fiscal year and computation version: one GloBE computation of one MNE group (its ultimate parent), jurisdiction and computation unit (the ordinary constituent entities, or a minority-owned, investment entity or joint venture population computed apart), stage and as-of date, at its latest run. | daily | restricted | restricted |
| DP096 | [GloBE Information Return Filing](dp096_globe_information_return_filing.fluid.yaml) | One row per GloBE Information Return or notification one constituent entity submits for one MNE group (its ultimate parent) and fiscal year to the tax administration of one country, at its latest state; a refiling after a rejection updates the row. | daily | restricted | restricted |
| DP097 | [Country-by-Country Report Line](dp097_country_by_country_report_line.fluid.yaml) | One row per MNE group (its ultimate parent), fiscal year, report type (the OECD country-by-country report, or the public EU report under Directive (EU) 2021/2101) and tax jurisdiction, or the one line of other jurisdictions the public report aggregates; built only once the year's results are published. | daily | restricted | restricted |
| DP209 | [Shipping Tax Regime Computation](dp209_shipping_tax_regime_computation.fluid.yaml) | One row per jurisdiction, fiscal year and computation stage (estimate at the latest quarter end, provision, final), at the stage's latest run: the tonnage tax due by its tonnage tax entities, the Community-flag tonnage share against its benchmark, the non-shipping profit ring-fenced, the international shipping and qualified ancillary income of its constituent entities, the 50% cap test, the amount excluded from GloBE income and the sign-off. | daily | restricted | restricted |

## Accounts Payable and Expenses (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP107 | [Payment Integrity Alert](dp107_payment_integrity_alert.fluid.yaml) | One row per integrity alert raised before payment on a supplier invoice, a payment proposal line or a payment file release, merged to its latest payment outcome and human decision; a re-raise after a decision is a new alert. | streaming | restricted | none |
| DP108 | [Payment Practices Return](dp108_payment_practices_return.fluid.yaml) | One row per DP030 filing instance of a payment-practice obligation (legal entity, national regime and reporting period: a financial year, or a half-year where the regime reports by half), payment population (invoices paid in the period, or unpaid at its end) and days-late bucket; every bucket has a row, zero counts included. | daily | confidential | controlled |

## Revenue, Receivables and Credit (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP120 | [Allowed Revenue Recovery Reconciliation](dp120_allowed_revenue_recovery_reconciliation.fluid.yaml) | One row per energy network licence, regulatory year and version (DETERMINED, OUTTURN or FORECAST): the licence's allowed revenue, the tariff revenue the regulatory model counts as collected and the over- or under-recovery, the revenue the ledger attributes to the licence, and, on OUTTURN rows, the tie-out to the ledger with its sign-off and the error of the year-end forecast. | daily | restricted | restricted |
| DP121 | [Trade Receivables Expected Credit Loss](dp121_trade_receivables_expected_credit_loss.fluid.yaml) | One row per legal entity, industry, receivable portfolio (account holder type and receivable type), ageing band and month end: gross carrying amount, loss rates, lifetime loss allowance, write-offs, recoveries and the month's impairment loss. | monthly | confidential | controlled |
| DP122 | [Order-to-Cash Performance Monthly](dp122_order_to_cash_performance_monthly.fluid.yaml) | One row per legal entity, industry and calendar month: month-end receivables and unapplied cash, the billing behind DSO, the month's cash, write-offs and the counts behind auto-match, as numerators and denominators; the current month is month to date. | daily | confidential | controlled |

## Sourcing, Contracts and Purchasing (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP134 | [Contract Coverage and Off-Contract Spend Position](dp134_contract_coverage_and_off_contract_spend_position.fluid.yaml) | One row per buying legal entity, cost centre, CPV division and calendar month of posting: addressable spend split into spend on valid framework agreements and their call-offs, on other valid contracts and with no valid contract, the part placed after a framework ended shown within the last. | daily | confidential | controlled |
| DP135 | [Spend Cube Monthly](dp135_spend_cube_monthly.fluid.yaml) | One row per buying legal entity, supplier, spend category, cost centre and calendar month of posting: net invoiced spend excluding VAT in EUR, with its purchase-order, contract and price-compliance parts. | daily | confidential | controlled |

## Supplier Master and Risk (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP145 | [Supplier Context View](dp145_supplier_context_view.fluid.yaml) | One row per supplier and snapshot day, for every supplier not EXITED and every EXITED supplier with spend or open invoices in the 12 months: identity, trading restriction, screening date, bank account status, contracts, spend, open invoices and payment timeliness. | daily | confidential | controlled |
| DP146 | [Third-Party Register Completeness Check](dp146_third_party_register_completeness_check.fluid.yaml) | One row per check date, regulated financial entity, supplier and supplier contract with spend posted in the check date's month to date and the 11 months before it; the supplier's spend billed under no contract forms one more row with procurement_contract_id null. | daily | confidential | controlled |

## Fixed Assets, Capital Projects and Leases (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP161 | [Asset and Lease Roll-Forward Monthly](dp161_asset_and_lease_roll_forward_monthly.fluid.yaml) | One row per legal entity, industry, asset class (owned or right-of-use, its asset basis) and calendar month on the leading IFRS ledger: opening carrying amount, additions, disposals, transfers, depreciation, impairment, remeasurement, exchange differences and closing carrying amount in EUR. | daily | confidential | controlled |

## Internal Controls, Audit and Finance Fraud (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP180 | [Journal Entry Risk Flag](dp180_journal_entry_risk_flag.fluid.yaml) | One row per risk flag raised on a posted journal entry by the journal risk rule set or model, merged to its latest factors and the human reviewer's decision; an entry gets a further flag only when new factors appear after a decision. | daily | restricted | restricted |
| DP181 | [Finance Fraud Case](dp181_finance_fraud_case.fluid.yaml) | One row per suspected or confirmed finance fraud case against the group (payment diversion, fake invoice, fictitious supplier, executive impersonation, payment file manipulation, expense fraud, journal manipulation or asset misappropriation), at its latest state from report to approved closure. | daily | restricted | none |

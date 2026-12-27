# ADP: Aggregate data products

The `silver/` folder holds the pack's aggregate data products (ADPs). Conformed domain truth (taxonomy tier: **Domain**): operational event feeds from Redpanda joined to the SDP spines and masters, mastered per business entity, or derived with dbt. Governed Delta tables in Databricks Unity Catalog (`hr_silver`).

13 data products. Back to the [pack](../README.md).

## Pay, Reward and Benefits (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP044 | [Identified Staff Determination](dp044_identified_staff_determination.fluid.yaml) | One row per worker considered, legal entity at its consolidation level and performance year, holding the identification outcome, any exclusion and the remuneration committee's approval. | daily | restricted | restricted |
| DP045 | [Pay Equity Worker-Year Ledger](dp045_pay_equity_worker_year_ledger.fluid.yaml) | One row per worker, employing legal entity and reporting calendar year, with hourly pay split into basic and complementary or variable components, built from the pay period earnings ledger | daily | restricted | restricted |
| DP046 | [Pay Period Earnings Ledger](dp046_pay_period_earnings_ledger.fluid.yaml) | One row per engagement and pay period, holding the latest corrected earnings for that period after every payroll run | daily | restricted | restricted |

## Time, Attendance and Absence (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP057 | [Daily Rest and Fatigue Ledger](dp057_daily_rest_and_fatigue_ledger.fluid.yaml) | One row per worker, employing legal entity, local calendar day and basis (PLANNED roster or ACTUAL time), across all the worker's engagements with that employer. | daily | restricted | restricted |
| DP058 | [Hours Worked Ledger](dp058_hours_worked_ledger.fluid.yaml) | One row per legal entity, site, worker type, labour supplier and calendar month, with how that row's hours were measured. | monthly | confidential | controlled |
| DP059 | [Leave Entitlements and Balances](dp059_leave_entitlements_and_balances.fluid.yaml) | One row per engagement, leave type and leave year, as at each daily snapshot date. | daily | restricted | restricted |
| DP060 | [Working Time Ledger](dp060_working_time_ledger.fluid.yaml) | One row per worker, employing legal entity and ISO week, across every engagement the worker holds with that employer. | daily | restricted | restricted |

## Skills, Learning and Credentials (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP085 | [Competence and Authorisation Register](dp085_competence_and_authorisation_register.fluid.yaml) | One row per competence or authorisation granted to a worker for regulated or safety-critical work, per status change (grant, renewal, entry into the expiry window, expiry, suspension, revocation) on status_date, the last change of a day winning; current_version_flag marks the current status. | hourly | restricted | restricted |
| DP086 | [Continuing Professional Development Ledger](dp086_continuing_professional_development_ledger.fluid.yaml) | One row per worker, CPD rule and CPD cycle (cycle start and end dates), with the units the rule requires and the units counted and verified so far (hours, credits, actions or worked hours): the IDD 15 hours, health re-registration, chartered engineers and employer schemes alike; restated daily until the cycle closes. | daily | restricted | restricted |

## Occupational Health, Safety and Wellbeing (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP108 | [Workplace Adjustments and Work Restrictions](dp108_workplace_adjustments_and_work_restrictions.fluid.yaml) | One row per adjustment or work restriction for a worker and its validity period version: what is changed or restricted, from when, until when, decided by whom, on a restricted coded basis; current_version_flag marks the version in force. | daily | restricted | restricted |

## Contingent Workforce and Labour Suppliers (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP117 | [Contingent Engagement Monthly Position](dp117_contingent_engagement_monthly_position.fluid.yaml) | One row per contingent engagement (agency assignment, contractor or statement-of-work personnel, freelance, platform or inbound posted engagement) and calendar month, with hours, cost, tenure and compliance state at month end. | daily | restricted | restricted |
| DP118 | [Site Work Authorisation Register](dp118_site_work_authorisation_register.fluid.yaml) | One row per worker, legal entity and authorisation version (employee or contingent), holding whether the worker may work on the group's sites or assets and why, merged from worker, credential, induction and posting records; current_version_flag marks the current authorisation. | daily | restricted | restricted |

## Workforce Reporting and People Governance (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP129 | [Workforce Reconciliation Ledger](dp129_workforce_reconciliation_ledger.fluid.yaml) | One row per legal entity, calendar month and reconciliation check (core HR against payroll, and vendor-managed contractors against their timesheets), with the counts on each side, the difference, the primary explained reason and the sign-off. | monthly | confidential | controlled |

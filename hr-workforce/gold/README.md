# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`hr_gold`).

16 data products. Back to the [pack](../README.md).

## Workforce Core and Organisation (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP022 | [Joiner Mover Leaver Feed](dp022_joiner_mover_leaver_feed.fluid.yaml) | One row per lifecycle event and downstream target (payroll, identity governance, workforce management, learning, benefits, physical access or a compliance register): the action that target must take, by when, and its acknowledgement, at the item's latest status. | streaming | restricted | restricted |
| DP024 | [Regulated Role Suitability Status](dp024_regulated_role_suitability_status.fluid.yaml) | One row per active regulated role appointment in a financial-services entity per snapshot date (daily). | daily | restricted | restricted |

## Recruiting and Onboarding (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP034 | [Requisition Time to Fill and Hire Quality](dp034_requisition_time_to_fill_and_hire_quality.fluid.yaml) | One row per job requisition, refreshed daily until it closes and again 90 days after the first hire's start | daily | confidential | controlled |

## Pay, Reward and Benefits (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP047 | [Gender Pay Gap Report](dp047_gender_pay_gap_report.fluid.yaml) | One row per legal entity, reporting year, Art 9(1) indicator and breakdown (pay component, quartile or worker category). | monthly | confidential | controlled |
| DP048 | [Identified Staff Pay Compliance Check](dp048_identified_staff_pay_compliance_check.fluid.yaml) | One row per identified staff determination after the award cycle of its performance year, holding the latest check result and any remediation decision. | daily | restricted | restricted |

## Workforce Planning and Scheduling (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP067 | [Authorised Person Coverage by Shift](dp067_authorised_person_coverage_by_shift.fluid.yaml) | One row per work region, shift (local date and shift period) and authorisation type and level, comparing authorised persons required with those rostered and available. | daily | confidential | controlled |
| DP068 | [Establishment and Temporary Cover Monthly](dp068_establishment_and_temporary_cover_monthly.fluid.yaml) | One row per cost centre, staff group and calendar month: funded establishment, staff in post, vacancies and the hours, cost and premium of overtime, bank and agency cover. | monthly | confidential | controlled |

## Skills, Learning and Credentials (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP087 | [Assignment Eligibility Check](dp087_assignment_eligibility_check.fluid.yaml) | One row per eligibility check run of one worker against one assignment (roster shift, shift cover booking, field dispatch or permit to work), testing the worker's registration, restrictions, authorisations, credentials, clearances and rest against what the assignment requires; every re-check adds a row. | streaming | restricted | restricted |
| DP089 | [Credential Compliance Daily Position](dp089_credential_compliance_daily_position.fluid.yaml) | One row per worker, requirement in force for them and snapshot_date: required, held, verified and in date, with days to due date and whether the worker is deployable for it; health clearance and vetting requirements are never included. | daily | restricted | restricted |

## Performance, Talent and Succession (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP092 | [Critical Role Succession Coverage](dp092_critical_role_succession_coverage.fluid.yaml) | One row per critical position and calendar month: incumbent status, successors by readiness, credential gaps of successors and a coverage status. | monthly | restricted | restricted |

## Occupational Health, Safety and Wellbeing (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP109 | [Safety Frequency Rates Monthly](dp109_safety_frequency_rates_monthly.fluid.yaml) | One row per legal entity, site, worker type and calendar month: fatalities, recordable and lost-time injuries, ill-health cases, days lost and hours worked, with frequency rates. | monthly | confidential | controlled |

## Contingent Workforce and Labour Suppliers (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP119 | [Agency Equal Treatment Check](dp119_agency_equal_treatment_check.fluid.yaml) | One row per agency assignment and calendar month, comparing the agency worker's basic pay and working-time conditions with those of a comparable direct hire, with the gap, the legal basis for any derogation and the outcome. | monthly | restricted | restricted |

## Workforce Reporting and People Governance (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP132 | [Total Workforce Cost Monthly](dp132_total_workforce_cost_monthly.fluid.yaml) | One row per legal entity, cost centre, worker type, cost type and calendar month: employee labour cost from payroll and contingent cost from timesheets and cover bookings, with the hours behind them; employee pay cells of fewer than five workers are merged into one residual row per entity, worker type, cost type and month. | monthly | confidential | controlled |
| DP133 | [Unbundling Staff Separation Evidence](dp133_unbundling_staff_separation_evidence.fluid.yaml) | One row per network operator legal entity and calendar month, with year-to-date figures for the compliance officer's annual report. | monthly | confidential | controlled |
| DP135 | [Workforce Disclosure Datapoints](dp135_workforce_disclosure_datapoints.fluid.yaml) | One row per reporting undertaking, reporting period, datapoint and breakdown value: the reported figure, its method, estimate flag, source products and assurance status. | monthly | confidential | controlled |
| DP136 | [Workforce Monthly Snapshot](dp136_workforce_monthly_snapshot.fluid.yaml) | One row per legal entity, country, org unit, worker type, contract type, gender, age band, management level and calendar month: month-end and average headcount, month-end FTE, and voluntary and involuntary leavers, for employees and non-employees alike. | monthly | confidential | controlled |

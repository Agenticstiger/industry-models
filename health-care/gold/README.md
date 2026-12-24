# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`hc_gold`).

93 data products. Back to the [pack](../README.md).

## Patient Identity and Consent (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP023 | [Patient 360 Care View](dp023_patient_360_care_view.fluid.yaml) | One row per active patient identity (a living DP010 identity that is VERIFIED, UNVERIFIED or TEMPORARY), rewritten continuously as any of its inputs change and role-masked for clinicians and agents; a merge, inactivation or death deletes the row. | streaming | restricted | restricted |
| DP024 | [Patient Data Access Notification View](dp024_patient_data_access_notification_view.fluid.yaml) | One row per access event shown to the patient in the electronic health data access service, kept at least three years from the access. | hourly | restricted | restricted |
| DP025 | [Record Access Anomaly Alert](dp025_record_access_anomaly_alert.fluid.yaml) | One row per access event, or burst of events by one user, that an access rule flagged for privacy review, updated in place with its review outcome. | streaming | restricted | restricted |

## Patient Access and Flow (13)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP055 | [Clinic Capacity and Demand Plan](dp055_clinic_capacity_and_demand_plan.fluid.yaml) | One row per plan run date, organisation, specialty, plan week and scenario of the clinic capacity plan, on the local calendar day of the run. | daily | internal | open |
| DP056 | [Continuity of Care Index](dp056_continuity_of_care_index.fluid.yaml) | One row per registered patient per month-end window_end_date, covering the 24 months to that local calendar day. | monthly | restricted | restricted |
| DP057 | [Day Unit Chair Utilisation](dp057_day_unit_chair_utilisation.fluid.yaml) | One row per day-unit treatment chair or dialysis station per local calendar service date, with the minutes staffed, booked, used, idle and overrun, and the late cancellations and delayed starts. | daily | internal | controlled |
| DP058 | [Delayed Discharge Daily Census](dp058_delayed_discharge_daily_census.fluid.yaml) | One row per hospital, ward, delay reason, responsible social care organisation and census date: the patients in delay on that ward under that reason at the daily census time (23:59 by default, a national parameter), with the delays that started and ended that day; uncoded delays count under the reason UNCODED. | daily | internal | controlled |
| DP059 | [Elective and Cancer Waiting Times Return](dp059_elective_and_cancer_waiting_times_return.fluid.yaml) | One row per reporting month, waiting-time standard and counting basis, provider site, specialty (elective standards) or tumour group (cancer standards) and waiting-time band: the pathways counted in that band as the national return defines them. | daily | internal | controlled |
| DP060 | [Hospital Bed Demand and Occupancy Forecast](dp060_hospital_bed_demand_and_occupancy_forecast.fluid.yaml) | One row per forecast issue, hospital site, bed category and target day, with predicted elective and emergency admissions, discharges and occupied beds with their interval; every issue is kept | daily | internal | open |
| DP061 | [Inpatient Flow Agent View](dp061_inpatient_flow_agent_view.fluid.yaml) | One row per in-progress inpatient stay (DP047 with no discharged_at) at the latest refresh, with its patient reference tokenised for flow staff and agents. | streaming | restricted | restricted |
| DP062 | [Missed Appointment Risk Scores](dp062_missed_appointment_risk_scores.fluid.yaml) | One row per upcoming appointment per scoring run, scored on the local calendar day of the run. | daily | restricted | restricted |
| DP063 | [Primary Care Access Daily Position](dp063_primary_care_access_daily_position.fluid.yaml) | One row per primary care centre per day: requests received that day and what became of them, the day's slots, appointments and consultations, the registered list at the end of the day and the wait to the third next available doctor slot. | daily | internal | open |
| DP064 | [Referral Triage Agent View](dp064_referral_triage_agent_view.fluid.yaml) | One row per referral awaiting or under clinical triage, role-masked for the triaging clinician and agent, as the current view at the triage view date. | hourly | restricted | restricted |
| DP065 | [Theatre Session Utilisation](dp065_theatre_session_utilisation.fluid.yaml) | One row per planned theatre session (one theatre, one date, one session period, as DP043 holds it) dated before the build date, with its planned minutes, capped touch time, late start, early finish, overrun, turnaround and case and on-the-day cancellation counts; the last 14 session days restate as late case times arrive. | daily | internal | open |
| DP066 | [Waiting List Validation Worklist](dp066_waiting_list_validation_worklist.fluid.yaml) | One row per open waiting list entry flagged for validation in a weekly validation run (entry plus run date, the DP052 census date), with its main flag reason, wait and guarantee position, and the validation outcome that the entry's later DP032 versions record; an entry flagged again in a later run is a new item. | daily | restricted | restricted |
| DP067 | [Ward Capacity and Flow Snapshot](dp067_ward_capacity_and_flow_snapshot.fluid.yaml) | One row per ward per hourly snapshot time (snapshot_at, on the hour): beds available, occupied, closed, escalation and awaiting cleaning, waiting bed requests, elective arrivals due, expected and completed discharges, discharge-ready patients still in a bed and patients with NEWS2 of 5 or more; the natural key is location_id plus snapshot_at. | hourly | internal | open |

## Emergency, Urgent and Ambulance Care (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP088 | [Ambulance Response Performance Daily](dp088_ambulance_response_performance_daily.fluid.yaml) | One row per dispatch area per response category per local calendar day (report_date) of the first call, for EMERGENCY incidents that received a category; natural key dispatch_area_code, response_category and report_date | daily | internal | open |
| DP089 | [ED Patient Flow Agent View](dp089_ed_patient_flow_agent_view.fluid.yaml) | One row per patient currently in an emergency department, refreshed every few minutes (as_of_ts), role-masked for the viewing team or agent | streaming | restricted | restricted |
| DP090 | [Emergency Care Data Returns](dp090_emergency_care_data_returns.fluid.yaml) | One row per emergency care attendance per return type per submission (national emergency care dataset or syndromic surveillance extract) | daily | restricted | restricted |
| DP091 | [Emergency Department Performance Daily](dp091_emergency_department_performance_daily.fluid.yaml) | One row per emergency department or urgent treatment centre (organisation_id, as DP076 and DP085 record the department) per local calendar day (report_date); natural key organisation_id and report_date | daily | internal | open |
| DP092 | [Emergency and Ambulance Demand Forecasts](dp092_emergency_and_ambulance_demand_forecasts.fluid.yaml) | One row per forecast issue per service point (ED, urgent treatment centre or dispatch area) per target hour, with its lead time; every issue is kept | hourly | internal | open |
| DP093 | [Escalation Level Assessments](dp093_escalation_level_assessments.fluid.yaml) | One row per hospital site or ambulance service per escalation assessment (assessment_ts) | hourly | internal | open |

## Clinical Records and Care (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP132 | [CAMHS Access and Waiting Time Monthly Return](dp132_camhs_access_and_waiting_time_monthly_return.fluid.yaml) | One row per child and adolescent mental health service (organisation_id) and service line per calendar month, counted by the health system's local calendar day; counts from 1 to 9 are held back. | monthly | confidential | controlled |
| DP133 | [Clinical Prediction Score Log](dp133_clinical_prediction_score_log.fluid.yaml) | One row per score a registered clinical prediction model produced for a patient at a scoring time, carrying the alert it raised, the oversight decision and the outcome observed once its window has closed | hourly | restricted | restricted |
| DP134 | [Detained Patient Statutory Deadline View](dp134_detained_patient_statutory_deadline_view.fluid.yaml) | One row per open involuntary care episode (a patient now detained or on a community order), with its order in force and statutory deadlines as at the latest hourly refresh; closed episodes drop out. | hourly | restricted | restricted |
| DP135 | [Diagnostic Result Follow-Up Worklist](dp135_diagnostic_result_follow_up_worklist.fluid.yaml) | One row per final diagnostic report that is critical, abnormal or carries a follow-up recommendation and is not yet acknowledged or actioned, per local calendar day it is open (unique on diagnostic_report_id and worklist_date); role-masked agent view. | hourly | restricted | restricted |
| DP136 | [International Patient Summary](dp136_international_patient_summary.fluid.yaml) | One row per patient summary version generated for a patient: a new version whenever the curated summary or a record it draws on changes; current_version_flag marks the version in force. | hourly | restricted | restricted |
| DP137 | [Long-Term Condition Management View](dp137_long_term_condition_management_view.fluid.yaml) | One row per patient and long-term condition type on a register, current as at the latest daily run (rows are replaced each run). | daily | restricted | restricted |
| DP138 | [Mental Health Care Continuity Agent View](dp138_mental_health_care_continuity_agent_view.fluid.yaml) | One row per patient with an open mental health episode of care, current state rebuilt hourly (patient_id unique; the row's episode is the care-coordinated one from DP117), showing contact, safety plan, monitoring and legal status as at as_of_date; role-masked agent view. | hourly | restricted | restricted |
| DP139 | [Mental Health Regulator Activity Return](dp139_mental_health_regulator_activity_return.fluid.yaml) | One row per registered centre or service, reporting period, return measure and breakdown value (the centre total is the NONE breakdown). | daily | restricted | restricted |
| DP140 | [Psychological Therapies Performance Monthly](dp140_psychological_therapies_performance_monthly.fluid.yaml) | One row per psychological therapy service (organisation_id) and service line per calendar month of referral receipt, with course access, recovery and session counts; counts below the small-cell threshold are withheld | daily | confidential | controlled |
| DP141 | [Severe Mental Illness Physical Health Status](dp141_severe_mental_illness_physical_health_status.fluid.yaml) | One row per patient on the severe mental illness register per rolling 12-month review period ending on the last local calendar day of each month (the open month rebuilt daily). | daily | restricted | restricted |

## Medicines and Pharmacy (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP164 | [Antimicrobial Consumption Return](dp164_antimicrobial_consumption_return.fluid.yaml) | One row per organisation, sector, ATC level-5 antimicrobial, route and month, at one WHO ATC/DDD Index version: the defined daily doses used, with the sector's denominator and rate. | daily | internal | open |
| DP165 | [Medication Risk Review Worklist](dp165_medication_risk_review_worklist.fluid.yaml) | One row per inpatient admission (encounter) per local calendar day (worklist_date), on the pharmacist medication review worklist | daily | restricted | restricted |
| DP166 | [Medication Safety Indicators](dp166_medication_safety_indicators.fluid.yaml) | One row per ward, calendar month and medication safety indicator (nine fixed codes), with its numerator and denominator; counts below the small-cell threshold are withheld | daily | internal | open |
| DP167 | [Medicines Spend and Biosimilar Uptake](dp167_medicines_spend_and_biosimilar_uptake.fluid.yaml) | One row per organisation, molecule (ATC level 5) and calendar month of the health system's local time | daily | confidential | controlled |
| DP168 | [Primary Care Medication Safety Flag](dp168_primary_care_medication_safety_flag.fluid.yaml) | One row per registered patient, prescribing-safety indicator and daily run date, for patients of the health system's primary care centres; a flag is raised again on each run while the risk stands. | daily | restricted | restricted |

## Laboratory, Imaging and Pathology (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP190 | [Diagnostic Turnaround Time Performance](dp190_diagnostic_turnaround_time_performance.fluid.yaml) | One row per performing site, discipline, test group (the orderable test, panel or imaging procedure in the Diagnostic Test Catalogue), patient source, priority and calendar day of completion: requests completed that day, their turnaround split into collection, transport and in-department time against the catalogue target, and specimens rejected. | daily | internal | open |
| DP191 | [Diagnostic Waiting Times Return](dp191_diagnostic_waiting_times_return.fluid.yaml) | One row per provider site, diagnostic test type and month-end census date (local calendar day): the examinations waiting at that date, how many had waited six weeks or more, the median wait, and the month's completed examinations. | monthly | internal | open |
| DP192 | [Duplicate and Low-Value Test Signals](dp192_duplicate_and_low_value_test_signals.fluid.yaml) | One row per laboratory or imaging order and demand-management rule that flagged it, with the day it was placed and the action taken on the signal. | daily | restricted | restricted |
| DP193 | [Imaging Reporting Backlog](dp193_imaging_reporting_backlog.fluid.yaml) | One row per performing site, modality, examination priority, patient source and daily snapshot date (local calendar day) of performed examinations without a final report. | daily | internal | open |
| DP194 | [Modality and Analyser Utilisation](dp194_modality_and_analyser_utilisation.fluid.yaml) | One row per radiological scanner or laboratory analyser (asset) and health system local calendar day, counting its in-service and out-of-service hours, completed examinations, lost slots and final results. | daily | internal | open |
| DP195 | [Radiation Dose DRL Comparison](dp195_radiation_dose_drl_comparison.fluid.yaml) | One row per examination type, scanner, calendar quarter and patient group compared with the national diagnostic reference level: a DRL_SAMPLE row (standard-sized adults) holds the comparison, and one row per age band and per administrative gender holds the dose distribution for population dose estimates. | monthly | internal | open |

## Community and Long-Term Care (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP206 | [Community Team Capacity and Demand Daily](dp206_community_team_capacity_and_demand_daily.fluid.yaml) | One row per community nursing or therapy team per local calendar day: the team's caseload, the visits booked for the day and their outcome, demanded and rostered hours, new referrals and first-contact waits at the end of the day | daily | internal | open |
| DP207 | [Long-Term Care Client View](dp207_long_term_care_client_view.fluid.yaml) | One row per person currently receiving long-term, home or intermediate care, as at each daily refresh (local calendar day) | daily | restricted | restricted |
| DP208 | [Long-Term Care Demand and Capacity Forecast](dp208_long_term_care_demand_and_capacity_forecast.fluid.yaml) | One row per planning area (DP007 municipality), care type, forecast month and scenario for each forecast issue (one forecast run, identified by issued_at) | monthly | internal | open |

## Quality, Safety and Outcomes (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP227 | [Care Provider Assurance View](dp227_care_provider_assurance_view.fluid.yaml) | One row per care setting location (care home unit or home care branch) per month-end snapshot, updated daily for the open month. | daily | confidential | controlled |
| DP228 | [Care Provider Quality Indicator Result](dp228_care_provider_quality_indicator_result.fluid.yaml) | One row per care home, quality indicator, resident risk group and reporting period (quarter or half-year), under one versioned indicator definition. | daily | internal | controlled |
| DP229 | [Clinical Quality Indicator Results](dp229_clinical_quality_indicator_results.fluid.yaml) | One row per quality indicator, organisation unit (a hospital, or one of its wards or units) and reporting period: numerator, denominator, value, comparator, outlier status and result status under one versioned indicator definition. | daily | internal | controlled |
| DP230 | [Inpatient Stay Outcome Indicators](dp230_inpatient_stay_outcome_indicators.fluid.yaml) | One row per discharged ordinary inpatient stay in the system's acute hospitals, in-hospital deaths included (day cases, regular attenders and mental health specialty stays left out), scored once by the risk model version in force for its discharge month: actual and case-mix expected length of stay, and observed and expected death and emergency readmission within 30 days. | daily | restricted | restricted |
| DP231 | [Mental Health Post-Discharge Follow-Up Tracker](dp231_mental_health_post_discharge_follow_up.fluid.yaml) | One row per live discharge from a mental health inpatient stay (a DP047 stay under a mental health specialty), with the first follow-up contact, the safety plan in force and outcomes up to one year after; each row is updated at every run until 365 days have passed. | hourly | restricted | restricted |
| DP232 | [Primary Care Quality Indicator Achievement](dp232_primary_care_quality_indicator_achievement.fluid.yaml) | One row per primary care centre, quality indicator and reporting period (month, quarter, half-year or year), under one versioned indicator definition. | daily | internal | controlled |
| DP233 | [Restrictive Practice Ward Monthly Metrics](dp233_restrictive_practice_ward_monthly_metrics.fluid.yaml) | One row per ward, calendar month and restrictive intervention type: the DP215 interventions of that type that started on the ward in the month, with the ward's occupied bed days; every mental health inpatient ward has a row for every type each month, zero counts included, and any other ward has rows in the months it used one. | daily | restricted | restricted |

## Population and Public Health (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP254 | [Ambulatory Care Sensitive Admission](dp254_ambulatory_care_sensitive_admission.fluid.yaml) | One row per emergency admission of a patient aged 15 or over whose final coded principal diagnosis falls in an OECD ambulatory-care-sensitive group (asthma, COPD, heart failure, diabetes, hypertension), attributed to the registered practice on the admission date | daily | restricted | restricted |
| DP255 | [Communicable Disease Surveillance Return](dp255_communicable_disease_surveillance_return.fluid.yaml) | One row per case per surveillance submission to the national public health institute: a notifiable disease case (DP245), or a first invasive isolate for antimicrobial resistance surveillance (DP188), sent as new, update or deletion in one submission, with the receiver's validation result | daily | restricted | restricted |
| DP256 | [Immunisation Coverage Indicator](dp256_immunisation_coverage_indicator.fluid.yaml) | One row per antigen series and dose, target group, area of residence, reporting period end, breakdown value and denominator source: the persons in the target group vaccinated by the evaluation point, over the target population. | daily | internal | controlled |
| DP257 | [Integrated Surveillance Signal](dp257_integrated_surveillance_signal.fluid.yaml) | One row per signal stream per pathogen or syndrome per small area or wastewater catchment per ISO week, with its local calendar week | daily | confidential | controlled |
| DP258 | [Population Health Person View](dp258_population_health_person_view.fluid.yaml) | One row per registered person (current), role-masked as at the local calendar date of as_of_date | daily | restricted | restricted |
| DP259 | [Population Health and Inequalities Indicator](dp259_population_health_and_inequalities_indicator.fluid.yaml) | One row per indicator, subject (condition, programme, vaccine series or ALL), area or population stratum, denominator source and reporting period, on the local calendar | monthly | internal | controlled |
| DP260 | [Population Risk Stratification Score](dp260_population_risk_stratification_score.fluid.yaml) | One row per registered person per scoring run, keyed on the run date and the model version that scored them | monthly | restricted | restricted |
| DP261 | [Primary Care Case-Finding Worklist](dp261_primary_care_case_finding_worklist.fluid.yaml) | One row per registered patient, case-finding rule and weekly run date on which the patient met the rule, with the triggering evidence, the date the flag episode opened and its current action status; a patient still meeting the rule is flagged again on each run. | daily | restricted | restricted |
| DP262 | [Screening Programme Performance Indicator](dp262_screening_programme_performance_indicator.fluid.yaml) | One row per screening programme, indicator, area of residence, reporting period end and breakdown value: the indicator's numerator and denominator as the programme's quality assurance defines them, with its target and flags. | daily | internal | controlled |

## Research and Secondary Use (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP287 | [Clinical AI Model Validation Results](dp287_clinical_ai_model_validation_results.fluid.yaml) | One row per AI model version, validation type, validation site, metric and subgroup of each validation run of a clinical AI model. | daily | internal | open |
| DP288 | [Clinical Trial Site Performance](dp288_clinical_trial_site_performance.fluid.yaml) | One row per research study per site per calendar month (local time): the site is the hospital or centre (DP270 site_organisation_id); rows run from the month of the site's first DP270 record for the study to its end-of-trial month, or until the results summary is submitted while one is owed, zero months included; the current month restates daily. | daily | confidential | controlled |
| DP289 | [Data Quality and Utility Label Assessments](dp289_data_quality_and_utility_label_assessments.fluid.yaml) | One row per dataset per label assessment date: every current DP268 dataset, label-mandatory or not, assessed on the first day of each month against its RELEASED build and the past 12 months of deliveries; a row is never restated once written. | monthly | internal | open |
| DP290 | [Federated Study Aggregate Results](dp290_federated_study_aggregate_results.fluid.yaml) | One row per result statistic per analysis per federated network study run on the system's OMOP copy, for each stratum and cohort analysed. | daily | confidential | controlled |
| DP291 | [Health Technology Outcome Registry](dp291_health_technology_outcome_registry.fluid.yaml) | One row per pseudonymised person, monitored medicine and treatment line, in one released build of the OMOP research copy. | monthly | restricted | restricted |
| DP292 | [Trial Pre-Screening Worklist](dp292_trial_pre_screening_worklist.fluid.yaml) | One row per patient per open study per pre-screening run where EHR data suggest possible eligibility; a patient reappears in each later run that still finds possible eligibility, and their status carries forward by research_study_id. | daily | restricted | restricted |

## Clinical Coding, Costing and Revenue (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP315 | [Case-Mix and DRG Performance Mart](dp315_case_mix_and_drg_performance_mart.fluid.yaml) | One row per hospital, discharging specialty, DRG and grouper version per month of discharge (local calendar), counting each billable episode once at its final coded version in force at the build. | daily | internal | controlled |
| DP316 | [Coding Quality and Timeliness Scorecard](dp316_coding_quality_and_timeliness_scorecard.fluid.yaml) | One row per hospital per coding team per month, by the local calendar month of discharge, audit, payer audit closure or query, with the coding backlog read at the month's last day. | daily | internal | open |
| DP317 | [Coding and Billing Worklist Agent View](dp317_coding_and_billing_worklist_agent_view.fluid.yaml) | One row per discharged billable episode (identified by its index admission) with no valid final invoice yet, or billed and reopened for rebilling after a coding denial or audit change, per daily snapshot date (local calendar). | daily | restricted | restricted |
| DP318 | [Cross-Border Patient Income Tracker](dp318_cross_border_patient_income_tracker.fluid.yaml) | One row per episode of care funded by another member state's institution, a private insurer or the patient, with its income route. | daily | restricted | restricted |
| DP319 | [National Case-Level Activity Return](dp319_national_case_level_activity_return.fluid.yaml) | One row per hospital case (a billable episode, keyed by its index admission) in each submission of the case-level activity return to the national DRG data office for a reporting period: the case as reported in that submission, with the data office's verdict. | daily | restricted | restricted |
| DP320 | [National Cost Collection Return](dp320_national_cost_collection_return.fluid.yaml) | One row per costed patient activity line in a submission to the national cost collection, per cost module, per collection year and submission version. | monthly | restricted | restricted |
| DP321 | [Payer Audit and Denial Exposure Mart](dp321_payer_audit_and_denial_exposure_mart.fluid.yaml) | One row per payer, exposure source and category per local calendar month: the claim volume of the payer, one denial category, or one payer audit type. | daily | confidential | controlled |
| DP322 | [Primary Care Capitation Calculation](dp322_primary_care_capitation_calculation.fluid.yaml) | One row per primary care centre, funder capitation contract and capitation month (last calendar day of the month), with the list read at that day. | monthly | confidential | controlled |
| DP323 | [Service-Line Profitability View](dp323_service_line_profitability_view.fluid.yaml) | One row per hospital per service line per DRG per grouper version per costing year. | monthly | confidential | controlled |

## Coverage, Claims and Reimbursement (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP349 | [Benefit Decision AI Output Log](dp349_benefit_decision_ai_output_log.fluid.yaml) | One row per model or rules-engine output used in a payer decision (authorisation triage, claim edit, payment integrity screening, audit selection, care-level scoring) about one member's request, application, claim or claim line, with the human decision and the outcome; updated in place as the decision and any later review close. | hourly | restricted | restricted |
| DP350 | [Health Expenditure by Function and Provider Return](dp350_health_expenditure_by_function_and_provider_return.fluid.yaml) | One row per calendar reference year, financing scheme, health care function and provider class, in System of Health Accounts classifications. | monthly | confidential | controlled |
| DP351 | [Incurred Claims Development Triangle](dp351_incurred_claims_development_triangle.fluid.yaml) | One row per valuation date per benefit category per calendar incurred month per development month. | monthly | confidential | controlled |
| DP352 | [Member 360 Service View](dp352_member_360_service_view.fluid.yaml) | One row per insured member, rebuilt daily with as_of_date set to the day it reflects; role-masked for service staff and agents, carrying no diagnosis or sensitive service in any column | daily | restricted | restricted |
| DP353 | [Payer Decision Timeliness Monitor](dp353_payer_decision_timeliness_monitor.fluid.yaml) | One row per decision type per benefit category per reimbursement route per ISO week (Monday start), counting each decision once at its final outcome | daily | internal | open |
| DP354 | [Provider Billing Pattern Profile](dp354_provider_billing_pattern_profile.fluid.yaml) | One row per provider organisation per specialty per calendar quarter of claims received, with peer-compared billing measures | monthly | restricted | restricted |
| DP355 | [Provider Contract Activity and Spend Monitor](dp355_provider_contract_activity_and_spend_monitor.fluid.yaml) | One row per provider contract per calendar month (month_start_date), with year-to-date volume and spend, cash paid and the run-rate forecast as at that month end | daily | confidential | controlled |
| DP356 | [Pseudonymised Reimbursement Claims Dataset](dp356_pseudonymised_reimbursement_claims_dataset.fluid.yaml) | One row per claim line in one permit-bound, pseudonymised release, keyed to the data permit it serves | monthly | restricted | restricted |
| DP357 | [Risk Equalisation Data Submission](dp357_risk_equalisation_data_submission.fluid.yaml) | One row per insured member per equalisation year per submission version, as filed with the equalisation body | monthly | restricted | restricted |

## Workforce, Equipment and Supply (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP379 | [Medical Equipment Risk and Replacement Priority](dp379_medical_equipment_risk_and_replacement_priority.fluid.yaml) | One row per medical equipment asset per calendar month assessed (local calendar month), combining age, condition, downtime, safety notices and test status into a replacement priority. | monthly | internal | open |
| DP380 | [Psychiatric Unit Staffing Compliance Return](dp380_psychiatric_unit_staffing_compliance_return.fluid.yaml) | One row per psychiatric unit location, local calendar quarter and occupational group, comparing the minimum minutes the staffing rule requires for the quarter's patient days with the minutes actually worked. | daily | confidential | controlled |
| DP381 | [Ward Safe Staffing Shift Summary](dp381_ward_safe_staffing_shift_summary.fluid.yaml) | One row per inpatient ward per shift period of its staffing template per local calendar date: patients and care hours required by acuity against registered and total care hours planned and worked. | hourly | internal | open |

## Finance, Governance and Resilience (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP401 | [AI System Post-Deployment Monitoring](dp401_ai_system_post_deployment_monitoring.fluid.yaml) | One row per AI system version, deploying organisation and local calendar month: outputs, staff overrides, labelled performance against the acceptance baseline, subgroup gap, drift, AI Act serious incidents and suspension. | monthly | confidential | controlled |
| DP402 | [Downtime Clinical Impact](dp402_downtime_clinical_impact.fluid.yaml) | One row per downtime episode, site and local calendar day. | daily | internal | controlled |
| DP403 | [Health System Emissions Inventory](dp403_health_system_emissions_inventory.fluid.yaml) | One row per legal entity, site (blank on entity-wide spend lines), reporting year, GHG scope, emission category and calculation method, with its activity data, factor and tonnes of CO2 equivalent. | monthly | internal | open |
| DP404 | [Public Service Compensation Check](dp404_public_service_compensation_check.fluid.yaml) | One row per public-service entrustment (funder care contract) and financial year. | monthly | confidential | controlled |

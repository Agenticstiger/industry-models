# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`cc_gold`).

25 data products. Back to the [pack](../README.md).

## Contacts and Routing (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP038 | [Contact Access and Wait-Time Compliance Daily](dp038_contact_access_and_wait_time_compliance_daily.fluid.yaml) | One row per telephone service access point and day, with calls offered, calls a person answered within the rule's time limit, effective answers, supervisor requests and tariff status, against the answer-time service rule that applies to the access point. | daily | confidential | controlled |

## Self-Service and Conversational AI (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP046 | [AI Transparency and Human Access Daily](dp046_ai_transparency_and_human_access_daily.fluid.yaml) | One row per AI deployment, channel, brand and day, with conversation, first-turn disclosure, human request and time-to-human counts against the deployment's human-access service rule. | daily | internal | open |

## Cases and Back Office (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP143 | [Repeat Contact Risk Scores](dp143_repeat_contact_risk_scores.fluid.yaml) | One row per closed inbound interaction and model version: the probability that the customer's need comes back as an inbound contact within its reason's repeat window, scored at contact close, with the label and its error once the window closes; contacts with a support-sensitive reason or on a PAYMENT_DIFFICULTY, BEREAVEMENT or FRAUD case are not scored | hourly | restricted | restricted |

## Complaints and Redress (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP068 | [Bill Shock Case Evidence](dp068_bill_shock_case_evidence.fluid.yaml) | One row per bill-shock case (case_id): a query or complaint about roaming, out-of-bundle, premium-rate or third-party charges on one bill. | hourly | confidential | controlled |
| DP069 | [Broadband Speed Discrepancy Assessment](dp069_broadband_speed_discrepancy_assessment.fluid.yaml) | One row per speed assessment: one internet access product holding measured on one assessment date, in a measurement campaign run on the customer's request or complaint. | daily | confidential | controlled |
| DP070 | [Complaint Handling Compliance Evidence](dp070_complaint_handling_compliance_evidence.fluid.yaml) | One row per complaint and governing service rule, with acknowledgement, deadline, final response, ADR referral and ADR reply against that rule. | daily | confidential | controlled |
| DP071 | [Complaint Root Cause Monthly](dp071_complaint_root_cause_monthly.fluid.yaml) | One row per calendar month of receipt, industry, complaint category, root cause and product offering: the complaints received in that month and their outcomes to date (upheld, redress paid, ADR referrals, deadline breaches, repeat complainants), restated monthly for 13 months. | monthly | confidential | controlled |
| DP145 | [Complaint Escalation Risk Scores](dp145_complaint_escalation_risk_scores.fluid.yaml) | One row per open complaint, score date and model version, each model version predicting one escalation outcome (an ADR or ombudsman referral, or a deadline breach): its probability, driver and triage priority, with the label and its error once the outcome window ends | daily | restricted | restricted |

## Verification and Customer Protection (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP086 | [Outage Priority Contact Plan](dp086_outage_priority_contact_plan.fluid.yaml) | One row per protected household per planned outage or supply interruption affecting it, on the network operator's side: the contacts due and made, the restoration estimate given, welfare escalations and support provided. | hourly | restricted | restricted |
| DP087 | [Payment Difficulty Forbearance Evidence](dp087_payment_difficulty_forbearance_evidence.fluid.yaml) | One row per forbearance review of a credit agreement or account in arrears, with the measures considered, the measure granted or none, whether it was fitted to the customer's assessed circumstances, and whether enforcement started before the review. | daily | restricted | restricted |
| DP088 | [Pre-Disconnection Contact Evidence](dp088_pre_disconnection_contact_evidence.fluid.yaml) | One row per disconnection warning, disconnection request or prepayment switch on a household energy or water account, with the contact attempts, alternatives explained, support-need checks and hold requests made before it, evaluated against the regime's minimum. | daily | restricted | restricted |

## Workforce Management (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP100 | [Team Attrition and Tenure Monthly](dp100_team_attrition_and_tenure_monthly.fluid.yaml) | One row per team and calendar month: average headcount, joiners, voluntary, involuntary and early-tenure leavers, with that month's absence, occupancy, rota-change and coaching drivers | monthly | confidential | controlled |
| DP147 | [Driver-Based Contact Volume Forecast](dp147_driver_based_contact_volume_forecast.fluid.yaml) | One row per forecast run, queue and 15-minute interval: forecast offered contacts and handling time with P10 and P90 bounds, the driver uplift applied and its main driver, and the actual offered contacts and absolute error once the interval closes | hourly | internal | open |

## Knowledge and Agent Assist (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP118 | [Contact Context for Agents](dp118_contact_context_for_agents.fluid.yaml) | One row per customer of one industry business (a customer_id, which belongs to one industry), rewritten in near real time and served at each contact: verification level, holdings and pending orders or switches, open cases and clocks, recent contacts, complaints, support adjustments, protection flags and industry service signals. | streaming | restricted | restricted |
| DP148 | [Service AI Impact Results](dp148_service_ai_impact_results.fluid.yaml) | One row per AI capability, AI system, exposure group and week, at cohort level: exposed and not-yet-exposed groups' handling time, after-contact work, resolution and satisfaction, with the handling-time difference | daily | confidential | controlled |

## Service Performance and Feedback (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP122 | [Contact Driver and Resolution Daily](dp122_contact_driver_and_resolution_daily.fluid.yaml) | One row per calendar date, industry, channel and contact reason: contacts, failure demand, cases closed, FCR, repeat, transfer, survey and complaint counts. | daily | internal | open |
| DP123 | [Cost to Serve Ledger](dp123_cost_to_serve_ledger.fluid.yaml) | One row per month, industry, channel, queue and site: own-staff labour and partner cost allocated to agent-handled contacts and resolved cases, with unit costs | monthly | confidential | controlled |
| DP124 | [Disruption Contact Demand Hourly](dp124_disruption_contact_demand_hourly.fluid.yaml) | One row per service disruption per clock hour (interval_start_at), from detection to 24 hours after restoration. | hourly | confidential | controlled |
| DP125 | [Partner Performance Scorecard Monthly](dp125_partner_performance_scorecard_monthly.fluid.yaml) | One row per partner, site, queue and month: answers and in-target answers against the target, reviewed quality, team attrition, and billed versus platform-measured units in one pricing unit | monthly | confidential | controlled |
| DP126 | [Proactive Notification Deflection Results](dp126_proactive_notification_deflection_results.fluid.yaml) | One row per notification rule, trigger type and week: notified and holdout customers, their contacts in the following window and the contacts avoided. | daily | internal | open |
| DP127 | [Service Experience Signals for CVM](dp127_service_experience_signals_for_cvm.fluid.yaml) | One row per customer and bad-service event (unresolved repeat, complaint, detractor, high effort, long-wait abandonment, ADR referral or missed appointment), published to CVM. | daily | restricted | restricted |
| DP149 | [Contact Propensity Scores](dp149_contact_propensity_scores.fluid.yaml) | One row per customer, product holding, score date, trigger event, predicted contact reason and model version: the probability of an assisted contact for that reason within its window, the main driver, the notice outcome and, once the window closes, the observed label | daily | restricted | restricted |

## Service Governance and AI Oversight (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP138 | [Regulatory Service Statistics Return](dp138_regulatory_service_statistics_return.fluid.yaml) | One row per regulatory service indicator, brand, reporting period and regime: the numerator, the denominator, the share target and the submission status. | monthly | confidential | controlled |
| DP139 | [Service Regulatory Compliance Scorecard](dp139_service_regulatory_compliance_scorecard.fluid.yaml) | One row per service rule, brand, service site and month, with the population tested, the count compliant, the open findings and the protection and adjustment breaches found. | monthly | confidential | controlled |
| DP150 | [Service AI Performance and Fairness Monitor](dp150_service_ai_performance_and_fairness_monitor.fluid.yaml) | One row per AI deployment, model version and calendar month: outputs, agreement with human labels or realised outcomes, calibration or score error, drift, override and handover counts, and the widest outcome gap between customer groups. | monthly | confidential | controlled |

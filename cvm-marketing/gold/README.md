# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`cvm_gold`).

30 data products. Back to the [pack](../README.md).

## Customer Identity and Consent (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP046 | [Identity and Profile Quality Daily](dp046_identity_and_profile_quality_daily.fluid.yaml) | One row per identifier namespace per industry_code per snapshot date | daily | internal | open |

## Customer Profile and Segments (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP059 | [Customer Context for Agents](dp059_customer_context_for_agents.fluid.yaml) | One row per person per context build: one request from an agent desk or AI assistant for one brand, channel and purpose, made at a contact or by a scheduled refresh of an outbound queue. | streaming | restricted | restricted |

## Digital Engagement and Interactions (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP065 | [Digital Funnel Conversion Daily](dp065_digital_funnel_conversion_daily.fluid.yaml) | One row per funnel, funnel step, entry channel, device class, industry and day, with the sessions reaching the step, completing it and dropping out of it. | daily | confidential | controlled |

## Campaigns and Journeys (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP079 | [Campaign and Journey Performance Daily](dp079_campaign_and_journey_performance_daily.fluid.yaml) | One row per treatment arm and day: sent, delivered, responded, converted and unsubscribed counts on a sending arm, held-out and converted counts on a CONTROL or GLOBAL_HOLDOUT arm. | daily | confidential | controlled |
| DP080 | [Regulated Notice Evidence Ledger](dp080_regulated_notice_evidence_ledger.fluid.yaml) | One row per regulated customer notice per product holding, with its rule code, due date, sent time, durable-medium proof and the content version used. | daily | confidential | controlled |

## Offers and Decisioning (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP092 | [Automated Decision Explanation Record](dp092_automated_decision_explanation_record.fluid.yaml) | One row per significant automated decision about a person taken by the marketing decisioning stack (an offer eligibility, a personalised price tier or a pre-approved credit offer sized on the credit boundary), with its explanation and any human review; credit decisions themselves stay in the vertical. | daily | restricted | restricted |
| DP093 | [Best Tariff Advice Result](dp093_best_tariff_advice_result.fluid.yaml) | One row per telco product holding per best-tariff assessment date (run when an annual or end-of-commitment advice is due, or at an adviser's request) | daily | restricted | restricted |
| DP094 | [Cancellation Journey Fairness Evidence](dp094_cancellation_journey_fairness_evidence.fluid.yaml) | One row per cancellation or withdrawal request, with the retention contact made and the outcome that followed. | daily | restricted | restricted |
| DP095 | [Device Upgrade Eligibility](dp095_device_upgrade_eligibility.fluid.yaml) | One row per telco product holding per eligibility evaluation date | daily | restricted | restricted |
| DP096 | [Dynamic Tariff Suitability Assessments](dp096_dynamic_tariff_suitability_assessments.fluid.yaml) | One row per household supply contract per assessment date per candidate time-varying tariff (dynamic, time-of-use or critical-peak) | daily | restricted | restricted |

## Paid Media and Acquisition (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP112 | [Creative Performance Weekly](dp112_creative_performance_weekly.fluid.yaml) | One row per content asset version, ad platform and ISO week, summed from the daily platform pulls and closed once the week has ended. | daily | confidential | controlled |

## Loyalty and Rewards (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP117 | [Loyalty Points Liability](dp117_loyalty_points_liability.fluid.yaml) | One row per loyalty programme and month end (period_end_date); each programme issues one points unit. | monthly | confidential | controlled |

## Customer Experience and Voice (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP122 | [Customer Experience Driver Snapshot](dp122_customer_experience_driver_snapshot.fluid.yaml) | One row per journey or touchpoint, value-tier segment, industry_code and month, with NPS answer counts by promoter, passive and detractor, CSAT and effort answer counts and rating sums, and the top driver theme. | monthly | confidential | controlled |

## Customer Value Analytics (12)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP131 | [Bill Shock Risk Score](dp131_bill_shock_risk_score.fluid.yaml) | One row per postpaid telco product holding per scoring date | daily | confidential | controlled |
| DP132 | [CVM Value Ledger](dp132_cvm_value_ledger.fluid.yaml) | One row per treatment (or the whole CVM programme against its global holdout), assignment cohort month and measurement month, with the treated and control outcomes and the incremental value net of the discounts given | monthly | confidential | controlled |
| DP133 | [Channel Acquisition Economics](dp133_channel_acquisition_economics.fluid.yaml) | One row per acquisition channel or partner, industry_code, product family and acquisition cohort month: confirmed and retained sales, acquisition cost, incremental evidence, first-year net revenue and payback, restated monthly as the cohort matures. | monthly | confidential | controlled |
| DP134 | [Churn Risk Scores](dp134_churn_risk_scores.fluid.yaml) | One row per product holding, score_date and model version: the probability that the holding exits by port-out, switch-out, account switch, cancellation request or closure within the model's horizon | daily | restricted | restricted |
| DP135 | [Customer Lifetime Value Scores](dp135_customer_lifetime_value_scores.fluid.yaml) | One row per industry customer, score_date (one per month) and model version: past 12-month net revenue, predicted net revenue, retention probability, discounted lifetime value and value tier | monthly | restricted | restricted |
| DP136 | [Customer Value Margin Monthly](dp136_customer_value_margin_monthly.fluid.yaml) | One row per industry customer and calendar month: billed revenue, bank net interest income, offer discounts, net revenue and cost-to-serve drivers in EUR, combined by the industry recipe version named in the row. | monthly | restricted | restricted |
| DP137 | [Deposit Balance Attrition Score](dp137_deposit_balance_attrition_score.fluid.yaml) | One row per savings or term-deposit holding per scoring date: probability and amount of 90-day balance outflow, rate sensitivity and uplift from a rate offer | daily | restricted | restricted |
| DP138 | [Energy Saving Advice Outcomes](dp138_energy_saving_advice_outcomes.fluid.yaml) | One row per household supply contract per energy-saving programme per measurement period, for treated and control households | monthly | restricted | restricted |
| DP139 | [Marketing Mix Model Results](dp139_marketing_mix_model_results.fluid.yaml) | One row per mix-model run (model version and run date), reporting month and model variable: a media channel, a non-media treatment or the baseline, with its KPI contribution and 90% credible bounds. | monthly | confidential | controlled |
| DP140 | [Marketing Model Performance and Fairness Monitor](dp140_marketing_model_performance_and_fairness_monitor.fluid.yaml) | One row per live churn, propensity, uplift or CLV model version per calendar monitoring month: discrimination, calibration, drift, realised uplift against a randomised holdout and outcome parity across approved analysis groups. | monthly | confidential | controlled |
| DP141 | [Media Incrementality Test Result](dp141_media_incrementality_test_result.fluid.yaml) | One row per media incrementality test (experiment_id), KPI and read-out: the incremental outcome of the tested media against a geo or holdout control, with its 90% interval and the test spend. | daily | confidential | controlled |
| DP142 | [Offer Propensity and Uplift Scores](dp142_offer_propensity_and_uplift_scores.fluid.yaml) | One row per person, offer (or retention treatment) and score_date: the probability of the target outcome if treated and if left untreated, their difference (uplift) and the uplift segment, from a model trained on randomised treated and control outcomes. | daily | restricted | restricted |

## Marketing Governance and Content (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP158 | [Audience Activation Compliance Check](dp158_audience_activation_compliance_check.fluid.yaml) | One row per audience activation to one destination (channel, ad platform, clean room or partner) | daily | confidential | controlled |
| DP159 | [Credit Marketing Compliance Record](dp159_credit_marketing_compliance_record.fluid.yaml) | One row per credit communication sent or credit offer presented to a person, with the CCD2 and MCD checks it passed | daily | restricted | restricted |
| DP160 | [Insurance Attach and Value Monitor](dp160_insurance_attach_and_value_monitor.fluid.yaml) | One row per insurance offering per linked credit or account offering per channel per calendar quarter: attach, commission, claims and cancellation outcomes | monthly | confidential | controlled |
| DP161 | [Target Market Distribution Feedback](dp161_target_market_distribution_feedback.fluid.yaml) | One row per product offering per distribution channel per calendar quarter: sales inside, outside and in the negative target market, unchecked and justified sales, complaints and early cancellations | monthly | confidential | controlled |
| DP162 | [Trust and Compliance KPI Snapshot](dp162_trust_and_compliance_kpi_snapshot.fluid.yaml) | One row per brand, industry and calendar month (snapshot_month) | monthly | confidential | controlled |

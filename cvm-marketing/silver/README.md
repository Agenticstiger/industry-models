# ADP: Aggregate data products

The `silver/` folder holds the pack's aggregate data products (ADPs). Conformed domain truth (taxonomy tier: **Domain**): operational event feeds from Redpanda joined to the SDP spines and masters, mastered per business entity, or derived with dbt. Governed Delta tables in Databricks Unity Catalog (`cvm_silver`).

47 data products. Back to the [pack](../README.md).

## Customer Identity and Consent (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP042 | [Consent and Preference Ledger](dp042_consent_and_preference_ledger.fluid.yaml) | One row per person, contact point, purpose, channel and brand per validity period of a permission, with the evidence event (or the sale, for a soft opt-in) it rests on; periods of one permission never overlap. | hourly | restricted | restricted |
| DP043 | [Household Register](dp043_household_register.fluid.yaml) | One row per resolved household over its validity period, from formation to dissolution: a regrouping opens a new household_id, while members joining or leaving update the row; membership itself is in DP044 HOUSEHOLD_ID links. | daily | restricted | restricted |
| DP044 | [Identity Graph](dp044_identity_graph.fluid.yaml) | One row per link of a resolved person to a visitor id, contact point, industry customer or household per link validity period; exactly one key column is set per row. | daily | restricted | restricted |
| DP045 | [Marketing Objection and Suppression Register](dp045_marketing_objection_and_suppression_register.fluid.yaml) | One row per suppression of a person or contact point, by reason and scope, open or ended | hourly | restricted | restricted |

## Customer Profile and Segments (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP050 | [Audience Membership Snapshot](dp050_audience_membership_snapshot.fluid.yaml) | One row per person per audience materialisation | daily | restricted | restricted |
| DP051 | [Computed Trait Values](dp051_computed_trait_values.fluid.yaml) | One row per person per trait definition per computation date | daily | restricted | restricted |
| DP052 | [Converged Household Bundle Register](dp052_converged_household_bundle_register.fluid.yaml) | One row per telco bundle of product holdings sold together to one household, at its current state (rebuilt daily; a terminated bundle is kept with its end status) | daily | restricted | restricted |
| DP053 | [Household Electrification Profile](dp053_household_electrification_profile.fluid.yaml) | One row per household per calendar month: energy devices held, commodities supplied and trailing twelve-month volumes | monthly | restricted | restricted |
| DP054 | [Primary Bank Relationship Status](dp054_primary_bank_relationship_status.fluid.yaml) | One row per bank customer per calendar month: main-account status, salary domiciliation, payment activity, direct debits, product depth and completed account switches in | monthly | restricted | restricted |
| DP055 | [Segment Membership History](dp055_segment_membership_history.fluid.yaml) | One row per person per segment per membership period | daily | restricted | restricted |
| DP056 | [Smart Meter Consumption Insight Features](dp056_smart_meter_consumption_insight_features.fluid.yaml) | One row per supply contract (holding) per calendar month: consumption features computed only at the granularity the meter-data consent allows | monthly | restricted | restricted |
| DP057 | [Transaction-Derived Life Event](dp057_transaction_derived_life_event.fluid.yaml) | One row per detected life event per bank customer (new employer, salary change, first salary after study, first rent or mortgage payment), with its detection date, month, confidence, evidence, model and permitted use | daily | restricted | restricted |
| DP058 | [Unified Customer Profile](dp058_unified_customer_profile.fluid.yaml) | One row per resolved person in the current view: persons whose Person Register status is ACTIVE, prospects included (merged, split, restricted and erased identities are left out), restated by every hourly build. | hourly | restricted | restricted |

## Digital Engagement and Interactions (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP062 | [Customer Interaction Timeline](dp062_customer_interaction_timeline.fluid.yaml) | One row per customer-facing event on a person's timeline: a digital event, an interaction, an outbound communication or a complaint. | hourly | restricted | restricted |
| DP063 | [Demand Response Event Participation](dp063_demand_response_event_participation.fluid.yaml) | One row per household per demand-response event it was invited to, or held out of by an experiment: a manual saving event or a device-controlled turn-down | daily | restricted | restricted |
| DP064 | [Web and App Sessions](dp064_web_and_app_sessions.fluid.yaml) | One row per web or app session of a visitor, from its first to its last event, with entry source, landing page, funnel steps reached and outcome. | hourly | restricted | restricted |

## Campaigns and Journeys (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP072 | [Communication Permission Audit Trail](dp072_communication_permission_audit_trail.fluid.yaml) | One row per outbound marketing communication sent, with the permission state, lawful basis and suppression checks in force at its send time. | daily | restricted | restricted |
| DP073 | [Contact History](dp073_contact_history.fluid.yaml) | One row per contact a person received in any channel (an outbound communication, an offer presented inbound or an agent prompt) or was held out from by a control arm, with its first response and the sale it led to. | daily | restricted | restricted |
| DP074 | [Contact Pressure and Fatigue](dp074_contact_pressure_and_fatigue.fluid.yaml) | One row per person, industry and snapshot_date, with marketing contacts over rolling 7-day and 30-day windows, the top channel and the next permitted contact. | daily | restricted | restricted |
| DP075 | [Home Move Retention Cases](dp075_home_move_retention_cases.fluid.yaml) | One row per home-move notice on a product holding (an energy or water move-out, a broadband relocation or another holding a move ends), from the notice to the outcome at the new address. | daily | restricted | restricted |
| DP076 | [Journey Enrolment History](dp076_journey_enrolment_history.fluid.yaml) | One row per enrolment of a person in a journey version (a re-entry is a new row): entry event, steps reached, exit reason (goal, suppression, objection, timeout) and holdout flag. | daily | restricted | restricted |
| DP077 | [Onboarding and Activation Milestones](dp077_onboarding_and_activation_milestones.fluid.yaml) | One row per product holding per activation milestone, reached or missed by its due date. | daily | restricted | restricted |
| DP078 | [Usage and Spend Alert Ledger](dp078_usage_and_spend_alert_ledger.fluid.yaml) | One row per usage, spend or roaming alert raised for a telco product holding by the charging and notification system, whether sent or withheld | streaming | confidential | controlled |

## Offers and Decisioning (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP086 | [Contract End and Renewal Cases](dp086_contract_end_and_renewal_cases.fluid.yaml) | One row per product holding per commitment end (fixed-term end, fixed-rate expiry, maturity or minimum-term end), from the notice window to the renewal, switch or lapse outcome. | daily | restricted | restricted |
| DP087 | [Early-Warning Support Triggers](dp087_early_warning_support_triggers.fluid.yaml) | One row per support trigger raised on a customer, account or holding by an arrears, missed-instalment, income-drop, usage-spike, bill-shock or self-disconnection signal, with the support action it routed to. | daily | restricted | restricted |
| DP088 | [Offer Eligibility Results](dp088_offer_eligibility_results.fluid.yaml) | One row per person, offer and eligibility evaluation, from a batch run or a real-time request, recording the rule-set version applied and the first rule that failed. | daily | restricted | restricted |
| DP089 | [Price and Discount Ledger](dp089_price_and_discount_ledger.fluid.yaml) | One row per price event applied to a product holding: a new sale, renewal, retention save, win-back, upgrade or promotion redemption. | daily | confidential | controlled |
| DP090 | [Target Market Match Check](dp090_target_market_match_check.fluid.yaml) | One row per person per product offering per check event (audience build, real-time decision or adviser proposal), with the target-market result, the failed criterion and any adviser override | streaming | restricted | restricted |
| DP091 | [Telco Contract Commitment Register](dp091_telco_contract_commitment_register.fluid.yaml) | One row per commitment period of a telco product holding, at its current state (rebuilt daily) | daily | confidential | controlled |

## Paid Media and Acquisition (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP107 | [Acquisition Funnel Journey](dp107_acquisition_funnel_journey.fluid.yaml) | One row per acquisition journey: one person or visitor pursuing one product line, from first recorded touch to sale, loss or timeout. | daily | restricted | restricted |
| DP108 | [Clean Room Collaboration Ledger](dp108_clean_room_collaboration_ledger.fluid.yaml) | One row per clean-room match, measurement or activation run with a media partner, publisher or retail media network. | daily | confidential | controlled |
| DP109 | [Lead Lifecycle and Disposition](dp109_lead_lifecycle_and_disposition.fluid.yaml) | One row per lead, holding its current qualification stage, routing and outcome. | daily | restricted | restricted |
| DP110 | [Paid Media Spend Ledger](dp110_paid_media_spend_ledger.fluid.yaml) | One row per paid media campaign, market and spend date, in EUR: the platform-reported working media and the validated partner commission charged to that campaign. | daily | confidential | controlled |
| DP111 | [Partner Commission Validation Ledger](dp111_partner_commission_validation_ledger.fluid.yaml) | One row per partner-reported sale or lead claim at its latest validation: its match to the fulfilled order or the lead, its validation outcome, the commission due and any commission clawed back. | daily | confidential | controlled |

## Loyalty and Rewards (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP116 | [Loyalty Points Ledger](dp116_loyalty_points_ledger.fluid.yaml) | One row per points transaction on a membership: earn, burn, expiry, adjustment, transfer or reversal. | daily | restricted | restricted |

## Customer Experience and Voice (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP120 | [Network Experience Episode](dp120_network_experience_episode.fluid.yaml) | One row per detected episode of poor network experience on a telco product holding | daily | confidential | controlled |
| DP121 | [Verbatim Feedback Analysis](dp121_verbatim_feedback_analysis.fluid.yaml) | One row per verbatim analysed (a survey comment, complaint text, chat or call transcript segment, AI agent conversation or review), holding its latest analysis: a re-analysis under a new model version replaces the row. | daily | restricted | restricted |

## Customer Value Analytics (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP126 | [Bank Customer Feature Snapshot](dp126_bank_customer_feature_snapshot.fluid.yaml) | One row per bank customer per weekly feature date: deposit balance and its trend, rate gap to the bank's best rate, transfers out, main-account status, card use, holdings and recent life events, with no protection data | daily | restricted | restricted |
| DP127 | [Energy Switching Risk Features](dp127_energy_switching_risk_features.fluid.yaml) | One row per energy supply contract per calendar week, keyed to the Monday of the week: the energy-specific drivers of switching away | daily | restricted | restricted |
| DP128 | [Marketing Mix Model Input Panel](dp128_marketing_mix_model_input_panel.fluid.yaml) | One row per geography, week and model variable (paid media spend, paid media exposure, organic media, non-media treatment, control or KPI), in one version of the panel built on a panel build date. | daily | confidential | controlled |
| DP129 | [Marketing Touchpoint Path](dp129_marketing_touchpoint_path.fluid.yaml) | One row per marketing touchpoint recorded on an acquisition journey, in sequence: paid click, partner click, owned message click, organic arrival, call or store contact. | daily | confidential | controlled |
| DP130 | [Telco Subscriber Feature Snapshot](dp130_telco_subscriber_feature_snapshot.fluid.yaml) | One row per telco product holding per feature date (weekly) | daily | confidential | controlled |

## Marketing Governance and Content (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP153 | [Claim Placement and Substantiation Trail](dp153_claim_placement_and_substantiation_trail.fluid.yaml) | One row per claim version used in one content asset, in one channel and one CRM or paid campaign, in one calendar month. | daily | confidential | controlled |
| DP154 | [Financial Promotion Approval Register](dp154_financial_promotion_approval_register.fluid.yaml) | One row per approved version of a marketing asset for a regulated financial product, with its governing regime, required-element result, approver, validity, channel scope and publisher | daily | confidential | controlled |
| DP155 | [Green Tariff Supply Evidence](dp155_green_tariff_supply_evidence.fluid.yaml) | One row per green or renewable tariff per claim period, setting the volume billed on the tariff against the guarantees of origin cancelled for it | daily | confidential | controlled |
| DP156 | [Marketing Regulatory Case Register](dp156_marketing_regulatory_case_register.fluid.yaml) | One row per complaint escalation, regulator inquiry or enforcement case about marketing | daily | restricted | restricted |
| DP157 | [Product Governance Target Market Register](dp157_product_governance_target_market_register.fluid.yaml) | One row per product offering per target-market version (draft, approved or superseded): the positive target market as checkable thresholds, the distribution strategy and the review date | daily | confidential | controlled |

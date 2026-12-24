# SDP: Source-aligned data products

The `bronze/` folder holds the pack's source-aligned data products (SDPs). Immutable events and mastered records as emitted by the operational systems, the master-data hub and the IoT estate (taxonomy tier: **Source**), accepted from Redpanda Kafka topics (`builds[].pattern: acquisition`, `source.kind: kafka`, continuous, at-least-once with a DLQ) and landed as governed Delta tables in Databricks Unity Catalog (`cvm_bronze`).

85 data products. Back to the [pack](../README.md).

## Customer Identity and Consent (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP033 | [Contact Point Register](dp033_contact_point_register.fluid.yaml) | One row per version of a contact point: one email address, phone number, postal address or app push token held by one person for one validity period. A new holder of the same value gets a new contact_point_id; current_version_flag marks each point's current state. | streaming | restricted | restricted |
| DP034 | [Marketing Purpose and Lawful Basis Catalogue](dp034_marketing_purpose_and_lawful_basis_catalogue.fluid.yaml) | One row per marketing processing purpose at its current version; a national variant of a purpose is a purpose of its own. | daily | internal | open |
| DP035 | [Person Register](dp035_person_register.fluid.yaml) | One row per version of a resolved person record (customers, prospects and former customers alike, including merged, split, restricted and erased persons); current_version_flag marks each person's current state. | streaming | restricted | restricted |
| DP036 | [Visitor Identifier Register](dp036_visitor_identifier_register.fluid.yaml) | One row per first-party visitor identifier (a cookie on one site, or one app installation), updated in place each time the identifier is seen again. | hourly | restricted | restricted |
| DP037 | [Consent Notice and Wording Version Register](dp037_consent_notice_and_wording_version_register.fluid.yaml) | One row per privacy notice or consent wording version per brand, language and channel, with its text hash, purpose set and validity; current_version_flag marks the live version. | daily | internal | open |
| DP038 | [Consent and Preference Event Log](dp038_consent_and_preference_event_log.fluid.yaml) | One row per consent, refusal, withdrawal, renewal or preference change captured in any channel, for one person or contact point and one purpose. | streaming | restricted | restricted |
| DP039 | [Cookie and Device Consent Record](dp039_cookie_and_device_consent_record.fluid.yaml) | One row per consent decision a visitor makes in a consent banner on one website or app, with the banner version and the decision time. | streaming | restricted | restricted |
| DP040 | [Data Subject Rights Request Register](dp040_data_subject_rights_request_register.fluid.yaml) | One row per version of a data subject request (access, rectification, erasure, restriction, portability, objection or human intervention), with its receipt, identity check, due date, completion and the destinations it reached. | streaming | restricted | restricted |
| DP041 | [Do-Not-Call Register Screening Result](dp041_do_not_call_register_screening_result.fluid.yaml) | One row per contact point screened against one national opt-out register in one screening run | daily | restricted | restricted |

## Customer Profile and Segments (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP047 | [Audience Register](dp047_audience_register.fluid.yaml) | One row per materialised audience for one activation to one destination | daily | confidential | controlled |
| DP048 | [Segment Definition Register](dp048_segment_definition_register.fluid.yaml) | One row per segment definition version and state change, as the governance workflow records it | daily | internal | open |
| DP049 | [Computed Trait Catalogue](dp049_computed_trait_catalogue.fluid.yaml) | One row per computed-trait definition version | daily | internal | open |

## Digital Engagement and Interactions (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP060 | [AI Assistant Conversation Log](dp060_ai_assistant_conversation_log.fluid.yaml) | One row per conversation in which an AI assistant interacts directly with a person, with its disclosure, offer and human handover record. | streaming | restricted | restricted |
| DP061 | [Web and App Event Stream](dp061_web_and_app_event_stream.fluid.yaml) | One row per first-party web or app event, stamped with the consent state at capture and the identity it asserted. | streaming | restricted | restricted |

## Campaigns and Journeys (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP066 | [Campaign Register](dp066_campaign_register.fluid.yaml) | One row per version of a marketing campaign (a CRM campaign, never an ad-platform campaign) as the marketing automation platform commits it; current_version_flag marks each campaign's current values. | daily | confidential | controlled |
| DP067 | [Journey Register](dp067_journey_register.fluid.yaml) | One row per committed change to a journey version (one definition of an orchestrated journey, keyed by journey_id) in the journey orchestration tool; current_version_flag marks each journey version's current state. | daily | internal | open |
| DP068 | [Outbound Communications](dp068_outbound_communications.fluid.yaml) | One row per outbound communication released to one contact point (email, SMS, push, in-app message, letter or outbound call), or stopped for it by the send-time gate, merged with the latest delivery receipt. | streaming | restricted | restricted |
| DP069 | [Treatment Register](dp069_treatment_register.fluid.yaml) | One row per version of a treatment (one variant a campaign or journey step sends, combining an offer, a creative and a channel, or a control or global-holdout arm that sends nothing) as the marketing automation platform commits it; current_version_flag marks each treatment's current values. | daily | internal | open |
| DP070 | [Communication and Offer Responses](dp070_communication_and_offer_responses.fluid.yaml) | One row per response event to a communication or a presented decision: open, click, reply, unsubscribe, offer accepted or declined, or complaint. | streaming | restricted | restricted |
| DP071 | [Contact Policy Register](dp071_contact_policy_register.fluid.yaml) | One row per version of a contact policy rule: the contact cap for one channel and purpose in one country and industry, its quiet hours and calling-time window, and whether regulated notices are exempt. | daily | confidential | controlled |

## Offers and Decisioning (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP081 | [Next Best Action Decision Log](dp081_next_best_action_decision_log.fluid.yaml) | One row per decision the decisioning engine returns for one subject (a person, an anonymous visitor or an unregistered product holding) at one moment, inbound, outbound or assisted, including no offer and support first. | streaming | restricted | restricted |
| DP082 | [Offer Catalogue](dp082_offer_catalogue.fluid.yaml) | One row per offer or promotion version as the offer and promotion catalogue commits it (offers, rewards, service actions and the no-offer entry); current_version_flag marks the current approved version. | streaming | confidential | controlled |
| DP083 | [Cancellation and Save Desk Cases](dp083_cancellation_and_save_desk_cases.fluid.yaml) | One row per save attempt on a cancellation, withdrawal, non-renewal, port-out, switch-away or close request, with the offer made and the outcome. | hourly | restricted | restricted |
| DP084 | [Decision Strategy and Rule Register](dp084_decision_strategy_and_rule_register.fluid.yaml) | One row per CDC version of a decision strategy, eligibility, arbitration or price-personalisation rule version: its logic summary, purpose, principal model, owner and approval; a version is in force from its approved_date until a later version or a RETIRED or SUSPENDED status replaces it. | daily | confidential | controlled |
| DP085 | [Personalised Price Disclosure Log](dp085_personalised_price_disclosure_log.fluid.yaml) | One row per price shown to a consumer that was personalised by automated decision-making | hourly | restricted | restricted |

## Paid Media and Acquisition (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP097 | [Lead Capture Event](dp097_lead_capture_event.fluid.yaml) | One row per lead (lead_id) as captured by an owned form, call, chat, store or partner feed, with the consent evidence captured with it. | streaming | restricted | restricted |
| DP098 | [Paid Media Campaign Register](dp098_paid_media_campaign_register.fluid.yaml) | One row per paid media campaign settings version (targeting parameters, exclusions, audiences and flight), with its validity period. | daily | confidential | controlled |
| DP099 | [Acquisition Partner Register](dp099_acquisition_partner_register.fluid.yaml) | One row per version of an acquisition partner (affiliate, publisher, comparison site, broker, intermediary, dealer or sales agency), holding its current contract and regulatory status; current_version_flag marks its current terms. | daily | confidential | controlled |
| DP100 | [Ad Platform Spend and Delivery Daily](dp100_ad_platform_spend_and_delivery_daily.fluid.yaml) | One row per ad platform, platform ad and report date, as the platform last reported it (a later pull replaces restated rows). | daily | confidential | controlled |
| DP101 | [Comparison Site Offer Listing](dp101_comparison_site_offer_listing.fluid.yaml) | One row per offering listed on a comparison site or tool, per standard search profile and observation date. | daily | internal | open |
| DP102 | [Conversion Signal Outbound Log](dp102_conversion_signal_outbound_log.fluid.yaml) | One row per conversion event sent server-to-server to one ad platform or partner (one event, one destination). | streaming | restricted | restricted |
| DP103 | [Media Plan Line Register](dp103_media_plan_line_register.fluid.yaml) | One row per media plan line (a budgeted channel, acquisition partner and flight within an approved plan), holding its current approved version. | daily | confidential | controlled |
| DP104 | [Offline Media Delivery Weekly](dp104_offline_media_delivery_weekly.fluid.yaml) | One row per offline media plan line, geography, medium, station or format and ISO week: TV rating points, radio, out-of-home and print delivery as the agency reports it. | daily | confidential | controlled |
| DP105 | [Paid Search Term Performance](dp105_paid_search_term_performance.fluid.yaml) | One row per search engine, ad group, search term, matched keyword and report date, as the engine reports it. | daily | restricted | restricted |
| DP106 | [Partner-Reported Sale](dp106_partner_reported_sale.fluid.yaml) | One row per version of a sale or lead claim a partner or affiliate network reports to the brand (each reported status change is a new version); current_version_flag marks its latest reported status. | streaming | restricted | restricted |

## Loyalty and Rewards (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP113 | [Loyalty Programme Memberships](dp113_loyalty_programme_memberships.fluid.yaml) | One row per version of a loyalty or rewards programme membership, for one member in one programme, as held by the programme platform; current_version_flag marks each membership's current values. | streaming | restricted | restricted |
| DP114 | [Referral Programme Events](dp114_referral_programme_events.fluid.yaml) | One row per referral event (invitation sent, referee signed up, referee fulfilled, reward granted, invitation expired or reversal), with the referrer's membership and the referee's person. | streaming | restricted | restricted |
| DP115 | [Reward and Partner Catalogue](dp115_reward_and_partner_catalogue.fluid.yaml) | One row per reward or partner earn rule version: the reward, its partner, its points cost or earn rate, its funding share and its validity window. | daily | confidential | controlled |

## Customer Experience and Voice (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP118 | [Survey Responses](dp118_survey_responses.fluid.yaml) | One row per survey response: one respondent answering one survey instrument once, at one moment. | streaming | restricted | restricted |
| DP119 | [Customer Reviews and Ratings](dp119_customer_reviews_and_ratings.fluid.yaml) | One row per customer review of one offering or of the brand, published on the brand's own site, its app or a third-party platform, holding its latest moderation status and response (merged on review_id). | daily | restricted | restricted |

## Customer Value Analytics (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP123 | [Experiment Register](dp123_experiment_register.fluid.yaml) | One row per version of a controlled experiment or holdout test (A/B, multivariate, geo or global holdout), as registered on the experimentation platform before launch and changed only by status. | streaming | confidential | controlled |
| DP124 | [Brand Tracker Response](dp124_brand_tracker_response.fluid.yaml) | One row per brand-tracking survey respondent, tracked brand and wave, as the research agency delivers it. | monthly | restricted | restricted |
| DP125 | [Experiment Assignments](dp125_experiment_assignments.fluid.yaml) | One row per randomisation unit assigned to an arm of a registered experiment, as the platform allocates it. | streaming | restricted | restricted |

## Marketing Governance and Content (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP143 | [Content and Creative Asset Register](dp143_content_and_creative_asset_register.fluid.yaml) | One row per content or creative asset version (copy, image, video, template or generated content) as held in the digital asset management and approval platform, at its current state: approval status, rights clearance, principal claim used and usage expiry. | hourly | internal | open |
| DP144 | [Marketing Claims Register](dp144_marketing_claims_register.fluid.yaml) | One row per marketing claim (current version) with its substantiation, as held in the claims approval workflow; earlier wordings stay in the workflow and, as used in content, in DP153. | daily | internal | open |
| DP145 | [Marketing Model and AI System Inventory](dp145_marketing_model_and_ai_system_inventory.fluid.yaml) | One row per marketing model version (churn, propensity, uplift, CLV, pricing, next best action, generative or conversational), in-house or bought, as held in the model registry and AI governance platform at its current state; ai_system_flag marks the versions that are AI systems under the AI Act. | daily | internal | open |
| DP146 | [Consumer Interface Compliance Review Register](dp146_consumer_interface_compliance_review_register.fluid.yaml) | One row per review of one consumer interface version (consent banner, sign-up, checkout, cancellation flow, app screen) | daily | internal | open |
| DP147 | [Generated Content Provenance and Labels](dp147_generated_content_provenance_and_labels.fluid.yaml) | One row per content asset version produced or materially altered by generative AI | daily | internal | open |
| DP148 | [Insurance Demands and Needs Record](dp148_insurance_demands_and_needs_record.fluid.yaml) | One row per insurance proposal per customer: the demands-and-needs statement, advice basis, linked credit product and outcome | streaming | restricted | restricted |
| DP149 | [Marketing Data Attribute Sensitivity Classification](dp149_marketing_data_attribute_sensitivity_classification.fluid.yaml) | One row per data attribute available to segments, audiences or models | monthly | internal | open |
| DP150 | [Marketing Data Sharing Agreement Register](dp150_marketing_data_sharing_agreement_register.fluid.yaml) | One row per data-sharing agreement with an external marketing recipient (ad platform, clean room, agency, processor or partner) at its current version: role, purpose, data categories, transfer basis and validity. | daily | confidential | controlled |
| DP151 | [Marketing Impact Assessment Register](dp151_marketing_impact_assessment_register.fluid.yaml) | One row per impact assessment (DPIA, legitimate-interest assessment or fundamental rights impact assessment) at its current approved version, with its balancing outcome and residual risk. | daily | confidential | controlled |
| DP152 | [Record of Marketing Processing Activities](dp152_record_of_marketing_processing_activities.fluid.yaml) | One row per marketing processing activity in the controller's Article 30 record at its current version, with its purpose, lawful basis, controller, transfers and retention. | daily | confidential | controlled |

## Industry Anchors and Reference Data (32)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP001 | [Account Information Consent and Permitted Use](dp001_account_information_consent_and_permitted_use.fluid.yaml) | One row per version of an authorised PSD2 account-information consent, with the bank's role, the provider on the other side, the last strong authentication, expiry, revocation and whether marketing use is permitted | streaming | restricted | restricted |
| DP002 | [Assisted Interaction Anchor](dp002_assisted_interaction_anchor.fluid.yaml) | One row per inbound or assisted interaction in any channel (a contact-centre call, chat, store, branch or field visit), as the industry's service platform closes it, landed once by the binding layer. | hourly | restricted | restricted |
| DP003 | [Bank Account Cash-Flow Summary](dp003_bank_account_cash_flow_summary.fluid.yaml) | One row per payment account per calendar month: inflows, salary, housing payments, outflows to other banks and platforms, fees and card spend, aggregated in the bank from posted transactions with special-category merchants removed | monthly | restricted | restricted |
| DP004 | [Bank Holding Balance and Rate Snapshot](dp004_bank_holding_balance_and_rate_snapshot.fluid.yaml) | One row per financial product holding per business date: balance, customer rate, funds-transfer price, promotional-rate flag, fixed-rate end and maturity as the bank's end-of-day positions hold them | daily | restricted | restricted |
| DP005 | [Brand and Controller Reference](dp005_brand_and_controller_reference.fluid.yaml) | One row per brand version: trading name, controlling legal entity, countries, industry_code and the consent scope it shares with sister brands, as committed in the brand and legal entity register; current_version_flag marks each brand's current values. | daily | internal | open |
| DP006 | [Calendar and Exchange Rate Reference](dp006_calendar_and_exchange_rate_reference.fluid.yaml) | One row per country, calendar day and currency: the country's ISO and marketing weeks, fiscal period, working-day and holiday flags and seasonal events for that day, with the exchange rate that converts the currency to EUR on that day. | daily | internal | open |
| DP007 | [Card Activation and Usage Status](dp007_card_activation_and_usage_status.fluid.yaml) | One row per card holding per calendar month: issue, activation, tokenisation and spend status | monthly | restricted | restricted |
| DP008 | [Channel Code List](dp008_channel_code_list.fluid.yaml) | One row per channel code version (a marketing, service or media channel in the shared code list), as committed by the reference data stewards; current_version_flag marks each code's current values. | daily | internal | open |
| DP009 | [Complaint Anchor](dp009_complaint_anchor.fluid.yaml) | One row per version of a complaint as the industry complaints system holds it (the bank's complaint log, the energy supplier's complaint cases, the telco and consumer parcel shipper complaints in the contact centre's register): the horizontal's read-only view of the industry record; current_version_flag marks each complaint's current state. | streaming | restricted | restricted |
| DP010 | [Customer Account Anchor](dp010_customer_account_anchor.fluid.yaml) | One row per version of an industry customer account (the billing or contract account of a telco, bank or energy customer, or a consumer's parcel shipper account) as the industry's book of record holds it; current_version_flag = true gives the current view. | streaming | restricted | restricted |
| DP011 | [Customer Anchor](dp011_customer_anchor.fluid.yaml) | One row per customer of one industry business (telco subscriber, bank customer, energy customer, consumer parcel shipper), current state as the industry's book of record holds it, with every change as a CDC version; current_version_flag marks the current state. | streaming | restricted | restricted |
| DP012 | [Customer Protection Signal Anchor](dp012_customer_protection_signal_anchor.fluid.yaml) | One row per customer and protection signal type per change, as each industry's protection register holds it, reduced to a flag; current_version_flag marks each signal's current state. | streaming | restricted | restricted |
| DP013 | [Device Model Reference](dp013_device_model_reference.fluid.yaml) | One row per device model entry in the operator device catalogue, one type allocation code (TAC) each, at its latest catalogue state: maker, release date, network capability and software support end date. | daily | internal | open |
| DP014 | [Device and SIM Holding](dp014_device_and_sim_holding.fluid.yaml) | One row per device or SIM attached to a telco product holding, one current version per holding as committed in the device and SIM inventory. | streaming | confidential | controlled |
| DP015 | [Energy Consumption Daily Anchor](dp015_energy_consumption_daily_anchor.fluid.yaml) | One row per supplied metering point per local calendar day, only for points whose meter-data consent covers a CVM purpose | daily | restricted | restricted |
| DP016 | [Energy Device Holdings Anchor](dp016_energy_device_holdings_anchor.fluid.yaml) | One row per version of the record of an energy device the group sold, installed, leases or controls at a customer site; current_version_flag marks the current version | streaming | restricted | restricted |
| DP017 | [Geography Reference](dp017_geography_reference.fluid.yaml) | One row per geographic unit (country, NUTS 1, 2 or 3 region, local administrative unit or postcode area) per classification version; current_version_flag marks the version in force today. | monthly | public | open |
| DP018 | [Guarantee of Origin Cancellations Anchor](dp018_guarantee_of_origin_cancellations_anchor.fluid.yaml) | One row per guarantee-of-origin cancellation transaction made for retail supply, as the certificate ledger holds it | daily | confidential | controlled |
| DP019 | [Home Energy Services Quotes and Orders](dp019_home_energy_services_quotes_and_orders.fluid.yaml) | One row per version of a quote for a heat pump, solar PV, battery, EV charger or smart thermostat, from lead to installation or loss; current_version_flag marks the current version | streaming | restricted | restricted |
| DP020 | [Investor Suitability and Knowledge Profile](dp020_investor_suitability_and_knowledge_profile.fluid.yaml) | One row per customer per suitability or appropriateness assessment version, as the advice system holds it | daily | restricted | restricted |
| DP021 | [Order and Holding Change Events Anchor](dp021_order_and_holding_change_events_anchor.fluid.yaml) | One row per status event of an application or order on a product holding (new, add-on, upgrade, downgrade, migration or renewal), as the industry's ordering or origination system records it; cancellations live in DP029. | hourly | restricted | restricted |
| DP022 | [Partner Content Entitlement](dp022_partner_content_entitlement.fluid.yaml) | One row per version of a partner content entitlement attached to a telco product holding, as committed in the telco entitlement platform. | daily | restricted | restricted |
| DP023 | [Pre-approved Credit Boundary](dp023_pre_approved_credit_boundary.fluid.yaml) | One row per customer per credit product offering per assessment date: whether credit risk pre-screens it as offerable, and the maximum amount, APR and term marketing may show. | daily | restricted | restricted |
| DP024 | [Prepaid Top-up Event](dp024_prepaid_top_up_event.fluid.yaml) | One row per prepaid top-up or bundle purchase on a line, as the prepay balance system records it. | streaming | confidential | controlled |
| DP025 | [Product Holding Anchor](dp025_product_holding_anchor.fluid.yaml) | One row per version of a product a customer holds (line, account, card, loan, mortgage, investment portfolio, policy, subscription or supply contract), as the industry's book of record holds it; current_version_flag marks each holding's current view. | streaming | restricted | restricted |
| DP026 | [Product Offering Anchor](dp026_product_offering_anchor.fluid.yaml) | One row per sellable product offering version in an industry catalogue (a tariff, plan, bundle, device, account, card, loan or policy product), per change the book of record commits to it; current_version_flag marks each offering's current record. | streaming | internal | open |
| DP027 | [Product Offering Price History](dp027_product_offering_price_history.fluid.yaml) | One row per product offering, sales channel and price validity period: the list price, any promotional price, the unit price and the headline rate in euro, as the industry catalogue held them; a superseded period is closed, never edited. | daily | confidential | controlled |
| DP028 | [Subscriber Network Experience Daily Summary](dp028_subscriber_network_experience_daily_summary.fluid.yaml) | One row per telco product holding per experience date | daily | restricted | restricted |
| DP029 | [Switching, Porting and Cancellation Anchor](dp029_switching_porting_and_cancellation_anchor.fluid.yaml) | One row per status event (requested, acknowledged, validated, confirmed, rejected, cancelled, completed or failed) of a switching, porting, cancellation, withdrawal or home-move request on a product holding, as the industry's book of record or market hub reports it. | hourly | confidential | controlled |
| DP030 | [Telco Allowance Balance Snapshot](dp030_telco_allowance_balance_snapshot.fluid.yaml) | One row per telco product holding per allowance bucket per snapshot date | daily | restricted | restricted |
| DP031 | [Telco Usage Daily Summary](dp031_telco_usage_daily_summary.fluid.yaml) | One row per telco product holding per usage date | daily | restricted | restricted |
| DP032 | [Usage, Billing and Revenue Anchor](dp032_usage_billing_and_revenue_anchor.fluid.yaml) | One row per product holding per billing or statement period: the revenue billed or charged on it net of VAT and its main usage, as the industry's billing or posting system closed the period; a rebill restates the row. | daily | restricted | restricted |

# ADP: Aggregate data products

The `silver/` folder holds the pack's aggregate data products (ADPs). Conformed domain truth (taxonomy tier: **Domain**): operational event feeds from Redpanda joined to the SDP spines and masters, mastered per business entity, or derived with dbt. Governed Delta tables in Databricks Unity Catalog (`tc_silver`).

150 data products. Back to the [pack](../README.md).

## Customer and Party (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP015 | [Business Customer Group Hierarchy](dp015_business_customer_group_hierarchy.fluid.yaml) | One row per business organisation and each of its ancestor organisations in its corporate group, the organisation itself at depth 0 (closure table), at the current state of the links. | daily | restricted | restricted |
| DP016 | [Customer Account Hierarchy](dp016_customer_account_hierarchy.fluid.yaml) | One row per account in a customer account hierarchy (an account with a parent or a child in DP001) and each of its ancestors, the account itself at depth 0 (a closure table), at the current state of the parent links; stand-alone accounts are left out. | daily | restricted | restricted |
| DP017 | [Customer Protection Signal Register](dp017_customer_protection_signal_register.fluid.yaml) | One row per customer and protection signal type at its current state, holding one flag with its validity and review dates; the signal is the CVM horizontal's protection signal type, never the health, debt or amount behind it. | daily | restricted | restricted |
| DP018 | [Duplicate Party Candidate Pairs](dp018_duplicate_party_candidate_pairs.fluid.yaml) | One row per candidate duplicate pair of parties found by a matching run, at its current stewardship status, with its score and the merge decision that resolved it, if any. | hourly | restricted | restricted |
| DP019 | [Social Tariff Enrolment Register](dp019_social_tariff_enrolment_register.fluid.yaml) | One row per social tariff application a customer makes for a line, carried from the application to the end of the enrolment at its current status. | hourly | restricted | restricted |
| DP020 | [Subscriber Identity Registration Record](dp020_subscriber_identity_registration_record.fluid.yaml) | One row per number assignment under a national SIM-registration law: the registered subscriber, the verification behind it and its deletion date. | daily | restricted | restricted |

## Product Catalogue, Content and Offers (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP041 | [Content Rights Availability Check](dp041_content_rights_availability_check.fluid.yaml) | One row per content asset, territory (member state), platform scope and check date, aggregated nightly from the publication log and the rights register. | daily | confidential | controlled |
| DP042 | [Content Viewing Daily Aggregate](dp042_content_viewing_daily_aggregate.fluid.yaml) | One row per content asset, member state, viewing mode and viewing date, aggregated from the session events | daily | confidential | controlled |

## Sales, Channels and Orders (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP059 | [Dealer Commission Ledger](dp059_dealer_commission_ledger.fluid.yaml) | One row per commission or clawback line: one qualifying sales event or reversal for one dealer under one commission rule, with its calculation, validation and payment status. | daily | restricted | restricted |
| DP060 | [Home Move Register](dp060_home_move_register.fluid.yaml) | One row per home move request of a household's fixed services, from request to outcome, as the moves process records it. | daily | restricted | restricted |
| DP063 | [Dealer Sales Quality Weekly](dp063_dealer_sales_quality_weekly.fluid.yaml) | One row per outlet, and per sales user, per week: sales-quality indicators (withdrawals, early disconnections, unpaid first bills, unauthorised-order disputes, shared premises, fraud cases) and commission earned and clawed back; indicators only, no anomaly score. | daily | restricted | restricted |

## Subscriptions, Numbers and SIMs (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP086 | [Base Movement Ledger](dp086_base_movement_ledger.fluid.yaml) | One row per movement of a subscription into, within or out of the base: gross add, port-in, migration, upgrade or downgrade, recontract, ownership transfer, churn, port-out or reactivation, dated by the day it counts. | daily | restricted | restricted |
| DP087 | [Best Tariff Advice](dp087_best_tariff_advice.fluid.yaml) | One row per subscription per advice run (end-of-commitment, annual or on request): the cost of the current plan against the cheapest eligible current offer for the same usage. | daily | restricted | restricted |
| DP088 | [Number Quarantine Compliance Record](dp088_number_quarantine_compliance_record.fluid.yaml) | One row per release of a number from a line (cease, port-out return, prepaid expiry, withdrawal), tracking the port window, the national quarantine and the next assignment | daily | restricted | restricted |
| DP089 | [Porting Performance and Compensation Record](dp089_porting_performance_and_compensation_record.fluid.yaml) | One row per port request that reached a final state (completed, failed, cancelled or reversed) after a port date was agreed, with its timeliness against that date and any compensation due and paid; ports refused or withdrawn before a date was agreed have no timeliness and are not held. | daily | confidential | controlled |
| DP090 | [Subscription Daily Snapshot](dp090_subscription_daily_snapshot.fluid.yaml) | One row per subscription per snapshot date (end of day), with lifecycle status, offering, payment mode, barring, commitment position, SIM form, financed device, effective recurring price after discounts and the next promotion roll-off date. | daily | restricted | restricted |
| DP510 | [Contract Change and Price Rise Register](dp510_contract_change_and_price_rise_register.fluid.yaml) | One row per subscription and contract change event (price rise, allowance change or term change): old and new terms, basis (fixed amount or index), the notice that carried it, effective date, exit-window end and any exit taken. | daily | restricted | restricted |

## Usage, Mediation and Charging (13)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP113 | [Allowance and Balance Daily Snapshot](dp113_allowance_and_balance_daily_snapshot.fluid.yaml) | One row per balance or allowance bucket per snapshot date, as the bucket stood at the close of that day | daily | restricted | restricted |
| DP114 | [Carrier Billing Monthly Spend Position](dp114_carrier_billing_monthly_spend_position.fluid.yaml) | One row per mobile subscription per calendar month with carrier-billed activity | monthly | restricted | restricted |
| DP115 | [Cell Usage Daily Aggregate](dp115_cell_usage_daily_aggregate.fluid.yaml) | One row per radio cell per usage date, with counts below the anonymity threshold withheld. | daily | confidential | controlled |
| DP116 | [Out-of-Bundle and Third-Party Spend Daily](dp116_out_of_bundle_and_third_party_spend_daily.fluid.yaml) | One row per subscription, charge date and charge category | daily | restricted | restricted |
| DP117 | [Pooled Allowance Daily Consumption](dp117_pooled_allowance_daily_consumption.fluid.yaml) | One row per pooled allowance bucket of a shared pool per usage date, as the bucket stood at the close of that day. | daily | restricted | restricted |
| DP118 | [Prepaid Balance Liability Ledger](dp118_prepaid_balance_liability_ledger.fluid.yaml) | One row per legal entity, balance type and posting date | daily | confidential | controlled |
| DP119 | [Real-time Charging Performance Hourly](dp119_real_time_charging_performance_hourly.fluid.yaml) | One row per charging function instance, service context and hour. | hourly | confidential | controlled |
| DP120 | [Roaming Fair Use Position](dp120_roaming_fair_use_position.fluid.yaml) | One row per subscription per assessment date, over the rolling observation window of at least four months | daily | restricted | restricted |
| DP121 | [Roaming Usage Daily by Subscription and Country](dp121_roaming_usage_daily_by_subscription_and_country.fluid.yaml) | One row per subscription, visited country and usage date | daily | restricted | restricted |
| DP122 | [Subscription Usage Daily Summary](dp122_subscription_usage_daily_summary.fluid.yaml) | One row per subscription per usage date | daily | restricted | restricted |
| DP123 | [Usage Completeness Balance Daily](dp123_usage_completeness_balance_daily.fluid.yaml) | One row per source node, record type and usage date, with the records mediation loaded and where each one went: non-chargeable, routed to wholesale, rated, in suspense, written off, or unaccounted for. | daily | internal | open |
| DP124 | [Usage Suspense and Recycling Ledger](dp124_usage_suspense_and_recycling_ledger.fluid.yaml) | One row per usage record held in error by mediation or rating, from rejection through each recycling attempt to its resolution as rated, corrected, written off, non-chargeable or still open. | hourly | confidential | controlled |
| DP125 | [Usage Threshold Crossing Events](dp125_usage_threshold_crossing_events.fluid.yaml) | One row per threshold an own retail line crossed (allowance, spending limit, roaming volume or spend, roaming country entry or fair use), with the notice and cut-off it required. | hourly | restricted | restricted |

## Billing, Revenue and Collections (11)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP150 | [Accounts Receivable Open Item Ledger](dp150_accounts_receivable_open_item_ledger.fluid.yaml) | One row per receivable item on a customer account (bill, credit note, instalment due, deposit held, unapplied payment, adjustment, write-off, recovery), with original and open amount as at the daily load, conformed across billing, payments and device credit. | daily | restricted | restricted |
| DP151 | [Billing to Ledger Reconciliation](dp151_billing_to_ledger_reconciliation.fluid.yaml) | One row per legal entity, fiscal period, GL account and source run (bill run, payment batch, revenue run), comparing subledger totals with ledger postings. | daily | confidential | controlled |
| DP152 | [Capitalised Contract Cost Register](dp152_capitalised_contract_cost_register.fluid.yaml) | One row per capitalised contract cost asset (dealer or sales commission, cost to fulfil) per revenue contract, with amortisation to date, stated at each snapshot date. | daily | confidential | controlled |
| DP153 | [Customer Account Balance Daily Snapshot](dp153_customer_account_balance_daily_snapshot.fluid.yaml) | One row per customer account per snapshot date, with total balance, ageing buckets, disputed, arranged and unapplied amounts, device credit owed and collections status. | daily | restricted | restricted |
| DP154 | [Customer Credit Profile](dp154_customer_credit_profile.fluid.yaml) | One row per customer, product offering and assessment date: credit class, limits and deposits from the latest vetting decisions, and the pre-approval boundary for that offering (offerable, maximum financed amount, maximum term, boundary validity). | daily | restricted | restricted |
| DP155 | [IFRS 15 Performance Obligation Register](dp155_ifrs_15_performance_obligation_register.fluid.yaml) | One row per performance obligation of an IFRS 15 revenue contract (handset, monthly service, installation, CPE, content or material right), with its stand-alone selling price and its allocated transaction price. | daily | restricted | restricted |
| DP156 | [IFRS 15 Revenue Schedule](dp156_ifrs_15_revenue_schedule.fluid.yaml) | One row per performance obligation per accounting month, with revenue recognised, amount billed, the resulting contract asset or contract liability and any financing income. | monthly | confidential | controlled |
| DP157 | [Inter-company Billing Ledger](dp157_inter_company_billing_ledger.fluid.yaml) | One row per inter-company charge between the operator's legal entities (network capacity, traffic on the sister network, shared services, brand and IT fees), matched on both sides. | daily | confidential | controlled |
| DP159 | [Statutory Compensation Ledger](dp159_statutory_compensation_ledger.fluid.yaml) | One row per compensation entitlement arising under a statutory or regulator-backed scheme, at its status on the build date | daily | restricted | restricted |
| DP160 | [Subscription Billed Revenue by Bill Period](dp160_subscription_billed_revenue_by_bill_period.fluid.yaml) | One row per subscription per billing period, with revenue billed on it net of VAT by charge type, instalments shown apart | daily | restricted | restricted |
| DP512 | [Postpaid Credit Exposure Daily](dp512_postpaid_credit_exposure_daily.fluid.yaml) | One row per customer account per day: open receivables, unbilled rated charges, financed device balance, deposit held, credit limit and headroom. | daily | restricted | restricted |

## Revenue Assurance and Fraud (16)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP179 | [Charging to Billing Reconciliation](dp179_charging_to_billing_reconciliation.fluid.yaml) | One row per customer account and bill cycle end, comparing rated and expected charges with the charges invoiced | daily | restricted | restricted |
| DP180 | [Fraud Loss and Recovery Ledger](dp180_fraud_loss_and_recovery_ledger.fluid.yaml) | One row per loss, write-off, withheld payment, recovery or customer credit posted against a fraud case | daily | confidential | controlled |
| DP181 | [Identity Reuse and Velocity Signals](dp181_identity_reuse_and_velocity_signals.fluid.yaml) | One row per party and signal date, counting the other parties and applications that share its identity attributes over the last 30 and 90 days | daily | restricted | restricted |
| DP183 | [International Destination Traffic Hourly](dp183_international_destination_traffic_hourly.fluid.yaml) | One row per destination number range, originating segment, outbound carrier and hour | hourly | confidential | controlled |
| DP184 | [Number Block and Revenue Withholding Register](dp184_number_block_and_revenue_withholding_register.fluid.yaml) | One row per block order on a high-risk number range, with the interconnection revenue withheld under it and later released | daily | confidential | controlled |
| DP185 | [Provisioning to Billing Reconciliation](dp185_provisioning_to_billing_reconciliation.fluid.yaml) | One row per subscription or provisioned network profile per reconciliation date, comparing order, installed base, service inventory, network and billing states | daily | restricted | restricted |
| DP186 | [Revenue Assurance Control Run Log](dp186_revenue_assurance_control_run_log.fluid.yaml) | One row per execution of a revenue assurance control over a period | daily | confidential | controlled |
| DP187 | [Revenue Leakage Case Register](dp187_revenue_leakage_case_register.fluid.yaml) | One row per revenue leakage case raised from a control exception, at its latest state | daily | confidential | controlled |
| DP188 | [Roaming Record Completeness Reconciliation](dp188_roaming_record_completeness_reconciliation.fluid.yaml) | One row per roaming partner network, direction and settlement month, comparing NRTRDE, TAP and rated roaming record counts and the TAP charge | daily | confidential | controlled |
| DP189 | [SIM-Box Suspect Register](dp189_sim_box_suspect_register.fluid.yaml) | One row per subscription flagged as a suspected SIM-box or SIM-farm line, per detection, carrying the latest disposition | streaming | restricted | restricted |
| DP190 | [Scam Traffic Blocking Daily Summary](dp190_scam_traffic_blocking_daily_summary.fluid.yaml) | One row per legal entity, day, channel (voice or SMS), ingress partner, verdict and reason | daily | confidential | controlled |
| DP191 | [Subscription Three-Way Match Position](dp191_subscription_three_way_match_position.fluid.yaml) | One row per subscription, or per unmatched network profile, per reconciliation date, matching product inventory, network subscriber data and billing | daily | restricted | restricted |
| DP192 | [Subscription Traffic Risk Profile Hourly](dp192_subscription_traffic_risk_profile_hourly.fluid.yaml) | One row per subscription and hour with the traffic features that fraud rules and models read | hourly | restricted | restricted |
| DP193 | [Usage Completeness Reconciliation](dp193_usage_completeness_reconciliation.fluid.yaml) | One row per network element, usage record type and usage date, comparing the records the element reported with those mediation accepted, rejected and passed to rating, at the daily grain of the Usage Completeness Balance (DP123) | daily | confidential | controlled |
| DP514 | [New Connection Early-Life Outcome](dp514_new_connection_early_life_outcome.fluid.yaml) | One row per new subscription (gross add or port-in) and activation date, with its 30, 90 and 180-day outcomes | daily | restricted | restricted |
| DP515 | [Prepaid Top-up and Balance Reconciliation](dp515_prepaid_top_up_and_balance_reconciliation.fluid.yaml) | One row per legal entity, sales channel and day: top-up value paid and settled, balance credited, vouchers redeemed and unredeemed, with the differences | daily | confidential | controlled |

## Service Fulfilment, Inventory and Field Work (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP218 | [Home Connection Journey](dp218_home_connection_journey.fluid.yaml) | One row per new home connection (new broadband or TV installation) journey, from the product order to the end of its first 90 days in service | daily | restricted | restricted |
| DP219 | [Order Fallout Case Register](dp219_order_fallout_case_register.fluid.yaml) | One row per fallout case raised when a product order, service order or activation task leaves straight-through processing for manual handling, from detection to resolution | hourly | internal | open |
| DP220 | [Order-to-Activate Journey](dp220_order_to_activate_journey.fluid.yaml) | One row per product order item that needs a service delivered, from order capture to active service or cancellation, with its main service order and specification | hourly | internal | open |
| DP221 | [Premises Serviceability Profile](dp221_premises_serviceability_profile.fluid.yaml) | One row per premises and fixed access technology per daily profile date, holding its serviceability, connection status and install requirements as at that date | daily | internal | open |
| DP222 | [Service Resource Dependency Map](dp222_service_resource_dependency_map.fluid.yaml) | One row per link between a service instance and a network resource that supports it, directly or through supporting services, with its validity | daily | restricted | restricted |
| DP223 | [Service and Resource Inventory Discrepancies](dp223_service_and_resource_inventory_discrepancies.fluid.yaml) | One row per discrepancy found between service inventory, resource inventory and network discovery, per reconciliation run date, with its resolution state on that date | daily | restricted | restricted |
| DP224 | [Work Order Outcome Ledger](dp224_work_order_outcome_ledger.fluid.yaml) | One row per closed field work order, with its service order, its first-visit outcome and its 30-day repeat window | daily | confidential | controlled |

## Network Resources and Topology (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP250 | [Cell Parameter Consistency Audit](dp250_cell_parameter_consistency_audit.fluid.yaml) | One row per cell, audited parameter and audit date, comparing the live value in the network with the engineering baseline for that cell's profile. | daily | internal | open |
| DP251 | [Inventory Reconciliation Discrepancies](dp251_inventory_reconciliation_discrepancies.fluid.yaml) | One row per discrepancy between the network inventory and live discovery, from detection to resolution | daily | internal | open |
| DP252 | [Network Topology Link Register](dp252_network_topology_link_register.fluid.yaml) | One row per link between two resource termination points in one network layer, at its current state | daily | restricted | restricted |
| DP253 | [Operator Site Tenancy Reconciliation](dp253_operator_site_tenancy_reconciliation.fluid.yaml) | One row per radio site and Telco Towers tenancy link on each reconciliation date, comparing the operator's installed equipment with the tower company's survey and the tenancy entitlement. | monthly | confidential | controlled |
| DP254 | [Optical Distribution Network Path Register](dp254_optical_distribution_network_path_register.fluid.yaml) | One row per optical path from an OLT PON port through splitters to a premises drop, at its current state | daily | internal | open |
| DP255 | [Premises Technology Availability](dp255_premises_technology_availability.fluid.yaml) | One row per premises, broadband technology and network owner per month-end as-of date | monthly | internal | open |
| DP256 | [Shared Risk Group Membership](dp256_shared_risk_group_membership.fluid.yaml) | One row per topology link and shared risk element (duct, cable section, building, crossing or power feed) it depends on, at its current state. | daily | restricted | restricted |
| DP257 | [Site Backhaul Connectivity](dp257_site_backhaul_connectivity.fluid.yaml) | One row per radio site per week, with its primary backhaul connection, its medium, its provisioned capacity and its busy-hour load. | daily | internal | open |
| DP520 | [Cell Service Area Footprint](dp520_cell_service_area_footprint.fluid.yaml) | One row per cell and planning area it serves as best or candidate server, per footprint version | monthly | internal | open |

## Network Operations and Assurance (20)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP281 | [Cell Hourly Radio KPI](dp281_cell_hourly_radio_kpi.fluid.yaml) | One row per cell per hour of radio KPIs computed from performance counters | hourly | internal | open |
| DP282 | [Cell Unavailability Episodes](dp282_cell_unavailability_episodes.fluid.yaml) | One row per episode of a cell being down, sleeping through a fault or severely degraded, from detection to restoration, excluding intentional energy-saving sleep | hourly | internal | open |
| DP283 | [Change Outcome and Incident Attribution](dp283_change_outcome_and_incident_attribution.fluid.yaml) | One row per implemented network change, with its outcome and the incidents attributed to it within the attribution window | daily | confidential | controlled |
| DP284 | [Core Network Function Hourly KPI](dp284_core_network_function_hourly_kpi.fluid.yaml) | One row per core network function instance per clock hour | hourly | internal | open |
| DP285 | [Home Broadband and Wi-Fi Experience Daily](dp285_home_broadband_and_wi_fi_experience_daily.fluid.yaml) | One row per fixed broadband subscription per day | daily | restricted | restricted |
| DP286 | [KPI Anomaly and Threshold Events](dp286_kpi_anomaly_and_threshold_events.fluid.yaml) | One row per threshold crossing or detected anomaly on a KPI series of one cell, core function or resource, from its start to its end | hourly | internal | controlled |
| DP287 | [Network Alarm Lifecycle](dp287_network_alarm_lifecycle.fluid.yaml) | One row per alarm instance, pairing its raise, acknowledge and clear notifications, at its current state | streaming | internal | controlled |
| DP288 | [Network Incident Customer Impact](dp288_network_incident_customer_impact.fluid.yaml) | One row per network incident and affected subscription, from the service-to-resource trace, with that line's own impact start and restoration | streaming | restricted | restricted |
| DP289 | [Network Incident Daily Impact](dp289_network_incident_daily_impact.fluid.yaml) | One row per network incident, service line, member state and calendar day, with users affected and user-hours lost | daily | confidential | controlled |
| DP291 | [Network Incident Timeline and Cause](dp291_network_incident_timeline_and_cause.fluid.yaml) | One row per restored network incident with its detect, acknowledge, diagnose and restore times, causes and links to changes, works and third parties | daily | internal | controlled |
| DP292 | [Network Slice Hourly KPI](dp292_network_slice_hourly_kpi.fluid.yaml) | One row per network slice instance per clock hour of measured slice performance | hourly | internal | open |
| DP293 | [PON Fault Localisation Events](dp293_pon_fault_localisation_events.fluid.yaml) | One row per optical fault detected on a PON tree, from detection to clearance | streaming | internal | controlled |
| DP294 | [Passive Site Outage Attribution](dp294_passive_site_outage_attribution.fluid.yaml) | One row per Telco Towers site outage and operator radio site it hit, with the operator's network incident, cells and lines affected and the attributed cause. | daily | confidential | controlled |
| DP295 | [Service Availability Daily](dp295_service_availability_daily.fluid.yaml) | One row per service instance per day, with scheduled, unavailable, degraded and excluded minutes | daily | confidential | controlled |
| DP296 | [Speed Shortfall Episodes](dp296_speed_shortfall_episodes.fluid.yaml) | One row per episode in which a fixed line's measured speed stays below its contracted minimum or normally available speed | daily | restricted | restricted |
| DP297 | [Subscriber Mobile Experience Daily](dp297_subscriber_mobile_experience_daily.fluid.yaml) | One row per mobile subscription per day of network experience, aggregated from session records with location reduced to a postcode area | daily | restricted | restricted |
| DP298 | [Transport Link Utilisation Hourly](dp298_transport_link_utilisation_hourly.fluid.yaml) | One row per topology link per hour | hourly | internal | open |
| DP299 | [Trouble Ticket Repair Clock](dp299_trouble_ticket_repair_clock.fluid.yaml) | One row per resolved fault or degradation ticket on a customer line, with elapsed, paused and net repair time and the days of total service loss | daily | restricted | restricted |
| DP300 | [Voice over LTE and NR Quality Hourly](dp300_voice_over_lte_and_nr_quality_hourly.fluid.yaml) | One row per cell, voice technology and clock hour of packet voice (VoLTE, VoNR) and legacy circuit voice quality | hourly | internal | open |
| DP521 | [TV Service Experience Daily](dp521_tv_service_experience_daily.fluid.yaml) | One row per TV subscription per day: set-top box playback failures, rebuffering, channel-change failures and outage seconds, with the network incident each outage falls inside | daily | restricted | restricted |

## Network Planning, Spectrum and Investment (15)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP328 | [Capital Project Position Monthly](dp328_capital_project_position_monthly.fluid.yaml) | One row per capital project per month end | monthly | confidential | controlled |
| DP329 | [Cell Busy Hour Capacity Daily](dp329_cell_busy_hour_capacity_daily.fluid.yaml) | One row per cell per day, with busy-hour load and congestion measures | daily | internal | open |
| DP330 | [Copper Migration Case Register](dp330_copper_migration_case_register.fluid.yaml) | One row per copper or coax access line in a switch-off area, from first customer notice to migration or cease, rebuilt each day as at status_as_of_date | daily | restricted | restricted |
| DP331 | [Copper Switch-off Area Plan](dp331_copper_switch_off_area_plan.fluid.yaml) | One row per copper switch-off area with its current plan, notifications, dates and state, rebuilt each day as at plan_as_of_date | daily | confidential | controlled |
| DP332 | [Coverage Verification by Grid Tile](dp332_coverage_verification_by_grid_tile.fluid.yaml) | One row per 100 m grid tile, radio technology and calendar quarter, comparing predicted coverage with measured samples | monthly | internal | open |
| DP333 | [Fixed Wireless Access Cell Capacity Weekly](dp333_fixed_wireless_access_cell_capacity_weekly.fluid.yaml) | One row per cell per week, for cells that serve fixed wireless access | daily | internal | open |
| DP336 | [Network Energy Consumption Monthly](dp336_network_energy_consumption_monthly.fluid.yaml) | One row per network site or facility, energy carrier and month | monthly | confidential | controlled |
| DP337 | [Network Equipment End-of-Life and Swap Plan](dp337_network_equipment_end_of_life_and_swap_plan.fluid.yaml) | One row per installed network element in each lifecycle review or swap programme, as planned at the review date | daily | confidential | controlled |
| DP338 | [Network GHG Emissions Ledger](dp338_network_ghg_emissions_ledger.fluid.yaml) | One row per legal entity, network layer, emission source, scope, Scope 2 method and calendar month of network operation | monthly | internal | open |
| DP340 | [Network Sharing Settlement Monthly](dp340_network_sharing_settlement_monthly.fluid.yaml) | One row per network sharing agreement per month, as settled for that month | monthly | confidential | controlled |
| DP341 | [Planning Area Market Baseline](dp341_planning_area_market_baseline.fluid.yaml) | One row per planning area per calendar month | monthly | confidential | controlled |
| DP342 | [Network Site Energy Daily](dp342_network_site_energy_daily.fluid.yaml) | One row per technical site of any type (radio site, exchange, point of presence, data centre, edge site) per calendar day, with metered, allocated or estimated site energy, equipment energy where metered, traffic carried and energy-saving activity | daily | internal | open |
| DP343 | [Site Energy Tenancy Reconciliation](dp343_site_energy_tenancy_reconciliation.fluid.yaml) | One row per towerco-hosted radio site and settlement month: the towerco's metered or allocated energy and recharge for the operator's tenancy against the operator's own measured equipment energy | monthly | confidential | controlled |
| DP344 | [Spectrum Utilisation by Band Monthly](dp344_spectrum_utilisation_by_band_monthly.fluid.yaml) | One row per spectrum licence, planning region and month | monthly | confidential | controlled |
| DP345 | [Subsidised Premises Delivery](dp345_subsidised_premises_delivery.fluid.yaml) | One row per premises in scope of a public funding agreement, as at the as-of date | daily | internal | open |

## Wholesale, Interconnect and Roaming (12)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP378 | [Hosted Partner Usage Daily](dp378_hosted_partner_usage_daily.fluid.yaml) | One row per hosted partner (MVNO or national roaming guest), hosting agreement and usage date: the guest's active SIM base, the voice, SMS and data its subscribers carried on the operator's network, the data they used abroad on the operator's roaming deals, and the day's hosting charges at the agreement's rates. | daily | confidential | controlled |
| DP379 | [Interconnect Traffic Daily Aggregate](dp379_interconnect_traffic_daily_aggregate.fluid.yaml) | One row per partner, trunk group, interconnect direction, interconnect service, rate zone, calling-number origin class and call date, aggregated from interconnect call and message records and rated at the agreed rate. | daily | confidential | controlled |
| DP380 | [Outbound Roaming Near-Real-Time Exposure](dp380_outbound_roaming_near_real_time_exposure.fluid.yaml) | One row per outbound roaming subscription, visited partner network and roaming episode, updated as NRTRDE files arrive, with accumulated usage valued at the partner's tariff. | streaming | restricted | restricted |
| DP381 | [Partner Invoice Verification Result](dp381_partner_invoice_verification_result.fluid.yaml) | One row per partner invoice and charge stream verified against the operator's own traffic, with the variance and the decision taken. | daily | confidential | controlled |
| DP382 | [Partner Settlement Ledger](dp382_partner_settlement_ledger.fluid.yaml) | One row per partner agreement, charge stream, direction and accounting month, holding usage value, invoiced, accrued, netted, paid and disputed amounts. | monthly | confidential | controlled |
| DP383 | [Roaming Discount Settlement Position](dp383_roaming_discount_settlement_position.fluid.yaml) | One row per discount agreement, direction and discount period at each monthly estimation run, from estimate to final, with traffic at IOT, discounted value and commitment attainment. | monthly | confidential | controlled |
| DP384 | [Roaming Usage Daily Aggregate](dp384_roaming_usage_daily_aggregate.fluid.yaml) | One row per partner network, roaming agreement, direction, roaming service, roaming zone and event date, aggregated from TAP and BCE records, with charges in the settlement currency and in EUR and the value re-rated at the Inter-Operator Tariff. | daily | confidential | controlled |
| DP385 | [Wholesale Access Line Base Monthly](dp385_wholesale_access_line_base_monthly.fluid.yaml) | One row per access seeker (or the own retail arm), wholesale product, line technology, exchange site and month, with lines in service at month end and the provides, ceases and copper migrations completed in the month. | monthly | confidential | controlled |
| DP386 | [Wholesale Access Service Level Measurements](dp386_wholesale_access_service_level_measurements.fluid.yaml) | One row per wholesale order or fault and SLA metric, holding the measured time against target, pauses, breach and the SLG compensation due. | daily | confidential | controlled |
| DP529 | [A2P Messaging Traffic Daily](dp529_a2p_messaging_traffic_daily.fluid.yaml) | One row per messaging partner (aggregator or carrier), agreement, sender type and day: A2P messages submitted, delivered and blocked, rate applied and revenue. | daily | confidential | controlled |
| DP530 | [Outbound Roaming Steering Daily](dp530_outbound_roaming_steering_daily.fluid.yaml) | One row per visited country, partner network and day: outbound roamer registrations attempted, steered away and accepted, and each partner's share of roamers and traffic; no subscriber detail. | daily | confidential | controlled |
| DP531 | [Partner Credit Exposure and Collateral Position](dp531_partner_credit_exposure_and_collateral_position.fluid.yaml) | One row per partner and month end: receivable, payable, netted position, overdue amounts and disputed amounts open at that date. | monthly | confidential | controlled |

## Enterprise and IoT Solutions (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP409 | [Business Order Delivery and Billing Start Tracker](dp409_business_order_delivery_and_billing_start_tracker.fluid.yaml) | One row per business order line (one product at one customer site, identified by its product order and design line) and state date, from the signed order until the line is billing. | daily | restricted | restricted |
| DP410 | [Business SLA Performance by Period](dp410_business_sla_performance_by_period.fluid.yaml) | One row per SLA objective, service instance and measurement period, with measured performance against target. | daily | confidential | controlled |
| DP411 | [Business Service Estate](dp411_business_service_estate.fluid.yaml) | One row per business product instance (a subscription held by a business customer) per month-end snapshot date, joined to its agreement, site, SLA objectives and supporting service. | monthly | restricted | restricted |
| DP412 | [IoT Connection Usage Daily](dp412_iot_connection_usage_daily.fluid.yaml) | One row per IoT connection, visited network and calendar day with any network activity. | daily | restricted | restricted |
| DP413 | [IoT Device Group Connectivity Health Daily](dp413_iot_device_group_connectivity_health_daily.fluid.yaml) | One row per IoT device group and calendar day. | daily | internal | open |
| DP414 | [Network API Usage and Settlement Monthly](dp414_network_api_usage_and_settlement_monthly.fluid.yaml) | One row per API application, API and settlement month, with billable volumes, gross revenue, aggregator share and net revenue settled. | monthly | confidential | controlled |
| DP415 | [Private Network Performance Hourly](dp415_private_network_performance_hourly.fluid.yaml) | One row per private network per hour, with its measured availability, session outcomes, throughput and SLA breach minutes. | hourly | confidential | controlled |
| DP416 | [Service Credit Ledger](dp416_service_credit_ledger.fluid.yaml) | One row per service credit due, claimed or applied for an SLA breach on one service in one measurement period. | daily | restricted | restricted |
| DP533 | [Business Cost-to-Serve Allocation Monthly](dp533_business_cost_to_serve_allocation_monthly.fluid.yaml) | One row per business customer, cost pool (shared network, service desk, field work, account management, off-net access) and month-end, with the driver units the customer draws and the cost allocated to it from posted ledger costs. | monthly | restricted | restricted |
| DP534 | [IoT Connection Network Registration Daily](dp534_iot_connection_network_registration_daily.fluid.yaml) | One row per IoT connection, serving network and activity day with any registration signalling: attempts, rejects and the last reject cause, power saving grants, the radio technology last used and the last attempt time; no cell identity. | daily | restricted | restricted |

## Devices, Supply Chain and Customer Equipment (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP442 | [CPE Firmware Compliance Daily](dp442_cpe_firmware_compliance_daily.fluid.yaml) | One row per active operator-managed CPE installation per snapshot_date | daily | restricted | restricted |
| DP443 | [CPE Installed Base](dp443_cpe_installed_base.fluid.yaml) | One row per installation of a CPE unit at a premises for a subscription, from install to recovery or write-off, as its current state | daily | restricted | restricted |
| DP444 | [CPE Recovery Cases](dp444_cpe_recovery_cases.fluid.yaml) | One row per operator-owned CPE unit due back after a cease, port-out, migration, swap or upgrade, from trigger to closure | daily | restricted | restricted |
| DP445 | [Device Model Regulatory Conformity](dp445_device_model_regulatory_conformity.fluid.yaml) | One row per device model and product regulation, at its current assessment | daily | internal | open |
| DP446 | [Inventory Valuation and Obsolescence Provision](dp446_inventory_valuation_and_obsolescence_provision.fluid.yaml) | One row per legal entity, device model and condition grade per month end | monthly | confidential | controlled |
| DP447 | [Stock on Hand Daily](dp447_stock_on_hand_daily.fluid.yaml) | One row per stock location, device model, stock status and condition grade per snapshot_date | daily | confidential | controlled |

## Regulatory and Lawful Compliance (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP309 | [Regulated Service Daily Baseline](dp309_regulated_service_daily_baseline.fluid.yaml) | One row per regulated service line (regulated_service_id, one legal entity in one member state) per calendar day: users and lines served, usage, unavailable and degraded minutes and user-hours lost. | daily | confidential | controlled |
| DP467 | [Internet Access Speed Conformity](dp467_internet_access_speed_conformity.fluid.yaml) | One row per internet access subscription and calendar month in which the line had at least one valid certified test or a speed shortfall episode | monthly | restricted | restricted |
| DP468 | [Network Incident Notifiability Assessment](dp468_network_incident_notifiability_assessment.fluid.yaml) | One row per network incident and notification regime assessed, at the figures held at assessment. | daily | confidential | controlled |
| DP469 | [Regulator Submission and Interaction Log](dp469_regulator_submission_and_interaction_log.fluid.yaml) | One row per submission, notification, information request, inspection, finding, order or penalty exchanged with an authority, at its current status. | daily | confidential | controlled |
| DP470 | [Retained Data Deletion Evidence](dp470_retained_data_deletion_evidence.fluid.yaml) | One row per governed data store, data category and deletion run. | daily | restricted | restricted |
| DP539 | [Regulatory Obligation Evidence Map](dp539_regulatory_obligation_evidence_map.fluid.yaml) | One row per obligation and governed data product that evidences it, as currently mapped: evidence role (source, calculation or return), accountable role, last attestation date and status. | daily | internal | open |
| DP540 | [Regulatory Return Calendar](dp540_regulatory_return_calendar.fluid.yaml) | One row per obligation, legal entity and reporting period: due date from the rule parameters, accountable role, submission reference and status (due, filed, late or waived). | daily | internal | open |

## Data Governance, Anchors and Links (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP498 | [Data Product Processing Link](dp498_data_product_processing_link.fluid.yaml) | One row per data product and processing activity it serves, at the current version, with the lawful basis, aggregation level and retention for that purpose. | daily | internal | controlled |
| DP499 | [Horizontal Binding Feed Control](dp499_horizontal_binding_feed_control.fluid.yaml) | One row per binding (a telco product feeding one horizontal anchor or a Telco Towers join) per run date: rows published, accepted, rejected, unmatched and late. | daily | internal | open |
| DP500 | [Marketing Consent Anchor](dp500_marketing_consent_anchor.fluid.yaml) | One row per telco customer, marketing purpose and channel per validity period of permission, as the CVM horizontal's Consent and Preference Ledger and Suppression Register resolve it. | daily | restricted | restricted |
| DP501 | [Security Incident Link Register](dp501_security_incident_link_register.fluid.yaml) | One row per link between a telco record (fraud case, network incident, trouble ticket, SIM change or port request) and a Cyber Resilience security incident, at its current state. | daily | restricted | restricted |
| DP502 | [Tower Site Visit Access Link](dp502_tower_site_visit_access_link.fluid.yaml) | One row per operator work order visit at a towerco site, with the towerco access events, permit to work, climb clearance and planned work window it used. | daily | restricted | restricted |
| DP503 | [Tower Tenancy Link](dp503_tower_tenancy_link.fluid.yaml) | One row per operator radio site and Telco Towers tenancy (site and tenant pair) at its current state, crossing the operator's site, agreement and entity keys to the towerco's. | daily | confidential | controlled |
| DP504 | [Worker Competence Anchor](dp504_worker_competence_anchor.fluid.yaml) | One row per HR competence record of a worker in a safety-critical field-work scope (work at height, tower rescue, electrical, RF awareness, optical laser safety, confined space, street works) at its current status, as the HR horizontal's Competence and Authorisation Register (hr-workforce DP085) holds it. | daily | restricted | restricted |

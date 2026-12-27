# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`sl_gold`).

78 data products. Back to the [pack](../README.md).

## Fleet and Technical Management (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP030 | [Fleet Technical KPI View](dp030_fleet_technical_kpi_view.fluid.yaml) | One row per technically managed vessel (owned, bareboat chartered in, or managed for another owner) per calendar month; business key vessel_id and month_start. | daily | confidential | controlled |
| DP031 | [Vessel Technical Health Score](dp031_vessel_technical_health_score.fluid.yaml) | One row per technically managed vessel (owned, bareboat chartered in or managed for another owner, in service) per as-at date: one daily scoring run, business key vessel_id and as_at_date. | daily | internal | open |

## Voyage Operations and Performance (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP052 | [ETA Prediction](dp052_eta_prediction.fluid.yaml) | One row per port call per prediction issued: each re-estimate of a call's arrival at the pilot boarding place and the berth is a new row, keyed on eta_prediction_id with port_call_id and issued_at. | hourly | internal | open |
| DP053 | [ETA Accuracy Scorecard](dp053_eta_accuracy_scorecard.fluid.yaml) | One row per arrived voyage leg per ETA horizon: the prediction in force a fixed number of hours (168, 72, 48, 24, 12 or 6) before the ship's actual arrival at the leg's arrival call, keyed on scorecard_id with leg_id and eta_horizon_code. | daily | internal | open |
| DP054 | [Speed and Fuel Scenario](dp054_speed_and_fuel_scenario.fluid.yaml) | One row per voyage leg per speed scenario per scenario run: each run (at departure, at each noon report and when the requested arrival time changes) prices candidate speeds for the rest of the passage, keyed on scenario_id with leg_id, scenario_run_at and scenario_speed_kn. | hourly | confidential | controlled |
| DP055 | [Vessel Operating Profile](dp055_vessel_operating_profile.fluid.yaml) | One row per vessel the group runs on voyages (owned, bareboat or time chartered in) per calendar month, business key vessel_id and month_start; legs and port stays that cross a month boundary are split between the months. | daily | internal | open |

## Chartering and Bulk Commercial (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP078 | [Fleet Employment Schedule](dp078_fleet_employment_schedule.fluid.yaml) | One row per controlled bulk or tanker ship (owned, bareboat or time chartered in) per UTC calendar day, past days as they happened and forward days as planned (open dates and positions); natural key (vessel_id, employment_date) | daily | confidential | controlled |
| DP079 | [Charter Hire Rate Benchmark](dp079_charter_hire_rate_benchmark.fluid.yaml) | One row per market daily-hire series (publisher, index route and ship size class, spot or period) per ISO week, with the group's time and trip time charter fixtures of that week mapped to the series; natural key (publisher_party_id, index_code, market_route_code, vessel_size_class, week_start_date) | daily | confidential | controlled |
| DP080 | [Charter-In Lease Schedule](dp080_charter_in_lease_schedule.fluid.yaml) | One row per chartered-in time, trip time or bareboat charter per month-end close, from the month the charter is fixed to the month the ship is redelivered; natural key (charter_party_id, reporting_period_end_date) | monthly | confidential | controlled |
| DP081 | [Charterer Credit Exposure](dp081_charterer_credit_exposure.fluid.yaml) | One row per outside counterparty in chartering (a charterer of ships the group charters out, a head owner of ships it charters in, or both) per calendar day on which it has a live charter or an open amount, at the ERP day close; natural key (counterparty_party_id, position_date) | daily | confidential | controlled |
| DP082 | [Pool Distribution Statement](dp082_pool_distribution_statement.fluid.yaml) | One row per pool participant per distribution period, a participant being one ship entered by its owner or disponent owner (DP076) in a commercial pool the group manages; natural key (commercial_pool_id, vessel_id, period_start_date) | daily | confidential | controlled |
| DP083 | [Port Time Benchmark](dp083_port_time_benchmark.fluid.yaml) | One row per port (Location Register) per cargo type per calendar month of arrival, cargo type being the calling ship's MARPOL Annex VI ship type, the cargo operation (load or discharge) and the HS chapter of the main commodity handled; natural key (location_id, marpol_ship_type, cargo_operation_code, hs_chapter_code, month_start) | daily | confidential | controlled |

## Liner Network, Booking and Equipment (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP119 | [Empty Repositioning Plan](dp119_empty_repositioning_plan.fluid.yaml) | One row per from-facility, to-facility, container type, mode and plan week, per plan version (one run of the repositioning planner) | daily | confidential | controlled |
| DP120 | [Sailing Deck Utilisation](dp120_sailing_deck_utilisation.fluid.yaml) | One row per departed ro-ro or ferry sailing (a DP099 sailing in status DEPARTED), keyed on its sailing_id; figures final after departure, once late status corrections are in | hourly | confidential | controlled |
| DP121 | [Schedule Reliability Register](dp121_schedule_reliability_register.fluid.yaml) | One row per port call per liner service (a call shared by two of the group's services has a row for each), with reporting_month a column; natural key (port_call_id, service_id) | daily | internal | open |
| DP122 | [Booking Contribution Ledger](dp122_booking_contribution_ledger.fluid.yaml) | One row per booking per voyage it sailed on (each ocean leg of a transhipped booking is its own row), provisional until the booking's container cycles close, then final; natural key (booking_id, voyage_id) | daily | confidential | controlled |
| DP123 | [Booking-to-Load Conversion View](dp123_booking_to_load_conversion_view.fluid.yaml) | One row per confirmed booking of the group's line on its originally planned sailing (the export call of its first confirmation); a rolled booking keeps that sailing and records the one it loaded on | daily | confidential | controlled |
| DP124 | [Equipment Imbalance Forecast](dp124_equipment_imbalance_forecast.fluid.yaml) | One row per facility (depot, terminal or inland ramp) per equipment type per target week per weekly forecast run; natural key (location_id, equipment_type_code, week_start_date, issued_at) | daily | internal | open |
| DP125 | [Slot Utilisation View](dp125_slot_utilisation_view.fluid.yaml) | One row per voyage leg: one directional liner voyage (DP032, as DP114 uses the term) of a container ship the group controls, with TEU, weight and reefer plug use at their peak on board and the group and partner split, written once the voyage has completed | daily | confidential | controlled |
| DP426 | [Liner Demand Forecast](dp426_liner_demand_forecast.fluid.yaml) | One row per service, port of loading (the leg's load port), demand segment and sailing week per weekly forecast run; natural key (service_id, port_of_loading_location_id, demand_segment_code, week_start_date, issued_at) | daily | confidential | controlled |

## Ports and Terminals (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP146 | [Crane Productivity by Shift](dp146_crane_productivity_by_shift.fluid.yaml) | One row per quay crane per vessel call per shift at a group container terminal, written once the crane's work queue for that call closes in that shift | hourly | internal | open |
| DP147 | [Port Call Turnaround Performance](dp147_port_call_turnaround_performance.fluid.yaml) | One row per completed port call: a CARGO_OPERATIONS call the Port Call Register shows DEPARTED, keyed on its port_call_id | hourly | internal | open |
| DP148 | [Container Dwell Time Index](dp148_container_dwell_time_index.fluid.yaml) | One row per group container terminal per ISO week (Monday to Sunday, terminal local time) per visit_category and empty_indicator_code: the stays that left in the week and the boxes still on the terminal at its end; natural key (terminal_id, week_start_date, visit_category, empty_indicator_code) | daily | internal | open |
| DP149 | [Ferry Turnaround Record](dp149_ferry_turnaround_record.fluid.yaml) | One row per completed ferry or ro-ro call on which a ship of the group's network starts a DEPARTED sailing (DP099 departure_port_call_id), at the berth it turned around on; keyed on turnaround_id, one per port_call_id | hourly | internal | open |
| DP150 | [Terminal SLA Scorecard](dp150_terminal_sla_scorecard.fluid.yaml) | One row per group-operated terminal, per shipping line (the vessel operator of its calls), per service-level measure, per calendar month; natural key (terminal_id, vessel_operator_party_id, sla_measure_code, month_start) | daily | confidential | controlled |
| DP431 | [Berth Utilisation Daily](dp431_berth_utilisation_daily.fluid.yaml) | One row per ACTIVE berth or quay section of a group-operated terminal per operating day (the terminal's local calendar day); natural key (berth_id, operating_date) | daily | internal | open |
| DP432 | [Terminal Yard and Gate Performance Daily](dp432_terminal_yard_and_gate_performance_daily.fluid.yaml) | One row per group-operated container terminal per operating day (the terminal's local calendar day): yard stock against capacity at the day's end, laden import dwell, completed truck visits, truck turn time and appointment slot adherence; natural key (terminal_id, operating_date) | daily | internal | open |

## Maritime Safety, Security and Sanctions (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP175 | [Dangerous Goods Misdeclaration Screen Result](dp175_dangerous_goods_misdeclaration_screen_result.fluid.yaml) | One row per container booking line per screening run, dangerous goods declared or not, with the run's main finding, score and hold recommendation and the outcome seen after it | hourly | restricted | restricted |
| DP176 | [Sanctions and Dark-Fleet Exposure View](dp176_sanctions_and_dark_fleet_exposure_view.fluid.yaml) | One row per screened transaction per assessment time (a fixture, a liner booking, a cargo nomination or a ship's call at a group terminal), with typed nullable references (charter_party_id, booking_id, port_call_id, cargo_dd_id) instead of a polymorphic reference | hourly | restricted | restricted |
| DP177 | [Ship Risk Profile Estimate](dp177_ship_risk_profile_estimate.fluid.yaml) | One row per ship per as-at date: the group's estimate of the statutory ship risk profile and next inspection window under Directive 2009/16/EC, beside the group's own safety score, for ships the group owns, manages or charters in | daily | internal | open |
| DP178 | [Fleet Safety Performance Scorecard](dp178_fleet_safety_performance_scorecard.fluid.yaml) | One row per ship the group owns, charters in on bareboat or time charter, or manages, per calendar month; natural key (vessel_id, month_start); roll-ups per ship manager group the rows by the ISM company | daily | confidential | controlled |

## Shipments, Documents and Visibility (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP195 | [Shipment Control Tower](dp195_shipment_control_tower.fluid.yaml) | One row per live shipment (a DP179 job that moves goods, not deleted, cancelled or customs-only: open and not yet delivered, or delivered in the last 14 days), in its latest state at the last refresh, keyed on shipment_id. | hourly | confidential | controlled |
| DP196 | [Shipment Leg Predicted Arrival](dp196_shipment_leg_predicted_arrival.fluid.yaml) | One row per shipment leg per prediction run that issued a forecast for it: each re-forecast of a leg's arrival is a new row, keyed on leg_prediction_id with shipment_leg_id and issued_at (the run time). | hourly | internal | controlled |
| DP197 | [Shipment On-Time Performance](dp197_shipment_on_time_performance.fluid.yaml) | One row per delivered shipment (its final live leg has arrived; cancelled, deleted and customs-only jobs left out), keyed on shipment_id; final after delivery, restated for 60 days if late milestones, exceptions or claims arrive | daily | confidential | controlled |
| DP198 | [Shipment Predicted Arrival](dp198_shipment_predicted_arrival.fluid.yaml) | One row per shipment per prediction run that re-forecast any of its legs: the final leg's forecast as the shipment's, keyed on shipment_prediction_id with shipment_id and issued_at (the run time). | hourly | internal | controlled |
| DP199 | [Transport Document Fraud Score](dp199_transport_document_fraud_score.fluid.yaml) | One row per registered transport document (DP190) per hourly scoring run that re-scored it: documents with a new platform message, title transfer or status change, and every document with a release request still open | hourly | confidential | controlled |
| DP439 | [Shipment Prediction Accuracy Monitor](dp439_shipment_prediction_accuracy_monitor.fluid.yaml) | One row per prediction level (leg or shipment) per model version per mode per lane group per horizon bucket (the forecast in force 168 to 6 hours before actual arrival) per ISO week of actual arrival, with error totals, mean absolute error, bias and share within the stated window | daily | internal | open |

## Customs and Trade Compliance (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP220 | [ICS2 Filing Quality Score](dp220_ics2_filing_quality_score.fluid.yaml) | One row per filer (group legal entity) per customs office of first entry per transport mode per calendar month of lodgement, keyed on ics2_quality_id; the open and previous months are rebuilt daily, older months frozen. | daily | restricted | restricted |
| DP221 | [CBAM Declaration Return](dp221_cbam_declaration_return.fluid.yaml) | One row per importer per CBAM goods line (one DP211 line: CN code and origin country) per calendar year that the group files as indirect customs representative and authorised CBAM declarant, for importers above the 50-tonne threshold; kept as filed once submitted | daily | confidential | controlled |
| DP222 | [Customs Hold Rate KPI](dp222_customs_hold_rate_kpi.fluid.yaml) | One row per commercial lane group per customs place (the UN/LOCODE of the office or border post) per calendar month, keyed on customs_kpi_id: accepted import declarations lodged and holds placed on goods entering the Union in the month, holds split by source; months are rebuilt daily until final | daily | confidential | controlled |

## Forwarding, Pricing and Commercial (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP245 | [Lane Margin Scorecard](dp245_lane_margin_scorecard.fluid.yaml) | One row per commercial lane group per transport mode per ISO week of job recognition, keyed on lane_scorecard_id with the natural key (lane_group_code, transport_mode_code, week_start); weeks are rebuilt until their jobs are final. | daily | confidential | controlled |
| DP246 | [Carrier Performance Scorecard](dp246_carrier_performance_scorecard.fluid.yaml) | One row per carrier per transport mode per commercial lane group per calendar month, keyed on carrier_scorecard_id with the natural key (carrier_party_id, transport_mode_code, lane_group_code, period_month); recent months are rebuilt until their masters arrive and their invoices are audited. | daily | confidential | controlled |
| DP247 | [Customer Profitability View](dp247_customer_profitability_view.fluid.yaml) | One row per customer per calendar month, keyed on customer_profitability_id with the natural key (customer_party_id, period_month); the open month and the six months before it are rebuilt daily, as late invoices still move margin. | daily | confidential | controlled |
| DP248 | [Margin Leakage Alert Stream](dp248_margin_leakage_alert_stream.fluid.yaml) | One row per leakage alert raised: one rule firing on one forwarding job charge line (DP235), kept from the build that raised it to its outcome (recovered, estimate adjusted or lapsed); a line holds at most one open alert per alert type, and a gap that reopens after closing is a new alert. | daily | confidential | controlled |
| DP249 | [Tender Pricing Benchmark](dp249_tender_pricing_benchmark.fluid.yaml) | One row per customer tender round per lane group per rate basis (mode, charge unit, container type, weight break and currency of the round's lines), holding the distribution of the group's past decided bids on that lane group and basis and the carrier and spot cost references, as at the benchmark date; rebuilt daily until the customer decides a line of the round, then frozen. | daily | confidential | controlled |
| DP444 | [Landed Cost Estimate](dp444_landed_cost_estimate.fluid.yaml) | One row per client product (its current DP210 tariff classification) per origin and destination lane per estimate date, for the client's reference consignment on that lane: goods value, freight, surcharges, duty (tariff, preferential or the EUR 3 flat duty), the EUR 2 handling fee, import VAT and CBAM cost. | daily | confidential | controlled |

## Road Freight and Fleet (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP273 | [Driver Hours Compliance Daily](dp273_driver_hours_compliance_daily.fluid.yaml) | One row per driver per duty period per daily check run, with the period's breaches classified by seriousness (Regulation (EU) 2016/403) | daily | restricted | restricted |
| DP274 | [Road Trip Contribution Margin](dp274_road_trip_contribution_margin.fluid.yaml) | One row per completed road trip (natural key trip_id, a foreign key to the Road Trip Register), restated when late costs arrive until its costs are final | daily | confidential | controlled |
| DP275 | [Vehicle Utilisation Daily](dp275_vehicle_utilisation_daily.fluid.yaml) | One row per vehicle per day: each own-fleet motor vehicle (owned, leased or rented; category N1 to N3) per calendar day, idle days included; natural key (vehicle_id, operating_date) | daily | internal | open |

## Rail, Intermodal and Inland Waterways (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP300 | [Barge Voyage Performance Daily](dp300_barge_voyage_performance_daily.fluid.yaml) | One row per barge or pushed convoy (keyed on the lead vessel's ENI) per UTC calendar day on which it worked a group barge voyage or call, plus every day of the barges the group owns or has chartered in for a period; natural key (eni, operating_date) | daily | internal | open |
| DP301 | [Intermodal Departure Performance](dp301_intermodal_departure_performance.fluid.yaml) | One row per intermodal train departure (one dated run of one train on its allocated path from the loading terminal), kept on one key when the path version changes | hourly | internal | open |
| DP302 | [Modal Shift Performance View](dp302_modal_shift_performance_view.fluid.yaml) | One row per corridor per month: a corridor is the collection and delivery location pair of the group's land transport orders (DP259), and the month is the UTC calendar month the orders were delivered in; natural key (origin_location_id, destination_location_id, month_start). | daily | confidential | controlled |

## Air Cargo (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP318 | [Air Capacity Utilisation Daily](dp318_air_capacity_utilisation_daily.fluid.yaml) | One row per dated flight leg on which the group holds allotted space, with the held, hard-block, tendered, flown and released weight and the held and flown volume summed over the group's allotment lines on that leg | daily | confidential | controlled |

## Warehousing and Contract Logistics (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP337 | [Warehouse Productivity Daily](dp337_warehouse_productivity_daily.fluid.yaml) | One row per warehouse site, shift, activity and work date (the site's local calendar, a shift past midnight booked to the day it started), all employment types together | daily | confidential | controlled |
| DP338 | [Client SLA Performance Monthly](dp338_client_sla_performance_monthly.fluid.yaml) | One row per client contract, SLA KPI and calendar month (the sites' local calendar), for each KPI the contract's SLA schedule sets, measured against that schedule's target; month-to-date until the month is closed | daily | confidential | controlled |
| DP458 | [Warehouse Contract Profitability Monthly](dp458_warehouse_contract_profitability_monthly.fluid.yaml) | One row per client contract, warehouse site and calendar month (the site's local calendar): revenue, allocated direct labour, space and energy cost, and the contribution left; month-to-date until the month is closed | daily | confidential | controlled |
| DP459 | [Warehouse Space Utilisation Weekly](dp459_warehouse_space_utilisation_weekly.fluid.yaml) | One row per warehouse site, storage zone type (the temperature regime and storage location type of its locations) and ISO week, Monday to Sunday in the site's local calendar; the current week holds the days closed so far | daily | internal | open |

## Parcel, Express and Last Mile (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP358 | [Parcel First-Attempt Delivery Daily](dp358_parcel_first_attempt_delivery_daily.fluid.yaml) | One row per depot (parcel network node), route type (group-run or subcontracted) and run date, over parcels addressed to a delivery address; natural key (network_node_id, route_type_code, delivery_date) | daily | internal | open |
| DP359 | [Locker Network Utilisation Daily](dp359_locker_network_utilisation_daily.fluid.yaml) | One row per locker point (a DP341 point with locker slots) per local calendar day of the point, rebuilt for the last 7 days as late compartment events land; natural key (pudo_point_id, operating_date) | daily | internal | open |
| DP360 | [Parcel Delivery Regulatory Return](dp360_parcel_delivery_regulatory_return.fluid.yaml) | One row per providing legal entity (or branch) per member state of establishment per reporting year (the calendar year before filing); natural key (provider_party_id, country_code, period_start_date) | monthly | confidential | controlled |
| DP361 | [Route Stop Economics Daily](dp361_route_stop_economics_daily.fluid.yaml) | One row per delivery route per day: one COMPLETED run of the Delivery Route Register (route_day_id) on its run date, its standing route in route_code, restated daily for 60 days until its cost is final; natural key route_day_id | daily | restricted | restricted |
| DP362 | [Van Electrification Readiness by Route](dp362_van_electrification_readiness_by_route.fluid.yaml) | One row per standing delivery route (DP346 route_code) per monthly assessment date, judged on the route's runs and stops in the 90 days to that date; natural key (route_code, assessment_date) | monthly | internal | open |
| DP460 | [Parcel Delivery Outcome Prediction](dp460_parcel_delivery_outcome_prediction.fluid.yaml) | One row per doorstep parcel per out-for-delivery day per model version: the predicted arrival window and attempt failure probability issued before the run left, with the day's observed outcome merged after; natural key (parcel_id, delivery_date, model_version) | hourly | restricted | restricted |
| DP461 | [Parcel Network Volume Forecast](dp461_parcel_network_volume_forecast.fluid.yaml) | One row per network node per sort shift (the local date the shift begins, as DP357 sort_shift_date, which is the target date) per daily forecast run; natural key (network_node_id, sort_shift_date, issued_at) | daily | internal | open |

## Emissions and Decarbonisation (13)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP388 | [Customer Emissions Report](dp388_customer_emissions_report.fluid.yaml) | One row per customer per reporting period (a calendar month, quarter or year; one customer's periods never overlap) per transport mode, or for hub operations, per calculation version, with its issue date | daily | confidential | controlled |
| DP389 | [IMO DCS Fuel Return](dp389_imo_dcs_fuel_return.fluid.yaml) | One row per ship per calendar year for which a group company is the ship's ISM company, built year to date until 31 December and closed after it | daily | internal | open |
| DP390 | [MRV Annual Return](dp390_mrv_annual_return.fluid.yaml) | One row per ship per MRV reporting year (calendar year) for which a group company is the shipping company responsible, in its current state | daily | internal | open |
| DP391 | [Corporate GHG Inventory](dp391_corporate_ghg_inventory.fluid.yaml) | One row per group legal entity per reporting year (the calendar year) per scope (Scope 1, Scope 2 location-based, Scope 2 market-based, Scope 3) and, for Scope 3, per category, in its current state with the figure as first disclosed kept beside it | monthly | internal | open |
| DP392 | [Decarbonisation Investment Case](dp392_decarbonisation_investment_case.fluid.yaml) | One row per ship per candidate investment option (option type and fuel) per monthly evaluation run: capital cost, the fuel, EU ETS and FuelEU cost avoided, payback, and the CII rating and FuelEU balance projected after it | monthly | confidential | controlled |
| DP393 | [Emission Reporting Evidence Pack](dp393_emission_reporting_evidence_pack.fluid.yaml) | One row per ship per reporting year (calendar year) per regime (EU MRV, EU ETS, FuelEU Maritime, IMO DCS) for which a group company is responsible, in its current state: the return, surrender, verification, monitoring plan and obligation the year's figures rest on | daily | internal | open |
| DP394 | [Emissions Forecast](dp394_emissions_forecast.fluid.yaml) | One row per ship per forecast year per scenario per monthly forecast run (forecast_run_date): projected fuel, EU ETS allowances and their cost, FuelEU balance and penalty, and CII rating | monthly | confidential | controlled |
| DP395 | [Emissions Surcharge Rate Basis](dp395_emissions_surcharge_rate_basis.fluid.yaml) | One row per liner trade lane or ro-ro route per cargo direction per surcharge type (EU ETS or FuelEU) per validity period: the cost basis the published surcharge rests on, and the cost booked and surcharge invoiced in that period | daily | confidential | controlled |
| DP396 | [Modal Shift Scenario](dp396_modal_shift_scenario.fluid.yaml) | One row per lane (the collection and delivery locations of the group's land transport orders, door to door as DP302 measures corridors; else the main leg's ends) per current main mode per alternative main mode per scenario per monthly run (scenario_run_date): the lane's yearly volume, its well-to-wake CO2e and cost now, and the change if moved | monthly | confidential | controlled |
| DP397 | [Shore Power Compliance by Call](dp397_shore_power_compliance_by_call.fluid.yaml) | One row per berthed port call at an EU port of a ship with an ETS responsibility record (DP373) in force on the call date (the group's owned, managed and chartered ships), in its current state: hours at berth, hours on shore power or another zero-emission supply, and the hours without it | daily | confidential | controlled |
| DP464 | [FuelEU Annual Return](dp464_fueleu_annual_return.fluid.yaml) | One row per ship per FuelEU reporting period (calendar year) for which a group company is the company responsible, in its current state: reported energy and GHG intensity, verified balance, banking, borrowing, pool, penalty and FuelEU Document of Compliance status | daily | confidential | controlled |
| DP465 | [EU Taxonomy Asset Alignment Record](dp465_eu_taxonomy_asset_alignment_record.fluid.yaml) | One row per asset the group operates (sea vessel, inland vessel, road vehicle, rail wagon or site) per financial year per Climate Delegated Act activity it carries out: screening result, do-no-significant-harm result, alignment status and the turnover, CapEx and OpEx attributed to it | monthly | confidential | controlled |
| DP466 | [MRV Company Emissions Return](dp466_mrv_company_emissions_return.fluid.yaml) | One row per group shipping company per MRV reporting year (calendar year): its ships' emissions in EU ETS scope by gas and in CO2 equivalent, with the verifier's opinion and the submission state, kept as filed once submitted | daily | internal | open |

## Reference Data and Anchors (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP424 | [Regulatory Obligation Status View](dp424_regulatory_obligation_status_view.fluid.yaml) | One row per obligation per obligated group entity per period (one Regulatory Obligation Register row), in its current state: its status (due, met, met late, missed or breached) and the item counts from the evidence product that prove it | daily | internal | open |

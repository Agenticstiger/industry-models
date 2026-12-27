# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`util_gold`).

66 data products. Back to the [pack](../README.md).

## Customer and Retail Energy (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP032 | [Collections Treatment Scores](dp032_collections_treatment_scores.fluid.yaml) | One row per customer account in arrears per scoring date and model version: propensity to pay, affordability and vulnerability risk, and the recommended treatment. | daily | restricted | restricted |
| DP033 | [Customer 360 Agent View](dp033_customer_360_agent_view.fluid.yaml) | One row per active or recently closed customer account: the current picture an agent or AI assistant needs, refreshed intraday. | hourly | restricted | restricted |
| DP034 | [Customer Consumption Daily Summary](dp034_customer_consumption_daily_summary.fluid.yaml) | One row per metering point a group company supplies per local calendar day: validated consumption and export as delivered to the group as supplier and shown to its customer. | daily | restricted | restricted |
| DP035 | [Disconnection Protection Monitor](dp035_disconnection_protection_monitor.fluid.yaml) | One row per disconnection warning, disconnection request or prepayment switch, with each statutory and policy check evaluated independently of the collections system at the time of the step. | hourly | restricted | restricted |
| DP036 | [Heat Billing Information Statement](dp036_heat_billing_information_statement.fluid.yaml) | One row per final customer account and heat connection per billing-information period (normally a calendar month). | monthly | restricted | restricted |
| DP037 | [Heat Network Annual Disclosure Statement](dp037_heat_network_annual_disclosure_statement.fluid.yaml) | One row per heat network per calendar year: the renewable share, energy input, fuel mix, emissions, losses and efficiency status a heat supplier must publish or print on bills. | monthly | internal | open |
| DP038 | [Heat Price Fairness Benchmark](dp038_heat_price_fairness_benchmark.fluid.yaml) | One row per heat network per customer category per calendar year: all-in price per MWh, its cost build-up, margin and comparison with alternative heating. | monthly | confidential | controlled |
| DP039 | [Household Water Use and Leak Insights](dp039_household_water_use_and_leak_insights.fluid.yaml) | One row per metered household water premise (its water metering point) per calendar month. | monthly | restricted | restricted |

## Metering and Meter Data (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP061 | [Heat Meter Remote Reading Compliance Tracker](dp061_heat_meter_remote_reading_compliance_tracker.fluid.yaml) | One row per heat or cooling meter, heat cost allocator or domestic hot-water meter per month-end snapshot date: remote readability, read success and remediation status. | monthly | internal | open |
| DP062 | [Smart Meter Fleet Status](dp062_smart_meter_fleet_status.fluid.yaml) | One row per metering point per week-end snapshot date, with its meter technology, rollout state and communication health | daily | internal | open |
| DP063 | [Theft Risk Scores](dp063_theft_risk_scores.fluid.yaml) | One row per metering point per scoring run date, with its theft or tamper likelihood and top drivers | daily | restricted | restricted |

## Electricity Grid and System Operations (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP093 | [Cross-Zonal Capacity 70% Compliance](dp093_cross_zonal_capacity_70_compliance.fluid.yaml) | One row per CNEC or coordinated NTC border per market time unit, holding the margin test result for that element. | daily | confidential | controlled |
| DP094 | [Distribution Reliability Indices](dp094_distribution_reliability_indices.fluid.yaml) | One row per reporting scope (licence area, region, voltage level or feeder) per reporting period. | daily | confidential | controlled |
| DP095 | [ENTSO-E Transparency Submission](dp095_entso_e_transparency_submission.fluid.yaml) | One row per data item document version submitted to the ENTSO-E Transparency Platform | hourly | internal | open |
| DP096 | [Storm Impact Forecast](dp096_storm_impact_forecast.fluid.yaml) | One row per feeder per weather forecast run, holding predicted faults, customers off supply and crews needed over the event window. | hourly | internal | controlled |

## Network Planning and Connections (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP105 | [Available Connection Capacity Publication](dp105_available_connection_capacity_publication.fluid.yaml) | One row per published network node (transmission substation, primary substation, secondary substation or MV feeder) per publication date | monthly | internal | open |
| DP106 | [Gas Network Transition Plan](dp106_gas_network_transition_plan.fluid.yaml) | One row per gas network section (one pipeline segment) per decommissioning and repurposing plan version. | monthly | confidential | controlled |
| DP107 | [Heat Network Expansion Opportunity Register](dp107_heat_network_expansion_opportunity_register.fluid.yaml) | One row per prospective building per local heat-planning cycle, with heat demand, distance to the network, zone status and connection economics | monthly | confidential | controlled |
| DP108 | [Network Development Plan Register](dp108_network_development_plan_register.fluid.yaml) | One row per investment or flexibility line in a published distribution network development plan edition | monthly | internal | open |

## Asset Management (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP128 | [Asset Health and Criticality Index](dp128_asset_health_and_criticality_index.fluid.yaml) | One row per asset per assessment run (annual regulatory run or ad hoc), with health, probability and consequence of failure, and monetised risk. | monthly | confidential | controlled |
| DP129 | [Asset Intervention Plan](dp129_asset_intervention_plan.fluid.yaml) | One row per planned intervention on one asset in one plan version (replace, refurbish, retrofit, enhanced maintenance, decommission), with cost and risk benefit. | monthly | confidential | controlled |

## Generation and Plant Operations (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP109 | [Repowering and Life Extension Assessment](dp109_repowering_and_life_extension_assessment.fluid.yaml) | One row per plant per assessment date | monthly | confidential | controlled |
| DP153 | [Capacity Obligation Performance Monitor](dp153_capacity_obligation_performance_monitor.fluid.yaml) | One row per capacity or reserve commitment per delivery month: availability delivered in stress or test events, penalties, revenue and CO2 eligibility. | monthly | confidential | controlled |
| DP154 | [Plant Performance Daily](dp154_plant_performance_daily.fluid.yaml) | One row per renewable plant (wind farm, solar park or hydro scheme) per calendar day, with output, availability, curtailment, performance ratio, forecast error and imbalance cost. | daily | confidential | controlled |
| DP155 | [Unit Margin and Clean Spread Daily](dp155_unit_margin_and_clean_spread_daily.fluid.yaml) | One row per generating unit per day: revenue by stream, variable costs, realised clean spark or dark spread and gross margin. | daily | confidential | controlled |

## Energy Trading and Risk (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP183 | [Hydro Water Values and Production Plan](dp183_hydro_water_values_and_production_plan.fluid.yaml) | One row per reservoir per planning run per week of the planning horizon | daily | confidential | controlled |
| DP184 | [Market Abuse Surveillance Alert](dp184_market_abuse_surveillance_alert.fluid.yaml) | One row per surveillance alert on orders, trades or disclosures, with its investigation outcome. | hourly | restricted | restricted |
| DP185 | [Plant Revenue Stack Monthly](dp185_plant_revenue_stack_monthly.fluid.yaml) | One row per generation plant per calendar month, with revenue split by earning stream. | monthly | confidential | controlled |
| DP186 | [Portfolio Risk Measure and Limit Utilisation](dp186_portfolio_risk_measure_and_limit_utilisation.fluid.yaml) | One row per trading portfolio, risk measure type and risk date, with its approved limit and whether it was breached. | daily | confidential | controlled |
| DP187 | [REMIT Quarterly Exposure Report](dp187_remit_quarterly_exposure_report.fluid.yaml) | One row per reporting market participant, reference quarter, commodity, delivery Member State, delivery month, group type and REMIT contract type, as reported to ACER. | monthly | confidential | controlled |
| DP188 | [REMIT Unavailability Disclosure Compliance](dp188_remit_unavailability_disclosure_compliance.fluid.yaml) | One row per unit unavailability event version: whether, where and how fast it was disclosed, and any mismatch with the TSO submission. | hourly | restricted | restricted |
| DP189 | [Regulatory Trade Report Log](dp189_regulatory_trade_report_log.fluid.yaml) | One row per record submitted to ACER (through an RRM) or to a trade repository under REMIT or EMIR, with its acknowledgement. | hourly | confidential | controlled |
| DP190 | [Supplier Stress Test Results](dp190_supplier_stress_test_results.fluid.yaml) | One row per supply legal entity, stress scenario, horizon and test run date: the effect of a price, volume, intake or counterparty shock on margin, liquidity and capital over the test horizon. | daily | confidential | controlled |

## Gas and Hydrogen Networks (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP207 | [Gas Demand Forecasts](dp207_gas_demand_forecasts.fluid.yaml) | One row per forecast issue, energy area, network user or zone total, offtake class and gas day; peak and long-term planning rows carry the first gas day of the gas year they plan for. | hourly | confidential | controlled |
| DP208 | [LDAR Compliance Status](dp208_ldar_compliance_status.fluid.yaml) | One row per LDAR survey unit and survey type, as at each month end. | monthly | internal | open |
| DP209 | [Storage Filling Trajectory Tracker](dp209_storage_filling_trajectory_tracker.fluid.yaml) | One row per member state storage aggregate and gas day of the filling year. | daily | confidential | controlled |

## Water and Wastewater (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP228 | [Drinking Water Compliance Summary](dp228_drinking_water_compliance_summary.fluid.yaml) | One row per supply zone per water quality parameter per calendar year. | daily | internal | open |
| DP229 | [IWA Water Balance and Leakage Indicators](dp229_iwa_water_balance_and_leakage_indicators.fluid.yaml) | One row per balance area (DMA, supply zone or whole supply system) per balance period, monthly or annual. | monthly | internal | open |
| DP230 | [Storm Overflow Performance](dp230_storm_overflow_performance.fluid.yaml) | One row per storm or emergency overflow discharge point per calendar year. | daily | internal | open |
| DP231 | [Wastewater Treatment Compliance Assessment](dp231_wastewater_treatment_compliance_assessment.fluid.yaml) | One row per urban wastewater treatment plant per parameter per assessment year. | monthly | internal | open |

## Heat, E-Mobility and Distributed Energy (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP255 | [AFIR Recharging Point Compliance](dp255_afir_recharging_point_compliance.fluid.yaml) | One row per publicly accessible recharging point per assessment month | monthly | internal | open |
| DP256 | [Charge Point Reliability Daily](dp256_charge_point_reliability_daily.fluid.yaml) | One row per public charge point per local service date | daily | internal | open |
| DP257 | [Flexibility Availability Forecast](dp257_flexibility_availability_forecast.fluid.yaml) | One row per aggregation unit per market time unit per forecast run | hourly | confidential | controlled |
| DP258 | [Heat Demand Forecast](dp258_heat_demand_forecast.fluid.yaml) | One row per heat network per forecast run per hourly target interval (horizon up to ten days). | hourly | internal | open |
| DP259 | [Heat Production Dispatch Plan](dp259_heat_production_dispatch_plan.fluid.yaml) | One row per heat supply unit per hourly interval per optimisation run (week-ahead, day-ahead or intraday). | hourly | confidential | controlled |
| DP260 | [Substation Return Temperature Diagnostics](dp260_substation_return_temperature_diagnostics.fluid.yaml) | One row per heat connection per ISO week: cooling (delta T), excess flow and the likely fault at the customer substation. | daily | internal | open |

## Work Management and Supply Chain (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP273 | [Workforce Supply and Demand Plan](dp273_workforce_supply_and_demand_plan.fluid.yaml) | One row per job family, legal entity, work region, plan year and scenario. | monthly | confidential | controlled |

## Health, Safety and Security (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP282 | [OT Cybersecurity Risk Assessment](dp282_ot_cybersecurity_risk_assessment.fluid.yaml) | One row per high- or critical-impact process per entity-level risk assessment cycle of a designated group entity. | monthly | restricted | restricted |
| DP283 | [Regulatory Incident Notifications](dp283_regulatory_incident_notifications.fluid.yaml) | One row per notification due or submitted to an authority for one incident, regime and report stage. | hourly | confidential | controlled |
| DP284 | [Safety Performance Metrics](dp284_safety_performance_metrics.fluid.yaml) | One row per legal entity, business line, person category and calendar month; person category is empty on the row that carries events with nobody exposed, such as most process-safety events. | daily | internal | open |

## Sustainability and Environment (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP298 | [Combustion Plant Annual Emissions Return](dp298_combustion_plant_annual_emissions_return.fluid.yaml) | One row per combustion plant (IED Chapter III, units aggregated under Article 29) per reporting year: the annual return to the competent authority with its emissions, fuel input and operating hours. | daily | internal | open |
| DP299 | [EU ETS Verified Emissions](dp299_eu_ets_verified_emissions.fluid.yaml) | One row per ETS1 installation or ETS2 regulated entity per reporting year: the annual emissions report, its verification and its deadlines. | daily | internal | open |
| DP300 | [EU Taxonomy Alignment Ledger](dp300_eu_taxonomy_alignment_ledger.fluid.yaml) | One row per legal entity, financial year, taxonomy activity, project or asset, and KPI (turnover, CapEx or OpEx). | monthly | confidential | controlled |
| DP301 | [Efficient District Heating Status Assessment](dp301_efficient_district_heating_status_assessment.fluid.yaml) | One row per heat network per calendar year: the efficient-network test result, the criteria period applied and the margin to the next threshold. | monthly | internal | open |
| DP302 | [Emissions Trading Compliance Position](dp302_emissions_trading_compliance_position.fluid.yaml) | One row per emissions trading permit (ETS1 installation or ETS2 regulated entity) and compliance year, in its current state. | daily | confidential | controlled |
| DP303 | [Environmental Permit Compliance](dp303_environmental_permit_compliance.fluid.yaml) | One row per emission limit condition and compliance period (hour, day, month or year, as the condition's averaging period sets), with the validated result against its limit. | daily | internal | open |
| DP304 | [Methane Regulation Annual Report](dp304_methane_regulation_annual_report.fluid.yaml) | One row per reporting legal entity, member state, reporting year and emission source type, with the methane tonnes filed for it. | monthly | internal | open |
| DP305 | [Permit Condition Compliance](dp305_permit_condition_compliance.fluid.yaml) | One row per permit condition, plant and compliance period (a day or a reporting period) of a wind or hydro plant, with curtailment, breaches and energy lost. | daily | confidential | controlled |
| DP306 | [Sustainability Statement Datapoints](dp306_sustainability_statement_datapoints.fluid.yaml) | One row per ESRS datapoint, reporting entity and reporting period, with its value, lineage and assurance status. | monthly | confidential | controlled |
| DP307 | [Thermal Unit Transition Compliance View](dp307_thermal_unit_transition_compliance_view.fluid.yaml) | One row per generating unit per assessment date: its standing against taxonomy, cogeneration, capacity-mechanism, transformation-plan and closure obligations. | monthly | restricted | restricted |

## Finance, Regulation and Governance (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP326 | [Collateral Liquidity Stress Projection](dp326_collateral_liquidity_stress_projection.fluid.yaml) | One row per legal entity, stress scenario, projection date and horizon day. | daily | confidential | controlled |
| DP327 | [Derivatives Regulatory Perimeter Test](dp327_derivatives_regulatory_perimeter_test.fluid.yaml) | One row per legal entity or group, test, asset class and calculation date. | monthly | confidential | controlled |
| DP328 | [Micropollutant Treatment and EPR Cost Ledger](dp328_micropollutant_treatment_and_epr_cost_ledger.fluid.yaml) | One row per urban wastewater treatment plant per financial year. | monthly | confidential | controlled |
| DP329 | [Regulatory Return Submission](dp329_regulatory_return_submission.fluid.yaml) | One row per data item of a regulatory return per regulated licence, reporting period and submission version. | daily | confidential | controlled |
| DP330 | [Retail Receivables Expected Credit Loss](dp330_retail_receivables_expected_credit_loss.fluid.yaml) | One row per receivables segment and reporting date: supply company, commodity, customer type, arrears band, collection stage and protection status, with gross receivables, loss rate, allowance, write-offs and recoveries. | monthly | confidential | controlled |
| DP331 | [Totex Performance Tracker](dp331_totex_performance_tracker.fluid.yaml) | One row per regulated licence, regulatory cost category and regulatory year. | monthly | confidential | controlled |

# ADP: Aggregate data products

The `silver/` folder holds the pack's aggregate data products (ADPs). Conformed domain truth (taxonomy tier: **Domain**): operational event feeds from Redpanda joined to the SDP spines and masters, mastered per business entity, or derived with dbt. Governed Delta tables in Databricks Unity Catalog (`util_silver`).

82 data products. Back to the [pack](../README.md).

## Customer and Retail Energy (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP030 | [Bill Accuracy Exceptions](dp030_bill_accuracy_exceptions.fluid.yaml) | One row per exception raised on a bill before or after issue by CIS validation rules or analytical checks, with its resolution. | daily | confidential | controlled |
| DP031 | [Customer Account Balance Snapshot](dp031_customer_account_balance_snapshot.fluid.yaml) | One row per customer account per daily snapshot date: balance, arrears ageing, credit held, disputed amount and collection stage, conformed from bills, payments, plans, collection actions and complaints. | daily | restricted | restricted |

## Metering and Meter Data (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP053 | [Energy Sharing Allocations](dp053_energy_sharing_allocations.fluid.yaml) | One row per participating metering point, energy community and settlement interval, per allocation run | daily | restricted | restricted |
| DP054 | [Heat Customer Daily Consumption](dp054_heat_customer_daily_consumption.fluid.yaml) | One row per heat connection per calendar day, carrying its validated, estimated or substituted figures | daily | restricted | restricted |
| DP055 | [Metering Point Supply Periods](dp055_metering_point_supply_periods.fluid.yaml) | One row per accounting point and period during which one supplier, balance responsible party and final customer are assigned | daily | restricted | restricted |
| DP056 | [Revenue Protection Cases](dp056_revenue_protection_cases.fluid.yaml) | One row per suspected theft, tamper or unregistered-consumption case, from lead to closure | daily | restricted | restricted |
| DP057 | [Settlement Aggregation Results](dp057_settlement_aggregation_results.fluid.yaml) | One row per metering grid area, balance responsible party, supplier, settlement method (with the profile class for profiled volumes), metering point type, imbalance settlement period and settlement run. | daily | confidential | controlled |
| DP058 | [VEE Exceptions](dp058_vee_exceptions.fluid.yaml) | One row per validation rule failure on a metering point and data period, with its resolution. | daily | internal | open |
| DP059 | [Validated Interval Reads](dp059_validated_interval_reads.fluid.yaml) | One row per metering point, reading type, interval and data version (each re-validation adds a version). | daily | restricted | restricted |
| DP060 | [Validated Register Reads](dp060_validated_register_reads.fluid.yaml) | One row per metering point, register, read date and data version accepted for billing or a market process. | daily | restricted | restricted |

## Electricity Grid and System Operations (13)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP080 | [Balancing Capacity Award](dp080_balancing_capacity_award.fluid.yaml) | One row per awarded balancing capacity bid per product and delivery period. | daily | confidential | controlled |
| DP081 | [Cross-Zonal Capacity Allocation](dp081_cross_zonal_capacity_allocation.fluid.yaml) | One row per bidding-zone border, direction, allocation timeframe and market time unit. | daily | internal | open |
| DP082 | [Customer Interruption Ledger](dp082_customer_interruption_ledger.fluid.yaml) | One row per metering point interrupted in an outage, from its interruption to its own restoration. | hourly | confidential | controlled |
| DP083 | [Customer-to-Network Connectivity](dp083_customer_to_network_connectivity.fluid.yaml) | One row per metering point and connectivity assessment date: the feeder, secondary substation and phase that supply it. | daily | confidential | controlled |
| DP084 | [Distribution Energy Balance and Losses](dp084_distribution_energy_balance_and_losses.fluid.yaml) | One row per balance zone (MV feeder, secondary substation or network area) per calendar month: energy in, energy out and the loss split. | monthly | confidential | controlled |
| DP085 | [Flexibility Activation and Settlement Ledger](dp085_flexibility_activation_and_settlement_ledger.fluid.yaml) | One row per activation of an awarded local flexibility service, with baseline, verified delivery and payment. | daily | confidential | controlled |
| DP086 | [Flexible Connection Curtailment Ledger](dp086_flexible_connection_curtailment_ledger.fluid.yaml) | One row per flexible-connection resource per day: energy curtailed by DSO limits against its connection-agreement terms. | daily | confidential | controlled |
| DP087 | [Flow-Based Capacity Domain](dp087_flow_based_capacity_domain.fluid.yaml) | One row per CNEC per market time unit per capacity calculation run | daily | confidential | controlled |
| DP088 | [Imbalance Settlement Result](dp088_imbalance_settlement_result.fluid.yaml) | One row per balance responsible party, imbalance area and 15-minute imbalance settlement period per settlement run | daily | confidential | controlled |
| DP089 | [Operational Security Analysis Result](dp089_operational_security_analysis_result.fluid.yaml) | One row per monitored network element and contingency per security analysis run, timeframe and scenario time | hourly | restricted | restricted |
| DP090 | [Remedial Action Activation](dp090_remedial_action_activation.fluid.yaml) | One row per remedial action activated per resource or grid element per market time unit | streaming | confidential | controlled |
| DP091 | [System Incident Register](dp091_system_incident_register.fluid.yaml) | One row per power system incident classified on the ENTSO-E Incident Classification Scale | daily | internal | open |
| DP092 | [Voltage Quality Compliance](dp092_voltage_quality_compliance.fluid.yaml) | One row per voltage-monitored point (PQ monitor, substation busbar or smart meter) per assessment week. | daily | confidential | controlled |

## Network Planning and Connections (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP101 | [Connection Queue Register](dp101_connection_queue_register.fluid.yaml) | One row per open connection request in each monthly queue snapshot. | monthly | confidential | controlled |
| DP102 | [Heat Decarbonisation Plan Measure Register](dp102_heat_decarbonisation_plan_measure_register.fluid.yaml) | One row per measure in a heat network decarbonisation plan, per plan version date. | monthly | confidential | controlled |
| DP103 | [Network Headroom and Constraint Forecast](dp103_network_headroom_and_constraint_forecast.fluid.yaml) | One row per network element (transmission substation, primary or secondary transformer, or MV feeder) per planning scenario and forecast year, in each monthly forecast run. | monthly | internal | open |
| DP104 | [Transmission Development Project](dp104_transmission_development_project.fluid.yaml) | One row per transmission development project per published plan edition | daily | confidential | controlled |

## Asset Management (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP118 | [Asset Defect Register](dp118_asset_defect_register.fluid.yaml) | One row per defect found on an asset, from raising to closure, with its current status. | daily | internal | controlled |
| DP119 | [Asset Failure Register](dp119_asset_failure_register.fluid.yaml) | One row per functional failure of an asset, with its failure mode, mechanism, cause and consequences. | daily | internal | controlled |
| DP120 | [Climate Physical Risk Exposure](dp120_climate_physical_risk_exposure.fluid.yaml) | One row per asset or site, climate hazard, scenario and time horizon, per assessment date. | monthly | internal | controlled |
| DP121 | [F-Gas Equipment Log](dp121_f_gas_equipment_log.fluid.yaml) | One row per F-gas event on one item of equipment: fill at installation, top-up, recovery, leak check, leak repair, repair re-check, leak-detection-system check or decommissioning. | daily | restricted | restricted |
| DP122 | [F-Gas Equipment Register](dp122_f_gas_equipment_register.fluid.yaml) | One row per fluorinated-gas equipment item per calendar year in which it held F-gas, with its year-end charge, gas added and recovered, leak checks and estimated release. | daily | internal | open |
| DP123 | [Gas Turbine Operating Hours and Inspection Tracker](dp123_gas_turbine_operating_hours_and_inspection_tracker.fluid.yaml) | One row per gas turbine per day: fired hours, starts and trips accumulated into equivalent operating hours, and the next inspection due. | daily | internal | open |
| DP124 | [Heat Network Leak and Failure Register](dp124_heat_network_leak_and_failure_register.fluid.yaml) | One row per detected leak, pipe failure or insulation fault on a heat network, from first alarm to repair. | daily | internal | controlled |
| DP125 | [OEM Service Agreement Register](dp125_oem_service_agreement_register.fluid.yaml) | One row per OEM or independent service agreement covering one generating plant, current terms; a fleet-wide contract is recorded as one agreement per plant. | monthly | confidential | controlled |
| DP126 | [Overhead Line Vegetation Risk](dp126_overhead_line_vegetation_risk.fluid.yaml) | One row per overhead line span per vegetation survey. | daily | internal | controlled |
| DP127 | [Pipeline Hydrogen Readiness Assessments](dp127_pipeline_hydrogen_readiness_assessments.fluid.yaml) | One row per pipeline segment per hydrogen-readiness assessment, so each segment keeps its history of verdicts. | monthly | confidential | controlled |

## Generation and Plant Operations (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP146 | [Curtailment Compensation Claims](dp146_curtailment_compensation_claims.fluid.yaml) | One row per compensable curtailment or redispatch instruction per generating unit (DP132 instructions with a compensation regime other than NONE), with the lost energy and the compensation claimed and received. | daily | confidential | controlled |
| DP147 | [Grid Code Compliance Register](dp147_grid_code_compliance_register.fluid.yaml) | One row per generating unit per grid-code requirement, holding its current compliance status and the evidence behind it; the register is rebuilt each day. | daily | confidential | controlled |
| DP148 | [Renewable Availability Interval Ledger](dp148_renewable_availability_interval_ledger.fluid.yaml) | One row per turbine, inverter or hydro unit per 10-minute interval, allocated to one availability category. | hourly | confidential | controlled |
| DP149 | [Renewable Production Forecast](dp149_renewable_production_forecast.fluid.yaml) | One row per generating unit per forecast issue time per 15-minute delivery period. | hourly | confidential | controlled |
| DP150 | [System Service Delivery and Settlement Ledger](dp150_system_service_delivery_and_settlement_ledger.fluid.yaml) | One row per generating unit per service per settlement period: committed, activated or redispatched volume, the amount due and the amount settled. | daily | confidential | controlled |
| DP151 | [Unit Availability Daily Book](dp151_unit_availability_daily_book.fluid.yaml) | One row per generating unit per day: declared availability status and the day's energy losses by category. | daily | confidential | controlled |
| DP152 | [Unit Performance and Heat Rate Daily](dp152_unit_performance_and_heat_rate_daily.fluid.yaml) | One row per generating unit per day: fuel energy in, net energy out, heat rate and efficiency against the expected value. | daily | confidential | controlled |

## Energy Trading and Risk (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP173 | [Counterparty Credit Exposure](dp173_counterparty_credit_exposure.fluid.yaml) | One row per counterparty netting set and exposure date. | daily | confidential | controlled |
| DP174 | [Daily Mark-to-Market Valuation](dp174_daily_mark_to_market_valuation.fluid.yaml) | One row per trade and valuation date. | daily | confidential | controlled |
| DP175 | [Forward Price Curves](dp175_forward_price_curves.fluid.yaml) | One row per curve, delivery period, curve date and re-mark version of the official end-of-day curve set. | daily | confidential | controlled |
| DP176 | [Gas Import Contract Compliance Register](dp176_gas_import_contract_compliance_register.fluid.yaml) | One row per gas import supply contract (pipeline or LNG) per reporting year. | monthly | confidential | controlled |
| DP177 | [Guarantee of Origin Certificate Ledger](dp177_guarantee_of_origin_certificate_ledger.fluid.yaml) | One row per GO bundle per registry transaction (issue, transfer, cancellation or expiry). | daily | confidential | controlled |
| DP178 | [Net Open Position](dp178_net_open_position.fluid.yaml) | One row per portfolio, commodity, market area, delivery month (or finer period), contract type and position date. | daily | confidential | controlled |
| DP179 | [PPA Contract Register](dp179_ppa_contract_register.fluid.yaml) | One row per power purchase agreement (bought or sold, physical or virtual), current terms. | daily | confidential | controlled |
| DP180 | [PPA Delivery and Settlement](dp180_ppa_delivery_and_settlement.fluid.yaml) | One row per PPA and settlement period, holding contracted and delivered energy, captured price, curtailment treatment and the settlement amount. | daily | confidential | controlled |
| DP181 | [Retail Hedge Position](dp181_retail_hedge_position.fluid.yaml) | One row per retail portfolio, commodity, delivery month and position date: forecast customer demand, fixed-price commitments, hedges allocated and the open position. | daily | confidential | controlled |
| DP182 | [Support Scheme Award Register](dp182_support_scheme_award_register.fluid.yaml) | One row per support award or contract for a generating unit, current version | daily | confidential | controlled |

## Gas and Hydrogen Networks (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP205 | [Gas Network Energy Balance and Shrinkage](dp205_gas_network_energy_balance_and_shrinkage.fluid.yaml) | One row per gas network area (gas balancing zone or gas network licence area) per gas day | daily | internal | open |
| DP206 | [Methane Emissions Inventory by Source](dp206_methane_emissions_inventory_by_source.fluid.yaml) | One row per emission source per reporting year per quantification method | monthly | internal | open |

## Water and Wastewater (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP226 | [DMA Night Flow Analysis](dp226_dma_night_flow_analysis.fluid.yaml) | One row per district metered area per night analysed, from inlet flows, pressures and legitimate night use. | daily | internal | open |
| DP227 | [Drinking Water Safety Risk Register](dp227_drinking_water_safety_risk_register.fluid.yaml) | One row per hazardous event assessed for a catchment, supply-system or domestic-distribution element, per version of its risk assessment. | daily | confidential | controlled |

## Heat, E-Mobility and Distributed Energy (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP251 | [Charging Session Settlement](dp251_charging_session_settlement.fluid.yaml) | One row per charging session on the group's points that is paid ad hoc or billed to a roaming partner, with its tariff, payment or charge detail record reconciled. | daily | confidential | controlled |
| DP252 | [Flexibility Delivery Settlement](dp252_flexibility_delivery_settlement.fluid.yaml) | One row per activation per aggregation unit per imbalance settlement period (15 minutes). | daily | confidential | controlled |
| DP253 | [Heat Network Energy Balance](dp253_heat_network_energy_balance.fluid.yaml) | One row per heat network per calendar day: heat injected, heat delivered, losses, pumping electricity and make-up water. | daily | internal | open |
| DP254 | [Heat Supply Interruption Register](dp254_heat_supply_interruption_register.fluid.yaml) | One row per interruption or degradation of heating, cooling or hot water supply on a network, planned or unplanned. | hourly | internal | open |

## Work Management and Supply Chain (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP271 | [Competence and Authorisation Register](dp271_competence_and_authorisation_register.fluid.yaml) | One row per competence, certificate or safety authorisation held by a field worker per status change (grant, renewal, entry into the 90-day expiry window, expiry, suspension or revocation); current_version_flag marks the current status. | daily | restricted | restricted |
| DP272 | [Long-Lead Equipment Pipeline](dp272_long_lead_equipment_pipeline.fluid.yaml) | One row per long-lead equipment unit or reserved manufacturing slot per version: a new version whenever its commitment, order line, project, dates or float change; current_version_flag marks the latest. | daily | confidential | controlled |

## Health, Safety and Security (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP278 | [Cyber and Resilience Designations](dp278_cyber_and_resilience_designations.fluid.yaml) | One row per designation of a group legal entity in a member state under NIS2, CER or the cybersecurity network code, with its validity dates. | daily | internal | controlled |
| DP279 | [Hours Worked Ledger](dp279_hours_worked_ledger.fluid.yaml) | One row per legal entity, site, person category, contractor firm and calendar month. | monthly | internal | open |
| DP280 | [OT Vulnerability Findings](dp280_ot_vulnerability_findings.fluid.yaml) | One row per vulnerability finding on an OT cyber asset, from detection to closure, in its current state. | hourly | restricted | restricted |
| DP281 | [Seveso Establishment Register](dp281_seveso_establishment_register.fluid.yaml) | One row per Seveso establishment operated by a group entity, in its current tier determination. | daily | internal | open |

## Sustainability and Environment (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP292 | [Combustion Plant Emission Compliance Daily](dp292_combustion_plant_emission_compliance_daily.fluid.yaml) | One row per monitored stack (one emission source, or the common stack of a combustion plant), pollutant and day: the validated daily average, the monthly average to date and the permit limit it is tested against. | daily | internal | open |
| DP293 | [ETS Source Stream Emissions Monthly](dp293_ets_source_stream_emissions_monthly.fluid.yaml) | One row per ETS installation source stream (or ETS2 fuel stream) per calendar month, calculated by the approved monitoring-plan method. | monthly | confidential | controlled |
| DP294 | [GHG Emissions Ledger](dp294_ghg_emissions_ledger.fluid.yaml) | One row per emission source or Scope 3 activity, greenhouse gas and reporting month. | monthly | confidential | controlled |
| DP295 | [Heat Supply Mix and Emissions Ledger](dp295_heat_supply_mix_and_emissions_ledger.fluid.yaml) | One row per heat network per calendar month: heat going into the network by EED energy class and fuel, and the GHG emissions attributed to heat. | monthly | internal | open |
| DP296 | [Permit Condition Register](dp296_permit_condition_register.fluid.yaml) | One row per condition of a permit, expressed as a machine-readable operating constraint, current version | daily | internal | open |
| DP297 | [Water and Wastewater Works Energy and GHG Balance](dp297_water_and_wastewater_works_energy_and_ghg_balance.fluid.yaml) | One row per water or wastewater treatment works per calendar month. | monthly | internal | open |
| DP332 | [Protected Area Overlaps](dp332_protected_area_overlaps.fluid.yaml) | One row per operational site or enterprise asset and protected or key biodiversity area it lies in or near, per screening date. | monthly | internal | open |

## Finance, Regulation and Governance (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP319 | [AI System Inventory](dp319_ai_system_inventory.fluid.yaml) | One row per AI system the group develops or deploys, merged on ai_system_id so each row holds the system's current register entry. | daily | restricted | restricted |
| DP320 | [Allowed Revenue Calculation](dp320_allowed_revenue_calculation.fluid.yaml) | One row per regulated licence, regulatory year, revenue building block and version (determined, outturn or forecast). | monthly | confidential | controlled |
| DP321 | [Hedge Relationship Register](dp321_hedge_relationship_register.fluid.yaml) | One row per designated hedge relationship and assessment date. | daily | confidential | controlled |
| DP322 | [Regulatory Asset Base Roll-Forward](dp322_regulatory_asset_base_roll_forward.fluid.yaml) | One row per regulated licence, regulatory asset class, regulatory year and version (actual, forecast or scenario). | monthly | confidential | controlled |
| DP323 | [Regulatory Cost Allocation Ledger](dp323_regulatory_cost_allocation_ledger.fluid.yaml) | One row per allocated amount of a journal line to a receiving activity, regulated licence and regulatory cost category in a fiscal period. | daily | confidential | controlled |
| DP324 | [Regulatory Obligation Register](dp324_regulatory_obligation_register.fluid.yaml) | One row per regulatory obligation of a regulated licence or legal entity, current version. | daily | confidential | controlled |
| DP325 | [Work Order Cost Lines](dp325_work_order_cost_lines.fluid.yaml) | One row per cost line posted to a work order in the ERP (labour, contractor, material, vehicle or overhead), by posting date; a correction is a later reversing line. | daily | confidential | controlled |

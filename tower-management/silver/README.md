# ADP: Aggregate data products

The `silver/` folder holds the pack's aggregate data products (ADPs). Conformed domain truth (taxonomy tier: **Domain**): operational event feeds from Redpanda joined to the SDP spines and masters, mastered per business entity, or derived with dbt. Governed Delta tables in Databricks Unity Catalog (`towerco_silver`).

66 data products. Back to the [pack](../README.md).

## Asset and Infrastructure Management (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP002 | [Structural Capacity](dp002_structural_capacity.fluid.yaml) | One row per tower site, holding its latest accepted structural assessment and remaining colocation headroom. | daily | internal | controlled |
| DP003 | [Power Inventory](dp003_power_inventory.fluid.yaml) | One row per power asset installed on a site, holding its current rated attributes and condition. | daily | internal | controlled |
| DP029 | [Tower Appurtenance Inventory](dp029_tower_appurtenance_inventory.fluid.yaml) | One row per antenna, radio, dish or mount measured on a structure in the site's latest accepted full-coverage survey, matched to the tenancy and equipment model it belongs to. | daily | confidential | controlled |

## Tenancy and Commercial (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP005 | [Active Tenancy](dp005_active_tenancy.fluid.yaml) | One row per tenancy (site and tenant pair), holding its current equipment, occupancy and commercial state. | hourly | confidential | controlled |
| DP035 | [Site Application Pipeline](dp035_site_application_pipeline.fluid.yaml) | One row per tenant site application (a new colocation, an amendment or an equipment swap on an existing site), holding its current stage, stage timestamps, linked quote, structural and power check outcome and permit status. | hourly | confidential | controlled |
| DP036 | [Tenancy Amendments](dp036_tenancy_amendments.fluid.yaml) | One row per approved amendment to a tenancy's equipment, space or power entitlement, with its load and power deltas, pricing, structural approval, effective date and current status. | daily | confidential | controlled |
| DP037 | [Tenancy Equipment Entitlements](dp037_tenancy_equipment_entitlements.fluid.yaml) | One row per tenancy and equipment line of its contracted schedule, holding the entitled quantity and model against the site's latest accepted survey and the excess found, as of the latest daily build. | daily | confidential | controlled |
| DP038 | [Operator Rollout Demand](dp038_operator_rollout_demand.fluid.yaml) | One row per operator rollout or densification demand item and forecast cycle (an item recurs in every cycle whose plan carries it), matched to a candidate TowerCo site, a build-to-suit project or a small-cell build. | daily | confidential | controlled |
| DP039 | [Tenancy Charge Schedule](dp039_tenancy_charge_schedule.fluid.yaml) | One row per tenancy, recurring price component and contract month, from commencement to the end of the current term, with the contracted amount after escalation. | daily | confidential | controlled |
| DP040 | [Infrastructure Sharing Access Register](dp040_sharing_access_register.fluid.yaml) | One row per regulated access request or notifiable tenancy event and the sharing obligation it triggers, with its legal deadline, the response or notice made and the evidence of equal treatment. | daily | confidential | controlled |

## Real Estate and Permitting (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP008 | [Compliance Permits](dp008_compliance_permits.fluid.yaml) | One row per permit per site, holding its current validity and compliance state. | daily | internal | controlled |
| DP054 | [BTS Delivery Tracker](dp054_bts_delivery_tracker.fluid.yaml) | One row per build-to-suit search ring, holding its stage dates from order receipt through candidate approval, lease signature and permit grant to ready for service, its cycle and permitting days, its slippage against the tenant's committed RFS date, its current blocker and its delivery stage. | daily | confidential | controlled |
| DP055 | [Ground Rent Ledger](dp055_ground_rent_ledger.fluid.yaml) | One row per ground or rooftop lease and rent period, holding the contractual rent due against the payments matched to it, its settlement status and hold reason, and any arrears, overpayment, duplicate or post-expiry payment. | daily | confidential | controlled |
| DP056 | [Ground Lease Position](dp056_ground_lease_position.fluid.yaml) | One row per ground or rooftop lease, holding its mastered current and final term, remaining options and next notice date, rent in force and arrears, escalation, revenue-share and restoration obligations, dispute state and remaining land control. | daily | confidential | controlled |
| DP057 | [Site Permit Requirements](dp057_site_permit_requirements.fluid.yaml) | One row per site and required permit type, holding the rule that requires it, whether a valid permit or a live application covers it, and the type, date and days remaining of its next legal deadline. | daily | internal | controlled |

## Energy and Fuel Logistics (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP010 | [Fuel Logistics](dp010_fuel_logistics.fluid.yaml) | One row per fuel event (tank reading, consumption check, theft alert, dispatch, delivery) per site. | streaming | internal | controlled |
| DP066 | [Generator Run Sessions](dp066_generator_run_sessions.fluid.yaml) | One row per generator run session, from engine start to stop on one generator, with its start trigger (grid loss, quality drop, battery low, schedule, test, manual), duration, energy produced and fuel burned. | streaming | internal | open |
| DP067 | [Grid Outage Episodes](dp067_grid_outage_episodes.fluid.yaml) | One row per grid outage episode at a site, from loss of mains to its restoration, with its duration, type, evidence and how the site load was carried meanwhile. | hourly | internal | open |
| DP068 | [Battery Health Register](dp068_battery_health_register.fluid.yaml) | One row per battery bank per day, holding its measured state of health and how it was obtained, cycling, deepest discharge, peak temperature, estimated remaining autonomy and presence. | daily | internal | controlled |
| DP069 | [Site Energy Daily Balance](dp069_site_energy_daily_balance.fluid.yaml) | One row per site per local calendar day, holding reconciled energy by source (grid, generator, solar, battery), telecom load, tenant-metered load and the unexplained gap. | daily | internal | open |
| DP070 | [Energy Service Terms](dp070_energy_service_terms.fluid.yaml) | One row per tenancy energy schedule version, holding the energy arrangement (pass-through, fixed allowance, power as a service), recovery basis, indexation, who settles the grid bill and who reports the site energy emissions. | daily | confidential | controlled |
| DP071 | [Site Energy Cost Ledger](dp071_site_energy_cost_ledger.fluid.yaml) | One row per site, calendar month and energy cost element (grid energy, demand charge, fixed charge, taxes and fees, diesel, delivery, generator rental), split by grid supply point where a site has more than one, with quantity, unit cost, amount, reference price and price source. | daily | confidential | controlled |
| DP072 | [Tenant Energy Allocation](dp072_tenant_energy_allocation.fluid.yaml) | One row per tenancy per settlement month, holding the tenancy's metered or allocated energy, the method used, its share of site energy by source, diesel and cost, and the amount recoverable under its terms. | daily | confidential | controlled |
| DP073 | [GHG Activity Ledger](dp073_ghg_activity_ledger.fluid.yaml) | One row per emission source per site (or corporate source), month, scope category and accounting method (location- or market-based) in one inventory version, with activity data, the factor applied and tonnes CO2e. | monthly | internal | controlled |
| DP074 | [Decarbonisation Targets and Glidepath](dp074_decarbonisation_glidepath.fluid.yaml) | One row per decarbonisation target version and glidepath year, holding the base year and value, the value the path to 2040 net zero allows that year and the actual to date. | monthly | confidential | controlled |

## Operations and AI Uptime (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP013 | [Maintenance Tickets](dp013_maintenance_tickets.fluid.yaml) | One row per maintenance ticket, holding its current dispatch, resolution and SLA state. | streaming | internal | controlled |
| DP085 | [NOC Alarm Lifecycle](dp085_noc_alarm_lifecycle.fluid.yaml) | One row per alarm instance, pairing the raise, acknowledge and clear events of one fault on one site device, with its canonical fault code, durations and correlation parent, at its current state. | streaming | internal | open |
| DP086 | [Site Service Profile](dp086_site_service_profile.fluid.yaml) | One row per site, holding its current operations profile: maintenance cluster, O&M contractor, spares hub and travel time, access rules, tenant SLA class and hazard class. | daily | confidential | controlled |
| DP087 | [Planned Work Notifications](dp087_planned_work_notifications.fluid.yaml) | One row per planned work window at a site and its notification to the site's tenants, with the notice given against the strictest contracted notice period, the actual start and finish and the outcome. | hourly | confidential | controlled |
| DP088 | [Site Outage Incidents](dp088_site_outage_incidents.fluid.yaml) | One row per correlated site outage, from the first service-affecting alarm to confirmed restoration, with its root alarm, primary cause, tenancies hit and SLA exclusion class, at its current state. | streaming | internal | controlled |
| DP089 | [Preventive Maintenance Plan](dp089_preventive_maintenance_plan.fluid.yaml) | One row per planned preventive task occurrence (one due instance of one PM task on a site or power asset), holding its due date, completion, the work order and visit that did it, and its compliance state. | daily | internal | controlled |
| DP090 | [Field Visits](dp090_field_visits.fluid.yaml) | One row per technician visit to a site (one truck roll), linked to the work order it was dispatched for, with travel, time on site, access outcome, result and first-time fix. | streaming | confidential | controlled |
| DP091 | [Asset Failure Records](dp091_asset_failure_records.fluid.yaml) | One row per confirmed functional failure (critical or degraded) of a power, cooling or monitoring asset, with failure mode, mechanism, detection and repair, coded to ISO 14224 for reliability analysis. | daily | internal | open |
| DP092 | [Site Climate Hazard Exposure](dp092_site_climate_hazard_exposure.fluid.yaml) | One row per site and hazard type (high wind, heavy rain, river flood, coastal flood, lightning, snow and ice, other), holding its exposure class, the past year's peaks and warnings, any warning in force and its hardening status. | hourly | internal | open |
| DP093 | [Site Security Incidents](dp093_site_security_incidents.fluid.yaml) | One row per confirmed security incident at a site (theft, vandalism or intrusion), holding its current loss, outage impact, response time and police reference. | streaming | restricted | restricted |

## Finance and Expansion (11)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP016 | [Tenant Billing](dp016_tenant_billing.fluid.yaml) | One row per invoice line per tenancy per billing month. | daily | restricted | restricted |
| DP017 | [Capex Pipeline](dp017_capex_pipeline.fluid.yaml) | One row per capex project, holding its current budget, milestone and schedule state. | daily | confidential | controlled |
| DP100 | [Acquired Site Onboarding](dp100_acquired_site_onboarding.fluid.yaml) | One row per acquired site per acquisition, holding the seller's site reference and declared tenancies from its latest tape, its match to the Site Master and its onboarding state across structure, ground lease, permits, power, tenancies and anchor billing. | daily | confidential | controlled |
| DP101 | [Billing Dispute Cases](dp101_billing_dispute_cases.fluid.yaml) | One row per billing dispute case a tenant raises against an invoice, a service credit or a contract calculation, holding its current state, disputed, withheld and reserved amounts, root cause and resolution. | daily | confidential | controlled |
| DP102 | [Tenant Lease Revenue Schedule](dp102_tenant_lease_revenue_schedule.fluid.yaml) | One row per tenancy per accounting month from commencement to the current month, holding billed, recognised (straight-line) and deferred revenue, split into lease and non-lease components. | daily | confidential | controlled |
| DP103 | [Ground Lease IFRS 16 Ledger](dp103_ground_lease_ifrs16_ledger.fluid.yaml) | One row per capitalised ground or rooftop lease per accounting month, holding its right-of-use asset, lease liability, interest, depreciation and remeasurements. | monthly | confidential | controlled |
| DP104 | [Site Cost Ledger](dp104_site_cost_ledger.fluid.yaml) | One row per site, accounting month and cost category, holding the cost assigned to the site in functional currency and euro, reconciled to the general ledger. | monthly | confidential | controlled |
| DP105 | [Management P&L by Entity](dp105_management_pnl_entity.fluid.yaml) | One row per legal entity, accounting month, management line item and definition version, mapped from the posted group IFRS ledger through the chart-of-accounts mapping. | daily | confidential | controlled |
| DP106 | [Tenant Credit Exposure](dp106_tenant_credit_exposure.fluid.yaml) | One row per tenant legal entity, TowerCo legal entity and daily snapshot date, holding aged receivables, accrued revenue, contracted future revenue and the IFRS 9 expected credit loss, in euro. | daily | confidential | controlled |
| DP107 | [Group Cash Transfer Register](dp107_group_cash_transfer_register.fluid.yaml) | One row per group cash transfer request (dividend, shareholder-loan interest or principal, management fee, debt service) by a group legal entity, at its current state, with the amounts, the rate obtained, the approval status and whether it needs a currency conversion. | daily | confidential | controlled |
| DP108 | [Net Debt and Liquidity Position](dp108_net_debt_liquidity.fluid.yaml) | One row per legal entity, currency and position date, holding cash (free, restricted, committed), third-party debt drawn and undrawn, IFRS 16 lease liabilities and net debt, with the covenant net debt and EBITDA that covenant headroom is measured on, in euro. | daily | confidential | controlled |

## Connectivity and Edge Services (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP125 | [Neutral Host Service Configuration](dp125_neutral_host_services.fluid.yaml) | One row per hosted service: one tenancy's carriers in one 3GPP band on one sector of a venue DAS system or small-cell node, at its current configuration, with technology, sharing mode, RF power and the point-of-interface port. | daily | confidential | controlled |
| DP126 | [Backhaul and Transport Links](dp126_backhaul_transport_links.fluid.yaml) | One row per backhaul or transport link serving a tenant at a site or a node (fibre, microwave, satellite or leased line), at its current state, with its medium, provider, capacity, far end or fibre route, and the date it was last verified. | daily | confidential | controlled |
| DP127 | [Neutral Host Capacity Headroom](dp127_neutral_host_capacity.fluid.yaml) | One row per venue DAS system or small-cell site per snapshot date, holding its tenancies on air and its spare operator slots, POI ports, sectors, bands, RF power, electrical power and transport capacity, with the constraint that would block another operator. | daily | confidential | controlled |
| DP128 | [Small Cell Deployment Tracker](dp128_small_cell_deployment.fluid.yaml) | One row per node build order, at its current state, holding its stage dates (permit, power, transport, install, integration to on air), its build stage and current blocker, the committed on-air date and the slippage against it. | daily | confidential | controlled |
| DP129 | [Coverage Outage Impact](dp129_coverage_outage_impact.fluid.yaml) | One row per service-affecting element outage on a venue DAS or small-cell system, per coverage zone it took out and per hosted tenancy carried there, weighted by the share of the system's coverage lost. | hourly | confidential | controlled |
| DP130 | [Fibre Faults and Repairs](dp130_fibre_faults.fluid.yaml) | One row per fibre fault (cable cut, strand break or degradation needing repair) on a route, from detection to accepted permanent repair, with its location on the route, the circuits and tower sites it hit and its repair cost, at its current state. | streaming | confidential | controlled |
| DP131 | [Fibre Capacity and Utilisation](dp131_fibre_capacity.fluid.yaml) | One row per in-service fibre route per daily snapshot date, holding its strands by assignment state, tested and sellable spare, wavelengths in service, spare fibre-km and the forecast exhaust date. | daily | internal | open |
| DP132 | [Edge Capacity and Utilisation](dp132_edge_capacity.fluid.yaml) | One row per edge facility per day, holding its built, sold, reserved and free rack positions, its design, sold, reserved, drawn and free IT power, cooling and host-site supply headroom, and the day's facility and IT energy behind power usage effectiveness. | hourly | internal | open |

## Health, Safety, Environment and EMF (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP142 | [RF Emitter Configuration](dp142_rf_emitter_configuration.fluid.yaml) | One row per configuration version of a tenant transmitter at a site (one antenna radiating one band and technology), holding its frequency, power, height, azimuth and tilt and whether it is proposed, in service or superseded. | daily | confidential | controlled |
| DP143 | [EMF Compliance Assessments](dp143_emf_compliance_assessments.fluid.yaml) | One row per signed-off EMF compliance assessment of the all-tenant configuration of a site or of a small-cell or DAS node, holding the method, the limit basis, the cumulative exposure ratio against the applicable limit and the public and occupational exclusion zones. | daily | internal | controlled |
| DP144 | [Permits to Work](dp144_permits_to_work.fluid.yaml) | One row per permit to work issued for a job at a site (climb, electrical, hot work, RF shutdown and other high-risk work), held at its latest state with the crew, the controls verified and the closure. | streaming | restricted | restricted |
| DP145 | [Statutory Inspection Schedule](dp145_statutory_inspection_schedule.fluid.yaml) | One row per site and inspection regime (structural condition, lightning protection and earthing, fall arrest, EMF reassessment, aviation lighting, fire safety including pressurised suppression cylinders, fuel containment), holding the last evidenced inspection, the interval applied, the next due date and the due status, at its current state. | daily | internal | controlled |
| DP146 | [HSE Corrective Actions](dp146_hse_corrective_actions.fluid.yaml) | One row per corrective, preventive or containment action raised from an incident, inspection finding, EMF assessment, grievance, regulator finding or HSE audit, holding its owner role, responsible contractor, due date, completion and effectiveness verification, at its current state. | hourly | internal | controlled |

## Field Workforce and Supply Chain (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP154 | [Spare Parts Stock Position](dp154_spare_parts_stock.fluid.yaml) | One row per material, stock location (central warehouse, regional hub, technician van or site store) and day with stock, reservations, stock due in or a reorder point, holding end-of-day on-hand, reserved and in-transit stock against the minimum (reorder point). | daily | confidential | controlled |

## Risk, Governance and Corporate Functions (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP160 | [AI System Register](dp160_ai_system_register.fluid.yaml) | One row per AI system or agent record version from the AI governance workflow (CDC), holding the registered release, purpose, sourcing, autonomy level, risk class, accountable owner, named overseer, the data products it reads, latest evaluation and approval state; each new release is a new version. | daily | restricted | restricted |
| DP161 | [OT Vulnerability Exposure](dp161_ot_vulnerability_exposure.fluid.yaml) | One row per site device, vulnerability and scan: what one vulnerability assessment run found on one device, with its severity, known exploitation, exposure path and remediation due date and state. | daily | restricted | restricted |
| DP162 | [Regulatory Obligations Register](dp162_regulatory_obligations.fluid.yaml) | One row per regulatory or licence obligation binding one TowerCo legal entity in one jurisdiction, with its source instrument and article, requirement, deadline rule, next due date, owner, compliance status and evidence. | daily | confidential | controlled |
| DP163 | [Regulator Interactions Log](dp163_regulator_interactions.fluid.yaml) | One row per submission, notification, fee payment, information request, inspection, finding, penalty or approval exchanged between a TowerCo entity and a regulator, at its latest status. | hourly | confidential | controlled |
| DP164 | [Personal Data Processing Register](dp164_personal_data_processing.fluid.yaml) | One row per personal-data processing activity and jurisdiction at its latest reviewed version: purpose, lawful basis, data categories, hosting and transfers, data protection impact assessment and its review, retention, breach-notice deadline and the data products that hold the data. | daily | internal | controlled |
| DP165 | [Risk and Control Register](dp165_risk_control_register.fluid.yaml) | One row per risk, control and assessment period, holding the risk's inherent and residual ratings, the control's design, category, materiality and linked obligation, its test result, open findings and attributed incidents, and the products that evidence it. | daily | restricted | restricted |

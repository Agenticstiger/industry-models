# SDP: Source-aligned data products

The `bronze/` folder holds the pack's source-aligned data products (SDPs). Immutable events and mastered records as emitted by the operational systems, the master-data hub and the IoT estate (taxonomy tier: **Source**), accepted from Redpanda Kafka topics (`builds[].pattern: acquisition`, `source.kind: kafka`, continuous, at-least-once with a DLQ) and landed as governed Delta tables in Databricks Unity Catalog (`towerco_bronze`).

72 data products. Back to the [pack](../README.md).

## Asset and Infrastructure Management (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP001 | [Site Master](dp001_site_master.fluid.yaml) | One row per tower site, holding its current registered physical and administrative attributes. | streaming | internal | open |
| DP027 | [Structural Inspection Findings](dp027_structural_inspection_findings.fluid.yaml) | One row per finding recorded in a structural or safety inspection of a structure (corrosion, loose bolts, foundation, guy tension, lightning protection, climbing system), with severity and due date, at its latest state; an inspection that finds nothing files one NO_DEFECT row, so every completed inspection is on record. | hourly | confidential | controlled |
| DP028 | [Reality Capture Surveys](dp028_reality_capture_surveys.fluid.yaml) | One row per drone, laser-scan or climber survey delivered for a structure, with its method, coverage, accuracy and acceptance, at its latest engineering review state. | daily | internal | controlled |

## Tenancy and Commercial (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP004 | [Master Lease Agreements](dp004_master_lease_agreements.fluid.yaml) | One row per master lease agreement version with an anchor or colocation tenant, as committed in the contract system. | streaming | restricted | restricted |
| DP030 | [MLA Clause Register](dp030_mla_clause_register.fluid.yaml) | One row per version of an abstracted master lease agreement clause (term, renewal, termination, exclusivity, volume commitment, change of control, most-favoured terms) with its structured values, as committed in the contract lifecycle management system; current_version_flag marks each clause's latest version. | streaming | confidential | controlled |
| DP031 | [MLA Price Schedule](dp031_mla_price_schedule.fluid.yaml) | One row per MLA version, price component (base rent, loading, ground space, power or one-time fee), pricing tier, charge unit and effective period, with its rate, included allowance and escalator. | daily | confidential | controlled |
| DP032 | [MLA Service Level Schedule](dp032_mla_service_level_schedule.fluid.yaml) | One row per MLA version, SLA metric, site SLA class and penalty band, with its target, measurement period, exclusions, penalty rate and cap as abstracted from the agreement. | streaming | confidential | controlled |
| DP033 | [Colocation Quotes](dp033_colocation_quotes.fluid.yaml) | One row per quote version issued to a tenant for a site (new colocation or amendment), with its quoted and rate-card price, one-time fees, equipment load, power allowance, validity and current status. | hourly | confidential | controlled |
| DP034 | [Tenancy Lifecycle Events](dp034_tenancy_lifecycle_events.fluid.yaml) | One row per tenancy lifecycle event (order, installation, on-air, billing commencement, amendment, suspension, termination notice, renewal, relocation, decommissioning or termination), as emitted once by the CRM tenancy order system and never updated. | streaming | confidential | controlled |

## Real Estate and Permitting (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP007 | [Landlord Contracts](dp007_landlord_contracts.fluid.yaml) | One row per ground lease version with a landlord, as committed in the real-estate system. | streaming | restricted | restricted |
| DP046 | [BTS Orders and Search Rings](dp046_bts_search_rings.fluid.yaml) | One row per search ring version a tenant issues under a build-to-suit order, with its nominal point, search radius, required antenna height and committed ready-for-service date. | daily | confidential | controlled |
| DP047 | [Land Parcels and Title](dp047_land_parcels.fluid.yaml) | One row per land parcel version under a site or BTS candidate, with its registry title reference, registered owner, area, encumbrances and title status from the latest land registry search. | streaming | confidential | controlled |
| DP048 | [Lease Clause Abstracts](dp048_lease_clause_abstracts.fluid.yaml) | One row per abstracted clause of a ground or rooftop lease version (term, renewal option, termination right, escalation, access, restoration and the other clause types), with its structured values and source page. | daily | confidential | controlled |
| DP049 | [Permit Applications](dp049_permit_applications.fluid.yaml) | One row per permit application or regulatory filing to one authority (new site, modification, renewal, regularisation, in-building works filing or small-cell notification), holding its authority, legal deadline and status. | daily | internal | open |
| DP050 | [Rights of Way and Wayleaves](dp050_rights_of_way.fluid.yaml) | One row per right-of-way, wayleave, pole-attachment, duct or street-furniture agreement version, with its grantor, scope, fees and term, as committed in the real-estate system. | streaming | confidential | controlled |
| DP051 | [Street Furniture Candidates](dp051_street_furniture_candidates.fluid.yaml) | One row per street furniture asset (streetlight, pole, bus shelter, kiosk, building edge) offered by its owner or surveyed for small-cell attachment, holding its latest location, power, fibre distance and suitability. | daily | internal | open |
| DP052 | [Venue Owner Agreements](dp052_venue_owner_agreements.fluid.yaml) | One row per venue owner agreement version: rights granted, exclusivity, revenue share, term and settlement basis, as committed in the contract system. | streaming | confidential | controlled |
| DP053 | [Site Document Register](dp053_site_document_register.fluid.yaml) | One row per change record of a controlled document version held for a site, lease, permit or project (title deed, lease, permit, drawing, as-built, certificate), with its validity, as registered in the document management system. | streaming | internal | controlled |

## Energy and Fuel Logistics (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP009 | [Smart Meters](dp009_smart_meters.fluid.yaml) | One row per meter reading interval per site, as emitted by the site energy controller. | streaming | internal | open |
| DP061 | [Energy Supply and Metering Points](dp061_energy_metering_points.fluid.yaml) | One row per metering point version (grid supply, generator output or fuel flow, solar, battery, rectifier, cooling or tenant sub-meter channel), with its utility account, contracted supply capacity, tariff and the tenancy it measures. | daily | internal | controlled |
| DP062 | [Utility Bill Lines](dp062_utility_bill_lines.fluid.yaml) | One row per utility bill line (energy by tariff band, demand, fixed, tax or levy, export credit, adjustment or late-payment charge) per supply account and billing period, as captured from the utility's bill. | daily | confidential | controlled |
| DP063 | [Fuel Purchase Documents](dp063_fuel_purchase_documents.fluid.yaml) | One row per diesel purchase order line, goods receipt line or supplier invoice or credit note line for fuel delivered to sites, as posted in the ERP. | daily | confidential | controlled |
| DP064 | [Energy Prices and Tariffs](dp064_energy_prices_tariffs.fluid.yaml) | One row per energy price or tariff component, price series, tariff band and effective period, in the country or as an international benchmark (a diesel price, a time-of-use energy rate, a demand or fixed charge, an export credit rate or a benchmark). | monthly | internal | open |
| DP065 | [Emission Factor Library](dp065_emission_factor_library.fluid.yaml) | One row per emission factor version, a factor being one source dataset edition, activity, accounting method, fuel or refrigerant, geography, gas or GWP-weighted basis and validity year (grid location- and market-based, grid losses, diesel and petrol, refrigerants), as committed in the carbon accounting platform. | monthly | internal | controlled |

## Operations and AI Uptime (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP012 | [Site Alarms](dp012_site_alarms.fluid.yaml) | One row per alarm event emitted by a site controller. | streaming | internal | open |
| DP079 | [Site Device Register](dp079_site_device_register.fluid.yaml) | One row per connected device at a site (controller, gateway, meter, sensor, smart lock or camera) per record version, with its model, firmware, security zone, backhaul, lifecycle and connectivity state. | streaming | restricted | restricted |
| DP080 | [Power Asset Health Telemetry](dp080_power_asset_health_telemetry.fluid.yaml) | One row per monitored battery bank, rectifier plant or diesel generator per reading interval, holding DC voltage and current, temperature, state of charge and health, failed modules and engine hours. | streaming | internal | open |
| DP081 | [Site Environmental Telemetry](dp081_site_environment_telemetry.fluid.yaml) | One row per environmental sensor per reading interval at a site, covering shelter, cabinet and outdoor temperature, humidity, wind speed, salt exposure, smoke, water ingress and cabinet air filter clogging. | streaming | internal | open |
| DP082 | [Site Access Events](dp082_site_access_events.fluid.yaml) | One row per access event at a site entry point (access granted or denied, door opened, closed, held open or forced, lock tamper), as reported by the smart locks and the access-control platform. | streaming | restricted | restricted |
| DP083 | [Maintenance Checklist Readings](dp083_maintenance_checklist_readings.fluid.yaml) | One row per checklist item a technician records on a field visit, with its reading, result, photo evidence and evidence review status, held at its latest state. | hourly | internal | controlled |
| DP084 | [Tenant Trouble Tickets](dp084_tenant_trouble_tickets.fluid.yaml) | One row per trouble ticket a tenant raises on a site through the TMF621 API, the portal, e-mail or phone, held at its latest state with priority, timestamps, claimed outage and the TowerCo work order it links to. | hourly | confidential | controlled |
| DP168 | [Weather Hazard Alerts](dp168_weather_hazard_alerts.fluid.yaml) | One row per warning or forecast message Met Éireann issues for one hazard and area (high wind, heavy rain, river and coastal flood, lightning, snow and ice): the first alert, each update and any cancellation, with validity, severity, the warned area and the count of sites inside it. | streaming | internal | open |

## Finance and Expansion (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP094 | [General Ledger Journal Lines](dp094_gl_journal_lines.fluid.yaml) | One row per posted journal line in the ERP general ledger, per ledger, with account, cost object (site, capex project or WBS element) and signed amounts in transaction and functional currency. | hourly | confidential | controlled |
| DP095 | [Receivables Sub-ledger Documents](dp095_receivables_documents.fluid.yaml) | One row per receivable document version (invoice, credit note, debit note, payment, offset or write-off) by tenant and legal entity, as committed in the ERP accounts-receivable sub-ledger, with due date and open amount. | streaming | confidential | controlled |
| DP096 | [Supplier Invoices and Payments](dp096_supplier_invoices.fluid.yaml) | One row per supplier invoice line in the ERP payables module, holding its current purchase-order match, approval and payment state. | hourly | confidential | controlled |
| DP097 | [Discount and Hurdle Rates](dp097_discount_hurdle_rates.fluid.yaml) | One row per currency, rate type (IFRS 16 incremental borrowing rate, WACC, IAS 36 impairment discount rate or investment hurdle) and tenor bucket for an effective period in the country, as proposed and approved through group treasury's rate register. | monthly | confidential | controlled |
| DP098 | [Debt Facility Register](dp098_debt_facility_register.fluid.yaml) | One row per debt instrument or tranche version (bank term loan, revolving credit facility, bond, private placement or shareholder loan), as committed in the treasury management system, with its borrower, terms, drawn principal, pricing and financial covenant terms. | daily | confidential | controlled |
| DP099 | [Portfolio Acquisition Register](dp099_portfolio_acquisitions.fluid.yaml) | One row per portfolio acquisition, holding its sites, consideration, accounting outcome, main tenant and master lease agreement, build-to-suit commitment and dates, as held in the corporate development deal register. | daily | confidential | controlled |
| DP167 | [Chart of Accounts and Management Mapping](dp167_chart_of_accounts_mapping.fluid.yaml) | One row per general ledger account version within a definition version of the group mapping (a management reporting release or a covenant definition), holding its account type, IFRS 18 statement category, management P&L line, site-cost category and EBITDAaL treatment. | monthly | internal | open |

## Connectivity and Edge Services (13)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP113 | [Venue Master](dp113_venue_master.fluid.yaml) | One row per venue version (stadium, mall, airport, light-rail line, hospital, office tower or other property served or targeted by an in-building or small-cell system), holding its registered attributes, owner, footfall, peak occupancy and coverage obligations. | daily | internal | open |
| DP114 | [Small Cell and DAS Node Register](dp114_node_register.fluid.yaml) | One row per node version (DAS head-end, hub, remote unit, passive antenna branch or small-cell radio), holding where it sits (site, venue or street asset, coverage zone and parent node), its equipment model, bands, RF output, power feed and status. | streaming | internal | open |
| DP115 | [Coverage Zone Design](dp115_coverage_zone_design.fluid.yaml) | One row per coverage zone and design version of a venue DAS or small-cell system, as issued by the RF design tool: zone area, class, bands, RSRP target, feeding sector, design capacity and review state. | daily | internal | open |
| DP116 | [Coverage Acceptance Tests](dp116_coverage_acceptance_tests.fluid.yaml) | One row per acceptance test result (coverage walk, VSWR, PIM, interference, leakage or handover) for a zone design version and, where it applies, an operator, band and antenna branch, at one stage of a test campaign. | daily | internal | open |
| DP117 | [Node Element Alarms](dp117_node_element_alarms.fluid.yaml) | One row per alarm raised by a DAS or small-cell element manager on a node element, held at its latest state from raise to clear, with severity, element, state and clear time. | streaming | internal | open |
| DP118 | [Hosted Operator Performance Counters](dp118_hosted_operator_counters.fluid.yaml) | One row per hosted operator, hosted cell and measurement interval from the neutral-host performance management system: traffic carried, cell availability, accessibility, drops, handover to macro and PRB load. | hourly | confidential | controlled |
| DP119 | [Fibre Nodes and Splice Points](dp119_fibre_nodes.fluid.yaml) | One row per fibre node record version (point of presence, optical distribution frame, splice closure, chamber, street cabinet, tower termination or edge meet-me point), holding its location, type, capacity and status as committed in the physical network inventory. | daily | internal | controlled |
| DP120 | [Fibre Route Master](dp120_fibre_route_master.fluid.yaml) | One row per fibre route (the cable path between two fibre nodes) record version, holding its end nodes, as-built length, cable fibre category, strand count, ownership and span count, as committed in the physical network inventory. | daily | internal | open |
| DP121 | [Connectivity and Edge Contracts](dp121_connectivity_contracts.fluid.yaml) | One row per connectivity or edge contract line (IRU, dark-fibre or duct lease, capacity service, rack, power block, metered power or cross-connect), bought or sold, holding its current counterparty, term, quantity, price and IFRS treatment, as last changed in CPQ and contract management. | daily | confidential | controlled |
| DP122 | [Connectivity Service Inventory](dp122_connectivity_services.fluid.yaml) | One row per sold connectivity service version (dark fibre, wavelength, Ethernet backhaul or fibre-to-the-tower link), holding its tower site, handoff node, route, customer, contract, capacity, protection and SLA targets, as committed in the service inventory. | streaming | confidential | controlled |
| DP123 | [Fibre Strand Assignments](dp123_fibre_strand_assignments.fluid.yaml) | One row per fibre strand version on a route, holding its current assignment (customer, circuit, reservation or spare), contract-specified flag and last measured loss, as committed in the physical network inventory. | daily | confidential | controlled |
| DP124 | [Edge Facility Register](dp124_edge_facility_register.fluid.yaml) | One row per edge data-centre facility version (micro cabinet, modular unit, prefabricated room or shelter conversion) at or beside a tower site, holding its design IT power, cooling and rack positions, redundancy, rating and status, as committed in DCIM. | daily | internal | open |
| DP169 | [Venue Event Calendar](dp169_venue_event_calendar.fluid.yaml) | One row per scheduled venue event version (match, concert, conference, exhibition, agricultural show), with its start and end, expected and reported attendance, status and change-freeze window, as received from the venue owner and logged in the venue CRM. | daily | confidential | controlled |

## Health, Safety, Environment and EMF (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP138 | [HSE Incidents and Near Misses](dp138_hse_incidents.fluid.yaml) | One row per version of a reported HSE event (injury, road accident, near miss, dangerous occurrence, environmental release or unsafe condition), as committed in the HSE incident system, holding its classification, severity, deaths and the people and contractor involved. | streaming | restricted | restricted |
| DP139 | [Site Safety Fixtures Register](dp139_site_safety_fixtures.fluid.yaml) | One row per version of a safety fixture installed at a site (fall-arrest system, anchor point, ladder, rest platform, RF warning sign or EMF barrier, earthing, fire and spill equipment), holding its current certification and use state. | streaming | internal | controlled |
| DP140 | [EMF Exposure Limits Reference](dp140_emf_exposure_limits.fluid.yaml) | One row per jurisdiction (a country, or XX for the ICNIRP baseline), exposure category (general public, occupational), frequency range and limit version, holding the whole-body reference levels with their legal source. | monthly | internal | open |
| DP141 | [Community Grievances](dp141_community_grievances.fluid.yaml) | One row per complaint or grievance from the public or an authority about a site (EMF, noise, visual, access, land), held at its latest state with channel, category, status, response and outcome. | hourly | restricted | restricted |

## Field Workforce and Supply Chain (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP149 | [Workforce Register](dp149_workforce_register.fluid.yaml) | One row per person version (direct employee, or contractor, subcontractor or agency personnel), as committed in the contractor workforce management system, holding partner and group entity, country of work, field role and occupation, site-access eligibility and status. | streaming | restricted | restricted |
| DP150 | [Competence and Certification Records](dp150_certification_records.fluid.yaml) | One row per certificate record version held by a person (work at height, tower rescue, electrical, RF awareness, driving, medical fitness, site induction), as committed in the learning and certification system, with issuer, validity and verification state. | streaming | restricted | restricted |
| DP151 | [Partner Labour Hours](dp151_partner_labour_hours.fluid.yaml) | One row per vendor, country, partner contract and month, holding the hours worked, kilometres driven and headcount deployed by partner personnel on TowerCo work, as last submitted on the partner portal. | monthly | internal | open |
| DP152 | [Purchase Orders and Receipts](dp152_purchase_orders.fluid.yaml) | One row per purchase-order line version, as committed in the ERP procurement module, holding vendor, site or receiving store, material and spend category, quantity ordered and received, net value and status: the line's goods or service receipt state at that version. | hourly | confidential | controlled |
| DP153 | [Work Order Parts Consumption](dp153_work_order_parts.fluid.yaml) | One row per goods movement line that issues a part from stock to a maintenance work order or returns an unused one from it, with material, signed quantity, serial numbers and the stock location it moved through. | hourly | confidential | controlled |

## Reference and Master Data (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP020 | [Tenant and Operator Master](dp020_tenant_operator_master.fluid.yaml) | One row per tenant legal entity version (mobile operator, ISP, broadcaster, government body, enterprise or cloud customer), as committed in the master data hub, holding its identity, operator group, licence and credit standing. | daily | confidential | controlled |
| DP021 | [Landlord and Party Master](dp021_landlord_party_master.fluid.yaml) | One row per landlord or other counterparty version (individual, co-owners, estate, company, local authority, public body, religious body or community group, including venue owners and rights-of-way grantors), holding its mastered identity, payee and contact details. | daily | restricted | restricted |
| DP022 | [Vendor and Contractor Master](dp022_vendor_contractor_master.fluid.yaml) | One row per supplier or field contractor legal entity version, as committed in the master data hub, holding its mastered identity, category, approval state, sanctions screening, risk tier and approved payee. | daily | confidential | controlled |
| DP023 | [Legal Entity Master](dp023_legal_entity_master.fluid.yaml) | One row per legal entity version of the TowerCo group (a holding company, its subsidiaries and registered branches), holding its registration, jurisdiction, functional currency, ownership and licence. | monthly | confidential | controlled |
| DP024 | [Equipment Model Catalogue](dp024_equipment_model_catalogue.fluid.yaml) | One row per equipment model version in the approved-equipment catalogue (tenant antenna, radio, dish or cabinet; generator, battery, rectifier, controller, meter or sensor), holding its approval state and its physical, wind-load and electrical specification. | daily | confidential | controlled |
| DP025 | [Exchange Rates and Price Indices](dp025_exchange_rates_price_indices.fluid.yaml) | One row per published exchange-rate or price-index value and revision: series, rate type (reference, bank or treasury), period and source. | daily | confidential | controlled |
| DP026 | [Alarm and Fault Code Catalogue](dp026_alarm_fault_code_catalogue.fluid.yaml) | One row per vendor alarm code and controller model version, mapped to a canonical fault code, severity, service-affecting class and SLA exclusion class. | daily | internal | open |

## Risk, Governance and Corporate Functions (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP156 | [Data Quality Results](dp156_data_quality_results.fluid.yaml) | One row per data product, quality rule and evaluation run, as emitted by the lakehouse quality engine: the rows tested and failed, the contract threshold and the outcome. | hourly | internal | open |
| DP157 | [AI Agent Decision Log](dp157_ai_agent_decision_log.fluid.yaml) | One row per recommendation or action an AI agent takes, with the products and table versions it read, its confidence, the human review and the outcome, as logged by the agent runtime. | hourly | restricted | restricted |
| DP158 | [Assurance Findings and Actions](dp158_assurance_findings.fluid.yaml) | One row per audit, regulator or assurance finding version, with its rating, agreed action, action owner role and original and revised due dates, as committed in the GRC and audit-management platform. | daily | restricted | restricted |
| DP159 | [Cyber Security Incidents](dp159_cyber_security_incidents.fluid.yaml) | One row per security incident version from the SOC case-management system, with its class, severity, primary affected site and device, sites in scope, impact, materiality and containment state. | hourly | restricted | restricted |

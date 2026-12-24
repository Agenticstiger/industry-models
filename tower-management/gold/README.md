# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`towerco_gold`).

32 data products. Back to the [pack](../README.md).

## Asset and Infrastructure Management (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP019 | [Site 360](dp019_site_360.fluid.yaml) | One row per site, holding its current consolidated physical, commercial, operational and financial state. | hourly | confidential | controlled |

## Tenancy and Commercial (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP006 | [Colocation Matches](dp006_colocation_matches.fluid.yaml) | One row per site, prospect operator and scoring run, holding the AI match score and projected revenue. | daily | confidential | controlled |
| DP041 | [SLA Credit Settlements](dp041_sla_credit_settlements.fluid.yaml) | One row per SLA settlement, that is one MLA, its tenant and one closed reporting month, held at its latest stage (computed, claimed, disputed, agreed or settled) with the claimed, contract, agreed and credited amounts side by side, reconciled to the exposure DP014 computes. | daily | confidential | controlled |
| DP042 | [Churn and Renewal Exposure](dp042_churn_renewal_exposure.fluid.yaml) | One row per live tenancy (ACTIVE, NOTICE_GIVEN or SUSPENDED in DP005, any tenancy type) and assessment month, holding its 24-month churn probability, dominant driver (consolidation, sharing overlap, decommissioning plans, disputes), notice status, renewal position and revenue at risk. | monthly | confidential | controlled |
| DP043 | [Contracted Revenue Backlog](dp043_contracted_revenue_backlog.fluid.yaml) | One row per tenancy, calendar revenue year and month-end snapshot, holding the undiscounted contracted revenue still due in that year under current terms and the part exposed to penalty-free termination. | monthly | confidential | controlled |
| DP044 | [Tenancy and Lease-up KPIs](dp044_tenancy_leaseup_kpis.fluid.yaml) | One row per site cohort (acquired portfolio or build-to-suit vintage) and month, keyed with the country, holding sites against the capex plan, tenancies, amendments, colocation adds, churn and lease-up on one governed tenancy-ratio definition. | monthly | internal | open |
| DP045 | [Tenant 360](dp045_tenant_360.fluid.yaml) | One row per tenant legal entity that is active or a prospect, holding its current portfolio footprint, contracts, revenue, service performance, disputes, credit exposure and churn risk. | daily | confidential | controlled |

## Real Estate and Permitting (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP058 | [Site Development Performance](dp058_site_development_performance.fluid.yaml) | One row per tenant and reporting month in the country, holding build-to-suit throughput, cycle times by stage, on-time delivery, month-end backlog and cost per site delivered. | daily | confidential | controlled |
| DP059 | [Lease Renewal Radar](dp059_lease_renewal_radar.fluid.yaml) | One row per ground lease per daily run that needs an action within its notice horizon, ranked by tenant revenue at risk. | daily | confidential | controlled |
| DP060 | [Land Cost Optimisation Scores](dp060_land_cost_optimisation.fluid.yaml) | One row per ground lease per monthly scoring run, holding its benchmark rent, the buyout, prepayment or extension economics and the recommended play. | monthly | confidential | controlled |

## Energy and Fuel Logistics (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP011 | [Carbon Footprint](dp011_carbon_footprint.fluid.yaml) | One row per site per reporting month, holding its calculated emissions and renewable mix. | monthly | internal | open |
| DP075 | [Utility Bill Audit](dp075_utility_bill_audit.fluid.yaml) | One row per utility bill received, holding billed against metered energy for the bill period, the amount re-rated at the tariff in force, the primary exception, the recoverable overcharge and the audit outcome. | daily | confidential | controlled |
| DP076 | [Site Decarbonisation Opportunities](dp076_site_decarbonisation_opportunities.fluid.yaml) | One row per site, scoring run and candidate solution (solar hybrid, lithium storage, grid connection, hybrid controller or an efficiency measure), with trailing diesel burn, diesel displaced, capex, saving, payback, tonnes abated and who keeps the saving. | monthly | confidential | controlled |
| DP077 | [Tenant Carbon Statements](dp077_tenant_carbon_statements.fluid.yaml) | One row per tenancy per reporting month at its latest statement version, holding the tenancy's consumption, its shares of site grid, solar and diesel, its emissions by Scope 2 method and the part the tenant books in Scope 3 category 8. | monthly | confidential | controlled |
| DP078 | [Energy Cost and Indexation Exposure](dp078_energy_cost_exposure.fluid.yaml) | One row per tenancy, forecast month and price scenario in the current forecast run, holding projected energy cost, the amount recoverable under its terms and the unrecovered exposure. | monthly | confidential | controlled |

## Operations and AI Uptime (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP014 | [Uptime SLAs](dp014_uptime_slas.fluid.yaml) | One row per site, tenant and reporting month, holding measured availability against the contracted SLA. | hourly | confidential | controlled |
| DP015 | [Predictive Maintenance](dp015_predictive_maintenance.fluid.yaml) | One row per site, power asset and prediction run, holding the scored failure risk and recommended action. | daily | internal | controlled |

## Finance and Expansion (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP018 | [Site Profitability](dp018_site_profitability.fluid.yaml) | One row per site per reporting month, holding its full revenue, cost and margin position. | monthly | restricted | restricted |
| DP109 | [Site Investment Returns](dp109_site_investment_returns.fluid.yaml) | One row per site per fiscal quarter, holding trailing-twelve-month revenue, EBITDAaL, maintenance capex and free cash flow, capex to date, invested capital and return on invested capital against the hurdle. | monthly | confidential | controlled |
| DP110 | [Management Performance Measures](dp110_management_performance_measures.fluid.yaml) | One row per management-defined performance measure (EBITDAaL, adjusted EBITDA, recurring free cash flow), reporting entity and scope, period, definition version and reconciliation line, bridging an income measure to its IFRS subtotal under IFRS 18, or a cash measure such as recurring free cash flow to its base measure outside the IFRS 18 note. | daily | restricted | restricted |
| DP111 | [Investor KPI Scorecard](dp111_investor_kpi_scorecard.fluid.yaml) | One row per KPI and basis, scope (group, operating region or legal entity), period end, measurement window and definition version: tenancy ratio, organic growth and its components, EBITDAaL margin and net leverage, with numerator and denominator. | monthly | restricted | restricted |
| DP112 | [Revenue Assurance Controls](dp112_revenue_assurance_controls.fluid.yaml) | One row per revenue assurance control, billed subject (a tenancy, or a connectivity or edge contract line), billing month and control run, holding expected against billed value, the leakage found and its resolution. | daily | confidential | controlled |

## Connectivity and Edge Services (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP133 | [Neutral Host Service Scorecard](dp133_neutral_host_scorecard.fluid.yaml) | One row per hosted operator tenancy on a venue DAS system or shared small-cell site per reporting month, holding in-service, whole-system and zone-weighted partial outage minutes, sliding 12-month availability, traffic carried, KPI-floor breaches, coverage acceptance and the service credit due. | daily | confidential | controlled |
| DP134 | [Fibre-to-the-Tower Opportunity Scores](dp134_fibre_to_tower_scores.fluid.yaml) | One row per candidate tower site per monthly scoring run, holding its microwave tenancies, backhaul demand, nearest spare fibre, spur cost, projected revenue and margin, payback, opportunity score and recommended play. | monthly | confidential | controlled |
| DP135 | [Edge Site Suitability Scores](dp135_edge_site_suitability.fluid.yaml) | One row per on-air tower site per monthly scoring run, holding its fit for an edge module: demand signals, spare power and grid, availability record, fibre reach, lease term, estimated capex, score and the largest format it can host. | monthly | confidential | controlled |
| DP136 | [Connectivity Asset Profitability](dp136_connectivity_asset_profitability.fluid.yaml) | One row per fibre route or edge facility per reporting month, holding recognised revenue with its upfront and lease parts, direct operating, repair and wayleave or lease cost, margin, capital invested, utilisation and contracted backlog. | monthly | confidential | controlled |
| DP137 | [Connectivity Business Line Scorecard](dp137_connectivity_business_scorecard.fluid.yaml) | One row per business line (small cells, DAS, fibre, edge) and reporting month for the country, holding recurring revenue and its year-earlier base, nodes and the tenancies on them, availability minutes, SLA credits and build delivery. | monthly | confidential | controlled |
| DP170 | [Connectivity Service SLA Performance](dp170_connectivity_sla_performance.fluid.yaml) | One row per connectivity service (circuit) and month, holding measured availability, restoration times against the contracted targets and a chronic-circuit flag. | daily | confidential | controlled |

## Health, Safety, Environment and EMF (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP147 | [Climb Safety Clearance](dp147_climb_safety_clearance.fluid.yaml) | One row per clearance evaluation of a permit to work for climbing, work at height or RF-zone entry before work starts: crew credentials and fitness valid, fall arrest certified, structure clear, RF exclusion confirmed and weather safe, with the decision and the rules behind it. | streaming | internal | controlled |
| DP148 | [HSE Performance KPIs](dp148_hse_performance_kpis.fluid.yaml) | One row per worker group (TowerCo employees, or one contractor) and reporting month in the country, with injuries by outcome, road traffic accidents, hours worked, kilometres driven and rolling 12-month LTIFR, TRCF and road-accident rates. | monthly | internal | controlled |

## Field Workforce and Supply Chain (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP155 | [Field Partner Scorecard](dp155_field_partner_scorecard.fluid.yaml) | One row per O&M or field partner, maintenance cluster and month, holding SLA results, first-time fix, preventive maintenance compliance, visit assurance, safety, tenant penalty exposure and receipted spend. | daily | confidential | controlled |

## Risk, Governance and Corporate Functions (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP166 | [Group Sustainability Disclosure Ledger](dp166_sustainability_disclosure_ledger.fluid.yaml) | One row per disclosure metric, reporting entity, reporting period and framework it is disclosed under (IFRS S1, IFRS S2, GHG Protocol or another such as GRI), with the value, unit, method, source products, evidence, sign-off and assurance status. | daily | confidential | controlled |

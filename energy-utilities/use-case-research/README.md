# Energy and Utilities: use-case research

Research date: 7 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
the 120 added on 7 December 2026, and fresh evidence for 0 that were already there. Together they are the
**top 120** data and AI use cases for energy and utilities, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 37 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 17 gaps where the use cases need data the 332 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | Cust | Ops | Asset | Plan | Gen | Trade | Meter | Fin | Safe | ESG | Data | People | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Thermal and nuclear generation | · | · | · | · | 5 | 1 | · | · | · | 5 | · | · | **11** |
| Renewable generation | · | 1 | · | 1 | 1 | 2 | · | 1 | · | 1 | · | · | **7** |
| Electricity transmission and system operation | · | 4 | 1 | 2 | · | · | 1 | · | 2 | · | · | · | **10** |
| Electricity distribution and metering | · | 6 | 4 | 3 | · | · | 4 | 6 | 2 | 1 | · | · | **26** |
| Gas networks, storage and hydrogen | · | 3 | · | 1 | · | · | · | 1 | 1 | 1 | · | · | **7** |
| Water and wastewater | · | 6 | 2 | 1 | · | · | 1 | 1 | · | 1 | · | · | **12** |
| District heating and cooling | 1 | 1 | · | 3 | · | · | 1 | · | · | 1 | · | · | **7** |
| Energy retail and customer services | 6 | · | · | · | · | 2 | · | · | · | · | 1 | · | **9** |
| Energy trading and wholesale markets | · | · | · | · | · | 6 | · | 1 | · | · | · | · | **7** |
| E-mobility and distributed energy services | 2 | 1 | 1 | 1 | · | 1 | 2 | · | · | · | 1 | 1 | **10** |
| Cross-industry functions | · | · | 3 | · | · | · | · | 3 | 2 | 2 | 2 | 2 | **14** |
| **Total** | **9** | **22** | **11** | **12** | **6** | **12** | **9** | **13** | **7** | **12** | **4** | **3** | **120** |

Domains: Cust customer and retail · Ops network and system operations · Asset asset management and maintenance · Plan
planning, connections and investment · Gen generation and production · Trade trading, markets and risk · Meter
metering and settlement · Fin finance and regulation · Safe safety, security and resilience · ESG sustainability and
decarbonisation · Data data and governance · People people and workforce.

## How the 120 were chosen

Fourteen research lanes worked by function (thermal and nuclear generation, renewable generation, electricity
transmission and system operation, electricity distribution networks, metering and meter data, gas networks, storage,
LNG and hydrogen, water and wastewater, district heating and cooling, energy retail and customer services, energy
trading and risk, e-mobility and distributed energy services, asset management, field work and supply chain, safety,
security, sustainability and environment, and finance, regulation, governance and corporate functions). Primary
sources came first: regulators and supervisors, standard setters, company filings, enforcement records and official
statistics. The lanes returned 165 use cases; merging duplicates left 157.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 5 use cases per business type where the evidence supports it, at least 3 per domain, at most
6 in any business type and domain cell, and at most 24 cross-industry. Tier 1 scores 18 or more (6 use cases),
tier 2 from 16 to 17.5 (46), tier 3 below 16 (68). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 300 unique sources, 245 returned readable text,
55 refused automated access and 0 were dead.

| Research lane | Use cases | In top 120 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| assets-workforce | 12 | 8 | 28 | 22 | 6 | 0 |
| distribution-networks | 12 | 12 | 24 | 20 | 4 | 0 |
| district-heating | 12 | 7 | 23 | 18 | 5 | 0 |
| emobility-der | 11 | 10 | 28 | 24 | 4 | 0 |
| energy-retail | 12 | 7 | 27 | 23 | 4 | 0 |
| finance-regulation | 11 | 10 | 28 | 24 | 4 | 0 |
| gas-hydrogen | 12 | 5 | 19 | 18 | 1 | 0 |
| metering-data | 12 | 10 | 23 | 23 | 0 | 0 |
| renewables | 12 | 5 | 31 | 29 | 2 | 0 |
| safety-sustainability | 12 | 12 | 43 | 34 | 9 | 0 |
| thermal-nuclear | 11 | 8 | 30 | 22 | 8 | 0 |
| trading-risk | 12 | 12 | 37 | 30 | 7 | 0 |
| transmission-system-operation | 12 | 10 | 30 | 29 | 1 | 0 |
| water-wastewater | 12 | 12 | 20 | 18 | 2 | 0 |

**Known limits.** Research lanes share a web-search allowance that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **Two data products declare 2 KPI metrics** that the use-case authors requested, added to the product definitions and regenerated, so every use-case metric is declared by its product:
  DP255 AFIR Recharging Point Compliance (`static_data_incomplete_point_count`); DP265 Employee Pay Record (`employees_gender_not_reported`).

### Retired in 1.1.1 (7 Dec 2026, expert value review)
- gender-pay-gap-reporting-and-joint-pay-assessment: nothing utility-specific; the HR and Workforce horizontal holds it.
- grid-code-compliance-tracking: merged into grid-code-voltage-compliance-monitoring.
A Command Centre that imported them keeps them (its importer never deletes): archive them by hand.

## Model gaps

36 of the 120 use cases name at least one dataset the model does not hold. 5 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 120 | Status | Backlog items |
|---|---|---|---:|---|---|
| G05 | National rules of the member states | The reference group names no member state, so national instruments are left out of the use cases even where the research verified them: controllable-load rules for heat pumps and chargers, municipal heat planning, incentive regulation of network revenue, accelerated depreciation of gas networks and national water-loss indicators. A national overlay per member state would add them. | 5 | new | – |
| G15 | Trading source systems | Five trading columns have no product to land them from: hydro planning output (read by DP183), surveillance case dispositions (DP184), the risk limit register (DP186), regulatory report submission receipts (DP189) and the delivered energy of PPAs from plants the group does not own (DP180). Each needs a small source-aligned product. | 4 | new | – |
| G02 | Flexibility delivery baselines | No product records the baseline of each flexibility activation (method, baseline and metered profile per unit and settlement period), which settling delivered flexibility needs. Local flexibility procurement and VPP bidding read activations and meter data without it. | 3 | new | – |
| G03 | Membership records flattened | Several products dropped a many-to-many membership to stay within the column cap: service providing groups to their units (DP075), reserve groups to their units (DP076), the elements of each contingency (DP069), hedge designations to their trades (DP321) and AI systems to their input data assets (DP319). Each needs a small child product (one row per member). | 3 | new | – |
| G17 | Charging station master | No product masters the charging station (charging_station_id appears in the OCPP log and sessions, but the Charge Point Register DP232 is at the 16-column cap), and safe-and-secure parking status and renovation dates that AFIR tests depend on have no home. A Charging Station Register would hold them. | 3 | new | – |
| G01 | Congestion forecasting | No product holds the network operator's congestion forecast (expected loading per element and time step, with the remedial actions considered). The use case reads outage, loading and redispatch history meanwhile and names the forecast as the missing product. | 2 | new | – |
| G08 | Drinking water derogations | No product records a derogation from a parametric value (Drinking Water Directive Art 15), so the Drinking Water Compliance Summary (DP228) cannot separate a permitted exceedance from a breach. | 2 | new | – |
| G11 | Regulated heat prices | No product holds the terms of heat supply: the regulator-set or published reference price for district heat and the service levels promised to heat customers, which heat billing, interruption compensation and the efficient district heating assessment compare against. | 2 | new | – |
| G12 | Field visit outcomes | Work orders (DP264, at the 16-column cap) carry a lifecycle status but no visit outcome, so the smart meter rollout tracker (DP062) cannot count no-access visits, refusals and failed install attempts. A small child product of visit outcomes per work order would hold them. | 2 | new | – |
| G13 | Network-side daily meter data | Daily consumption per metering point exists only on the supplier side (DP034, for the points the group supplies). Network use cases that need every point's daily data read the validated interval and register reads (DP059, DP060) directly; a network-side daily summary for all points would serve them. | 2 | new | – |
| G16 | Internal activity rates and data-sharing flags | No product holds the internal activity rates (labour, vehicle and plant rates per cost centre and year) that work order costing (DP325) and the totex tracker apply, and the Data Asset Register (DP311) has no Data Act sharing flag. Both are small reference products. | 2 | new | – |
| G04 | Metrics the use cases asked for | Authors asked for metrics no product declared. Applied: static charging data completeness (DP255) and employees whose gender is not reported (DP265); dynamic data timeliness was already declared (DP255 dynamic_data_on_time_share). Still open: a PFAS-specific failure count (DP221/DP228), and the gender pay gap itself, a ratio of two group means that the ratio metric type cannot express (it is read from mean_hourly_gross_pay_eur by gender). | 2 | fix existing | – |
| G07 | AI Act incident routing | The AI System Inventory (DP319) holds each system's classification but not its obligations under the AI Act (conformity status, deployer duties, and the routing of a serious incident to the market surveillance authority under Art 73), which apply to Annex III systems from 2 December 2027. A child product of AI Act obligations per system would hold them. | 2 | fix existing | – |
| G10 | Vulnerability data shared with network operators | The Priority Services Register (DP027) is the supplier's register: it has no column for the basis on which a record may be shared with the network operator, and it holds only the group supplier's customers. The grid, planning and distributed products that read it can only state the restriction; a network-side register covering every supplier's priority customers would close the gap. | 2 | fix existing | – |
| G09 | Workforce plan | No product holds the approved hiring and contracting plan (roles, headcount and dates by business line and year) that the workforce analytics product reads to compare hires and leavers with the plan. | 1 | new | – |
| G14 | Market transparency feeds | No bronze product lands the public gas storage transparency data (GIE AGSI+) that the storage filling trajectory tracker (DP209) compares the group's storage with; it is read from the platform directly. | 1 | new | – |
| G06 | Dropped proposals with use-case demand | Five product proposals dropped in the taxonomy are needed by use cases outside the top 100 or by one inside it: the smart-grid performance indicator return, power-to-heat flexibility availability, installer accreditation and installation jobs, and transmission line ratings (dynamic line rating). | 1 | in backlog | Smart Grid Performance Indicator Return; Power-to-Heat Flexibility Availability; Installer Partner Accreditation Register; Energy Installation Jobs; Transmission Line Rating |

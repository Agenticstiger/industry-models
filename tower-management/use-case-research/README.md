# Telco Towers: use-case research

Research date: 24 December 2026, revised on 27 December 2026 after an integration review of the whole library. This folder holds the evidence behind the 94 data and AI use cases in
[`../use-cases`](../use-cases), set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated facts with
  source URLs, sources and the model gaps it depends on; plus 4 researched use cases that are not in the pack.
- [`gap-register.json`](gap-register.json): 19 gaps where the use cases need data the 170 products do not hold.
- [`moved.json`](moved.json): six use cases merged into another one, and where each old link now opens.
- [`RELATED.md`](RELATED.md): use cases that sit close to one another, here and in other packs, and what each covers.
- [`library.json`](library.json): the same research in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each file carries them as a comment on its second line and in full here.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | Comm | Dev | Ops | Svc | Enrg | Fin | Risk | Tech | Data | People | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Macro towers and rooftops | 5 | 5 | 4 | 6 | · | 6 | 8 | 4 | 1 | 1 | **40** |
| Build-to-suit and site development | 3 | 2 | · | · | · | 1 | 1 | · | · | · | **7** |
| In-building and small cells | 2 | 2 | 1 | 1 | 1 | 1 | 1 | · | · | · | **9** |
| Fibre and backhaul | 2 | · | 1 | 1 | · | 2 | · | · | 1 | · | **7** |
| Edge data centres | · | 1 | 1 | · | · | 1 | · | · | · | · | **3** |
| Energy services | 1 | · | 2 | 1 | 8 | · | · | · | · | · | **12** |
| Cross-industry functions | · | 1 | · | · | 1 | 4 | 2 | 1 | 4 | 3 | **16** |
| **Total** | **13** | **11** | **9** | **9** | **10** | **15** | **12** | **5** | **6** | **4** | **94** |

Domains: Comm commercial and pricing · Dev site development and real estate · Ops operations and maintenance · Svc
service assurance and customer · Enrg energy and sustainability · Fin finance and control · Risk risk, compliance and
HSE · Tech technology and resilience · Data data and governance · People people and workforce.

## The evidence

The use cases rest on **281 dated facts from 136 public sources**: Irish and EU law and regulators, Irish official statistics, the
storms of 2025, international standards, and the filings of listed tower companies elsewhere in the world.

**Evidence score** = editorial rating (1 to 5, doubled) + dated facts (up to 4) + independent sources (half a point each, up to
3 points) + 1 if proven in the market + 0.5 for each extra research area that found it. Tier 1 scores 18 or more (0 use cases),
tier 2 from 16 to 17.5 (6), tier 3 below 16 (88). Read the tiers, not the exact rank.

**Known limits.**
- The legal facts were read in official sources: the instrument, a consolidation, or the responsible authority's guidance. They
  are not legal advice, and guidance can lag behind an amendment.
- Some event and market facts rest on press reports, as their links show.
- Value figures in the use-case files are illustrative planning assumptions for the fictional reference company, not benchmarks.
- A regulation is named only where an official source was read. Open legal questions are listed in gap G15.

## Model gaps

43 of the 94 use cases name at least one dataset the model does not hold.

| ID | Theme | What is missing | Use cases | Status | Items that would close it |
|---|---|---|---:|---|---|
| G12 | External reference data | Facts the TowerCo does not own: operators' network-sharing relationships, tenants' own cell availability, edge demand catchments, third-party dig notifications, planned electricity outages and the quality-of-service obligations operators pass down to sites. | 5 | in backlog | Operator Network-Sharing Relationships; Tenant-Side Cell Availability; Edge Demand Catchment Reference; Third-Party Dig Notifications; Planned Electricity Interruptions; Regulator QoS Pass-Down Map |
| G16 | Fibre and edge depth | No fibre span register (geometry, placement, duct owner, spare subducts) since spans merged into DP120 at route level, no DWDM channel plans, no credit terms for connectivity contracts (bands, cap, excluded causes; DP170 measures breaches but cannot price credits), no head-end POI ports or maximum sectors for neutral-host headroom, and no route or edge-facility key on DP017 capex. | 5 | in backlog | Fibre Span Register; DWDM Channel Plan; Connectivity Credit Terms; Head-End Port and Sector Capacity |
| G01 | Tenant identity in the core products | DP004, DP005, DP006, DP014, DP016 and DP017 identify tenants by a short operator code that folds smaller operators into OTHER_MNO and has no enterprise, ISP or cloud buyer. The Tenant and Operator Master (DP020) holds the full identity and joins through operator_code; adding tenant_id to those products would be an additive change. | 4 | bridged; change pending | – |
| G07 | GHG inventory completeness | The GHG Activity Ledger (DP073) covers energy and diesel. Refrigerants, vehicle fuel, renewable certificates for market-based Scope 2, and Scope 3 categories 1, 2, 3 and 13 have no source product yet; category 3 alone was 62% of one peer's Scope 3. They are recorded as open categories, never as zero. | 4 | in backlog | Refrigerant Charge Log; Renewable Energy Instruments; Scope 3 Category Ledger |
| G15 | Open legal questions | Not settled from official sources: whether an owner of passive infrastructure needs a general authorisation, which planning exemptions a passive tower owner can use, how older cost-reduction and antennae guidance stands today, and the Irish law that will transpose NIS2. Take local advice before relying on them. | 4 | verify with local counsel | – |
| G06 | Decommissioning and restoration | No site exit cases or restoration (asset retirement) obligations per site under IAS 37, so relocation, decommissioning and acquisition accounting carry no provision data. | 3 | in backlog | Site Exit Cases; Site Restoration Obligations |
| G09 | Fixed assets and planning | No fixed asset register (asset number, cost, net book value, useful life per site and power asset) and no site budget or forecast, so impairment, insured values and variance-based triage need them from the ERP. | 3 | in backlog | Fixed Asset Register; Site Budget and Forecast |
| G10 | Supplier and O&M contracts | No supplier contract register with O&M rate cards, SLAs, penalty and incentive schedules and renewal dates; partner scorecards and due diligence reference contract ids with no owning product. | 2 | in backlog | Supplier Contract Register |
| G11 | Security evidence | No privileged or vendor remote-access sessions to site controllers and NOC systems, and no CCTV or video-analytics events, so OT access control and theft verification rest on access events and alarms only. | 3 | in backlog | OT Remote Access Sessions; Video Analytics Events |
| G13 | Structural depth | No mount-level structural analysis against TIA-222 and no capture history for a digital twin: DP002 keeps the latest site-level assessment, beside the surveys (DP028) and the measured appurtenance inventory (DP029). | 3 | partly addressed | Mount-Level Structural Analysis |
| G14 | Depth of the code lists | The charge, project, alarm and permit code lists cover fibre, edge, small cells and in-building systems at summary level; finer codes would be additive changes. | 3 | finer codes pending | – |
| G17 | Billing and capex coverage | DP016 Tenant Billing requires a tenancy on every line and has no enterprise or cloud customer, so fibre, edge and enterprise services cannot be billed through it; DP017 Capex Pipeline holds no approval or on-air date. Both would be additive changes. | 3 | change pending | – |
| G18 | People and safety depth | No injury record per person (DP138 holds events), the permit-to-work crew is a delimited list in DP144 rather than its own product, and only partner hours exist (DP151), so all-worker injury rates need employee hours from HR. | 3 | in backlog | Injury Records; Permit Crew Assignments; Employee Hours |
| G19 | Energy and site economics depth | No product holds landlord energy recharges; battery ownership (TowerCo or tenant) and chemistry are not mastered (DP068 maps chemistry from model codes); approved investment cases are not a product, so post-investment audits have nothing to compare against. | 3 | in backlog | Landlord Energy Recharges; Capital Investment Cases |
| G02 | One tenancy-ratio definition | DP001, DP005 and DP019 define tenancy ratio three ways (tenanted against on-air sites, amendments counted or not). DP044 Tenancy and Lease-up KPIs states the governed definition; the other three should be aligned to it. | 1 | governed; alignment pending | – |
| G03 | Insurance | No insurance claims, recoveries or insured values per site, so theft, vandalism and weather losses cannot be netted and insured values cannot be checked against replacement cost. | 2 | in backlog | Insurance Claims; Insured Asset Schedule; Fixed Asset Register |
| G05 | Environmental waste and spills | No hazardous waste consignments (lead-acid batteries, used oil) with chain of custody to licensed handlers; spills are recorded only as HSE incidents. | 2 | in backlog | Hazardous Waste Consignments |
| G08 | Sustainability-linked financing | No product holds sustainability-linked instruments, their KPIs, observation dates or verification status; the glidepath (DP074) and DP011 supply the measured values. | 2 | in backlog | Sustainability-Linked Financing KPIs |
| G04 | Tax and intercompany | No entity tax position, Pillar Two data or intercompany transactions (management fees, shareholder loans) at transaction grain. The reference TowerCo is below the EUR 750 million Pillar Two threshold. | 1 | in backlog | Legal Entity Tax Position; Intercompany Transactions |

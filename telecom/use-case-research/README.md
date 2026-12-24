# Telecommunications: use-case research

Research date: 1 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
the 120 added on 1 December 2026, and fresh evidence for 0 that were already there. Together they are the
**top 120** data and AI use cases for telecommunications, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 46 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 25 gaps where the use cases need data the 528 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | Cust | Price | Ops | NetOps | Plan | Whsl | Fin | Comp | Tech | Data | People | ESG | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Consumer mobile | 4 | 5 | 5 | 3 | 1 | · | 4 | 6 | · | · | · | 1 | **29** |
| Consumer broadband and converged homes | 4 | · | 6 | 3 | 4 | · | 1 | 5 | 1 | · | · | 1 | **25** |
| Business and public sector | 2 | · | 2 | 1 | · | · | 3 | 4 | 1 | · | · | · | **13** |
| Wholesale and carrier | · | · | · | · | 1 | 5 | 3 | 4 | · | · | · | · | **13** |
| IoT and connected things | · | · | 1 | · | 1 | 2 | 1 | · | 1 | · | · | · | **6** |
| TV and digital services | · | 1 | · | · | · | 1 | 1 | 3 | · | · | · | · | **6** |
| Network and shared operations | · | 1 | 1 | 3 | 3 | · | 4 | 6 | 3 | 3 | 1 | 3 | **28** |
| **Total** | **10** | **7** | **15** | **10** | **10** | **8** | **17** | **28** | **6** | **3** | **1** | **5** | **120** |

Domains: Cust customer and front office · Price product and pricing · Ops fulfilment and customer operations · NetOps
network and service operations · Plan network planning and investment · Whsl wholesale and partners · Fin finance and
control · Comp compliance and fraud · Tech technology and resilience · Data data and governance · People people and
workforce · ESG sustainability.

## How the 120 were chosen

Seventeen research lanes worked in parallel: thirteen by function (party, customer and account foundations; the
canonical model and identifiers, telecoms regulation and the regulatory calendar, catalogue, sales channels and
orders, subscriptions, numbers, SIMs and porting, usage, mediation and charging, billing, collections, revenue
recognition and the ledger, revenue assurance and telecoms fraud, service fulfilment, inventory and field work, the
mobile network: sites, cells, core and radio performance, fixed access, transport, premises and the network inventory,
network operations, incidents and assurance, planning, spectrum, investment and network energy, and devices,
logistics, suppliers and customer equipment) and four by business type (consumer mobile, converged homes and TV,
business and public sector, IoT and network APIs, wholesale, interconnect, roaming and MVNO hosting, and what the
horizontals and Telco Towers need from this pack). Primary sources came first: regulators and supervisors, standard
setters, company filings, enforcement records and official statistics. The lanes returned 186 use cases; merging
duplicates left 166.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 5 use cases per business type where the evidence supports it, at least 3 per domain, at most
6 in any business type and domain cell, and at most 28 cross-industry. Tier 1 scores 18 or more (5 use cases),
tier 2 from 16 to 17.5 (19), tier 3 below 16 (96). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 396 unique sources, 288 returned readable text,
107 refused automated access and 1 were dead.

| Research lane | Use cases | In top 120 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| assurance-fraud | 11 | 9 | 23 | 12 | 11 | 0 |
| billing-collections | 11 | 9 | 30 | 25 | 5 | 0 |
| business-iot | 12 | 10 | 20 | 17 | 3 | 0 |
| catalogue-sales | 11 | 10 | 20 | 12 | 8 | 0 |
| consumer-converged | 11 | 10 | 28 | 16 | 12 | 0 |
| devices-logistics | 12 | 5 | 24 | 22 | 2 | 0 |
| fixed-transport-inventory | 11 | 9 | 17 | 14 | 3 | 0 |
| installed-base | 10 | 6 | 15 | 11 | 4 | 0 |
| library-bindings | 11 | 6 | 15 | 14 | 1 | 0 |
| mobile-network | 11 | 9 | 19 | 16 | 3 | 0 |
| network-operations | 10 | 7 | 17 | 9 | 8 | 0 |
| planning-investment | 10 | 6 | 16 | 14 | 2 | 0 |
| service-fulfilment | 10 | 7 | 20 | 13 | 7 | 0 |
| telco-method | 11 | 7 | 21 | 16 | 5 | 0 |
| telco-regulation | 12 | 10 | 27 | 23 | 4 | 0 |
| usage-charging | 10 | 8 | 21 | 17 | 4 | 0 |
| wholesale-roaming | 12 | 12 | 17 | 12 | 5 | 0 |

**Known limits.** Research lanes share a web-search allowance that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **Six data products declare 7 KPI metrics** that the use-case authors requested, added to the product definitions and regenerated, so every use-case metric is declared by its product:
  DP081 Statutory Customer Notice Log (`price_change_notice_breach_count`); DP282 Cell Unavailability Episodes (`closed_unavailable_downtime_sec`); DP288 Network Incident Customer Impact (`area_estimate_impact_count`, `area_estimate_impact_share`); DP320 Network Permit Applications (`statutory_clock_breach_count`); DP468 Network Incident Notifiability Assessment (`nis2_notification_on_record_count`); DP498 Data Product Processing Link (`event_level_traffic_link_count`).

## Model gaps

37 of the 120 use cases name at least one dataset the model does not hold. 14 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 120 | Status | Backlog items |
|---|---|---|---:|---|---|
| G01 | Network energy and emissions completeness | Delivered data volume for fixed access and transport (energy per terabyte beyond the radio network) is held by no product; refrigerant top-ups and leaks at network sites (Scope 1, F-gas) have no source; exchange energy per copper switch-off area is needed to value switch-off savings. | 4 | new | – |
| G02 | Wholesale attribution keys | Light-MVNO SIMs inside the operator's own network code need the hosting partner_id on the SIM and eSIM Profile Register; the Rated Usage Event Stream must flag hosted-partner and inbound-visitor usage; the Fraud Case Register must carry partner_id and partner_network_id so roaming and interconnect fraud joins disputes and margin. | 4 | fix existing | – |
| G03 | Telecoms complaint reasons | Complaint counts by reason (bill correctness, a BEREC quality-of-service parameter; roaming; usage and third-party charges) live in the Contact Centre horizontal. The pack reads cases through the Service Case Anchor (DP496), but no product carries a telecoms complaint reason, so complaint rates per bill or per 10,000 lines are computed outside the pack. | 3 | new | – |
| G04 | Field work readiness: parts, competence and permits | No record holds parts reserved for a work order before dispatch (Stock Movement Events show parts issued, not reserved). Worker competence, permits to work and the pre-dispatch safety readiness check are designed but R2 (DP504, DP204, DP227), and operator-to-towerco worker matching needs an agreed crosswalk because Telco Towers keys workers by person_id. | 3 | partly in backlog | – |
| G07 | Roaming steering and hub statements | The share of outbound roamers steered to each visited partner (needed to meet discount commitments) and IPX and hub service usage statements (GRX/IPX data, signalling transit, VoLTE home routing) have no R1 product. | 3 | in backlog | Outbound Roaming Steering Daily; IPX and Hub Service Usage Statement Lines |
| G05 | Field and ticket links | The Trouble Ticket Register should carry work_order_id (or accept the link held on the Work Order Register) so repair first-time fix and fault repair time join; a restricted priority-repair or telecare-dependence flag per line is needed to order repair and outage contact. | 3 | fix existing | – |
| G06 | Consent and privacy flags on network data | Minimisation of drive test (MDT) consent is held as subscription data but the Subscription Register has no flag for it; experience and usage aggregates need the ePrivacy Article 6(3) permission as a column; the boundary between the CVM consent ledger and this pack's telecoms consent register must be fixed. | 3 | fix existing | – |
| G09 | Prepaid balance assurance and switching refunds | Prepaid balances, top-ups and expiry are not yet reconciled to the deferred revenue ledger (R2), and refunds of remaining prepaid credit on switching (EECC Article 106(6)) have no record joining the port-out to the charging account. | 2 | partly in backlog | Prepaid Top-up and Balance Reconciliation |
| G13 | Regulatory accounting and termination rates | Regulatory cost accounting for SMP remedies (separated accounts) is R2, and termination-rate compliance (Delegated Regulation (EU) 2021/654) reads interconnect records without a dedicated check. | 2 | partly in backlog | Regulatory Accounting Separation Return |
| G08 | Device credit exposure | A daily view of postpaid and device credit exposure per customer, and the pre-approved device credit boundary the CVM horizontal reads, are R2; R1 assesses creditworthiness at sale and holds the financing agreements and instalment schedules only. | 2 | in backlog | Postpaid Credit Exposure Daily |
| G10 | IoT network registration | Network registration (attach) events per IoT connection, needed for last attach, failed attaches and dormancy, are not in the rated usage stream; the daily registration product is R2. | 2 | in backlog | IoT Connection Network Registration Daily |
| G12 | SIM-change exposure and insider fraud | No product exposes a SIM-change recency signal to banks through the CAMARA SIM Swap API, and manual credits, adjustments and staff-made SIM swaps do not carry the approving worker (needs the Worker Anchor on the adjustment and SIM change records). | 1 | new | – |
| G17 | Convergence headroom | The lines a household holds with other operators (convergence headroom) are in no product; they need consented customer declarations. | 1 | new | – |
| G18 | Social tariff eligible population | Take-up rates need eligible-population denominators (benefit recipients by area) from official statistics; no reference product holds them. | 1 | new | – |
| G11 | Network equipment lifecycle | The Network Resource Specification Catalogue carries end of support, but its resource classes do not yet list radio units and basebands; the equipment end-of-life and swap plan (DP337) and the network fixed asset register are R2, and network equipment e-waste has no route. | 1 | partly in backlog | Network Fixed Asset Register |
| G14 | New connection early life | The first 90 days of a new home connection (late activation, early faults, early cancellation) need the home connection journey and early-life outcome products, both R2; R1 stops at activation. | 1 | in backlog | New Connection Early-Life Outcome |
| G16 | Business cost-to-serve | Shared network, service desk and account management cost per business customer needs an allocation driver table beyond the general ledger; the monthly cost-to-serve allocation is R2. | 1 | in backlog | Business Cost-to-Serve Allocation Monthly |
| G21 | Speed conformity evidence | Certified speed measurements and line throughput for internet access speed conformity (Open Internet Regulation Article 4) are R2. | 1 | in backlog | Certified Speed Measurement Results |
| G15 | Incident significance criteria | National significance thresholds for network incident notification differ by member state and sit with the Cyber Resilience horizontal; the Regulatory Rule Parameter Reference (DP463) can hold them but they are not loaded, so the pack supplies impact figures without the threshold test. | 1 | fix existing | – |
| G25 | Addressable TV advertising | Ad decisions, impressions and ad revenue have no product; out of scope unless the operator sells TV advertising. | 0 | new | – |
| G19 | Device blocklists and insurance claims | Device blocklist checks (IMEI blocking of lost, stolen and fraudulent devices) are R2 (DP427), and device insurance claims are only summarised on insurance policies (a claims-level feed is a Backlog idea if insurers share it). | 0 | in backlog | – |
| G20 | Tower and energy payables | Reconciling towerco charges and site energy needs the operator's supplier invoice lines, which are R2. | 0 | in backlog | Supplier Invoice Lines |
| G22 | Network sharing traffic per operator | Traffic per operator on shared radio cells (MOCN) is not a column of the cell KPI products; the cell usage aggregate and the sharing settlement are R2. | 0 | in backlog | – |
| G23 | Retail visits and digital basket | Retail shop visits (read by the CVM horizontal) are R2 and digital basket and checkout events are a Backlog item; cart abandonment stays with CVM's digital analytics. | 0 | in backlog | Store Visit Log; Digital Basket and Checkout Events |
| G24 | EMF evidence for operator sites | Electromagnetic field (EMF) evidence for operator sites that are not on a Telco Towers site has no R1 product; tower sites read Telco Towers. | 0 | in backlog | Site EMF Compliance Assessment |

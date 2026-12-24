# Shipping and Logistics: use-case research

Research date: 14 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
the 120 added on 14 December 2026, and fresh evidence for 0 that were already there. Together they are the
**top 120** data and AI use cases for shipping and logistics, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 50 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 20 gaps where the use cases need data the 234 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | Comm | Net | Voy | Port | Frt | Whs | Cust | Safe | Fin | ESG | Tech | People | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Container (liner) shipping | 4 | 3 | 1 | · | · | · | 1 | 2 | 4 | 3 | · | · | **18** |
| Bulk, tanker and gas shipping | 1 | 1 | 4 | · | · | · | · | 2 | 2 | 1 | · | 1 | **12** |
| Short-sea, ro-ro and ferry freight | · | 1 | · | 2 | 1 | · | 1 | 3 | 1 | 2 | · | 1 | **12** |
| Ports, terminals and marine services | 1 | · | · | 6 | · | · | 1 | · | · | 3 | · | · | **11** |
| Freight forwarding and customs brokerage | 1 | · | · | · | · | · | 5 | · | 3 | 1 | · | · | **10** |
| Road freight | 2 | 1 | · | · | · | · | · | 2 | 2 | 1 | · | 2 | **10** |
| Rail freight, intermodal and inland waterways | · | 4 | · | · | 2 | · | · | 1 | · | · | 2 | · | **9** |
| Air cargo | · | 1 | · | · | 2 | · | 2 | 2 | 1 | · | · | · | **8** |
| Contract logistics and warehousing | · | · | · | · | · | 5 | 1 | · | 1 | 1 | · | 1 | **9** |
| Parcel, express and last mile | 1 | · | · | · | 3 | · | 1 | · | 1 | · | · | 1 | **7** |
| Cross-industry functions | 1 | · | · | · | · | · | · | 4 | 1 | 2 | 5 | 1 | **14** |
| **Total** | **11** | **11** | **5** | **8** | **8** | **5** | **12** | **16** | **16** | **14** | **7** | **7** | **120** |

Domains: Comm commercial and customer · Net network and capacity planning · Voy vessel and voyage operations · Port
port and terminal operations · Frt freight execution on land · Whs warehouse and fulfilment · Cust customs and trade
compliance · Safe safety, security and sanctions · Fin finance and control · ESG sustainability · Tech technology and
resilience · People people and workforce.

## How the 120 were chosen

Fourteen research lanes worked in parallel: eleven by function (the canonical model, identifiers, standards and
licences, maritime and transport regulation and the regulatory calendar, fleet, class, maintenance and crew
certificates, voyages, AIS, noon reports, fuel and routing, chartering, laytime and demurrage, bulk and tanker
commercial, liner network, bookings, stowage and the container fleet, port calls, berths, yards, gates and marine
services, maritime safety, security, dangerous goods and sanctions, shipments, transport documents and customs,
forwarding, pricing, procurement of capacity and freight audit, and emissions accounting and decarbonisation at sea
and on land) and three by business type (road freight, rail, intermodal and inland waterways, air cargo, and contract
logistics, warehousing, parcel and last mile). Primary sources came first: regulators and supervisors, standard
setters, company filings, enforcement records and official statistics. The lanes returned 220 use cases; merging
duplicates left 170.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 6 use cases per business type where the evidence supports it, at least 3 per domain, at most
6 in any business type and domain cell, and at most 20 cross-industry. Tier 1 scores 18 or more (2 use cases),
tier 2 from 16 to 17.5 (19), tier 3 below 16 (99). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 288 unique sources, 214 returned readable text,
70 refused automated access and 4 were dead.

| Research lane | Use cases | In top 120 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| air-cargo | 9 | 7 | 8 | 5 | 2 | 1 |
| chartering-bulk | 8 | 3 | 7 | 6 | 1 | 0 |
| domain-reviews | 37 | 29 | 39 | 34 | 5 | 0 |
| emissions | 8 | 7 | 14 | 11 | 3 | 0 |
| fleet-technical | 7 | 4 | 9 | 7 | 2 | 0 |
| forwarding-pricing | 9 | 4 | 7 | 6 | 1 | 0 |
| gap-landside | 14 | 11 | 15 | 3 | 12 | 0 |
| gap-shortsea-roro | 10 | 9 | 25 | 18 | 6 | 1 |
| liner-equipment | 8 | 5 | 8 | 8 | 0 | 0 |
| marine-safety-sanctions | 9 | 5 | 12 | 10 | 1 | 1 |
| ports-terminals | 9 | 7 | 11 | 9 | 2 | 0 |
| road-rail-barge | 10 | 7 | 11 | 6 | 5 | 0 |
| shipments-customs | 10 | 7 | 19 | 15 | 4 | 0 |
| sl-method | 8 | 6 | 12 | 10 | 2 | 0 |
| sl-regulation | 11 | 9 | 4 | 1 | 3 | 0 |
| voyage-performance | 9 | 7 | 7 | 5 | 2 | 0 |
| warehousing-parcel | 8 | 5 | 5 | 3 | 2 | 0 |

**Known limits.** Research lanes share a web-search allowance that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **Twenty data products declare 26 KPI metrics** that the use-case authors requested, added to the product definitions and regenerated, so every use-case metric is declared by its product:
  DP001 Vessel Register (`ships_without_imo_number`); DP066 Hire and Freight Payment Ledger (`war_risk_premium_received_eur`, `war_risk_premium_paid_eur`, `war_risk_premium_recovery_ratio`); DP093 Demurrage and Detention Charge Register (`waived_charge_count`); DP140 Ferry Freight Check-In Register (`rolled_with_documents_ready_count`); DP174 Ro-Ro Dangerous Goods Stowage Check (`recorded_stowage_decision_count`); DP205 Customs Hold Register (`customs_import_hold_count`); DP210 Tariff Classification Register (`classifications_on_2028_edition_count`); DP211 CBAM Declarant Data Register (`cbam_lines_with_emissions_count`); DP219 Transit Declaration Register (`enquiry_or_recovery_transit_count`); DP261 Cargo Theft and Fraud Incident Register (`fictitious_pickup_loss_eur`, `own_fleet_theft_loss_eur`); DP273 Driver Hours Compliance Daily (`four_week_return_at_risk_count`); DP284 Train Run Event Stream (`delayed_departure_count`, `uncoded_delayed_event_count`); DP313 Cold Chain Excursion Register (`destroyed_excursion_count`); DP328 Warehouse Inventory Register (`lot_traceable_units`, `lot_traceable_unit_share`); DP340 Parcel Event Stream (`pickup_point_return_parcel_count`); DP369 Site Energy Meter Reading (`electricity_kwh`); DP372 ETS Allowance Transaction Ledger (`purchase_settlement_eur`, `average_purchase_price_eur`); DP374 ETS Surrender Ledger (`ice_class_reduction_company_count`); DP375 FuelEU Compliance Balance (`ice_class_exclusion_ship_period_count`); DP399 Location Register (`uncoded_active_rail_terminal_count`).

## Model gaps

40 of the 120 use cases name at least one dataset the model does not hold. 16 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 120 | Status | Backlog items |
|---|---|---|---:|---|---|
| G03 | Last-mile run costs, parcel-to-stop links and locker detail | Route Stop Economics Daily (DP361) costs each run from two extracts no product holds: finance's standard last-mile cost per van-hour by country and the courier subcontract settlement lines (amount due under the contract rate, then the amount settled), so a run's cost cannot be traced to a governed record. No product links a parcel to its delivery point (the address validation service's matches) or to its planned stop (the route platform's plan); the Delivery Stop Record (DP347) holds stops without parcels. Locker use (DP359) is not split by compartment size, and a courier turned away from a full locker leaves no record. | 4 | new | – |
| G01 | Forwarding pricing references: lane groups, surcharge formulas and indices | Pricing's grouping of trade lanes has no product: ten products (DP197, DP222, DP225, DP236, DP237, DP245, DP246, DP248, DP249, DP439) carry the lane group as plain text, UNMAPPED where no mapping exists, with no governed list behind it. No product holds the surcharge formula a contract sets (the index, averaging window and factor a bunker or fuel surcharge follows), so freight audit tests a billed surcharge against the carrier's published schedule but cannot recompute it from the index; container and air freight rate indices are not held (bunker price indices are, in DP409). A quote win propensity score is a Backlog product (DP445). | 4 | partly in backlog | DP445 |
| G02 | Rail traction, brake tests and inland waterway waiting | Locomotives are a Backlog product (DP299 Rail Locomotive Register): train compositions (DP296) identify a locomotive by vehicle number only and EU Taxonomy screening (DP465) covers wagons only. Brake test records are not held, so brake data is checked only as far as the wagon register carries it. Intermodal Departure Performance (DP301) is at its column limit and reads neither the train's track access charges nor its gross mass. On inland waterways, lock waiting stays inside barge underway hours (DP300) and waiting-area time before a terminal call is not split from the call's own waiting (DP285); both products are at their column limit, so lock and waiting-area time are read per slot in the lock and berth slot register (DP290), not per voyage day or call. | 4 | partly in backlog | DP299 |
| G04 | Other carriers' events, the control tower and paper releases | The Shipment Control Tower (DP195) shows VGM acceptance and free time for the group line's own boxes only: no product holds other carriers' VGM acknowledgements or their merchant demurrage and detention free-time tariffs. No load event source covers shipper-owned containers outside the line's own fleet, so the Booking-to-Load Conversion View (DP123) leaves their loading unmeasured. The tower carries no dangerous goods screening hold (it is past its column limit) and serves internal staff only: customer self-service waits for a row-level entitlement on the ordering customer. Paper bills presented at the release desk are not logged, so the Transport Document Fraud Score (DP199) cannot set its unknown-requester and holder signals for paper bills. | 3 | new | – |
| G07 | Contract logistics cost base, SLA terms, counts and serials | Contract profitability (DP458) and the client SLA scorecard (DP338) read extracts no product masters: site occupancy and energy invoices by site and month, and each contract's SLA terms (KPI, target, time standard, credit rule and cap). On open-book contracts the full cost base (equipment, IT, consumables, site management) is not held, so a management-fee true-up is not computed, and no product links a contract to every site that serves it. Stock counts are held as variances only (DP333), so inventory accuracy is not measured on the stock actually counted, and serial numbers are held as a lot only, so a serial-level recall needs a child product. | 3 | new | – |
| G08 | Hub throughput and modal intensity for emissions | No product holds the tonnes and TEU each hub or terminal handles per month (container moves carry no mass and quay crane cycles cover the quay only), so hub operation intensities (DP380) and a terminal's emissions per TEU (DP387) cannot rest on primary throughput. Modal Shift Performance (DP302) compares CO2e per tonne, not per tonne-km, although the shipment emissions ledger now holds transport work; showing both needs two more columns. | 3 | new | – |
| G05 | Berth operations: other lines' arrival accuracy, closures, ro-ro events and tides | The ETA Accuracy Scorecard (DP053) scores the group's own voyage legs only, so the arrival estimates terminal planners use for other lines' ships at group terminals are never scored. Berth closure periods (maintenance, dredging) are not held, so berth utilisation (DP431) cannot deduct part-day outages. No ro-ro terminal event stream records ramp down and the first and last unit off and on, so a ferry turnaround (DP149) cannot be split into discharge, idle and load time; tidal berth windows are a Backlog product (DP139), so overruns are not attributed to tide; and at ports with no group berth plan a turnaround is not measured against the timetable. | 3 | partly in backlog | DP139 |
| G06 | Port State control evidence: company performance and ballast water records | The Ship Risk Profile Estimate (DP177) reads flag and recognised organisation performance but not company performance: no product holds the performance level port State control gives each ISM company (the published lists of low and very low performing companies, or a derivation from the company's ships' inspection history). Ballast water record entries (each ballast operation, whether the treatment system was used or a contingency measure applied) are a Backlog product (DP159), so ballast water compliance rests on the treatment system register (DP018) and its D-2 date. | 3 | partly in backlog | DP159 |
| G10 | Maintenance work orders, spares history and retrofit projects | No product is keyed on the maintenance work order: defects (DP008) and terminal machine stops (DP429) carry an order reference only and planned maintenance carries none, so work cannot be followed order by order, and the HR and Workforce work order anchor has no shipping source. The Spare Parts Inventory Register (DP027) is current state only, so off-hire analysis cannot tell whether a part was in stock when it failed. Machinery data sheets and drawings (DP005) and retrofit projects per ship (DP029) are Backlog products. | 2 | partly in backlog | DP005; DP029 |
| G13 | Road vehicle masses, eFTI messages and statistics returns | The Vehicle Register (DP250) holds permissible mass but not payload or unladen mass, so a truck's load factor under EN ISO 14083 is computed without the vehicle's own capacity; it is at 16 columns and, as a core master, may take both. Submissions to and acknowledgements from eFTI platforms (DP186; the eFTI Data Set Store keeps the latest status only) and the road freight statistics return that sampled hauliers file (DP451) are Backlog products. | 2 | partly in backlog | DP186; DP451 |
| G12 | Party duplicates and contacts | Candidate duplicate parties found by a matching run, with the steward's decision, are a Backlog product (DP423 Party Duplicate Candidate Log), so duplicates in the Party Register (DP398) are not tracked to a decision. Business contact points per party (DP420 Party Contact Register) are Backlog too, to be bound to the Contact Centre and Service horizontal's contact product rather than duplicated. | 2 | in backlog | DP423; DP420 |
| G09 | Vessel particulars beyond the Vessel Register | The Vessel Register (DP001) is at its 20-column limit, so it holds neither shore power fitment nor at-berth power demand per ship (Shore Power Compliance by Call, DP397, reads them from a fleet particulars extract), nor a cargo intake at a homogeneous container weight (the Slot Utilisation View, DP125, measures weight against summer deadweight, so a full ship reads well below 1 by weight). A vessel particulars child product would hold them. | 2 | fix existing | – |
| G11 | Incident, security and OT system links | The Incident Register (DP164) has no link to the security incident and NIS2 notification the Cyber Resilience horizontal holds, no ICT-contributory cause (GNSS interference, electronic chart or machinery-control software failure) and no last-change time; it is at 19 columns. The Ship and Terminal OT System Register (DP434) does not name the cranes or gates a control system runs, so a crane stop cannot be placed on its controller, and no product holds dated works windows on shipboard OT systems. Group terminals carry no critical-infrastructure marker. | 2 | fix existing | – |
| G15 | Air allotment bookings, ULD control and ONE Record exchange | The Air Allotment Utilisation Ledger (DP307) reads the air contract system's bookings at departure per allotment line, with handovers and releases, as an extract no product masters, and the airline booking trail (DP305) carries no allotment line to cross-check it. Airline ULD control receipts (issue and return of devices) and the owners' demurrage rates are not held, and the ULD Register (DP317) keeps only the current or last custody period, so owners' claims on past custody cannot be checked. Rejected and failed ONE Record change requests add no revision, so the ONE Record Logistics Object Store (DP316) cannot give a rejection rate, and the server's audit trail and access delegations have no product. | 1 | new | – |
| G17 | Consumer parcel commerce and service records | No product holds the consumer parcel service catalogue and rate cards (service level, size or weight band, zone, price, validity) that shipper accounts point to (DP343) and that parcel charges are rated against (DP354); nor a consumer's label purchase and payment, an on-demand collection booking with its promised window and outcome (DP347 holds the executed stop only), or a parcel network disruption record (depot, sort-centre and delivery-area disruptions with the areas hit, start, recovery and parcels affected) with the service alerts published. The CVM and Marketing and the Contact Centre and Service horizontals leave those anchors unbound for parcels. | 1 | new | – |
| G14 | Voyage cost and performance evidence | No product holds the port services tariffs (port dues, pilotage, towage, mooring) a call is charged under: the Port Disbursement Account Register (DP043) keeps the tariff edition as text, so a disbursement line is checked against the call, not the tariff. The Voyage Result Record (DP047) leaves the war-risk additional premium out of voyage cost; the Route and Transit Record (DP048) holds it per passage until the owners decide whether margin should carry it. Voyage fuel and route anomaly events (DP056) and the value of accepted weather routing advice (DP057) are Backlog products. | 1 | partly in backlog | DP056; DP057 |
| G18 | CBAM value basis and other customs and excise regimes | The CBAM Declarant Data Register (DP211) holds embedded emissions where known but not whether each figure is the supplier's actual value or a default value. Records of goods under inward processing, end-use or temporary admission until discharge (DP443; only customs warehousing has a ledger), excise goods movements under duty suspension at the tax warehouses contract logistics runs (DP457) and the match of client products to forced labour prohibition decisions (DP442) are Backlog products. | 1 | partly in backlog | DP442; DP443; DP457 |
| G16 | Parcel regulatory return inputs | The Parcel Delivery Regulatory Return (DP360) counts persons by status at 31 December only; the return's 30 June counts wait for the HR and Workforce horizontal to supply headcount by status at that date. The Courier Subcontractor Register (DP345) holds one main service per contract, so the steps each subcontractor performs need a child product (one row per subcontractor and step). No register lists the group's parcel delivery services per provider entity and member state; the return names them once a year. | 1 | fix existing | – |
| G19 | Enterprise records the HR and Cyber horizontals need | No shipping product holds permits to work (hot work, enclosed-space entry, work at height, electrical isolation) on board or at terminals and warehouses; a log of declared emergencies (shore emergency-response activations, terminal weather stoppages, port closures) with declaration and stand-down times; a register of the employment AI the group runs (warehouse task allocation, rostering, dispatch); a procurement vendor master with supplier category and ICT or OT flag; the group's record of processing activities; an access log of crew medical records and crew lists; or an outage record for a terminal or parcel network as a whole (terminal operating system, gate or sort control down). The HR and Workforce and Cyber Resilience anchors that need them stay unbound for shipping. | 0 | new | – |
| G20 | Finance records read as extracts | Several products read finance systems through extracts no product masters: receivables open items and the customer credit master (DP240, DP081), cost-centre actuals and the cost of capital (DP239), the lease accounting sub-ledger for chartered-in ships (DP080), the pool manager's fee (DP082) and the turnover, CapEx and OpEx behind EU Taxonomy alignment (DP465). The Finance and Procurement horizontal, in build, plans receivables, customer credit exposure and a cost-centre hierarchy; binding to it is preferred to copying them here. Freight derivative (FFA) trades are a Backlog product (DP077). | 0 | partly in backlog | DP077 |

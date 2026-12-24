# Shipping and Logistics industry pack

**451 pre-built, validated FLUID data products and 120 business use cases for a maritime and
logistics group**, defined with the [FLUID](https://open-data-protocol.github.io/fluid/) data-product standard at
**schema v0.7.6** and validated by the Forge Engine (v0.50.3 in CI). The pack models a fictional
mid-sized EU group that moves and stores other people's goods at sea, in port and on land: container (liner) shipping,
bulk, tanker and gas shipping, short-sea ro-ro and ferry freight, ports and terminals, forwarding and customs brokerage,
road, rail, intermodal and inland-waterway freight, air cargo, contract logistics and warehousing, and parcel and last
mile. The pack is built in numbered releases. It is about real water-borne shipping, not "shipping" as a word for delivery: more than half of Release 1 is
ships, voyages, ports and the sea leg. Release 1 (December 2026) holds the products the top 120 use cases need, with
every domain and business type populated; Release 2 adds 217 more and 17 sit in the backlog (the ids are frozen, so
nothing moves).

## How this pack is built

- **The group's book of record.** Ships and their technical state, voyages and fuel, charter parties and laytime, the
  liner network, bookings and containers, port calls, berths and terminal moves, maritime safety, security and
  sanctions, shipments and transport documents, customs declarations and ICS2 filings, forwarding and freight audit,
  road trips and drivers' hours, rail and barge, air waybills, warehouses, parcels, and the emissions ledgers that EU
  ETS, FuelEU Maritime, EU MRV and IMO DCS ask for. Keys follow the industry's own identifiers (IMO number, UN/LOCODE,
  ISO 6346 container numbers, DCSA booking and transport document references, the EMSWe visit id, air waybill numbers)
  held as attributes of one group key per entity (`vessel_id`, `port_call_id`, `booking_id`, `shipment_id`,
  `location_id`, `party_id`); each key has one owning product. Contract ids carry the `sl_` prefix.
- **Licence-clean.** Standards that are licensed (ISO 6346, EN ISO 14083, ISO 19030, BIMCO forms, IATA manuals, WCO
  texts, commercial AIS feeds) appear as field names and code values only; sample values are fictitious.
- **Personal data.** Seafarers, drivers and warehouse staff appear only as a worker key bound to the
  [HR and Workforce](../hr-workforce/README.md) horizontal; tachograph data serves compliance only; consignee and
  recipient data is masked; sanctions, security and dangerous-goods detail is restricted and reaches agents only as flags.
- **The deep dive.** The Shipment Control Tower (DP195) joins bookings, legs, milestones, port calls, transport
  documents, customs and ICS2 status, air and road legs into one governed row per live shipment: where it is, when it
  lands and what holds it up.

## The model

| | |
|---|---|
| Sectors (business types) | Container (liner) shipping, Bulk, tanker and gas shipping, Short-sea, ro-ro and ferry freight, Ports, terminals and marine services, Freight forwarding and customs brokerage, Road freight, Rail freight, intermodal and inland waterways, Air cargo, Contract logistics and warehousing, Parcel, express and last mile, Cross-industry functions |
| Data domains | 16 |
| Data products | 451 (128 SDP, 245 ADP, 78 CDP): source-aligned, aggregate and consumer-aligned data products, held in the `bronze/`, `silver/` and `gold/` folders |
| Use cases | 120 in `fluid.dev/optimizer/v2`, the top 120 ranked from fourteen research lanes, two gap passes and a Release 1 extension lane, values in EUR for the reference group, each value expert-reviewed |
| Research | [`use-case-research/`](use-case-research/README.md): evidence, the ranked library and the gap register |

### Data products by domain

| Domain | SDP | ADP | CDP |
|---|---:|---:|---:|
| Fleet and Technical Management | 4 | 22 | 2 |
| Voyage Operations and Performance | 10 | 11 | 4 |
| Chartering and Bulk Commercial | 3 | 15 | 6 |
| Liner Network, Booking and Equipment | 6 | 29 | 8 |
| Ports and Terminals | 14 | 9 | 7 |
| Maritime Safety, Security and Sanctions | 10 | 16 | 4 |
| Shipments, Documents and Visibility | 8 | 10 | 6 |
| Customs and Trade Compliance | 3 | 19 | 3 |
| Forwarding, Pricing and Commercial | 2 | 20 | 6 |
| Road Freight and Fleet | 7 | 21 | 3 |
| Rail, Intermodal and Inland Waterways | 9 | 16 | 3 |
| Air Cargo | 5 | 11 | 1 |
| Warehousing and Contract Logistics | 7 | 13 | 4 |
| Parcel, Express and Last Mile | 6 | 13 | 7 |
| Emissions and Decarbonisation | 9 | 18 | 13 |
| Reference Data and Anchors | 25 | 2 | 1 |

Browse [`catalogue.csv`](catalogue.csv) for the full index, and the layer dictionaries in
[`bronze/`](bronze/README.md), [`silver/`](silver/README.md) and [`gold/`](gold/README.md).

## Platform shape

- **Source**: every SDP **accepts events from a Redpanda Kafka estate**: CDC topics for the
  systems of record (fleet management, the master-data hub, booking and documentation, the terminal operating systems,
  forwarding and customs, transport management, warehouse management, parcel sortation and finance), event topics for
  AIS positions, engine sensors, port-call timestamps, transport events and tachographs, and periodic merges from
  reference lists (UN/LOCODE, tariff, dangerous goods, currency). The acquisition is declared in each contract's
  `builds` block.
- **Lakehouse**: every product is a **governed Delta table in Databricks Unity Catalog** (`binding.platform:
  databricks`), in catalogs `sl_bronze`, `sl_silver` and `sl_gold`, workspace region `eu-central-1`. ADP and CDP
  products build with `dbt-databricks` (scheduled) or Spark Structured Streaming (continuous). Platform bindings are
  `deployment-mode: mock`.
- **Residency**: EU only on every product: `eu-central-1` and `eu-west-1`, no transfer outside the EU,
  `enforcementMode: strict`.
- **Personal and restricted data**: where a product only joins on a personal identifier, it is hashed or tokenised in
  the source feed (`policy.privacy.masking`); other personal data is restricted to the data stewards and the personas
  named for it (`policy.authz.columnRestrictions`), and so are sanctions, security and crew medical records. The AI agent
  gateway is denied those columns.
- **AI governance**: every product carries an `agentPolicy` (open, controlled, restricted or none); training,
  fine-tuning and embedding are denied on all.
- **Semantics**: every product declares OSI-aligned entities, dimensions, measures and KPI metrics, with AI
  instructions, example questions and synonyms for agents.

## Use cases

The top 120 use cases come from fourteen research lanes, two gap passes and a Release 1 extension lane across the ten
business types and the group's functions, checked against their sources, merged, ranked by evidence with floors per business type (at least
45 water-borne; 66 of the 120 in Release 1), written as `fluid.dev/optimizer/v2` files that name the products they need, the
product metrics that show they work and a value model sized for the reference group, and then value-reviewed by six
independent expert reviewers. See the generated catalogue in [`use-cases/README.md`](use-cases/README.md) and the
method, matrix and gaps in [`use-case-research/README.md`](use-case-research/README.md).

## Load into a Command Center

Import the use cases with the Command Center's catalogue importer (the command is in
[`use-cases/README.md`](use-cases/README.md)) and `fluid publish` the contracts in layer order (SDP, then ADP,
then CDP). Needs the `fluid` CLI (data-product-forge 0.27 or later).

## Validation

```bash
# every contract (the Databricks provider requires a warehouse id in the environment; no workspace is touched)
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh shipping-logistics

# the pack gates
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/check_packs.py
python tools/build_index.py --check
```

CI re-runs every gate on every commit. The contracts are generated from one definition per product in
[`workbench/shipping-logistics/products/`](../workbench/shipping-logistics/products/), checked by
`skills/industry-model-builder/scripts/check_product.py`: edit those and re-run
`python workbench/shipping-logistics/generate.py`, never the YAML by hand. The method that built this pack is the
[industry-model-builder skill](../skills/industry-model-builder/SKILL.md).

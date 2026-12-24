# SDP: Source-aligned data products

The `bronze/` folder holds the pack's source-aligned data products (SDPs). Immutable events and mastered records as emitted by the operational systems, the master-data hub and the AIS and sensor feeds (taxonomy tier: **Source**), accepted from Redpanda Kafka topics (`builds[].pattern: acquisition`, `source.kind: kafka`, continuous, at-least-once with a DLQ) and landed as governed Delta tables in Databricks Unity Catalog (`sl_bronze`).

128 data products. Back to the [pack](../README.md).

## Fleet and Technical Management (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP001 | [Vessel Register](dp001_vessel_register.fluid.yaml) | One row per vessel the group touches (owned, bareboat or time chartered in, managed, fixed for a voyage, a vessel-sharing partner's ship, or any ship calling at its terminals or carrying its cargo), current view keyed on vessel_id alone; history in Vessel Identity History (DP015). | streaming | internal | open |
| DP002 | [Vessel Component Register](dp002_vessel_component_register.fluid.yaml) | One row per component position (machinery or system item) in the equipment hierarchy of one ship the group technically manages, current view keyed on component_id alone. | daily | internal | open |
| DP003 | [Class Society Feed Record](dp003_class_society_feed_record.fluid.yaml) | One row per record (class status, certificate, survey, condition of class, statutory recommendation or memorandum) that a classification society's feed reports for one ship on one feed date; kept as received and appended, never updated. | daily | internal | open |
| DP004 | [Engine Condition Sensor Stream](dp004_engine_condition_sensor_stream.fluid.yaml) | One row per reading of one sensor channel on one engine, generator or turbocharger (a Vessel Component Register position) of one ship at one sample time, as the onboard monitoring system sent it; append-only. | streaming | internal | open |

## Voyage Operations and Performance (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP032 | [Voyage Register](dp032_voyage_register.fluid.yaml) | One row per voyage of one vessel as the voyage management system opens it (a liner voyage in one direction, a voyage charter, a COA lift, a time-charter employment, a ro-ro sailing or a ballast or positioning voyage), current view keyed on the surrogate voyage_id, which carries the carrier voyage number and the DCSA Universal Voyage Reference. | streaming | internal | open |
| DP033 | [AIS Position Stream](dp033_ais_position_stream.fluid.yaml) | One row per AIS position message received from one ship, as the feed delivered it | streaming | confidential | controlled |
| DP034 | [Bunker Delivery Note Register](dp034_bunker_delivery_note_register.fluid.yaml) | One row per bunker delivery of one fuel grade to one ship, in one bunkering | daily | confidential | controlled |
| DP035 | [Ship Report Register](dp035_ship_report_register.fluid.yaml) | One row per ship report of any type from one vessel, as the ship sent it | streaming | internal | open |
| DP036 | [Fuel Quality Test Record](dp036_fuel_quality_test_record.fluid.yaml) | One row per result of one test parameter on one fuel sample, as the testing laboratory reports it; a retest of a sample is a new row | daily | confidential | controlled |
| DP037 | [Speed Instruction Log](dp037_speed_instruction_log.fluid.yaml) | One row per speed instruction given to one vessel on one voyage, whether by the group's operations, a time charterer or the master, as the voyage management system logs it | hourly | internal | open |
| DP038 | [Vessel Track Weather Hindcast](dp038_vessel_track_weather_hindcast.fluid.yaml) | One row per vessel per UTC hour of hindcast weather at the ship's own track position (wind, waves, swell, current), as the weather provider returns it for the group's operated ships | daily | confidential | controlled |
| DP039 | [Voyage Plan Record](dp039_voyage_plan_record.fluid.yaml) | One row per planned leg of one voyage per plan version, as the voyage management system holds the operator's voyage plan; a re-plan saves a new version and marks the previous one SUPERSEDED | hourly | internal | open |
| DP040 | [Weather Routing Advice Log](dp040_weather_routing_advice_log.fluid.yaml) | One row per routing advice a routing service issued to one vessel for one voyage (pre-departure route, en-route update or weather warning), with its predictions and the master's response | hourly | confidential | controlled |
| DP425 | [ECA Fuel Changeover and Sulphur Compliance Log](dp425_eca_fuel_changeover_and_sulphur_compliance_log.fluid.yaml) | One row per fuel changeover of one ship as its log records it: the switch to compliant fuel before entering an emission control area (ECA) or after berthing in an EU port, or the switch back after leaving the ECA or before unberthing, with time, position, fuels, sulphur content and compliant fuel on board. | hourly | internal | open |

## Chartering and Bulk Commercial (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP058 | [Statement of Facts Event Register](dp058_statement_of_facts_event_register.fluid.yaml) | One row per statement-of-facts event recorded on a port call by the master or the port agent, with its time and signature status | streaming | confidential | controlled |
| DP059 | [Cargo Enquiry Stream](dp059_cargo_enquiry_stream.fluid.yaml) | One row per cargo enquiry received from a broker or shipper, as first logged | streaming | confidential | controlled |
| DP060 | [Market Assessment Feed](dp060_market_assessment_feed.fluid.yaml) | One row per licensed assessment value per index per date: one value a price publisher issues for one index route, on one basis, for one assessment date, in its latest corrected form; natural key (publisher_party_id, index_code, market_route_code, assessment_basis_code, assessment_date) | daily | confidential | controlled |

## Liner Network, Booking and Equipment (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP084 | [Container Equipment Register](dp084_container_equipment_register.fluid.yaml) | One row per container the group owns, leases or manages, in its current state, keyed on equipment_reference (ISO 6346, field names only); lifecycle history in a separate port | hourly | internal | open |
| DP085 | [Container Event Stream](dp085_container_event_stream.fluid.yaml) | One row per DCSA equipment event received for one of the line's own containers | streaming | internal | open |
| DP086 | [Booking Message Stream](dp086_booking_message_stream.fluid.yaml) | One row per DCSA Booking 2.0 interaction between the line and a customer (request, update, amendment, confirmation, rejection or decline, cancellation), as the booking system recorded it | streaming | confidential | controlled |
| DP087 | [Reefer Telemetry Stream](dp087_reefer_telemetry_stream.fluid.yaml) | One row per reading of one reefer container's machinery at one reading time, as one monitoring source delivered it (a reading sent live and again in a trip download arrives twice) | streaming | internal | open |
| DP088 | [Ro-Ro Equipment Register](dp088_ro_ro_equipment_register.fluid.yaml) | One row per ro-ro cargo unit the group owns or leases that is not an ISO container (roll trailer, cassette, semi-trailer), in its current state, keyed on roro_equipment_id alone; port tractors are terminal handling equipment (DP138) | daily | internal | open |
| DP089 | [Stowage Plan Snapshot](dp089_stowage_plan_snapshot.fluid.yaml) | One row per container position (bay, row and tier) in one version of one stowage plan type for one port call; natural key port_call_id, plan_type_code, plan_version, bay_row_tier | streaming | internal | open |

## Ports and Terminals (14)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP126 | [Port Call Register](dp126_port_call_register.fluid.yaml) | One row per call of one vessel at one port, in its current state (own and chartered ships at any port, any ship at the group's terminals); port_call_id is a group surrogate carrying the EMSWe Visit ID and the terminal's vessel-visit reference | streaming | internal | open |
| DP127 | [Terminal Register](dp127_terminal_register.fluid.yaml) | One row per terminal (container, ro-ro, dry bulk, liquid bulk or multipurpose) in its current state, keyed on terminal_id alone; SMDG code and GLN are attributes | daily | internal | open |
| DP128 | [Berth and Quay Register](dp128_berth_and_quay_register.fluid.yaml) | One row per berth or quay section in its current state, keyed on berth_id alone (history in a separate port) | daily | internal | open |
| DP129 | [Berth Plan](dp129_berth_plan.fluid.yaml) | One row per berth window of one port call in each plan version, keyed on the window and its plan version | hourly | internal | open |
| DP130 | [Gate Transaction Register](dp130_gate_transaction_register.fluid.yaml) | One row per container, bare chassis or unaccompanied ro-ro semi-trailer handled in one truck visit at a terminal gate, with truck_visit_id, gate-in and gate-out times | streaming | restricted | restricted |
| DP131 | [Maritime Single Window and PCS Message Log](dp131_maritime_single_window_pcs_message_log.fluid.yaml) | One row per formality message sent to or received from the port community system or the maritime single window, with its port call, formality and acknowledgement | streaming | internal | open |
| DP132 | [Port Call Timestamp Event Stream](dp132_port_call_timestamp_event_stream.fluid.yaml) | One row per timestamp event received for one port call, as sent, with its classifier, so an estimate and the later actual both remain | streaming | internal | open |
| DP133 | [Shore Power Session Stream](dp133_shore_power_session_stream.fluid.yaml) | One row per shore power connection session of one ship at one berth or third-party port, for one port call | streaming | internal | open |
| DP134 | [Terminal Container Move Stream](dp134_terminal_container_move_stream.fluid.yaml) | One row per completed container move at one group terminal, from quay, yard, gate, or rail and barge hand-over | streaming | internal | open |
| DP135 | [Truck Appointment Register](dp135_truck_appointment_register.fluid.yaml) | One row per truck appointment at one terminal gate, in its current state, with its slot window, container or carrier booking reference and haulier | streaming | internal | open |
| DP136 | [Marine Service Order](dp136_marine_service_order.fluid.yaml) | One row per pilotage, towage or mooring order for one ship movement (arrival, departure or shift) of one port call, in its current state from order to performance or cancellation | hourly | internal | open |
| DP137 | [Quay Crane Cycle Stream](dp137_quay_crane_cycle_stream.fluid.yaml) | One row per quay crane cycle (one lift and move), as the terminal operating system closed it | streaming | internal | open |
| DP138 | [Site Handling Equipment Register](dp138_site_handling_equipment_register.fluid.yaml) | One row per item of handling equipment (crane, yard machine, tractor, forklift, AS/RS, sorter or conveyor) at a group terminal, warehouse or parcel hub, in its current state, keyed on terminal_equipment_id alone | daily | internal | open |
| DP427 | [Yard Block Register](dp427_yard_block_register.fluid.yaml) | One row per yard block (ground slots, stacking height, working capacity, reefer plugs, dangerous goods segregation zone) at a group terminal, in its current state, keyed on yard_block_id alone | daily | internal | open |

## Maritime Safety, Security and Sanctions (10)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP151 | [PSC Deficiency Extract](dp151_psc_deficiency_extract.fluid.yaml) | One row per deficiency code recorded in one port state control inspection of one ship, as published | daily | internal | open |
| DP152 | [Sanctions List Extract](dp152_sanctions_list_extract.fluid.yaml) | One row per entry on one published sanctions list (EU financial, EU vessel annex, UN, US or UK) as at one list version date | daily | restricted | restricted |
| DP153 | [Dangerous Goods Packing Certificate Extract](dp153_dangerous_goods_packing_certificate_extract.fluid.yaml) | One row per container or vehicle packing certificate signed by the packer for one cargo transport unit, as the dangerous goods declaration system receives it; a corrected certificate supersedes the earlier row | hourly | restricted | restricted |
| DP154 | [ISM Audit Finding Extract](dp154_ism_audit_finding_extract.fluid.yaml) | One row per finding raised in one audit or verification of a safety management system under the ISM Code, on board a ship (SMC) or at the company's office (DOC), internal or by the flag State or a recognised organisation | daily | internal | open |
| DP155 | [MARPOL Record Book Entries](dp155_marpol_record_book_entries.fluid.yaml) | One row per entry in a ship's Oil Record Book Part I or Part II or Garbage Record Book, as kept electronically or keyed from the paper book; a delivery ashore carries the port reception facility's waste delivery receipt | daily | internal | open |
| DP156 | [Maritime Security Area Register](dp156_maritime_security_area_register.fluid.yaml) | One row per security or war-risk area, current definition only; earlier definitions are kept in the history port | daily | confidential | controlled |
| DP157 | [Port Facility Security Event](dp157_port_facility_security_event.fluid.yaml) | One row per physical security event recorded at one of the group's terminals as an ISPS port facility: an access breach, another breach of security, a threat, suspicious activity, a security level change, a drill or an exercise | hourly | restricted | restricted |
| DP158 | [Ro-Ro Space Fire Watch Log](dp158_ro_ro_space_fire_watch_log.fluid.yaml) | One row per fire patrol round, video monitoring check or fire alarm in one vehicle, special category or ro-ro space of one ship on one sailing | hourly | internal | open |
| DP433 | [Flag and Recognised Organisation Performance Reference](dp433_flag_and_recognised_organisation_performance_reference.fluid.yaml) | One row per flag State or recognised organisation per port State control MoU per list year, as published: the flag's white, grey or black list place, or the organisation's performance level | monthly | internal | open |
| DP434 | [Ship and Terminal OT System Register](dp434_ship_and_terminal_ot_system_register.fluid.yaml) | One row per networked operational-technology system on one ship or at one terminal (bridge navigation, machinery control, cargo control, terminal operating system, crane and gate controllers), current view keyed on ot_system_id alone; ict_asset_id is held for the cyber binding | daily | restricted | restricted |

## Shipments, Documents and Visibility (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP179 | [Shipment Master](dp179_shipment_master.fluid.yaml) | One row per shipment (the forwarder's house job: one customer order moving goods end to end, all modes), current state keyed on shipment_id alone | streaming | confidential | controlled |
| DP180 | [Shipment Leg Register](dp180_shipment_leg_register.fluid.yaml) | One row per transport leg (one mode, one carrier, one start and end location) per shipment, current state keyed on shipment_leg_id alone | streaming | confidential | controlled |
| DP181 | [Shipment Party Role Register](dp181_shipment_party_role_register.fluid.yaml) | One row per party role per shipment, current state; a party holds a role on a shipment until the role changes | streaming | restricted | restricted |
| DP182 | [Transport Event Stream](dp182_transport_event_stream.fluid.yaml) | One row per transport event as the source reported it, never edited after receipt | streaming | restricted | restricted |
| DP183 | [Consignment Goods Item Register](dp183_consignment_goods_item_register.fluid.yaml) | One row per goods item per consignment on a shipment, current state | hourly | confidential | controlled |
| DP184 | [Logistic Unit Register](dp184_logistic_unit_register.fluid.yaml) | One row per logistic unit (pallet, carton, parcel or tote) per shipment, current state keyed on logistic_unit_id alone; a unit shipped again on a later shipment is a new row | hourly | confidential | controlled |
| DP185 | [Transport Document Message Stream](dp185_transport_document_message_stream.fluid.yaml) | One row per transport document event message received from an eBL platform (issue, transfer, surrender for delivery or amendment, void), as received and never updated | streaming | restricted | restricted |
| DP436 | [Client Purchase Order Line Register](dp436_client_purchase_order_line_register.fluid.yaml) | One row per client purchase-order line per version, as the client last amended it | hourly | confidential | controlled |

## Customs and Trade Compliance (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP200 | [Customs Filing Message Stream](dp200_customs_filing_message_stream.fluid.yaml) | One row per customs filing or response message as received (filing, amendment, acceptance, referral or rejection) | streaming | restricted | restricted |
| DP201 | [Low-Value Import Consignment Stream](dp201_low_value_import_consignment_stream.fluid.yaml) | One row per low-value consignment item as the carrier or platform sent it | streaming | restricted | restricted |
| DP202 | [Regular Shipping Service Authorisation Register](dp202_regular_shipping_service_authorisation_register.fluid.yaml) | One row per vessel or port registered under one regular shipping service (RSS) authorisation, per validity period (a modification or withdrawal closes the period; a modified entry opens a new row) | daily | internal | open |

## Forwarding, Pricing and Commercial (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP223 | [Carrier Invoice Line Stream](dp223_carrier_invoice_line_stream.fluid.yaml) | One row per carrier invoice, credit-note or CASS statement line as the carrier issued it, per receipt (a re-sent line is a new row) | hourly | confidential | controlled |
| DP224 | [Spot Rate Quote Stream](dp224_spot_rate_quote_stream.fluid.yaml) | One row per bookable spot rate quote as received: one carrier or marketplace offer for one lane, unit and ready date, per receipt (a revised offer is a new row) | streaming | confidential | controlled |

## Road Freight and Fleet (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP250 | [Vehicle Register](dp250_vehicle_register.fluid.yaml) | One row per road vehicle or trailer (own, leased, rented or a subcontractor's), current state keyed on vehicle_id alone; history in a version port | hourly | restricted | restricted |
| DP251 | [Tachograph Activity Stream](dp251_tachograph_activity_stream.fluid.yaml) | One row per activity change or positioning record from one tachograph unit, as downloaded from the vehicle unit or driver card | daily | restricted | restricted |
| DP252 | [Truck Parking Area Register](dp252_truck_parking_area_register.fluid.yaml) | One row per truck parking area per certification version | monthly | internal | open |
| DP253 | [Urban Access Zone Register](dp253_urban_access_zone_register.fluid.yaml) | One row per low-emission, zero-emission or time-window access zone per rule version, keyed on the zone with its version start date | monthly | internal | open |
| DP254 | [Vehicle Telematics Position Stream](dp254_vehicle_telematics_position_stream.fluid.yaml) | One row per telematics message from one vehicle or trailer unit, as received, partitioned by the day the unit recorded it | streaming | restricted | restricted |
| DP446 | [Fuel and Charging Card Transaction Stream](dp446_fuel_and_charging_card_transaction_stream.fluid.yaml) | One row per fuel, AdBlue, charging or toll-card transaction as the card issuer reports it | daily | restricted | restricted |
| DP447 | [Tachograph Download Register](dp447_tachograph_download_register.fluid.yaml) | One row per download of one driver card or one vehicle unit, with the period the file covers, its schedule flags and its signature check | daily | restricted | restricted |

## Rail, Intermodal and Inland Waterways (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP276 | [Inland Vessel Register](dp276_inland_vessel_register.fluid.yaml) | One row per inland vessel or barge identified by its ENI (owned, chartered in or seen in River Information Services or at the group's terminals), current view keyed on eni alone. | streaming | internal | open |
| DP277 | [Inland Waterway Fairway and Water Level Record](dp277_inland_waterway_fairway_and_water_level_record.fluid.yaml) | One row per gauge per observation or forecast time, as the national service published it | streaming | internal | open |
| DP278 | [Rail Wagon Register](dp278_rail_wagon_register.fluid.yaml) | One row per wagon, current view keyed on wagon_id, carrying its EVN, keeper marking and entity in charge of maintenance | daily | internal | open |
| DP279 | [Inland Terminal Lift Event Stream](dp279_inland_terminal_lift_event_stream.fluid.yaml) | One row per lift, yard shift or gate pass of one intermodal loading unit at one inland rail, road and barge terminal, as the terminal operating system reports it | streaming | internal | open |
| DP280 | [Inland Waterway Network and ENC Reference](dp280_inland_waterway_network_and_enc_reference.fluid.yaml) | One row per waterway object (fairway section, lock chamber, bridge, berth or gauge) per version, keyed on the object and dated by valid_from_date, with the inland ENC cell it sits in. | daily | internal | open |
| DP281 | [Intermodal Unit Register](dp281_intermodal_unit_register.fluid.yaml) | One row per intermodal loading unit (container under ISO 6346, swap body or semi-trailer under its ILU code) the group books, lifts or owns, current view keyed on intermodal_unit_id alone. | hourly | internal | open |
| DP282 | [River Information Services Message Stream](dp282_river_information_services_message_stream.fluid.yaml) | One row per River Information Services message the group's systems receive (electronic report or its receipt, notice to skippers, or inland AIS tracking message), as received. | streaming | confidential | controlled |
| DP283 | [Temporary Capacity Restriction Register](dp283_temporary_capacity_restriction_register.fluid.yaml) | One row per capacity restriction notified by an infrastructure manager per line section per period | daily | internal | open |
| DP284 | [Train Run Event Stream](dp284_train_run_event_stream.fluid.yaml) | One row per train run event (departure, passage, arrival) | streaming | internal | open |

## Air Cargo (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP303 | [Cold Chain Sensor Reading Stream](dp303_cold_chain_sensor_reading_stream.fluid.yaml) | One row per temperature reading per logger per reading time, as the logger or reefer unit sent it | streaming | internal | open |
| DP304 | [Known Consignor Status Register](dp304_known_consignor_status_register.fluid.yaml) | One row per validated regulated agent or known consignor, per validation, at the site it covers | daily | restricted | restricted |
| DP305 | [Air Booking Request Stream](dp305_air_booking_request_stream.fluid.yaml) | One row per booking message exchanged with an airline for cargo space (the group's request, the airline's response, or the group's cancellation), with the message's own time; a response and a cancellation point at the request they answer | streaming | confidential | controlled |
| DP306 | [ULD Movement Stream](dp306_uld_movement_stream.fluid.yaml) | One row per ULD event (build-up, break-down, transfer), as the station's handling system recorded it | streaming | internal | open |
| DP454 | [Air Flight Manifest Stream](dp454_air_flight_manifest_stream.fluid.yaml) | One row per master air waybill part per dated flight leg, as the airline manifested it (pieces, weight, volume, ULD identifier, split indicator) | streaming | internal | open |

## Warehousing and Contract Logistics (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP319 | [Warehouse Site Register](dp319_warehouse_site_register.fluid.yaml) | One row per contract-logistics warehouse site (distribution centre, fulfilment centre, cross-dock or returns centre) in its current state, CDC merged on warehouse_site_id; history sits in a separate port. Parcel hubs and depots are nodes in DP339, not sites here. | daily | internal | open |
| DP320 | [Client Item Master](dp320_client_item_master.fluid.yaml) | One row per client item (SKU) of one client in its current state, CDC merged on client_item_id; the same GTIN held for two clients is two items. | hourly | confidential | controlled |
| DP321 | [Warehouse Zone and Location Register](dp321_warehouse_zone_and_location_register.fluid.yaml) | One row per storage or handling location (pick face, reserve slot, dock door, staging lane, quarantine or bonded location) of one warehouse site in its current state, CDC merged on warehouse_location_id. | hourly | internal | open |
| DP322 | [Warehouse Task and Movement Stream](dp322_warehouse_task_movement_stream.fluid.yaml) | One row per completed warehouse task or stock movement (receipt, putaway, replenishment, move, pick, adjustment, load) at one site | streaming | internal | open |
| DP323 | [Dock Appointment and Yard Register](dp323_dock_appointment_and_yard_register.fluid.yaml) | One row per truck appointment (one inbound delivery or outbound collection slot) at one warehouse site's docks, in its current state, CDC merged on dock_appointment_id; a rebooked slot is a new appointment | streaming | internal | open |
| DP324 | [Packing and Cartonisation Record](dp324_packing_and_cartonisation_record.fluid.yaml) | One row per shipping carton, mailer or reusable tote packed at one site, as the packing station closes it | streaming | internal | open |
| DP455 | [Handling Equipment Event Stream](dp455_handling_equipment_event_stream.fluid.yaml) | One row per stop, fault or restart event of one sorter, conveyor, AS/RS or forklift at a group warehouse site or parcel hub, as its control system emits it | streaming | internal | open |

## Parcel, Express and Last Mile (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP339 | [Parcel Network Node Register](dp339_parcel_network_node_register.fluid.yaml) | One row per parcel hub, depot, cross-dock or satellite in its current state, CDC merged on network_node_id (history in a separate port); a building that is also a warehouse shares its location_id and site_gln with the Warehouse Site Register. | daily | internal | open |
| DP340 | [Parcel Event Stream](dp340_parcel_event_stream.fluid.yaml) | One row per scan event per parcel | streaming | internal | open |
| DP341 | [Pickup and Drop-off Point Register](dp341_pickup_and_drop_off_point_register.fluid.yaml) | One row per pickup, drop-off or locker point, current view | daily | internal | open |
| DP342 | [Locker Transaction Stream](dp342_locker_transaction_stream.fluid.yaml) | One row per locker transaction: a deposit, collection, expiry, courier removal or consumer drop-off of one parcel in one compartment of one locker bank | streaming | internal | open |
| DP343 | [Parcel Shipper Account Register](dp343_parcel_shipper_account_register.fluid.yaml) | One row per shipper account, current version | daily | restricted | restricted |
| DP344 | [Parcel Sort Plan Register](dp344_parcel_sort_plan_register.fluid.yaml) | One row per sort-plan rule (one postcode range, for one service or all, at one sorting node, to one destination node, route group and chute) per published sort-plan version of that node | daily | internal | open |

## Emissions and Decarbonisation (9)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP363 | [Emission Factor Register](dp363_emission_factor_register.fluid.yaml) | One row per factor version per transport mode (none for hub and site energy factors), vehicle, fuel, grid or hub class, scope and emissions regime | monthly | internal | controlled |
| DP364 | [Emissions Regime Port Scope Register](dp364_emissions_regime_port_scope_register.fluid.yaml) | One row per port per regime per scope class per validity period | monthly | public | open |
| DP365 | [Carbon Price Series](dp365_carbon_price_series.fluid.yaml) | One row per price observation per instrument per trading date | daily | confidential | controlled |
| DP366 | [Rail and Barge Energy Record](dp366_rail_and_barge_energy_record.fluid.yaml) | One row per rail or barge movement as its carrier reports the energy: one train run (train path and departure date) or one barge voyage, with traction electricity and fuel held apart | daily | internal | open |
| DP367 | [SAF Uplift Certificate Register](dp367_saf_uplift_certificate_register.fluid.yaml) | One row per SAF certificate the group buys or is allocated, each covering one batch of sustainable aviation fuel supplied at one airport, in its current registry status | daily | confidential | controlled |
| DP368 | [Ship Emission Source Register](dp368_ship_emission_source_register.fluid.yaml) | One row per emission source (fuel consumer) per ship per version | monthly | internal | open |
| DP369 | [Site Energy Meter Reading](dp369_site_energy_meter_reading.fluid.yaml) | One row per site per meter per reading interval | daily | internal | open |
| DP370 | [Vehicle Fuel Use Record](dp370_vehicle_fuel_use_record.fluid.yaml) | One row per fuel or energy record of one vehicle on one trip | daily | internal | open |
| DP462 | [Subcontractor Emissions Intensity Submission](dp462_subcontractor_emissions_intensity_submission.fluid.yaml) | One row per submission of one subcontracted carrier for one operation category, period and method version (intensity, activity, data quality, assurance); a resubmission supersedes the earlier row | daily | confidential | controlled |

## Reference Data and Anchors (25)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP398 | [Party Register](dp398_party_register.fluid.yaml) | One row per party (legal entity, branch or government body, sole traders included), current view; history in Party Change History | streaming | restricted | restricted |
| DP399 | [Location Register](dp399_location_register.fluid.yaml) | One row per location (port, terminal, berth, anchorage, lock, depot, warehouse, rail terminal, airport, border crossing, parcel hub, pickup point or customer site), current view | streaming | internal | open |
| DP400 | [Equipment Type Code List](dp400_equipment_type_code_list.fluid.yaml) | One row per equipment type code per code-list edition: an ISO 6346 size-type code or a group code for a non-ISO intermodal unit, dated so that one row per code is in force on any day | daily | internal | open |
| DP401 | [Ro-Ro Unit Type Code List](dp401_ro_ro_unit_type_code_list.fluid.yaml) | One row per ro-ro unit type per version: a freight unit type with its Directive 2009/42/EC cargo code and the MRV cargo-mass basis and defaults of the monitoring plan in force; a new version starts when any of them changes | daily | internal | open |
| DP402 | [Transport Event Code List](dp402_transport_event_code_list.fluid.yaml) | One row per canonical event code per version: the group's meaning of one event, its class, mode, allowed classifiers and the standard term it is anchored on; a new version starts when the definition or anchor changes | daily | internal | open |
| DP403 | [Dangerous Goods Substance Reference](dp403_dangerous_goods_substance_reference.fluid.yaml) | One row per UN number and entry variant per modal regime (IMDG, ADR, RID, ADN or the ICAO Technical Instructions) per edition, with the dates that edition may be used | daily | internal | open |
| DP404 | [Tariff Nomenclature and Measure Reference](dp404_tariff_nomenclature_and_measure_reference.fluid.yaml) | One row per TARIC measure as published: one goods code, measure type, geographical area, additional code and quota order number over one validity period. | daily | public | open |
| DP405 | [Regulatory Obligation Register](dp405_regulatory_obligation_register.fluid.yaml) | One row per obligation per obligated group entity per period (one duty under one article of one instrument), current state: a regime with several deadlines in one period has one row per deadline (FuelEU), and a continuous duty one row per month. | daily | internal | open |
| DP406 | [UN/LOCODE Code List](dp406_un_locode_code_list.fluid.yaml) | One row per published UN/LOCODE per edition loaded by the group (natural key unlocode plus edition_id) | monthly | public | open |
| DP407 | [Currency and Exchange Rate Reference](dp407_currency_and_exchange_rate_reference.fluid.yaml) | One row per currency pair per rate type per publishing source per rate date (the first day the rate applies). | daily | internal | open |
| DP408 | [Postal Address Register](dp408_postal_address_register.fluid.yaml) | One row per normalised business postal address (an address is a value: no validity period), current view | streaming | internal | open |
| DP409 | [Bunker Price Index Series](dp409_bunker_price_index_series.fluid.yaml) | One row per index value: one published value of one fuel type's bunker price series (at one port, or a regional or global average) per assessment (publication) date; a publisher's correction is a new index value with a higher revision | daily | confidential | controlled |
| DP410 | [Charge Code Mapping Register](dp410_charge_code_mapping_register.fluid.yaml) | One row per source charge code per issuing party (carrier, airline, agent or terminal), mapped to one group charge code, per validity period; a new code first lands as an UNMAPPED row | hourly | internal | open |
| DP411 | [Code List Edition and Licence Register](dp411_code_list_edition_and_licence_register.fluid.yaml) | One row per code list (or licensed data source) per edition loaded by the group | daily | internal | open |
| DP412 | [Country and Customs Office Reference](dp412_country_and_customs_office_reference.fluid.yaml) | One row per country (or territory with its own ISO 3166-1 code) or per EU customs office, per validity period, as published | daily | public | open |
| DP413 | [Event Standard Mapping](dp413_event_standard_mapping.fluid.yaml) | One row per source term (with its qualifier, vocabulary version and, for partner codes, issuer) per mapping version; a new version starts when the target code, match quality, qualifier or rule changes | daily | internal | open |
| DP414 | [Incoterm Code List](dp414_incoterm_code_list.fluid.yaml) | One row per incoterm code per rule version | monthly | public | open |
| DP415 | [Location Geofence Register](dp415_location_geofence_register.fluid.yaml) | One row per geofence per location per version: one boundary of one Location Register place (or of one emission control area, which has no location row) with the version in force for a validity period | daily | confidential | controlled |
| DP416 | [Operating Calendar Register](dp416_operating_calendar_register.fluid.yaml) | One row per calendar (a country, region, port, terminal or site) per calendar date; natural key (calendar_id, calendar_date) | daily | internal | open |
| DP417 | [Trade Unit and Package Code List](dp417_trade_unit_and_package_code_list.fluid.yaml) | One row per code per code list per edition: a unit-of-measure or package-type code as loaded in one edition (natural key code_list_code, code_value, edition_id), dated so one row per code is in force on any day | daily | internal | open |
| DP418 | [Transport Mode Code List](dp418_transport_mode_code_list.fluid.yaml) | One row per UN/ECE Recommendation 19 transport mode code (nine codes), with the dates it may be used | monthly | internal | open |
| DP419 | [Vessel Type Code List](dp419_vessel_type_code_list.fluid.yaml) | One row per group vessel type code per list edition (natural key vessel_type_code, edition_id), dated so one row per type is in force on any day | daily | internal | open |
| DP421 | [Identifier Crosswalk](dp421_identifier_crosswalk.fluid.yaml) | One row per external identifier value per target entity (vessel, party, location or terminal) per validity period, current view keyed on crosswalk_id; at most one confirmed target per identifier type and value on any day | streaming | restricted | restricted |
| DP467 | [Commodity Classification Register](dp467_commodity_classification_register.fluid.yaml) | One row per group commodity per version: its HS six-digit and CN codes, usual cargo form and temperature regime, and control flags (dual-use, EU sanctions goods, CBAM, EUDR); a new version starts when any of them changes | daily | internal | open |
| DP468 | [Regulatory Parameter Register](dp468_regulatory_parameter_register.fluid.yaml) | One row per regime per parameter per applicability key (ship type, fuel) per validity period, the period being the activity (such as an emissions year) the value governs, with its legal status | daily | internal | open |

# ADP: Aggregate data products

The `silver/` folder holds the pack's aggregate data products (ADPs). Conformed domain truth (taxonomy tier: **Domain**): operational event feeds from Redpanda joined to the SDP spines and masters, mastered per business entity, or derived with dbt. Governed Delta tables in Databricks Unity Catalog (`cc_silver`).

24 data products. Back to the [pack](../README.md).

## Contacts and Routing (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP037 | [Repeat Contact Links](dp037_repeat_contact_links.fluid.yaml) | One row per inbound interaction that follows an earlier interaction of the same customer or caller within the repeat window of the earlier contact's reason, any reason, across channels and bot-to-human handovers, linked to the most recent earlier contact, with same_reason_family_flag and same_case_flag. | hourly | restricted | restricted |

## Self-Service and Conversational AI (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP045 | [Self-Service Outcome Ledger](dp045_self_service_outcome_ledger.fluid.yaml) | One row per self-service session (an IVR leg, a voice or chat bot or AI-agent conversation, or a help-centre visit) with its true outcome once the repeat window of its contact reason closes | daily | restricted | restricted |

## Cases and Back Office (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP052 | [Case Resolution Outcomes](dp052_case_resolution_outcomes.fluid.yaml) | One row per case, holding its resolution measures (contacts, transfers, handlers, time to resolve, reopen and first-contact resolution), refreshed until the repeat window closes. | daily | confidential | controlled |
| DP053 | [Case Service-Level Clocks](dp053_case_service_level_clocks.fluid.yaml) | One row per case and service-level rule (one clock) at its current state: started, paused, extended, met or breached as derived from the case versions, recalculated hourly; snapshot_date is the date of the last recalculation | hourly | confidential | controlled |
| DP054 | [Switch and Move Service Exceptions](dp054_switch_and_move_service_exceptions.fluid.yaml) | One row per exception raised in service on a switch, port or home move (erroneous transfer, rejected or delayed switch, service lost while switching, payment mandates not moved, transfer read dispute, late final bill, unrefunded credit, unregistered move-out or cooling-off cancellation), at its latest state. | daily | restricted | restricted |
| DP055 | [Installation and Activation Journeys](dp055_installation_and_activation_journeys.fluid.yaml) | One row per installation or activation journey (fixed-line install, smart-meter install, device or account activation), from request to working service, with its bookings, visits, no-access outcomes and the date service worked. | daily | restricted | restricted |
| DP056 | [Number Porting Request Register](dp056_number_porting_request_register.fluid.yaml) | One row per number porting request (one number, port-in or port-out), from request to completion, failure or cancellation, at its current state; the merge on porting_request_id keeps the latest state and the history is in the switching anchor DP028. | hourly | restricted | restricted |
| DP058 | [Telco Fault Resolution Ledger](dp058_telco_fault_resolution_ledger.fluid.yaml) | One row per telco fault case (case_id) from first valid report to closure and 30 days after, rebuilt as the case changes. | daily | internal | controlled |
| DP059 | [Unauthorised Payment Notification and Refund Clock](dp059_unauthorised_payment_notification_and_refund_clock.fluid.yaml) | One row per customer notification of an unauthorised or incorrectly executed payment transaction, from the contact that reported it to the refund or the documented refusal | streaming | restricted | restricted |

## Complaints and Redress (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP066 | [Complaint Deadline Clocks](dp066_complaint_deadline_clocks.fluid.yaml) | One row per complaint, regulatory deadline type and governing rule, with the due time computed from the rule in force at clock start, any pause allowed, and whether and when it was met. | hourly | confidential | controlled |
| DP067 | [Statutory Compensation Entitlements](dp067_statutory_compensation_entitlements.fluid.yaml) | One row per compensation entitlement triggered by a service failure under a compensation rule (late repair, missed appointment, porting delay, late installation, service loss on switching, supply interruption, late complaint reply), from trigger to payment. | daily | restricted | restricted |

## Verification and Customer Protection (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP084 | [Payment Scam Victim Report](dp084_payment_scam_victim_report.fluid.yaml) | One row per scam reported by a customer in a contact, covering every payment of that scam, with the impersonation and warning evidence a reimbursement decision needs | streaming | restricted | restricted |
| DP085 | [SIM Swap and Port-Out Risk Check](dp085_sim_swap_and_port_out_risk_check.fluid.yaml) | One row per request to replace a SIM, download or move an eSIM to a new device or port a number out, with the verification used, the risk signals, the decision and any fraud confirmed later; the merge on sim_risk_check_id keeps the latest state. | hourly | restricted | restricted |

## Workforce Management (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP098 | [Agent Daily Performance and Adherence](dp098_agent_daily_performance_and_adherence.fluid.yaml) | One row per agent and working day: schedule adherence and shrinkage beside handled contact legs, handle time, occupancy and human-reviewed quality (assist use is reported at team level only) | streaming | restricted | restricted |
| DP099 | [Queue Interval Plan and Actuals](dp099_queue_interval_plan_and_actuals.fluid.yaml) | One row per queue and 15-minute interval: forecast, requirement, scheduled and actual staffing beside the service delivered | hourly | internal | open |

## Quality and Conversation Analytics (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP107 | [Conversation Analytics Results](dp107_conversation_analytics_results.fluid.yaml) | One row per analysed contact segment and analytics model version: inferred reason, silence, customer sentiment and required-statement checks | daily | restricted | restricted |
| DP108 | [MiFID Recorded Communications Register](dp108_mifid_recorded_communications_register.fluid.yaml) | One row per telephone conversation or electronic communication of the service channels (call, video, chat, messaging or e-mail contact) that relates, or may lead, to a client order, with its in-scope decision, notice and retention; face-to-face minutes stay in the branch advice system | hourly | restricted | restricted |
| DP109 | [Recording Retention and Erasure Ledger](dp109_recording_retention_and_erasure_ledger.fluid.yaml) | One row per retention action on a recording or transcript: scheduled or executed deletion, legal hold placed or released, redaction, or erasure on request. | daily | restricted | restricted |
| DP110 | [Recording and Transcript Access Fulfilment](dp110_recording_and_transcript_access_fulfilment.fluid.yaml) | One row per recording or transcript searched for and released (or withheld) in answer to a data subject, complaint, ADR or regulator request. | daily | restricted | restricted |

## Knowledge and Agent Assist (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP115 | [Bank Service Signal Snapshot](dp115_bank_service_signal_snapshot.fluid.yaml) | One row per bank customer and snapshot time, holding the banking signals that explain why they may be contacting and how to route and protect them | hourly | restricted | restricted |
| DP116 | [Energy Bill Contact Signals](dp116_energy_bill_contact_signals.fluid.yaml) | One row per bill or billing-information statement issued to a household energy or water account, with the read, estimate and change signals that predict a contact and the contacts that followed within 30 days. | daily | restricted | restricted |
| DP117 | [Telco Service Health Snapshot](dp117_telco_service_health_snapshot.fluid.yaml) | One row per telco product holding (line, access or TV service) per snapshot refresh: the current outage impact, open trouble ticket, last diagnostic and next appointment; the current view is the latest row per line. | streaming | internal | controlled |

## Service Performance and Feedback (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP121 | [Contact Driver Attribution](dp121_contact_driver_attribution.fluid.yaml) | One row per interaction attributed to the business event that caused it (a bill, payment, order, switch, outage, appointment, fault or earlier contact), with its demand type. | daily | internal | open |

## Service Governance and AI Oversight (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP137 | [DORA Service ICT Arrangement Mapping](dp137_dora_service_ict_arrangement_mapping.fluid.yaml) | One row per contact-centre platform or outsourced-service ICT contractual arrangement with its direct provider and register reference date, mapped to the DORA register of information (financial-services DP575) | daily | confidential | controlled |

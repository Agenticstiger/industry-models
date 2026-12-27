# ADP: Aggregate data products

The `silver/` folder holds the pack's aggregate data products (ADPs). Conformed domain truth (taxonomy tier: **Domain**): operational event feeds from Redpanda joined to the SDP spines and masters, mastered per business entity, or derived with dbt. Governed Delta tables in Databricks Unity Catalog (`cr_silver`).

34 data products. Back to the [pack](../README.md).

## Assets, Services and Dependencies (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP017 | [Asset Security Coverage Snapshot](dp017_asset_security_coverage_snapshot.fluid.yaml) | One row per ICT asset and snapshot date: which security tools cover it (vulnerability scan, endpoint agent, configuration assessment, log source, privileged access brokering, crypto discovery) and when each last saw it. | daily | restricted | restricted |
| DP018 | [Business Service Dependency Map](dp018_business_service_dependency_map.fluid.yaml) | One row per business service, resolved dependency and snapshot date (weekly): every application, ICT asset, cloud resource, data asset, ICT arrangement, site and industry asset the service needs, directly or through other items, with the strength, redundancy and evidence of the path that links them. | daily | confidential | controlled |
| DP019 | [Operational Asset Security Profile](dp019_operational_asset_security_profile.fluid.yaml) | One row per industry operational asset in operation and snapshot date (daily): its reconciled identity, ICT mapping, vendor and attested product, zone, deployed release against the vendor's supported and secure release (support end and the open advisories it still misses), management exposure and industry criticality class. | daily | restricted | restricted |
| DP020 | [DORA Critical or Important Function Assessment](dp020_dora_critical_or_important_function_assessment.fluid.yaml) | One row per business service, financial entity, licensed activity and assessment date: one register-of-information function (its B_06.01.0010 identifier) as the entity assessed it on that date; a reassessment adds a row. | daily | confidential | controlled |
| DP021 | [NCCS Cybersecurity Perimeter Asset Assignment](dp021_nccs_cybersecurity_perimeter_asset_assignment.fluid.yaml) | One row per asset, Union-wide high- or critical-impact process and entity-level assessment cycle of an entity designated under the network code on cybersecurity: the perimeter the asset belongs to, for its validity period. | daily | restricted | restricted |
| DP023 | [Reconciled ICT Asset Snapshot](dp023_reconciled_ict_asset_snapshot.fluid.yaml) | One row per ICT asset in service or still sighted, and per unregistered candidate (a discovery sighting no inventory record matches), per snapshot date (daily): the inventory record joined to every discovery source, the services it supports, the criticality it inherits and its coverage gaps. | daily | restricted | restricted |

## Vulnerability and Exposure Management (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP045 | [Deployed Product Fleet Exposure Daily](dp045_deployed_product_fleet_exposure_daily.fluid.yaml) | One row per digital product release, member state and day: deployed and online units, units on a vulnerable release, units updated and rollout progress | daily | confidential | controlled |
| DP047 | [Product Vulnerability Applicability Statement](dp047_product_vulnerability_applicability_statement.fluid.yaml) | One row per supplier product version, vulnerability and statement version: the supplier's CSAF VEX status (affected, not affected, fixed, under investigation) and its justification | daily | confidential | controlled |
| DP049 | [Operational Asset Remediation Window Plan](dp049_operational_asset_remediation_window_plan.fluid.yaml) | One row per open vulnerability finding on an operational asset and remediation plan version: the window, permit or works slot it is planned into, and the interim measures | hourly | restricted | restricted |
| DP050 | [Software Component Exposure Match](dp050_software_component_exposure_match.fluid.yaml) | One row per matched software item (an SBOM component, or an installed software product version), vulnerability and assessment date: a known vulnerability matched to the organisation's software and resolved to the applications, ICT and operational assets and business services that run it; each hourly run restates the current day. | hourly | restricted | restricted |
| DP051 | [Unpatchable Asset Compensating Control Register](dp051_unpatchable_asset_compensating_control_register.fluid.yaml) | One row per ICT or industry operational asset that cannot be patched or upgraded within policy and risk-acceptance version, from the version's valid-from date; the live version's finding counts and verification are restated at each merge, a superseded version keeps its last values. | daily | restricted | restricted |

## Data Security and Cryptography (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP061 | [Encryption Coverage Snapshot](dp061_encryption_coverage_snapshot.fluid.yaml) | One row per data asset and snapshot date: whether it is encrypted at rest and in transit, with which key custody and algorithm, against what its classification requires | daily | confidential | controlled |
| DP062 | [Post-Quantum Migration Register](dp062_post_quantum_migration_register.fluid.yaml) | One row per application or system and cryptographic function it relies on (key establishment, signature, data at rest, code signing), current version: its quantum risk tier, data confidentiality lifetime, target algorithm and migration milestone | daily | confidential | controlled |

## Security Monitoring and Detection (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP074 | [Operational Technology Network Anomaly](dp074_operational_technology_network_anomaly.fluid.yaml) | One row per anomalous event that operational-technology network monitoring raises on an industry operational asset or OT zone (an unexpected command, a new talker or device, a firmware, logic or mode change, a protocol violation), conformed to the asset, zone and rule masters and matched to the authorised work window it falls in, if any. | streaming | restricted | restricted |
| DP075 | [Patient Record Access Legitimacy Features](dp075_patient_record_access_legitimacy_features.fluid.yaml) | One row per worker access event, or logged group of repeated views, on a patient record in the Protected Record Access Event Anchor, with its care-relationship and context features; a recomputation within the look-back window replaces the row. | hourly | restricted | restricted |
| DP076 | [Protected Record Access Review Case](dp076_protected_record_access_review_case.fluid.yaml) | One row per review case opened on one flagged access event, or one logged burst of events, on protected records (patient records, account data under banking secrecy, traffic and location data, smart-meter data), held at its latest state from flag to outcome. | hourly | restricted | restricted |
| DP077 | [Signalling Threat Episode](dp077_signalling_threat_episode.fluid.yaml) | One row per correlated signalling threat episode (blocked or flagged messages with one origin and purpose), from first to last message, with its triage outcome. | hourly | confidential | controlled |

## Incident Response and Reporting (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP091 | [Incident Affected Scope](dp091_incident_affected_scope.fluid.yaml) | One row per incident and affected object (ICT asset, business service, data asset, ICT third-party provider, industry asset or service, service disruption, infrastructure connection, safety incident, account-takeover case, own digital product, ATT&CK technique or exploited vulnerability), with the impact on it. | hourly | confidential | controlled |
| DP092 | [Incident Cost and Loss](dp092_incident_cost_and_loss.fluid.yaml) | One row per incident, cost category and accounting period: estimated or booked costs and losses, recoveries and insurance. | daily | confidential | controlled |
| DP093 | [Incident Regime Classification](dp093_incident_regime_classification.fluid.yaml) | One row per incident, regime and classification run: whether the incident is significant, major or notifiable under that regime, on which criteria, and from when the clock runs. | hourly | confidential | controlled |
| DP094 | [Incident Timeline](dp094_incident_timeline.fluid.yaml) | One row per entry on the timeline of an incident, or of a crisis exercise run as a simulated incident: a milestone, status change, linked alert, observation, decision, response action, escalation, crisis decision, communication or post-incident review, in event-time order. | streaming | confidential | controlled |
| DP095 | [Medical Device and EHR Vigilance Report](dp095_medical_device_and_ehr_vigilance_report.fluid.yaml) | One row per vigilance report the health system sends to, or receives from, a device or EHR manufacturer or a competent authority about a suspected serious incident or security event involving a medical device or EHR system, at its latest state; each follow-up is its own row. | hourly | confidential | controlled |
| DP097 | [Notification Clock Ledger](dp097_notification_clock_ledger.fluid.yaml) | One row per reportable subject (incident, personal data breach or product vulnerability), regime, receiving authority and report stage, created when that stage's clock starts and held at its latest status. | streaming | confidential | controlled |
| DP098 | [Personal Data Breach Risk Assessment](dp098_personal_data_breach_risk_assessment.fluid.yaml) | One row per personal data breach and assessment run: the risk factors weighed, the risk outcome and the notification decision of that run; a re-assessment after new facts is a new run of the same breach. | streaming | restricted | restricted |
| DP099 | [Telecom Incident Service Impact Assessment](dp099_telecom_incident_service_impact_assessment.fluid.yaml) | One row per security incident or service disruption, affected public communications service line and member state: peak users affected, duration, user-hours lost, cause and the national threshold test, merged in place as the figures are restated. | hourly | confidential | controlled |

## Continuity, Recovery and Resilience Testing (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP111 | [Backup Protection Coverage](dp111_backup_protection_coverage.fluid.yaml) | One row per object in backup scope (an ICT asset, or a data asset where the object is a data store) and day: whether its backups meet policy, the recovery point objective and ransomware-resilience requirements at the end of the day. | daily | confidential | controlled |
| DP112 | [Business Service Availability Daily](dp112_business_service_availability_daily.fluid.yaml) | One row per live business service and calendar day (UTC): scheduled service minutes, unplanned unavailable and degraded minutes by cause, the longest continuous outage and the users affected, merged from internal downtime episodes and industry service disruptions; days without downtime included. | hourly | confidential | controlled |
| DP113 | [Clinical Downtime Procedure Readiness](dp113_clinical_downtime_procedure_readiness.fluid.yaml) | One row per clinical system (application), care unit (its clinical service) and readiness assessment date, as the unit's downtime readiness assessment records it. | daily | confidential | controlled |
| DP115 | [TLPT Engagement](dp115_tlpt_engagement.fluid.yaml) | One row per threat-led penetration test, single, joint or pooled, from the start of preparation to the TLPT authority's attestation, held at its latest phase; the lead financial entity's test record anchors it. | daily | restricted | restricted |

## ICT Third-Party and Supply-Chain Risk (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP128 | [DER Remote Access Exposure Register](dp128_der_remote_access_exposure_register.fluid.yaml) | One row per DER or charge point fleet group (devices sharing manufacturer, model line and control channel), or single plant above a rule's capacity threshold, and remote-access path: who can monitor, control or update it, and from where. | daily | confidential | controlled |
| DP130 | [Restricted Supplier Exposure Ledger](dp130_restricted_supplier_exposure_ledger.fluid.yaml) | One row per network element or operational asset, applicable supplier restriction and month-end: exposure, removal deadline, planned replacement, status and cost. | daily | confidential | controlled |

## Cyber Governance, Controls and Risk (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP156 | [Cyber Risk Scenario Quantification](dp156_cyber_risk_scenario_quantification.fluid.yaml) | One row per quantified analysis run of one ICT risk scenario (FAIR-style), at its analysis date. | monthly | confidential | controlled |
| DP157 | [EHR System Conformity and Logging Register](dp157_ehr_system_conformity_and_logging_register.fluid.yaml) | One row per EHR system (application) and version in use, per conformity assessment date. | daily | confidential | controlled |
| DP158 | [Payment Security Programme Attestation](dp158_payment_security_programme_attestation.fluid.yaml) | One row per legal entity, payment security programme (PCI DSS, PCI PIN, Swift CSP) and attestation cycle: scope, assessor type, compliance status and open requirements | daily | confidential | controlled |

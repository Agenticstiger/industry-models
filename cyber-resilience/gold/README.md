# CDP: Consumer-aligned data products

The `gold/` folder holds the pack's consumer-aligned data products (CDPs). Decision products (taxonomy tier: **Consumer/Agent**): derived on Databricks with dbt or Spark Structured Streaming from the SDPs and ADPs, shaped for AI agents, copilots and executive reporting (`cr_gold`).

26 data products. Back to the [pack](../README.md).

## Assets, Services and Dependencies (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP024 | [Asset Inventory Quality Scorecard](dp024_asset_inventory_quality_scorecard.fluid.yaml) | One row per legal entity, industry_code, asset class and ISO week, plus one entity-level row (asset_class_code null) per legal entity, industry_code and week for the figures no asset class owns: completeness, accuracy and timeliness of the inventory and the service map. | daily | confidential | controlled |
| DP025 | [Asset and Service Context for Agents](dp025_asset_and_service_context_for_agents.fluid.yaml) | One row per in-service ICT asset (lifecycle IN_USE, MAINTENANCE or END_OF_SUPPORT), current state, rewritten in near real time: the governed context an analyst copilot or AI agent reads about the asset and the services it carries, as ratings and counts only. | streaming | restricted | restricted |
| DP026 | [Operational Site Security Posture](dp026_operational_site_security_posture.fluid.yaml) | One row per operational site (a Site Anchor site holding anchored operational assets) and calendar month: zone compliance, remote access paths, open operational-asset vulnerabilities, monitoring coverage, OT command and setpoint anomalies and tested manual operation of the site's assets. | daily | confidential | controlled |

## Identity and Access (1)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP037 | [Identity Hygiene Snapshot](dp037_identity_hygiene_snapshot.fluid.yaml) | One row per digital identity not deleted on the snapshot date and per snapshot date, with the hygiene flags and counts identity teams act on; evidence views roll its flags up per legal entity, industry and identity population. | daily | restricted | restricted |

## Vulnerability and Exposure Management (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP052 | [CRA Manufacturer Compliance View](dp052_cra_manufacturer_compliance_view.fluid.yaml) | One row per product with digital elements (product line and version, DP043) and calendar month: month-end open and exploited cases, SBOM and support state, and the month's CRA report stages, fixes and advisories; the current month is restated daily and frozen when the month closes. | daily | restricted | restricted |
| DP053 | [Exposure Priority Queue](dp053_exposure_priority_queue.fluid.yaml) | One row per open vulnerability finding (DP038 OPEN, IN_REMEDIATION or REOPENED) and daily priority run date: the ranked remediation queue with its SSVC decision, frozen deadline and SLA state; 13 months of runs are kept so the priority model can be back-tested against exploitation outcomes. | daily | restricted | restricted |
| DP054 | [Operational Asset Cyber Risk Priority](dp054_operational_asset_cyber_risk_priority.fluid.yaml) | One row per industry operational asset in operation and month-end assessment date: its applicable open and known-exploited vulnerabilities, patchability, compensating controls, zone conformance, always-on remote access, industry criticality and the resulting priority tier and action. | monthly | restricted | restricted |
| DP055 | [Service Exposure and Remediation Posture Daily](dp055_service_exposure_and_remediation_posture_daily.fluid.yaml) | One row per business service and day, under the legal entity that provides it: open known-exploited and overdue findings, deadline compliance of the findings closed that day, scan and configuration-baseline coverage and an exposure score across the ICT assets the service depends on (operational assets included where the ICT inventory maps them). | daily | confidential | controlled |

## Security Monitoring and Detection (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP078 | [Alert Triage Performance](dp078_alert_triage_performance.fluid.yaml) | One row per detection rule version (or, for alerts raised without a rule, detection method), SOC queue, industry and ISO week of alert creation: alert volumes, triage outcomes, escalations, triage times and the tuning flag. Never per analyst. | daily | confidential | controlled |
| DP079 | [Threat-Informed Detection Coverage](dp079_threat_informed_detection_coverage.fluid.yaml) | One row per ATT&CK technique or sub-technique of the current release, industry_code and snapshot (assessment) date: the technique's threat priority for that industry from intelligence, incidents and alerts, and the organisation's detection coverage of it, validated or not. | daily | restricted | restricted |

## Incident Response and Reporting (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP100 | [Cross-Regime Notification Performance](dp100_cross_regime_notification_performance.fluid.yaml) | One row per reporting legal entity, regime and calendar month: the report stages that fell due in the month and how they were met, with clocks still open at month end. | daily | confidential | controlled |
| DP101 | [DORA Aggregated ICT Incident Costs and Losses](dp101_dora_aggregated_ict_incident_costs_and_losses.fluid.yaml) | One row per financial entity, reference year and major ICT-related incident in its annual estimate: an incident whose final report falls in the year, or an adjustment to one included in an earlier year's estimate. | daily | confidential | controlled |
| DP102 | [DORA Major Incident Report](dp102_dora_major_incident_report.fluid.yaml) | One row per major ICT-related incident report submitted by or for one financial entity: initial notification, intermediate report or its update, final report, or reclassification as non-major; each update or correction is its own row. | hourly | confidential | controlled |
| DP103 | [Health Incident Patient Safety Impact Assessment](dp103_health_incident_patient_safety_impact_assessment.fluid.yaml) | One row per security incident and affected care site, per assessment version (assessed_at); current_version_flag marks the latest version. | hourly | confidential | controlled |
| DP104 | [Incident Response Performance](dp104_incident_response_performance.fluid.yaml) | One row per confirmed security incident (FALSE_POSITIVE cases left out), at its latest state: detection, containment and recovery times against the target for its severity, recovery against the affected services' objectives, reporting timeliness and post-incident review status. | hourly | confidential | controlled |

## Continuity, Recovery and Resilience Testing (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP116 | [Payment Service Continuity Posture](dp116_payment_service_continuity_posture.fluid.yaml) | One row per payment business service and business day, disrupted or not: the day's unavailability, its longest disruption against the impact tolerance, transactions, contingency use and DORA major-incident status. | daily | confidential | controlled |
| DP117 | [Service Resilience Posture](dp117_service_resilience_posture.fluid.yaml) | One row per critical business service (a DORA critical or important function, a NIS2 or CER essential service, or an important business service with an approved impact tolerance) and reporting month: tolerance, tested and actual recovery, downtime, backup recoverability, exposure, third-party exit readiness, overdue findings and the tolerance verdict. | daily | confidential | controlled |

## ICT Third-Party and Supply-Chain Risk (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP132 | [DORA Register of Information Return](dp132_dora_register_of_information_return.fluid.yaml) | One row per register-of-information template row (templates B_01.01 to B_07.01) of one reporting entity and reference date, with the filed values and the checks the row fails. | daily | confidential | controlled |
| DP133 | [DORA Register of Information Submission](dp133_dora_register_of_information_submission.fluid.yaml) | One row per register submission version of one reporting entity and reference date: each transmission to the competent authority, held at its latest feedback state. | daily | confidential | controlled |
| DP134 | [High-Risk Vendor Phase-Out Evidence](dp134_high_risk_vendor_phase_out_evidence.fluid.yaml) | One row per operating legal entity, member state, supplier restriction, 5G key-asset category and month-end: elements in scope, elements still from the restricted supplier and their share, elements past the deadline or exempted, remaining capex, deadline status and the approving management-body decision. | monthly | confidential | controlled |
| DP135 | [ICT Concentration Exposure](dp135_ict_concentration_exposure.fluid.yaml) | One row per concentration dimension value (provider group, cloud provider region, country, ICT service type or subcontractor), scope entity, scope level and snapshot date. | daily | confidential | controlled |
| DP136 | [Third-Party Risk Posture](dp136_third_party_risk_posture.fluid.yaml) | One row per ICT third-party provider not exited (direct provider or subcontractor) and snapshot date. | daily | confidential | controlled |

## Cyber Governance, Controls and Risk (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP159 | [Board Cyber Risk Position](dp159_board_cyber_risk_position.fluid.yaml) | One row per legal entity, scope level and reporting month: an entity's own position (INDIVIDUAL), or a group's or sub-group's consolidated position held under its parent's legal_entity_id. | monthly | confidential | controlled |
| DP160 | [Management Body Accountability Evidence](dp160_management_body_accountability_evidence.fluid.yaml) | One row per legal entity, regime and calendar reporting year: closed years frozen at year end, the current year held year to date and rebuilt monthly. | monthly | confidential | controlled |
| DP161 | [NCCS Entity-Level Cyber Risk Assessment](dp161_nccs_entity_level_cyber_risk_assessment.fluid.yaml) | One row per designated entity, Union-wide high- or critical-impact process and three-year assessment cycle, as reported to the competent authority under Art 27 of the network code; a reported cycle keeps the figures sent, the open cycle refreshes daily. | daily | confidential | controlled |
| DP162 | [Requirement Compliance and Maturity Status](dp162_requirement_compliance_and_maturity_status.fluid.yaml) | One row per legal entity, requirement version in force and daily snapshot date, for every requirement that binds the entity through a designation or that it has adopted (framework, internal policy or contract-clause set). | daily | confidential | controlled |

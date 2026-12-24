# SDP: Source-aligned data products

The `bronze/` folder holds the pack's source-aligned data products (SDPs). Immutable events and mastered records as emitted by the operational systems, the master-data hub and the IoT estate (taxonomy tier: **Source**), accepted from Redpanda Kafka topics (`builds[].pattern: acquisition`, `source.kind: kafka`, continuous, at-least-once with a DLQ) and landed as governed Delta tables in Databricks Unity Catalog (`hr_bronze`).

82 data products. Back to the [pack](../README.md).

## Workforce Core and Organisation (14)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP001 | [Engagement Register](dp001_engagement_register.fluid.yaml) | One row per engagement version: one employment contract, agency assignment, contractor or statement-of-work engagement, traineeship, apprenticeship or board appointment of one worker with one legal entity of the group, as core HR commits it; current_version_flag marks the version in force. | streaming | restricted | restricted |
| DP002 | [Job Profile Catalogue](dp002_job_profile_catalogue.fluid.yaml) | One row per job profile version in the job architecture (family, level and title), mapped to one ISCO-08 unit group and one primary ESCO occupation, as core HR commits it; current_version_flag marks the version in force. | daily | internal | open |
| DP003 | [Organisation Unit Register](dp003_organisation_unit_register.fluid.yaml) | One row per organisation unit version (division, department, team, ward, branch, crew, establishment or board body) with its parent in one line hierarchy and its validity dates, as core HR commits it; current_version_flag marks the structure in force today. | daily | confidential | controlled |
| DP004 | [Position Register](dp004_position_register.fluid.yaml) | One row per position version: one seat in the organisation structure, budgeted or not, a board seat included, with its unit, job profile, employer, cost centre, site and the FTE it funds for its incumbents, as core HR commits it; current_version_flag marks the version in force today. | daily | confidential | controlled |
| DP005 | [Worker Master](dp005_worker_master.fluid.yaml) | One row per worker version as core HR commits it: one person who works or has worked for the group, kept for life across engagements and rehires; current_version_flag marks today's record. | streaming | restricted | restricted |
| DP006 | [Fit and Proper Assessment](dp006_fit_and_proper_assessment.fluid.yaml) | One row per suitability assessment of one regulated role appointment (initial ex ante or ex post, periodic, new-facts reassessment, renewal, role change or annual certification), holding its latest internal conclusion and supervisory outcome. | daily | restricted | restricted |
| DP007 | [Fit and Proper Condition and Obligation](dp007_fit_and_proper_condition_and_obligation.fluid.yaml) | One row per ancillary provision (condition, obligation, recommendation or internal measure) attached to one fit and proper outcome, holding its latest state. | daily | restricted | restricted |
| DP008 | [Lawful Interception Cell Membership](dp008_lawful_interception_cell_membership.fluid.yaml) | One row per version of a worker's membership of an operator's lawful-interception or judicial coordination cell in one member state, with role, clearance link and notification to the authority; never any interception request data. | daily | restricted | restricted |
| DP009 | [Position Assignment History](dp009_position_assignment_history.fluid.yaml) | One row per assignment version: one engagement placed in one position, or in one job and unit where units are job-managed, for one period, with its FTE share and assignment type | daily | restricted | restricted |
| DP010 | [Regulated Role Appointment](dp010_regulated_role_appointment.fluid.yaml) | One row per appointment of a worker to a regulated or legally designated role in one legal entity, for one term of office. | daily | restricted | restricted |
| DP015 | [Unbundled Function Assignment](dp015_unbundled_function_assignment.fluid.yaml) | One row per version of a worker engagement's assignment to an unbundled energy activity, with management, shared-service, leasing and cooling-off attributes. | daily | restricted | restricted |
| DP017 | [Worker Lifecycle Events](dp017_worker_lifecycle_events.fluid.yaml) | One row per lifecycle event as core HR records it (hire, rehire, transfer, transfer of undertaking, conversion, promotion, change of hours or contract, leave of absence start or end, termination notified or effective), with effective date and recorded time; a correction or cancellation is a new row | streaming | restricted | restricted |
| DP018 | [Written Statement of Employment Terms Record](dp018_written_statement_of_employment_terms_record.fluid.yaml) | One row per written statement or change document issued for one engagement, with its due date, delivery proof and the Art 4(2) items it covers. | daily | restricted | restricted |
| DP020 | [Worker Identity Crosswalk](dp020_worker_identity_crosswalk.fluid.yaml) | One row per version of one resolution of a source worker key (a personnel or payroll number, employee id, field worker id, practitioner id, person id, contact-centre agent id, cyber worker key or management body member id) to one worker_id and, where the key denotes a contract, one engagement_id, for one validity period; current_version_flag marks the version in force. Customer and digital identity keys never land. | streaming | restricted | restricted |

## Recruiting and Onboarding (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP027 | [Candidate Applications](dp027_candidate_applications.fluid.yaml) | One row per version of an application of one pseudonymous candidate to one job requisition, held at its latest stage and outcome; current_version_flag marks the live version. | hourly | restricted | restricted |
| DP028 | [Job Requisitions](dp028_job_requisitions.fluid.yaml) | One row per version of a job requisition, held at its latest state from draft to filled or cancelled, as the applicant tracking system holds it; current_version_flag marks the live version. | hourly | confidential | controlled |
| DP031 | [Worker Screening and Vetting Checks](dp031_worker_screening_and_vetting_checks.fluid.yaml) | One row per screening or vetting check run on one candidate or worker, held at its latest coded outcome | daily | restricted | restricted |

## Pay, Reward and Benefits (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP036 | [Compensation Records](dp036_compensation_records.fluid.yaml) | One row per version of a compensation change of an engagement, effective-dated, as the compensation or core HR system holds it | daily | restricted | restricted |
| DP037 | [Deferred Award Tranche](dp037_deferred_award_tranche.fluid.yaml) | One row per version of a tranche (upfront or deferred, cash or instrument) of a variable or share-based award, holding its latest vesting state | daily | restricted | restricted |
| DP038 | [Equal Value Worker Categories](dp038_equal_value_worker_categories.fluid.yaml) | One row per version of a category of workers doing the same work or work of equal value in one legal entity | daily | confidential | controlled |
| DP040 | [Pay Element Catalogue](dp040_pay_element_catalogue.fluid.yaml) | One row per pay element (wage type) of a payroll country and legal entity, per version | monthly | confidential | controlled |
| DP041 | [Pay Structures and Grade Ranges](dp041_pay_structures_and_grade_ranges.fluid.yaml) | One row per pay grade or grade step of a pay structure per version, as the compensation system holds it; a new version adds rows and never overwrites the range it replaces | daily | confidential | controlled |
| DP042 | [Payroll Result Lines](dp042_payroll_result_lines.fluid.yaml) | One row per payroll run, engagement, for-period and pay element, as the payroll engine emits its results; retro runs add rows and never overwrite an earlier run's line | daily | restricted | restricted |
| DP043 | [Variable Pay Awards](dp043_variable_pay_awards.fluid.yaml) | One row per variable pay award (bonus, incentive, commission, long-term award) granted to one engagement for one performance period, with its amount, currency, instrument split and deferral terms; each later change is a new CDC version | daily | restricted | restricted |

## Time, Attendance and Absence (4)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP051 | [Absence Spells](dp051_absence_spells.fluid.yaml) | One row per absence spell version of a worker under its engagement, from the spell's first to its last day, as the HR absence module commits it | hourly | restricted | restricted |
| DP052 | [Daily Working Time Records](dp052_daily_working_time_records.fluid.yaml) | One row per version of a block of time an engagement worked or was on call for on one day, as time and attendance or the confirmed roster records it | hourly | restricted | restricted |
| DP053 | [On-Call Standby and Call-out Record](dp053_on_call_standby_and_call_out_record.fluid.yaml) | One row per standby period or call-out of one worker under one engagement, as workforce management or time and attendance records it | daily | restricted | restricted |
| DP056 | [Working Time and Fatigue Rule Set](dp056_working_time_and_fatigue_rule_set.fluid.yaml) | One row per working-time or fatigue rule of a rule set, per version; a version applies from valid_from until valid_to | monthly | internal | open |

## Workforce Planning and Scheduling (3)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP063 | [Roster Shift Assignments](dp063_roster_shift_assignments.fluid.yaml) | One row per shift or duty slot on a roster, assigned to one engagement or left open, held at its latest state from draft to worked | hourly | restricted | restricted |
| DP064 | [Shift Cover Requests and Bookings](dp064_shift_cover_requests_and_bookings.fluid.yaml) | One row per request to cover one roster slot or open shift (swap, overtime offer, internal pool, agency or contractor), held at its latest state | hourly | restricted | restricted |
| DP065 | [Shift Staffing Requirement](dp065_shift_staffing_requirement.fluid.yaml) | One row per org unit, shift period, day type, staff group and validity period: the minimum and planned numbers a roster must meet and the rule that sets them, as the workforce management system holds the template. | daily | confidential | controlled |

## Skills, Learning and Credentials (8)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP074 | [Credential and Authorisation Requirement Matrix](dp074_credential_and_authorisation_requirement_matrix.fluid.yaml) | One row per requirement version that a job profile, position, organisation unit, site or activity places on a credential type: the requirement key with the effective_from of the version, effective_to set when it is replaced or withdrawn. | daily | internal | open |
| DP075 | [Credential and Authorisation Type Catalogue](dp075_credential_and_authorisation_type_catalogue.fluid.yaml) | One row per credential, licence, registration, certification, mandatory training item, clearance, CPD cycle or authorisation type version the employer recognises; current_version_flag marks the version in force. | daily | internal | open |
| DP076 | [Fitness to Practise Restriction Record](dp076_fitness_to_practise_restriction_record.fluid.yaml) | One row per restriction, condition, suspension or erasure affecting a worker's right to practise a regulated health profession, from the employer's first notice to expiry, at its current state. | hourly | restricted | restricted |
| DP078 | [Learning Catalogue](dp078_learning_catalogue.fluid.yaml) | One row per learning item version (course, module, programme, assessment, event or micro-credential) in the learning management system; current_version_flag marks the version offered. | daily | internal | open |
| DP079 | [Learning Enrolments and Completions](dp079_learning_enrolments_and_completions.fluid.yaml) | One row per enrolment of a worker on a learning item, held at its latest state (assigned, enrolled, in progress, completed, failed, withdrawn) as the learning management system emits it. | daily | restricted | restricted |
| DP081 | [Professional Registration Record](dp081_professional_registration_record.fluid.yaml) | One row per registration of a worker on a statutory professional register (health professions, insurance distribution, installers, engineers, auditors) per version the credentialing system commits; current_version_flag marks the latest verified state, earlier states kept as history. | daily | restricted | restricted |
| DP082 | [Skill and Competence Taxonomy](dp082_skill_and_competence_taxonomy.fluid.yaml) | One row per skill or competence concept version in the employer's taxonomy, mapped to ESCO, as the skills taxonomy commits it; current_version_flag marks the version in use. | daily | internal | open |
| DP083 | [Worker Credential Records](dp083_worker_credential_records.fluid.yaml) | One row per credential record version (licence, certification, mandatory or statutory training item, safety card, site induction or periodic training attestation) that a worker holds or has submitted for verification, as the learning and credential system commits it; current_version_flag marks the current version. Professional registrations are in DP081 and medical fitness outcomes in DP102 and DP108. | hourly | restricted | restricted |

## Performance, Talent and Succession (2)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP090 | [Performance Review Outcomes](dp090_performance_review_outcomes.fluid.yaml) | One row per worker and review cycle per CDC version, as the performance system holds it: the reviewer's proposed rating, the calibrated rating with its change reason, the accountable final decider, the appeal status and any AI output or monitoring measure used; current_version_flag marks the latest version. | daily | restricted | restricted |
| DP091 | [Succession and Talent Pool Nominations](dp091_succession_and_talent_pool_nominations.fluid.yaml) | One row per nomination version of a worker to one succession slate or talent pool, as the talent system holds it; current_version_flag marks the live nomination. | daily | restricted | restricted |

## Employee Voice, Relations and Conduct (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP093 | [Collective Agreement Register](dp093_collective_agreement_register.fluid.yaml) | One row per version of a collective agreement as it binds one legal entity of the group, at cross-sector, sector, company or establishment level; current_version_flag marks the version in force. | monthly | internal | open |
| DP094 | [Conflict of Interest Declaration](dp094_conflict_of_interest_declaration.fluid.yaml) | One row per item declared by one worker (outside directorship or employment, financial interest, close relationship with a customer or supplier, gift or hospitality), per declaration version. | daily | restricted | restricted |
| DP095 | [Employee Relations Cases](dp095_employee_relations_cases.fluid.yaml) | One row per grievance, disciplinary, harassment, bullying, discrimination, capability or appeal case, held at its latest state with stage dates and coded outcomes; no narrative or notes. | daily | restricted | restricted |
| DP098 | [Whistleblowing Report Register](dp098_whistleblowing_report_register.fluid.yaml) | One row per report received through an internal reporting channel of one legal entity, at its current case state; the reporter's identity never enters the product. | hourly | restricted | restricted |
| DP099 | [Worker Representative Information and Consultation Record](dp099_worker_representative_information_and_consultation_record.fluid.yaml) | One row per information or consultation process with one workers' representative body on one matter, from first information to closure; current_version_flag marks each process's current state. | daily | confidential | controlled |
| DP100 | [Worker Statutory Request Register](dp100_worker_statutory_request_register.fluid.yaml) | One row per request a worker or their representative makes under a statutory right with a reply clock (pay information, flexible working, more predictable work, dismissal grounds, human review of an automated decision), at its latest state. | daily | restricted | restricted |

## Occupational Health, Safety and Wellbeing (5)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP102 | [Occupational Health Assessment Outcomes](dp102_occupational_health_assessment_outcomes.fluid.yaml) | One row per occupational health assessment (pre-placement, health surveillance, referral, return to work, night work, display-screen eyesight, vaccination offer, category A review) held at its latest state as coded outcomes only. | daily | restricted | restricted |
| DP104 | [Sharps Injury Exposure Follow-up](dp104_sharps_injury_exposure_follow_up.fluid.yaml) | One row per sharps injury or blood and body fluid exposure of a worker in a health care setting, from report through post-exposure care to the close of follow-up, as the occupational health system holds it (coded outcomes only). | hourly | restricted | restricted |
| DP105 | [Work-Related Injury and Ill Health Cases](dp105_work_related_injury_and_ill_health_cases.fluid.yaml) | One row per worker harmed in a work-related accident or diagnosed with work-related ill health, held at its latest state with ESAW variables, joined to the industry's safety incident through the Safety Incident Anchor. | daily | restricted | restricted |
| DP106 | [Worker Exposure Records](dp106_worker_exposure_records.fluid.yaml) | One row per worker, hazard and monitoring period: the statutory list of exposed workers with the measured or estimated exposure for the period, as the dosimetry, occupational hygiene or occupational health system holds it. | monthly | restricted | restricted |
| DP107 | [Worker Immunisation and Immunity Record](dp107_worker_immunisation_and_immunity_record.fluid.yaml) | One row per worker and biological agent at the latest occupational health status: vaccination offered, accepted or declined, immunity evidence and the deployment clearance it gives, as coded outcomes only. | daily | restricted | restricted |

## Contingent Workforce and Labour Suppliers (7)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP110 | [Agency Assignment Terms](dp110_agency_assignment_terms.fluid.yaml) | One row per agency assignment (an engagement of type agency assignment) per terms version, as the vendor management system holds it; current_version_flag marks the terms in force. | daily | restricted | restricted |
| DP111 | [Contractor Timesheet Lines](dp111_contractor_timesheet_lines.fluid.yaml) | One row per timesheet line (one contingent worker, engagement, work date and time type) at its latest approval state, as the vendor management system or supplier portal holds it. | daily | restricted | restricted |
| DP112 | [Labour Supplier Qualification Register](dp112_labour_supplier_qualification_register.fluid.yaml) | One row per labour supplier, member state of supply and qualification version, as the vendor management system holds it; current_version_flag marks the version in force. | daily | confidential | controlled |
| DP113 | [Posting and A1 Register](dp113_posting_and_a1_register.fluid.yaml) | One row per posting of one worker from one sending employer to one host member state per version (own staff posted out and suppliers' workers posted in), as the mobility tool or vendor management system holds it; current_version_flag marks the current state. | daily | restricted | restricted |
| DP114 | [Statement of Work Register](dp114_statement_of_work_register.fluid.yaml) | One row per statement of work or services call-off per version, as the vendor management system holds it; current_version_flag marks the version in force. | daily | confidential | controlled |
| DP115 | [Supplier Labour Hours Returns](dp115_supplier_labour_hours_returns.fluid.yaml) | One row per labour supplier, legal entity, country, contract and calendar month, holding the hours, headcount and kilometres the supplier declares for its personnel, as last submitted on the supplier portal. | monthly | confidential | controlled |
| DP116 | [Worker Status Determination Record](dp116_worker_status_determination_record.fluid.yaml) | One row per documented employment-status assessment of one self-employed, freelance or platform engagement, at its decided version, as the vendor management or HR case system holds it. | daily | restricted | restricted |

## Workforce Reporting and People Governance (6)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP120 | [Employment AI Deployment Register](dp120_employment_ai_deployment_register.fluid.yaml) | One row per deployment of an AI system to one employment purpose, worker population and legal entity in one member state, per approved version on record_date (the last change of a day winning); current_version_flag marks the version in force. Agent-facing contact-centre deployments keep contact-centre DP132's ai_deployment_id. | daily | confidential | controlled |
| DP121 | [Employment AI Output and Human Decision Log](dp121_employment_ai_output_and_human_decision_log.fluid.yaml) | One row per output a high-risk employment AI deployment produced about one worker or candidate (score band, rank, recommendation, allocation or flag), with the human decision that followed. | streaming | restricted | restricted |
| DP122 | [Employment Rule Catalogue](dp122_employment_rule_catalogue.fluid.yaml) | One row per version of an employment rule (an EU or national provision, a collective agreement clause or an internal policy) with its jurisdiction, threshold, clock and legal status; a changed limit or date is a new version with a new code. | monthly | internal | open |
| DP124 | [Worker Data Rights Request Register](dp124_worker_data_rights_request_register.fluid.yaml) | One row per request by a worker, former worker or candidate to exercise a GDPR right, or to obtain an AI Act explanation, against one employer controller, per version on record_date (the last change of a day winning); current_version_flag marks the current status. | daily | restricted | restricted |
| DP126 | [Workforce Disclosure Datapoint Catalogue](dp126_workforce_disclosure_datapoint_catalogue.fluid.yaml) | One row per reporting framework, datapoint and framework version (ESRS 2023 and revised, ISO 30414:2025, Pay Transparency Article 9, national returns), with its definition, unit, breakdowns, materiality condition and phase-in. | monthly | internal | open |
| DP127 | [Workplace Monitoring Register](dp127_workplace_monitoring_register.fluid.yaml) | One row per non-security workplace monitoring measure, member state and approved version (time clocks, geolocation, telematics, call recording, activity tools, CCTV, biometric access). | monthly | confidential | controlled |

## Industry Anchors and Reference Data (17)

| ID | Data product | Grain | Refresh | Class | AI tier |
|---|---|---|---|---|---|
| DP137 | [AI System Anchor](dp137_ai_system_anchor.fluid.yaml) | One row per version of an AI system or automated decision engine used on workers or candidates, as the industry's AI register holds it at its current register version. | daily | confidential | controlled |
| DP138 | [Calendar and Exchange Rate Reference](dp138_calendar_and_exchange_rate_reference.fluid.yaml) | One row per country, calendar day and currency, with working-day, public-holiday and pay-period flags and the reference exchange rate to EUR. | daily | public | open |
| DP139 | [Care Setting Anchor](dp139_care_setting_anchor.fluid.yaml) | One row per care setting version (ward or unit, critical care unit, theatre suite, emergency department zone or clinic, and the primary care centres and ambulance stations the register holds as sites), as health-care DP001 holds it, reduced to what staffing needs; hospital sites are Site Anchor (DP152) rows. | hourly | internal | open |
| DP141 | [Cost Centre Anchor](dp141_cost_centre_anchor.fluid.yaml) | One row per version of a cost centre in the group's controlling hierarchy as finance-procurement DP004 Cost Centre Hierarchy holds it, reduced to identity, owning entity, parent, type, regulated activity and status. | daily | confidential | controlled |
| DP142 | [Field Assignment Anchor](dp142_field_assignment_anchor.fluid.yaml) | One row per appended version of an assignment of a work order task to one worker or crew for one scheduled visit (booking, dispatch, arrival, close), as the field service management system emits it; current_version_flag marks the latest state. | hourly | restricted | restricted |
| DP144 | [Institution Prudential Profile Anchor](dp144_institution_prudential_profile_anchor.fluid.yaml) | One row per legal entity, prudential consolidation basis and reference date, as the financial-services pack's regulatory reporting holds the entity's prudential classification: a SOLO row for every group entity, plus CONSOLIDATED or SUB_CONSOLIDATED rows for a parent that reports a perimeter. | daily | confidential | controlled |
| DP145 | [Legal Entity Anchor](dp145_legal_entity_anchor.fluid.yaml) | One row per version of a legal entity of the group (employer of record, contracting entity or user undertaking) as the industry's entity register holds it; current_version_flag marks the current version | daily | confidential | controlled |
| DP146 | [Occupation Classification Reference](dp146_occupation_classification_reference.fluid.yaml) | One row per ESCO occupation concept per ESCO version, with its ISCO-08 unit group, preferred English label and status | monthly | public | open |
| DP147 | [Operational Emergency Event Anchor](dp147_operational_emergency_event_anchor.fluid.yaml) | One row per appended version of a declared operational emergency or major disruption (storm event, major network outage, system incident, site outage, civil emergency), as the industry's outage or incident system emits it; current_version_flag marks the latest state. | streaming | internal | open |
| DP148 | [Permit to Work Anchor](dp148_permit_to_work_anchor.fluid.yaml) | One row per version of a permit to work as the permit-to-work system holds it (type, work order, site, issuer, holder and named crew, validity window and lifecycle state); current_version_flag marks the current version. | hourly | restricted | restricted |
| DP149 | [Record of Processing Activities Anchor](dp149_record_of_processing_activities_anchor.fluid.yaml) | One row per version of an HR processing activity in the controller's single Article 30 record, as the privacy management tool holds it; current_version_flag marks the live entry. | daily | confidential | controlled |
| DP150 | [Regulatory Authority Anchor](dp150_regulatory_authority_anchor.fluid.yaml) | One row per version of a receiving authority in one capacity, as the industry or cyber directory holds it; current_version_flag marks the live entry. | monthly | internal | open |
| DP151 | [Safety Incident Anchor](dp151_safety_incident_anchor.fluid.yaml) | One row per version of an operational safety incident in which a worker was or could have been harmed, as the industry's EHS or incident system holds it, without names | hourly | confidential | controlled |
| DP152 | [Site Anchor](dp152_site_anchor.fluid.yaml) | One row per version of a physical site or work location (office, shop, branch, depot, network or tower site, substation, plant, hospital or care centre) as the industry or estate register holds it | daily | confidential | controlled |
| DP153 | [Supplier Anchor](dp153_supplier_anchor.fluid.yaml) | One row per version of a supplier in the group's supplier master (finance-procurement DP136), reduced to identity, primary industry, category, labour-supply role and status; current_version_flag marks the current version. | streaming | confidential | controlled |
| DP155 | [Ward Staffing and Acuity Anchor](dp155_ward_staffing_and_acuity_anchor.fluid.yaml) | One row per inpatient ward, shift period and local date as health-care DP381 rates it, reduced to required and actual care hours and the GREEN, AMBER or RED rating. | daily | internal | open |
| DP156 | [Work Order Anchor](dp156_work_order_anchor.fluid.yaml) | One row per version of a work order (maintenance, fault, emergency, build, connection or installation work) as an industry's work management system holds it, reduced to what workforce products join on; current_version_flag marks the current version. | streaming | internal | controlled |

# Health Care: use-case research

Research date: 14 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
the 131 added on 14 December 2026, and fresh evidence for 0 that were already there. Together they are the
**top 131** data and AI use cases for health care, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 26 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 34 gaps where the use cases need data the 400 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | Acc | Pat | Clin | Med | Qual | Pop | Rev | Res | Sup | People | Fin | Tech | Data | ESG | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Acute hospital care | 3 | 3 | 4 | 1 | 7 | · | 6 | · | 3 | 3 | 2 | 1 | 3 | 1 | **37** |
| Emergency and urgent care | 4 | · | 2 | · | 1 | 1 | · | · | · | · | · | 1 | · | · | **9** |
| Primary and community care | 2 | 1 | 3 | · | · | 3 | · | · | · | · | · | · | · | · | **9** |
| Specialist outpatient and day care | 7 | 1 | · | · | · | · | · | · | · | · | · | · | · | · | **8** |
| Mental health services | 3 | 1 | 2 | · | 2 | · | · | · | · | 1 | · | · | 1 | · | **10** |
| Long-term, home and social care | 3 | · | 2 | · | 3 | · | 1 | · | · | 1 | · | · | · | · | **10** |
| Laboratory, imaging and pathology | 1 | · | 1 | 3 | 3 | · | · | · | · | · | · | · | 1 | · | **9** |
| Pharmacy and medicines | · | · | · | 5 | 1 | · | · | · | 2 | · | · | · | · | · | **8** |
| Health insurance and payers | 2 | · | · | · | · | · | 4 | 1 | · | · | 2 | 1 | · | · | **10** |
| Public and population health | · | · | · | · | · | 6 | · | · | · | · | · | 1 | · | · | **7** |
| Clinical research and secondary use | · | 1 | · | 1 | · | · | · | 4 | · | · | · | · | 1 | · | **7** |
| Cross-industry functions | · | · | · | · | · | · | · | · | · | 2 | 1 | 1 | 1 | 2 | **7** |
| **Total** | **25** | **7** | **14** | **10** | **17** | **10** | **11** | **5** | **5** | **7** | **5** | **5** | **7** | **3** | **131** |

Domains: Acc patient access and flow · Pat patient rights and engagement · Clin clinical care and pathways · Med
medicines and diagnostics · Qual quality, safety and outcomes · Pop population health and prevention · Rev coding,
revenue and reimbursement · Res research and innovation · Sup equipment and supply chain · People people and workforce
· Fin finance and control · Tech technology, cyber and resilience · Data data and governance · ESG sustainability.

## How the 131 were chosen

Fifteen research lanes worked by function (acute hospital care and patient flow, emergency, urgent and ambulance care,
primary and community care, specialist outpatient and day care, mental health services, long-term, home and social
care, laboratory, imaging, pathology and genomics, medicines and pharmacy, health insurance, claims and payment
integrity, public and population health, clinical research and secondary use of health data, clinical records, quality
and patient safety, clinical coding, costing and revenue, clinical workforce, facilities and supply chain, and
finance, cyber, data protection, AI governance and sustainability). Primary sources came first: regulators and
supervisors, standard setters, company filings, enforcement records and official statistics. The lanes returned 176
use cases; merging duplicates left 157.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 5 use cases per business type where the evidence supports it, at least 3 per domain, at most
7 in any business type and domain cell, and at most 20 cross-industry. Tier 1 scores 18 or more (10 use cases),
tier 2 from 16 to 17.5 (19), tier 3 below 16 (102). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 381 unique sources, 292 returned readable text,
89 refused automated access and 0 were dead.

| Research lane | Use cases | In top 131 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| clinical-quality-safety | 12 | 12 | 26 | 18 | 8 | 0 |
| coding-revenue | 10 | 7 | 23 | 16 | 7 | 0 |
| diagnostics | 11 | 10 | 23 | 16 | 7 | 0 |
| emergency-urgent | 10 | 9 | 28 | 23 | 5 | 0 |
| governance-resilience | 12 | 11 | 24 | 23 | 1 | 0 |
| hospital-acute | 10 | 9 | 22 | 16 | 6 | 0 |
| long-term-care | 12 | 11 | 24 | 18 | 6 | 0 |
| medicines-pharmacy | 11 | 10 | 32 | 28 | 4 | 0 |
| mental-health | 11 | 11 | 31 | 18 | 13 | 0 |
| outpatient-ambulatory | 11 | 7 | 24 | 18 | 6 | 0 |
| payers-claims | 12 | 9 | 22 | 18 | 4 | 0 |
| primary-community | 12 | 8 | 23 | 16 | 7 | 0 |
| public-population-health | 12 | 10 | 22 | 18 | 4 | 0 |
| research-secondary-use | 9 | 7 | 26 | 25 | 1 | 0 |
| workforce-operations | 11 | 9 | 24 | 21 | 3 | 0 |

**Known limits.** Research lanes share a web-search allowance that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **Sixteen data products declare 26 KPI metrics** that the use-case authors requested, added to the product definitions and regenerated, so every use-case metric is declared by its product:
  DP026 Appointment Register (`remote_due_appointment_count`, `remote_appointment_share`); DP046 Delayed Discharge Register (`home_care_delayed_bed_days`, `care_home_place_delayed_bed_days`); DP049 Out-of-Area Placement Register (`child_out_of_area_bed_days`, `adult_acute_out_of_area_bed_days`); DP085 Emergency Care Attendance Record (`coded_diagnosis_attendance_count`, `coded_diagnosis_attendance_share`); DP098 Clinical Decision Support Rule Register (`rule_versions_validation_overdue_count`); DP117 Care Team and Caseload Allocation Register (`camhs_lost_to_follow_up_count`); DP121 Hospital Discharge Report Register (`medication_changes_listed_report_count`, `medication_changes_listed_share`); DP157 Antimicrobial Treatment Episodes (`antimicrobial_days_of_therapy`); DP159 Medication Safety Event Register (`administration_harm_event_count`); DP174 AI Imaging Inference Results (`triaged_result_count`, `single_read_triage_count`, `single_read_triage_share`); DP196 Long-Term Care Needs Assessment (`local_form_assessment_count`, `local_form_assessment_share`); DP209 Care Home Resident Quality Indicator Record (`belt_restraint_resident_count`, `belt_restraint_share`); DP231 Mental Health Post-Discharge Follow-Up Tracker (`readmitted_within_30d_discharge_count`); DP259 Population Health and Inequalities Indicator (`most_deprived_preventable_death_count`); DP373 Temporary Staffing Shift Requests (`agency_substantive_equivalent_eur`, `agency_cost_to_substantive_ratio`); DP384 Cost Centre Register (`unscoped_care_cost_centre_count`).

### Retired in 1.1.1 (7 Dec 2026, expert value review)
- downtime-clinical-impact: repeated ransomware-recovery-readiness.
A Command Centre that imported it keeps it (its importer never deletes): archive it by hand.

## Model gaps

88 of the 131 use cases name at least one dataset the model does not hold. 120 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 131 | Status | Backlog items |
|---|---|---|---:|---|---|
| G04 | Patient portal, opt-outs and disclosure records | Portal accounts, proxy access and the consent register are written; portal activity events, the secondary-use opt-out list, the patient data access notification view and the record disclosure and transmission register are deferred. The consent register (DP011) also needs the EHDS Article 71 opt-out timestamp, research-contact refusals and biobank consent scopes as coded data-use terms. | 5 | partly in backlog | DP017; DP021; DP024; DP014 |
| G09 | Mental health service records | Detentions, restrictive interventions, crisis contacts, safety plans and outcome scores are written. The CAMHS return, the mental health continuity agent view, the severe mental illness physical health status, the psychotropic monitoring schedule, the suicide and unexpected death review register, the out-of-area placement register and the psychological therapy session, course and performance records are deferred; no product holds place-of-safety and crisis team availability or the actual daily price on placement invoices. | 5 | partly in backlog | DP049; DP110; DP129; DP132; DP138; DP140; DP141; DP163; DP224 |
| G01 | Medicines safety workflow | The ward medicines record is written (prescriptions, administrations, the closed-loop dose ledger, therapy courses), but medication history and reconciliation records, pharmacist verification and interventions, the medication safety event register, adverse drug reaction reports, automated dispensing cabinet transactions, medication safety indicators and the pharmacist and primary care risk worklists are segment A. Detection runs on written data; reconciliation status, interventions and ADR reports to the competent authority (including adverse events following immunisation) wait. | 5 | in backlog | DP145; DP147; DP151; DP154; DP159; DP165; DP166; DP168 |
| G03 | Outpatient scheduling and waiting-time rights | Appointments, slots, referrals and waiting lists are written; appointment change events, reminder responses, the teleconsultation session log, the waiting time rights (undue delay) record, the clinic capacity and demand plan and the referral triage agent view are segment A. | 5 | in backlog | DP035; DP036; DP042; DP053; DP055; DP064 |
| G08 | Harm, alerts and safety reviews | Incidents, complaints and quality indicators are written; nursing risk assessments, patient clinical alerts and flags, hospital-acquired harm events, long-wait harm reviews and the clinical negligence claims register are deferred. The patient summary takes alerts from free text, long-wait harm reviews identify the cohort but cannot record the review, and harm-free care is deferred. | 5 | in backlog | DP108; DP126; DP220; DP221; DP392 |
| G05 | Payer integrity, reserving and member service | Claims, authorisations, appeals and benefit awards are written; the fraud investigation and recovery register, the incurred claims development triangle, the long-term care financial contribution assessment, the member 360 service view and the pseudonymised reimbursement claims dataset are segment B. Member complaints have no register (appeals do: DP336), and pharmacy claim lines do not yet carry the eDispensation id. | 4 | partly in backlog | DP340; DP344; DP351; DP352; DP356 |
| G06 | Emergency performance, escalation and returns | The emergency department and ambulance service run on the written attendance, tracking, call and dispatch records, but the shared dispatch-code-to-response-category map, the scored escalation level, the national emergency care return, the ED flow agent view and the emergency and ambulance demand forecasts are segment A. Until they land, response categories and returns are derived inside each use case and crowding has no forward forecast. | 4 | in backlog | DP073; DP089; DP090; DP092; DP093 |
| G07 | Social needs and population risk stratification | Only area-level deprivation is held. The population risk stratification score, health-related social history, social prescribing referrals and prevention programme enrolment are segment B and a person-level social needs assessment was deferred at the taxonomy review; case-finding and admission avoidance stratify inside the use case meanwhile. | 4 | in backlog | DP260; DP102; DP253; DP249; Social Needs Assessment Record |
| G10 | Hospital and emergency demand forecasts | Bed demand and occupancy forecasts and emergency and ambulance demand forecasts are deferred (DP060 segment B, DP092 segment A); the demand driver calendar and weather feed (DP004) is written. Capacity, crowding and rostering use cases forecast inside the use case until the products land. | 4 | in backlog | DP060; DP092 |
| G15 | Emergency registers: cardiac arrest, receiving capability, major incidents and 116117 | No release product holds the out-of-hospital cardiac arrest register (Utstein), the register of which hospital can receive which time-critical patient, major incident declarations, mass casualty tracking or the 116117 urgent care telephone triage contacts. Cardiac arrest and pathway intervals are rebuilt from dispatch and patient care records meanwhile; major incident readiness and 112/116117 routing are deferred. | 4 | in backlog | DP086; DP078; DP079; DP080; DP081; DP072 |
| G16 | Laboratory quality and diagnostic returns | Analyser internal quality control and external quality assessment results (ISO 15189 evidence), the diagnostic waiting times return, duplicate and low-value test signals and the diagnostic result follow-up worklist are deferred. | 4 | in backlog | DP177; DP191; DP192; DP135 |
| G24 | Biobank, trials and registries | The biobank sample inventory, genomic research dataset index, trial pre-screening worklist, trial safety and serious breach reports, health technology outcome registry and clinical registry and audit submissions are deferred. | 4 | in backlog | DP266; DP273; DP292; DP267; DP291; DP217 |
| G26 | Care-setting regulation and safeguarding | Care-setting restrictive practice records, statutory notifications to the care regulator, safeguarding concerns, inspection and audit findings and the care provider assurance view are deferred, so safeguarding notifications and risk-based provider assurance wait and nursing home indicators omit restraint. | 4 | in backlog | DP210; DP211; DP216; DP225; DP227 |
| G02 | Case-mix reference data and code maps | Written reference products need three additions: hospital service groups with their criteria on the service and specialty hierarchy (DP008), rule-based one-to-many terminology maps such as SNOMED CT to ICD-10 with age and sex rules on the code map register (DP002), and repeat prescription authorisations and issue cycles on the prescription register (DP144). | 4 | fix existing | – |
| G11 | Resilience: downtime impact, surge capacity and staff vetting | Downtime clinical impact is segment B. No product holds surge capacity (beds, laboratory and staff) for the Regulation (EU) 2022/2371 Article 7 preparedness report, and the staff credential and training record (DP371) needs board cyber training (NIS2 Article 20(2)) and background checks (CER Article 14). | 3 | partly in backlog | DP402 |
| G14 | Procurement: purchase orders, supplier contracts and tenders | The supplier register is written, purchase order lines are segment B, and no product holds supplier contracts with per-unit prices (outsourced imaging reports) or tender records with the supply-resilience criteria the Critical Medicines Act proposal asks of public buyers. | 3 | partly in backlog | DP368 |
| G20 | Research copy completeness and EHDS findings | OMOP person, condition, drug exposure, measurement and visit tables are written; OMOP observation and procedure occurrence, federated study aggregate results and significant-finding notices from the health data access body are segment B, and device exposure, notes and the era tables have no product. | 3 | partly in backlog | DP278; DP280; DP290; DP286 |
| G29 | Clinical decision support alerts and rules | No release product holds clinical decision support alert events (fired, overridden, acted on) or the rule register with owners and validation dates; ADR detection uses prescribing and results instead, and CDS alert governance is deferred. The licensed drug knowledge base (interaction and dose-range rules) is not a product and should stay a versioned reference. | 3 | partly in backlog | DP097; DP098 |
| G12 | Continuity of care and inter-hospital transfers | The continuity of care index and inter-hospital transfer requests are segment A; continuity is computed from encounters meanwhile and transfers are inferred from admissions. | 3 | in backlog | DP056; DP039 |
| G13 | Home monitoring observations | Readings from patients' home kits (blood pressure, pulse oximetry, weight) and patient-entered data are segment A (DP103). Virtual wards run on the written virtual ward stay and ward observations, home blood pressure is missing from hypertension case-finding, and the EHDS right to insert data into one's record has no landing product. | 3 | in backlog | DP103 |
| G17 | Microbiology, genomics and pathogen typing | Microbiology culture and susceptibility results, genomic variant results and pathogen genomic typing are deferred (DP179 and DP176 segment A, DP180 segment B). Stewardship lacks de-escalation evidence, notifications carry typing only as a column, and AMR laboratory surveillance and variant reinterpretation are deferred. | 3 | in backlog | DP179; DP176; DP180 |
| G30 | Patient-level costing and public-service compensation | The patient-level cost record, national cost collection return, service-line profitability view and public service compensation check are segment B; the activity drivers they need (theatre cases, ward stays, critical care, administrations) are written. Patient-level costing is deferred and HTA outcomes lack cost per treatment line. | 3 | in backlog | DP312; DP320; DP323; DP404 |
| G18 | Coding quality and payer audit exposure | The coding quality and timeliness scorecard and the payer audit and denial exposure mart are segment A; coding backlog and audit defence compute them inside the use case until then. Encounter-merge and readmission-merge links (several encounters billed as one case) are not yet explicit on the written encounter and coded episode registers. | 2 | partly in backlog | DP316; DP321 |
| G21 | Workforce establishment, privileges and occupational health | Rosters, temporary staffing requests, credentials and employees are written; the monthly establishment and temporary staffing position, practitioner role and privilege register and occupational radiation dose record are deferred. No product holds position control and payroll pay elements, staff vaccination and occupational health clearance, sharps injuries and occupational exposures, or the list of staff exposed to hazardous medicinal products. | 2 | partly in backlog | DP382; DP376; DP366 |
| G23 | Sustainability and estate | The emissions inventory and anaesthetic gas use are written; clinical waste consignments and energy and utility meter readings are segment B. No product holds floor area, energy class, condition and space use per building (Energy Efficiency Directive Article 6 renovation duty). Clinical waste ranks on the floor rule and runs at site and supplier level from invoices until DP387 lands. | 2 | partly in backlog | DP387; DP388 |
| G25 | Foreign patient entitlement, non-tariff prices and add-on medicines | Coverage verification events and the EHIC register are written; foreign patient entitlement document capture, the non-tariff service price list, the cross-border patient income tracker and activity-to-charge reconciliation are deferred, so hospital cross-border income recovery waits and creditor settlement claims lack point-of-care EHIC and S2 capture. The national list of high-cost (add-on) medicines and their tariffs has no provider-side product; the payer's medicine reimbursement list (DP332) is segment B. | 2 | partly in backlog | DP297; DP298; DP318; DP301; DP332 |
| G28 | Primary care payment | The primary care capitation calculation and quality indicator achievement are segment B, so capitation and pay-for-performance accuracy is deferred; the reference institution also sets no primary care list sizes, consultation volumes or payment model, so access and community value cannot be sized in EUR. | 2 | partly in backlog | DP322; DP232 |
| G19 | Medicine stock, shortages and spend | Stock movements are written but the medicine stock positions, the national shortage register, the medicines spend and biosimilar uptake mart and aseptic compounding records are segment A. Shortage cover is computed from movements until positions land; high-cost oncology preparation is deferred. | 2 | in backlog | DP161; DP162; DP167; DP146 |
| G22 | Population surveillance signals and contact tracing | Notifications, outbreaks, ED attendances and laboratory reports are written; wastewater surveillance results and the integrated surveillance signal are segment B and contact tracing records (Regulation (EU) 2022/2371) were deferred at the taxonomy review. | 2 | in backlog | DP241; DP257; Communicable Disease Contact Tracing Record |
| G32 | Private health insurer solvency reporting | The Solvency II health insurance regulatory return was dropped at the taxonomy review: the reference payer is a statutory insurer outside Solvency II. Private health insurers' returns belong with the Financial Services insurance products; claims reserving runs without it. | 1 | new | – |
| G27 | Community, reablement and carer records | Needs assessments, care packages, placements and visit verification are written; community care contacts, community visit plans, reablement episodes, informal carer support records and social prescribing referrals are deferred. No product holds complaints about commissioned care providers or the health and social care spend split. | 1 | partly in backlog | DP198; DP200; DP203; DP204; DP253 |
| G31 | Clinical AI assurance records | The AI system inventory is written; the AI training dataset register and clinical AI model validation results are segment B. Local validation runs from cohort, quality and release records meanwhile, and training-data governance is deferred. | 1 | in backlog | DP272; DP287 |
| G33 | Medical equipment maintenance and sterile services | Equipment maintenance work orders, the medical equipment risk and replacement priority and sterile instrument set tracking are deferred, so equipment testing and replacement and instrument traceability are deferred and scanner and analyser downtime is missing from diagnostic capacity. | 1 | in backlog | DP364; DP379; DP372 |
| G34 | Dialysis and day-unit records | Dialysis session records, kidney replacement therapy episodes and day-unit chair utilisation are segment A, so dialysis and oncology day-unit capacity is deferred; anti-cancer therapy cycles are written. | 1 | in backlog | DP057; DP100; DP123 |

# HR and Workforce: use-case research

Research date: 26 November 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
the 100 added on 26 November 2026, and fresh evidence for 0 that were already there. Together they are the
**top 100** data and AI use cases for hr and workforce, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 44 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 11 gaps where the use cases need data the 111 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | PL | HI | JL | DP | RW | DV | PF | SW | VO | EX | GV | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Universal HR and workforce core | 1 | 4 | 8 | 7 | 4 | 6 | 3 | 6 | 4 | 5 | 11 | **59** |
| Telecommunications | 2 | · | 2 | · | · | 3 | · | 1 | · | 2 | · | **10** |
| Financial Services | · | 2 | 1 | · | 2 | 2 | · | · | · | · | 3 | **10** |
| Energy and Utilities | 1 | · | 2 | 2 | · | 4 | · | 1 | · | · | 1 | **11** |
| Health Care | 3 | · | 2 | 1 | · | 2 | · | 2 | · | · | · | **10** |
| **Total** | **7** | **6** | **15** | **10** | **6** | **17** | **3** | **10** | **4** | **7** | **15** | **100** |

Domains: PL plan: workforce demand, supply, cost and organisation design · HI attract and hire: requisitions,
candidates, selection and offers · JL join, move and leave: worker records, positions and organisation · DP schedule
and deploy: rosters, time, attendance and absence · RW pay and reward: payroll, compensation, benefits and pay equity
· DV develop and qualify: skills, learning, licences and authorisations · PF perform and progress: goals, reviews,
talent and succession · SW keep safe and well: occupational health, exposure and wellbeing · VO listen and resolve:
voice, consultation, cases and whistleblowing · EX extend the workforce: agencies, contractors, posted and platform
workers · GV govern and report: workforce reporting, people data and ai in employment.

## How the 100 were chosen

Eight research lanes worked by function (horizontal method, the worker, engagement and position spine, HCM data models
and the binding crosswalk, EU employment, pay transparency, working time, data protection and AI-in-employment rules
across industries, recruiting, onboarding, pay, payroll, benefits, time, absence, planning and rostering, skills,
learning, credentials, performance, voice, relations, whistleblowing, occupational health and wellbeing, contingent,
posted and platform workers, workforce reporting, ESRS S1 and people governance, health care workforce, financial
services suitability, accountability, remuneration and competence, and energy and utilities and telecommunications
field and safety-critical workforce). Primary sources came first: regulators and supervisors, standard setters,
company filings, enforcement records and official statistics. The lanes returned 146 use cases; merging duplicates
left 144.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 10 use cases per business type where the evidence supports it, at least 4 per domain, at most
11 in any business type and domain cell, and at most 60 cross-industry. Tier 1 scores 18 or more (1 use cases),
tier 2 from 16 to 17.5 (7), tier 3 below 16 (92). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 257 unique sources, 199 returned readable text,
58 refused automated access and 0 were dead.

| Research lane | Use cases | In top 100 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| contingent-reporting | 17 | 9 | 25 | 21 | 4 | 0 |
| develop-engage-protect | 16 | 11 | 26 | 25 | 1 | 0 |
| field-workforce | 17 | 12 | 31 | 22 | 9 | 0 |
| fs-workforce | 16 | 10 | 31 | 25 | 6 | 0 |
| health-workforce | 14 | 12 | 34 | 27 | 7 | 0 |
| hire-pay-time | 17 | 11 | 27 | 24 | 3 | 0 |
| hr-method | 16 | 12 | 29 | 28 | 1 | 0 |
| hr-regulation | 18 | 11 | 24 | 23 | 1 | 0 |
| telco-energy-usecases | 15 | 13 | 33 | 24 | 9 | 0 |

**Known limits.** Research lanes share a web-search allowance that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **Thirteen data products declare 15 KPI metrics** that the use-case authors requested, added to the product definitions and regenerated, so every use-case metric is declared by its product:
  DP001 Engagement Register (`board_appointment_count`); DP003 Organisation Unit Register (`establishments_without_location`); DP017 Worker Lifecycle Events (`undertaking_transfers_without_transferor_count`); DP022 Joiner Mover Leaver Feed (`compliance_register_overdue_item_count`); DP027 Candidate Applications (`internal_mobility_hire_count`); DP031 Worker Screening and Vetting Checks (`integrity_aml_pending_check_count`, `right_to_work_reverification_overdue_count`, `current_clear_check_count`); DP090 Performance Review Outcomes (`calibration_changes_without_reason`); DP100 Worker Statutory Request Register (`pay_request_late_reply_count`); DP106 Worker Exposure Records (`open_exposure_without_dose_count`); DP113 Posting and A1 Register (`postings_declared_late_count`); DP118 Site Work Authorisation Register (`active_without_complete_credentials_count`); DP121 Employment AI Output and Human Decision Log (`outputs_without_human_decision_count`); DP127 Workplace Monitoring Register (`emotion_inference_measure_count`).

## Model gaps

0 of the 100 use cases name at least one dataset the model does not hold. 0 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 100 | Status | Backlog items |
|---|---|---|---:|---|---|
| G01 | Vertical books of record the anchors need | Financial Services has no procurement vendor master, so the Supplier Anchor binds standard-only there; Health Care has no estates work orders, permits to work or major incident declarations; Telco Towers has no cost-centre product (the Telecommunications pack binds the operator's own records since 1 Dec 2026); Shipping and Logistics, bound on 14 Dec 2026, holds no AI system register, cost-centre hierarchy, permits to work, work order register or declared emergencies, grades no road accident, and names no operator for its offices, road depots and inland terminals. | 0 | new | – |
| G02 | Finance horizontal: contingent invoices and payroll accounting | Contingent invoices and accounts-payable lines, and payroll postings to the general ledger, belong to a finance horizontal; contingent spend cannot yet be reconciled to what is paid. | 0 | new | – |
| G03 | Platform work information return | The Platform Work Directive's information to authorities and representatives (Arts 16 and 17) applies only where a group runs a digital labour platform; no product holds it. | 0 | new | – |
| G04 | Identified-staff criteria inputs | Committee voting seats per worker, a market-data anchor for valuing share-based tranches and national prescribed-responsibility code lists (for example Ireland's) are not held; credit and trading authorities are now authorisation scopes. | 0 | new | – |
| G05 | Re-privileging evidence | Per-practitioner procedure volumes and outcomes for clinical re-privileging stay in the health pack with no governed path into the Competence and Authorisation Register. | 0 | new | – |
| G06 | Telco functional separation and appointment data | No current EU case of EECC Art 77 functional separation was found, so staff independence for telcos has no product; appointment slots and network change requests have no anchor. | 0 | new | – |
| G07 | Dealer and subcontractor personnel | Shop dealers' and fibre subcontractors' personnel and their subcontracting rank are not reliably in the Engagement Register; their credentials and rest cannot be proven per person. | 0 | new | – |
| G08 | Agency workers' hours and comparators | Agency workers' hours sit with the agency, so the Working Time Ledger cannot always prove their rest; equal-treatment checks need comparator pay per job and collective agreement. | 0 | new | – |
| G09 | Capabilities deferred to R2 | Twenty-five use cases wait for R2 products: the workforce supply and demand plan, headcount plan and position control, retention and deletion, the workforce agent view, board gender balance, Pillar 3 remuneration, malus and clawback, responsibility-map coverage, knowledge transfer, psychosocial risk, international recruitment, training rotations, pay-gap justification and collective redundancy. | 0 | new | – |
| G10 | Primary texts to re-read before site copy | The revised ESRS S1 datapoints (Delegated Regulation (EU) 2026/1563), the operative part of C-19/23, the AMLR employee screening article and the Pay Transparency Directive's national transposition were confirmed only from secondary sources. | 0 | new | – |
| G11 | Disability and equality declarations | Recognised disability status and voluntary equality declarations (quota, levy and dismissal-protection rules; ESRS S1) are modelled for R2 (DP157) as special-category data. | 0 | new | – |

# Contact Centre and Customer Service: use-case research

Research dates: 23 November and 24 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
90 published in November 2026 and 16 added on 24 December 2026. Together they are the
**top 106** data and AI use cases for contact centre and customer service, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 17 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 16 gaps where the use cases need data the 148 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | Prev | Self | Acc | Res | Ful | Cmp | Prot | WFM | QA | Asst | Perf | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Universal service core | 7 | 5 | 7 | 4 | 4 | 5 | 5 | 5 | 10 | 6 | 4 | **62** |
| Telecommunications | · | 1 | · | 2 | 2 | 4 | · | · | · | 1 | · | **10** |
| Financial Services | · | 2 | 2 | · | 6 | 2 | 4 | · | 1 | · | · | **17** |
| Energy and Utilities | 3 | 1 | · | · | 4 | 3 | 4 | 1 | 1 | · | · | **17** |
| **Total** | **10** | **9** | **9** | **6** | **16** | **14** | **13** | **6** | **12** | **7** | **4** | **106** |

Domains: Prev contact drivers, demand and prevention · Self self-service and conversational ai · Acc access,
identification and routing · Res assisted service and first-contact resolution · Ful cases and back-office fulfilment
· Cmp complaints, redress and dispute resolution · Prot vulnerability, support needs and fraud protection · WFM
workforce planning and capacity · QA quality, recording, ai oversight and compliance · Asst knowledge, agent assist
and contact context · Perf feedback, service performance and cost to serve.

## How the 106 were chosen

Nine research lanes worked by function (horizontal method, contact and case foundations, self-service and AI agents,
EU consumer, privacy, AI, accessibility, recording and complaint-handling rules across industries, workforce, routing,
quality, knowledge, agent assist and cost to serve, resolution, complaints, verification, vulnerability, feedback and
contact prevention, telecommunications consumer customer service, financial services consumer customer service, and
energy and utilities household customer service). Primary sources came first: regulators and supervisors, standard
setters, company filings, enforcement records and official statistics. The lanes returned 142 use cases; merging
duplicates left 123.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 10 use cases per business type where the evidence supports it, at least 4 per domain, at most
16 in any business type and domain cell, and at most 70 cross-industry. Tier 1 scores 18 or more (4 use cases),
tier 2 from 16 to 17.5 (12), tier 3 below 16 (90). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 233 unique sources, 123 returned readable text,
109 refused automated access and 1 were dead.

| Research lane | Use cases | In top 106 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| energy-service | 17 | 17 | 33 | 14 | 19 | 0 |
| fs-service | 17 | 15 | 27 | 9 | 18 | 0 |
| operations-workforce | 18 | 15 | 29 | 19 | 10 | 0 |
| resolution-experience | 16 | 15 | 30 | 9 | 21 | 0 |
| service-method | 15 | 15 | 29 | 18 | 11 | 0 |
| service-regulation | 17 | 16 | 33 | 13 | 20 | 0 |
| telco-service | 17 | 12 | 20 | 11 | 9 | 0 |
| uc120-overlays | 10 | 7 | 13 | 7 | 6 | 0 |
| uc120-universal | 14 | 9 | 21 | 18 | 3 | 0 |

**Known limits.** Research lanes may share a web-search allowance or rate limit that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **30 data products declare 49 KPI metrics** that the use-case authors requested, added to the product definitions and regenerated, so every use-case metric is declared by its product:
  DP014 Field and Service Appointment Anchor (`home_service_visit_count`); DP031 Interaction Register (`unverified_third_party_contact_count`); DP032 Interaction Segments (`transferred_segment_count`, `transfers_per_interaction`, `segments_per_interaction`); DP038 Contact Access and Wait-Time Compliance Daily (`calls_on_non_compliant_tariff_days`); DP040 AI Agent Action Log (`rolled_back_action_count`); DP047 Case Register (`fault_case_total`, `fault_case_customer_total`, `fault_cases_per_customer`, `open_bereavement_case_count`, `open_cancellation_case_count`); DP048 Work Item Register (`completed_callback_count`); DP051 Third-Party Service Referrals (`priority_share_sent_count`, `unacknowledged_priority_share_count`); DP054 Switch and Move Service Exceptions (`final_bill_or_refund_out_of_rule_count`); DP055 Installation and Activation Journeys (`no_access_visit_share`); DP058 Telco Fault Resolution Ledger (`dispatches_per_fault_case`); DP060 Complaint Register (`network_quality_complaint_escalated_count`); DP061 ADR and Ombudsman Referrals (`case_fees_charged_eur`); DP067 Statutory Compensation Entitlements (`unpaid_entitlement_over_30d_count`, `late_reply_compensation_owed_eur`); DP068 Bill Shock Case Evidence (`goodwill_adjustment_eur`); DP071 Complaint Root Cause Monthly (`switching_complaint_volume`, `adr_referral_rate`); DP073 Verification Events (`attempts_per_verified_contact`); DP076 Contact Fraud Alerts (`scam_in_progress_blocked_count`, `unblocked_confirmed_fraud_alert_count`); DP099 Queue Interval Plan and Actuals (`scheduled_to_required_ratio`); DP101 Recording Register (`recordings_without_notice_count`); DP102 Card Payment Capture Events (`agent_keyed_capture_count`, `agent_keyed_capture_share`); DP105 Quality Evaluations (`unreviewed_automated_evaluation_count`); DP106 Transcript Sensitive Data Detection and Redaction Log (`unactioned_sensitive_span_count`); DP107 Conversation Analytics Results (`missed_statement_segment_count`); DP110 Recording and Transcript Access Fulfilment (`late_complaint_disclosure_count`, `not_found_disclosure_count`); DP113 Agent Assist Outputs (`summary_output_count`, `edited_summary_count`, `summary_edit_share`, `reply_draft_count`, `reply_draft_used_count`, `reply_draft_use_share`); DP121 Contact Driver Attribution (`model_attributed_contact_count`, `known_demand_share`); DP127 Service Experience Signals for CVM (`recovered_signal_customers`); DP132 Service AI Deployment Risk Register (`high_risk_agent_deployment_without_worker_notice_count`, `high_risk_deployment_without_oversight_count`); DP139 Service Regulatory Compliance Scorecard (`partner_rows_with_open_findings`).
- December 2026, integration review: 16 use cases added and 10 merged into a better home, three in this pack and seven in the Telecommunications, Financial Services and HR and Workforce packs ([`moved.json`](moved.json)); 46 value models narrowed so that no saving is counted twice; [`RELATED.md`](RELATED.md) names the neighbours that stay separate.

## Model gaps

63 of the 106 use cases name at least one dataset the model does not hold. 0 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 106 | Status | Backlog items |
|---|---|---|---:|---|---|
| G01 | Vertical ports and books of record the horizontal binds to | Books of record the anchors need are missing from the vertical packs: in Financial Services, calls and branch visits, adviser appointments, card and loan statements, outage impact and insurance masters; in Energy and Utilities, supplier market messages, platform and gas incidents and outage maps. In detail, Financial Services has no call or branch interaction product (only the chatbot log DP115), no adviser or branch appointment, no card or loan statement, no affected-customer list for service outages (DP576 holds incidents only), no published digital service status, no verification-of-payee result for standard SEPA transfers (DP178 holds it for instant payments only), no EU scam reimbursement claim (DP523 and DP557 follow the UK rules), no retail insurance policy, claim or insurance complaint master and no EU affordability source (DP121 is UK-scoped), and its customer, account, loan and portfolio masters (DP511, DP512, DP595, DP603) need current-view ports. Energy and Utilities has no supplier-side market-message read store, no supplier platform incident or gas supply-interruption product, no published outage map, no account-takeover fraud case and no consented priority-services share flow in its own register. The bindings mark each as a gap. | 21 | fix existing | – |
| G02 | Telco records still missing after the Telecommunications pack | Since 1 December 2026 the telco anchors bind to the Telecommunications pack (37 rows, contact-centre 1.0.1), so none is standard-only any more. One gap remains: no per-line impact of planned works, because telecom DP288 holds incidents only and the lines a DP276 window hits exist only in the gold DP307 worklist, so DP025 cannot bind them. Columns telecom still lacks leave fields empty or derived: the notice channel of a dunning step (DP141), the billing period end (DP130), trouble-ticket severity (DP263), data volume and call counts on out-of-bundle and roaming spend (DP116, DP121) and a customer value tier (DP002). | 13 | fix existing | – |
| G03 | Cost-to-serve sources beyond labour | No product holds technology, telephony or AI inference cost per contact, and FTE-month or resolved-case partner pricing units cannot be measured on the contact platform, so cost to serve covers labour and outsourcing only. | 6 | new | – |
| G04 | Energy support schemes and crisis interventions | Energy support-scheme entitlements and credits per account (crisis price brakes, vouchers, public interventions) have no product, so surge planning and bill queries see them only as driver events; budget-billing instalment changes reach the bill anchor (DP009) only as instalment demands. | 4 | new | – |
| G08 | Workforce identity, AI literacy and worker information | The HR source for agent pseudonyms (E&U DP261 Employee Register, FS DP581 Workforce Identity and Entitlement Register) has no anchor or crosswalk entry type. AI literacy measures (AI Act Article 4, as amended by Regulation (EU) 2026/1744) and worker information (Article 26(7)) are dated per deployment (DP132) and per rollout cohort (DP112), with no per-agent record. | 4 | new | – |
| G10 | Penalty exposure and model confidence | The service rule catalogue holds no penalty or fine exposure per rule, and AI impact results carry no confidence bounds, so value at stake and gains are point estimates. | 4 | new | – |
| G13 | Supplier-side outage demand and read links | A supplier desk has no network-outage demand product of its own, only public status notices, and the Energy and Utilities pack has no published outage map to bind them to. Case External Record Links has no meter-read link type, so read disputes reach a case through the bill. | 4 | new | – |
| G14 | Fraud holds outside a contact | No product holds the fraud engine's payment holds and releases made outside a contact (rule, reason, who released it), in any industry. Payment and Card Transaction Status (DP020) shows only that a bank payment is held for fraud review and its next status, and Contact Fraud Alerts covers interventions in a contact only. | 4 | new | – |
| G12 | Handover context content | The handover package (summary, intent, verification state) is referenced but its content and corrections are held only partly in Agent Assist Outputs. | 4 | partly in backlog | – |
| G07 | Corrective actions and audit findings | No register holds the corrective actions taken on complaint root causes or the findings of service audits (Spain's annual audit), so closure of a root cause cannot be proven. | 3 | new | – |
| G09 | Legal holds across recordings, cases and complaints | Litigation and regulator holds are modelled as actions on the recording retention ledger; a hold register spanning recordings, cases and complaints may be needed. | 3 | new | – |
| G15 | ADR entity reference | No product lists the notified out-of-court dispute (ADR) entities per member state and sector, so referrals carry a free code. | 3 | new | – |
| G16 | Operator role on third-party referrals | Third-Party Service Referrals (DP051) carry no operator role, so a group that runs both a supplier and a network operator must deploy them per legal entity to keep supplier referrals and network-side shares apart. Raised by cluster review R03. | 3 | new | – |
| G11 | MiFID and DORA evidence sources | MiFID face-to-face meeting minutes and approved-device records, the DORA subcontractor chain, the FS order channel (DP117 holds executions only) and the link from a trading account to its investment portfolio have no source product. | 3 | fix existing | – |
| G05 | Home energy devices: alerts, warranty and service cases | Device telemetry alerts, warranty records and home-services service cases have no Energy and Utilities product; the device holdings anchor and the alert products were retired to the backlog. | 1 | in backlog | – |
| G06 | Water per-premise interruption impact | DP224 holds water interruption events with property counts only, so per-household priority contact plans cannot be evaluated for water. | 1 | fix existing | – |

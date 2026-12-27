# Cyber Resilience: use-case research

Research date: 24 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
92 published in November 2026 and 12 added on 24 December 2026. Together they are the
**top 104** data and AI use cases for cyber resilience, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 25 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 18 gaps where the use cases need data the 175 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | GV | SC | ID | PR | DE | RS | RC | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Universal cyber resilience core | 8 | 5 | 14 | 14 | 5 | 8 | 5 | **59** |
| Telecommunications | · | 1 | 2 | 1 | 2 | 3 | · | **9** |
| Financial Services | 2 | 3 | 1 | 1 | · | 2 | 3 | **12** |
| Energy and Utilities | 2 | 1 | 4 | · | 3 | 2 | 2 | **14** |
| Health Care | 1 | 1 | 3 | · | · | 3 | 2 | **10** |
| **Total** | **13** | **11** | **24** | **16** | **10** | **18** | **12** | **104** |

Domains: GV govern: strategy, policy, risk and oversight · SC govern the supply chain: ict third parties and
concentration · ID identify: assets, services, vulnerabilities and exposure · PR protect: identity, access, data and
cryptography · DE detect: monitoring, threat intelligence and analysis · RS respond: incident handling, notification
and reporting · RC recover: restoration, continuity and resilience testing.

## How the 104 were chosen

Nine research lanes worked by function (horizontal method, asset and service foundations, data models of the security
platforms, EU cyber, resilience, product-security and breach rules across industries, assets, identity and access,
vulnerability and exposure, data security and cryptography, detection, threat intelligence, incident response and
reporting, backup, continuity and testing, ICT third-party and supply-chain risk, controls, ICT risk and governance,
telecommunications network and service security, financial services digital operational resilience under DORA, energy
and water operational technology security, and health care and medical device security). Primary sources came first:
regulators and supervisors, standard setters, company filings, enforcement records and official statistics. The lanes
returned 150 use cases; merging duplicates left 129.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 9 use cases per business type where the evidence supports it, at least 4 per domain, at most
25 in any business type and domain cell, and at most 85 cross-industry. Tier 1 scores 18 or more (9 use cases),
tier 2 from 16 to 17.5 (18), tier 3 below 16 (77). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 227 unique sources, 174 returned readable text,
53 refused automated access and 0 were dead.

| Research lane | Use cases | In top 104 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| cyber-method | 17 | 12 | 28 | 25 | 3 | 0 |
| cyber-regulation | 16 | 13 | 26 | 25 | 1 | 0 |
| detect-respond-recover | 17 | 13 | 26 | 20 | 6 | 0 |
| energy-cyber | 17 | 15 | 26 | 14 | 12 | 0 |
| fs-cyber | 16 | 15 | 23 | 15 | 8 | 0 |
| health-cyber | 14 | 12 | 21 | 14 | 7 | 0 |
| identify-protect | 18 | 18 | 33 | 28 | 5 | 0 |
| supply-chain-governance | 16 | 12 | 28 | 25 | 3 | 0 |
| telco-cyber | 16 | 12 | 33 | 24 | 9 | 0 |

**Known limits.** Research lanes may share a web-search allowance or rate limit that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **Eleven data products declare 18 KPI metrics** that the use-case authors requested, added to the product definitions and regenerated, so every use-case metric is declared by its product:
  DP019 Operational Asset Security Profile (`unattested_release_asset_count`, `unattested_release_asset_share`, `attested_profile_asset_count`, `attested_profile_asset_share`, `unmapped_operational_asset_count`); DP023 Reconciled ICT Asset Snapshot (`unrated_in_service_asset_count`); DP038 Vulnerability Finding (`undecided_operational_finding_count`); DP092 Incident Cost and Loss (`booked_gross_cost`, `booked_cost_share`); DP093 Incident Regime Classification (`dora_major_classified_after_24h_count`, `under_assessment_run_count`); DP104 Incident Response Performance (`median_detect_min_critical_high`); DP112 Business Service Availability Daily (`critical_service_days_over_30_minutes`); DP124 Supplier Product Security Attestation (`medical_device_without_sbom_count`); DP126 Supplier Security and Change Notification (`triaged_within_day_notice_count`, `triaged_within_day_notice_share`); DP139 Regime Designation Register (`dora_profile_incomplete_count`); DP140 Assurance Finding and Remediation Register (`unvalidated_closure_count`).
- December 2026, integration review: 12 use cases added and 8 merged into a better home, four in this pack and four in the Telecommunications and Health Care packs ([`moved.json`](moved.json)); 18 value models corrected so that no saving is counted twice; [`RELATED.md`](RELATED.md) names the neighbours that stay separate.

## Model gaps

32 of the 104 use cases name at least one dataset the model does not hold. 0 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 104 | Status | Backlog items |
|---|---|---|---:|---|---|
| G01 | Vertical books of record the anchors need | The anchors read books of record some verticals do not yet hold. Financial Services has no procurement vendor master, no HR worker master, no data-centre or ICT facility register and no daily per-service usage aggregate (its anchors would otherwise read raw payment messages). Health Care (in build) has no HR master, no service catalogue, no care-relationship product for record-access legitimacy and no anchor on device maintenance work orders (DP364), so device patch history is not readable. Energy and Utilities has no gas distribution supply-interruption product, no safety instrumented system register and no water treatment setpoints or safe bands (DP225 holds readings). Telecommunications network elements, services, topology, alarms (with the ITU-T X.736 security alarm types) and roaming partners now bind to the Telecommunications pack (cyber-resilience 1.0.2, 1 December 2026); the telco gap left is the per-element operational asset detail the anchors note in bindings.yaml. Shipping and Logistics (bound 14 December 2026, cyber-resilience 1.0.3) has no procurement vendor master, no Article 30 record, no works windows on shipboard OT systems, no outage register for a terminal or parcel network as a whole, no register of its parcel delivery services and no access log of crew records. The bindings mark each as a gap or standard-only. | 9 | new | – |
| G08 | Provider service-level performance | Provider SLA reports and provider-caused outage hours (IR 2024/2690 Annex point 5.1.7(a); FS DP407 outage hours) have no product; incidents with a provider cause are the only measure. | 3 | new | – |
| G02 | National incident thresholds per member state | The Incident Significance Criterion Reference holds each regime's criteria, but the national telecom thresholds (users, duration, user-hours per service and member state) and other national sectoral thresholds were not researched at primary text; their rows stay empty until each competent authority's text is read. | 2 | new | – |
| G03 | Affected customers behind a notification | Communications to recipients (NIS2 Art 23(1) and (2), GDPR Art 34, DORA Art 19(3), CRA user information) need the affected customers, which the industry packs hold; this pack keeps counts only. A Customer Anchor read through a horizontal link to cvm-marketing DP011 or contact-centre DP008 would close it. | 2 | new | – |
| G07 | Device custody and return at termination | No product holds the custody record of issued devices and their return or wipe when a worker leaves (IR 2024/2690 Annex point 12.5); the ICT Asset Inventory carries the assigned worker only. | 2 | new | – |
| G10 | TLPT scope detail and oversight follow-up | TLPT scope items (functions, systems, flags) are held as counts only; a restricted scope product may be needed for joint and pooled tests. Authority follow-up of Lead Overseer recommendations per financial entity has no source product. | 2 | new | – |
| G11 | Hospital building and facility technology | Building and facility systems in hospitals (medical gases, theatre HVAC, nurse call), which the CRA rather than the MDR covers, have no health source product; the Industry Operational Asset Anchor needs a building-system binding when the health pack adds one. | 2 | new | – |
| G14 | Role-based training for privileged staff | Awareness and phishing results are held per cohort by design; role-based training completion for privileged and OT staff (NIS2 Art 21(2)(g), DORA Art 13(6)) is not modelled per role. | 2 | new | – |
| G17 | CER critical-entity risk assessment | No product holds the critical-entity risk assessment the CER Directive requires (Directive (EU) 2022/2557 Art 12(1) and (2)): within nine months of the Art 6(3) notification, whenever necessary after that and at least every four years, an all-hazards assessment (natural and man-made, cross-sectoral and cross-border, accidents, disasters, public health emergencies and hybrid threats) of what could disrupt each essential service. The Regime Designation Register holds the notification date and the ICT risk register holds cyber risks only; an all-hazards assessment record per critical entity and essential service, with its due and completed dates, is needed. | 2 | new | – |
| G18 | Register of information: why a service is hard to substitute | The ICT Service Arrangement Line holds substitutability (B_07.01.0050), reintegration possibility (B_07.01.0090) and the impact of discontinuing the service (B_07.01.0100) of Implementing Regulation (EU) 2024/2956, but not the reason a provider is not substitutable or highly complex to substitute (B_07.01.0060: lack of real alternatives, migration difficulty, or both), which the template makes mandatory for those two values; the product is at its 16-column limit, so the DORA return leaves that data point to be filled at source until a v1.1 product or column holds it. | 2 | new | – |
| G05 | Security certificates relied on | EUCC and other cybersecurity certificates the organisation holds or relies on (certificate-holder duties under Implementing Regulation (EU) 2024/482) have no register; Supplier Product Security Attestation holds scheme values only. | 1 | new | – |
| G06 | Isolated recovery and directory recovery | Isolated (clean-room) recovery environments and identity-store recovery capability have no product; recoverability is inferred from restore test results and backup coverage only. | 1 | new | – |
| G09 | Vendor-declared cryptography in firmware | Cryptographic discovery inside OT, medical-device and network-element firmware depends on vendor declarations (a cryptographic bill of materials or security information); no product holds vendor-declared cryptography per equipment model. | 1 | new | – |
| G12 | Conduit rule sets | Allowed flows per conduit (firewall and data-diode rule sets) are not modelled beyond permitted protocols; rule detail stays in the security tools as restricted data. | 1 | new | – |
| G13 | Spend per business service | The Security and Resilience Spend Ledger holds spend per legal entity and CSF function; spend per business service, which a cost-of-resilience view per service would need, is not modelled. | 1 | new | – |
| G15 | Secure development lifecycle evidence | Application security findings are held, but secure-development lifecycle evidence per product release (CRA Annex I) is not. | 1 | new | – |
| G16 | Interconnect and submarine route data | Roaming and interconnect partners and agreements now come from the Telecommunications pack (DP367 Partner Agreement Register, DP370 Partner Network Register) and route diversity from its DP256 Shared Risk Group Membership (release 2); global title ranges, Diameter realms and submarine-cable and duct-level route data still sit outside every pack. | 1 | new | – |
| G04 | AI system security | AI Act Art 15 accuracy, robustness and cybersecurity of high-risk AI systems (from 2 December 2027, after Regulation (EU) 2026/1744) needs an AI system anchor (FS DP569, E&U DP319, contact-centre DP132) and a security assessment product; neither is in this version. | 0 | new | – |

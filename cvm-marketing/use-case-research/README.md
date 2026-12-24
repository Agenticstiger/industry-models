# Customer Value Management and Marketing: use-case research

Research date: 24 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
85 published in November and December 2026 and 13 added on 24 December 2026. Together they are the
**top 98** data and AI use cases for customer value management and marketing, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 26 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 22 gaps where the use cases need data the 162 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | Data | Acq | Onb | Grow | Ret | Loy | Price | CX | Eff | Chan | Trust | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Universal B2C core | 5 | 3 | 2 | 5 | 5 | 3 | 4 | 6 | 9 | 5 | 13 | **60** |
| Telecommunications | · | 1 | 1 | 3 | 3 | 1 | 1 | · | · | · | 1 | **11** |
| Financial Services | 1 | 1 | 2 | 4 | 1 | · | 1 | · | 1 | · | 3 | **14** |
| Energy and Utilities | · | 1 | · | 2 | 3 | 2 | 1 | 2 | · | · | 2 | **13** |
| **Total** | **6** | **6** | **5** | **14** | **12** | **6** | **7** | **8** | **10** | **5** | **19** | **98** |

Domains: Data identity and customer data foundations · Acq acquisition and prospecting · Onb onboarding and activation
· Grow cross-sell, upsell and next best action · Ret retention, churn and win-back · Loy loyalty and engagement ·
Price pricing, offers and promotions · CX customer experience and service-to-sales · Eff marketing effectiveness,
measurement and customer value · Chan content, channels and contact policy · Trust trust, consent and fair treatment.

## How the 98 were chosen

Seven research lanes worked by function (horizontal modelling method, identity, profile and data foundations, EU
consumer, privacy, AI and fair-marketing regulation across industries, acquisition, paid media, measurement and
content, lifecycle CVM: onboarding, next best action, retention, loyalty, pricing and experience, telecommunications
consumer CVM and marketing, financial services consumer CVM and marketing, and energy and utilities household CVM and
marketing). Primary sources came first: regulators and supervisors, standard setters, company filings, enforcement
records and official statistics. The lanes returned 142 use cases; merging duplicates left 124.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 10 use cases per business type where the evidence supports it, at least 4 per domain, at most
20 in any business type and domain cell, and at most 80 cross-industry. Tier 1 scores 18 or more (6 use cases),
tier 2 from 16 to 17.5 (16), tier 3 below 16 (76). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 241 unique sources, 160 returned readable text,
79 refused automated access and 2 were dead.

| Research lane | Use cases | In top 98 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| acquisition-media | 17 | 14 | 41 | 30 | 11 | 0 |
| curation-1-1 | 1 | 0 | 1 | 1 | 0 | 0 |
| energy-cvm | 16 | 14 | 21 | 18 | 3 | 0 |
| fs-cvm | 16 | 14 | 35 | 24 | 9 | 2 |
| horizontal-method | 16 | 12 | 28 | 24 | 4 | 0 |
| lifecycle-cvm | 18 | 17 | 36 | 28 | 8 | 0 |
| telco-cvm | 17 | 13 | 21 | 12 | 9 | 0 |
| trust-regulation | 18 | 17 | 35 | 26 | 9 | 0 |

**Known limits.** Research lanes may share a web-search allowance or rate limit that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **Thirteen data products declare 18 KPI metrics** that the use-case authors requested, added to the product definitions and regenerated, so every use-case metric is declared by its product:
  DP009 Complaint Anchor (`network_quality_complaint_count`, `billing_complaint_count`, `credit_decision_complaint_count`); DP021 Order and Holding Change Events Anchor (`fulfilled_upgrade_count`); DP025 Product Holding Anchor (`active_dynamic_energy_holding_count`); DP042 Consent and Preference Ledger (`current_soft_opt_in_permitted_count`); DP086 Contract End and Renewal Cases (`switched_away_case_count`); DP087 Early-Warning Support Triggers (`external_referral_trigger_count`); DP088 Offer Eligibility Results (`protected_but_eligible_count`, `holding_rule_failed_count`); DP089 Price and Discount Ledger (`renewal_above_new_customer_price_count`); DP092 Automated Decision Explanation Record (`unanswered_explanation_request_count`, `unanswered_explanation_request_count`); DP117 Loyalty Points Liability (`unreconciled_contract_liability_eur`); DP125 Experiment Assignments (`exposed_holdout_unit_count`, `exposed_control_unit_count`); DP152 Record of Marketing Processing Activities (`network_data_activity_without_consent_count`); DP158 Audience Activation Compliance Check (`external_activation_without_agreement_count`).
- December 2026, integration review: 13 use cases added and 10 merged into a better home, three in this pack and seven in the Telecommunications, Financial Services and Contact Centre and Service packs ([`moved.json`](moved.json)); 60 value models moved from revenue to margin, or narrowed so that no saving is counted twice; [`RELATED.md`](RELATED.md) names the neighbours that stay separate.

## Model gaps

47 of the 98 use cases name at least one dataset the model does not hold. 0 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 98 | Status | Backlog items |
|---|---|---|---:|---|---|
| G01 | Vertical ports and masters the horizontal binds to | The Financial Services pack lacks current-view ports on DP512, DP511, DP595 and DP603, a product-governance target-market master, a retail insurance policy master and an assisted-interaction (call and branch) product; its person_id means a party-person. The Energy and Utilities pack has no home-services sales or finance product. The horizontal holds stand-ins (target market register, insurance demands and needs) and marks those bindings as gaps in bindings.yaml. Found while authoring: FS DP107 holds loan submissions only (no approval or payout), and there is no FS insurance policy master for insurance holdings. The FS pack also lacks a bank-as-AISP record, a MiFID client-category master (DP599 should carry client_category_code, now only in gold DP598), an appropriateness or insurance-based investment product record, a promotional-rate end date on deposits, a client link on DP603 for investment holdings, an outbound payment-account switch record (DP125 holds inbound CASS switches only) and an origination event for current-account, savings and card openings (R01, R07). FS DP025 holds legacy email, SMS and voice opt-ins that must migrate into the Consent and Preference Event Log at binding. | 10 | fix existing | – |
| G06 | Energy retail signals not yet modelled | Gas network phase-out areas, the allocation of portfolio hedge cost to contracts, consented interval reads for demand-response baselines, energy community membership and installer capacity for home energy services. From R08: E&U DP034 has no time-band split of daily consumption (peak-window import, overnight minimum), so dynamic-tariff fit and peak-window features cannot return to Smart Meter Consumption Insight Features; E&U DP177 lacks the production country a guarantee of origin carries; E&U DP233 lacks the ownership basis of a device (sold, leased or subscription); and no reference holds heating degree days by area, so consumption features cannot be weather-normalised. | 7 | partly in backlog | – |
| G14 | Customer text feeds | No product carries complaint narratives, chat or call transcripts or AI assistant conversation text: the Complaint Anchor, the Assisted Interaction Anchor and the AI Assistant Conversation Log are thin by design, so Verbatim Feedback Analysis reads survey comments and published reviews only. A restricted, redacted transcript feed (a new bronze product) would let it cover complaints and conversations (R03). | 4 | new | – |
| G18 | Paid campaign audiences and partner evidence | No bridge records which audiences each paid campaign used (Paid Media Campaign Register to Audience Register), which DSA advertising transparency and the activation evidence need; there is also no partner-click landing record for matching click references and no partner-claim fraud signal for commission validation (R04). | 4 | new | – |
| G02 | Telco vertical book of record | The Telecommunications pack (live 1 December 2026) is the telco book of record: since CVM 1.1.3 every telco anchor row is bound (28 rows: telecom products of releases R1 and R2, and contact-centre DP031 and DP060 for calls, chats and complaints) and none is standard-only, and device trade-in quotes and grading (telecom DP439, DP432), network incidents by area and time (DP271, DP288, DP289) and porting operator codes (DP075 with DP359) now have products. Still open: no telecom product records the lines a household holds with other operators; telecom DP002 holds no value tier, so customer_segment_band is UNSEGMENTED for telco; DP082 holds no monthly value, partner engagement date, data-sharing basis or zero-rated flag for partner entitlements; DP154 holds no maximum APR; and DP285 and DP113 carry no traffic-data consent flag, so the binding reads the consent from telecom DP021. | 3 | new | – |
| G13 | Cost data for customer margin | No product supplies per-customer direct cost, cost to serve (contact handling, field visits, printing), cost of risk, device subsidy or non-billed reward cost, so Customer Value Margin Monthly, the CVM value ledger, channel payback and CLV are revenue-based until a cost allocation product exists (finance or each vertical). | 3 | new | – |
| G19 | Regulated notice rule reference | No governed reference holds the minimum notice period and content rule per notice rule and country: the Regulated Notice Evidence Ledger takes its due dates from a notice-period seed in its dbt project, not from a versioned product compliance owns (R02). | 3 | new | – |
| G20 | Bill payment and session-to-order links | No bill payment anchor exists, so Onboarding and Activation Milestones has no first-bill-paid milestone, and no key links a web or app session to the order it produced, so Digital Funnel Conversion Daily counts completed steps, not orders (R02). | 3 | new | – |
| G17 | Sub-national geography | No product carries a sub-national geography for customers, premises or sales: the holding and switching anchors hold no premise area, postal contact points are hashed before an area is kept and orders carry no region. Regional mix models and geo tests therefore run on countries, and Home Move Retention Cases cannot tell the region of the new address. Fix: a geo_area_id (NUTS 3 or postcode area, fk Geography Reference) on the order, holding or customer anchor, and a coarse area kept on postal contact points before hashing (R01, R02, R05). | 3 | fix existing | – |
| G03 | Organic search and competitor share of voice | No product holds query-level organic search impressions and clicks, or competitor share of voice (for example from the ad repositories the DSA requires), which brand-search tests and the mix model need. | 2 | new | – |
| G04 | Ad verification feeds | Invalid-traffic, ad-fraud and brand-safety verification results per campaign and day have no product; spend reconciliation cannot net out invalid impressions. Also missing: media invoice lines and a partner commission rate card (R04). | 2 | new | – |
| G09 | Audience and segment composition | Audiences built from several segments and segments using several traits are held as one primary reference; a composition bridge would let the activation check see every trait an audience used. Reviewers asked for a Segment Trait Usage bridge (which traits each segment version uses) so the activation check can prove no protection-only trait reached an audience. | 2 | new | – |
| G12 | Offer and retention budgets | Offer cost envelopes approved by finance per campaign or journey (beyond media plans) are not modelled, so the value ledger cannot compare realised offer cost with the approved budget. | 2 | new | – |
| G16 | Book-of-record identity evidence | Identity Graph customer links need the book of record's match evidence, yet no anchor pairs a customer_id with a contact point, by design. A bronze identity-link evidence feed from the customer data platform, or hashed customer contacts (email and phone SHA-256) on the Customer Anchor, would make every deterministic CUSTOMER_ID link reproducible (R01). | 2 | fix existing | – |
| G05 | Influencer and creator communications | No product records paid creator content, its commercial disclosure and the brand's link to it (UCPD, DSA advertising transparency, the Digital Fairness Act proposal, ESMA guidance on finfluencers). Financial Promotion Approval Register covers an influencer's approved financial promotion and Partner-Reported Sale names the sub-publisher behind a partner sale, but neither holds each creator post and its disclosure label. | 1 | new | – |
| G07 | Bank-only records for protection and value | The bank holds no financial-difficulty early-detection record of its own (Consumer Credit Directive Article 36(2) early detection and Article 35 forbearance) beyond the vulnerability flag and delinquency, so Early-Warning Support Triggers derive income-drop triggers from aggregated cash flow. Per-customer insurance commission and investment fee income, and personalised insurance renewal pricing, are not modelled. | 1 | new | – |
| G08 | Identity match ruleset register | Identity Graph carries match rules as codes; a governed register of match rules (thresholds, namespace priority, graph size caps) with versions and approvals is not modelled. | 1 | new | – |
| G10 | Agentic commerce | No product identifies sessions, orders or cancellations initiated by an AI agent acting for a consumer, which the Digital Fairness Act proposal and fraud controls will need. | 1 | new | – |
| G15 | General-ledger extract | No general-ledger balance extract exists, so Loyalty Points Liability reconciles the points ledger to the platform-reported balances, not to the books; a finance reconciliation needs a GL extract product (R03). | 1 | new | – |
| G21 | Insurer partner statement | No insurer statement product holds premium, commission and claims per policy or offering, so Insurance Attach and Value Monitor lands the insurer's feed itself; this extends G01 and G07 (R05). | 1 | new | – |
| G22 | Outbound share log and connected-device product data | No product logs each outbound share (an audience upload, conversion feed, clean-room input or partner file) against the agreement that covers it, so the activation check (DP158) and the clean-room ledger (DP108) stand in for audience uploads and clean-room runs only. No product holds the product data of the connected devices the energy business supplies or controls (DP016 holds the devices, not their data), which Data Act Article 4(13) and (14) limit (found in the 1.1.0 curation). | 1 | new | – |
| G11 | Accessibility conformance per content asset | The European Accessibility Act needs conformance (EN 301 549) per asset; the content register has no accessibility columns and the interface review covers journeys only. | 1 | fix existing | – |

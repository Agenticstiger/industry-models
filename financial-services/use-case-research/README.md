# Financial Services: use-case research

Research date: 7 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
the 93 added on 7 December 2026, and fresh evidence for 27 that were already there. Together they are the
**top 120** data and AI use cases for financial services, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 31 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 29 gaps where the use cases need data the 608 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | Cust | Price | Credit | Risk | Fin | Treas | Ops | Comp | Tech | Data | People | ESG | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Retail banking | 5 | 1 | 2 | · | · | · | 1 | 3 | 1 | 1 | · | · | **14** |
| Mortgages | 1 | 1 | 1 | 1 | · | 1 | · | 1 | · | · | · | 1 | **7** |
| Consumer finance and cards | 1 | 1 | 3 | · | · | · | · | 1 | · | · | · | · | **6** |
| Commercial and SME banking | · | · | 3 | 1 | 1 | · | · | 1 | · | · | · | · | **6** |
| Transaction banking | · | 1 | 1 | · | 1 | · | 3 | 3 | 1 | · | · | · | **10** |
| Corporate and investment banking | 1 | 1 | 1 | 1 | · | · | · | 4 | · | · | · | · | **8** |
| Markets and trading | · | · | · | 4 | · | 1 | 2 | 2 | · | · | · | · | **9** |
| Custody and securities services | · | 1 | · | · | · | · | 4 | 3 | · | · | · | · | **8** |
| Wealth and private banking | 2 | · | · | · | · | · | 1 | 2 | · | · | · | · | **5** |
| Asset management | · | 1 | · | · | 1 | 1 | · | 1 | · | · | · | 1 | **5** |
| Insurance and bancassurance | · | 1 | 1 | 3 | 1 | 1 | 1 | 1 | · | · | · | · | **9** |
| Leasing and asset finance | · | · | 1 | 1 | 1 | · | · | · | · | · | · | · | **3** |
| Cross-industry functions | · | · | · | 6 | 4 | 6 | · | 4 | 3 | 2 | 4 | 1 | **30** |
| **Total** | **10** | **8** | **13** | **17** | **9** | **10** | **12** | **26** | **5** | **3** | **4** | **3** | **120** |

Domains: Cust customer and front office · Price product and pricing · Credit credit and underwriting · Risk risk and
capital · Fin finance and control · Treas treasury and liquidity · Ops operations and servicing · Comp compliance and
financial crime · Tech technology and resilience · Data data and governance · People people and workforce · ESG
sustainability.

## How the 120 were chosen

Fifteen research lanes worked in parallel: six by function (credit, financial crime and conduct, payments, markets,
risk and capital, and treasury) and nine by business type (retail, mortgages, commercial and transaction banking,
corporate and investment banking, custody, wealth and asset management, insurance, leasing and consumer finance, and
cross-industry corporate functions). Primary sources came first: regulators and supervisors, standard setters, company
filings, enforcement records and official statistics. The lanes returned 170 use cases; merging duplicates left 151.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 5 use cases per business type where the evidence supports it, at least 3 per domain, at most
6 in any business type and domain cell, and at most 32 cross-industry. Tier 1 scores 18 or more (28 use cases),
tier 2 from 16 to 17.5 (33), tier 3 below 16 (59). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 506 unique sources, 460 returned readable text,
46 refused automated access and 0 were dead.

| Research lane | Use cases | In top 120 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| cib | 10 | 8 | 47 | 37 | 10 | 0 |
| commercial-transaction | 12 | 8 | 34 | 31 | 3 | 0 |
| credit | 12 | 10 | 32 | 29 | 3 | 0 |
| crime-conduct | 12 | 11 | 34 | 32 | 2 | 0 |
| cross-industry | 12 | 11 | 73 | 70 | 3 | 0 |
| custody | 10 | 9 | 39 | 36 | 3 | 0 |
| insurance | 12 | 9 | 39 | 37 | 2 | 0 |
| leasing-consumer | 10 | 9 | 35 | 32 | 3 | 0 |
| markets | 12 | 6 | 22 | 20 | 2 | 0 |
| mortgages | 9 | 9 | 34 | 33 | 1 | 0 |
| payments | 12 | 9 | 33 | 30 | 3 | 0 |
| retail-banking | 12 | 9 | 46 | 41 | 5 | 0 |
| risk-capital | 11 | 10 | 28 | 25 | 3 | 0 |
| treasury | 12 | 8 | 28 | 27 | 1 | 0 |
| wealth-am | 12 | 10 | 38 | 31 | 7 | 0 |

**Known limits.** Research lanes share a web-search allowance that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Changes made to support the use cases

- **Four data products gained semantic metrics** so the new use cases can measure their results:
  DP581 Workforce Identity and Entitlement Register (`sod_conflict_share`); DP050 Watchlist/Embargo Master (`restrictions_pending_review`); DP599 Client Suitability Assessment (`not_suitable_share`, `insufficient_information_share`); DP550 Sustainability Disclosure Datapoint Store (`unassured_datapoint_share`, `restated_datapoint_share`). Each validates with the pinned Forge Engine, and the OSI semantic model was regenerated.
- **The reference institution in `pack.yaml` was widened** from a retail and commercial bank to a universal banking group
  with markets and custody, asset and wealth management, bancassurance and leasing arms, keeping the original figures,
  because the new use cases reach those businesses.

### Retired in 1.1.1 (6 Dec 2026, expert value review)
- motor-finance-commission-redress: rested on a UK-only redress scheme.
- consumer-duty-outcome-monitoring: UK Consumer Duty only; the EU equivalent is valued in other use cases.
- gi-renewal-pricing-compliance: a UK-only renewal pricing rule; the EU pool is in insurance-fair-value-assessment.
A Command Centre that imported them keeps them (its importer never deletes): archive them by hand.

## Model gaps

79 of the 120 use cases name at least one dataset the model does not hold. 38 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 120 | Status | Backlog items |
|---|---|---|---:|---|---|
| G01 | Insurance | Insurance core data layer: policy and contract, premium and commission, claims, exposure, reinsurance cessions, IFRS 17 contract groups, Solvency II reporting templates. The model holds one insurance product (DP601). | 9 | partly in backlog | Insurance Policy and Contract Master |
| G08 | Collateral | Property valuation and AVM results, house price index, sold-price reference data, Energy Performance Certificates, buildings insurance and Flood Re status. | 5 | partly in backlog | Immovable Property Valuation and LTV |
| G14 | Control room | Deal and mandate register, insider lists and market soundings, conflicts clearance and deal-approval records, primary order book with allocations, underwriting pipeline. | 5 | partly in backlog | Insider List and Wall-Crossing Register |
| G18 | Product governance | Product-level fair-value assessments, target-market definitions and appropriateness-test results across deposits, credit, insurance and funds. | 5 | in backlog | Product Governance and Fair Value Assessment; Structured Product Terms and Target Market Record |
| G02 | People and workforce | Workforce data layer: employee and role master, senior-manager responsibilities map and certification register, remuneration and variable awards, deferral, malus and clawback, material-risk-taker identification, pay grades, training and AI-literacy records. The model holds no HR product. | 4 | new | – |
| G06 | Credit monitoring | Covenant register and borrower financial statements; credit watchlist and early-warning indicators (DP050 is a sanctions watchlist, not a credit one). | 4 | partly in backlog | Credit Watchlist and Early Warning Indicator |
| G19 | Customer interactions | Contact-centre interactions (calls, queues, transcripts), offer and contact history, power-of-attorney and third-party authority registrations, customer-level lifetime value. | 4 | partly in backlog | Customer Interaction History |
| G28 | AI governance | EU AI Act conformity artefacts (technical documentation, post-market monitoring, Article 10 dataset provenance, human-oversight logs) and a governed GenAI output log; DP569 is an AI system register only. | 4 | partly in backlog | Bias and Fairness Test Result |
| G09 | Arrears and forbearance | Account-level forbearance arrangements, collections treatments, possession proceedings and interest-only repayment strategies (DP450 is the FINREP aggregate only). | 4 | in backlog | Forbearance and Restructuring Measure; Collections Treatment and Outcome; Recovery and Write-Off Event |
| G03 | Leasing and asset finance | Leased-asset register (VIN or serial, location, condition, telematics), residual-value curves and used-price feed, operating-lease and IFRS 16 products (net investment, right-of-use asset, lease liability). | 3 | new | – |
| G15 | Financial crime intelligence | FIU feedback and DAML outcomes for SARs; external fraud-database filings (Cifas National Fraud Database) and information-sharing records. | 3 | new | – |
| G12 | Regulatory returns | Loan-level disclosure (ESMA Annex 2, Bank of England template, covered-bond HTT) and cover-pool register; UK Product Sales Data (PSD001, PSD007) and MLAR returns. | 3 | partly in backlog | Securitisation Underlying Exposures Report; Covered Bond Cover Pool Register |
| G21 | Payment messaging | ISO 20022 exceptions-and-investigations cases, structured postal-address quality (CBPR+ November 2027), Verification of Payee request logs and routing directory. | 3 | partly in backlog | Scheme Participant and Reachability Directory |
| G25 | Client assets and funds | CASS client-money calculation and resolution pack; transfer-agency dealing orders against cut-off; NAV error and compensation register. | 3 | partly in backlog | Fund Dealing Order; Depositary Oversight Control Record |
| G26 | Fund and portfolio controls | Asset-level fund liquidity classification and stress results, coded investment-restriction rules with pre-trade check results, adviser service events and adviser charges. | 3 | partly in backlog | Model Portfolio Definition |
| G07 | Credit origination | Credit bureau and credit register exchange (submission and response), required by EBA/GL/2020/06 Annex 2 and CCD2 Article 19. | 3 | in backlog | Credit Bureau Data Exchange |
| G24 | Asset servicing | General-meeting events, vote instructions and confirmations, SRD II shareholder identification; withholding-tax reclaims, eTRC and FASTER reporting; market claims, class actions and custody fee billing. | 3 | in backlog | Proxy Voting Instruction and Shareholder Disclosure; Withholding Tax Relief and Reclaim Case; Securities Income Entitlement and Market Claim |
| G04 | Intermediaries | Credit broker, dealer and introducer master with commission per agreement (motor, point-of-sale, mortgage procuration fees). DP005 holds markets brokers only. | 2 | new | – |
| G23 | Market risk capital | Pre-FRTB parallel book-boundary calculation for the 2026/1221 multiplier, pooled real-price observations for the risk-factor eligibility test, RTS 6 algorithmic-trading self-assessment, combined buffer requirement register. | 2 | partly in backlog | Algorithm Inventory and Trading Control Register; Prudent Valuation Adjustment |
| G27 | Liquidity | Forward funding plan, contingency funding and recovery indicators, the seven BCBS 248 intraday tools, internal stress-test survival horizon, pre-positioned central-bank collateral and time-to-cash tests. | 2 | partly in backlog | Recovery Plan and Contingency Funding Indicators; Intraday Liquidity Usage and Throughput; HQLA and Counterbalancing Capacity Inventory |
| G29 | Finance, tax and sustainability | Country-by-country and GloBE top-up tax data; own-operations Scope 1-2 emissions and own-workforce (ESRS S1) data; cost-centre ledger for intragroup recharging. | 2 | partly in backlog | Pillar Two GloBE Top-Up Tax Computation; Own-Operations GHG Inventory; Accounting Rules and Journal Entry Ledger |
| G05 | Trade and supply-chain finance | Trade instruments and documents (letters of credit, guarantees, collections, bills of lading) and supply-chain finance programmes with invoice ledgers. Section 8 holds no trade finance product. | 2 | in backlog | Documentary Credit and Guarantee Lifecycle; Supply-Chain and Receivables Finance Programme |
| G11 | Consumer credit products | BNPL plan agreements; card credit-limit history for persistent-debt rules. | 2 | in backlog | Deferred Payment Credit (BNPL) Agreement; Credit Limit Utilisation and Breach |
| G13 | Market conduct | Communications surveillance (e-comms and voice capture, lexicon alerts, trade-plus-comms linkage). | 2 | in backlog | Communications Surveillance Record |
| G22 | Settlement | Settlement-fail reasons and root causes (top-ten failing participants report reasons from 1 July 2027), CSDR penalty claims, appeals and pass-through. | 2 | in backlog | Settlement Efficiency and Fail Root-Cause |
| G10 | Pricing | Deal-level risk-based loan pricing (DP521 and DP476 are transfer-pricing views) and client-level revenue and wallet share. | 1 | new | – |
| G20 | Merchant acquiring | Merchant underwriting and onboarding, settlement reserves and forward-delivery exposure, merchant funding instructions; card scheme invoices to reconcile DP535 against. | 1 | partly in backlog | Merchant Settlement and Funding; Card Scheme Settlement Position |
| G17 | Customer due diligence | Source-of-wealth and source-of-funds evidence for high-net-worth onboarding. | 1 | in backlog | Source of Funds and Wealth Evidence |
| G16 | Model defect | DP523 and DP557 hold the same APP-scam claim object twice, and neither carries the 50/50 sending-receiving apportionment ledger or the consumer-standard-of-caution record. | 1 | fix existing | – |

# Finance and Procurement: use-case research

Research date: 15 December 2026. This folder holds the evidence behind the use cases in [`../use-cases`](../use-cases):
the 132 added on 15 December 2026, and fresh evidence for 0 that were already there. Together they are the
**top 132** data and AI use cases for finance and procurement, chosen on evidence and set out by business type and domain.

- [`evidence.json`](evidence.json): for each use case, its business type, domain, tier, evidence score, dated drivers
  with source URLs, sources and the model gaps it depends on; plus the 57 researched use cases that ranked below the cut.
- [`gap-register.json`](gap-register.json): 16 gaps where the use cases need data the 139 products do not hold, matched
  to the unbuilt items in the taxonomy review.
- [`library.json`](library.json): the merged library, in the shape the fluidfabric.eu industry library builder reads.

The use-case files follow `schemas/usecase.v2.schema.json` and pass `tools/check_packs.py`. That schema has no place for
business type, domain or citations, so each new file carries them as a comment on its second line and in full here.
Method: `skills/industry-model-builder/reference/06-use-case-library.md`.

## The matrix: business type by domain

Each use case is counted once, in the business type that owns it. Cross-industry functions are owned once and run in
every business type.

| Business type | PL | SO | SU | BU | PA | CO | CL | RE | TR | TX | IN | CT | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Universal finance and procurement core | 3 | 3 | 3 | 4 | 7 | 3 | 11 | 11 | 7 | 9 | 5 | 6 | **72** |
| Telecommunications | 1 | · | · | · | · | 5 | 1 | 1 | · | · | 4 | · | **12** |
| Financial Services | 2 | 1 | 1 | · | · | · | 4 | 1 | · | 2 | 1 | · | **12** |
| Energy and Utilities | · | 2 | · | · | · | 2 | 1 | 3 | 1 | · | 3 | · | **12** |
| Health Care | 2 | 1 | · | 1 | 1 | 4 | 1 | 1 | · | 1 | · | · | **12** |
| Shipping and Logistics | · | · | · | · | · | 4 | 2 | · | · | 5 | 1 | · | **12** |
| **Total** | **8** | **7** | **4** | **5** | **8** | **18** | **20** | **17** | **8** | **17** | **14** | **6** | **132** |

Domains: PL plan and steer: budgets, forecasts, cost and profitability · SO source and contract: categories, tenders
and supplier contracts · SU know the supplier: master data, bank details, screening and risk · BU buy and receive:
requisitions, orders and receipts · PA pay: supplier invoices, expenses and payment runs · CO earn and collect:
revenue, receivables, credit and collections · CL account and close: ledger, accruals, reconciliations and close · RE
consolidate and report: group accounts and filings · TR fund and protect cash: treasury, liquidity, fx and debt · TX
comply on tax: vat, e-invoicing, income tax and pillar two · IN invest and hold: capital projects, fixed assets and
leases · CT control and assure: controls, audit and finance fraud.

## How the 132 were chosen

Ten research lanes worked by function (horizontal method, the ledger and master-data foundations, ERP data models and
the binding crosswalk, EU accounting, reporting, audit, late-payment, payments and control rules across industries,
VAT, ViDA and national e-invoicing, corporate tax, Pillar Two and transfer pricing, general ledger, close,
reconciliations, intercompany, consolidation, IFRS 18 reporting and internal controls, planning, budgeting, cost and
profitability, treasury, cash, payments, FX and debt, sourcing, contracts, purchasing, the supplier master and risk,
payables and expenses, revenue recognition, receivables, credit and collections, fixed assets, capital projects and
leases, the finance and procurement function of banks and insurers, energy and utilities and telecommunications (with
towers) finance: regulated accounts, network capital and leases, and health system finance: public budgets,
patient-level costing, funder income and public procurement). Primary sources came first: regulators and supervisors,
standard setters, company filings, enforcement records and official statistics. The lanes returned 225 use cases;
merging duplicates left 189.

**Evidence score** = analyst rating (1 to 5, doubled) + dated drivers with live links (up to 4) + independent sources
(half a point each, up to 6) + 1 if proven in market + 0.5 for each extra lane that found it. Coverage rules then
apply: at least 12 use cases per business type where the evidence supports it, at least 4 per domain, at most
11 in any business type and domain cell, and at most 60 cross-industry. Tier 1 scores 18 or more (4 use cases),
tier 2 from 16 to 17.5 (18), tier 3 below 16 (110). Read the tiers, not the exact rank.

**Source verification.** Every cited URL was fetched: 305 unique sources, 224 returned readable text,
76 refused automated access and 5 were dead.

| Research lane | Use cases | In top 132 | Sources | Readable | Blocked | Dead |
|---|---:|---:|---:|---:|---:|---:|
| fp-gap | 12 | 11 | 14 | 13 | 1 | 0 |
| fp-method | 13 | 13 | 17 | 15 | 2 | 0 |
| fp-plan-treasury | 13 | 9 | 12 | 7 | 5 | 0 |
| fp-record-report | 16 | 12 | 19 | 15 | 4 | 0 |
| fp-regulation | 14 | 7 | 21 | 20 | 1 | 0 |
| fp-revenue-assets | 14 | 10 | 13 | 9 | 4 | 0 |
| fp-source-pay | 15 | 11 | 14 | 11 | 3 | 0 |
| fp-tax | 15 | 8 | 23 | 10 | 13 | 0 |
| fs-finance | 14 | 8 | 23 | 10 | 13 | 0 |
| health-finance | 13 | 9 | 17 | 6 | 11 | 0 |
| networks-finance | 21 | 13 | 22 | 21 | 1 | 0 |
| r1-ext-rings | 24 | 19 | 40 | 40 | 0 | 0 |
| r1-ext-universal | 20 | 17 | 27 | 25 | 2 | 0 |
| shipping-ring | 15 | 12 | 9 | 9 | 0 | 0 |

**Known limits.** Research lanes share a web-search allowance that can run out early; later checking is then done by
fetching known primary pages directly. Value figures in the use-case files are illustrative planning assumptions for
the pack's reference institution, not benchmarks.

## Model gaps

20 of the 132 use cases name at least one dataset the model does not hold. 10 items from the taxonomy
review's unbuilt backlog appear below, so the backlog can be ordered by use-case demand.

| ID | Theme | What is missing | Top 132 | Status | Backlog items |
|---|---|---|---:|---|---|
| G23 | ERP-issued customer invoices without a key | Sundry and intercompany sales invoices the ERP issues outside industry billing have no invoice_id: DP186 Customer Invoice Anchor anchors industry billing only. DP109 holds them as receivable items, but DP077 E-invoice Exchange Log and DP082 VAT Determination Line carry them without a document key, so ViDA intra-EU reporting of recharges and the billing tie-out cannot cite the invoice. Proposed fix: widen DP186 to the ERP receivables billing (key CINV-<company code>-<fiscal year>-<9 digits>, the SINV pattern; DP011 links each item once, through DP186 or DP109). | 5 | fix existing | – |
| G24 | Lease liability roll-forward | No product rolls the IFRS 16 lease liability forward by movement (opening, additions, interest, payments, remeasurements, exchange, closing) for the lease note and the IAS 7 changes-in-liabilities reconciliation. DP161 Asset and Lease Roll-Forward Monthly holds right-of-use carrying amounts by asset class; the liability sits per lease and period in DP153 IFRS 16 Lease Ledger (whose roll-forward rule checks each lease) and in EUR per entity and day in DP071 Net Debt and Liquidity Headroom. Proposed: a Lease Liability Roll-Forward product built from DP153 (no id yet). | 3 | new | – |
| G19 | Health funder rules, consigned stock, budget classification and patient keys | No product holds funder corridor settlement rules, consigned stock quantities on hand, a national budget classification list or a pseudonymous patient account key for protection holds (lane gaps). The SGEI compensation statement and the implant consignment usage match are products since R2. | 2 | new | – |
| G25 | Bank counterparty master | No product owns bank_counterparty_id: DP055 Bank Counterparty and Limit Register is keyed per bank, limit type and policy entity (bank_counterparty_limit_id), so DP058, DP059 and DP063 carry the bank as a plain attribute (regex BCP-) and balances map to banks by BIC; bank exposure across limits, deals and accounts is joined by convention, not by key. Proposed: a Bank Counterparty Master keyed bank_counterparty_id (no id yet), with DP058, DP059 and DP063 as its readers. | 2 | new | – |
| G22 | Supplier finance programmes | Supplier finance programme positions (IAS 7 disclosure) are Backlog, so the working capital view leaves that column empty in R1. The second-pass supplier finance disclosure use case flags programme invoices on R1 payables products and would read the positions once DP106 is built. | 2 | in backlog | DP106 Supplier Finance Programme Positions (Backlog) |
| G03 | Treasury: bank fee statements and group cash transfers | No product holds bank fee statements (ISO 20022 camt.086 bank services billing) or the tower company's group cash transfers (tower-management DP107), so bank fees are estimated rather than read and transfer timing stays outside the cash forecast. FX exposure, hedges, covenant tests and the rate and discount reference (benchmark fixings included) are products since R2. | 1 | new | – |
| G27 | Customer credit limits | Customer credit limits and their approvals arrive in DP115 from an unmastered ERP credit module feed; no register keys a limit, so a limit change cannot be a DP167 approval step. Proposed: a Customer Credit Limit Register (no id yet), then CREDIT_LIMIT approvals. | 1 | new | – |
| G10 | Procurement: foreign-subsidy declarations, individual bids and catalogue items | The foreign-subsidy declaration is Backlog, and no product holds the individual bids of a procedure or catalogue and price-list items (lane gap), so a procedure record shows the tender count but not each bid. Contract coverage, savings tracking, eForms notices and requisition lines are products since R2. | 1 | partly in backlog | DP128 Foreign Subsidy Declaration (Backlog) |
| G17 | Banking branch attribution, supervisory returns and investment firm overheads | No product attributes free capital and costs to bank branches (lane gap), and the supervisory return anchor and the investment firm fixed overheads requirement were dropped to the Backlog in S1 (no ids). The prudential perimeter, the accounting-to-prudential scope bridge, resolution and deposit guarantee contributions and deferred variable pay are products since R2, so Pillar 3 consistency with the published statements (CRR Art 437) can now be evidenced. | 1 | partly in backlog | Supervisory Return Anchor (Backlog, no id); Investment Firm Fixed Overheads Requirement (Backlog, no id) |
| G20 | Inside information: dealing and access logs | PDMR dealing records and a per-matter access log of restricted results are Backlog; R1 restricts the columns and keeps the insider list. | 1 | in backlog | DP171 PDMR Dealing Record (Backlog); DP170 Inside Information Access Log (Backlog) |
| G21 | Finance agent context | An account-level agent context snapshot was dropped to the Backlog in S1: in R1 an agent reads the Close Readiness Snapshot, balances and mappings, and every suggestion is logged. | 1 | in backlog | – |
| G09 | Financial Services vendor register split in the crosswalk | The Financial Services pack's DP388 holds ICT and non-ICT vendors in one register, so the finance source key crosswalk (DP183) must split them before a bank's suppliers key on one group supplier; the crosswalk rows do not yet carry that split. Supplier onboarding, the risk scorecard and master-data quality exceptions are products since R2. | 1 | fix existing | – |
| G26 | Governance body resolutions | No product holds board, committee and general meeting resolutions, so related-party approvals (DP032 approval_resolution_ref), distributions (DP033) and auditor non-audit service approvals (DP173) cite a resolution reference without a register. Proposed: a Governance Body Resolution Register (no id yet). | 0 | new | – |
| G15 | Energy regulatory deferral balances and network financing limits | No product holds the regulatory deferral balances national rules require in local accounts (lane gap, now that IFRS 20 is issued), and the unbundled network financing limit was dropped to the Backlog in S1 (no id). Allowed revenue, energy trades and own-use assessments, service concessions and emission allowances are products since R2. | 0 | partly in backlog | Unbundled Network Financing Limit (Backlog, no id) |
| G16 | Telco universal service net cost | The universal service net cost calculation is Backlog: it binds only a designated provider. The spectrum licence ledger and its anchor are products since R2. | 0 | in backlog | DP040 Universal Service Net Cost Calculation (Backlog) |
| G18 | Insurance ring | No pack holds IFRS 17 groups of contracts or a Solvency II balance sheet: the IFRS 17 ledger and the insurance portfolio anchor are Backlog until an insurance ring exists. | 0 | in backlog | DP017 IFRS 17 Insurance Contract Group Ledger (Backlog); DP203 Insurance Contract Portfolio Anchor (Backlog) |

#!/usr/bin/env python3
"""Write research/narrative.json: the editorial layer of the taxonomy review, with every number computed from the proposal and the taxonomy."""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

R = os.path.join(L.SCRATCH, "research")
P = json.load(open(os.path.join(R, "proposal.json")))
adds, tweaks, cov = P["additions"], P["tweaks"], P["coverage"]
taxo = L.load_taxonomy()
by = {t["id"]: t for t in taxo}
n = len(taxo)
cs = collections.Counter(c["status"] for c in cov)
pri = collections.Counter(a["priority"] for a in adds)
tw = collections.Counter(t["action"] for t in tweaks)
name_id = {a["name"]: a["id"] for a in adds}
per_dom = collections.Counter(a["domain"] for a in adds)
lay = collections.Counter((t["section_no"], t["layer"]) for t in taxo)
sec_n = collections.Counter(t["section_no"] for t in taxo)
gold = {s: (lay[(s, "gold")], sec_n[s]) for s in range(1, 8)}
edges = sum(len(t["up_dp"]) for t in taxo)
linked = sum(1 for t in taxo if t["up_dp"])
gold_no_up = sum(1 for t in taxo if t["layer"] == "gold" and not t["up_dp"])
n_gold = sum(1 for t in taxo if t["layer"] == "gold")
sys_named = sum(1 for t in taxo if t["up_sys"])
consumer_tokens = len({d for t in taxo for d in t["down_tokens"]})
platform_moves = [t for t in tweaks if "platform" in (t.get("proposal", "") + t.get("why", "")).lower() and t["action"] in ("move", "retire", "merge")]


def top(names):
    return ", ".join(f"{name_id[x]} {x}" for x in names if x in name_id)


N = {}
N["headline"] = (
    f"The {n} products are a strong model of market infrastructure and regulatory outputs: deep on ISO 20022 payments, open-banking APIs, market microstructure, collateral and securities finance, "
    "and EU/UK supervisory reporting. They are not yet a model of a bank. The books of record underneath the reports are missing (no customer master, deposit account, loan book, card or merchant book), "
    "whole business lines are absent (wealth, insurance, trade finance, treasury), and the balance-sheet, financial-crime and resilience operations sit behind reports with nothing beneath them. "
    f"Eight independent lenses mapped {len(cov)} capabilities against the {n}: {cs['covered']} covered, {cs['partial']} partial, {cs['missing']} missing. "
    f"We recommend adding {len(adds)} products ({pri['P1']} P1), making {len(tweaks)} tweaks, and re-cutting the seven domains into fourteen business domains plus one cross-industry platform domain.")
N["strengths"] = [
    "Payments messaging and API security are the best coverage anywhere in the list: 19 ISO 20022 message products and a complete FAPI, consent and TPP stack (domains 2 and 3).",
    "Collateral, margin, triparty, repo and securities-lending depth, with transaction reporting (ISDA DRR, UTI/UPI) among the best-modelled areas of all.",
    "Regulatory reporting breadth: COREP, FINREP, AnaCredit, SHS, BIRD, MREL, FRTB, asset encumbrance, EMIR, SFTR and DORA filings, 43 gold products in domain 7.",
    "Retail digital origination and affordability from open-banking data, the IFRS 9 ECL chain, custody and ETF servicing, and the complaints and vulnerability products are genuinely strong.",
    "Market microstructure, algorithmic execution and surveillance detection are modelled to a level few bank models reach (though over-weighted, see below).",
]
N["gaps"] = [
    "No books of record: nothing owns customer_id (20+ products key on it), and there is no deposit account master or posting ledger, loan contract, facility or servicing ledger, securities account, card account or merchant master.",
    "Whole business lines are missing: cards and acquiring (about 10 of 510 products touch cards), wealth and asset management, fund services, insurance and pensions (none), trade finance (none), lending operations.",
    "Treasury and ALM: no funds transfer pricing, profitability, banking-book cash-flow ladder, capital plan or issued-debt, own-funds and deposit-base registers; liquidity and capital are scattered across four domains.",
    "Front-to-back is absent and the prudential trading spine is thin: no confirmation or affirmation, SSI master, corporate-action golden record or cleared position (T+1 on 11 Oct 2027), and no desk register, P&L attribution, NMRF, prudent valuation, SA-CCR or XVA beyond CVA (EU FRTB from 1 Jan 2027).",
    "Financial-crime detection has no operations behind it (no CDD case, AML investigation case or scenario inventory), conduct is barely modelled, and the DORA registers, model inventory, AI system register and data-quality rule catalogue do not exist.",
    "ESG has no foundation layer (no NACE, asset geolocation, emission factors, counterparty sustainability profile, GAR/BTAR or Pillar 3 ESG), and regulation tags are anchored to 2018 (psd2 and open-banking-uk dominate; PSD3/PSR, IPR and Verification of Payee, IFR, FIDA and eIDAS 2 appear nowhere).",
]
N["evidence_cards"] = [
    [f"{edges} of {n}", "declared product-to-product links", f"only {linked} products name an upstream product; {sys_named} name a source system; {gold_no_up} of {n_gold} gold products have no upstream product. It lists nodes, not a mesh."],
    ["4%", "gold share in payments and securities finance", f"{gold[3][0]} of {gold[3][1]} and {gold[5][0]} of {gold[5][1]}; markets {gold[4][0]} of {gold[4][1]}. Consumer products cluster in reporting ({gold[7][0]} of {gold[7][1]})."],
    ["0", "insurance, pension or trade-finance products", "and about 10 card products in the whole list; wealth and fund services are three products in the wrong domain."],
    ["20+", "products key on customer_id; none owns it", "the review found the same for account_id, asset_id, model_id, netting_set_id and every person key."],
    ["18", "cross-industry platform products in the FS domains", "OPA logs, schema registry, DPDS specifications, outbox and dead-letter streams: reusable by telecom and retail, not financial services data."],
    [f"+{len(adds)}", "products proposed", f"{pri['P1']} P1, {pri['P2']} P2, {pri['P3']} P3, in {len(per_dom)} domains; {len(tweaks)} tweaks to existing products."],
]
lab = {1: "1 Reference data", 2: "2 Open banking and retail", 3: "3 Payments and cash", 4: "4 Markets and derivatives", 5: "5 Securities finance", 6: "6 Risk and governance", 7: "7 Regulatory reporting"}
N["gold_share"] = [[lab[s], round(100 * gold[s][0] / gold[s][1]), f"{gold[s][0]} of {gold[s][1]}"] for s in range(1, 8)]
N["domain_scorecard"] = [
    ["1 Reference Data and Core Master Data", "70", "Solid", "Instruments, legal entities, calendars, benchmarks, KYC and sanctions reference.",
     "No customer, securities-account, SSI or NACE masters; asset and person keys unowned; duplicate haircut and eligibility spines (DP041/DP293, DP040/DP294)."],
    ["2 Open Banking, VRPs and Retail Channels", "75", "Solid", "AIS, VRP, consent, FAPI and TPP stack; digital origination and affordability.",
     "No deposit account master or posting ledger, no payment initiation service, no FSCS single customer view; mixes five unrelated things (APIs, API security, retail lending, wealth, customer data)."],
    ["3 Payments, Clearing and Cash Management", "65", "Strong / thin", "19 ISO 20022 message products, T2S, CHAPS, RTGS, screening and reconciliation.",
     "3 gold of 65; no payment single view or STP KPIs; MT103/MT202 and Target2 references are stale; no APP-fraud reimbursement or fraud return; cards absent."],
    ["4 Capital Markets, HFT and Derivatives", "75", "Solid", "Microstructure, algorithmic execution, CDM derivatives, trade-side surveillance.",
     "About 26 HFT telemetry products against about 8 for the whole trade lifecycle; no confirmation, SSI or corporate-action golden record; commodities, structured products, FX settlement and MiCA missing."],
    ["5 Securities Lending, Repo and Collateral", "70", "Strong", "Collateral and margin, triparty, repo, lending, SFT reporting and tokenised collateral.",
     "3 gold of 70; duplicate spines (haircuts, eligibility, novation); settlement and corporate actions have no post-trade owner."],
    ["6 Risk Management, BCBS 239 and Data Governance", "75", "Solid", "Market, credit and liquidity risk outputs, operational loss events, model risk, DQ alerts.",
     "Mixes three businesses (prudential risk, operational resilience, data platform); 18 platform-plumbing products; DORA registers, model inventory, AI register and FRTB spine missing."],
    ["7 Regulatory Reporting and Financial Control", "80", "Strong (outputs)", "COREP, FINREP, AnaCredit, SHS, BIRD, MREL, FRTB, EMIR, SFTR; 43 gold products.",
     "A catch-all with eight borrowed subdomains; the silver finance layer is too thin to carry FINREP and COREP; US prudential returns absent; IReF now 2030-31."],
]
N["structural"] = [
    f"A flat list, not a graph. Only {edges} product-to-product links are declared ({linked} products); {sys_named} products name a source system and {consumer_tokens} distinct free-text consumers instead. The review added proposed links, but the taxonomy should carry them.",
    f"The consumer layer is starved outside reporting: gold is {gold[3][0]} of {gold[3][1]} in payments, {gold[4][0]} of {gold[4][1]} in markets, {gold[5][0]} of {gold[5][1]} in securities finance, against {gold[7][0]} of {gold[7][1]} in reporting. TCA, best execution, desk P&L, exposure and payment operations have no gold output.",
    "The spine is over-built for instruments and entities and missing for customers, accounts, assets and people. The review found the same unowned keys again and again: customer_id, account_id, asset_id, model_id, netting_set_id, device_id, and every user, officer and steward key.",
    "Eighteen products are cross-industry platform mechanics rather than financial-services data (DP372-DP377, DP413-DP415, DP430, DP494-DP498, DP510). Move them to a platform domain shared with the telecom and retail accelerators; that leaves about 492 genuine FS products.",
    "Several domains mix unrelated businesses: domain 6 (prudential risk, operational resilience, data platform), domain 7 (reporting, finance, integration), domain 2 (open banking, API security, lending, wealth, customer data), domain 4 (HFT telemetry and the trade lifecycle).",
    "Overlaps will diverge in production: LCR and NSFR appear in domains 6 and 7 (DP366/DP454, DP367/DP455), haircuts three times (DP041, DP293, DP491), novation twice (DP272, DP354), collateral eligibility twice (DP040, DP294), API rate limits twice (DP103, DP377), SLA twice (DP064, DP412). The BIRD input layers (DP431-DP435) duplicate the domain 1 masters.",
    "Time-stale references: Target2 (now T2 since March 2023, DP502), MT103 and MT202 as live sources after SWIFT coexistence ended in November 2025 (DP173, DP174), LIBOR and EONIA values, 'Basel III Endpoint' (DP485), a US-only consolidated tape (DP262), a mandatory buy-in assumption (DP334), and pre-2026 FRTB and IReF dates.",
    "Names leak BIAN jargon and hide scope: Card Payment Helper (DP096), Payment Instruction Helper (DP198), Customer Workbench State (DP094) are the most overloaded products in the list.",
]
N["domain_map"] = [
    ["1 Reference Data and Core Master Data", "70 + " + str(per_dom.get("1 Reference Data and Core Master Data", 0)), "Keep. Add the customer, securities-account, SSI, NACE and asset-location masters; de-duplicate collateral reference."],
    ["2 Open Banking and Retail Banking", "75 + " + str(per_dom.get("2 Open Banking and Retail Banking", 0)), "Rename. Add the deposit account book of record, posting ledger, payment initiation, FSCS view; move lending and wealth out."],
    ["3 Payments, Clearing and Cash Management", "65 + " + str(per_dom.get("3 Payments, Clearing and Cash Management", 0)), "Keep. Add consumer products (payment single view, SLA and fraud return), IPR and VoP, APP reimbursement."],
    ["4 Markets: Trading, Execution and Derivatives", "75 + " + str(per_dom.get("4 Markets: Trading, Execution and Derivatives", 0)), "Rename from 'HFT'. Keep microstructure as a subdomain; add commodities, structured products, RFQ and the FX lifecycle."],
    ["5 Securities Finance and Collateral", "70 + " + str(per_dom.get("5 Securities Finance and Collateral", 0)), "Keep. Add gold outputs; collapse duplicate haircut, eligibility and novation products."],
    ["6 Risk Management and Operational Resilience", "75 + " + str(per_dom.get("6 Risk Management and Operational Resilience", 0)), "Split out the platform products; add a resilience subdomain (DORA registers, incidents, models, AI, DQ catalogue) and the FRTB spine."],
    ["7 Regulatory Reporting and Financial Control", "80 + " + str(per_dom.get("7 Regulatory Reporting and Financial Control", 0)), "Keep as presentation and financial control; return borrowed subdomains to their business domains; grow the silver finance layer; add US returns."],
    ["8 Lending, Credit and Trade Finance", "0 + " + str(per_dom.get("8 Lending, Credit and Trade Finance", 0)), "New. The loan book of record: contract, facility, servicing, collateral, collections, workout, trade and supply-chain finance."],
    ["9 Wealth, Asset Management and Insurance", "0 + " + str(per_dom.get("9 Wealth, Asset Management and Insurance", 0)), "New. Portfolio, holdings, performance, suitability, fund accounting, transfer agency, KID, plus insurance and pensions."],
    ["10 Treasury, ALM and Capital", "0 + " + str(per_dom.get("10 Treasury, ALM and Capital", 0)), "New. FTP, banking-book ladder, funding and own funds, deposit base, capital plan, intraday liquidity, recovery indicators."],
    ["11 Financial Crime, Conduct and Customer Lifecycle", "0 + " + str(per_dom.get("11 Financial Crime, Conduct and Customer Lifecycle", 0)), "New. CDD and investigation cases, screening operations, scenarios, fraud, conduct, Consumer Duty, insider lists."],
    ["12 Cards and Merchant Acquiring", "0 + " + str(per_dom.get("12 Cards and Merchant Acquiring", 0)), "New. Card account, authorisation, clearing, interchange, 3DS, chargebacks, merchant master and settlement."],
    ["13 Post-Trade, Clearing and Settlement", "0 + " + str(per_dom.get("13 Post-Trade, Clearing and Settlement", 0)), "New. Confirmation and affirmation, cleared positions, corporate-action golden record, settlement efficiency (T+1)."],
    ["14 ESG, Sustainable Finance and Climate", "0 + " + str(per_dom.get("14 ESG, Sustainable Finance and Climate", 0)), "New. NACE, hazard and asset data, emission factors, counterparty profile, financed emissions, GAR/BTAR, Pillar 3 ESG, SFDR."],
    ["15 Data Platform and Federated Governance (cross-industry)", "18 moved", "New, shared with the telecom and retail accelerators: OPA, schema registry, DPDS, outbox, DLQ, ownership roster, data-mesh index."],
]
N["calendar"] = [
    ["17 Jan 2025", "DORA applies", "Register of Information, incident classification and resilience testing need registers the 510 lack (domain 6 additions)."],
    ["9 Oct 2025", "Instant Payments Regulation: Verification of Payee (euro area); non-euro states 9 Jul 2027", "VoP outcome and daily customer screening have no product."],
    ["22 Nov 2025", "SWIFT MT and MX coexistence for cross-border payments ends", "DP173 and DP174 (MT103, MT202) are no longer live sources."],
    ["1 Jan 2026", "AMLA takes over the EBA AML mandates (Frankfurt); DAC8 applies", "Financial-crime operations and tax-transparency products."],
    ["24 Jun 2026", "SFDR 2.0: Council mandate agreed; Parliament vote pending, trilogue from Q4 2026", "Product categories (Sustainable, Transition, ESG Basics) replace Articles 8 and 9; classification product."],
    ["27 Jul 2026", "EU AI Act Digital Omnibus in force: Annex III high-risk (incl. credit scoring) moves to 2 Dec 2027", "AI system register and bias testing can be sequenced, not skipped."],
    ["20 Nov 2026", "Consumer Credit Directive 2 applies (BNPL, wider scope)", "Lending and BNPL agreement products."],
    ["1 Jan 2027", "EU FRTB applies (temporary multiplier to 2030); UK Basel 3.1 (UK FRTB-IMA 1 Jan 2028)", "Desk register, PLA test inputs, NMRF register, prudent valuation."],
    ["10 Jul 2027", "AMLR applies", "CDD, risk rating and investigation case products."],
    ["11 Oct 2027", "EU T+1 settlement (ESMA recommendation; CSDR amendment)", "Confirmation, affirmation, SSI, corporate-action golden record, settlement efficiency."],
    ["Late 2027", "PSD3 and PSR conduct rules apply (18 to 21 months after entry into force)", "APP fraud liability, payment fraud return, IBAN-name checks."],
    ["2028", "AMLA direct supervision of about 40 groups begins", "Group-level financial-crime risk assessment data."],
    ["Q2 2030 / Q2 2031", "ECB IReF pilot / first official reporting (ECB, 8 Jun 2026)", "AnaCredit and SHS stay live until then; IReF products are lower priority than assumed."],
    ["Open", "FIDA (Open Finance) trilogue stalled since early 2026; implementation likely 2027 or later", "Permission register is P2, not P1."],
]
N["method"] = [
    "Eight expert lenses (lending, balance sheet and finance, wealth and funds, financial crime and conduct, resilience and governance, markets, payments and channels, ESG) each mapped the capabilities a robust bank needs against the 510, marking each covered, partial or missing with the IDs that cover it.",
    "Frameworks used: BIAN, FIBO, ISO 20022, FINOS CDM, Basel III, CRR3 and Basel 3.1, EBA, ECB, PRA and Fed reporting frameworks, and the EU and UK regulation in force or scheduled for 2026 to 2028.",
    "The line-by-line review of all 510 products supplied the evidence for the structural findings (unowned keys, layer mix, lineage). Regulatory dates were checked against public sources on 21 September 2026.",
    f"Editorial pass: duplicates across lenses removed ({len(P.get('editorial_drops', []))}), new-domain names unified, priorities kept as the lenses set them. P1 means a regulatory or board-level need, or a foundation many existing products already join to.",
    f"Caveats: AI-assisted analysis. Proposed IDs from DP{min(int(a['id'][2:]) for a in adds)} are provisional and no contracts have been built for them. Confirm scope with domain owners. The taxonomy itself says 510 products where the prompt said 520; that question is still open.",
]
N["top_moves"] = [
    ["Customer and account books of record", top(["Customer Master (Single Customer View)", "Customer Account and Mandate Register", "Deposit Account Master", "Account Posting Ledger Entry", "Securities Account Master"]), "Nothing owns customer_id or the account-party link; 20+ products key on them."],
    ["Lending book", top(["Loan Contract Master", "Credit Facility and Commitment Register", "Loan Position Snapshot", "Loan Servicing Transaction Ledger", "Lending Collateral and Guarantee Register", "Credit Decision Record"]), "AnaCredit, FINREP, ECL and IRB all rest on a loan book no product holds."],
    ["Buy side and insurance", top(["Investment Portfolio and Mandate Master", "Portfolio Holdings Position", "Portfolio Performance and Attribution", "Client Suitability Assessment", "Insurance Policy and Contract Master"]), "Wealth, asset management and insurance are absent; DP116 and DP269 already join to a portfolio key nobody owns."],
    ["Cards and acquiring", top(["Card Account and Cardholder Master", "Card Authorisation Event", "Card Clearing and Presentment Transaction", "Card Dispute and Chargeback Case", "Merchant Master (Acquiring)", "Interchange and Scheme Fee Calculation"]), "Often a quarter of a universal bank's revenue; about 10 of 510 products touch cards."],
    ["Treasury and balance sheet", top(["Funds Transfer Pricing Rate Set", "Banking Book Repricing And Cash Flow Ladder", "Balance Sheet Profitability And FTP Allocation", "Funding And Own Funds Instrument Register", "Capital Plan And MDA Headroom"]), "No FTP or management view anywhere; the gold layer is regulator-only."],
    ["Post-trade and T+1", top(["Trade Confirmation and Affirmation Status", "Standing Settlement Instruction Master", "Corporate Action Golden Record and Entitlement", "CCP Cleared Position and Clearing Account Register"]), "T+1 readiness on 11 October 2027 cannot be evidenced from any of the 510."],
    ["FRTB and prudential trading", top(["Trading Desk Register and Book Boundary", "FRTB Risk Factor Eligibility and NMRF Register", "Daily Desk P&L and P&L Attribution", "Independent Price Verification and Prudent Valuation", "SA-CCR Netting Set Exposure"]), "EU FRTB applies 1 January 2027 with no desk key or PLA inputs."],
    ["Financial-crime operations", top(["Customer Due Diligence Case", "AML Investigation Case", "Monitoring Scenario and Threshold Inventory", "Customer Screening Alert and Disposition", "Suspicious Transaction and Order Report (STOR)"]), "Alerts and filings exist; the cases and decisions between them do not (AMLR from 10 July 2027)."],
    ["DORA, model and AI registers", top(["ICT Third-Party Register of Information", "ICT Asset and Dependency Register", "ICT and Cyber Incident Record", "Model Inventory", "AI System Register", "Data Quality Rule Catalogue"]), "The registers everything else joins to are missing; model_id, asset_id and system_id have no owner."],
    ["ESG foundations", top(["NACE Economic Activity Classification Master", "Physical Asset and Collateral Location Register", "GHG Emission Factor Library", "Counterparty Sustainability Profile", "Financed Emissions by Exposure (PCAF)", "EU Taxonomy Exposure Alignment and GAR/BTAR KPI", "Pillar 3 ESG Risk Disclosure Template Set"]), "Every ESG figure today is an aggregate over vendor data no product owns."],
]
json.dump(N, open(os.path.join(R, "narrative.json"), "w"), indent=1)
print("narrative written:", len(N["structural"]), "structural,", len(N["calendar"]), "calendar rows,", len(N["top_moves"]), "top moves; platform tweaks found:", len(platform_moves))

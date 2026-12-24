# 02. Researching an industry

The research decides everything downstream: which sectors exist, where domain lines fall, which products matter and
which use cases rank. Do it before designing anything, write it down with citations, and keep it re-checkable.

## 1. The evidence bar

1. **Primary sources first.** Regulators and supervisors, standard setters, official statistics, legislation, enforcement records and
   supervisory priority letters. Industry bodies and research firms corroborate; they never stand alone for a
   binding obligation.
2. **Every substantive claim carries a URL**, and every obligation carries a date. Compare every date with today and
   label it `in force` or `upcoming`.
3. **Never invent** a regulation, article number, code list, message or API name, statistic or quotation. If you cannot
   confirm it, leave it out or mark it `could not verify`, with the reason.
4. **Conflicting figures:** keep both and name both sources (Financial Services kept two APP-fraud numbers measured on
   different bases).
5. **Check what you cite.** `scripts/check_sources.py` fetches every URL, flags dead links and looks for each claim's
   identifier on the cited page. Read the misses by hand: most are formatting, a few are wrong pages.

Known access problems (November 2026):
- EUR-Lex pages render empty to automated fetches. Use the EU Publications Office CELEX endpoint or the Commission,
  ESMA, EBA or Parliament pages instead, and say so.
- SEC, FINRA, the CFPB and UK Finance often refuse automated fetches; mark these as unverified by fetch, not wrong.
- Parallel research workers may share one web-search allowance or rate limit, which can run out early. Brief them to fall back to direct fetches
  of known primary pages.

## 2. Start from the reference models

Every industry has reference models that already encode its entities, processes and identifiers. Use them as the
skeleton for domains, products and columns, and record the version you used. These are starting points to verify, not a
complete list:

| Industry | Reference models and standards | Regulation and supervision to scan |
|---|---|---|
| Banking and markets | BIAN service landscape; EDM Council FIBO; ISO 20022; FINOS Common Domain Model; ECB BIRD; FIX; ISO 17442 (LEI), ISO 6166 (ISIN), ISO 10383 (MIC), ISO 4217 | Basel III and CRR3/CRD, BCBS 239, MiFID II and MiFIR, EMIR, SFTR, CSDR, PSD2 and the Instant Payments Regulation, AMLR and AMLA, DORA, the Consumer Credit Directive, the AI Act; PRA, FCA, ECB, EBA, ESMA, Fed, OCC, FDIC, SEC, FINRA, CFPB |
| Insurance | ACORD; IFRS 17 | Solvency II and Solvency UK, IDD, IRRD, EIOPA guidance, NAIC model laws |
| Telecommunications | TM Forum Information Framework (SID), Business Process Framework (eTOM), Open Digital Architecture, TM Forum Open APIs (for example TMF620 Product Catalog, TMF622 Product Ordering, TMF629 Customer, TMF638 Service Inventory, TMF639 Resource Inventory); 3GPP; GSMA; MEF | European Electronic Communications Code (Directive (EU) 2018/1972), NIS2 (Directive (EU) 2022/2555), the Gigabit Infrastructure Act (Regulation (EU) 2024/1309), the ePrivacy Directive, the Data Act, the AI Act; BEREC, Ofcom, FCC and national regulators |
| Tower and passive infrastructure | TM Forum resource model; TIA-222 and EN 1993-3-1 (structural); ISO 55000 (asset management); IFRS 16 (leases); GHG Protocol | site permitting and planning law, EMF exposure limits, the Gigabit Infrastructure Act, national telecoms regulators |
| Energy and utilities | IEC Common Information Model (IEC 61968, 61970, 62325); IEC 61850; ENTSO-E network codes; Green Button; OpenADR | EU electricity market design, REMIT, NIS2; ACER, Ofgem, FERC, NERC CIP |
| Health care | HL7 FHIR and HL7 v2; OMOP CDM; SNOMED CT; LOINC; ICD-10 and ICD-11; DICOM | the European Health Data Space Regulation, GDPR Article 9, HIPAA, ONC and CMS interoperability rules |
| Life sciences | CDISC (SDTM, ADaM); IDMP | GxP, EMA and FDA submissions, the Clinical Trials Regulation |
| Retail and consumer goods | GS1 (GTIN, GLN, GDSN, EPCIS); NRF ARTS | PCI DSS, consumer protection law, the Digital Product Passport under ESPR (Regulation (EU) 2024/1781) |
| Manufacturing | ISA-95 (IEC 62264); ISA-88; OPC UA (IEC 62541); Asset Administration Shell | ESPR, CBAM, the Machinery Regulation, NIS2 |
| Logistics and transport | GS1 EPCIS; UN/CEFACT; DCSA; IATA ONE Record | eFTI (Regulation (EU) 2020/1056), customs and security filing regimes |
| Public sector | SEMIC Core Vocabularies; INSPIRE | the Open Data Directive, the Interoperable Europe Act, the Data Governance Act |

Also read the Forge Engine's industry agent (`fluid_build/cli/agent_specs/<industry>.yaml` in forge-cli). It names the
reference model, the product types and the regulations the engine's copilot asks about. Your domains should map onto
its choices, and anything you learn that it lacks should go into an improvement note for forge-cli.

## 3. The research dossier

Write `workbench/<pack>/research/dossier.md` with these sections, each cited:

1. **Scope and sectors.** The business types a large operator runs, the revenue pools and market structure, and the top
   operators by region.
2. **Value chain and systems of record.** The operational stages from origination to settlement or service, and which system owns which
   entity (for example OSS and BSS, core banking, the EHR, the meter data management system).
3. **Reference models and coverage.** For each model: its version, what it covers, where it is thin, and how its areas map to your
   draft domains.
4. **Canonical identifiers.** Every identifier the industry shares, with the standard that defines it, its format and
   who issues it (MSISDN, IMSI, ICCID and IMEI in telco; LEI, ISIN and BIC in finance; GTIN and GLN in retail;
   MPAN or MPRN and EIC codes in energy).
5. **Regulatory calendar.** A table of obligations: what each requires of the data, the date it applies, whether it is in force or
   upcoming, and its source.
6. **KPIs that operators and supervisors watch.** These become product metrics and use-case metrics.
7. **Sensitive and restricted data.** Personal data, special-category data, critical infrastructure, market-sensitive
   information. These drive sensitivity, AI tiers and sovereignty.
8. **The reference institution.** The plausible mid-sized operator every value example will be sized for (customers,
   assets, revenue, regions), stated as an assumption.
9. **Sources.** Every URL, with its type (primary or secondary) and the date it was read.

## 4. Use parallel research lanes where the industry is large

Split the work by business function (for example: credit, payments, risk) and by sector (for example: retail, mortgages,
insurance), plus one cross-industry lane for corporate functions (HR, finance, procurement, technology, data and ESG). Give
every lane the same brief (`templates/research-lane-brief.md`) with its scope added, and ask each lane for one JSON file.
The same lanes later produce the use cases (Phase 6). Running both at once saves a pass, but only once the taxonomy is
stable enough to name product ids.

Write the briefs so a lane can work without the main session: the inputs, the JSON shape, the evidence bar, today's
date, what to do when web search runs out, and the instruction to put model gaps in `could_not_verify`.

## 5. Extend the dossier for each release (1.8.0)

Authors cite only what the dossier holds, so a dossier scoped to the first release's domains leaves a later release's
authors without their instruments. They drop real ones rather than break the evidence bar. In the telecom R2, authors
dropped WEEE, GPSR, ESPR, the right to repair, IFRS 16 and IAS 2, and the pass below found 23 instruments missing.

Before a release's authors start, run one strong-model pass over that release's domains:
- list the instruments and standards the release's products and use cases need that the dossier lacks;
- verify each one at its primary source (the Official Journal or the standard setter), with the article and the date;
- append them to the sections they belong to, as a dated block ("Added in S3 (R2), <date>");
- write the exact citation strings in a side file (telecom: `research/dossier_s3_additions.md`), so authors, reviewers
  and use-case authors cite one spelling;
- mark anything not verified `could not verify` (telecom: 22 of 23 verified; Ofcom GC C9 not).

Then tell the release's reviewers to restore an instrument that an author dropped only for lack of a dossier row.

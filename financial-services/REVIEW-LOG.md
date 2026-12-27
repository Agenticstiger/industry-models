# Review log

The expert review of every data product: what was wrong or thin in the first draft and what was changed, plus the questions the review could not settle and that the data owner should answer. Corrections are grouped by taxonomy domain.

**510 of 608 products revised.** Back to the [catalogue](README.md).

## Corrections

### 6 December 2026: two DORA structure fixes (pack 1.0.2)

Checked against the Official Journal texts. The key of DP571 and the columns of DP577 changed.

- DP571: ITS (EU) 2024/2956 identifies a function in B_06.01.0010 per LEI, licensed activity and function name, so `licensed_activity` joins the key and the grain: one row per business function, licensed activity, legal entity and assessment date. The uniqueness rule and the semantic primary entity follow.
- DP577: Delegated Regulation (EU) 2024/1772 sets two separate data-loss tests. Art. 9(5)(a) (impact on availability, authenticity, integrity or confidentiality) counts towards the two-or-more rule; Art. 9(5)(b) (successful, malicious and unauthorised access) makes an incident major on its own when critical services are affected (Art. 8(1)). One flag held both, so the Art. 8 rule could not be applied. `data_losses_threshold_met` now holds Art. 9(5)(a) only and the new `malicious_unauthorised_access_threshold_met` holds Art. 9(5)(b); the completeness rule, the Art. 8 accuracy rule and the semantic model follow.

### 24 November 2026: DORA citations (pack 1.0.1)

Checked against the Official Journal texts. Only wording changed; no key, grain, column, type or metric changed. The review notes below for DP571, DP575, DP576 and DP577 were corrected in place.

- DP577: the RTS on classification, Delegated Regulation (EU) 2024/1772, sets every materiality threshold in Art. 9(1) to (6) and the recurring-incident rule in Art. 8(2). The contract had cited the draft numbering (Art. 10 to 16). The Art. 8(1) rule now reads: critical services affected, and either the Art. 9(5)(b) threshold or two or more other Art. 9 thresholds. The draft's primary and secondary thresholds are gone. The initial-notification time limits now cite RTS (EU) 2025/301 Art. 5(1)(a), not the ITS.
- DP576: the major-incident reporting ITS, the source of the five high-level root-cause categories, is Implementing Regulation (EU) 2025/302. (EU) 2025/301 is a Delegated Regulation, the RTS on report content and time limits.
- DP571: in the B_06.01 codes of Implementing Regulation (EU) 2024/2956, licensed activity is B_06.01.0020 and the LEI is B_06.01.0040. The template has no B_06.01.0050, so the function description cites no column.
- DP575: the adopted ITS (EU) 2024/2956 names its templates B_xx.xx. The draft codes RT.xx.xx were replaced; the template numbers are unchanged.

## 1. Reference Data and Core Master Data

### DP001 FIBO Legal Entity Master

[Contract](bronze/dp001_fibo_legal_entity_master.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Removed gdpr from regs: the product holds legal-person attributes only, which sit outside the GDPR material scope.
- Set legal_name and registration_number to sensitivity none because both are published company-register data and over-classification blocked legitimate reuse.
- Made lei an fk to DP002 and added a unique key on lei so the GLEIF spine is joinable and one LEI cannot be mastered twice.
- Added sic_code as an fk to DP070 so consolidated exposure can be grouped by industry without a second lookup.
- Added entity_status_effective_date because a status with no effective date cannot support point-in-time exposure or KYC evidence.
- Added golden_record_flag so consumers can exclude non-surviving duplicate records produced by entity resolution.

Open questions for the data owner:

- Which source wins when the CRM legal name and the GLEIF legal name disagree for the same entity?
- Is last_verified_date maintained per attribute or only once for the whole record?

### DP002 LEI Directory Extract

[Contract](bronze/dp002_lei_directory_extract.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Corrected entity_status to the GLEIF values ACTIVE and INACTIVE; DISSOLVED and MERGED are expiry reasons, not statuses.
- Replaced the invented entity_category list with the GLEIF categories covering general entities, branches, funds, sole proprietors and public bodies.
- Added lei_registration_status, initial_registration_date and next_renewal_date so a consumer can tell a current LEI from a lapsed one.
- Fixed ultimate_parent_lei: GLEIF Level 2 records the ultimate accounting consolidating parent, not the ultimate beneficial owner held in DP004.
- Demoted both parent LEI columns from fk to attr because no product owns those column names; they are self references into this directory.
- Widened the jurisdiction regex to accept ISO 3166-2 subdivisions such as US-DE, which GLEIF publishes as the legal jurisdiction.
- Reclassified the product as public with ai open, since the GLEIF golden copy is open data and internal classification blocked agent use.
- Dropped record_hash filler, added managing_lou_lei and headquarters_country_code, and set latency to daily to match the golden copy.

Open questions for the data owner:

- Do we load the GLEIF Level 2 relationship file directly, or only the parent LEIs embedded in this Level 1 extract?
- Sole-proprietor records carry natural-person names: are they in scope here or routed to a GDPR-scoped product?

### DP003 Corporate Structure Hierarchy

[Contract](silver/dp003_corporate_structure_hierarchy.fluid.yaml) - silver - 12 columns before review, 14 after.

- Made ownership_percentage and voting_rights_percentage attributes: averaging ownership stakes across relationships or dates is meaningless.
- Made confidence_score an attribute for the same reason; a match score describes one link and must not be averaged into a group figure.
- Dropped verified_by_user_id: no product owns that key, and an officer identifier dragged natural-person data into a legal-person product.
- Removed gdpr from regs, which now holds legal-person relationships only and no natural-person data.
- Pinned both key columns to the DP001 legal_entity_id; the draft allowed either an LEI or an internal id, which makes every join ambiguous.
- Added ultimate_parent_legal_entity_id so group exposure can be rolled up without recursively walking the pair list.
- Added controlling_interest_flag to carry de facto control below a 50 percent stake, which percentages alone cannot express.
- Added consolidation_scope because the IFRS accounting perimeter and the CRR prudential perimeter of a group are not the same.

Open questions for the data owner:

- Should the verifying officer be recorded for audit, and if so in a separate stewardship log outside this product?
- How are stapled and dual-listed structures represented when two parents each hold no majority stake?

### DP004 Ultimate Beneficial Owner (UBO) Registry

[Contract](gold/dp004_ultimate_beneficial_owner_ubo_registry.fluid.yaml) - gold - 14 columns before review, 16 after.

- Added ownership_percentage as a DECIMAL(9,6) max measure and dropped ownership_threshold_met, because the 25 percent AMLD test is derivable from the stake but not the reverse.
- Added control_type and ownership_is_indirect so control by voting rights, other means or senior managing official is distinguishable from a direct shareholding.
- Added pep_flag and verification_source, the two attributes AML analysts need to triage and evidence a beneficial owner declaration.
- Replaced the free-text source_document_ref with kyc_document_id as a foreign key to the KYC Document Master (DP048).
- Dropped id_document_type and id_document_number_encrypted: identity document data is owned by DP048, so replicating it here breaches GDPR data minimisation.
- Cut retention from P10Y to P5Y, the AMLD Article 40 period for customer due diligence records.
- Removed fatca and crs from regs; controlling-person tax reporting is owned by the FATCA/CRS filing product DP477, not by this KYC registry.
- Added an ISO 17442 regex on controlling_entity_lei and set ubo_id sensitivity to pii because it identifies a natural person.

Open questions for the data owner:

- Does the registry keep superseded declarations, or does (ubo_id, controlling_entity_lei) hold only the current one?
- Is ownership_percentage the declared direct stake or the computed look-through interest when both are available?

### DP005 Intermediary Broker Master

[Contract](bronze/dp005_intermediary_broker_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced primary_regulator_code, whose enum contained the invented code BAFINRA, with regulator_id as a foreign key to the Regulator Directory (DP006).
- Added lei with an ISO 17442 regex, keyed to the LEI directory and declared unique, because MiFIR RTS 22 identifies executing and transmitting firms by LEI.
- Added country_code and dealing_capacity using the RTS 22 codes DEAL, MTCH and AOTC so routing can filter brokers by jurisdiction and capacity.
- Added systematic_internaliser_flag, which the routing logic needs in order to know whether the broker quotes as an SI under MiFID II.
- Renamed clearing_houses to ccp_ids and defined it as CCP identifiers owned by DP061 rather than free-text clearing house names.
- Made bic and legal_entity_id explicit foreign keys to the BIC master (DP024) and the legal entity master (DP001).
- Moved bian out of regs into standards as BIAN Party Reference Data Directory, since BIAN is a reference model and not a regulation.
- Dropped fca-handbook from regs because the product jurisdiction is EU and UK conduct rules do not bind this master.

Open questions for the data owner:

- Is a broker authorised in several countries one row, or one row per national authorisation?
- Who issues broker_id when a regulator file arrives before onboarding has created the legal entity?

### DP006 Regulator Directory

[Contract](bronze/dp006_regulator_directory.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Dropped primary_regulation_code: its enum was an invented code list and a regulator enforces many regulations, which supervision_scope already carries.
- Rebuilt submission_format_code so it lists only transport formats, because FINREP, COREP and BIRD are reporting frameworks and not file formats.
- Added submission_channel_type, since an endpoint URL alone does not tell operations whether to file by portal, API, SFTP or email.
- Renamed jurisdiction_country_code to country_code as a foreign key to the country master and made it optional for supranational bodies.
- Added jurisdiction_level so EU-level and international authorities are not forced into a single national country code.
- Added regulator_short_name and record_status so merged or dissolved authorities can be excluded from submission routing.
- Removed the invented reg slug bia and moved bian into standards, because BIAN is a reference model rather than a regulation.
- Dropped the free-text notes column, which cannot be queried and risks leaking personal data into an ai-open product.

Open questions for the data owner:

- Should xborder be true, given the directory holds non-EU authorities and endpoints outside the EEA?
- Which team owns re-verification of endpoints and mailboxes, and on what cycle?

### DP007 Counterparty Master

[Contract](silver/dp007_counterparty_master.fluid.yaml) - silver - 14 columns before review, 16 after.

- Credit limits are stocks, so both limit measures became measure:sum declared non-additive over effective_date instead of measure:max.
- Renamed credit_limit_local to credit_limit_amount and added currency_code as an fk to the ISO 4217 master, since a money amount without its currency cannot be aggregated.
- Dropped limit_approved_by_user_id: no product owns that key and an employee identifier would make this product personal data and force ai:restricted.
- Added lei and country_code as fks to the LEI directory and country master so counterparty exposure can be joined and grouped by domicile.
- Added internal_rating_grade and rating_agency, because an external rating code without its agency and scale is ambiguous and PD grades cannot otherwise be joined.
- Replaced the approved_netting_sets array with master_agreement_type, since close-out netting eligibility drives exposure rather than a list of agreement ids.
- Corrected exposure_method to the CRR methods SA_CCR, SIMPLIFIED_SA_CCR, OEM and IMM; CEM was retired when SA-CCR replaced it.
- Widened counterparty_type to include CCP, insurance and SPV, removed gdpr from regs as only legal-person data remains, and added four KPI metrics.

Open questions for the data owner:

- Should the approving credit officer be retained here for audit, which would make this product personal data and force ai:restricted?
- Are product-level sub-limits (settlement, pre-settlement, issuer) needed, or is one limit per counterparty and booking entity enough?

### DP008 Financial Instrument Base (FIRD)

[Contract](bronze/dp008_financial_instrument_base_fird.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Removed iso-20022 from regs: it governs financial messaging, while an instrument master follows ISO 6166, ISO 10962, ISO 10383 and MiFIR RTS 23.
- Renamed issuer_lei to issuer_id as an fk to the Issuer Master, because no product in the estate owns issuer_lei as a key.
- Added instrument_name, since no consumer or AI agent could read or verify a row without a human-readable instrument description.
- Added venue_mic as an fk to the exchange directory and issue_date, so the primary trading venue and the original tenor can be derived.
- Made isin optional and declared it unique, because OTC derivatives and loans carry no ISIN while a given ISIN must map to exactly one instrument_id.
- Added the ISO 10962 six-letter regex to cfi_code and replaced free-text instrument_type with a closed list of real instrument types.
- Renamed source_feed_code to feed_id as an fk to the market data feed admin product, and renamed the vague column status to instrument_status.

Open questions for the data owner:

- Which vendor feed wins when two feeds disagree on CFI, issuer or maturity for the same ISIN, and is that survivorship rule auditable?
- Do the vendor licences permit redistribution of these attributes to AI agents and to downstream consumers outside the EU?

### DP009 Equity Instrument Master

[Contract](silver/dp009_equity_instrument_master.fluid.yaml) - silver - 14 columns before review, 16 after.

- Corrected market_capitalisation_usd from measure:max to measure:sum declared non-additive over last_updated_date, since market cap is a snapshot stock.
- Made shares_outstanding_count an attribute, because share counts of different companies cannot be added and the sum carries no meaning.
- Replaced the invented liquidity_class values with mifid_liquid_flag, the real MiFID II liquid determination, and dropped alternative_tickers and next_earnings_date.
- Renamed issuer_legal_entity_id to issuer_id and industry_sector_code to gics_code, so both fks point at the products that actually own those keys.
- Renamed primary_exchange_mic to venue_mic and country_of_incorporation to issuer_country_code, matching the canonical keys used by sibling instrument products.
- Added currency_code and last_close_price so market capitalisation is verifiable, and turned dividend_yield_pct into a DECIMAL(9,6) attribute rather than an average.
- Added listing_status and share_class, without which suspended lines, non-voting shares and depositary receipts cannot be told apart for order routing.
- Changed class from public to internal, latency to daily and removed iso-20022 from regs, as licensed vendor market data is refreshed daily and this is not messaging data.

Open questions for the data owner:

- Which vendor is the primary source for shares in issue and market cap, and does its licence permit onward use by AI agents?
- Should delisted lines stay here with listing_status DELISTED, or move to a history product once settlement of open trades completes?

### DP010 Debt Instrument Master

[Contract](silver/dp010_debt_instrument_master.fluid.yaml) - silver - 13 columns before review, 16 after.

- Reclassified from confidential to internal: published bond terms are not commercially sensitive, and over-classification blocks legitimate desk and reporting use.
- Added coupon_type, rate_code and quoted_margin_bps so floating-rate notes can be identified and repriced instead of being forced into a fixed-coupon shape.
- Changed coupon_rate_pct to DECIMAL(9,6) with range 0..100 and sensitivity none, the percent convention for a published coupon.
- Replaced the invented day count codes with the FpML day count fractions actually used in fixed income accrual.
- Added issue_date, face_amount_outstanding and instrument_status so accrual start, issued size and lifecycle state are available to consumers.
- Dropped last_updated_date, minimum_denomination and settlement_lag_days as low-value filler to make room inside the 16-column budget.
- Declared face_amount_outstanding non-additive across effective dates and added three KPI metrics including the floating-rate share.
- Removed bronze DP008 from upstream under the layer rule and kept DP045 Issuer Master as the only defensible enrichment edge.

Open questions for the data owner:

- Is face_amount_outstanding versioned on every partial call, or only refreshed on the latest row per instrument?
- When the vendor feed and the prospectus disagree on day count or frequency, which source is the golden one?

### DP011 Corporate Bond Master

[Contract](gold/dp011_corporate_bond_master.fluid.yaml) - gold - 11 columns before review, 16 after.

- Renamed corporate_issuer_id to issuer_id so the foreign key points at the Issuer Master, the product that actually owns that key.
- Replaced the spread_over_bm_bps average measure with issue_spread_bps as an attribute, because spreads are not additive and a live spread belongs in market data, not a master.
- Moved the rating from issuer level to issue level and added rating_agency as a foreign key, since seniority changes the rating of the individual bond.
- Replaced the free-text sector enum with gics_code referencing the Global Industry Classification product.
- Added currency_code and face_amount_outstanding so outstanding size is available and money is never added across currencies.
- Added investment_grade_flag, next_call_date and maturity_date to support rating buckets, call analysis and maturity profiles.
- Dropped denormalised issuer_name and left coupon mechanics in DP010 to avoid a second golden source for the same terms.
- Lowered the class to internal, declared nominal outstanding non-additive over effective dates and added four KPI metrics.

Open questions for the data owner:

- Which agency rating wins when two agencies straddle the investment grade boundary for the same issue?
- Is the full call schedule needed, or is the next call date sufficient for portfolio and index analytics?

### DP012 Sovereign Bond Master

[Contract](gold/dp012_sovereign_bond_master.fluid.yaml) - gold - 11 columns before review, 16 after.

- Renamed sovereign_issuer_id to issuer_id so the foreign key resolves to the Issuer Master, which owns that key.
- Renamed issuer_country_code to the canonical country_code and pointed it at the Country Code Master.
- Removed accrued_interest_amount because accrued interest is a holding-level calculation owned by valuation and is meaningless summed across instruments.
- Added currency_code, since the auction and outstanding amounts were money columns with no currency to qualify them.
- Added nominal_amount_outstanding as the outstanding stock of each line and declared it non-additive across effective dates.
- Widened the auction volume to DECIMAL(24,6), renamed it last_auction_nominal_amount and made its latest-value semantics explicit.
- Added sovereign_debt_type, benchmark_flag, benchmark_tenor_label and issuance_method so bills, linkers and on-the-run benchmarks can be separated.
- Lowered the class to internal, renamed issuance_date to issue_date for consistency with DP010 and added four KPI metrics.

Open questions for the data owner:

- Who owns the on-the-run benchmark flag and its roll date, the rates desk or reference data operations?
- Should inflation-linked lines carry the daily index ratio here, or stay in market data alongside the reference index?

### DP013 Fund Master (Mutual/ETF)

[Contract](silver/dp013_fund_master_mutual_etf.fluid.yaml) - silver - 12 columns before review, 16 after.

- nav_per_share was measure:avg; averaging NAV per share across funds is meaningless, so it is now an attr typed DECIMAL(18,6).
- Added total_net_assets and shares_outstanding as the additive snapshots behind NAV, with a ratio metric that rebuilds NAV per share.
- Declared both new measures non-additive across as_of_date, because they are point-in-time snapshots rather than flows.
- custodian_id and fund_manager_id were fk columns no product owns; replaced by issuer_id pointing at the Issuer Master (DP045).
- nav_currency_code renamed currency_code and made an fk to the Currency Master (DP021) so amounts carry a governed ISO 4217 code.
- Added regulatory_regime, dealing_status and nav_calculation_frequency; the NAV schedule the taxonomy promises was missing entirely.
- Class lowered from confidential to internal: published NAV, net assets and charges of third-party funds are not commercial secrets.
- ISIN made mandatory and declared unique with as_of_date, pinning the grain to fund share class; inception_date dropped for room.

Open questions for the data owner:

- Is fund_id issued per share class or per umbrella fund in the golden source, and who owns the class-to-ISIN mapping?
- Are swing-priced NAVs stored as published only, or is the unswung NAV also needed for performance attribution?

### DP014 ETF Creation/Redemption Basket

[Contract](gold/dp014_etf_creation_redemption_basket.fluid.yaml) - gold - 10 columns before review, 15 after.

- Added basket_side to the key: creation and redemption baskets differ, so the old three-column key collided whenever both were held.
- Added constituent_market_value, constituent_weight_pct and delivery_type so an AP can value a basket and see what arrives as cash.
- Added creation_unit_size; without it every quantity is unusable, since figures are per creation unit and not per ETF share.
- Declared quantity, market value and cash amount non-additive across basket_date, as each row is a point-in-time basket snapshot.
- Removed mifid-ii from regs: an administrator basket file is not MiFID II conduct or transparency data, whereas UCITS rules apply.
- Replaced basket_effective_date and last_modified_ts with published_ts, dropping two near-duplicate dates of unclear precedence.
- cash_currency_code renamed currency_code and made an fk to the Currency Master (DP021); constituent_type added for basket lines.
- Added four KPI metrics, including the cash-in-lieu ratio market makers use to judge basket quality and transfer cost.

Open questions for the data owner:

- Are revised intraday basket versions retained or overwritten, and is the pre-open version the one AP orders are held to?
- Do creation and redemption baskets ever differ in constituents for the same fund and date, or only in the cash component?

### DP015 Derivative Contract Master

[Contract](silver/dp015_derivative_contract_master.fluid.yaml) - silver - 11 columns before review, 16 after.

- underlying_instrument_id was an fk no product owns; renamed underlying_id and demoted to attr because the identifier is polymorphic.
- Added upi as an fk to the UPI master (DP466), the ISO 4914 product identifier EMIR REFIT reporting requires for OTC contracts.
- Added ccp_id and venue_mic as governed fks so cleared versus uncleared and on- versus off-venue contracts can be told apart.
- effective_date renamed contract_start_date; it collided with effective_from_date, the version validity date used as the time column.
- Added effective_to_date so point-in-time joins select one version and notional is not double counted across superseded rows.
- notional_amount made optional and declared non-additive across effective_from_date; listed contracts size by the new contract_multiplier.
- notional_currency_code renamed currency_code with an fk to the Currency Master (DP021), and day_count_convention added for rate legs.
- Dropped cdm_version and renamed VANILLA_SWAP to INTEREST_RATE_SWAP in contract_type to match the ISDA product taxonomy.

Open questions for the data owner:

- For cross-currency contracts, which leg populates notional_amount and currency_code, and where is the second leg held?
- Does a novation or amendment create a new version row here, or a new instrument_id in the instrument base?

### DP016 Options Instrument Master

[Contract](gold/dp016_options_instrument_master.fluid.yaml) - gold - 11 columns before review, 15 after.

- Removed implied_volatility_pct: at-the-money volatility is intraday market data owned by DP246, not a versioned contract specification.
- Changed contract_multiplier from measure:avg to an attribute; averaging contract multipliers across option series is meaningless.
- Added effective_to_date so the effective-dated key can be queried point-in-time and the current version identified.
- Added isin, venue_mic and contract_status so listed series are identifiable, groupable by venue and filterable once expired.
- Added last_trading_date and made settlement_type mandatory; expiry and last trading date differ and drive exercise handling.
- Replaced mifid-ii with mifir: MiFIR RTS 23 governs option reference data, while MiFID II conduct rules do not apply here.
- Narrowed strike_price to DECIMAL(18,6) per the price convention and added ASIAN to exercise_style for averaging options.
- Renamed underlying_instrument_id to instrument_id and made venue_mic an fk so both joins land on keys a master product actually owns.

Open questions for the data owner:

- Does this master cover bespoke OTC options as well as listed series? Strike sensitivity and licence handling differ between the two.
- Who closes a specification version when a venue adjusts strike or multiplier intraday after a corporate action - the vendor feed or reference data ops?

### DP017 Futures Instrument Master

[Contract](gold/dp017_futures_instrument_master.fluid.yaml) - gold - 12 columns before review, 16 after.

- Removed daily_settlement_price: a daily mark is market data keyed by trade date, not part of an effective-dated contract specification.
- Changed contract_multiplier from measure:avg to an attribute; averaging contract sizes across series and delivery months is meaningless.
- Renamed underlying_index_id to instrument_id pointing at the instrument base: futures also reference rates, FX and commodities, not only indices.
- Reversed contract_month to YYYYMM so the key sorts chronologically; the previous MMYYYY pattern grouped every December together.
- Added venue_mic as an fk and isin so a delivery month is identifiable per exchange and in MiFIR RTS 23 and vendor feeds.
- Added settlement_type, contract_status and effective_to_date so physical delivery, expired months and version validity are explicit.
- Lowered class to internal and added mifir: exchange-published contract specifications are not confidential but do feed RTS 23 reporting.
- Added SINGLE_STOCK to underlying_type and made delivery_date mandatory as the delivery or final cash settlement date of every series.

Open questions for the data owner:

- Should index and volatility futures resolve their underlying to the Index Master by index_code rather than to the enterprise instrument base?
- Which source wins when the exchange rulebook and the vendor feed disagree on tick size after a contract specification change?

### DP018 Index Master

[Contract](bronze/dp018_index_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed mifid-ii: benchmark index definitions are governed by the EU Benchmarks Regulation, not by MiFID II conduct rules.
- Changed component_count from measure:avg to a snapshot sum and declared it non-additive across refresh dates.
- Added return_type: treating a price index as a total-return index misstates performance and derivative payoffs.
- Added index_status and benchmark_regulation_status so discontinued benchmarks and unauthorised administrators are visible before use.
- Replaced issuer_id with legal_entity_id: an index administrator is a legal entity, not a securities issuer, and that key is owned by DP001.
- Set index_name, weighting_scheme, component_count and inception_date to non-sensitive; published index methodology is not confidential.
- Added next_rebalance_date so pricing, tracking and rebalancing engines can anticipate constituent changes.
- Tightened vendor_license_status to three non-overlapping tiers and made currency_code an fk to the Currency Master.

Open questions for the data owner:

- Should constituent weights live here, or in a separate index composition product keyed by index code and rebalance date?
- Which feed is golden when two vendors publish the same index code with different methodologies or return bases?

### DP019 Economic Indicator Master

[Contract](bronze/dp019_economic_indicator_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Lowered class from confidential to internal and opened ai use, because published macro indicator metadata is not commercially sensitive.
- Removed the ecb regulation tag, since no ECB reporting obligation governs an inbound macro indicator definition master.
- Made series_id a plain attribute renamed source_series_code, because no product in the estate owns series_id as a key.
- Added reference_area_code and seasonal_adjustment_flag so a quoted figure such as HICP is identified unambiguously.
- Replaced release_day_of_month with next_release_ts, the scheduled release timestamp that model calendars actually consume.
- Added revision_expected_flag and series_start_date to support point-in-time vintages and backtest window checks.
- Reset calculation_method and the flag columns to sensitivity none, as publishers document methodology openly.
- Rewrote purpose to state one permitted AI use and its boundary, and constrained indicator_code with a regex.

Open questions for the data owner:

- When a publisher retires a series key, is indicator_code restated in place or superseded by a new row plus a mapping?
- Should point-in-time vintages of revised indicators live here or in a separate observation history product?

### DP020 Interest Rate Master

[Contract](bronze/dp020_interest_rate_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Dropped the closed five-value enum on the rate_code key, which excluded TONA, SARON, CORRA and every term or policy rate the bank uses.
- Split rate_type into benchmark_type and tenor_label, since the draft mixed rate family with tenor in a single enum.
- Renamed administrator_id to administrator_lei and gave it an ISO 17442 regex, keeping it an attribute because the LEI directory is keyed on lei alone.
- Made currency_code a foreign key to the currency master, and left replacement_rate_code an attribute as it points back into this same master.
- Added benchmark_status and bmr_registration_status so ceased or non-compliant benchmarks are visible before use.
- Added publication_lag_days and a regex on fixing_time_utc, because fixing schedules drive accrual and payment cut-offs.
- Lowered class to internal with ai open and removed the ecb tag, as benchmark conventions are published information.
- Rewrote purpose to name one permitted AI use and its boundary.

Open questions for the data owner:

- Who signs off replacement_rate_code when the fallback differs by product, for example loans versus derivatives?
- Should compounded in-arrears variants get their own rate_code or be derived from the overnight row at consumption?

### DP021 Currency Master (ISO 4217)

[Contract](bronze/dp021_currency_master_iso_4217.fluid.yaml) - bronze - 10 columns before review, 14 after.

- Widened the code regex and added code_standard, since ISO 4217 covers only fiat and metals while digital assets use tickers or ISO 24165 identifiers.
- Added iso_numeric_code, needed by card and legacy clearing formats that carry the numeric currency code rather than the alpha code.
- Added PRECIOUS_METAL and CBDC to currency_type, because XAU and XAG are ISO 4217 codes and a central bank digital currency is in scope.
- Widened decimal_places to 0..18, as the draft range of 0..8 cannot express ether or most token precision.
- Replaced the vague major_markets_flag with fx_liquidity_tier, so limits and pricing can distinguish G10 from exotic currencies.
- Added deliverable_flag and cls_eligible_flag and renamed settlement_cycle_days to fx_spot_settlement_lag_days, so settlement questions can be answered precisely.
- Replaced eu_member_currency_flag with legal_tender_country_codes and dropped blockchain_network, whose chain detail belongs in the tokenised asset master.
- Moved ISO 20022 from regs to standards and added currency_status, so withdrawn codes such as DEM stay resolvable for historical data.

Open questions for the data owner:

- Should digital tokens carry their ISO 24165 DTI here, or stay keyed by ticker with the DTI held in the tokenised asset master?
- Who owns fx_liquidity_tier and deliverable_flag, treasury or market risk, and how often are they re-certified?

### DP022 Country Code Master (ISO 3166)

[Contract](bronze/dp022_country_code_master_iso_3166.fluid.yaml) - bronze - 11 columns before review, 15 after.

- Removed gdpr, bsa and fincen from regs: the table holds no personal data and an EU country master is not a US BSA record.
- Replaced the boolean high_risk_jurisdiction_flag with fatf_listing_status using real FATF categories (increased monitoring versus call for action).
- Added eu_high_risk_third_country_flag so AMLD Article 18a enhanced due diligence can be driven from the EU list, which differs from the FATF list.
- Replaced sanctions_screening_required with sanctions_programme_scope and corrected primary_sanctions_list to real list names (UN, EU, OFAC SDN, OFSI).
- Added country_alpha3_code, currency_code as an fk to DP021 and iso_code_status so user-assigned codes such as XK are handled explicitly.
- Renamed kyc_tier_minimum to cdd_level_minimum with AMLD levels SIMPLIFIED, STANDARD, ENHANCED, and added onboarding_prohibited_flag.
- Dropped pep_jurisdiction_flag and last_sanctions_check_date as filler and re-grouped region_code onto UN M49 macro regions.
- Lowered class to internal with ai controlled: the table carries public code lists plus internal control settings, no commercial figures or PII.

Open questions for the data owner:

- Who owns the mapping from FATF and EU listings to cdd_level_minimum, and what is the SLA after a FATF plenary?
- Do sanctions on sub-national territories need ISO 3166-2 subdivision codes rather than country-level rows?

### DP023 Exchange Directory (MIC Codes)

[Contract](bronze/dp023_exchange_directory_mic_codes.fluid.yaml) - bronze - 10 columns before review, 15 after.

- Added mic_type and operating_mic: ISO 10383 publishes operating and segment MICs, and MiFIR reporting needs the segment while volumes group by the operating MIC.
- Replaced the invented venue_type list with the ISO 10383 market category code, which also drops the non-standard DARK_POOL value.
- Added the operator lei as an fk to DP002 and renamed operating_country_code to country_code as an fk to DP022; both fields are in the published MIC list.
- Replaced the two UTC session-time strings with local session times plus venue_timezone, because UTC session hours shift with daylight saving.
- Added mic_status and mic_creation_date so expired codes can be excluded and a trade date validated against the period the code was valid.
- Dropped settlement_system: its code list mixed CSDs with payment systems, and settlement placement is owned by DP060 and DP345.
- Replaced the vague transparency_flag with mifir_trading_venue_flag, the attribute that actually drives transparency and venue reporting.
- Removed iso-20022 from regs as it is a messaging standard rather than a regulation, keeping mifir and mifid-ii.

Open questions for the data owner:

- Do we need MIC expiry dates and segment reclassification history to restate transaction reports for earlier periods?
- Who curates asset_class_focus and session hours, given ISO 10383 publishes neither?

### DP024 Business Identifier Master (BIC)

[Contract](bronze/dp024_business_identifier_master_bic.fluid.yaml) - bronze - 10 columns before review, 15 after.

- Corrected the standard: ISO 9362 defines the Business Identifier Code, not a Bank Identifier Code, and BICs are also issued to corporates and market infrastructures.
- Renamed bank_name and bank_type to institution_name and institution_type, set the name to non-sensitive reference data, and widened the type list to CSDs, CCPs, payment institutions and corporates.
- Relaxed the BIC regex to allow an alphanumeric business party prefix, as permitted by ISO 9362:2022.
- Added bic8 and branch_code so branch records roll up to their head office instead of double counting institutions.
- Added lei as an fk to DP002 and country_code as an fk to DP022, with a rule that country_code equals characters five and six of the bic.
- Added city_name, national_clearing_code, bic_status and fin_connectivity_status, the fields a payments hub needs to route and to reject non-connected BIC1 records.
- Corrected preferred_clearing_system to real systems (T2, STEP2, RT1, TIPS, EURO1, CHAPS, FPS, CHIPS, FEDWIRE), since TARGET2 was replaced by T2 in 2023.
- Dropped branches_count as derivable, replaced the vague settlement_account_available with nostro_relationship_flag, and moved swift and iso-20022 from regs to standards.

Open questions for the data owner:

- Should correspondent_tier and the nostro flag live here or only in DP032, which owns the correspondent relationship record?
- Do we license the full BIC directory or only BICs seen in traffic, and who accepts the resulting coverage gap?

### DP025 Contact Information Master

[Contract](bronze/dp025_contact_information_master.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Renamed customer_ref to the canonical customer_id and pointed it at DP084, as no product owns a key called customer_ref.
- Added a nullable legal_entity_id (DP001) so corporate BILLING, LEGAL and TECHNICAL contacts can be tied to the client entity.
- Added contact_verification_status so the notification engine can suppress bounced, invalid or unverified contact points.
- Added consent_captured_ts to evidence when channel consent was obtained, as GDPR Article 7(1) accountability requires.
- Constrained email_address and phone_number to format rules and preference_language_code to ISO 639-1 lower-case codes.
- Replaced pecr with eprivacy in regs because PECR is the UK instrument while this product is EU-jurisdiction.
- Sharpened purpose to forbid inferring vulnerability, creditworthiness or marketing eligibility from contact data.

Open questions for the data owner:

- Does do_not_contact_flag suppress regulatory and service messages too, or marketing only?
- Who owns re-verification of BOUNCED email addresses, and after how many failed sends is a contact retired?

### DP026 Organization Direction Master

[Contract](silver/dp026_organization_direction_master.fluid.yaml) - silver - 13 columns before review, 16 after.

- Added legal_entity_id as an fk to DP001, without which unit figures cannot be consolidated to a reporting entity.
- Renamed business_unit_bian_code to business_line_code because its values are internal business lines, not published BIAN codes.
- Added org_unit_type so consumers can tell a division from a desk and stop a rollup at the right level.
- Added reporting_segment_code to support IFRS 8 operating segment reporting, the main Financial Control use of this product.
- Renamed jurisdiction_country to the canonical country_code as an fk to DP022, and reporting_currency to reporting_currency_code.
- Demoted parent_org_unit_id from fk to attr because it references this product's own org_unit_id, not another product's key.
- Removed dora from regs as no ICT resilience or critical-function register is held here, and added ifrs-8 instead.
- Declared org_unit_code as a second unique key and stated the grain as current state only, not a version history.

Open questions for the data owner:

- Is version history required for re-organisations, or is only current structure kept here?
- Can two units post to the same cost_centre_code, or is the mapping strictly one to one?

### DP027 BIAN Party Role Matrix

[Contract](silver/dp027_bian_party_role_matrix.fluid.yaml) - silver - 12 columns before review, 14 after.

- Renamed party_id to legal_entity_id and pointed it at DP001, the master that owns the key and the declared upstream.
- Added person_id as an fk to DP029, because a payment authority or consent signatory entitlement is held by a named individual.
- Demoted responsible_officer_id from fk to attr as no product owns that key, and reclassified it and person_id as pii.
- Set ai to restricted because the row now carries personal identifiers of both the entitlement holder and the approver.
- Changed entitlement_amount from measure:max to measure:sum and declared it non-additive over assignment_date, as a limit is a snapshot.
- Described role_code as a transaction role rather than a BIAN role code, since these values are not a published BIAN code list.
- Renamed entitlement_currency to the canonical currency_code and made it an fk to DP021.
- Added next_review_due_date and raised retention to P7Y so entitlement recertification can be evidenced.

Open questions for the data owner:

- Can one party_role_id carry entitlements in more than one currency, or is a row required per currency?
- Does a passed end_date revoke the entitlement automatically in the authorisation systems, or is a status change needed?

### DP028 BIAN Party Relationship Helper

[Contract](silver/dp028_bian_party_relationship_helper.fluid.yaml) - silver - 12 columns before review, 15 after.

- Replaced the unowned fks from_party_id and to_party_id with legal_entity_id against the legal entity master plus related_party_id, held as a plain attribute.
- Added related_party_type because the tail of an edge is often a natural person rather than a legal entity, so a single fk cannot cover it.
- Changed ownership_pct to the attribute direct_ownership_pct because averaging ownership percentages across graph edges is meaningless.
- Added voting_rights_pct, control_indicator, board_seat_count and a DIRECTORSHIP edge type so control and board-interlock tests are evaluable.
- Dropped effective_until_date because it duplicates relationship_end_date and no consumer can tell the two apart.
- Dropped metadata_json because its stated contents are now explicit columns and an ungoverned blob cannot be lineage-tracked.
- Added connected_group_id so edges roll up into groups of connected clients for large-exposure aggregation.
- Rewrote purpose to name the permitted AI use and its boundary, and added a unique key on endpoints, type and start date.

Open questions for the data owner:

- Should nominee and trustee arrangements be their own edge types rather than inferred from a gap between voting and equity percentages?
- Which voting or ownership threshold makes an edge binding for connected-client grouping under group credit policy?

### DP029 BIAN Person Helper

[Contract](bronze/dp029_bian_person_helper.fluid.yaml) - bronze - 14 columns before review, 15 after.

- Removed the raw biometric_template_encrypted blob and replaced it with biometric_reference_id, so GDPR Article 9 templates stay inside the biometric vault.
- Dropped gender_code because its M, F, X and U values are not a real code list and sex is not needed to verify an identity.
- Moved address, email and phone out to a contact_id foreign key on the Contact Information Master, which owns contact channels.
- Added nationality_country_code and residence_country_code, without which sanctions screening and CRS tax reporting cannot run.
- Split legal_name into family_name and given_names so sanctions and watchlist name matching can work on the components.
- Added national_id_token so the document number is actually held, as a vault token rather than in clear.
- Extended national_id_type with RESIDENCE_PERMIT, a routine KYC document in the EU.
- Rewrote purpose to state the permitted AI use and its boundary around biometrics and tokenized identifiers.

Open questions for the data owner:

- How is a person whose verification failed or is still pending represented, given identity_verified_date is mandatory?
- Who authorises de-tokenisation of national_id_token, and does the biometric vault run on the same retention clock?

### DP030 Market Data Switch Admin

[Contract](gold/dp030_market_data_switch_admin.fluid.yaml) - gold - 14 columns before review, 16 after.

- Renamed exchange_mic to venue_mic so the foreign key points at the exchange directory that actually owns the key.
- Turned vendor_code into the vendor_id foreign key, linking each feed to its third-party risk assessment for the DORA register.
- Made quality_sla_pct and max_latency_ms attributes named availability_sla_pct and latency_sla_ms, because contractual targets must not be averaged or maximised.
- Widened availability_sla_pct to DECIMAL(9,6) over 0 to 100, since a floor of 90 cannot express a breached or best-efforts feed.
- Replaced daily_message_volume_avg with expected_daily_message_volume, an additive capacity figure rather than an average of averages.
- Added feed_status, criticality_tier and distribution_mode, without which no one can administer, triage or entitle a feed.
- Removed mifid-ii and mifir from regs because a feed ingestion configuration is not MiFID conduct or transparency data, and dropped retention_days as platform governance metadata.
- Raised class to confidential and ai to controlled, as vendor SLA terms and licence seat counts are commercially sensitive.

Open questions for the data owner:

- When two feeds cover the same venue MIC, which product designates the golden source the platform routes from?
- Are licensed seat counts per vendor contract or enterprise-wide, since that changes how licence cost is allocated?

### DP031 Sub Custodian Agreement Master

[Contract](bronze/dp031_sub_custodian_agreement_master.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Renamed sub_custodian_id to counterparty_id and sub_custodian_bic to bic so both foreign keys point at owned keys in DP007 and DP024.
- Added legal_entity_id and country_code so agreements can be grouped by contracting entity and by market of safekeeping.
- Added asset_segregation_model because CSDR Article 38 omnibus versus individual segregation drives client-asset reporting.
- Replaced collateral_haircut_pct, which belongs in the haircut schedules DP041 and DP293, with intraday_credit_limit_amount.
- Widened annual_fee_amount to DECIMAL(24,6) and moved it from measure:avg to measure:sum declared non-additive over time.
- Renamed settlement_currency to currency_code and made it a foreign key to the ISO 4217 currency master DP021.
- Dropped t2s from regs as it is a settlement platform not a regulation, and added aifmd for depositary delegation duties.
- Made agreement_expiry_date optional because evergreen sub-custody agreements carry no contractual end date.

Open questions for the data owner:

- Where are the periodic sub-custodian due-diligence review dates mastered, given safekeeping rules require them but no column holds them?
- For tiered or bps tariffs, is annual_fee_amount a contractual minimum or a modelled estimate of the expected annual charge?

### DP032 Correspondent Bank Master

[Contract](silver/dp032_correspondent_bank_master.fluid.yaml) - silver - 14 columns before review, 16 after.

- Corrected the inverted definitions: nostro is our account held at the correspondent, vostro is their account held on our books.
- Added relationship_type so nostro-only, vostro-only and reciprocal relationships are explicit instead of inferred from empty account columns.
- Renamed correspondent_bank_bic to bic and settlement_currency to currency_code so both foreign keys hit the owned masters DP024 and DP021.
- Replaced the settlement_method enum, which mixed the SWIFT network with clearing systems, by scheme_code pointing at the scheme directory DP207.
- Added legal_entity_id, counterparty_id and country_code so relationships group by holding entity, credit counterparty and jurisdiction.
- Added aml_review_status and the aml reg because correspondent banking requires respondent due diligence before any payment is routed.
- Added nostro_target_balance_amount and intraday_credit_limit_amount as non-additive snapshot measures so the master carries fundable figures.
- Dropped correspondent_bank_name, vostro_iban, last_transaction_date, balance_sweep_flag and collateral_required_flag as duplicated or thin.

Open questions for the data owner:

- Are the nostro and vostro account identifiers mastered here or in the internal and external account masters DP035 and DP036?
- Does a WITHDRAWN aml_review_status automatically suspend routing, or must account_status be changed by operations as well?

### DP033 Reference Data Taxonomy

[Contract](bronze/dp033_reference_data_taxonomy.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Dropped dora from regs, which governs ICT resilience not metadata, and cited bcbs-239 whose principles actually require a data taxonomy.
- Dropped parent_taxonomy_code as pure duplication of the parent entry code, reachable by self-join on parent_taxonomy_id.
- Replaced free-text steward_team with org_unit_id, a foreign key to the organization master DP026, so accountability resolves.
- Added sensitivity_class so consumers derive masking and access treatment from the taxonomy instead of guessing per product.
- Added critical_data_element_flag to scope BCBS 239 critical data elements and to support a coverage metric.
- Added hierarchy_level with a bounded range so the concept tree can be traversed and depth anomalies detected.
- Declared usage_count a non-additive snapshot and added three KPI metrics, including the critical data element usage share.
- Added a unique key on taxonomy_code and taxonomy_version, since taxonomy_id is only a surrogate identifier.

Open questions for the data owner:

- Who approves the move from PROPOSED to ACTIVE, and may a DEPRECATED entry still carry a non-zero usage_count?
- Is sensitivity_class authoritative over the class declared in each data contract, or advisory guidance only?

### DP034 Metadata Registry

[Contract](silver/dp034_metadata_registry.fluid.yaml) - silver - 11 columns before review, 15 after.

- Replaced free-text owner_team with org_unit_id as an fk to the Organization Direction Master so ownership resolves to a real unit.
- steward_id was an fk that no product owns; it is now a plain attribute holding a pseudonymous employee reference.
- Added taxonomy_id and cde_id foreign keys so a term ties to its taxonomy node and to the critical data element inventory.
- Added personal_data_flag and version_number because GDPR scoping and definition versioning were both unanswerable before.
- Constrained data_type to the eleven logical types instead of free text, which was unusable for checking data contracts.
- Removed dora from regs: a business glossary is not an ICT third-party register; kept gdpr for personal-data scoping.
- Raised retention from P1Y to P10Y so the definitions behind historic regulatory reports stay reproducible.
- Declared term_name unique and left metrics empty, since a glossary row carries no measure to aggregate.

Open questions for the data owner:

- Are superseded definitions retained in a separate history product, or does the registry keep only the current version per term_id?
- Which forum signs off DEPRECATED to RETIRED moves, and what notice do downstream data products get before a term retires?

### DP035 Internal Account Master

[Contract](bronze/dp035_internal_account_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed account_number to gl_account_code so the chart-of-accounts code matches the key the GL Balance product (DP470) joins on.
- Added legal_entity_id as an fk to the legal entity master: GL accounts cannot be consolidated or eliminated without the owning entity.
- Added suspense_account_flag; the product is defined as holding suspense accounts but nothing in the draft identified one.
- Added normal_balance_side because the sign of any balance posted to the account cannot be interpreted without it.
- Added intercompany_flag so consolidation can find the accounts that must be eliminated at group level.
- Replaced free-text department_code with org_unit_id as an fk to the Organization Direction Master.
- Removed ifrs-9 from regs: a chart-of-accounts master holds no impairment or classification data; added finrep, which it maps to.
- Made currency_code an fk to the ISO 4217 currency master and declared legal_entity_id plus gl_account_code unique.

Open questions for the data owner:

- Is account_id unique across every ERP instance, or must each instance be namespaced before group consolidation?
- Who owns the mapping from the local chart of accounts to the group consolidation account, and is it in scope here?

### DP036 External Account Master

[Contract](bronze/dp036_external_account_master.fluid.yaml) - bronze - 11 columns before review, 13 after.

- Dropped last_validated_date: it duplicated last_verified_date, which is now the single as-of date of the latest verification.
- Renamed swift_code to the canonical bic and made it an fk to the BIC master so the holding institution resolves to a real row.
- Reclassified sort_code from pii to internal and normalised its regex to six digits: a sort code identifies a branch, not a person.
- Added an ISO 13616 regex to iban, since the product exists to hold validated formats yet imposed no format at all.
- Added currency_code as an fk to the currency master; an external account cannot be routed to without its account currency.
- Added counterparty_id as an fk to the Counterparty Master so AML screening can link an account to the onboarded party.
- Added account_holder_type, which drives name matching and the AML treatment of individuals against corporates.
- Cut retention from P10Y to P5Y to match AML record-keeping and stop over-retaining holder names; dropped the iso-20022 standard from regs and added gdpr.

Open questions for the data owner:

- Does a Confirmation of Payee mismatch set validation_status to FAILED, or is that outcome held only in the CoP product?
- How long after the last payment must the holder name be kept, given the five-year AML record-keeping limit?

### DP037 Holiday Calendar Master

[Contract](bronze/dp037_holiday_calendar_master.fluid.yaml) - bronze - 10 columns before review, 14 after.

- Split the single closure flag into trading_closed_flag and settlement_closed_flag because a venue can settle on a day it does not trade.
- Added currency_code and country_code as foreign keys so payment scheduling can be driven by currency holidays, not only venue closures.
- Added partial_session_flag and session_close_ts: early closes are the closures that break value-date logic most often.
- Replaced vague source_record_id and created_date with calendar_source and announcement_date, which consumers need for emergency closures.
- Widened holiday_type to real closure categories including EARLY_CLOSE and CURRENCY_HOLIDAY; STANDARD carried no meaning.
- Renamed affected_clearing_systems to affected_settlement_systems to match the settlement system code list used elsewhere.
- Added csdr to regs because the calendar drives intended settlement dates and CSDR cash penalty calculation.
- Rewrote purpose to name the permitted AI use, date computation, and its boundary of no write-back to the calendar.

Open questions for the data owner:

- Do venues with a Friday-Saturday weekend need explicit weekend rows, or will consumers hold the weekly schedule elsewhere?
- Should currency holidays be a separate calendar keyed on currency_code rather than carried on the venue row?

### DP038 Pricing Curve Master

[Contract](silver/dp038_pricing_curve_master.fluid.yaml) - silver - 11 columns before review, 16 after.

- Demoted forward_rate and the new discount_factor to attributes: averaging rates across tenors or curves is meaningless, so only zero_rate stays a measure and it is declared non-additive.
- Added pillar_maturity_date, day_count_convention and interpolation_method so a consumer can actually interpret and interpolate the curve.
- Added pillar_flag and market_quote_rate to separate market-quoted pillars from interpolated points and to allow a bootstrap reconciliation.
- Made currency_code a foreign key and added rate_code pointing at the Interest Rate Master so each curve names its benchmark index.
- Replaced the vague confidence_level and data_quality_flag with quote_source_type, which records real-price observability for FRTB.
- Extended tenor_label with 1W, 2Y, 7Y and 15Y pillars; a curve with no 2Y point cannot express the standard 2s10s slope.
- Removed ifrs-9 from regs because curve construction supports fair-value measurement rather than impairment, and raised retention to P10Y for capital model reuse.
- Renamed last_update_ts to market_snapshot_ts because consumers need the market observation time, not the ETL refresh time.

Open questions for the data owner:

- Does curve_id encode the CSA collateral currency, or is a separate discount basis column needed for cross-currency collateralised trades?
- Intraday curves are rebuilt several times a day; should a snapshot version join the key instead of overwriting the as-of-date row?

### DP039 Volatility Surface Master

[Contract](silver/dp039_volatility_surface_master.fluid.yaml) - silver - 11 columns before review, 16 after.

- Dropped skew_adjustment, which double counted the smile already inside implied_vol, and demoted underlying_spot_price to an attribute since spot is constant across the grid.
- Kept implied_vol as the only measure, declared it non-additive over as_of_date and bounded it to 0..500 percentage points because single-name vols exceed 100.
- Added strike_quotation_basis and strike_price: a strike label alone cannot be repriced, and delta and moneyness conventions are not interchangeable.
- Added expiry_date and forward_price, the two inputs needed to reprice an option, because a surface calibrates on forwards rather than spot.
- Replaced free-text source_market with a venue_mic foreign key to the exchange directory plus quote_source_type for FRTB real-price observability.
- Added vol_model so the parameterisation behind each node is auditable, and made interpolated_flag non-sensitive.
- Replaced the derived data_freshness_minutes with market_snapshot_ts, the actual market observation time.
- Removed ifrs-9 from regs, extended the tenor grid to eleven standard points, and raised retention to P10Y for capital model reuse.

Open questions for the data owner:

- Is surface_id already unique per underlying, making underlying_id redundant in the key, or do cross-asset surfaces share one id?
- Should delta-quoted FX surfaces sit here, given strike conventions differ by asset class, or in a separate product?

### DP040 Collateral Eligibility Master

[Contract](gold/dp040_collateral_eligibility_master.fluid.yaml) - gold - 12 columns before review, 16 after.

- Dropped csdr and sftr from regs because settlement discipline and SFT reporting do not govern an eligibility rulebook, and added emir for the bilateral margin RTS.
- Restated every percentage column as DECIMAL(9,6) with range 0..100 so haircuts, add-ons and limits share one unit convention.
- Replaced the vague market_risk_adjustment factor with fx_mismatch_add_on_pct, the currency-mismatch haircut add-on consumers actually apply.
- Added lcr_hqla_level, binding_framework_code and rating_scale_basis so each cell can be explained and tied to the LCR buffer.
- Added reuse_permitted and connected_issuer_excluded, the rehypothecation and wrong-way-risk rules every collateral consumer must honour.
- Dropped regulatory_approval_required as filler since it duplicated the governance review date without naming an approver or a status.
- Raised retention to P10Y to match the Basel and EMIR capital and margin audit window for past margin calls.
- Declared all four rate measures non-additive over as_of_date and added four haircut KPI metrics.

Open questions for the data owner:

- Should residual maturity bands enter the key? ECB and CCP haircuts vary by maturity, which a type-by-rating grain cannot express.
- When ECB, CCP and bilateral CSA eligibility disagree for one cell, do we store the tightest rule or one row per framework?

### DP041 Haircut Schedule Master

[Contract](gold/dp041_haircut_schedule_master.fluid.yaml) - gold - 11 columns before review, 16 after.

- Rebuilt the asset_class code list: FX, DERIVATIVE and REPO are transaction types, not collateral asset classes, so they were replaced by real collateral classes.
- Changed haircut_pct, fx_haircut_pct and concentration_limit_pct from avg to max measures, because an unweighted average of policy cells is meaningless.
- Replaced the invented volatility_multiplier with holding_period_scaling_factor, the Basel holding-period adjustment, kept as a per-unit attribute.
- Renamed minimum_holding_days to holding_period_days and added remargining_frequency, the two inputs that drive that scaling factor.
- Replaced approved_by_officer_id with org_unit_id, an fk to the approving unit in DP026, removing person data from a gold reference product.
- Added haircut_basis and haircut_source_framework so a consumer can tell market value from nominal and see which rulebook set the number.
- Added effective_to_date and schedule_version for bitemporal lookup and replay of historic margin calls, and dropped csdr and sftr from regs.
- Set all percentages to DECIMAL(9,6) range 0..100, declared them non-additive over as_of_date, raised retention to P10Y and added four KPI metrics.

Open questions for the data owner:

- Does the schedule need a residual maturity dimension? Supervisory haircuts differ by maturity bucket within one asset class and rating.
- When an internal and a CCP haircut differ for the same cell, which is published here and who may approve an override?

### DP042 Margin Agreement Master (CSA)

[Contract](bronze/dp042_margin_agreement_master_csa.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed fibo from regs because an ontology is not a regulation, and added emir, the EU rulebook that governs uncleared margin terms.
- Renamed agreement_currency to the canonical currency_code and made it an fk to the ISO 4217 currency master.
- Renamed variation_margin_method to vm_call_frequency, since DAILY, INTRADAY and WEEKLY describe a call frequency and not a method.
- Corrected the initial margin enum to the real options: SIMM, the standardised schedule, an approved internal model, or none.
- Added netting_set_id, the join every exposure and SIMM product needs, and flagged that no product yet owns the netting set master.
- Added agreement_status and master_agreement_type so consumers can exclude terminated CSAs and tell an ISDA from a GMRA or GMSLA.
- Added one_way_csa_flag and governing_law_country_code, the terms deciding whether the bank can call margin and net on close-out.
- Dropped rounding_amount as a margin-engine setting to stay inside the column budget, and made threshold and MTA additive snapshot measures.

Open questions for the data owner:

- No product owns netting_set_id as its own key; should a netting set master be created or does the CSA stay the owner?
- With csa_id alone as the key, amendments overwrite terms. Do consumers need dated history to replay past margin calls?

### DP043 Global Industry Classification

[Contract](bronze/dp043_global_industry_classification.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Corrected the key definition from a 10-digit code to the real GICS 2, 4, 6 and 8 digit structure and added a matching format rule.
- Changed parent_gics_code from fk to attr because no product owns that key; it is a self-referencing hierarchy pointer.
- Dropped sub_industry_code and sub_industry_name, which duplicate gics_code and gics_name on sub-industry rows.
- Added gics_structure_version and is_current so a code can be pinned to one GICS revision and live codes filtered.
- Added industry_name to complete the flattened sector, industry group and industry labels used in reporting.
- Added sic_code as a foreign key to DP070 to cross-walk GICS onto SIC-based supervisory taxonomies.
- Reclassified from public to internal because GICS is licensed content of S&P Dow Jones Indices and MSCI.
- Documented the 9999-12-31 high-date sentinel on retirement_date so active codes do not depend on nulls.

Open questions for the data owner:

- Does the GICS licence allow the full structure to be exposed to AI agents and to downstream vendors?
- Do consumers need prior GICS revisions kept alongside the current one, or only the live structure?

### DP044 Rating Agency Master

[Contract](bronze/dp044_rating_agency_master.fluid.yaml) - bronze - 9 columns before review, 13 after.

- Removed outlook and watch_status, which describe a rating assigned to an issuer or issue, not a notch on a published scale.
- Added rating_scale_type to the key, because S&P short-term codes B, C and D collide with long-term symbols so agency plus code is not unique.
- Replaced the loose rating_category values with INVESTMENT_GRADE, SPECULATIVE_GRADE, DEFAULT and NOT_RATED as consumers actually use them.
- Added broad_rating_grade so rating-banded haircut and eligibility schedules can join without parsing agency symbols.
- Added credit_quality_step for the ECAI mapping used in CRR capital rules, plus mapping_source to record where the mapping came from.
- Widened rating_numeric_score to 1..24 because the S&P long-term scale runs to 22 notches once default grades are counted.
- Lowered class from confidential to internal and opened AI use: published rating scales contain nothing commercially sensitive.
- Removed mifid-ii from regs, since a scale mapping is not MiFID II conduct data, and added lei as a foreign key to DP002.

Open questions for the data owner:

- Which ECAI mapping governs credit_quality_step where the CRR and Solvency II mappings differ for the same notch?
- Are national-scale and short-term ratings in scope here, or held in a separate master?

### DP045 Issuer Master

[Contract](silver/dp045_issuer_master.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the technical last_updated_date time column with a business as_of_date, because outstanding amounts must be stamped with the date they hold at.
- Declared both amounts and both instrument counts non-additive over time: they are snapshots, addable across issuers at one date only.
- Changed the two instrument counts from count_distinct to sum, since a stored count is summed across issuers, not counted distinctly.
- Renamed total_equity_issued to total_equity_market_value and defined it as market capitalisation, which equity issued is not.
- Added currency_code as the stated reporting currency of the amounts and dropped the vaguer primary_currency_code.
- Replaced free-text senior_unsecured_rating with rating_agency and rating_scale_code as foreign keys to the rating scale master DP044.
- Added lei, issuer_type and issuer_status for exposure aggregation and risk treatment, and made issuer_country_code the canonical country_code key to DP022.
- Removed emir from regs, as an issuer master is not derivatives trade reporting, and set issuer_name to non-sensitive since registered names are public.

Open questions for the data owner:

- Should country of risk be held next to country of incorporation for large-exposure and sovereign aggregation?
- Which agency prevails on a split senior unsecured rating, and is that hierarchy documented and approved?

### DP046 Tokenized Asset Master

[Contract](bronze/dp046_tokenized_asset_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced mifir with mica in regs: this master holds contract and ABI metadata, not the MiFIR RTS 23 instrument reference data owned by DP008.
- total_supply became an attribute because supply is denominated in each token unit, so summing it across unrelated tokens and decimal scales is meaningless.
- Renamed underlying_asset_id to instrument_id so the wrapped-asset link points at the Financial Instrument Base (DP008), which actually owns that key.
- Added issuer_id referencing the Issuer Master (DP045) so tokens can be grouped and explained by the entity that issued or controls the contract.
- Added regulatory_classification (ART, EMT, other crypto-asset, financial instrument) because the applicable regime drives custody eligibility.
- Added contract_upgradeable_flag and transfer_restriction_type, the two contract features that decide whether a custody transfer can safely settle.
- Renamed issued_date to deployment_date and dropped BRIDGED from token_status, which is a relationship between contracts rather than a lifecycle state.
- Lowered class to internal and marked the on-chain fields as none, since contract address, name, symbol and supply are publicly verifiable.

Open questions for the data owner:

- Is xborder still false when chain data and RPC nodes are replicated outside the EU?
- Who approves a new token contract, and what evidence is required before token_status becomes ACTIVE?

### DP047 Carbon Credit Master

[Contract](bronze/dp047_carbon_credit_master.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Dropped unit_code: mixing MWh energy certificates with tonnes of CO2 equivalent in one summable quantity is not additive, so the measure is now tCO2e only.
- Split offset_quantity into issued_quantity and retired_quantity because registry serial blocks are retired in parts, which a single quantity hid.
- Replaced retired_flag with credit_status so partial retirement, registry cancellation and buffer-pool credits can be told apart.
- Removed CCBA from program_code, a co-benefit standard rather than an issuing registry, and added the CDM and Puro registries.
- project_code became a dimension because no product in the catalogue owns a carbon project key, so it cannot be a foreign key.
- Added country_code referencing the Country Code Master (DP022) so offset exposure can be grouped by project host jurisdiction.
- Renamed verification_standard to verification_body_name and added mitigation_type and corresponding_adjustment_flag, which decide whether a credit backs a disclosed claim.
- Replaced dora with csrd in regs and extended retention to P10Y, since retirement evidence supports disclosed emissions under ESRS E1.

Open questions for the data owner:

- Does the registry feed split a partially retired serial block into child records, or restate it in place?
- Which book owns buffer-pool credits, and may they be used for client offset claims?

### DP048 KYC Document Master

[Contract](bronze/dp048_kyc_document_master.fluid.yaml) - bronze - 14 columns before review, 15 after.

- Renamed party_id to person_id so the foreign key points at the BIAN Person Helper (DP029), which owns that key; no party master owns party_id.
- document_number is now tokenized rather than plain pii: the clear number stays in the vault and is resolvable only by authorised KYC officers.
- verification_officer_id became the plain attribute verified_by_employee_id, marked pii, because no employee master in the catalogue owns that key.
- Added verification_id as a foreign key to the Identity Verification Report (DP085) so the evidence behind verified_flag is traceable.
- Added SUPERSEDED to document_status so a re-captured document can be excluded from the current view instead of appearing twice per person.
- Added RESIDENCE_PERMIT and BANK_STATEMENT to document_type, both standard customer due-diligence evidence that the draft omitted.
- Removed dora from regs and added amld, because this dataset is customer due-diligence evidence rather than ICT resilience data.

Open questions for the data owner:

- Where are legal-entity due-diligence documents held, given this master covers only natural-person documents?
- Does the five-year retention clock start at capture or at the end of the business relationship?

### DP049 AML Sanctions List

[Contract](bronze/dp049_aml_sanctions_list.fluid.yaml) - bronze - 11 columns before review, 14 after.

- Downgraded class from restricted to confidential with ai restricted: published OFAC, EU and UN lists are public data, and tipping-off attaches to hits and SARs, not to the list itself.
- Dropped the unowned fk source_list_id in favour of a source_list_code dim naming the real published list, plus source_record_id to reconcile row-for-row to the publisher.
- Added alias_names and date_of_birth, without which the list cannot support name screening or clear false positives on common names.
- Split the conflated sdnlist_program column into source_list_code and sanctions_programme, removing ENTITY_LIST which is a BIS Commerce list, not an OFAC list.
- Made country_code an fk to DP022 Country Code Master and lowered per-column sensitivity to reflect that the list content is published.
- Replaced the vague last_updated_date with source_publication_ts so consumers know which published list version was screened against.
- Added source_list_code plus source_record_id as an alternate unique key with reconciliation and volume-anomaly data quality rules.

Open questions for the data owner:

- Which authority prevails when OFAC and EU entries for the same party carry different effective dates?
- Is the UK OFSI list in scope for this US-jurisdiction feed, or sourced by the EU sibling product?

### DP050 Watchlist/Embargo Master

[Contract](silver/dp050_watchlist_embargo_master.fluid.yaml) - silver - 11 columns before review, 16 after.

- Added restriction_type and restriction_scope: knowing an entity is listed is useless to trade booking without knowing what is prohibited and how far the block reaches.
- Added restricted_isins so an entity-level listing can be enforced at instrument level by the booking gate rather than by a manual lookup.
- Moved the time column from the technical last_updated_date to effective_from_date, the business date the restriction takes effect.
- Replaced the free-text sanction_reason with a coded restriction_basis, keeping the MNPI signal usable for reporting and inside the information barrier.
- Added legal_entity_id and org_unit_id as real foreign keys so restrictions are scoped per booking entity and carry a named owning compliance unit.
- Removed regs fca-handbook, wrong for an EU-jurisdiction product, and mifid-ii, which governs conflicts conduct rather than restricted list maintenance; added mar.
- Corrected list_type and entity_type to internal restricted list vocabulary and dropped PEPS, which is a screening category and not a trading restriction.
- Dropped last_updated_date as redundant against last_verified_date and the effective date pair, freeing the column budget.

Open questions for the data owner:

- Who can release a booking blocked by a GREY_LIST entry outside compliance working hours?
- Does GROUP_WIDE scope follow the DP053 hierarchy as of trade date or as of the listing date?

### DP051 Employee Trading Policy Master

[Contract](bronze/dp051_employee_trading_policy_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the comma-separated restricted_securities string with an fk to DP050, so a policy row points at the bank restricted list instead of copying ISINs per employee.
- Turned holding_period_days from measure:max into an attribute: a mandated holding period is a policy parameter, and summing or averaging it across employees means nothing.
- Dropped SUPERSEDED from policy_status, which contradicted a primary key that holds only the rule currently in force per employee and policy type.
- Added person_category, because PDMRs, insiders, research analysts and general staff are governed by different personal dealing regimes.
- Added preclearance_required_flag and broker_id, the two controls surveillance needs to judge whether a personal account trade was permitted.
- Replaced restricted_list_flag with the watchlist_id fk, which says which list applies rather than only that one does.
- Renamed the blackout columns to current_blackout_start_date and end date, since this grain holds only the window in force and not the history.
- Added mar to regs for Article 19 managerial transactions, plus org_unit_id and effective_to_date so rules can be end-dated and explained by desk.

Open questions for the data owner:

- Where is the history of past blackout windows held, given this grain keeps only the window in force?
- Do contractors and secondees receive policy rows, or only permanent employees?

### DP052 Financial Instrument Taxonomy

[Contract](gold/dp052_financial_instrument_taxonomy.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced the invented cft_eligible_flag and the unsourced high_volatility_flag with the ISO 10962 cfi_code and a MiFID II complexity flag.
- Added taxonomy_node_code and taxonomy_node_path so the product actually carries the hierarchy that its name and purpose promise.
- Renamed regulatory_classification to mifir_instrument_class and moved its enum onto real MiFIR classes including SFP and ETC_ETN.
- Added emir_asset_class and issuer_id so derivative scoping and issuer roll-ups work without leaving the product.
- Demoted isin from fk to attr: no product in the index owns isin as a single-column key, and it is empty for OTC instruments.
- Raised class from public to internal: the bank's own classification assignments are not public reference data.
- Dropped structured_product_flag as redundant with the MiFIR SFP class and added classification_method for override governance.
- Added emir to regs because the product now carries the derivative scoping used for EMIR reporting populations.

Open questions for the data owner:

- Is instrument_id venue-scoped, so a dual-listed share appears once per venue and the same ISIN repeats across rows?
- Who approves MANUAL_OVERRIDE classifications, and may an override survive a new taxonomy_version unreviewed?

### DP053 Legal Entity Hierarchy Graph

[Contract](gold/dp053_legal_entity_hierarchy_graph.fluid.yaml) - gold - 10 columns before review, 15 after.

- Ownership, control and voting percentages were measure:avg; averaging a stake across graph edges is meaningless, so they are now attributes.
- Dropped control_pct as redundant with voting_pct and the CONTROL relationship type, which already carry the control assertion.
- Added ultimate_parent_entity_id, effective_ownership_pct and hierarchy_depth so consolidated roll-up works without re-traversing the graph.
- Added prudential_scope_flag to separate the CRR prudential consolidation scope from the IFRS accounting method.
- Added child_lei and relationship_source_code so every edge can be reconciled to GLEIF Level 2 relationship records.
- Removed gdpr from regs: entity-to-entity ownership edges hold no personal data, natural-person owners live in the UBO registry DP004.
- Declared hierarchy_depth non-additive over as_of_date and added the one KPI the edge grain actually supports.

Open questions for the data owner:

- Should parent_entity_id and child_entity_id be renamed to the canonical legal_entity_id form used by DP003 so joins are unambiguous?
- Is effective_ownership_pct recomputed for the whole graph daily, or only for chains whose direct percentages changed?

### DP054 Brokerage Fee Schedule

[Contract](bronze/dp054_brokerage_fee_schedule.fluid.yaml) - bronze - 12 columns before review, 16 after.

- fee_amount was measure:avg; averaging a rate card across bands and venues is meaningless, so all fee values are now attributes.
- Split the single DECIMAL(18,8) fee value into fee_amount in currency_code and fee_rate_bps, so money and ad-valorem rates stop sharing one column.
- Added broker_id as an fk to the Intermediary Broker Master: a brokerage fee schedule without its broker cannot be billed or compared.
- Added fee_type_code and liquidity_indicator to the primary key; without them one schedule, venue and band holds several distinct rows.
- Added volume_band_basis and widened the band bounds to DECIMAL(24,6), because venues band on traded notional as well as trade count.
- Added asset_class_code, since execution and clearing tariffs differ by asset class within the same venue and schedule.
- Replaced rebate_flag with the maker/taker indicator and a signed fee value, which say how much rather than merely whether.

Open questions for the data owner:

- Do any venue tariffs apply per-order minimum or maximum charges, or monthly caps, that this band structure cannot represent?
- Over what period is the client volume measured for band selection: calendar month, rolling month, or contract year?

### DP055 Tax Treaty Master

[Contract](bronze/dp055_tax_treaty_master.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Added income_type, beneficial_owner_type and effective_from_date to the primary key, because treaty rates differ by income article, owner type and version.
- Reclassified both rate columns from measure:avg to attributes, since averaging statutory or treaty withholding rates across treaty rows is meaningless.
- Renamed withholding_rate_pct to statutory_rate_pct and reduced_rate_pct to treaty_rate_pct and widened both to DECIMAL(9,6), the house percent type.
- Replaced free-text exemption_condition and the redundant exemption_flag with structured ownership_threshold_pct, min_holding_period_days and documentation_required.
- Added relief_mechanism, reclaim_deadline_months and treaty_status so custody can tell relief at source from a refund claim and respect filing deadlines.
- Removed crs and gdpr from regs: CRS is account-holder information exchange and this product holds no personal data, leaving FATCA chapter 3 rate use.
- Lowered class from confidential to internal and opened ai use, because published treaty and domestic statutory rates are public reference data.

Open questions for the data owner:

- Are collective investment vehicle rates held here, or resolved in the custody tax engine outside this master?
- Who owns the principal purpose test assessment when a treaty rate is claimed through a holding company?

### DP056 Data Dictionary Attributes

[Contract](silver/dp056_data_dictionary_attributes.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed lineage_product_id to product_id and pointed it at the Enterprise Data Mesh Index, so the foreign key resolves to an owned key.
- Replaced the unowned fk table_name with the plain attribute physical_table_name, because no product in the estate owns a table name.
- Added cde_id, term_id and schema_id foreign keys linking each attribute to the CDE inventory, the glossary and its registered schema.
- Replaced free-text owner_team with org_unit_id, a foreign key to the Organization Direction Master, so ownership is resolvable.
- Added is_nullable and masking_policy_code, without which the stated schema validation and masking enforcement cannot be executed.
- Moved the time column from created_date to last_modified_date, the date that advances with the row and drives change capture.
- Dropped business_name, which duplicates the glossary term, and renamed the vague description column to attribute_definition.
- Extended the data_type enum with BIGINT and DOUBLE so it matches the platform logical type vocabulary exactly.

Open questions for the data owner:

- Must superseded attribute definitions be retained as BCBS 239 lineage evidence, or is current state sufficient?
- Who arbitrates when a product owner and the privacy office disagree on an attribute sensitivity_level?

### DP057 Data Privacy Policy Master

[Contract](bronze/dp057_data_privacy_policy_master.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Renamed the key column data_field_id to attribute_id so the policy joins to the Data Dictionary (DP056), which owns that key.
- Replaced created_date as the time column with effective_from_date and effective_to_date, because a policy decision must be evaluated as of its effective date.
- Added enforcement_action, the missing column the policy-as-code engine needs in order to know what to do with a field.
- Added permitted_purposes and transfer_mechanism so purpose limitation and Chapter V transfer restrictions become machine-enforceable.
- Replaced retention_period_months, arbitrarily capped at 120, with an ISO 8601 duration matching the platform retention vocabulary.
- Dropped field_name, which duplicates the data dictionary, and free-text deletion_process, now carried by enforcement_action and retention_period.
- Dropped data_subject_right: rights apply to all of a subject's data, so a single-valued enum forced an arbitrary choice per field.
- Corrected the regulatory_requirement enum, which mixed obligations with the lawful basis CONSENT, and added policy_version_id linking to the Rego repository.

Open questions for the data owner:

- Does this master also cover CCPA and CPRA, or will a separate jurisdictional policy set be added for US data?
- When provisions conflict on one attribute, does the most restrictive action win or does policy precedence decide?

### DP058 Consent Definition Master

[Contract](bronze/dp058_consent_definition_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Dropped data_categories: a comma-separated duplicate of consent_scope that no consumer can join or validate.
- Removed the enum from consent_type_name and moved the real classification into consent_service_type (AIS, PIS, CBPII, VRP).
- Added lawful_basis_code with the six GDPR Article 6 bases, so consent is not assumed to be the only lawful basis.
- Renamed consent_status to template_status: it describes the template, not a customer grant, which lives in DP086 and DP087.
- Renamed renewal_frequency_days to reauthentication_interval_days and documented the PSD2 RTS 180-day AIS reconfirmation.
- Added sca_required_flag and customer_revocable_flag, the attributes a consent journey must read before offering a template.
- Added effective_to_date so a superseded template version can be resolved point-in-time against a historic grant.
- Tightened version to range 1..999 because an open-ended range is not a checkable constraint.

Open questions for the data owner:

- Who sets effective_to_date on supersession: the privacy office or the consent platform when the successor version goes live?
- Do VRP sweeping templates inherit the 180-day AIS reconfirmation rule, or are they exempt as payment consents?

### DP059 Notification Template Master

[Contract](bronze/dp059_notification_template_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added language_code to the key: with one row per template and channel the same template could not hold its English and German variants.
- Made effective_from_date the time column, because last_updated_date is a technical audit stamp rather than the business as-of date.
- Renamed content_type to communication_intent_code, whose values are sending intents (marketing, regulatory, OTP) and not message formats.
- Added content_format for the actual rendering format, the attribute the misnamed content_type pretended to hold.
- Added consent_type_id as a foreign key to DP058 so a marketing send can be tied to the consent that authorises it.
- Added opt_out_permitted_flag: regulatory notices and one-time passcodes must not be suppressible and consumers had no way to tell.
- Renamed character_limit to max_content_length_chars and widened the range, since letter and email bodies exceed 5000 characters.
- Added effective_to_date so a superseded version can be resolved point-in-time when a past dispatch is disputed.

Open questions for the data owner:

- Is template_version shared across all language variants of a family, or versioned independently per language?
- Who signs off REGULATORY templates before they go ACTIVE, and is that approval evidence retained for the full seven years?

### DP060 Settlement Venue Directory

[Contract](bronze/dp060_settlement_venue_directory.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced settlement_dpid, described only as BIC-like, with the canonical bic column and a foreign key to the BIC master DP024.
- Split connectivity_protocol: messaging_standard_code now carries ISO 20022 or ISO 15022, and T2S participation became its own flag.
- Added standard_settlement_cycle_code, without which an expected settlement date cannot be derived for the venue.
- Added legal_entity_id and regulator_id foreign keys, tying each venue to its operating entity and its competent authority.
- Made country_code a foreign key to the ISO 3166 country master DP022 instead of a free-standing dimension.
- Added csdr_authorised_flag and linked_venue_codes, the CSDR facts that settlement routing actually depends on.
- Dropped contact_email and established_date as filler: contacts belong to DP025 and a founding date routes nothing.
- Renamed settlement_currency to settlement_currency_codes and declared bic as a second unique key of the directory.

Open questions for the data owner:

- Which source is authoritative for CSD links: the ESMA register, the depository own disclosure, or the custody network team?
- Should T2S participation be held per currency, given that non-euro settlement at the same venue happens outside T2S?

### DP061 Central Counterparty (CCP) Master

[Contract](bronze/dp061_central_counterparty_ccp_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the vague ccp_code with lei, since EMIR registers and COREP large-exposure reporting identify a CCP by its LEI.
- Added emir_authorisation_status and is_qualifying_ccp because Article 14 or 25 status and QCCP status drive clearing eligibility and the trade-exposure risk weight.
- Dropped default_fund_contribution_pct: averaging a percentage parameter across CCPs is meaningless and the participant-level figure belongs to DP315.
- Added prefunded_default_fund_amount, initial_margin_held_amount and currency_code so CCP financial resources can be sized and compared.
- Declared the default fund, margin held and member count measures non-additive over last_updated_date because all three are snapshots.
- Reworked the margin_model_type enum, which mixed the Basel terms STANDARDISED and MODEL_BASED into CCP margin methodologies.
- Added margin_period_of_risk_days and dropped establishment_date, which no clearing or risk consumer uses.
- Made country_code a foreign key to the country master and declared lei as a second unique key of the table.

Open questions for the data owner:

- Who is golden source for is_qualifying_ccp when the CCP self-attestation and Treasury capital policy disagree?
- Are the default fund and margin figures reloaded each quarterly disclosure, or only at annual CCP review?

### DP062 Market Identifier Code Graph

[Contract](gold/dp062_market_identifier_code_graph.fluid.yaml) - gold - 10 columns before review, 12 after.

- Replaced the invented segment_tier ladder with target_venue_type carrying the MiFID II venue classes RM, MTF, OTF and SI.
- Dropped is_systematic_internaliser, now that an SI target is stated once in target_venue_type instead of in two places.
- Added pretrade_transparency_waiver with the four MiFIR Article 4 waivers, which is what actually makes a segment dark.
- Relabelled relationship_type to the ISO 10383 operating-to-segment hierarchy plus successor, affiliate and routing links.
- Added country_code and lei so a target venue can be tied to its jurisdiction and its operating legal entity.
- Added routing_eligible so the smart order router can filter this graph instead of keeping a second configuration store.
- Dropped the free-text description column, which held no rationale any consumer could act on.
- Declared the product measure-free with no KPI metrics, because an edge table has nothing to aggregate.

Open questions for the data owner:

- Should effective_from_date join the key so a venue link that lapses and is re-established is versioned rather than overwritten?
- Who owns routing_eligible, execution engineering or reference data, and how fast is it withdrawn when a venue is suspended?

### DP063 BIAN Service Domain Directory

[Contract](bronze/dp063_bian_service_domain_directory.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Removed owner_email: a named individual mailbox is personal data and would force this open directory to restricted AI use.
- Replaced free-text owner_team_name with org_unit_id as a foreign key to the organisation master, so ownership is a key not a string.
- Added business_criticality and recovery_time_objective_minutes, the two facts the DORA register of information cannot be built without.
- Fixed sla_availability_target_pct from range 99..100 to 0..100, since non-production and standard tier services commit far less.
- Made recovery_time_objective_minutes a max measure and left the availability target as an average, as neither may ever be summed.
- Moved the time column to last_reviewed_date, because a health check timestamp is telemetry and not the as-of date of a register entry.
- Split the single BIAN reference into bian_service_domain_name and bian_business_area so the capability map can roll up.
- Dropped established_date as filler and raised retention from P5Y to P7Y to match other supervisory register records.

Open questions for the data owner:

- Is this register the authoritative DORA register of information, or must it reconcile to one kept by operational resilience?
- Who approves a change of business_criticality, and is resilience testing evidence required before a longer RTO is accepted?

### DP064 SLA Commitment Record

[Contract](silver/dp064_sla_commitment_record.fluid.yaml) - silver - 12 columns before review, 15 after.

- Renamed product_or_service_id to product_id and pointed it at the enterprise data mesh index so the foreign key resolves to a real owner.
- Added domain_id so SLA coverage and breaches can be grouped by the data domain accountable for the product.
- Added measurement_window because an availability target is uninterpretable without the period it is measured over.
- Added max_data_staleness_minutes: a data product SLA commits to freshness, not only uptime and API latency.
- Added recovery_point_objective_minutes beside RTO, since DORA continuity and resilience testing require both.
- Renamed latency_p99_ms to latency_p99_target_ms because the column holds a contractual commitment, not observed performance.
- Retyped availability_target_pct to DECIMAL(9,6) range 0..100 with min aggregation; averaging contractual targets across services is meaningless.
- Dropped service_name as filler duplicated from the mesh index and declared every target measure non-additive over effective_from_date.

Open questions for the data owner:

- Does this register also cover application and platform SLAs, or only data products registered in the enterprise mesh index?
- Who approves a downgrade of an availability target, and is the prior version kept as SUPERSEDED rather than updated in place?

### DP065 Geographic Risk Rating

[Contract](silver/dp065_geographic_risk_rating.fluid.yaml) - silver - 12 columns before review, 15 after.

- Removed gdpr from regs: the product holds only country-level assessments and no personal data, so GDPR does not bite.
- Added fatf_listing_status and eu_high_risk_third_country_flag, the two public listings that actually drive enhanced due diligence.
- Added sanctions_regime_codes because a boolean flag does not tell a consumer whose sanctions apply to the jurisdiction.
- Reset the sanctions and FATF attributes to sensitivity none: they derive from public lists, not confidential internal judgement.
- Renamed transaction_monitoring_enabled to enhanced_monitoring_required so it names the policy consequence, not a system switch.
- Added previous_aml_risk_rating so a downgrade is visible without a self-join, and next_review_date to police the 31 day freshness window.
- Added methodology_version for score explainability and constrained assessment_source to an enum instead of free text.
- Dropped country_name, fatca_reporting_required and last_updated_ts as duplication or tax scope, and declared the score non-additive across assessment dates.

Open questions for the data owner:

- Who may override a vendor country rating, and is an override stored as its own row or as an attribute of the vendor assessment?
- Does the EU high-risk flag follow the AMLD list only, or also the internal prohibited-country list used by onboarding?

### DP066 Product Master (Retail)

[Contract](bronze/dp066_product_master_retail.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added currency_code as a foreign key to the currency master: annual_fee and minimum_balance_amount were money amounts with no currency.
- Added representative_apr_pct, because one rate column cannot carry both the AER earned on deposits and the APR charged on lending products.
- Retyped interest_rate_aer_pct to DECIMAL(9,6) and switched it to max, since averaging catalogue rates across products means nothing.
- Renamed minimum_balance to minimum_balance_amount and moved both money columns to DECIMAL(24,6) per the money convention.
- Renamed last_updated_date to terms_effective_from_date so the time column says when the quoted terms took effect, not when the feed ran.
- Reclassified the master as internal and marked the four commercial figures internal, because it also holds pilot and withdrawn pricing.
- Moved FIBO and BIAN out of regs into standards, where alignment frameworks belong, and added minimum_term_months and deposit_guarantee_covered.
- Declared product_code unique and added four catalogue metrics for best rate, cheapest borrowing, highest fee and lowest entry balance.

Open questions for the data owner:

- Are rate and fee changes versioned here, or must a separate history product be used to reconstruct the terms in force on a past date?
- Where is the boundary with the commercial product master when the same product is sold to both consumers and sole traders?

### DP067 Product Master (Commercial)

[Contract](bronze/dp067_product_master_commercial.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added currency_code as an fk to the Currency Master because facility amounts were stated with no currency and could not be compared.
- Renamed minimum_facility_size to minimum_facility_amount at DECIMAL(24,6) and added maximum_facility_amount so the facility band is complete.
- Added arrangement_fee_pct as an attribute; fee rates are not additive, so they must not be declared as measures.
- Added org_unit_id as an fk to the Organization Direction Master so every product resolves to an owning business line.
- Added ESTR to pricing_basis_code because EU commercial facilities also price off the euro short-term rate.
- Added SUSPENDED to product_status; products are commonly closed to new sales long before formal withdrawal.
- Added a code regex to product_code and declared it a second unique key, as operational systems join on it.
- Added three KPI metrics (lowest active spread, largest facility ceiling, spread band width) so pricing questions are answerable.

Open questions for the data owner:

- Do withdrawn products retain their last approved pricing band, or is the band cleared on withdrawal?
- Is product_code unique enterprise-wide, or only within the owning business unit and booking system?

### DP068 ESG Rating Master

[Contract](silver/dp068_esg_rating_master.fluid.yaml) - silver - 11 columns before review, 16 after.

- Replaced rating_vendor with primary_vendor_code and contributing_vendor_codes: several vendors rate one entity, so the stated key was not unique.
- Removed esg from regs because it is a domain tag, not a regulation; SFDR and CSRD are the rules that bind this data.
- Added gics_code as an fk to the industry classification master, since ESG scores are industry-relative and do not compare across peer groups.
- Added vendor_score_dispersion to expose vendor disagreement, the main quality risk in any consolidated ESG rating.
- Added methodology_version and severe_controversy_flag: score series break on methodology changes and controversies drive exclusion decisions.
- Corrected data_completeness_pct to DECIMAL(9,6) and dropped rating_confidence_level, which dispersion and completeness supersede.
- Renamed vendor code REFINITIV to LSEG and added SPGLOBAL and INTERNAL for in-house proxy assessments.
- Declared every score measure non-additive over rating_date and added four KPI metrics for portfolio ESG questions.

Open questions for the data owner:

- Which vendor wins when contributing scores disagree beyond tolerance, and is that override recorded per entity?
- May unrated private counterparties carry an INTERNAL proxy score, and must proxies be excluded from SFDR disclosure?

### DP069 System of Record Directory

[Contract](bronze/dp069_system_of_record_directory.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced free-text system_owner with org_unit_id, an fk to the Organization Direction Master, so ownership resolves to a real key.
- Repointed data_custodian_id, a key no product owns, to domain_id from the Data Mesh Ownership Directory.
- Renamed data_domain_code to cde_category_code because it classifies the kind of data, not the owning domain.
- Added system_id so source systems join on a stable identifier instead of a display name that changes at every rebrand.
- Added bcbs239_in_scope_flag and regulatory_report_codes so the reporting impact of a source outage is traceable.
- Added next_certification_due_date to make overdue certifications detectable without a separate policy lookup.
- Corrected sla_availability_pct to DECIMAL(9,6) and scoped its KPI to production hosts, where a target is meaningful.
- Declared cde_name a second unique key and added DR to host_environment for disaster-recovery instances.

Open questions for the data owner:

- Can an element have two systems of record during a migration, and if so how is the primary source chosen?
- Who signs certification off: the system owner, the data mesh domain, or second-line data governance?

### DP070 Standard Industrial Classification

[Contract](bronze/dp070_standard_industrial_classification.fluid.yaml) - bronze - 11 columns before review, 13 after.

- Added version_code to the primary key because the same numeric code means different industries in UK SIC 2007 and US SIC 1987, so sic_code alone was not unique.
- Widened the sic_code regex to two to five digits so UK SIC 2007 subclasses such as 64191 and higher hierarchy levels are accepted, not only four-digit US codes.
- Removed the NAICS vintages from version_code, which now lists SIC scheme vintages only, since the NAICS vintage belongs to the mapped naics_code column.
- Added nace_code, the NACE Rev. 2 economic activity code that EU counterparty reporting needs, which the draft omitted entirely.
- Replaced the vague economic_subsector with code_level and parent_sic_code so sector roll-ups are computable from the scheme hierarchy.
- Dropped geographic_scope and renamed issuer_country_code to country_code as an fk to the Country Code Master, removing two overlapping jurisdiction fields.
- Dropped naics_description as filler, added mapping_source and made mapping_status mandatory so cross-walk provenance is always explicit.
- Raised retention to P10Y because code vintages must outlive the regulatory reports built on them, and dropped the FIBO and BIAN labels from regs as they are standards.

Open questions for the data owner:

- Is UK SIC 2007 the authoritative scheme for EU counterparty reporting, or must NACE Rev. 2 be mastered here as a keyed scheme of its own?
- Who owns the internal high-risk industry flag used by AML screening: this reference product or a separate compliance policy product?

### DP511 Customer Account and Mandate Register

[Contract](silver/dp511_customer_account_and_mandate_register.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain is one row per account, party, role and effective-from date (SCD2): a party with two roles on one account, or a mandate whose limit changes, gets separate rows and history is kept.
- party_role_code uses ISO 20022 acmt AccountParties element names plus MndtHldr from acmt.017 OperationMandate; trust-only Granter, Settlor, Protector and RegisteredShareholderName were left out.
- Mandate terms (mandate_id, required_signature_count, max_amount_per_transaction, currency_code) follow acmt.017 OperationMandate MndtId, ReqrdSgntrNb and Authorisation MaxAmtByTx.
- AMLR Art 22 verification of persons acting on behalf of the customer is evidenced by authority_verified_flag, verification_id (DP085) and kyc_document_id (DP048) instead of a free-text note.
- ownership_share_percent is carried for owner roles so the DGS single customer view (DP554) can split joint accounts; a contractual split kept as an attribute, checked to sum to 100, never aggregated.
- Names, addresses and identity documents are not repeated: DP512 owns the customer, DP029 the person, DP048 the documents; only product_id is carried so holdings can be read without joining DP035.
- The current version carries effective_to_date 9999-12-31, the same high-date SCD2 convention as DP512, so account-party and customer versions join point-in-time without null handling.

Open questions for the data owner:

- No product owns party_id alone (DP512 owns customer_id, DP029 person_id): create a Party Master, or define party_id as customer_id-or-person_id?
- Should account_id resolve to DP553 Deposit Account Master rather than DP035 Internal Account Master, which the taxonomy names as upstream?

### DP512 Customer Master (Single Customer View)

[Contract](silver/dp512_customer_master_single_customer_view.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain fixed as SCD2, one row per customer_id and effective_from_date, so status, segment and CDD-level changes are versioned and any reporting date can be rebuilt (BCBS 239 principles 3 and 7).
- customer_type_code takes the four customer categories AMLR Art 22(1) distinguishes for identification: natural person, legal entity, legal arrangement and other organisation.
- Identity is linked, not copied: person_id (DP029) and legal_entity_id (DP001) hold names, dates of birth and registrations; contact_id (DP025) holds addresses and channels.
- cdd_level_code carries the AMLR due-diligence tier (simplified, standard, enhanced) with last_cdd_review_date; the risk factors stay in DP525 and the review workflow in DP526.
- PEP status, vulnerability flags, tax residences and AML risk scores are deliberately not repeated; DP527, DP136, DP093 and DP525 own them and key on customer_id.
- merged_into_customer_id records single-customer-view survivorship so consumers can follow a retired duplicate to its golden record instead of losing history.
- The current version carries effective_to_date 9999-12-31 (high-date SCD2 convention) so point-in-time joins with DP511 need no null handling.
- No measures are defined: the master is a dimension; customers are counted by counting current rows, and consumers aggregate their own facts on customer_id.

Open questions for the data owner:

- Which system is the survivorship source of truth for customer_status_code when core banking and the CRM disagree, and who arbitrates?
- Should sole traders be one customer (NATURAL_PERSON) or two linked customers, given AMLR treats the trader and the person as one obliged relationship?

### DP513 PEP and Adverse Media Reference

[Contract](bronze/dp513_pep_and_adverse_media_reference.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain kept at one row per listed party, source list and list version so screening hits can be reproduced against the exact version in force; delisting is inferred from absence in a later version.
- listing_category_code and pep_function_code are coded from AMLR Art 2(1)(34)-(36): the prominent-function categories and the family-member and close-associate definitions.
- Family members and close associates carry related_listed_party_id and relationship_to_pep so the PEP behind each entry, and the function that makes them relevant, can be traced (FATF R.12).
- Bronze source lists take no upstream: DP049 is cross-referenced per entry through entity_id; DP065 (silver) cannot feed a bronze product, so geographic risk is applied downstream in DP525.
- Provider dossier fields (source URLs, images, free-text biographies) were left out; name_aliases and date_of_birth are kept because screening engines match on them.
- No measures are defined: a reference list has none; entry counts per list and version are monitored by the volume anomaly rule instead of a metric.

Open questions for the data owner:

- Which licensed providers feed source_list_code, and does the licence permit storing versions for the five-year AMLR retention period?
- Should adverse media be split into its own product given GDPR Art 10 handling of criminal-allegation data, or stay here with restricted access?

### DP514 Standing Settlement Instruction Master

[Contract](silver/dp514_standing_settlement_instruction_master.fluid.yaml) - silver - 0 columns before review, 16 after.

- Kept the binding key; market_code is the ISO 3166-1 alpha-2 country of settlement and instrument_class_code the ISO 10962 CFI category letter, the dimensions ALERT and MT670/671 SSIs are keyed on.
- Modelled the party chain as PSET BIC, settlement agent (REAG/DEAG) BIC, the agent's CSD account and the counterparty's safekeeping account, which is what sese.023 settlement parties require.
- BIC columns are regex-validated attributes, not fks, because DP024's key is named bic and two distinct BICs cannot share that name; DP024 is listed upstream for BIC validation.
- Added last_validated_date, ssi_source and ssi_reference so stale or unevidenced SSIs surface before T+1 removes the repair window; record_updated_ts is the time column for change monitoring.
- No measures: a master holds nothing additive, so no metrics; settlement fail counts and CSDR penalties stay with DP301 and DP305.
- Left out settlement transaction type (cash trade versus repo or lending) because the fixed key cannot carry it; raised as an open question.

Open questions for the data owner:

- Do repo and lending settlements need SSIs split by ISO 20022 securities transaction type (REPU, SECL) beyond the CFI class L that the fixed key allows?
- Are cash SSIs for FX and money-market settlement to be held here under CFI class I, or in a separate payments SSI product?

### DP515 Securities Account Master

[Contract](bronze/dp515_securities_account_master.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Kept the binding key (securities_account_id, effective_from_date) and made record_updated_ts the time column, since a pk column must keep role key.
- Modelled the safekeeping hierarchy as a parent link plus place-of-safekeeping attributes (ISO 20022 SafekeepingPlace1Code CUST/ICSD/NCSD/SHHE, country, venue, agreement) valid at every level.
- Split ownership into legal_entity_id (holder of record, fk to DP001) and beneficial_owner_legal_entity_id, the CSDR Art 38 link for individually segregated accounts; person owners stay in DP511.
- segregation_type is a described STRING carrying the CSDR Art 38 models (own, omnibus client segregated, individual client segregated) because no ISO code list exists for it.
- account_servicer_bic is a regex-validated attribute rather than an fk because DP024's key is named bic; is_active was dropped as effective_to_date already closes the last version.
- No measures or metrics: holdings, balances and reconciliation results belong to DP317, DP318 and DP326, which reference this key.

Open questions for the data owner:

- DP317 (custody_account_id) and DP326 (client_account_id) must adopt securities_account_id for their refs to resolve; confirm rename or alias.
- Should pledge and collateral sub-accounts at the CSD be separate rows with their own segregation model, or a purpose attribute on the main account?

## 2. Open Banking, VRPs, and Retail Channels

### DP071 Open Banking Account List

[Contract](gold/dp071_open_banking_account_list.fluid.yaml) - gold - 12 columns before review, 13 after.

- Replaced the invented account_subtype and account_status codes with the real Open Banking AccountSubType and AccountStatus lists.
- Restricted account_type to the only two OB values Business and Personal; joint or trust ownership is modelled in DP134, not here.
- Dropped consent_id and tpp_client_id: one account can be shared with many TPPs under many consents, which breaks the account grain.
- Renamed last_updated_ts to status_update_ts to match the OB StatusUpdateDateTime element that actually drives this resource.
- Added customer_id, product_id and servicer_bic so accounts can be grouped by holder, product and servicing institution.
- Replaced the free-text product_name with product_id, a foreign key to the retail product master DP066.
- Renamed masked_iban to masked_account_identification and added account_scheme_name, as UK accounts use sort code plus number.
- Raised retention from P13M to P7Y so closed-account records survive the UK six-year record-keeping and complaints window.

Open questions for the data owner:

- Should customer_id on a joint account be the first named holder, or must consumers always resolve holders through the DP134 bridge?
- Do Deleted accounts stay listed for the full P7Y retention, or are they purged once the last consent covering them expires?

### DP072 Open Banking Account Balance

[Contract](gold/dp072_open_banking_account_balance.fluid.yaml) - gold - 12 columns before review, 11 after.

- Changed amount and credit_line_amount from measure:avg to measure:sum and declared them non-additive over balance_ts, as a balance is a snapshot.
- Replaced the invented upper-case balance_type, credit_line_type and credit_debit_indicator values with the real Open Banking code lists.
- Added signed_balance_amount because the OB Amount is unsigned, so summing credit and debit rows on amount alone gives a wrong figure.
- Narrowed balance amounts to DECIMAL(24,2), the ISO 4217 minor-unit precision of statement and balance amounts.
- Dropped response_latency_ms: API telemetry belongs in the OB MI and error-log products, not in a customer balance payload.
- Dropped consent_id and tpp_client_id, which are many-to-one against the account and balance-type grain.
- Carried account_subtype from DP071 so balances can be grouped by product family without a join, and added three KPI metrics.

Open questions for the data owner:

- Is a P13M history of balance snapshots retained? If so balance_ts must join the primary key, otherwise only the latest snapshot is addressable.
- Which balance_type does the bank treat as authoritative for overdraft and affordability decisions when available and booked disagree?

### DP073 Open Banking Account Transaction

[Contract](gold/dp073_open_banking_account_transaction.fluid.yaml) - gold - 12 columns before review, 14 after.

- Corrected transaction_status and credit_debit_indicator to the real OB code lists; REVERSED is not an OB status, a reversal is its own entry.
- Added signed_transaction_amount, since the OB Amount is unsigned and summing debits with credits on it produces a meaningless total.
- Narrowed transaction_amount to DECIMAL(24,2), the ISO 4217 minor-unit precision of ledger entry amounts.
- Dropped consent_id and tpp_client_id: the same entry can be served under many consents, so they do not sit at transaction grain.
- Replaced the free-text transaction_code with bank_transaction_code and added merchant_category_code so spend can be categorised.
- Added transaction_description and balance_after_transaction, the OB narrative and running balance that PFM and dispute handling both need.
- Widened the purpose: categorising the customer's own spend is the point of PFM, so only cross-customer profiling is excluded.
- Corrected the transaction_id definition: OB guarantees uniqueness within the ASPSP, not within the account, which the primary key relies on.

Open questions for the data owner:

- How far back must the endpoint serve booked entries: the P13M retained here, or the full six-year core banking record?
- Is merchant_category_code populated for non-card entries such as direct debits, or must categorisation fall back to the narrative?

### DP074 Beneficiary List (OB)

[Contract](gold/dp074_beneficiary_list_ob.fluid.yaml) - gold - 12 columns before review, 15 after.

- Replaced the invented beneficiary_type values INDIVIDUAL, BUSINESS and ORGANISATION with the Open Banking pair TRUSTED and ORDINARY, which drives the PSD2 SCA exemption.
- Split the IBAN-only payee field into creditor_account_scheme_name and creditor_account_identification, because most UK payees are a sort code and account number.
- Renamed tpp_client_id to tpp_id so the foreign key resolves to TPP Directory Status, the product that owns that key.
- Added payment_reference and cop_match_result so an app can prefill the reference and show Confirmation of Payee status before initiation.
- Constrained creditor_agent_bic to the ISO 9362 format and left it optional, since UK domestic payees carry no BIC.
- Moved retention from P13M to P7Y: a payee register is standing customer data and trusted-payee evidence supports SCA exemption audits.
- Added gdpr to regs because payee names and account identifications are personal data served to third parties.

Open questions for the data owner:

- Is the sort code and account number served to TPPs in the clear, or must it be tokenised outside the payment initiation path?
- Who owns beneficiary_status, and does SUSPENDED remove the trusted-payee SCA exemption?

### DP075 Direct Debit Mandate (OB)

[Contract](gold/dp075_direct_debit_mandate_ob.fluid.yaml) - gold - 12 columns before review, 14 after.

- Removed mandate_amount_limit: a UK Direct Debit carries no per-payment cap, so the limit was a standing-order concept wrongly attached to a mandate.
- Added previous_payment_amount and previous_payment_date, the only collection figures the Open Banking direct debits resource actually publishes.
- Dropped mandate_type ONEOFF, RECURRING, ADHOC, which is not a Direct Debit concept, and replaced it with direct_debit_scheme to separate Bacs from SEPA mandates.
- Added service_user_number so mandates can be grouped and explained by the Bacs service user that collects them.
- Trimmed mandate_status to ACTIVE, INACTIVE, CANCELLED and EXPIRED, dropping REVOKED as a duplicate, and documented the mapping to the Open Banking status code.
- Renamed tpp_client_id to tpp_id so the foreign key resolves to TPP Directory Status, the product that owns that key.
- Declared previous_payment_amount non-additive across collection dates and made currency_code mandatory, so outflow is never summed across currencies.
- Moved retention from P13M to P7Y for mandate authority disputes, and added gdpr to regs since creditor names reveal customer behaviour.

Open questions for the data owner:

- Which system is authoritative for service_user_number when a creditor migrates to a new Bacs service user mid-mandate?
- Should SEPA mandates be served from this product or stay in the SEPA mandate registry, to avoid two sources of authority?

### DP076 Standing Order List (OB)

[Contract](gold/dp076_standing_order_list_ob.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced the single standing_order_amount with next_payment_amount and next_payment_date, the forward-looking figures the Open Banking resource publishes and budgeting apps need.
- Split recurrence into a normalised frequency enum and frequency_code, which keeps the verbatim Open Banking recurrence string for round-trip and audit.
- Dropped AD_HOC from frequency: a standing order is a scheduled instruction by definition, and ad-hoc recurrence belongs to variable recurring payments.
- Split the IBAN-only destination into creditor_account_scheme_name and creditor_account_identification, because UK standing orders pay a sort code and account number.
- Renamed beneficiary_name to creditor_name and added payment_reference, aligning with ISO 20022 creditor naming and the reference shown on the credit.
- Replaced the PENDING status with EXPIRED and documented that CANCELLED and EXPIRED both map to Inactive in the Open Banking status code.
- Renamed tpp_client_id to tpp_id so the foreign key resolves to TPP Directory Status, the product that owns that key.
- Declared next_payment_amount non-additive and per payment, moved retention to P7Y and added gdpr, since destination details are personal data.

Open questions for the data owner:

- Should the served amount be the next payment or the original first payment when a customer amends the order mid-life?
- Who owns the mapping from Open Banking recurrence codes to the normalised frequency enum, and how are non-working day shifts applied?

### DP077 Scheduled Payment (OB)

[Contract](gold/dp077_scheduled_payment_ob.fluid.yaml) - gold - 12 columns before review, 15 after.

- Replaced beneficiary_account_iban with creditor_account_scheme_name and creditor_account_identification, because most UK scheduled payments are addressed by sort code and account number, not IBAN.
- Added scheduled_type because the OBIE element decides whether the scheduled date is an arrival date or an execution date, which changes every forward cash-flow calculation.
- Re-based payment_status on the OBIE domestic scheduled payment status list; executed payments leave this resource and are visible as transactions in DP073.
- Renamed tpp_client_id to tpp_id so the foreign key resolves to DP104 TPP Directory Status, the product that owns that key.
- Renamed beneficiary_name to creditor_name to match ISO 20022 and OBIE CreditorAccount terminology used elsewhere in the payments estate.
- Raised retention from P13M to P7Y because a payment instruction is a financial record subject to the six-year limitation period, not an API access log.
- Added last_updated_ts so consumers can tell when the instruction state last changed rather than only when it was created.
- Added four KPI metrics covering total, live and cancelled scheduled outflow value and the cancelled value share.

Open questions for the data owner:

- Does the ASPSP keep executed scheduled payments visible in this resource, or drop them once they settle into DP073?
- Is ScheduledType Arrival ever emitted for domestic scheduled payments, or does the hub only ever publish Execution?

### DP078 Personal Current Account (PCA)

[Contract](bronze/dp078_personal_current_account_pca.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Dropped unarranged_overdraft_fee: since FCA PS19/16 firms may not charge fixed fees for unarranged borrowing, so the column can only ever hold a misleading value.
- Added monthly_maximum_charge, the PS19/16 overdraft charge cap, and fee_free_overdraft_limit, the interest-free buffer, since both drive real overdraft comparisons.
- Added legal_entity_id and brand_name because Open Data is published per brand under one authorised provider and neither could be identified before.
- Added currency_code so the published fee and threshold amounts carry their unit instead of assuming sterling.
- Added open_to_new_customers so market averages can exclude closed legacy products, and used it as the filter on every KPI metric.
- Dropped fscs_protected and digital_channels: cover is universal for authorised deposit takers and the channel list was free text, freeing room inside the column cap.
- Widened both percentage columns to DECIMAL(9,6) per the house money and rate typing convention.
- Declared every published term non-additive over last_updated_date so terms from different publication vintages are not blended.

Open questions for the data owner:

- Should tiered overdraft and credit interest bands become child rows, or is one representative headline rate per product enough for consumers?
- Is point-in-time history of published terms needed as Consumer Duty evidence, or is current published state sufficient?

### DP079 Business Current Account (BCA)

[Contract](bronze/dp079_business_current_account_bca.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Replaced the single-valued account_type enum with eligible_legal_forms, because a business account normally admits several legal forms at once and one value forced a false choice.
- Added product_segment so products can be grouped the way the market compares them, by start-up, switcher, standard and club or charity propositions.
- Added free_banking_period_months and electronic_payment_item_fee, the two terms that actually decide the cost of a business account.
- Added cash_deposit_fee_pct because cash handling charges dominate running costs for cash-taking businesses and were entirely absent.
- Replaced min_monthly_turnover with max_annual_turnover: business accounts are gated by an upper turnover limit, not a minimum monthly one.
- Dropped overdraft_fee_arranged and includes_business_insurance to stay inside the column cap; the facility is priced by overdraft_ear_pct and insurance was a near-constant flag.
- Added legal_entity_id, brand_name, currency_code and open_to_new_customers so rows are attributable, priced in a stated currency and filterable to products on sale.
- Widened the percentage columns to DECIMAL(9,6) and declared every published term non-additive over last_updated_date.

Open questions for the data owner:

- Are cash handling charges published as a percent of value or per hundred pounds paid in, and who converts them to one basis?
- Should tiered per-item and overdraft bands become child rows, or is one representative value per account enough for consumers?

### DP080 SME Loan Product Master

[Contract](bronze/dp080_sme_loan_product_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed base_rate_aer_pct to base_interest_rate_pct because AER is a deposit-side measure, while lending is advertised as APR or EAR.
- Added representative_apr_pct, the total-cost-of-credit figure a comparison consumer and an FCA financial promotion actually need.
- Added legal_entity_id as an fk to the lending entity, without which published products cannot be compared or joined across providers.
- Added currency_code and restated the amount bands as DECIMAL(24,6) so monetary limits are never read as currency-free numbers.
- Added security_required so max_ltv_pct is interpretable, and demoted max_ltv_pct to an attribute since averaging LTV caps is meaningless.
- Standardised all percent columns to DECIMAL(9,6) with range 0..100 for consistency with the other published rate products.
- Declared the three advertised rate measures non-additive over last_updated_date and added four market-comparison KPI metrics.

Open questions for the data owner:

- Does this feed cover only regulated small-business agreements up to GBP 25,000, or the whole SME lending shelf?
- Which internal product master, retail or commercial, is authoritative for product_id and its retirement date?

### DP081 Commercial Credit Card Master

[Contract](bronze/dp081_commercial_credit_card_master.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added legal_entity_id as an fk to the issuing entity, without which published card products cannot be attributed or compared across issuers.
- Added currency_code and restated all cash amounts as DECIMAL(24,6), since a fee or limit without a currency is not interpretable.
- Replaced the invented card tier list with real commercial card categories and added card_scheme, which drives acceptance and FX cost.
- Renamed cash_withdrawal_fee_pct to cash_advance_fee_pct, the industry term, and clarified that it is a fee and not the cash APR.
- Dropped balance_transfer_apr_pct, a consumer-card feature seldom published for commercial cards, to make room for interest_free_days.
- Added interest_free_days and late_payment_fee_amount so the full advertised cost of revolving on the card can be assessed.
- Standardised percent columns to DECIMAL(9,6) with range 0..100, declared every advertised term non-additive over last_updated_date.
- Added four market-comparison KPI metrics; none existed, so the product could not answer a single pricing question.

Open questions for the data owner:

- Are charge cards in scope, given they have no revolving APR and so leave purchase_apr_pct undefined?
- Is annual_fee_amount per card or per programme, and does it include additional cardholder fees?

### DP082 ATM Location Directory

[Contract](bronze/dp082_atm_location_directory.fluid.yaml) - bronze - 10 columns before review, 16 after.

- Added atm_status, without which a locator cannot tell a customer whether the machine it is sending them to actually works.
- Added branch_id as an fk to the branch directory so branch-sited ATMs inherit opening hours and closure plans.
- Made country_code an fk to the country code master, the product that owns that key, rather than a free-standing dimension.
- Added city_name because address_line and postal_code alone cannot support town-level search or area coverage reporting.
- Added available_24_hours and supported_currencies, the two access facts customers ask for that the draft omitted.
- Added atm_location_type so internal, external and third-party sited machines are distinguishable for access and cost analysis.
- Kept network_code as a plain dimension rather than an fk, since no product in the index owns an ATM network code list.
- Declared no measures and no metrics: this is a reference directory, and every numeric field in it is a coordinate or a set.

Open questions for the data owner:

- Does the EU Accessibility Act duty on self-service terminals make wheelchair_accessible mandatory and auditable here?
- Is network_code the operator brand or the acquiring network, and which team owns that code list?

### DP083 Branch Location Directory

[Contract](bronze/dp083_branch_location_directory.fluid.yaml) - bronze - 10 columns before review, 15 after.

- Added latitude and longitude in WGS84 decimal degrees: a branch locator cannot place a branch on a map without coordinates.
- Added city_name as a dimension; address_line and postal_code alone cannot be searched or grouped by town.
- Added branch_status so temporarily and permanently closed sites stop being offered to customers while history is kept.
- Added legal_entity_id as an fk to the legal entity master so multi-brand and multi-entity branch networks can be split.
- Changed country_code from a plain dimension to an fk referencing the ISO 3166 country code master.
- Renamed opening_hours_json to opening_hours and corrected its definition: the payload is a JSON object, not an ISO 8601 value.
- Tightened purpose to forbid inference about customers from locator traffic, keeping the product public and ai-open.

Open questions for the data owner:

- Who publishes intraday temporary closures, and is the locator refreshed within the day or only overnight?
- Do agency or partner-operated counters belong in this directory, or only branches the bank itself operates?

### DP084 Customer Demographics

[Contract](silver/dp084_customer_demographics.fluid.yaml) - silver - 11 columns before review, 16 after.

- Added nationality_country_code: AML risk, tax handling and sanctions work need nationality separately from country of residence.
- Added pep_flag so the KYC risk rating can be explained by its main driver instead of being asserted.
- Added address_since_date to deliver the address-history view the product promises and to support AML address-stability checks.
- Added next_kyc_review_date so the refresh backlog is visible in the snapshot rather than recomputed by every consumer.
- Added relationship_tenure_months as an average measure, declared non-additive across snapshot dates, with two KPI metrics.
- Sharpened purpose and AI instructions: aggregate answers only, no output of customer_id, postcode or PEP status.

Open questions for the data owner:

- Which system is authoritative for country of residence when the CRM address and the verified KYC document disagree?
- Does estimated_wealth_tier need model-risk approval and fairness testing before marketing may act on it?

### DP085 Identity Verification Report

[Contract](silver/dp085_identity_verification_report.fluid.yaml) - silver - 11 columns before review, 15 after.

- Retention raised from P1Y to P5Y and aml added to regs: an identity check is customer due diligence evidence that must survive an AML audit.
- Renamed free-text vendor_name to vendor_id and pointed it at the third-party vendor risk product so vendor quality can be joined.
- Added document_type and document_issuing_country_code, without which a document-match failure cannot be explained or trended.
- Added decision_threshold so a PASSED or FAILED outcome can be reproduced from the stored confidence score.
- Added processing_duration_ms as a median measure, because vendor service levels are judged on typical rather than mean check time.
- reference_image_hash reclassified from encrypted to restricted: a digest is biometric-derived data, not an encrypted value.
- Sensitivity corrected to internal on verification_id, verification_type and verification_timestamp so keys and timings join without exposing biometrics.
- kind changed from file to table: onboarding queries outcomes intraday to decide, it does not consume a batch file.

Open questions for the data owner:

- How are pre-onboarding checks keyed when no customer_id exists yet, and who re-links them once the customer is created?
- May the reference image digest be kept for the full five-year AML period, or must it go earlier under data minimisation?

### DP086 Consent Authorization Event

[Contract](bronze/dp086_consent_authorization_event.fluid.yaml) - bronze - 11 columns before review, 14 after.

- Renamed psu_id to customer_id and tpp_client_id to tpp_id so both foreign keys point at products that own those keys (DP084, DP104).
- Renamed authorization_timestamp to event_ts and redefined consent_status as the status produced by each event, since every row is one state transition.
- Dropped revocation_timestamp: revocations are owned by DP087 and carrying them here duplicates a second event inside an append-only stream.
- Restricted signature_algorithm to PS256 and ES256, the only signing algorithms FAPI 1.0 Advanced permits, removing RS256, RS512 and PS512.
- Renamed consent_scopes to consent_permissions and made the expiry a TIMESTAMP, matching the Open Banking Permissions and ExpirationDateTime elements.
- Added consent_type and authorisation_flow so grants can be grouped by consent product and by customer journey when explaining drop-off.
- Added authorised_account_count and authorisation_elapsed_seconds so the stream carries the measures its authorisation KPIs need.
- Raised retention from P13M to P7Y and added open-banking-uk and gdpr to regs: a consent grant is durable evidence of permission, not a transient log.

Open questions for the data owner:

- Do any legacy TPP clients still sign with RS256, which FAPI 1.0 Advanced disallows?
- Is event_sequence gap-free and strictly increasing per consent_id across all gateway nodes?

### DP087 Consent Revocation Event

[Contract](bronze/dp087_consent_revocation_event.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Renamed psu_id to customer_id and tpp_client_id to tpp_id and made both foreign keys, so each points at the product that owns the key (DP084, DP104).
- Added revoking_party: a customer may withdraw consent at the bank or at the TPP, and the actor drives both the audit trail and the enforcement path.
- Removed EXPIRED from revocation_reason and replaced the list with real withdrawal reasons, since expiry is a consent status in DP086 and not a revocation.
- Removed ROLLED_BACK from enforcement_status because a revocation is irreversible; a failed enforcement is now FAILED and has to be retried.
- Renamed accounts_affected to accounts_revoked_count, normalised prior_authorisation_ts spelling, and added enforcement_latency_seconds to measure immediacy.
- Renamed audit_user_id to staff_user_id and marked it pii, since it identifies the employee who handled the customer's withdrawal.
- Raised revocation_reason, consent_type, the account count and the prior authorisation time from none to internal: each describes one customer's arrangements.
- Dropped fapi from regs and added gdpr, because this record evidences a consent withdrawal rather than the security of an API call.

Open questions for the data owner:

- Can one consent produce more than one revocation row, for example on retry, or is consent_id unique on its own?
- When a customer withdraws at the TPP, does the bank receive an event or only observe token revocation?

### DP088 VRP Sweeping Consent

[Contract](bronze/dp088_vrp_sweeping_consent.fluid.yaml) - bronze - 14 columns before review, 15 after.

- Renamed psu_id to customer_id and made it a foreign key to the customer master; the role-named account columns stay attributes because no product owns them.
- Added tpp_id: a sweeping VRP is initiated by a PISP, and without the mandate holder the mandate cannot be enforced, billed or explained.
- Dropped sweep_frequency, because a sweeping VRP fires on the balance rule rather than a schedule, so the column implied a control that does not exist.
- Renamed the two cap columns to maximum_individual_amount and periodic_limit_amount to match the Open Banking VRP control parameters.
- Added periodic_limit_period_type and periodic_limit_alignment, since a cumulative cap without its period and reset alignment cannot be enforced.
- Replaced the sca_exemption_claimed flag with sca_exemption_type, because which exemption is relied on decides what evidence the bank must hold.
- Dropped risk_score as filler belonging to a fraud product, and made minimum_balance_trigger an attribute since a trigger threshold must not be averaged.
- Set latency to realtime and added AWAITING_AUTHORISATION to consent_status, because the sweep engine must see authorisation and revocation immediately.

Open questions for the data owner:

- Can a mandate carry more than one periodic limit, as the VRP profile allows, which would need a child table?
- Are destination accounts held at other ASPSPs in scope, and if so which identifier is stored for them?

### DP089 VRP Commercial Consent

[Contract](bronze/dp089_vrp_commercial_consent.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Replaced the invented consent_status values with the OBIE VRP consent lifecycle: AWAITING_AUTHORISATION, AUTHORISED, REJECTED, REVOKED, EXPIRED.
- Corrected billing_period_frequency to period_type with the real OBIE PeriodType list and added the mandatory period_alignment control parameter.
- Added account_id and tpp_id as foreign keys so the debited account and the authorised PISP are identifiable and joinable.
- Renamed authorization_date to authorisation_ts (TIMESTAMP) because SCA authorisation is an instant that FAPI audit needs to the second.
- Limit and consumed amounts are consent-level stocks, so they became measure:sum and are declared non-additive across time.
- Added valid_to_ts and dropped sca_exemption_eligible, which DP111 and DP112 own at payment level.
- Moved fapi out of regs into standards, because FAPI is an API security profile and not a regulation.
- Raised latency to realtime: a daily consent feed lets the payment engine debit against revoked or expired consents.

Open questions for the data owner:

- Can ValidFromDateTime differ from the SCA authorisation instant, and if so must it be carried as its own column?
- Is period_amount_consumed maintained by the consent service or recomputed from DP091 payments on read?

### DP090 VRP Sweeping Instruction

[Contract](silver/dp090_vrp_sweeping_instruction.fluid.yaml) - silver - 13 columns before review, 16 after.

- Renamed sweep_consent_id to consent_id because no product owns sweep_consent_id, while DP088 owns consent_id.
- Replaced the invented status list with the OBIE domestic payment status code list so settled and in-flight sweeps can be told apart.
- Made the debited account the canonical account_id foreign key to DP071 and kept the destination as a plain attribute, since no internal master owns it.
- Added scheme_code as a foreign key to DP207 so sweep value, cost and latency can be split by payment rail.
- Added tpp_id so the initiating PISP is accountable for every unattended instruction.
- Added trigger_balance_amount, declared non-additive, to explain balance-threshold triggers.
- Collapsed the overlapping SCHEDULED and CALENDAR_DATE triggers and added CREDIT_RECEIVED, the common salary-driven sweep.
- Renamed reference_number to scheme_reference and added CONSENT_NOT_AUTHORISED as a rejection reason.

Open questions for the data owner:

- Does a retried sweep get a new instruction_id, or is retry_count incremented on the original row?
- Is the destination account verified as being in the PSU name per instruction, or only once at consent creation?

### DP091 VRP Commercial Payment

[Contract](silver/dp091_vrp_commercial_payment.fluid.yaml) - silver - 13 columns before review, 16 after.

- Split the single execution_ts into payment_ts, always populated, and a nullable settlement_ts, so rejected payments no longer need a fake execution time.
- Replaced the mixed status list with the OBIE domestic payment statuses and moved refunds out, since a refund is its own payment.
- period_amount_to_date became period_amount_consumed and is declared non-additive: summing a running period total double counts badly.
- Added account_id, tpp_id and scheme_code as foreign keys so the debit can be reconciled to the statement, the PISP and the rail.
- Added rejection_reason with the VRP-specific causes, without which rejected value cannot be explained.
- Corrected the exemption list to the PSD2 RTS articles: TRUSTED_BENEFICIARY replaces TRUSTED_MERCHANT and merchant-initiated becomes OUT_OF_SCOPE_MIT.
- Dropped risk_flags, an untyped array duplicating DP183, and dropped psu_id, which DP089 already holds against consent_id.
- Cut retention from P10Y to P7Y, the records period used by DP089 and DP090; no capital rule applies here.

Open questions for the data owner:

- Are refunds and returns carried as separate rows with their own payment_id, or netted against the original payment?
- Is period_amount_consumed recomputed when a settled payment is later returned or refunded?

### DP092 VRP Consent Lifecycle Log

[Contract](gold/dp092_vrp_consent_lifecycle_log.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced total_amount_authorised and transaction_count_in_period with per-event delta measures, because consent-level totals repeat on every event row and double-count when summed.
- Removed the invented consent statuses ACTIVE and SUSPENDED; the enum now holds the Open Banking consent states awaiting authorisation, authorised, rejected, revoked and expired.
- Renamed psu_id to the canonical customer_id and made it an fk to the customer master so consent events can be joined to the account holder.
- Renamed tpp_client_id to tpp_id and typed it as an fk to the TPP Directory Status product, which owns that key.
- Added the mandate control parameters in force at each event (maximum individual amount, periodic limit, period type) plus currency_code, so limit breaches can be tested.
- Replaced the generic consent_type enum with vrp_type (sweeping or commercial), matching the separate sweeping and commercial VRP consent products.
- Renamed audit_user_id to initiating_staff_id and defined it as the staff or system actor behind an assisted change.
- Added four KPI metrics for payment volume, payment value, average payment size and value taken under mandates that were later revoked.

Open questions for the data owner:

- Are awaiting-authorisation events logged for mandates the customer abandoned, or only for mandates that reached authorised?
- When a periodic limit is amended, is a new consent_id issued or is the change logged as an event on the existing mandate?

### DP093 Customer Tax Handling

[Contract](bronze/dp093_customer_tax_handling.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Made customer_tax_id optional and added NOT_ISSUED and UNAVAILABLE to tax_id_type, because CRS and FATCA permit a missing TIN only with a recorded reason.
- Removed PASSPORT, DRIVING_LICENCE and SSID from tax_id_type; identity documents are not tax identification number types.
- Changed the withholding rate to an attribute named applied_withholding_rate_pct at DECIMAL(9,6), since averaging statutory tax rates across customers is meaningless.
- Added statutory_withholding_rate_pct so relief at source can be explained as the gap between statutory and applied rate.
- Added treaty_id as an fk to the Tax Treaty Master so any reduced rate is traceable to the treaty that grants it.
- Added account_holder_type, because CRS due diligence and controlling-person treatment differ for individuals and entities.
- Added tax_residence_evidence_type to record how residence was established, and dropped last_verification_ts as a near-duplicate of the self-certification timestamp.
- Narrowed purpose to one permitted AI use with an explicit boundary: explain a tax status, never infer or amend reportability.

Open questions for the data owner:

- Must superseded tax-residence certifications be kept as history here, or does this product hold only the currently effective row?
- Who owns the reportability determination for entity customers with passive income and controlling persons?

### DP094 Customer Workbench State

[Contract](gold/dp094_customer_workbench_state.fluid.yaml) - gold - 13 columns before review, 16 after.

- Made customer_id optional, because the column itself documents anonymous sessions, which a required field forbids.
- Reclassified form_state_json as pii, since partial application forms hold customer-entered personal data, and stepped ai down from controlled to restricted as a result.
- Redefined session_id as a non-secret correlation identifier rather than a session token, and marked security_context_hash as tokenized.
- Dropped idle_time_seconds, a stale derived value recomputable from last_activity_ts at read time.
- Added session_duration_seconds, screen_view_count and error_event_count so the product carries measurable abandonment and channel-health KPIs.
- Declared all three counters non-additive over last_activity_ts, because the row is mutated in place and cumulative values double-count across snapshots.
- Added journey_type so abandonment can be grouped by business journey rather than by app-specific screen name.
- Dropped navigation_breadcrumb as unbounded per-screen history and added resumed_from_session_id to trace cross-channel handoffs.

Open questions for the data owner:

- Is form_state_json purged at session close or held for the full 90 days, and does GDPR minimisation allow the latter?
- Does a cross-channel handoff mint a new session_id, or continue the existing row with a changed channel_name?

### DP095 Delinquent Account Status

[Contract](silver/dp095_delinquent_account_status.fluid.yaml) - silver - 12 columns before review, 16 after.

- Removed psd2 and fca-handbook from regs: arrears and collections data is neither payment-services nor UK conduct data under an EU jurisdiction.
- Added currency_code because every money column needs a stated currency; the draft mentioned account currency only in prose.
- Replaced loss_provision_pcnt with loss_allowance_amount so provisioning is additive and coverage becomes a ratio metric instead of an averaged percentage.
- Rebucketed delinquency_bucket into CURRENT and DPD bands ending DPD_90_179 and DPD_180_PLUS, matching the 90-day default trigger in CRR Article 178.
- Added ifrs9_stage and forbearance_flag so the allowance and the arrears age can be explained and reconciled to NPE and forbearance reporting.
- Added customer_id and product_id as fks so arrears can be grouped by borrower and by retail credit product; dropped next_review_scheduled as filler.
- Declared all four balances non-additive across business_date and added four KPI metrics for arrears, 90-plus exposure and ECL coverage.

Open questions for the data owner:

- Does a cured account stay in this snapshot with bucket CURRENT, or leave the product on its cure date?
- Is loss_allowance_amount the account-level IFRS 9 allowance, or an allocated share of a portfolio provision?

### DP096 Card Payment Helper

[Contract](silver/dp096_card_payment_helper.fluid.yaml) - silver - 13 columns before review, 16 after.

- Split the three parallel status columns into event_type and lifecycle_status: clearing and capture status were meaningless on an authorisation-time row.
- Replaced free-text network_response_code with auth_response_code constrained to the two-character ISO 8583 DE39 authorisation response code.
- Added billing_amount and billing_currency_code so card spend aggregates in the cardholder billing currency instead of mixed merchant currencies.
- Dropped card_last4 and acquirer_reference_number to keep PCI cardholder-data scope narrow and stay inside the column budget.
- Downgraded merchant_id from fk to dim because no product in the index owns a merchant identifier.
- Added terminal_id as an fk to Card Terminal Status plus account_id, card_entry_mode and merchant_country_code so events can be grouped and explained.
- Removed open-banking-uk from regs because card scheme messages are not UK Open Banking resources, and added gdpr.

Open questions for the data owner:

- Does PCI DSS scoping require tokenised card data here to be purged before the stated P7Y retention?
- Are partial captures and incremental authorisations emitted as separate events, or folded into one capture row?

### DP097 Card Terminal Status

[Contract](bronze/dp097_card_terminal_status.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Removed venue_mic: an ISO 10383 market identifier code names a trading venue and has no meaning for a POS or ATM terminal.
- Replaced the vague location_code with branch_id and atm_id fks to the Branch and ATM directories plus an ISO 3166 country_code.
- Replaced the stored uptime_percentage with additive available_minutes and outage_minutes and an availability ratio metric.
- Renamed transaction_count_24h and error_count_24h: a rolling 24-hour window contradicts the daily business_date snapshot grain.
- Removed the overlap between connectivity_status and device_health_status: link state is now ONLINE, OFFLINE, INTERMITTENT or BACKUP_LINK and health grades the device.
- Added pci-dss and dora to regs and device_model for fleet fault analysis, since terminals are in PCI and ICT asset scope.

Open questions for the data owner:

- Are terminals monitored only during opening hours, so monitored minutes fall below 1440 on a normal day?
- Which system is the golden source of terminal_id for merchant-owned POS devices?

### DP098 OB Access Token Log

[Contract](bronze/dp098_ob_access_token_log.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the unowned client_id foreign key with an fk on tpp_id (DP104) and kept client_id as a plain attribute, because no product owns client_id.
- Added consent_id as an fk to DP086 so each token event can be tied to the customer consent that authorised it.
- Removed the blanket restricted sensitivity: identifiers and timestamps are internal, ip_address is pii, only the token hashes stay restricted.
- Retyped scope_grant as granted_scopes ARRAY<STRING> instead of a space-separated string so individual scopes can be filtered.
- Added grant_type, token_lifetime_seconds and an additive event_count so issuance, refresh and revocation volumes are measurable.
- Dropped CONSENT_GRANTED from event_type (that event belongs to DP086) and dropped user_agent_hash as filler to stay inside the column budget.
- Changed ai from none to restricted and rewrote purpose to name one permitted agent use and its boundary.
- Extended retention from P2Y to P5Y to cover the PSD2 fraud and payment-dispute investigation window.

Open questions for the data owner:

- Must ip_address be truncated or dropped before the end of the P5Y window to satisfy UK GDPR data minimisation?
- Are client_credentials tokens for non-consent endpoints in scope, or only customer-authorised AIS and PIS tokens?

### DP099 OB Error Response Log

[Contract](silver/dp099_ob_error_response_log.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the unowned client_id foreign key with an fk on tpp_id (DP104), keeping client_id as an attribute, because no product owns client_id.
- Added endpoint_request_count as a measure:max denominator so an error rate can be computed rather than inferred from error counts alone.
- Removed unique_client_count, always one at a grain that already names the client, and replaced it with affected_consent_count for blast radius.
- Replaced the generic error_code enum with the UK Open Banking OBError1 code list that the taxonomy row promises.
- Added http_method and fault_attribution so bank-side faults can be separated from TPP request faults, as PSD2 interface MI requires.
- Dropped fapi from regs: signature and header security validation is DP102 territory, not error aggregation.
- Fixed the contradictory grain: as_of_date is a daily bucket, with first and last occurrence timestamps carrying the intraday shape.
- Renamed occurrence_count to error_response_count and made endpoint_path a dimension instead of a free-text attribute.

Open questions for the data owner:

- Is every endpoint bucketed on UTC days, or do some channels still roll up on local London time?
- Who owns fault_attribution when a shared cloud dependency fails, the bank or the upstream provider?

### DP100 OpenID Connect Auth Event

[Contract](bronze/dp100_openid_connect_auth_event.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Dropped open-banking-uk from regs: this is an EU jurisdiction product, so PSD2 SCA and GDPR govern it, not the UK Open Banking specifications.
- Removed the invented acr_level enum of SILVER and BRONZE, replacing it with acr_value, a deployment-defined OIDC string with no global code list.
- Fixed response_type: id_token+token is not a real value, so the enum was removed and the FAPI-permitted flows are named in the definition instead.
- Replaced the unowned client_id foreign key with an fk on tpp_id (DP104) and added fks for consent_id and customer_id so events can be investigated.
- Dropped email_claim on data-minimisation grounds, and dropped nonce_hash and state_hash because request validation forensics belong to DP102.
- Added sca_applied and authentication_method so the log evidences strong customer authentication itself, not only its outcome.
- Widened error_code to the real OAuth and OIDC authorisation endpoint codes and replaced INVALID_REQUEST in auth_result with ABANDONED and TIMEOUT.
- Added event_count and authentication_duration_ms as measures and extended retention to P5Y to cover the PSD2 fraud and dispute window.

Open questions for the data owner:

- Is subject_claim pairwise per relying party, or shared, which would let providers correlate the same customer?
- How long may customer_id stay joined to authentication events before GDPR minimisation requires pseudonymisation?

### DP101 CIBA Token Exchange

[Contract](bronze/dp101_ciba_token_exchange.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Replaced the invented CIBA error unsupported_binding_message with real CIBA Core 1.0 and OAuth codes such as invalid_binding_message and slow_down.
- Corrected user_hint_type to the three CIBA hint parameters (login_hint, login_hint_token, id_token_hint) instead of value formats such as email or phone.
- Added token_delivery_mode (poll, ping, push): without the CIBA delivery mode a flow record cannot be interpreted or supported operationally.
- Added event_type and dropped the notification, completion and token-exchange timestamps that duplicate event_ts at the stated per-event grain.
- Made client_id a plain attribute and added tpp_id as a foreign key to DP104, the only product that owns a third-party provider identifier.
- Added customer_id (owned by DP084) so authentication flows can be grouped and explained per customer rather than only per OAuth client.
- Added elapsed_since_request_ms as a median latency measure and token_poll_count as an additive count of token-endpoint polls.
- Removed open-banking-uk from regs as this is an EU-jurisdiction product, extended retention to P5Y for SCA dispute evidence, and reclassified binding_message as pii.

Open questions for the data owner:

- Is the raw login_hint persisted, or should it be tokenised on landing given it can carry an email address or mobile number?
- Are ping and push delivery modes enabled for any client, or is the estate poll-only?

### DP102 FAPI Security Log

[Contract](silver/dp102_fapi_security_log.fluid.yaml) - silver - 12 columns before review, 15 after.

- Split validation_result into a PASS or FAIL outcome plus a coded failure_reason_code; the original enum mixed outcome with reason and could not be aggregated.
- Widened jws_signature_algorithm to include RS256, RS512 and HS256 so the log can actually record the non-conformant algorithms FAPI forbids.
- Replaced consecutive_failures_24h, a rolling counter wrongly typed measure:sum, with client_failure_count_24h and client_request_count_24h as non-additive snapshots.
- Added a rolling failure-rate ratio metric over those two counters instead of summing a pre-aggregated failure count.
- Made client_id a plain attribute and added tpp_id as a foreign key to DP104 so failures can be grouped and escalated by authorised firm.
- Renamed certificate_subject to certificate_subject_dn and added validation_duration_ms so gateway validation latency can be monitored.
- Dropped free-text failure_detail, superseded by failure_reason_code, and added CLIENT_ASSERTION and DPOP_PROOF to validation_type.
- Removed psd2 from regs: this UK-jurisdiction certificate and signature log is governed by the Open Banking UK standard and FAPI.

Open questions for the data owner:

- Should certificate checks from non-Open-Banking APIs land here too, or stay in the general gateway log?
- Who owns the rolling 24-hour counters, the gateway or this product, and are they reset when a client re-registers?

### DP103 API Rate Limit Alert

[Contract](gold/dp103_api_rate_limit_alert.fluid.yaml) - gold - 11 columns before review, 14 after.

- Dropped excess_calls, a stored difference that double counts when summed, and replaced it with a quota utilisation ratio metric over observed calls and the threshold.
- Retyped threshold_limit_calls and observed_call_count as non-additive window snapshots, since summing overlapping alert windows double counts the same calls.
- Added rejected_call_count as the genuinely additive measure of calls actually turned away with HTTP 429.
- Renamed api_client_id to client_id and added tpp_id as a foreign key to DP104 so breaches roll up to the authorised firm.
- Added sla_record_id as a foreign key to DP064 so every alert cites the SLA commitment whose threshold it breached.
- Dropped tpp_firm_name: it duplicates master data owned by DP104 and over-classified a publicly registered firm name as confidential.
- Added resolution_ts and time_to_resolve_minutes so alert handling performance, not only breach counts, can be measured.

Open questions for the data owner:

- Are thresholds set per client_id or per firm, given a TPP can spread traffic across several registered clients?
- Should duplicate alerts for the same client, endpoint and window be collapsed here or left to the alerting platform?

### DP104 TPP Directory Status

[Contract](silver/dp104_tpp_directory_status.fluid.yaml) - silver - 11 columns before review, 15 after.

- Renamed the unowned fk firm_id to legal_entity_id pointing at the FIBO Legal Entity Master, and kept the FCA reference number as a plain attribute with a numeric regex.
- Replaced the single tpp_role_code with authorised_roles as an array, because one TPP can hold AISP, PISP and CBPII permissions at the same time.
- Changed the time column to last_verified_ts as a TIMESTAMP so consumers can measure cache staleness inside the P1D refresh window.
- Added api_access_permitted and status_effective_date so the gateway gate decision and the date the status changed are explicit rather than inferred.
- Replaced sync_failure_count with cached and valid certificate counts plus a consecutive failure counter, all declared non-additive snapshot measures.
- Lowered class to internal and legal_name sensitivity to none, because FCA register and Open Banking Directory entries are published information.
- Dropped next_sync_date as filler derivable from last_verified_ts and the stated P1D refresh schedule.

Open questions for the data owner:

- How quickly must a certificate revocation or FCA withdrawal reach the gateway cache, given the stated P1D refresh?
- Who owns the override when the FCA status is authorised but the Open Banking Directory record is suspended?

### DP105 Dynamic Client Registration (DCR)

[Contract](bronze/dp105_dynamic_client_registration_dcr.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed the unowned fk tpp_firm_id to tpp_id so it points at the TPP Directory Status product that actually owns that key.
- Made approval_officer_id a plain pii attribute, because no product owns an officer key and staff identifiers are personal data.
- Renamed signing_alg_requested to the RFC 7591 element request_object_signing_alg and added token_endpoint_auth_method, which FAPI constrains.
- Replaced the near-constant issuer_url with the issued oauth_client_id and decision_ts, needed to join token logs and measure onboarding turnaround.
- Renamed tpp_software_id to software_id, the RFC 7591 metadata name, and added dcr_operation to separate creations from RFC 7592 updates and deletes.
- Changed kind from stream to table, because registration_status, decision_ts and the client identifier are updated after human review.
- Raised retention from P13M to P7Y: these registrations are contractual access grants and onboarding evidence, not transient logs.
- Lowered oauth_client_name to none and redirect_uris to internal, and added validation_error_count as the one additive measure.

Open questions for the data owner:

- Are RFC 7592 read, update and delete calls landed here, or only initial registrations? The status set assumes creations.
- Is the signed software statement itself retained as evidence, and if so where, since it is not a column here?

### DP106 Customer Offer Eligibility

[Contract](silver/dp106_customer_offer_eligibility.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced open-banking-uk and fca-handbook with gdpr in regs, since this is EU-jurisdiction profiling data and not an Open Banking API resource.
- Added currency_code and moved money columns to DECIMAL(24,6), because the draft asserted GBP amounts under an EU jurisdiction with no currency column.
- Changed offered_credit_limit from measure:max to a non-additive measure:sum snapshot, as the maximum limit across customers is not a business quantity.
- Made annual_percentage_rate an attribute at DECIMAL(9,6), because an unweighted average APR across alternative offers is not a meaningful price.
- Added product_id, model_id, offer_status and offer_term_months so an offer can be joined to its product, explained, and priced completely.
- Dropped competing_bank_indicator as a data-minimisation risk, and renamed marketing_channel_permission to marketing_consent_flag to match what it carries.
- Dropped monthly_payment_estimate as derivable from limit, rate and term, and added offer_presentation_count to give the decline count a denominator.
- Raised retention from P1Y to P7Y so an automated credit decision can still be explained or contested after the offer lapses.

Open questions for the data owner:

- Does P7Y retention of daily eligibility snapshots survive a data-minimisation challenge, or should only changed rows be kept?
- Who signs off a suppression, and is a suppressed offer withheld from every channel or only from outbound marketing?

### DP107 Consumer Loan Origination Event

[Contract](bronze/dp107_consumer_loan_origination_event.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Replaced the UK regs open-banking-uk and fca-handbook with gdpr and consumer-credit-directive, since jurisdiction is EU and this is not an Open Banking API product.
- Added currency_code because four money columns carried no currency while their descriptions assumed GBP under an EU jurisdiction.
- Widened requested_amount, annual_income, existing_debt_amount and monthly_outgoings to DECIMAL(24,6) to match the house money type.
- Changed annual_income, existing_debt_amount and monthly_outgoings to measure:avg because summing applicants' declared finances across applications is meaningless.
- Made credit_score measure:avg rather than max and added credit_bureau_code, because a score is uninterpretable without its scale owner.
- Reclassified income, outgoings, existing debt and credit score as pii: they are creditworthiness data about an identified natural person.
- Made requested_term_months optional with range 1..180 because credit cards and overdrafts are revolving and carry no term.
- Added product_id as a foreign key to the retail product master so applications can be grouped by the product terms applied for.

Open questions for the data owner:

- Are joint applications one row with combined declared income, or one row per applicant?
- Which bureau scale governs credit_score when more than one agency is queried for an application?

### DP108 Mortgage Application State

[Contract](silver/dp108_mortgage_application_state.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the UK regs open-banking-uk and fca-handbook with gdpr and mortgage-credit-directive, since jurisdiction is EU and this is not an Open Banking API product.
- Added requested_loan_amount and currency_code: the loan-to-value had a valuation but no loan leg and no currency, so it could not be recomputed or checked.
- Turned the stored ratio into the attribute loan_to_value_pct with range 0..150 and added a loan-to-value ratio metric over the two amounts.
- Declared every snapshot measure non-additive over state_ts, because this is a state history and summing document counts or valuations across rows double counts.
- Made documents_required_count a measure so document coverage can be expressed as a ratio metric rather than read row by row.
- Demoted underwriter_assigned_id to the plain attribute assigned_underwriter_id, as no product in the estate owns that key.
- Added customer_id and product_id foreign keys so pipeline state can be grouped by applicant and mortgage product.
- Dropped last_action_date as redundant with state_ts and added days_in_current_stage plus a WITHDRAWN status so stage cycle time and drop-out are measurable.

Open questions for the data owner:

- Is a new state row written for every document received, or only when the workflow stage changes?
- Which valuation survives in property_valuation_amount when a second surveyor report supersedes the first?

### DP109 Retail Deposit Accrual

[Contract](bronze/dp109_retail_deposit_accrual.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Opening, closing and accrued interest balances became measure:sum and were declared non-additive over as_of_date: they are snapshots, not averages, and must never be added across days.
- accrued_interest_balance was previously summed with no non-additivity declared, which double counted the same accrual on every later accrual date.
- accrual_rate_annual_pct became an attribute at DECIMAL(9,6) percent, because an unweighted average of rates across accounts is meaningless.
- Added a yield ratio and a derived annualised yield metric so the earned rate is computed from interest over balance rather than read off the stored rate.
- daily_interest_amount widened to DECIMAL(24,6) to match the house money type.
- Added day_count_basis, without which the daily interest figure cannot be recomputed or audited.
- Added daily_interest_tax_amount because the ledger consumer needs the tax withheld next to the gross accrual in EU jurisdictions.
- Added legal_entity_id and product_id foreign keys and dropped account_tier as filler, since the product master carries the tier.

Open questions for the data owner:

- Is interest accrued on the cleared balance or the ledger balance when a deposit is value dated later?
- Who provides withholding tax where the account holder is tax resident outside the booking country?

### DP110 Open Banking MI Report

[Contract](gold/dp110_open_banking_mi_report.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced the averaged success_rate_pct and service_availability_pct with ratio metrics plus uptime, downtime and planned downtime seconds, because rates cannot be averaged.
- Split http_error_count into client_error_count (4xx) and server_error_count (5xx) so the error-response rate counts only ASPSP-side failures.
- Added total_response_time_ms so mean latency can be re-derived call-weighted, and demoted average_response_time_ms to an attribute.
- Renamed p95_latency_ms to p95_response_time_ms and kept it a max, since percentiles cannot be summed or averaged across endpoints.
- Changed tpp_unique_count to active_tpp_count as an attribute, because a stored distinct count double-counts TPPs when re-aggregated.
- Added api_specification so volumes and errors can be grouped by the AISP, PISP, CBPII and event-notification API families.
- Down-graded the statutory published statistics to internal sensitivity and left only sla_breach_count confidential.
- Extended retention to P7Y and added psd2 to regs, since the MI derives from the onshored SCA-RTS Article 32(4).

Open questions for the data owner:

- Must MI be split by brand and by dedicated versus PSU channel? That would extend the key beyond reporting_date and api_endpoint.
- Is downtime measured by the EBA five-consecutive-failed-requests rule or by platform monitoring uptime?

### DP111 PSD2 SCA Exemption Log

[Contract](bronze/dp111_psd2_sca_exemption_log.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Added transaction_id as an fk to the real-time payment fraud score, since the log could not be tied to the payment it exempted.
- Added currency_code and widened amounts to DECIMAL(24,6); PSD2 thresholds are set in EUR while the draft assumed GBP.
- Replaced the invented EXEMPTION_THRESHOLD code with the real RTS exemptions, from low value and TRA to trusted beneficiary and secure corporate payment.
- Added confirmed_fraud_flag so the Article 18 fraud rate on exempted payments can be computed against the reference rates.
- Added transaction_risk_score and model_id, an fk to the model validation record, to evidence each TRA decision and its model.
- Added cumulative_exempt_amount and payment_channel, and made exemption_threshold_amount an attribute rather than a max measure.
- Removed open-banking-uk and fca-handbook from regs and added gdpr, since this is an EU PSD2 log of customer personal data.
- Dropped reason_code and reviewer_id and replaced applied_date with decision_ts to stay inside the column budget.

Open questions for the data owner:

- Should audit_status live in a separate compliance review product instead of mutating this immutable bronze decision log?
- Is confirmed_fraud_flag back-filled from the fraud case system, and within what window before fraud rates are reported?

### DP112 Trusted Beneficiary Exemption

[Contract](bronze/dp112_trusted_beneficiary_exemption.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Replaced authorized_by_officer_id with sca_method, because RTS Article 13 requires the payer to authenticate the list, not a bank officer.
- Replaced beneficiary_account_id with beneficiary_id and external_account_id, fks to the products that actually own those keys.
- Dropped beneficiary_name, which copies third-party personal data that can be joined from the beneficiary list.
- Replaced exemption_active with exemption_status so pending, suspended, revoked and expired entries are distinguishable.
- Added currency_code and widened max_transaction_amount to DECIMAL(24,6), since the cap was stated without a currency.
- Made max_transaction_amount a summable snapshot limit declared non-additive over time, instead of a meaningless max across customers.
- Added last_amended_ts and covered_payment_type so re-authenticated amendments and the payment types in scope are auditable.
- Declared exemption_id unique, added fresh P1D, and sharpened purpose to bar agents from granting or revoking entries.

Open questions for the data owner:

- exemption_id collides with the SCA decision key of DP111; should this key be renamed trusted_beneficiary_id to avoid confusion?
- Does the bank re-verify whitelist entries periodically, and does expiry require fresh payer authentication?

### DP113 Mobile App Telemetry

[Contract](bronze/dp113_mobile_app_telemetry.fluid.yaml) - bronze - 11 columns before review, 15 after.

- Dropped the IDFA / Google Advertising ID definition of device_id: an advertising identifier is unlawful for the stated fraud and UX purpose, so it is now a pseudonymous app installation id.
- Added customer_id as an optional fk to the customer master so session behaviour can be joined for fraud pattern detection, while pre-login sessions stay unlinked.
- Added device_platform, login_method and device_integrity_status so crash, friction and fraud signals can actually be grouped and explained.
- Changed session_duration_seconds from measure:avg to measure:sum, since dwell time is an additive flow and averages belong in metrics.
- Renamed page_view_count to screen_view_count and corrected its definition: it counts total screen views, not distinct screens.
- Fixed the network_type enum: ETHERNET does not occur on a handset, replaced by OFFLINE and UNKNOWN.
- Raised country_code sensitivity to internal, because coarse geolocation joined to a device identifier is personal data under GDPR.
- Added four KPI metrics (dwell time, crash-impact share, taps per screen view) that the first draft left undefined.

Open questions for the data owner:

- Is 90 days enough, given that repeat-device fraud patterns need a year of history? If not, what aggregate survives expiry?
- Are pre-login browse sessions in scope, and who owns the rule that keeps them unlinked from customer_id?

### DP114 Voice Banking Authentication

[Contract](bronze/dp114_voice_banking_authentication.fluid.yaml) - bronze - 10 columns before review, 14 after.

- Renamed customer_ref to the canonical customer_id and pointed it at the customer master, since no product in the estate owns a key called customer_ref.
- Replaced attempt_number with attempt_count: a sequential attempt number contradicts the one-row-per-session grain and left no denominator for rate metrics.
- Corrected the authentication_method enum: a spoken OTP is a knowledge factor, so the values are now the real text-dependent, text-independent and digit-string voice modes.
- Added match_threshold so an ACCEPT can be explained and threshold changes audited; a match score on its own proves nothing.
- Added authentication_channel, authentication_context and failure_reason so outcomes can be grouped, explained and evidenced for SCA.
- Lowered sensitivity on the session id, outcome, liveness flag and timestamp from restricted to internal: an outcome code is not biometric data.
- Changed call_duration_seconds from measure:avg to measure:sum and moved the average into a per-challenge ratio metric.
- Added four KPI metrics covering challenge volume, acceptance rate and handling time per voice challenge.

Open questions for the data owner:

- Does group compliance treat 1:1 voice verification as outside AI Act high-risk classification, or must engine documentation be retained here?
- Is one year enough, given that payment fraud disputes citing a voice authentication can be raised later than that?

### DP115 Chatbot Interaction Log

[Contract](silver/dp115_chatbot_interaction_log.fluid.yaml) - silver - 10 columns before review, 13 after.

- Dropped agent_escalation_required: it duplicates the ESCALATED value of resolution_status, and one row cannot carry two conflicting outcomes.
- Corrected customer_id to a pseudonymised, not anonymised, reference so it stays pii, and made it optional because pre-login web chats have no customer.
- Added customer_authenticated so the disclosure boundary of each conversation is visible and unlinked rows are explainable.
- Widened intent_confidence_pct to DECIMAL(9,6) per the percentage convention and kept it as an average that must never be summed.
- Added interaction_channel, language_code and nlu_model_version, without which intent quality cannot be attributed or explained.
- Changed interaction_duration_seconds from measure:avg to measure:sum, since elapsed time is an additive flow.
- Added ABANDONED to resolution_status: a customer walking away is neither a timeout nor an inconclusive answer.
- Rewrote the purpose, which simultaneously promised intent-recognition improvement and forbade any conversation model training.

Open questions for the data owner:

- Must conversations classified as COMPLAINT be kept under complaint-record retention rather than expiring with this product at one year?
- Do consumers need conversation-count KPIs such as true containment rate, which would require a distinct count over interaction_id?

### DP116 Wealth Portfolio Summary

[Contract](gold/dp116_wealth_portfolio_summary.fluid.yaml) - gold - 10 columns before review, 15 after.

- Declared portfolio valuation, cash, cost basis and unrealised profit or loss as snapshot stocks that must never be summed across as-of dates.
- Changed the three return percentages from measure:avg to attributes, because time-weighted returns cannot be averaged across portfolios.
- Added cash_balance_amount and total_cost_basis_amount so the valuation and the unrealised result can be explained and reconciled.
- Added index_code as a foreign key to the Index Master (DP018), since a benchmark return is meaningless without naming the benchmark.
- Added return_basis and service_model so returns are comparable and portfolios can be grouped by mandate type for MiFID II reporting.
- Tightened purpose to exclude investment advice, suitability and rebalancing, matching the restricted AI classification.
- Added three KPI metrics (AUM snapshot, unrealised gain share, cash weight) that the draft lacked entirely.

Open questions for the data owner:

- Are the return percentages net of fees and of withholding tax, and are they time-weighted for every mandate type?
- Which FX rate source and snapshot time convert non-base-currency holdings into the portfolio base currency?

### DP117 Retail Trade Execution

[Contract](bronze/dp117_retail_trade_execution.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Split the overloaded trade_status enum into execution_status and settlement_status, which a trade holds independently of each other.
- Made execution_price an attribute and added gross_consideration_amount, because averaging execution prices across trades is meaningless.
- Added venue_mic as a foreign key to the Exchange Directory (DP023); MiFID II best execution cannot be evidenced without the execution venue.
- Added account_id and total_charges_amount for settlement booking and for MiFID II ex-post costs and charges disclosure.
- Renamed quantity to executed_quantity so filled units are never confused with ordered units.
- Dropped the redundant isin column; the instrument master (DP008) already carries the ISIN for instrument_id.
- Pointed order_id at the order management audit trail (DP271) and customer_id at customer demographics (DP084), which own those keys.
- Added four KPI metrics covering filled consideration, volume-weighted price, charges share and failed settlement.

Open questions for the data owner:

- Are fractional share fills reported per client, or aggregated into a street-side block that clients hold a share of?
- Which components sit inside total_charges_amount, and is any FX conversion markup included in it?

### DP118 Loyalty Point Balance

[Contract](silver/dp118_loyalty_point_balance.fluid.yaml) - silver - 11 columns before review, 16 after.

- Declared the points balance, its liability value and every year-to-date total as snapshots that must not be added across as-of dates.
- Removed psd2 from regs: loyalty points are neither funds nor a payment service, so PSD2 does not govern this product.
- Changed the points columns from DECIMAL(14,2) to BIGINT, because scheme points accrue in whole units rather than in money.
- Renamed primary_card_id to card_id so the foreign key matches the card identifier that DP137 owns.
- Added redemption_value_amount and currency_code so the unredeemed points liability under IFRS 15 becomes measurable.
- Added ytd_points_expired and expiring_points_quantity so balance movement reconciles and points at risk of expiry are visible.
- Added loyalty_programme_code for grouping and renamed last_transaction_date to last_point_activity_date for precision.
- Added a P1D freshness target and four KPI metrics, none of which the draft defined.

Open questions for the data owner:

- What is the monetary value of one point per redemption channel, and which team owns that conversion rate?
- Do points expire per accrual lot on a rolling basis, or on a single programme anniversary date?

### DP119 Retail Dispute Initiation

[Contract](bronze/dp119_retail_dispute_initiation.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Dropped disputed_ts, which restated initiated_date, and reused the slot for amounts the chargeback workflow actually needs.
- Added provisional_credit_amount and recovered_amount so PSD2 Article 73 provisional refunds and scheme recoveries are measurable.
- Added card_scheme, merchant_category_code and liability_bearer so disputed value can be grouped, explained and allocated to the liable party.
- Added resolution_elapsed_days as an average measure so resolution timeliness against the scheme and PSD2 deadlines is reportable.
- Removed open-banking-uk and fca-handbook from regs: a card chargeback is not an Open Banking resource and the product is EU-jurisdiction.
- Raised retention from P3Y to P7Y so dispute evidence lives as long as the underlying transaction records it defends.
- Added four KPI metrics: disputed value, scheme recovery rate, provisional-credit coverage and mean days to resolve.

Open questions for the data owner:

- When a claim is re-presented under a different scheme reason code, do we keep the original dispute_id or open a new row?
- Is provisional credit recorded here or only in the ledger, and who books the reversal when the chargeback fails?

### DP120 Fraud Case Status (Retail)

[Contract](silver/dp120_fraud_case_status_retail.fluid.yaml) - silver - 12 columns before review, 16 after.

- Raised class to restricted and added sar_filed, because fraud case content and suspicious activity referrals carry tipping-off risk.
- Replaced the refund_authorized flag with confirmed_loss_amount, customer_reimbursed_amount and recovered_amount so fraud loss and reimbursement are measurable.
- Renamed investigation_type to fraud_typology and added APP_SCAM, MULE_ACCOUNT and internal fraud, the typologies the original enum omitted.
- Turned assigned_investigator_id into a pii attribute because no product owns investigator identifiers as a key.
- Added detection_channel so cases can be explained by how the fraud was found, not only by what it was.
- Removed fca-handbook from regs because the product is EU-jurisdiction; PSD2 and GDPR are the applicable rules.
- Added four KPI metrics: confirmed loss, customer reimbursement rate, recovery rate and estimate-to-confirmed loss ratio.
- Extended purpose to forbid autonomous suspicious activity filing, matching the new sar_filed column.

Open questions for the data owner:

- Is this product or finance the golden source for confirmed fraud loss once the amount is booked to the general ledger?
- Are APP scam cases opened here as well as in the payment recall workflow, and how is double counting of the loss prevented?

### DP121 Customer Affordability Score

[Contract](silver/dp121_customer_affordability_score.fluid.yaml) - silver - 10 columns before review, 14 after.

- Declared all six measures non-additive over as_of_date, because summing daily monthly-income snapshots across dates double counts every customer.
- Added currency_code, without which the monthly amounts cannot be aggregated or compared safely.
- Added model_id as a foreign key to the model inventory plus model_version, so any affordability figure traces to the model that produced it.
- Added income_verification_method so assessments built on Open Banking data can be told apart from declared or bureau income.
- Fixed assessment_confidence_pct to DECIMAL(9,6) and bounded data_source_days to 0..730, replacing an open-ended range rule.
- Renamed fixed_obligations to fixed_monthly_obligations and defined expense as total outgoings including them, so disposable income reconciles.
- Raised retention from P3Y to P7Y so the affordability evidence outlives the credit agreement it supports.
- Rewrote purpose and added four KPI metrics: mean score, debt-to-income, disposable-income ratio and negative disposable income exposure.

Open questions for the data owner:

- Is an assessment with under ninety days of transaction history usable for a lending decision, or must it be re-run?
- Do we retain every daily snapshot or only month-end plus the dates an actual credit decision relied on?

### DP122 Spend Categorization Profile

[Contract](gold/dp122_spend_categorization_profile.fluid.yaml) - gold - 10 columns before review, 16 after.

- Added currency_code and credit_debit_indicator so amounts are additive within one currency and spend is separated from inflows, as ISO 20022 models a transaction.
- Added account_id as a foreign key to the Open Banking account list so category spend can be grouped by account instead of silently merging joint accounts.
- Added merchant_mcc, the ISO 18245 merchant category code carried on the transaction and the strongest external evidence for the predicted category.
- Extended the category code list with HOUSING, CASH_WITHDRAWAL, FEES_AND_INTEREST and INCOME, without which a budget view cannot classify every transaction.
- Replaced free-text ml_model_version with model_id as a foreign key to the model inventory plus a model_version attribute.
- Replaced the redundant user_feedback_flag and free-text correction with customer_feedback and a coded customer_corrected_category on the same code list.
- Fixed category_confidence_pct to DECIMAL(9,6) per the percent convention and added scored_ts so re-scores and model drift are traceable.
- Removed fca-handbook because the jurisdiction is EU, added psd2 as the basis for using account transaction data, and added four KPI metrics.

Open questions for the data owner:

- Which taxonomy is authoritative for customer-facing categories when the model output and the MCC mapping disagree?
- Does the PFM consent cover reuse of customer corrections as training labels, or is a separate basis needed?

### DP123 Salary Identification Flag

[Contract](silver/dp123_salary_identification_flag.fluid.yaml) - silver - 10 columns before review, 16 after.

- Removed fca-handbook and open-banking-uk because the jurisdiction is EU, and added gdpr and psd2, the rules that actually govern this inference.
- Added currency_code, without which a salary estimate cannot be compared between customers or added at all.
- Declared estimated_monthly_salary, latest_salary_amount and observed_credit_count non-additive over salary_flag_date, as each is a window snapshot.
- Replaced source_bank_id, which no product owns, with bic pointing at the BIC master, and added employer_name to evidence creditor matching.
- Replaced salary_inflow_date, a DATE column holding a day of the month, with last_salary_credit_date and an integer expected_credit_day.
- Added observed_credit_count, latest_salary_amount and lookback_months so the estimate can be reproduced and a missed payroll run detected.
- Added FOUR_WEEKLY and IRREGULAR to salary_frequency and reworked detection_method, since bureau credits and gig income were unrepresentable.
- Fixed detection_confidence_pct to DECIMAL(9,6), dropped the vague last_verified_date, and added four KPI metrics.

Open questions for the data owner:

- Should retention follow the life of any lending agreement that relied on this flag rather than a fixed three years?
- Who owns the rule for combining several irregular credits into one income figure for gig and multi-employer customers?

### DP124 Subscription Identification

[Contract](silver/dp124_subscription_identification.fluid.yaml) - silver - 11 columns before review, 16 after.

- Renamed monthly_amount to cycle_amount, which is what it held, and added monthly_equivalent_amount so commitments can be totalled across weekly, quarterly and annual cycles.
- Added account_id, because the account a debit will land on is unknowable otherwise and overdraft prevention is the stated purpose.
- Added next_expected_payment_date and dropped debit_day_of_month, which was meaningless for weekly, quarterly and annual cycles.
- Added payment_mechanism, since a direct debit, a card continuous payment authority and a VRP give the customer different cancellation rights.
- Added mandate_id as a foreign key to the Open Banking direct debit mandates, tying an inferred pattern to the real instruction.
- Added subscription_status so lapsed and cancelled patterns are excluded from committed outgoings and from customer alerts.
- Removed the circular SUBSCRIPTIONS value from merchant_category, added SOFTWARE, NEWS_MEDIA and CHARITY, and added FOUR_WEEKLY to payment_frequency.
- Removed psd2 because the jurisdiction is UK, added fca-handbook for overdraft alerting, fixed the confidence precision and added four KPI metrics.

Open questions for the data owner:

- Does a detected card continuous payment authority give the customer the same cancellation route as a direct debit, and who tells them?
- May this product seed VRP consent proposals, or must a VRP journey always start at the merchant?

### DP125 Account Switching Request

[Contract](bronze/dp125_account_switching_request.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed open-banking-uk from regs: CASS is a Pay.UK scheme obligation, not an Open Banking API requirement.
- Dropped switch_code and its invented UK001|UK002|UK003 enum, which is not a real CASS code list.
- Replaced the receiving_bank_id and originating_bank_id fks, owned by no product, with old_provider_sort_code as a plain attribute.
- Renamed new_account_id to account_id and old_account_id to external_account_id so both fks point at owning masters.
- Narrowed instruction_type to FULL_SWITCH and PARTIAL_SWITCH; CLOSURE is an outcome of a full switch, not an instruction type.
- Renamed target_completion_date to agreed_switch_date and corrected the seven day CASS window to working days.
- Added switch_transfer_amount, currency_code, direct_debit_count and standing_order_count so switch value and workload are measurable.
- Renamed beneficiary_name to account_holder_name and added switch_guarantee_applies and rejection_reason to explain outcomes.

Open questions for the data owner:

- Are partial switches delivered on this feed, or only full switches covered by the CASS Guarantee?
- Does the scheme reuse cass_request_id when an instruction is re-presented after a technical rejection?

### DP126 Account Switching Status

[Contract](gold/dp126_account_switching_status.fluid.yaml) - gold - 11 columns before review, 16 after.

- Replaced the averaged completion_percentage with direct debit total and redirected counts plus a ratio metric, as percentages cannot be aggregated.
- Dropped status_updated_date, which duplicated the date part of status_updated_ts and added no information.
- Replaced estimated_completion_date with the mandated agreed_switch_date; the CASS switch date is agreed, not estimated.
- Added CANCELLED and FAILED to switch_status with a status_reason column, and renamed FUNDS_TRANSFERRED to BALANCE_TRANSFERRED to match CASS wording.
- Renamed old_account_id to external_account_id and added cass_request_id so every fk points at an owning product.
- Added instruction_type, balance_transferred_amount and currency_code so full and partial switches and switched value can be reported.
- Removed open-banking-uk from regs: a CASS status resource is not part of the Open Banking API standard.
- Raised retention from P1Y to P7Y so switch evidence survives the FCA complaint and CASS Guarantee window.

Open questions for the data owner:

- Is a row retained after COMPLETED, or purged once the app stops showing the switch?
- Does current_step_number follow the published CASS journey or an internal milestone list?

### DP127 Card PIN Change Event

[Contract](bronze/dp127_card_pin_change_event.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Removed PIN_ATTEMPTS from the event_type enum: it is a counter, not an event type, and pin_attempt_count already carries it.
- Dropped audit_officer_id, an fk no product owns and a review field that breaks the immutable event grain.
- Renamed geographic_location to country_code as an fk to the ISO 3166 country master, matching its two letter regex.
- Reclassified device_fingerprint from internal to tokenized, since a device hash is pseudonymised personal data.
- Added authentication_method so the strong customer authentication evidence sits with the PIN operation itself.
- Added customer_id and atm_id so PIN events can be grouped by customer and located for fraud investigation.
- Added ONLINE_BANKING to channel, PIN_UNBLOCK to event_type, and bounded pin_attempt_count to the PIN try counter range.
- Added psd2 to regs and a UUID regex on event_id, which its description already claimed.

Open questions for the data owner:

- No card instance master exists in the estate; which product should own card_id?
- Are branch PIN re-issues captured on this stream, or only ATM and digital channels?

### DP128 Overdraft Limit Status

[Contract](bronze/dp128_overdraft_limit_status.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Dropped stored arranged_utilisation_pct because averaging utilisation percentages across accounts is meaningless; utilisation is now a ratio metric over drawn and limit.
- Declared every limit, drawn and tolerance amount a snapshot measure non-additive over as_of_date, replacing the inconsistent mix of max and sum roles.
- Renamed unarranged_overdraft_limit to unarranged_overdraft_tolerance and its balance to unarranged_overdrawn_amount: an unarranged overdraft is a tolerance, not an approved limit.
- Removed VULNERABLE from customer_category and set its sensitivity to internal: vulnerability is a separate flag owned by DP136 and a segment code is not public reference data.
- Replaced the derived days_since_limit_change with last_limit_change_date so the value cannot go stale between snapshots.
- Added customer_id, arranged_facility_status, overdraft_interest_rate_pct and days_overdrawn_rolling_90d so exposure can be netted, priced and explained.
- Added the EU Consumer Credit Directive to regs because it, not PSD2 alone, governs overdraft facilities and overrunning.
- Added four KPI metrics: utilisation, undrawn headroom, total overdraft exposure and unarranged overdrawn exposure.

Open questions for the data owner:

- Is the unarranged tolerance set per account or is it a product-level policy ceiling that belongs in the retail product master?
- Must all daily snapshots be kept for seven years, or only month-ends, given GDPR storage limitation?

### DP129 Unarranged Overdraft Alert

[Contract](silver/dp129_unarranged_overdraft_alert.fluid.yaml) - silver - 12 columns before review, 15 after.

- Made threshold_amount, current_balance and consecutive_days_overdrawn attributes, renaming the balance to balance_at_alert: per-event values cannot be summed across alerts.
- Added currency_code, which was missing even though the row carries three money amounts that must never be added across currencies.
- Rebuilt the alert_type enum around real overdraft triggers and removed FROZEN_ACCOUNT, which is an account state rather than an overdraft alert.
- Removed the enum rule from notification_channels because a rule constrains the column value, not the members of an ARRAY column.
- Renamed risk_team_assigned to credit_review_referred so the flag states that a human reviewed the case, which the restricted AI purpose requires.
- Added customer_id and minutes_to_remediation so alerts can be grouped by borrower and remediation speed can be measured.
- Extended retention to P7Y because this row is the evidence that the customer was told about the overrunning.
- Added four KPI metrics covering alerted overrun, the share still unresolved and mean time to remediation.

Open questions for the data owner:

- Is a new alert raised for every breach event, or is one alert updated while the account stays overdrawn?
- Does a WAIVED remediation status require a recorded human decision, and which product holds it?

### DP130 Fee Collection Event

[Contract](bronze/dp130_fee_collection_event.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Retyped fee_amount from DECIMAL(12,2) to the house statement amount DECIMAL(24,2).
- Removed OVERDRAFT_INTEREST from fee_type because interest is net interest income, not fee and commission income, and is accrued elsewhere.
- Replaced the vague product_tier with product_id as a foreign key to the retail product master DP066, which owns that key.
- Replaced free-text waiver_reason with an enumerated adjustment_reason covering waivers and reversals so revenue leakage can be analysed.
- Added customer_id and legal_entity_id so fee income can be reported by customer and by the booking entity the ledger posts to.
- Added collection_failure_reason and reversed_fee_event_id so failed collections can be triaged and reversals traced to the original charge.
- Added the Payment Accounts Directive to regs because the annual Statement of Fees is built from exactly this data.
- Added four KPI metrics for billed, collected and waived amounts and the collection rate; the draft declared none.

Open questions for the data owner:

- Is a reversal always a separate event with a positive amount, or do some source systems post a negative fee_amount?
- Which product owns the retail fee tariff, so a charge can be recalculated from the published price?

### DP131 Digital Wallet Tokenization

[Contract](bronze/dp131_digital_wallet_tokenization.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Made device_id a plain attribute because no product in the index owns device_id as a key, so the fk pointed at nothing.
- Renamed card_reference to the canonical card_id and pointed it at DP137, the only product keyed by card_id.
- Reset token_lifecycle_id to internal sensitivity and renamed risk_score to device_risk_score, keeping it an attribute because scores are not additive.
- Added token_requestor_id and token_assurance_level so EMVCo provisioning quality and requestor mix can be analysed.
- Renamed geographic_location to country_code and made it a dimension, since it is an ISO 3166 grouping code and not free text.
- Gave wallet_token_id a count_distinct measure role so distinct token volumes and a revocation rate can be defined.
- Added a normalised provisioning_decision and kept issuer_response_code as the raw switch code, replacing its contradictory description.
- Extended the device_os enum with OTHER to cover wearables and embedded in-car wallets that also provision tokens.

Open questions for the data owner:

- Is device_id a per-wallet salted hash or stable across wallet providers, and who holds the re-identification key?
- Does dispute and chargeback evidence require token lifecycle history beyond the P1Y log retention?

### DP132 Push Notification Dispatch

[Contract](bronze/dp132_push_notification_dispatch.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Made device_id a plain attribute because no product in the index owns device_id as a key, so the fk pointed at nothing.
- Added customer_id as the recipient key and made account_id optional, since security and servicing alerts go to a customer rather than to an account.
- Renamed customer_consent_id to the owned key consent_id, pointed it at DP086 and made it optional because statutory alerts rely on legal obligation, not consent.
- Added template_id as an fk to the notification template master so audit can reconstruct wording without retaining message content.
- Renamed channel to channel_code to match the template master key, and added failure_reason_code without which FAILED rows cannot be triaged.
- Dropped customer_opened as redundant, since it only restates whether opened_ts is populated.
- Added provider_message_id with a count_distinct role, giving the log a countable dispatch measure and a reconciliation key to the gateway.
- Made content_hash mandatory so every dispatch carries tamper-evident evidence of the content that was rendered.

Open questions for the data owner:

- Does evidencing statutory PSD2 and GDPR notifications need retention beyond P1Y, given complaint limitation periods?
- Which system is authoritative for opened_ts on iOS push, where read receipts are not guaranteed?

### DP133 E-Statement Generation

[Contract](gold/dp133_e_statement_generation.fluid.yaml) - gold - 13 columns before review, 16 after.

- Removed mifid-ii from regs, because a retail current-account e-statement is not an investment periodic statement.
- Changed transaction_count from count_distinct to measure:sum, since a pre-aggregated count is additive across statements.
- Added currency_code plus opening, closing, debit and credit amounts, without which the statement product holds no figures at all.
- Declared both balances non-additive over statement_period_end_date, as they may be summed across accounts at one period end only.
- Added delivery_channel so paperless versus postal delivery compliance can be measured per customer population.
- Dropped customer_viewed and file_size_bytes as low-value filler to stay inside the sixteen-column limit.
- Dropped retention_expiry_date because it is derivable from the period end and the P7Y policy, keeping archive_location instead.
- Changed transaction_count sensitivity from none to internal, since a customer transaction volume is not public reference data.

Open questions for the data owner:

- Do legal holds override the P7Y expiry derived from the period end, and which system records the hold?
- Are reissued statements linked to the statement they supersede, or only inferable from generation_ts order?

### DP134 Joint Account Relationship

[Contract](silver/dp134_joint_account_relationship.fluid.yaml) - silver - 12 columns before review, 15 after.

- Replaced last_activity_date with mandate_last_reviewed_date because transaction and login recency is behavioural data the stated purpose forbids.
- Added joint_ownership_type and ownership_percentage so survivorship rights and each party's share are explicit for deceased and estate handling.
- Added open_banking_consent_permitted because PSD2 third-party access to a joint account turns on which party may grant that consent.
- Extended account_owner_role with POWER_OF_ATTORNEY and COURT_APPOINTED_DEPUTY and raised its sensitivity to internal, as a party's capacity is personal data.
- Renamed transaction_limit_currency to the canonical currency_code and made it mandatory so every row states the currency of its limit.
- Replaced the vague LIMITED access level with VIEW_ONLY and OWN_ENTRIES_ONLY, the distinction Open Banking joint-account access actually needs.
- Made transaction_limit_amount a sum measure declared non-additive over time, since standing limits add across parties at one date only.
- Raised latency from periodic to intraday because a revoked mandate must reach payment authorisation the same day, not in a nightly batch.

Open questions for the data owner:

- Does one joint owner's Open Banking consent expose the co-owner's transactions, and may either party revoke it alone?
- Is this product or the core banking mandate store the golden source for signature thresholds and per-party limits?

### DP135 Minor/Custodial Account Link

[Contract](silver/dp135_minor_custodial_account_link.fluid.yaml) - silver - 12 columns before review, 15 after.

- Removed open-banking-uk and fapi from regs because this is EU-jurisdiction account settings data, not a UK API security artefact.
- Renamed minor_customer_id to the canonical customer_id and pointed it at the customer master, since no product owns the old key name.
- Widened spending_limit_amount to DECIMAL(24,6) and made it a sum measure declared non-additive over time, as house convention for money.
- Added parental_approval_threshold_amount because the approval flag alone gives the authorisation engine no value to test a payment against.
- Added guardian_relationship_type so a court-appointed guardianship can be told apart from an ordinary parental mandate.
- Replaced the allowed-category list with blocked_merchant_category_codes, the ISO 18245 blocklist that youth card controls actually use.
- Renamed spending_limit_currency to currency_code and last_verified_date to guardianship_last_verified_date for canonical, unambiguous names.
- Added cash_withdrawal_permitted and three KPI metrics covering spending authority and the share spendable before approval is needed.

Open questions for the data owner:

- Is the control set versioned here, or does each row hold only current settings with change history kept in the auth engine?
- When two guardians hold separate rows on one youth account, whose instruction wins if their limits disagree?

### DP136 Customer Vulnerability Flag

[Contract](silver/dp136_customer_vulnerability_flag.fluid.yaml) - silver - 12 columns before review, 16 after.

- Raised class to restricted because health and mental capacity vulnerability drivers are GDPR Article 9 special category data.
- Removed fca-handbook from regs because the product is EU-jurisdiction; GDPR, including Article 9, is the applicable rule.
- Rebuilt the vulnerability_type enum around the real drivers, adding mental capacity, domestic abuse and low financial resilience.
- Added arrears_amount_at_identification, concession_amount and currency_code so hardship exposure and the relief granted are measurable.
- Added support_measure_applied so the forbearance or communication adjustment actually given to the customer is recorded.
- Added explicit_consent_recorded_flag because recording special category vulnerability data needs a lawful basis on each flag.
- Made hardship_score an attribute and identified_source a dimension, since averaging a severity score across customers is meaningless.
- Turned reviewed_by_officer_id into a pii attribute and dropped expiry_date, which duplicated the next_review_date governance loop.

Open questions for the data owner:

- Which GDPR Article 9 lawful basis does the bank rely on for health and capacity flags, and is it recorded per flag or per customer?
- Must vulnerability flags be suppressed from credit decisioning and pricing systems, and which control enforces that boundary?

### DP137 Card Freeze/Unfreeze State

[Contract](bronze/dp137_card_freeze_unfreeze_state.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Dropped the free-text reason_description column: it duplicates freeze_reason_code and pushes unstructured customer PII into a stream the card switch never reads.
- Added prior_freeze_status so consumers can tell a freeze from an unfreeze and discard duplicate or out-of-order events.
- Added freeze_scope because modern card controls block only one channel, so a bare FROZEN flag misleads fraud and servicing users.
- Added auto_unfreeze_ts to record when a temporary block lapses, which otherwise leaves cards looking permanently frozen.
- Added freeze_activation_latency_ms and frozen_duration_minutes as average-only measures to evidence the PSD2 Article 68(4) duty to unblock without delay.
- Removed notification_sent_flag and fraud_engine_flagged_flag as filler already carried by notification_method NONE and freeze_initiated_by.
- Reclassified card_id as tokenized rather than pii because it holds a network token or masked PAN held under PCI DSS.
- Rewrote purpose to name the permitted AI use, explaining current lock state, and to forbid agent-driven unblocking without strong customer authentication.

Open questions for the data owner:

- Is freeze_scope authoritative at the card switch, or can scheme stand-in processing approve a transaction while the card is frozen?
- Who owns the auto-unfreeze expiry when a temporary block lapses, the mobile app or the card switch?

### DP138 Travel Notice Event

[Contract](bronze/dp138_travel_notice_event.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Corrected the event_ts definition: with travel_notice_id and event_ts both in the key the grain is one row per status change, not the latest state of the notice.
- Renamed notification_method to submission_channel because it records how the customer lodged the notice, not any outbound notification.
- Added notice_lead_time_hours and trip_duration_days as average-only measures so operations can see late filings, the main cause of travel blocks.
- Reclassified cards_covered from pii to tokenized since the channel supplies card tokens rather than personal data.
- Sharpened purpose to name the permitted fraud-prevention use and restate the ban on continuous location tracking and behavioural profiling.

Open questions for the data owner:

- Does dispute evidencing need notices beyond the declared P1Y retention, given scheme chargeback windows of up to 540 days?
- Does the fraud engine honour additional_countries, or only destination_country_code, when relaxing geo-velocity rules?

### DP139 Address Change Verification

[Contract](silver/dp139_address_change_verification.fluid.yaml) - silver - 13 columns before review, 16 after.

- Cut retention from P10Y to P5Y, the AMLD Article 40 record-keeping period, and removed the kyc reg tag, which names a process rather than a regulation.
- Demoted reviewed_by_officer_id to a plain attribute renamed reviewed_by_employee_id because no product in the index owns an officer key.
- Renamed the bureau_ columns to verification_ and added verification_source_type, since postal files and government registries are not credit bureaus.
- Added verification_match_score as an average-only measure so consumers see match confidence, not just a pass or fail status.
- Added resolution_elapsed_days and dropped review_date, since elapsed request-to-decision time is the service level AML operations is held to.
- Added verification_id as a foreign key to the Identity Verification Report so the identity evidence behind a change is traceable.
- Renamed new_address_string and prior_address_string to new_address_full and prior_address_full, dropping the type suffix from business names.
- Rewrote purpose to name the permitted AI use, triage of verification evidence for a human reviewer, and to bar automated approval.

Open questions for the data owner:

- Which sources count as independent evidence for a due diligence refresh, and is a postal address file alone sufficient?
- Does a MISMATCH block card dispatch and statement redirection to the new address until the KYC review closes?

### DP140 PFM Budget Goal Status

[Contract](gold/dp140_pfm_budget_goal_status.fluid.yaml) - gold - 12 columns before review, 15 after.

- Replaced created_date as the time column with a new as_of_date snapshot column, because a status product must state the date its progress figures are true for.
- Made target_amount and current_amount measure:sum and declared both non-additive over as_of_date, as they are snapshot balances that must not be added across dates.
- Demoted progress_percentage to an attribute and added a funding ratio metric, because percentages must never be averaged or summed across goals.
- Added currency_code as a foreign key to the currency master, since the goal amounts were stated without any currency.
- Added account_id so the accumulated amount can be reconciled to the savings account that funds the goal.
- Widened money to DECIMAL(24,6) and percent to DECIMAL(9,6), and replaced last_updated_date with a TIMESTAMP named last_updated_ts.
- Removed psd2 from regs: an internally generated budget goal record is not payment service data.
- Marked the user-entered goal_name as pii and renamed category_code to spend_category_code with a defined scope.

Open questions for the data owner:

- Is snapshot history required for goal progress trends, or is current state at as_of_date enough for the mobile app?
- Does seven year retention of voluntary PFM goal data meet GDPR minimisation, or should it end 13 months after goal closure?

### DP141 Savings Round-up Transfer

[Contract](bronze/dp141_savings_round_up_transfer.fluid.yaml) - bronze - 12 columns before review, 13 after.

- Renamed triggering_transaction_id to transaction_id and pointed it at the account transaction product, because no product owns the former key name.
- Renamed source_account_id to account_id so the debited funding account joins the internal account master on its owned key.
- Demoted transaction_amount to an attribute: it belongs to the triggering card transaction and summing it here double counts card spend.
- Added currency_code as a foreign key to the currency master, since the round-up and transaction amounts carried no currency.
- Widened the money columns to DECIMAL(24,6) and renamed round_to_nearest to rounding_increment_amount.
- Removed sepa from regs because an on-us transfer between two accounts of the same customer raises no SEPA scheme message.
- Extended failure_reason_code with ACCOUNT_BLOCKED and DAILY_CAP_REACHED, two dominant real rejection causes, and kept it optional.
- Made destination_account_id a plain attribute because no product owns that key name; it resolves to account_id in the account master.

Open questions for the data owner:

- Are round-ups executed as on-us book transfers or as VRP sweeping payments, which would add scheme and consent products upstream?
- Is there a daily or monthly round-up cap per customer that should be carried on the event so cap breaches can be analysed?

### DP142 Retail Cross-sell Propensity

[Contract](silver/dp142_retail_cross_sell_propensity.fluid.yaml) - silver - 11 columns before review, 14 after.

- Replaced the free-text propensity_model_id with model_id as a foreign key to the model inventory, ending its overlap with model_version.
- Demoted score_percentile to an attribute, because percentile ranks cannot be meaningfully averaged or added across customers.
- Added customer_segment_code, without which the segment-relative percentile carried on the row cannot be interpreted or grouped.
- Added offer_rank so the next-best-action ordering the product is named for is actually present on the row.
- Added marketing_consent_flag so campaign selection cannot contact customers who have withheld or withdrawn consent under GDPR.
- Added top_feature_names to give agents a usable explanation of each score alongside the full SHAP product.
- Dropped feature_count as filler, widened propensity_score to DECIMAL(12,8) and score_percentile to DECIMAL(9,6), and made recommendation_context a dimension with a clearer EXISTING_HOLDINGS value.
- Cut retention from P7Y to P13M, since weekly marketing scores do not need seven years under GDPR data minimisation.

Open questions for the data owner:

- Which lawful basis covers scoring customers without marketing consent, and should they be excluded before scoring rather than after?
- Is a 13 month history enough for the model validation lookback, or does model risk need the full development window retained?

### DP143 Complaint Logging Event

[Contract](bronze/dp143_complaint_logging_event.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Dropped open-banking-uk and fca-handbook from regs: an EU-jurisdiction complaint register is governed by PSD2 Article 101 and the GDPR, not UK rules.
- Added final_response_ts and complaint_outcome because response-deadline adherence and uphold rates cannot be measured from a deadline date alone.
- Added account_id, product_id and currency_code so complaint volumes and disputed value can be attributed to a product and netted per currency.
- Added redress_paid_amount as an additive measure so redress cost, refund coverage and provisioning can be quantified.
- Dropped complaint_subject as a duplicate of the narrative and priority_level as unused filler to stay inside the column budget.
- Dropped assigned_handler_id: no product in the index owns a staff identifier, so the fk pointed at nothing.
- Recast complaint_category from a claimed FCA typology to an internal EU-facing category list and re-tagged the narrative as pii.
- Widened the money columns to DECIMAL(24,6) per the money convention and made narrative sensitivity consistent with the restricted class.

Open questions for the data owner:

- Are response deadlines counted in business days per the local ADR regime, and which holiday calendar applies?
- Who owns the mapping from complaint_category to the supervisory complaint-volume return?

### DP144 Deceased Notification Event

[Contract](bronze/dp144_deceased_notification_event.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced psd2 and fca-handbook in regs with gdpr: the freeze duty flows from national succession law, and the UK Handbook does not apply in the EU.
- Added affected_account_count, frozen_balance_amount and currency_code so the volume and value immobilised by a freeze can actually be reported.
- Added freeze_latency_minutes so the near-real-time freeze commitment is measurable inside the semantic layer.
- Added verification_evidence_type because verification_status alone does not say on what document the death was verified.
- Renamed account_freeze_timestamp to account_freeze_ts and affected_accounts to affected_account_ids for naming consistency.
- Re-tagged legal_representative_flag from pii to internal: a boolean about the estate identifies nobody, and it is needed as a dimension.
- Dropped free-text case_notes, which carried restricted content with no analytic use, to make room for the freeze measures.
- Declared frozen_balance_amount non-additive across notification dates, since it is a balance snapshot taken at the moment of freeze.

Open questions for the data owner:

- Which member-state succession rules set the freeze scope, and are joint accounts included in affected_account_ids?
- Is a separate account-level freeze product needed, since an array of account ids cannot be joined to the account master?

### DP145 Dormant Account Status

[Contract](silver/dp145_dormant_account_status.fluid.yaml) - silver - 12 columns before review, 16 after.

- Changed current_balance from measure:avg to measure:sum and declared it non-additive over as_of_date, since averaging balances hides the escheatment exposure.
- Made current_balance mandatory, because a null balance silently drops an account out of the escheatment population.
- Dropped open-banking-uk and fca-handbook from regs: escheatment follows national unclaimed-property law, with the GDPR over the retained customer data.
- Added country_code as an fk to the country master so the dormancy and escheatment regime that applies to the account can be identified.
- Added dormancy_threshold_days and escheat_due_date so a dormancy decision can be explained and its surrender deadline tracked.
- Added customer_contactable_flag, the practical trigger for escheatment once reactivation mail is returned undeliverable.
- Extended dormancy_status with ESCHEATED and REACTIVATED, and account_type with TERM_DEPOSIT, to close gaps in both code lists.
- Made dormancy_flag_date optional, because accounts still classified ACTIVE have never been flagged as dormant.

Open questions for the data owner:

- Which activity resets dormancy: do interest credits and fee debits count, or only customer-initiated transactions?
- Does the national reclaim window outlast the P7Y retention, given customers can reclaim escheated funds years later?

### DP552 Account Posting Ledger Entry

[Contract](bronze/dp552_account_posting_ledger_entry.fluid.yaml) - bronze - 0 columns before review, 15 after.

- Grain fixed at one row per posting (posting_id); pending and future-dated entries are rows with entry_status_code PDNG or FUTR, not a separate product.
- Amount is stored unsigned with credit_debit_indicator; entry status and bank transaction code use the camt.053 code sets (CreditDebitCode, ExternalEntryStatus1Code, BTC domain/family/sub-family).
- Reversals are separate postings with reversal_indicator=true carrying the original end_to_end_id, so turnover and balances must include them rather than exclude them.
- ledger_balance_after_amount is the running balance after the posting, declared non-additive over booking_ts; statement balances (camt.053 OPBD/CLBD) are derived from it, not stored.
- Interest accrual detail (DP109), fee schedule detail (DP130) and card authorisation holds (DP531) are left to those products; this ledger holds only the financial effect on the account.
- No upstream is declared because this is the bronze book of record; account_id resolves to the Deposit Account Master DP553 and currency_code to DP021, both bronze.
- Retention P10Y as an accounting record feeding IReF/BSI deposit lines; class confidential and ai restricted because counterparty name, IBAN and remittance text are personal data.

Open questions for the data owner:

- Does the core ledger hold an explicit link from a reversal posting to the posting it reverses, or only the shared end-to-end reference?
- Are pending card authorisation holds to be surfaced here as PDNG entries, or only in DP531 Card Authorisation Event?

### DP553 Deposit Account Master

[Contract](bronze/dp553_deposit_account_master.fluid.yaml) - bronze - 0 columns before review, 14 after.

- Grain kept at one row per account and effective-from date; effective_to_date uses the 9999-12-31 sentinel and closure is a DELE version rather than a separate close-date column.
- Account holders and mandates are deliberately not on the master: the account-to-party link lives in DP511, so no customer_id column is carried and joint accounts are resolved there.
- Account type uses ISO 20022 ExternalCashAccountType1Code and status uses ISO 20022 AccountStatus3Code (acmt.007) instead of an invented lifecycle list.
- Payment Accounts Directive attributes (payment account, basic features, notice period, fees) are product terms and stay on DP066/DP067 via product_id; only account-specific maturity and rate are here.
- Overdraft limits (DP128) and dormancy (DP145) are owned elsewhere and left out; a deposit-level DGS eligibility flag is added because DP554 needs it and no product held it.
- Bronze master, so upstream is empty; product_id, legal_entity_id, branch_id and currency_code resolve to the bronze masters DP066, DP001, DP083 and DP021.
- IBAN is personal data, so class confidential and ai restricted; retention P10Y covers post-closure record-keeping and IReF/DGS audit.

Open questions for the data owner:

- Which system is master for business current accounts: does DP553 cover them with product_id resolving to DP067, or do they need a separate master?
- Is the notice period held only on the product (DP066) or can it be varied per account, which would require a column here?

### DP554 Depositor Single Customer View (DGS)

[Contract](gold/dp554_depositor_single_customer_view_dgs.fluid.yaml) - gold - 0 columns before review, 16 after.

- Grain is one row per depositor and reference date; depositor_id is minted per deposit-taking legal entity because each DGS member files its own SCV, so a group customer can appear once per entity.
- Amounts follow DGSD definitions: eligible deposits (Art. 2(1)(4)) with accrued interest (Art. 7(7)), covered deposits capped at coverage level (Art. 6(1)) plus temporary high balances (Art. 6(2)).
- Joint accounts are split equally between holders before aggregation (Art. 7(2)) using DP134; beneficiary and client-money accounts are looked through to the absolute beneficiary (Art. 7(3)).
- All amounts are declared non-additive over reference_date and reported in one currency_code converted at the reference-date rate, since DGS repayment is in the home Member State currency (Art. 6(4)).
- Excluded depositors (Art. 5) are out of scope by the binding grain; PRA-style account-level fields (account title, BRRD marker, TED flag) stay on DP553 and DP511 rather than being repeated here.
- Identity fields (name, date of birth, address) are carried on the record because the file must be producible within 24 hours without further joins; class restricted and ai restricted accordingly.
- customer_id resolves to the Customer Master DP512 and legal_entity_id to DP001; upstream lists DP084, DP134, DP553 and DP552 as the sources of identity, joint splits, eligibility and balances.

Open questions for the data owner:

- Does the DGS require an exclusions view of ineligible depositors alongside this eligible-depositor file, and if so is it a separate product?
- Is set-off of the depositor's liabilities to the bank applied before covered_deposit_amount under national DGS law (DGSD Art. 7(5))?

### DP555 Payment Initiation Service Request

[Contract](bronze/dp555_payment_initiation_service_request.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain set at one row per PIS payment order (consent plus initiation) keyed by payment_order_id, the key DP198 and DP202 already carry downstream.
- Order status uses the ISO 20022 ExternalPaymentTransactionStatus1Code members that NextGenPSD2 returns; SCA status uses the NextGenPSD2 scaStatus list.
- payment_service_code and payment_product_code take the NextGenPSD2 path values so single, bulk, periodic and cross-border PIS orders are all distinguishable.
- tpp_id is a plain attribute because DP104 TPP Directory Status is silver and a bronze product may not reference upward.
- Periodic-payment schedule fields and the per-status timeline were left out: DP076 and DP077 hold standing and scheduled orders, and status history belongs in a lifecycle log.
- instructed_amount and transaction_count are flow measures (sum) with a mandatory currency_code; there are no snapshot measures, so no nonadd entries.
- exemption_id links to DP111 PSD2 SCA Exemption Log so exempted orders reconcile to the RTS exemption applied; consent_id links to DP086 Consent Authorization Event.

Open questions for the data owner:

- DP104 TPP Directory Status is silver, so tpp_id stays an attribute: should a bronze register of PSD2 authorisation numbers be added to govern the join?
- Are UK OB v4 status codes mapped to ExternalPaymentTransactionStatus1Code at the API gateway, or must this product keep the mapping?

## 3. Payments, Clearing, and Cash Management

### DP146 pacs.008 (Customer Credit Transfer)

[Contract](bronze/dp146_pacs_008_customer_credit_transfer.fluid.yaml) - bronze - 15 columns before review, 16 after.

- Added tx_id (PmtId TxId), the interbank-unique transaction reference, because InstrId is only unique per sending agent.
- Dropped end_to_end_id to stay within 16 columns; the debtor reference is available from pain.001 (DP151) and DP188.
- Added settlement_method so cover payments (COVE) are separated from direct clearing (CLRG) during exception triage.
- Added scheme_code as a foreign key to the Payment Scheme Directory (DP207) so cleared value splits by clearing rail.
- Renamed interbank_settlement_currency to the canonical currency_code and kept the ISO 4217 pattern for joins to DP021.
- Made uetr a foreign key to the gpi tracker (DP200) and dropped charge_bearer, whose analysis also needs ChrgsInf held in DP206.
- Removed psd2 from regs because it governs PSP to customer conduct and TPP access, not FI to FI clearing message content.
- Added BIC and IBAN patterns, demoted both agent BICs to dimensions because the BIC master keys on bic itself, and added four KPI metrics.

Open questions for the data owner:

- Should EndToEndId and Purp Cd be carried here, or only obtained by joining pain.001 (DP151) and the purpose code directory (DP180)?
- Does ten year retention of payer and payee names and IBANs survive GDPR minimisation against the five year AML and FTR floor?

### DP147 pacs.009 (FI Credit Transfer)

[Contract](bronze/dp147_pacs_009_fi_credit_transfer.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Renamed sender_bic and receiver_bic to debtor_fi_bic and creditor_fi_bic because the pacs.009 debtor and creditor are financial institutions.
- Added tx_id and uetr, the interbank-unique and end-to-end references that CBPR+ and TARGET Services mandate, as volume measure and tracking key.
- Added message_variant (CORE, COV, ADV), settlement_method and underlying_uetr so cover legs are identified and tied to the pacs.008 they fund.
- Renamed settlement_amount, settlement_currency and settlement_date to canonical interbank_settlement_amount, currency_code and interbank_settlement_date.
- Fixed the priority enum because ISO 20022 Priority2Code is HIGH and NORM, not NORMAL, and renamed the column to instruction_priority.
- Replaced the ten value purpose enum with a foreign key to the Purpose Code Directory (DP180); it wrongly included INST, a service level code.
- Dropped charges_flag and interbank_charges, which are not pacs.009 elements, and replaced vague corridor_reference with scheme_code keyed to DP207.
- Removed sepa from regs since pacs.009 is not an EPC scheme message, and set ai to controlled because the product holds no personal data.

Open questions for the data owner:

- Does the payment hub populate Purp Cd on liquidity transfers, or must treasury intent be inferred from the debtor and creditor institution pair?
- Should pacs.009 ADV advices be stored here or split out, given that they move no funds and would distort the volume KPIs?

### DP148 pacs.002 (Payment Status Report)

[Contract](bronze/dp148_pacs_002_payment_status_report.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Added orig_msg_id because without the original MsgId a status row cannot be joined to the pacs.008 or pacs.009 it reports on.
- Renamed status_code to transaction_status and replaced its enum with real ExternalPaymentTransactionStatus codes; ACPT, CANP and ACDM do not exist.
- Replaced the twelve value rejection enum with a four character pattern because ExternalStatusReason1Code has hundreds of versioned members.
- Renamed rejection_reason to status_reason_code and narrative_reason to status_reason_narrative, marked pii since free text can carry personal data.
- Added currency_code, because a settlement amount without its currency cannot be summed, plus orig_tx_id and orig_uetr as the reliable original references.
- Dropped debtor_name and creditor_name because they duplicate personal data that the join to DP146 already provides.
- Declared original_settlement_amount non-additive over creation_dt_tm and added reject rate KPIs, so value is not summed across successive status reports.
- Renamed processing_timestamp to acceptance_dt_tm and settlement_date to interbank_settlement_date, and added scheme_code keyed to DP207.

Open questions for the data owner:

- Do all clearing systems echo OrgnlTxId and OrgnlUETR, or must some rails be matched on OrgnlInstrId and amount alone?
- Can one payment receive more than one final status row here, for example RJCT after ACSP when a recall is accepted?

### DP149 pacs.004 (Payment Return)

[Contract](bronze/dp149_pacs_004_payment_return.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed return_debit_amount to returned_settlement_amount (RtrdIntrBkSttlmAmt) and added original_settlement_amount so partial returns are measurable.
- Replaced the invented return reason codes ORZA, RTNR, CNCL, BE10 and BE11 with real ExternalReturnReason1Code members.
- Added uetr as a foreign key to the UETR master so each return joins to the original payment and its gpi trace.
- Added return_id (RtrId) as a unique key and original_end_to_end_id in place of the vague related_reference column.
- Added charge_bearer (ChargeBearerType1Code) and scheme_code so return charges and return rates can be explained by scheme.
- Dropped free-text originator_name, since the debtor is joinable from DP146 via uetr, and relaxed ai to controlled as no customer PII remains.
- Renamed return_currency to the canonical currency_code and pointed it at the ISO 4217 currency master.
- Cut retention to P7Y for payment records and removed cbpr-plus, which does not apply to a domestic EU return with xborder false.

Open questions for the data owner:

- Do our correspondents ever populate CompstnAmt for interest compensation, and should it be stored beside charge_amount?
- When a return arrives for both the scheme and the T2 leg, which leg is authoritative for the cash reconciliation entry?

### DP150 pacs.028 (Payment Status Request)

[Contract](bronze/dp150_pacs_028_payment_status_request.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Dropped the invented query_type codes ORDY, TRAD, CLDT and RECA: pacs.028 carries no query type element at all.
- Dropped the invented inquiry_scope enum and priority_flag, neither of which exists in FIToFIPaymentStatusRequest.
- Added the real OrgnlMsgNmId, OrgnlMsgId, OrgnlEndToEndId and AccptncDtTm elements so an inquiry can be matched and aged.
- Added uetr (OrgnlUETR) as a foreign key to the UETR master, the only reliable join to the payment being traced.
- Renamed original_amount and original_currency to original_settlement_amount and currency_code, the latter keyed to the currency master.
- Replaced the vague correlate_id with scheme_code so inquiry volumes and trace turnaround can be grouped by clearing system.
- Removed cbpr-plus from regs, which does not apply to a domestic EU inquiry carrying xborder false.
- Relaxed ai from restricted to controlled: the row holds interbank identifiers and amounts only, with no customer PII.

Open questions for the data owner:

- Is StsReqId unique across all requesting parties, or only within a single request message, as the current key assumes?
- Do we also capture the paired pacs.002 response so inquiry turnaround can be measured end to end?

### DP151 pain.001 (Customer Payment Init)

[Contract](bronze/dp151_pain_001_customer_payment_init.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Defined pmt_id as the transaction-level PmtId InstrId and added payment_info_id (PmtInfId) so transactions roll up to their debit block.
- Added end_to_end_id, the reference that travels to the beneficiary and that the corporate reconciles against.
- Added payment_method (PaymentMethod3Code TRF, TRA, CHK), which determines whether a creditor account is required at all.
- Corrected the priority enum from HIGH|NORMAL to the ISO 20022 Priority2Code values HIGH and NORM.
- Made purpose_code a foreign key to the purpose code directory: ExternalPurpose1Code is far larger than the ten values listed, some invented.
- Dropped debtor_name, which duplicates PII resolvable from the debtor account master, and made the mandatory DbtrAcct IBAN required.
- Renamed amount_currency to the canonical currency_code and keyed it to the ISO 4217 currency master.
- Cut retention from P10Y to P7Y: customer payment instructions are business records, not regulatory capital data.

Open questions for the data owner:

- Is ChrgBr captured at payment information or transaction level, and which level drives corporate fee attribution?
- Is EndToEndId guaranteed unique within a message so it can serve as the corporate reconciliation key?

### DP152 pain.002 (Init Status Report)

[Contract](bronze/dp152_pain_002_init_status_report.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added orig_end_to_end_id to the primary key: a pain.002 carries one status per original transaction, so msg_id plus orig_msg_id was not unique.
- Replaced the invented status value ACPT with real ExternalPaymentTransactionStatus codes (RCVD, ACTC, ACCP, ACSP, ACSC, ACCC, ACWC, ACWP, PDNG, RJCT, PART, CANC).
- Renamed rejection_reason to status_reason_code, limited it to real ExternalStatusReason codes, and added status_reason_info for the AddtlInf narrative.
- Added group_status_code (GrpSts) so a whole-file rejection is distinguishable from the rejection of a single transaction.
- Added orig_msg_name_id, orig_pmt_info_id and uetr so each status ties back to the right message version, payment-information batch and payment track.
- Dropped free-text customer_reference in favour of the ISO end-to-end reference and renamed amount_currency to the canonical currency_code.
- Dropped processing_timestamp as a near-duplicate of CreDtTm and renamed expected_settlement_date to requested_execution_date to match ReqdExctnDt.
- Cut retention from P10Y to P7Y because this is an operational payment record, not capital or supervisory reporting data.

Open questions for the data owner:

- Does the hub publish every intermediate status, or only the latest status per end-to-end reference?
- Is OrgnlUETR populated on corporate pain.002 traffic, or only on the FI-to-FI legs?

### DP153 pain.008 (Customer Direct Debit)

[Contract](bronze/dp153_pain_008_customer_direct_debit.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Replaced the invented mandate_type values with the real ISO SeqTp sequence types FRST, RCUR, FNAL and OOFF and renamed the column sequence_type.
- Added local_instrument_code (CORE or B2B) because the two SEPA direct debit rulebooks differ in refund rights and presentation timelines.
- Added mandate_signature_date (DtOfSgntr), which SEPA makes mandatory and which is the evidence that the collection is authorised.
- Added end_to_end_id and redefined pmt_id as the creditor InstrId, because the draft conflated the two PmtId elements into one column.
- Made mandate_id a foreign key to the SEPA Mandate Registry and constrained creditor_id to the SEPA Creditor Identifier pattern.
- Renamed creditor_bic to the canonical bic so it keys the BIC master, and dropped debtor_bank_bic as derivable from debtor_account_iban under IBAN-only rules.
- Added an IBAN pattern to debtor_account_iban and renamed amount_currency to the canonical currency_code.
- Cut retention from P10Y to P7Y because this is an operational collection record, not capital or supervisory reporting data.

Open questions for the data owner:

- Is the mandate registry or the creditor ERP the golden source when AmdmntInfDtls signals a mandate amendment?
- Are returns, refunds and reversals linked back to end_to_end_id here, or only in the return message product?

### DP154 pain.013 (Request for Payment)

[Contract](bronze/dp154_pain_013_request_for_payment.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Removed cbpr-plus, which governs FI-to-FI cross-border MX traffic rather than a customer request, and tagged sepa for the transfer it activates.
- Corrected the priority code list to the real InstructionPriority values HIGH and NORM and renamed the column instruction_priority.
- Renamed the payee and payer columns to the canonical creditor and debtor names used by the ISO elements and the rest of the payments domain.
- Split the conflated request_purpose into purpose_code, a foreign key to the purpose code directory, keeping remittance_reference for the invoice number.
- Added end_to_end_id so a request can be matched to its pain.014 response and to the credit transfer that settles it.
- Added requested_execution_date (ReqdExctnDt), the date the payer is asked to pay, which the draft omitted while keeping only the expiry date.
- Renamed payee_bank_bic to the canonical bic keying the BIC master and kept the payer agent as a plain attribute with a BICFI pattern.
- Added IBAN and ISO 4217 patterns and renamed amount_currency to the canonical currency_code.

Open questions for the data owner:

- Does the channel guarantee a pain.014 response for every request, or are lapsed requests closed silently?
- Is the payer addressed by IBAN, proxy or alias, and does the scheme require DbtrAcct to be populated?

### DP155 pain.014 (RFP Response)

[Contract](bronze/dp155_pain_014_rfp_response.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Replaced the invented status enum ACPT|RJCT with real ISO 20022 ExternalPaymentTransactionStatus members so accept, pending and reject analysis is valid.
- Renamed settlement_amount to instructed_amount and repointed it at OrgnlTxRef Amt InstdAmt, because IntrBkSttlmAmt is a pacs element that pain.014 does not carry.
- Renamed settlement_currency to the canonical currency_code and made it an fk to the ISO 4217 currency master.
- Made original_msg_id a plain attribute and added the owned key pmt_id (OrgnlPmtInfId) as the fk back to the originating pain.013 request.
- Demoted debtor_agent_bic and creditor_agent_bic from fk to attr with a BIC regex, because no product owns a two-BIC role key.
- Renamed status_reason to status_reason_code and typed it against the ISO 20022 ExternalStatusReason code list.
- Added purpose_code and requested_execution_date from OrgnlTxRef so operations can segment requests and age the ones still undecided.
- Dropped cbpr-plus from regs and cut retention to P7Y, since CBPR+ usage guidelines cover FI-to-FI pacs and camt, not pain messages.

Open questions for the data owner:

- Are pain.014 responses stored for requests the bank rejected at validation, or only for those that reached the payer for a decision?
- Can a payer return a partial acceptance, and if so which element carries the reduced amount?

### DP156 camt.052 (Intraday Account Report)

[Contract](silver/dp156_camt_052_intraday_account_report.fluid.yaml) - silver - 12 columns before review, 16 after.

- Opening and interim balances were measure:avg; they are point-in-time stocks, so they are now measure:sum declared non-additive over statement_to_dt_tm.
- Renamed closing_balance to interim_booked_balance because camt.052 is an intraday report carrying Bal ITBD, not a closing booked balance.
- Added interim_available_balance from Bal ITAV, the figure treasury actually funds same-day payments from.
- Moved the time column to statement_to_dt_tm, since the interim balances are as of the end of the reporting window, not its start.
- Added business_date to pk because the electronic sequence number restarts each business day and is not unique on its own.
- transaction_count was count_distinct on a count column; renamed to entry_count from TtlNtries NbOfNtries and made it additive.
- Dropped the vague account_status and added account_servicer_bic, iban and is_duplicate_report so balances can be grouped by bank and duplicates excluded.
- Set all amounts to DECIMAL(24,2) as statement amounts and dropped cbpr-plus, whose guidelines cover FI-to-FI reporting rather than bank-to-corporate.

Open questions for the data owner:

- Does each camt.052 cover only entries since the previous report, or is TxsSummry cumulative from the day open?
- Which balance code does each servicing bank populate for intraday availability, ITAV or CLAV, and does it net unsettled items?

### DP157 camt.053 (End of Day Statement)

[Contract](silver/dp157_camt_053_end_of_day_statement.fluid.yaml) - silver - 12 columns before review, 16 after.

- Opening and closing balances were measure:avg; they are end-of-day stocks, so they are now measure:sum and declared non-additive over statement_date.
- Redefined statement_date as the business day the statement covers rather than the generation date, so it joins to other business-date products.
- Renamed the balances to opening_booked_balance and closing_booked_balance and added Bal CLAV and Bal PRCD, the availability and chain-continuity anchors.
- Dropped statement_status because PRELIMINARY and FINAL are not ISO 20022 values and a camt.053 statement is definitive by definition.
- Added is_duplicate_statement from Stmt CpyDplctInd so re-issued statements are excluded from aggregation instead of double counted.
- posting_count was count_distinct on a count column; renamed to entry_count from TtlNtries NbOfNtries and made it additive.
- Dropped the derived last_posting_ts and added statement_id, iban and account_servicer_bic so ERP can cite the bank reference and group by bank.
- Set all amounts to DECIMAL(24,2) as statement amounts and dropped cbpr-plus, which governs FI-to-FI nostro reporting, not bank-to-corporate statements.

Open questions for the data owner:

- When a bank splits one day into several camt.053 messages, are the pages consolidated into one row or do account_id and statement_date collide?
- For accounts with no postings, does the bank still send a camt.053 so the statement chain stays complete?

### DP158 camt.054 (Debit/Credit Notification)

[Contract](bronze/dp158_camt_054_debit_credit_notification.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed debit_credit_indicator to credit_debit_indicator and replaced DEBIT|CREDIT with the real ISO 20022 CdtDbtInd codes DBIT and CRDT.
- Replaced booking_status with entry_status carrying the ISO 20022 entry status codes BOOK, PDNG, INFO and FUTR, since REVERSED is not a status.
- Added reversal_indicator because camt.054 signals a reversing entry through RvslInd rather than through the status code.
- Replaced the free-text entry_type with bank_transaction_domain_code limited to real ISO 20022 BkTxCd domain codes.
- Added end_to_end_id, creditor_reference and uetr so a posting can be tied back to the payment that caused it.
- Renamed reference_number to account_servicer_reference and posting_dt_tm to booking_ts to match the ISO elements AcctSvcrRef and BookgDt.
- Dropped cbpr-plus from regs because this is a bank-to-corporate notification on a domestic account, not cross-border FI reporting.
- Cut retention to P7Y, the payment-record period, as the authoritative ledger and the camt.053 statement hold the long-lived copy.

Open questions for the data owner:

- Should debtor and creditor names from TxDtls RltdPties be carried here, or resolved from the pacs message? Carrying them forces ai restricted.
- Is notification_id unique per entry in every source ledger, or can one notification cover several entries on the same account and date?

### DP159 camt.055 (RFP Cancellation)

[Contract](bronze/dp159_camt_055_rfp_cancellation.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Corrected the msg_id and creation_dt_tm definitions because camt.055 has no GrpHdr: the identifiers come from Assgnmt Id and Assgnmt CreDtTm.
- Demoted original_msg_id and original_instruction_id from fk to attr because no product owns those column names; they reference DP154 by value only.
- Renamed cancellation_amount to original_instructed_amount to match OrgnlInstdAmt, since it is the amount of the request being cancelled, not a new amount.
- Replaced the free-text cancellation_reason with cancellation_reason_code carrying real ISO 20022 external cancellation reason codes.
- Demoted both agent BIC columns to attributes with the ISO 20022 BICFI pattern and renamed them to the camt.055 assigner and assignee roles.
- Added original_message_name_id, original_end_to_end_id, original_requested_execution_date and group_cancellation_indicator so a cancellation can be matched and aged.
- Added legal_entity_id so cancellation volumes can be attributed to the bank entity that processes them.
- Dropped cbpr-plus (xborder is false) and psd2 (no payment order exists to revoke) from regs and cut retention to the P7Y payment-record period.

Open questions for the data owner:

- Can a transaction-level cancellation arrive with neither original_instruction_id nor original_end_to_end_id, and if so how should it be matched?
- Is cancellation_status updated in place from the camt.029 resolution, or should each resolution be kept as a separate event row?

### DP160 camt.056 (Return Request)

[Contract](bronze/dp160_camt_056_return_request.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Corrected the msg_id and creation_dt_tm definitions because camt.056 has no GrpHdr: both identifiers come from the Assgnmt block.
- Added uetr as an fk to the UETR tracker, since camt.056 carries OrgnlUETR and it is the only reference that ties a recall to the payment end to end.
- Demoted original_msg_id from fk to attr because no product owns that column name; it matches the pacs.008 feed by value only.
- Renamed return_amount to original_settlement_amount to match OrgnlIntrBkSttlmAmt, the interbank amount of the payment being recalled.
- Replaced the free-text return_reason_code with cancellation_reason_code carrying real ISO 20022 external cancellation reason codes, as camt.056 uses CxlRsnInf.
- Demoted both agent BIC columns to attributes with the ISO 20022 BICFI pattern and renamed them to the camt.056 assigner and assignee roles.
- Added case_id so a recall can be joined to its camt.026 and camt.029 investigation thread, and legal_entity_id so recalls can be attributed to an entity.
- Dropped cbpr-plus from regs because xborder is false, and cut retention to P7Y, the payment-record period.

Open questions for the data owner:

- How are partial returns evidenced, given camt.056 cancels a whole transaction while the pacs.004 return can be for less than the original amount?
- Is return_status set from the camt.029 resolution, the matching pacs.004, or both, and which source wins when they disagree?

### DP161 camt.026 (Information Request)

[Contract](bronze/dp161_camt_026_information_request.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Corrected the element mapping: msg_id and creation_dt_tm are camt.026 Assgnmt/Id and Assgnmt/CreDtTm, because camt.026 has no GrpHdr.
- Mapped request_id to Case/Id, the identifier a camt.029 resolution quotes back, so a request can be matched to its outcome.
- Dropped settlement_date_from and settlement_date_to: camt.026 carries a single OrgnlIntrBkSttlmDt, not a date range.
- Replaced the vague missing_information_indicator with justification_type and a missing- or incorrect-information code, mirroring the Justfn choice.
- Added uetr as the fk to the gpi tracker so an investigation joins to its payment; original_msg_id is now a plain attr as no product owns it.
- Renamed the participant BICs to assigner_bic and assignee_bic after the ISO 20022 Assgnr and Assgne roles, and made them dims since the BIC master keys on bic alone.
- Added the original settlement amount, value date and AML request indicator, and raised class to restricted because AML-driven cases are tipping-off sensitive.
- Removed sepa from regs: camt.026 is not a SEPA scheme message, the rulebooks use camt.056 and camt.029 for r-transactions.

Open questions for the data owner:

- Should investigation_status stay on the message record, or move to a case-state product that keeps full status history?
- When Assgnr differs from Case/Cretr on inbound camt.026, which BIC do we treat as the requesting party?

### DP162 camt.029 (Resolution of Invest.)

[Contract](bronze/dp162_camt_029_resolution_of_invest.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Corrected the element mapping: msg_id and creation_dt_tm are camt.029 Assgnmt/Id and Assgnmt/CreDtTm, because camt.029 has no GrpHdr.
- Mapped resolution_id to RslvdCase/Id, the case identifier the requester assigned, so a resolution joins to the case it closes.
- Replaced the unowned investigation_request_msg_id and return_request_msg_id with request_id and return_request_id, the keys DP161 and DP160 own.
- Added uetr as the fk to the gpi tracker so a resolution can be tied to the payment it corrects.
- Replaced amount_accepted and amount_rejected with the original and resolved interbank settlement amounts, which is what camt.029 carries and what recovery rate needs.
- Added resolved_request_type and an ISO reason code, and renamed responding_participant_bic to assigner_bic with the original requester as assignee_bic.
- Extended resolution_status with PENDING, because a correspondent answering that the case is still open is a real camt.029 outcome.
- Declared msg_id unique and flagged bulk resolutions, since a camt.029 carrying several transaction statuses would break the stated grain.

Open questions for the data owner:

- Do inbound camt.029 ever report several transactions in one message? That would need a transaction-level key beyond msg_id and resolution_id.
- Can resolution_reason free text carry debtor or creditor names, which would make the column pii and require masking before sharing?

### DP163 acmt.001 (Account Opening)

[Contract](bronze/dp163_acmt_001_account_opening.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Mapped the columns to ISO 20022 AccountOpeningRequest elements (Refs/MsgId, Acct, Org, Mndt), the corporate-to-bank opening message the lineage describes.
- Replaced the invented opening_balance_amount with the expected average balance (Acct/AvrgBal), which is what an opening instruction actually carries.
- Replaced the invented daily_transaction_limit_amount with the expected monthly payment value (Acct/MnthlyPmtVal), the real CDD and liquidity input.
- Renamed organization_id to legal_entity_id so the fk resolves to the legal entity master, and added lei for regulatory and AnaCredit joins.
- account_type_code now carries the ISO 20022 external cash account type code; the old enum listed ownership types, not account types.
- Added account_id as the fk to the internal account master, so an instruction can be reconciled to the account it actually opened.
- Dropped the free-text holder address and added country_code as an fk, keeping the onboarding risk signal without a second copy of the address.
- Removed sepa from regs as account opening is not a scheme message, added gdpr, and declared the expected balance non-additive across time.

Open questions for the data owner:

- Is this feed the corporate AccountOpeningRequest (acmt.007) rather than acmt.001, which is the investment funds account opening instruction?
- Do sole trader and partnership openings arrive here? Their holder name is personal data, which is why the column is tagged pii.

### DP164 acmt.007 (Account Amendment)

[Contract](bronze/dp164_acmt_007_account_amendment.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Added currency_code because the old and new limit amounts were stated without a currency and so could not be compared or aggregated.
- Replaced measure:max on old_limit_amount and new_limit_amount with measure:sum plus nonadd over creation_dt_tm, since a limit is a point-in-time level.
- Demoted requested_by_officer_id from fk to attr because no product in the index owns an officer or employee key.
- Added org_unit_id as an fk to the Organization Direction Master so amendment volume and value can be attributed to a business unit.
- Added customer_id as an fk to Customer Demographics so amendments can be grouped and explained by account owner.
- Removed sepa and psd2 from regs and added gdpr: account maintenance is not scheme or payment-services data but does carry signatory personal data.
- Cut retention from P10Y to P7Y, the contractual record period for mandate and limit changes rather than the capital-reporting period.
- Added four KPI metrics so limits before and after, net change and uplift ratio are derivable without hand-written SQL.

Open questions for the data owner:

- Name cites acmt.007 (AccountOpeningRequest) but the content is amendment data mapping to acmt.003 - which message does the feed carry?
- Are limit amendments ever expressed as a percentage uplift rather than an absolute new limit, and if so which field carries it?

### DP165 acmt.019 (Account Closing)

[Contract](bronze/dp165_acmt_019_account_closing.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Declared final_balance_amount non-additive over creation_dt_tm, because a closing balance is a snapshot level and must never be summed across dates.
- Renamed final_balance_currency to currency_code, the canonical currency key used across the estate.
- Raised closure_reason_code sensitivity to confidential because FRAUD_DETECTED and REGULATORY_ACTION reveal suspicion and carry tipping-off risk.
- Demoted authorized_by_officer_id and settlement_account_id from fk to attr since no product owns an officer key or a generic settlement account key.
- Added customer_id and legal_entity_id as fks so deposit outflow at closure can be grouped by relationship and by booking entity.
- Added bic as an fk to the BIC master and settled_ts, so the receiving institution and the actual settlement time of the payout are auditable.
- Added closure_fee_amount as an additive flow measure, the only revenue line the closure event produces.
- Removed sepa and psd2 from regs: no SEPA rulebook or PSD2 article governs the closure of a corporate account.

Open questions for the data owner:

- Can one closing instruction cover several accounts under a single msg_id, or is msg_id unique per account in practice?
- Where are unclaimed residual balances booked when the customer cannot be reached, and does this feed record that outcome?

### DP166 acmt.027 (Account Switch)

[Contract](bronze/dp166_acmt_027_account_switch.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Added switch_direction because inbound and outbound switches move balances in opposite directions and the draft could not tell them apart.
- Renamed source_account_id to account_id and destination_bank_bic to bic, so both fks resolve to the masters that actually own those keys.
- Renamed destination_account_number to counterparty_iban, typed it with an IBAN regex and marked it pii, since it identifies a person's account.
- Renamed transfer_currency to currency_code and demoted coordinating_officer_id to attr, since no product in the index owns an officer key.
- Added switch_completion_days and redirected_mandate_count so switch duration against the deadline and mandate migration effort are measurable.
- Added TERMINATED to switch_status to cover switches cancelled mid-choreography, which the draft enum could not represent.
- Removed sepa and psd2 from regs, added gdpr for the counterparty IBAN, and cut retention to P7Y, the contractual record period for switching.
- Declared transfer_balance_amount semi-additive over creation_dt_tm because several messages restate one switch case, and added four KPI metrics.

Open questions for the data owner:

- Does this feed carry only acmt.027 information requests, or the whole choreography including the acmt.031 balance transfer request?
- Are partial balance transfers possible, or is the full ledger balance always moved on the switch date?

### DP167 auth.001 (Info Request Opening)

[Contract](bronze/dp167_auth_001_info_request_opening.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed subject_account_id to account_id so the foreign key resolves to Internal Account Master (DP035), the product that owns that key.
- Added customer_id for the investigation subject, because most authority requests name a party rather than a single account.
- Renamed creation_dt_tm to event_ts and redefined it as the receipt time that starts the statutory response clock.
- Replaced the receipt_acknowledged flag with a request_status lifecycle enum so open, overdue and closed requests are distinguishable.
- Rebuilt request_type_code to describe the information demanded instead of the investigation reason such as FRAUD_INVESTIGATION.
- Replaced the mixed UK, EU and global authority list with an authority-type enum, avoiding invented codes in an EU-jurisdiction product.
- Removed psd2 from regs, which does not govern authority investigations, and added iso-20022 as the governing message standard.
- Added legal_mandate_basis, response_turnaround_hours and records_disclosed_count to evidence lawful basis and measure deadline compliance.

Open questions for the data owner:

- Which requests fall under the tipping-off prohibition, and who authorises any internal notification beyond compliance?
- Is the response deadline counted in calendar or business days under each Member State implementing law?

### DP168 camt.113 (Cash Deposit)

[Contract](bronze/dp168_camt_113_cash_deposit.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Split the single deposit_amount into deposit_amount (declared) and verified_amount (counted and credited) so counting differences are visible.
- Removed bsa from regs, which is US law and cannot apply to an EU-jurisdiction product, and added gdpr because depositor_name is personal data.
- Replaced the redundant deposit_date with value_date, the ledger date on which the credit takes effect, which event_ts does not give.
- Added channel_code, since deposit_location_code alone cannot distinguish a counter deposit from an ATM, recycler or night-safe deposit.
- Added legal_entity_id so cash-in volumes can be reported by booking entity for liquidity and control purposes.
- Made currency_code a foreign key to Currency Master (DP021) and kept the ISO 4217 pattern check.
- Added aml_review_required so cash-threshold routing is recorded on the deposit rather than inferred later from the amount.
- Added four KPI metrics, including the declared-versus-verified difference and its rate, which the draft had no measures to support.

Open questions for the data owner:

- Are ATM and recycler deposits sourced from the card-acceptor flow rather than camt.113, and are both loaded into this product?
- Is depositor_name captured for every third-party cash deposit, or only above the cash identification threshold?

### DP169 camt.114 (Cash Withdrawal)

[Contract](bronze/dp169_camt_114_cash_withdrawal.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed approved_by_officer_id to employee_id so the foreign key resolves to the employee register (DP051) instead of a key no product owns.
- Marked the authorising employee as pii and moved ai from controlled to restricted, since the draft carried staff and customer data at controlled.
- Split the conflated withdrawal_reason_code into channel_code, which holds ATM and counter, keeping reasons out of the channel dimension.
- Added decline_reason_code so failed and partly dispensed withdrawals can be explained rather than inferred from the amount gap.
- Replaced the redundant withdrawal_date with value_date, the ledger date of the debit, which event_ts does not provide.
- Added card_id as a tokenised foreign key so ATM and counter cash-out links to card disputes and fraud investigation.
- Added legal_entity_id and notes_count for entity cash reporting and ATM replenishment planning, and removed bsa from regs as US law.
- Added four KPI metrics covering dispensed value, fulfilment rate and undispensed cash, which the draft left undefined.

Open questions for the data owner:

- Which key identifies the authorising teller in the branch system, and is it the same employee_id used by the HR register?
- Are offline or stand-in ATM dispenses notified here, and with which value date once the device reconnects?

### DP170 camt.050 (Liquidity Credit Transfer)

[Contract](bronze/dp170_camt_050_liquidity_credit_transfer.fluid.yaml) - bronze - 13 columns before review, 15 after.

- Removed sepa from regs because the SEPA rulebooks do not govern central bank liquidity transfers inside TARGET Services.
- Dropped instructed_by_officer_id: no product owns an officer key and operator identity belongs in the access audit trail, not the message store.
- Renamed counterparty_account_id to creditor_account_id and made it a dimension, since no product owns that key and camt.050 identifies a credited account.
- Added legal_entity_id and transfer_type_code so flows can be netted per reporting entity and split into intra-service and inter-service transfers.
- Added settlement_ts so instruction time is separated from actual booking time, which intraday liquidity analysis needs.
- Renamed settlement_currency to currency_code and creation_dt_tm to creation_ts to match canonical key naming.
- Fixed clearing_system_code to the EU TARGET Services components and renamed the FAILED status to REJECTED, the term T2 uses.
- Added four KPI metrics covering settled inflow, settled outflow, net intraday flow and rejected transfer value.

Open questions for the data owner:

- Are standing-order liquidity transfers in CLM captured here, or only event-driven camt.050 instructions?
- Does settlement_ts come from the camt.025 receipt or from the RTGS booking feed?

### DP171 camt.009 (Get Limit)

[Contract](bronze/dp171_camt_009_get_limit.fluid.yaml) - bronze - 12 columns before review, 13 after.

- Removed sepa from regs and added t2-specifications, since TARGET Services rules and not the SEPA rulebooks govern camt.009 limit queries.
- Dropped the invented settlement_method and replaced it with limit_type_code for bilateral, multilateral and net debit cap limits.
- Dropped priority_indicator and response_deadline_ts as filler, because a limit query carries no payment priority or response deadline.
- Renamed requester_legal_entity_id to legal_entity_id so the foreign key matches the legal entity master that owns that key.
- Added account_id and counterparty_id, without which a queried limit cannot be attributed to an account or a bilateral relationship.
- Made requested_limit_amount an attribute: it is a search criterion, so a max over queries is meaningless and the product declares no KPI metrics.
- Replaced the invented request_type values with query_scope_code covering all limits, changed limits and a single limit.
- Added business_date and cut retention to P13M, because a read-only enquiry log carries no accounting or settlement record.

Open questions for the data owner:

- Are stored queries re-run automatically, and should each execution be logged as a new msg_id row?
- Is business_date taken from the TARGET Services calendar or derived from creation_ts in local time?

### DP172 camt.010 (Return Limit)

[Contract](gold/dp172_camt_010_return_limit.fluid.yaml) - gold - 12 columns before review, 15 after.

- Replaced available_limit and outstanding_commitments with limit_amount and used_limit_amount, the two quantities a camt.010 limit report actually returns.
- Declared both amounts non-additive over response_ts, because a limit is a snapshot that must never be summed across successive queries.
- Added account_id and limit_type_code, without which a limit amount cannot be attributed or read as bilateral, multilateral or a net debit cap.
- Replaced responder_legal_entity_id with legal_entity_id, the key the legal entity master owns; clearing_system_code already names the operator.
- Made related_request_msg_id a plain attribute because no product owns that key, and added counterparty_id and business_date as grouping keys.
- Dropped the invented settlement_method and swapped REDUCED for NOT_DEFINED in limit_status, which is a state rather than a change event.
- Removed sepa from regs and added t2-specifications, since TARGET Services rules and not the SEPA rulebooks govern camt.010.
- Added four KPI metrics covering granted limit, utilised limit, remaining headroom and limit utilisation.

Open questions for the data owner:

- Can one camt.010 report several limits, in which case account_id and limit_type_code must join msg_id in the key?
- Does used_limit_amount include queued payments, or only payments already settled?

### DP173 SWIFT MT103 (Legacy Cross-Border)

[Contract](bronze/dp173_swift_mt103_legacy_cross_border.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the ISO 20022 charge bearer enum DEBT|CRED|SHAR|SLEV with the MT103 field 71A code list BEN|OUR|SHA that the message actually carries.
- Dropped end_to_end_id, for which MT103 has no field, and replaced it with the block-3 field 121 UETR as an fk to DP200.
- Renamed the debtor and creditor columns to ordering and beneficiary customer to match MT103 fields 50a and 59a.
- Added value_date, instructed_amount, instructed_currency_code and exchange_rate so fields 32A, 33B and 36 are complete.
- Added sending_institution_bic and account_with_institution_bic as dims so flows can be routed and netted by institution.
- Dropped message_priority, whose NORMAL|HIGH enum is not a SWIFT priority code, and intermediary_bank_bic to stay within 16 columns.
- Removed sepa from regs because cross-border MT103 traffic is outside SEPA scope, and added aml and gdpr for the customer PII held.

Open questions for the data owner:

- Does this product hold both inbound and outbound MT103 legs, or only messages this entity sends?
- Which cut-off date ends MT103 capture under the CBPR+ coexistence end-state?

### DP174 SWIFT MT202 (Legacy FI Transfer)

[Contract](bronze/dp174_swift_mt202_legacy_fi_transfer.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed charge_bearer because MT202 has no field 71A, so the DEBT|CRED|SHAR|SLEV enum could never be populated.
- Removed exchange_rate, which MT202 does not carry and which was also wrongly declared an averageable measure.
- Replaced end_to_end_id with related_reference from field 21 and added the block-3 field 121 UETR as an fk to DP200.
- Added beneficiary_institution_bic for field 58a, which is mandatory on MT202 and was missing entirely.
- Relabelled the BIC columns to their real MT202 fields, ordering institution 52a and account with institution 57a, not field 50.
- Added message_variant to separate MT202 from MT202 COV, plus the COV sequence B underlying customer name and instructed amount fields.
- Raised ai from controlled to restricted because COV sequence B carries underlying customer names, which are PII.
- Dropped sepa from regs as correspondent cover payments sit outside SEPA, and renamed settlement_date to value_date per field 32A.

Open questions for the data owner:

- Is field 21 reliably populated with the underlying MT103 sender reference, or with a local nostro reference?
- Should plain MT202 be rejected when the funds relate to an underlying customer cross-border payment?

### DP175 MT to MX Translation Log

[Contract](silver/dp175_mt_to_mx_translation_log.fluid.yaml) - silver - 12 columns before review, 16 after.

- Changed validation_error_count from measure:count_distinct to measure:sum, because a stored error count is additive across translation attempts.
- Added truncated_element_count, the material risk in MT to MX conversion, so silent loss of payment data can be measured.
- Dropped the fk role on source_msg_id because no product owns that key, and made it a count_distinct measure to give volume a denominator.
- Added uetr as an fk to DP200 and target_msg_id, so the trail records both sides of the translation and the key that joins them.
- Corrected target_format by removing camt.009 and camt.010, which are limit queries rather than translation targets, and adding pain.001, camt.053 and camt.054.
- Renamed translated_by_process to translator_version, made mapping_version a dim so failures group by version, and added FAIL_MAPPING to translation_status.
- Added sending_institution_bic and MT202COV to source_format so failures can be attributed to the correspondent and variant that caused them.
- Raised retention from P1Y to P7Y so the audit trail lives as long as the payment messages whose data loss it evidences.

Open questions for the data owner:

- Are retries logged as new translation_id rows, or is the original attempt row overwritten in place?
- Who signs off when a mapping version begins truncating remittance information rather than failing the message?

### DP176 CBPR+ Compliance Validation

[Contract](silver/dp176_cbpr_compliance_validation.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed source_msg_id to uetr, the reference CBPR+ mandates end to end, so the fk points at DP200 which owns that key.
- Added msg_id as a plain attribute because no product in the index owns a bare cross-border business message identifier.
- Added message_type so breaches can be grouped by the ISO 20022 message actually validated instead of being lumped together.
- Replaced compliance_framework, which mixed SEPA into a cross-border product, with the instructing agent BIC, keyed to the BIC directory, for correspondent-level analysis.
- Added structured_address_compliant, the CBPR+ requirement that drives most current repair work on cross-border payments.
- Added failing_rule_count as an additive measure because an ARRAY column cannot be aggregated into breach volumes.
- Set latency to realtime: the engine gates routing and its own execution time is measured in milliseconds.
- Cut retention to P7Y as this is an operational payment control record, not capital or supervisory reporting data.

Open questions for the data owner:

- Is a repaired message re-validated under a new validation_id, or is the original row overwritten in place?
- Who owns the CBPR+ rule pack release calendar, and how are rule-version changes notified to consumers?

### DP177 FedNow pacs.008 Profile

[Contract](bronze/dp177_fednow_pacs_008_profile.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Demoted both routing numbers from fk to dim and added a nine-digit regex: no product in the index owns ABA routing numbers.
- Renamed them debtor_agent_routing_number and creditor_agent_routing_number to match the ISO DbtrAgt and CdtrAgt agents.
- Replaced the clear account numbers with vault tokens, since profile validation never needs the clear account value.
- Relaxed ai from restricted to controlled once the clear account numbers were removed from the product.
- Dropped profile_conformance_level: its MINIMAL level is not a FedNow concept and it duplicated validation_status.
- Added primary_error_code from the ISO 20022 external status reason code list so rejects group by a real cause.
- Added end_to_end_id and msg_creation_ts so a verdict ties back to the instruction and to message creation time.
- Bounded the open-ended range:0.. rule on validation_error_count, which is not a valid two-sided range.

Open questions for the data owner:

- Which service tokenises the account numbers, and what is the approved re-identification path for investigations?
- Is a corrected message validated under a new msg_id, or is this row overwritten in place after repair?

### DP178 SEPA Inst pacs.008 Profile

[Contract](bronze/dp178_sepa_inst_pacs_008_profile.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added an IBAN regex to debtor_iban and creditor_iban, since structure and check-digit validation is the point of this product.
- Renamed debtor_bic and creditor_bic to debtor_agent_bic and creditor_agent_bic to match the ISO DbtrAgt and CdtrAgt agents.
- Demoted both agent BICs from fk to dim: no product owns a role-qualified BIC, DP024 remains the conformed BIC directory.
- Dropped profile_conformance_level: its MINIMAL level is not an EPC scheme concept and it duplicated validation_status.
- Added primary_error_code from the ISO 20022 external status reason code list so rejects group by a real cause.
- Added payee_verification_result for the Verification of Payee outcome required by Regulation (EU) 2024/886.
- Added clearing_mechanism_code so TIPS and RT1 traffic can be reported separately, as the stated lineage requires.
- Bounded the open-ended range:0.. rule and added msg_creation_ts for creation-to-validation timing.

Open questions for the data owner:

- Are IBANs held in clear for the full seven years, or masked once the scheme dispute window closes?
- Which system is the authoritative source of the Verification of Payee outcome for payments initiated off-channel?

### DP179 CHAPS pacs.008 Profile

[Contract](bronze/dp179_chaps_pacs_008_profile.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Added currency_code because settlement_amount was uninterpretable without it, even though CHAPS settles only in GBP.
- Added purpose_code as a foreign key to the Purpose Code Directory, since the Bank of England mandates purpose codes on in-scope CHAPS payments.
- Renamed debtor_account_iban and creditor_account_iban to account_id columns: CHAPS is a UK domestic scheme carrying sort code and account number.
- Made uetr mandatory and a foreign key to the UETR master, as CHAPS requires a UETR on every pacs.008 it carries.
- Corrected the msg_id definition: a CHAPS pacs.008 carries one credit transfer per message, not a batch.
- Removed cbpr-plus and fca-handbook from regs; CBPR+ governs cross-border SWIFT traffic and CHAPS follows HVPS+ market practice.
- Shortened retention from P10Y to P7Y, the records retention for payment business records rather than a capital obligation.
- Set settlement_date as a dimension, demoted the agent BIC columns to dimensions because no product owns those names, and added three KPI metrics.

Open questions for the data owner:

- Are re-transmitted or duplicated CHAPS messages stored as new rows, which would break uniqueness of uetr?
- Which party identification does the bank treat as authoritative when the debtor LEI in the message disagrees with the customer master?

### DP180 Purpose Code Directory

[Contract](bronze/dp180_purpose_code_directory.fluid.yaml) - bronze - 10 columns before review, 11 after.

- Renamed parent_category to category_purpose_code and replaced its enum, which repeated TRAD three times and used DIVD and NEXP, with real ExternalCategoryPurposeCode values.
- Removed icetr_code: no ICETR taxonomy exists in ISO 20022, so the column could never be populated.
- Removed regulatory_relevance: GDPR and PSD2 are not attributes of a payment purpose code, so the enum was misleading.
- Added internal_workflow_code, the mapping to payment hub handling that the taxonomy row promises but the draft omitted.
- Added applicable_scheme_codes and is_category_purpose_code so the hub knows where each code may lawfully be placed.
- Renamed description to purpose_definition and version to introduced_in_version to remove vague column names.
- Reclassified from public to internal because the internal workflow routing column is not publishable reference data.
- Rewrote purpose to state one permitted AI use, suggesting a purpose code, and its boundary of never overwriting a customer code.

Open questions for the data owner:

- Does the bank hold ExternalCategoryPurposeCode as a separate product, or must both code sets share this one?
- Who approves the internal workflow mapping for a new ISO purpose code, and within what period after publication?

### DP181 LEI Payment Mapping

[Contract](silver/dp181_lei_payment_mapping.fluid.yaml) - silver - 11 columns before review, 16 after.

- Added settlement_amount and currency_code so compliance can weight LEI coverage by value rather than by row count.
- Made match_confidence_pct a DECIMAL(9,6) attribute, because averaging a fuzzy name-match score across payments is not meaningful.
- Made lei a foreign key to the LEI Directory Extract and added country_code as a foreign key to the Country Code Master.
- Added lei_registration_status with real GLEIF statuses and dropped EXPIRED from lei_validation_status, which confused registry state with the bank check.
- Added match_method and constrained lei_source to an enum so that every confidence score can be explained.
- Extended party_role to ultimate parties and agents, which the draft grain silently excluded.
- Renamed party_account_iban to party_account_id because non-SEPA source schemes carry sort code and account number, not an IBAN.
- Added three KPI metrics for value-weighted LEI coverage, each filtered to one party role to avoid double counting.

Open questions for the data owner:

- Are natural-person parties excluded outright, or stored with a null LEI and therefore inside this product's PII perimeter?
- Should agent roles be mapped here, or does BIC-to-LEI mapping belong in the correspondent bank master?

### DP182 Payment Sanctions Hit

[Contract](silver/dp182_payment_sanctions_hit.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed the fk transaction_id to payment_order_id (DP198) because no payments product owns transaction_id as its key.
- Added uetr, legal_entity_id and entity_id fks so a hit traces to the gpi payment, the booking entity and the matched list record.
- Replaced the mixed screening_list_name enum (PEP and INTERPOL are not sanctions lists) with real list codes in screening_list_code.
- Set screened_party_name to pii and corrected match_confidence_pct to DECIMAL(9,6) percent precision.
- Rewrote investigation_status into real dispositions that separate a false-positive release from a confirmed true-match block.
- Widened entity_role to the ISO 20022 party roles actually screened, including ultimate parties and agents.
- Added investigation_elapsed_minutes and screening_engine_version for queue SLA monitoring and engine-drift detection.
- Cut retention to P5Y per OFAC 31 CFR 501.601 and BSA five-year recordkeeping, and dropped fincen as the bsa entry covers it.

Open questions for the data owner:

- When one payment order raises several hits, is transaction_amount repeated on each row as assumed here?
- Are 50-percent-rule and secondary-sanctions derived matches recorded here or only direct list matches?

### DP183 Payment Fraud Score (Real-time)

[Contract](silver/dp183_payment_fraud_score_real_time.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the meaningless model_confidence measure with model_id, an fk to the governed model inventory, keeping model_version for audit.
- Added decision_action so the effect of the score on the payment (allow, SCA step-up, hold, block) can be measured.
- Added confirmed_fraud_flag as the outcome label, without which precision, recall and the PSD2 fraud rate cannot be computed.
- Added account_id and cop_request_id fks linking the score to the debited account and the verification-of-payee result.
- Turned risk_tier, primary_risk_driver, decision_action and reviewer_override_flag into the dimensions used to group scores.
- Added gdpr to regs because the product profiles payer behaviour and drives an automated payment decision.
- Lowered feature_vector_hash sensitivity to internal, as a digest carries no commercial figures.
- Added four KPI metrics including the by-value fraud rate that the PSD2 RTS transaction risk analysis exemption is assessed on.

Open questions for the data owner:

- Is P13M enough when labelled outcomes are needed for retraining and for AML case work over five years?
- If a payment is re-scored after a payee or amount change, is the row overwritten or versioned by scoring_ts?

### DP184 Virtual Account Statement

[Contract](silver/dp184_virtual_account_statement.fluid.yaml) - silver - 13 columns before review, 16 after.

- Opening, closing and available balances are snapshots, not averages: they are now measure:sum and declared non-additive over statement_date.
- Corrected the four statement amounts to DECIMAL(24,2), the statement money precision, instead of DECIMAL(24,6).
- Entry counts were measure:count_distinct on pre-aggregated integers; they are additive period totals so they are now measure:sum.
- Added closing_available_balance, the camt.053 CLAV figure treasury actually funds against alongside the booked balance.
- Added statement_seq_number so missing statements can be detected as a sequence gap before the ERP reconciliation runs.
- Added legal_entity_id so virtual balances roll up to the corporate entity, and an IBAN regex on virtual_iban.
- Reclassified virtual_iban from pii to confidential (a corporate account identifier) and relaxed ai to controlled, with an open question.
- Dropped statement_period_end as redundant with statement_date and added unreconciled_entries_count for the reconciliation KPI.

Open questions for the data owner:

- Are virtual IBANs ever issued per individual payer rather than per corporate entity, which would make them personal data?
- Do virtual balances net into a notional pool header, and should the pool identifier be carried on this row?

### DP185 Multicurrency Notional Pool

[Contract](silver/dp185_multicurrency_notional_pool.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the single pool_balance_base_ccy with gross credit, gross debit and net notional balances so set-off and interest are explainable.
- Removed effective_interest_rate_pct because a blended rate cannot be averaged across pools; interest now sits in accrued credit and debit amounts.
- Turned the benchmark enum (which still listed retired LIBOR) into rate_code, an fk to DP020, and dropped the tenor column the code already carries.
- Dropped liquidity_flag as unusable filler and added pool_limit_base so pooled overdraft utilisation can be measured.
- Added legal_entity_id and account_id so the pool header owner and master account are identifiable and joinable.
- Fixed member_account_count from measure:count_distinct to a summable snapshot count; count_distinct needs a key column.
- Declared every balance, limit, accrual and the member count non-additive across as_of_date, since all are snapshots.
- Added day_count_convention alongside last_interest_allocation_date so the accrual period and basis are reconstructable.

Open questions for the data owner:

- Do pool members sit in more than one jurisdiction? xborder is currently false and would need revisiting if they do.
- Which FX rate set converts member balances into the base currency, and is it snapped at a fixed daily cut-off?

### DP186 Physical Cash Concentration

[Contract](silver/dp186_physical_cash_concentration.fluid.yaml) - silver - 12 columns before review, 16 after.

- Rebuilt the balance columns as stocks: pre-sweep and post-sweep balances were measure:avg, which averages account balances meaninglessly.
- Added target_floor_amount so a residual post-sweep balance can be tested against the agreed floor instead of being assumed to be zero.
- Added sweep_type and sweep_direction; without them ZBA, target-balance and funding (top-up) sweeps cannot be told apart.
- Added value_date, payment_order_id and legal_entity_id so the ledger leg, the instruction that moved the cash and the header owner are identifiable.
- Dropped both IBAN columns: they duplicate DP035 account reference data and widen the confidential surface with no analytic gain.
- Renamed source_account_id to the canonical account_id fk and demoted concentration_account_id to an attribute, as no product owns that key.
- Renamed sweep_time_utc to the canonical event_ts for the ledger posting timestamp.
- Declared the three balance measures non-additive across sweep_date; only sweep_amount is a flow that may be totalled over time.

Open questions for the data owner:

- Do sweeps cross legal entities? The intercompany loan leg and its transfer pricing rate are not captured here.
- Is one payment_order_id raised per sweep, or are sweeps netted into a single bulk order per concentration account?

### DP187 FX Cross-Currency Payment Rate

[Contract](bronze/dp187_fx_cross_currency_payment_rate.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed mifid-ii and sepa from regs: a payment conversion is not a MiFID instrument, and SEPA schemes are euro-only and single-currency.
- Added psd2 to regs, because the mark-up against the reference rate must be disclosed to the payer on cross-border transfers.
- Replaced payment_id, which no product owns, with uetr as an fk to DP200, carrying the UUIDv4 format regex the network requires.
- Renamed fx_counterparty_id to counterparty_id (fk to DP007) and added legal_entity_id, completing the counterparty master join.
- Made exchange_rate an attribute: averaging executed rates unweighted is misleading, so a volume-weighted ratio metric replaces it.
- Replaced spread_basis_points with markup_pct, mid_market_rate and an additive fx_margin_source_ccy so margin is both disclosed and summable.
- Renamed fixing_method to rate_type on the ISO 20022 ExchangeRateInformation values, and added rate_expiry_ts for the guarantee window.
- Cut retention from P10Y to P7Y: this is a payment business record, not regulatory capital data, so ten years over-retains customer data.

Open questions for the data owner:

- Can one UETR carry two FX legs through a correspondent double conversion? If so uetr cannot be treated as unique here.
- Does mid_market_rate come from the internal pricing feed at quote time or from the daily ECB reference rate?

### DP188 Remittance Information (Structured)

[Contract](bronze/dp188_remittance_information_structured.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Replaced free-text invoice_reference and billing_reference with ISO 20022 Strd elements: referred_document_type, referred_document_number and ISO 11649 creditor_reference.
- Renamed payment_id, which no product owns, to the ISO identifiers msg_id and end_to_end_id held as attributes so lines join to pacs.008 and pain.001 rows.
- Added currency_code, value_date and due_payable_amount so remitted amounts can be summed per currency and short-pays detected.
- Renamed remittance_amount to remitted_amount (RfrdDocAmt/RmtdAmt) and set the grain to one row per referred document, dropping the structured_content JSON.
- Added source_message_type and remittance_form so consumers can tell deterministic Strd parses from NLP extraction of Ustrd text.
- Dropped payee_name and renamed payer_name to debtor_name (Dbtr/Nm); added account_id (fk DP035) to identify the client account each line belongs to.
- Widened parsing_confidence_pct to DECIMAL(9,6), fixed it at 100 for structured lines, and added four KPI metrics.
- Rewrote purpose to name the permitted AI use (invoice-match suggestions) and its boundary (no cross-client debtor profiling).

Open questions for the data owner:

- When one payment references several documents without explicit RmtdAmt, how does the hub allocate the settlement amount across the lines?
- Is Ustrd text parsed by a deterministic pattern library or an NLP model, and if a model, is it registered in the model inventory?

### DP189 Unmatched Payment Suspense

[Contract](silver/dp189_unmatched_payment_suspense.fluid.yaml) - silver - 11 columns before review, 16 after.

- Made source_account_iban a plain pii attribute renamed debtor_iban (DbtrAcct/Id/IBAN) with an IBAN regex, since no product owns an IBAN key; added debtor_name for triage.
- Made assigned_officer_id a plain pii attribute because no product owns an employee key; kept it so backlog per officer can be reported.
- Replaced the vague payment_reference with msg_id and end_to_end_id, and added remittance_info holding the text that failed automated matching.
- Dropped received_date, which duplicated the date part of received_ts; added resolved_ts so time-to-resolve can be measured and aged_days verified.
- Added legal_entity_id and account_id (the suspense GL account) foreign keys so the open balance can be reconciled to the general ledger.
- Recoded resolution_status to OPEN, UNDER_REVIEW, APPLIED, RETURNED, WRITTEN_OFF and extended suspense_reason with ACCOUNT_CLOSED and DUPLICATE_PAYMENT.
- Added psd2 and gdpr to regs (value-dating duty on held funds; debtor personal data) and four KPI metrics for backlog, write-offs and ageing.
- Rewrote purpose to state the permitted AI use (resolution ranking and account suggestions) and its boundary (no autonomous posting or write-off).

Open questions for the data owner:

- Can a suspense item be partially applied, and if so should a remaining_amount be tracked instead of resolving items as a whole?
- Which scheme deadline (SEPA return window or PSD2 value-dating) is the SLA for closing an item, and is it enforced per suspense_reason?

### DP190 RTGS Liquidity Position

[Contract](silver/dp190_rtgs_liquidity_position.fluid.yaml) - silver - 15 columns before review, 16 after.

- Made every balance, credit line, reservation, queue and floor figure measure:sum and non-additive over position_ts: balances add across accounts at one time only, so avg/max/min over time were wrong.
- Added account_type (MCA, RTGS_DCA, RTGS_SUB_ACCOUNT) because in T2 the credit line sits on the main cash account while reservations and payment queues sit on the RTGS DCA.
- Redefined pending_incoming_amount as the expected-inflow forecast rather than an RTGS balance, and added range checks on queued amounts and counts.
- Defined available_balance as booked_balance plus intraday_credit_line minus reserved_liquidity, enforced by an accuracy DQ rule on every row.
- Added four KPI metrics (available liquidity, queued outgoing value, queue coverage, floor headroom) and an end-of-day reconciliation to the camt.053 statement.
- Added DP156 camt.052 as upstream since the T2 intraday account reports feed the booked balance and entries.

Open questions for the data owner:

- Is the position built from T2 push notifications and camt.052, or recomputed from the bank's own ledger, and which is authoritative when they differ?
- Is pending_incoming_amount a T2-visible figure or a Treasury forecast, and how many hours ahead does it look?

### DP191 Intraday Liquidity Buffer

[Contract](silver/dp191_intraday_liquidity_buffer.fluid.yaml) - silver - 13 columns before review, 16 after.

- Re-typed every buffer amount from measure:avg to measure:sum and declared them non-additive over snapshot_ts, because they are point-in-time stocks.
- Dropped the stored buffer_coverage_ratio, which cannot be averaged across entities, and replaced it with a ratio metric.
- Removed the malformed range:0.. rules and renamed the amount columns onto the _amount convention.
- Added minimum_buffer_requirement_amount so policy utilisation and the buffer_status classification can be reproduced.
- Added intraday_credit_used_amount, time_critical_obligation_amount and queued_payment_amount as the BCBS 248 monitoring drivers.
- Added projected_peak_outflow_ts so the timing of the intraday peak is explainable, not just its size.
- Dropped buffer_headroom_amount as fully derivable and exposed it as a derived metric instead.
- Changed treasury_run_id from fk to attr because no product in the index owns that key.

Open questions for the data owner:

- Is committed intraday credit reported gross, or net of the collateral already pledged to secure those central bank lines?
- Should the buffer be split per settlement system as BCBS 248 expects, rather than consolidated into one entity and currency row?

### DP192 SEPA Mandate Registry

[Contract](bronze/dp192_sepa_mandate_registry.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Added a Creditor Identifier regex, since the SEPA CI has a fixed country, check digit, business code and national identifier structure.
- Added a 35-position SEPA character set regex on the Unique Mandate Reference, which was previously unconstrained.
- Added next_sequence_type so clearing can pick FRST, RCUR, OOFF or FNAL without recomputing the collection history.
- Added mandate_expiry_date to carry the 36-month dormancy lapse that voids a CORE mandate.
- Replaced amendment_flag with original_mandate_id, the prior UMR, which both flags an amendment and explains it.
- Renamed scheme_code to sdd_scheme_code so it does not collide with the payment scheme directory key of the same name.
- Renamed debtor_agent_bic to the owned key bic so the foreign key resolves to the BIC master; the definition keeps the debtor agent role.
- Left metrics empty: a mandate register holds no additive measure, so any KPI here would have to be invented.

Open questions for the data owner:

- Does the registry also hold mandates where the bank is the debtor agent, or only those where it acts for the creditor?
- Where is the signed paper or e-mandate evidence stored, and how is it linked back to this record for refund disputes?

### DP193 Payment Recall Workflow State

[Contract](silver/dp193_payment_recall_workflow_state.fluid.yaml) - silver - 14 columns before review, 16 after.

- Dropped original_msg_id: msg_id alone is not a key any product owns, because a pacs.008 is identified by msg_id and instr_id together.
- Kept uetr as the one real foreign key to the recalled payment and pointed it at the gpi tracker master.
- Added returned_settlement_amount so the value recovered, not only the value requested, can be measured.
- Renamed original_amount to original_settlement_amount, the ISO 20022 interbank settlement amount it actually carries.
- Added scheme_code as a foreign key to the payment scheme directory, because recall response deadlines are scheme-specific.
- Added cancellation_status_reason_code from the camt.029 reply, which is what explains an accepted or rejected outcome.
- Added response_received_ts and dropped response_assignment_id, so turnaround against the scheme deadline becomes measurable.
- Renamed assignee_bic to the owned key bic so it resolves to the BIC master, and added four recall KPI metrics.

Open questions for the data owner:

- When the assignee passes the case to the next agent, is a new recall case opened or is this one kept against a new assignee?
- May the customer view show the assignee BIC, or must the correspondent chain stay internal to operations?

### DP194 Payment Network Latency

[Contract](bronze/dp194_payment_network_latency.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Replaced the averaged latency columns with summed latency plus probe counts so correctly weighted means can be rebuilt across windows.
- Made p99_processing_latency_ms an attribute because a quantile cannot be summed or averaged across networks or windows.
- Dropped packet_loss_pct, a stored percentage that cannot be aggregated, in favour of additive probe and timeout counts.
- Added scheme_code as a foreign key to the Payment Scheme Directory (DP207) so latency can be explained by clearing scheme.
- Added probe_location_code and slo_threshold_ms so latency and SLO breaches can be attributed to a site and to a stated target.
- Replaced the open-ended range:0.. rules with bounded numeric ranges so the generated contract carries valid constraints.
- Added three KPI metrics: weighted mean ping RTT, weighted mean processing latency and probe timeout rate.

Open questions for the data owner:

- Who owns slo_threshold_ms per network: is it the contractual scheme SLA or an internal service objective?
- Does each probe cycle issue exactly one ping and one test message, so sample_count is a valid denominator for both means?

### DP195 Beneficiary Name Match (CoP)

[Contract](bronze/dp195_beneficiary_name_match_cop.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Renamed payer_customer_id to the canonical customer_id and pointed it at Customer Demographics (DP084), which owns that key.
- Extended match_result to the outcomes a channel must actually render, including account not found, secondary reference mismatch and not supported.
- Added secondary_reference_supplied, since building society roll numbers form part of the CoP request and explain mismatch outcomes.
- Added match_score_pct as an attribute so close-match decisions and threshold tuning can be explained rather than asserted.
- Added customer_proceeded_flag, the control metric for whether a payer ignored a CoP warning under APP reimbursement rules.
- Dropped response_ts as redundant, since it is request_ts plus response_latency_ms.
- Raised retention to P5Y because CoP outcomes are fraud and reimbursement dispute evidence, not short-lived channel logs.
- Constrained reason_code to the four-character scheme format and reclassified operational fields as internal rather than none.

Open questions for the data owner:

- What is the lawful basis and purge rule for payee_name_matched, and does it differ from the five-year retention of the outcome itself?
- Is customer_proceeded_flag captured by the CoP engine or only by the channel, and can it be joined reliably to the request?

### DP196 Bacs Standard 18 (Legacy)

[Contract](bronze/dp196_bacs_standard_18_legacy.fluid.yaml) - bronze - 15 columns before review, 16 after.

- Converted amount_pence into payment_amount as DECIMAL(24,6) with a currency_code column, so money uses the house type and carries its unit.
- Added file_direction, because a submission received from a service user and a file sent on to Bacs have opposite reconciliation meanings.
- Dropped service_user_name as a denormalised lookup from service_user_number that added a confidential field for no analytical gain.
- Removed the open-ended range rule from the amount and stated the Standard 18 eleven-digit pence limit in its definition instead.
- Added four KPI metrics, including the legacy value share that is the deprecation progress measure this product exists to report.
- Documented that AUDDIS mandate records legitimately carry a zero amount, so the amount is required but may be zero.

Open questions for the data owner:

- Do AUDDIS mandate instructions share the payment record sequence, or are they numbered separately within the file?
- Who owns migration_status per service user, and is it stamped at file receipt or restated whenever the plan changes?

### DP197 Bulk File Validation Result

[Contract](silver/dp197_bulk_file_validation_result.fluid.yaml) - silver - 15 columns before review, 16 after.

- Dropped syntax_check_status: it is fully derivable from syntax_error_count and duplicates file_disposition, wasting a column slot.
- Added accepted_record_count so PARTIALLY_ACCEPTED files can be explained and an acceptance rate computed.
- Added submission_channel as a dimension, because rejection patterns differ sharply by EBICS, SFTP, host-to-host and API intake.
- Moved both control sums and the limit amount to DECIMAL(24,6) to match the money convention used across the payment products.
- Declared applied_limit_amount non-additive over validated_ts: summing one client limit across files double-counts it.
- Added four KPI metrics (control-sum break, syntax error rate, acceptance rate, limit utilisation) that the first draft lacked.

Open questions for the data owner:

- Does a resubmitted file reuse file_id, or is a new file_id issued so that pk stays unique per submission?
- Which system owns the corporate payment limit applied here, and can its limit identifier be carried as an fk?

### DP198 Payment Instruction Helper

[Contract](silver/dp198_payment_instruction_helper.fluid.yaml) - silver - 13 columns before review, 16 after.

- Added creditor_agent_bic: without the receiving agent, returns, rail choice and correspondent problems cannot be explained.
- Added settlement_date, the actual value date operations and nostro reconciliation work from, missing from the draft.
- Added legal_entity_id so payment value and stage durations can be grouped by the booking entity of the bank.
- Relaxed end_to_end_id to optional: BACS files and internal book transfers carry no ISO 20022 EndToEndId.
- Declared uetr as an extra unique key, the join to the SWIFT gpi tracker for cross-border legs.
- Added four KPI metrics (settled value, failed value, value-weighted failure rate, average end-to-end time).

Open questions for the data owner:

- Is a full status history retained elsewhere, or must stage-by-stage durations be reconstructed from this current-state table?
- For multi-leg cross-border payments, does one payment_order_id ever map to more than one UETR?

### DP199 Intermediary Bank Routing Table

[Contract](bronze/dp199_intermediary_bank_routing_table.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Added correspondent_relationship_id as an fk to the Correspondent Bank Master, since no product owns a correspondent_bic key.
- Demoted correspondent_bic to a plain dimension: it is addressing data, now kept beside the governed relationship key.
- Renamed nostro_account_ref to nostro_account_id and made it an fk so a route joins to nostro reconciliation.
- Fixed the malformed route_priority rule: range:1.. had no upper bound, now range:1..99.
- Added cutoff_timezone and an HH:MM regex, because a local cut-off with no timezone is unusable across borders.
- Added payment_message_type: customer and FI transfers are routed differently, which the draft could not express.
- Declared the configured fee and maximum amount non-additive over effective_from_date so rule versions are never summed.
- Added two KPI metrics: average fee across active routes and the largest amount a route will accept.

Open questions for the data owner:

- Can the correspondent bill its fee in its own currency rather than in currency_code, and if so where is that currency held?
- Are suspended routes left in place with route_status SUSPENDED, or closed off with an effective_to_date as well?

### DP200 SWIFT gpi Tracker Status

[Contract](gold/dp200_swift_gpi_tracker_status.fluid.yaml) - gold - 15 columns before review, 16 after.

- Added ACSC to transaction_status: gpi confirms payments completed without credit to the creditor account, so ACCC|ACSP|RJCT was incomplete.
- Added charge_bearer (ISO 20022 ChargeBearerType1Code) because deducted charges cannot be explained without knowing who agreed to bear them.
- Added confirmed_currency_code: gpi confirms the credited amount in the creditor currency, which differs from the instructed currency after FX.
- Dropped hop_count: it is derivable by counting legs per UETR in DP201, and a max across payments was a meaningless aggregation.
- Made the three role-named agent BIC columns plain attributes with the BIC regex, since no product owns keys of those names (the BIC master key is bic).
- Constrained status_reason_code to the 4-character ISO 20022 external status reason format.
- Added four KPI metrics (in-flight value, rejected value and share, deducted-charges share) so treasury questions are answerable directly.

Open questions for the data owner:

- Does the API cover only outbound payments where the client is debtor, or also inbound gpi payments where the client is the beneficiary?
- Are deducted charges reported by agents in other currencies converted into currency_code, and at which rate?

### DP201 UETR (Unique End-to-End Ref)

[Contract](bronze/dp201_uetr_unique_end_to_end_ref.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Added settlement_method (ISO 20022 SttlmMtd INDA|INGA|COVE|CLRG) so cover legs sharing a UETR with the serial pacs.008 or MT103 leg can be told apart.
- Added interbank_settlement_date (IntrBkSttlmDt) and instr_id so each leg has its value date and can be joined to the pacs.008 record on msg_id and instr_id.
- Extended message_type with MT202 and PACS_009_COV, both of which occur in gpi chains, and defined leg_seq as leg_ts order across serial and cover legs.
- Made instructing_agent_bic and instructed_agent_bic plain attributes with the BIC regex: no product owns keys of those names (the BIC master key is bic).
- Added ISO 3166 regexes to both country columns and declared leg_amount additive only across payments at one leg, never across legs of one UETR.
- Added first-leg value, return-leg value and return share as KPI metrics.

Open questions for the data owner:

- Are legs upstream of the bank, observed only via the gpi Tracker, registered here, or only legs the Payment Hub itself sent or received?
- How is leg_seq assigned when a serial and a cover message are created in the same second?

### DP202 Payment Warehouse Queue

[Contract](silver/dp202_payment_warehouse_queue.fluid.yaml) - silver - 14 columns before review, 16 after.

- Renamed rail_code to scheme_code as an fk to the Payment Scheme Directory (DP207): CBPR_PLUS is a message guideline, not a rail, and the directory owns the code list.
- Added hold_reason_code: the stated purpose is to explain queue holds, which was impossible with only an ON_HOLD status value.
- Added legal_entity_id (booking entity) so queued value can be grouped by the entity whose liquidity it will draw on.
- Made requested_execution_date a dimension because release forecasting groups by it, and added the ISO 13616 IBAN format rule to creditor_account_iban.
- Added gdpr to regs because the debtor account and creditor IBAN are personal data.
- Added four KPI metrics: queued, on-hold and released value plus on-hold share.

Open questions for the data owner:

- Are terminal rows (RELEASED, CANCELLED, EXPIRED) kept in the product for the full 7-year retention or purged after release?
- Is revocation_cutoff_date computed on the scheme calendar of scheme_code or on the debtor branch calendar?

### DP203 Settlement Finality Event

[Contract](bronze/dp203_settlement_finality_event.fluid.yaml) - bronze - 15 columns before review, 16 after.

- Added original_message_name_id (OrgnlMsgNmId) so consumers can separate customer, FI, return and FI direct debit settlement flows.
- Added acceptance_ts (AccptncDtTm) to ground settlement_latency_ms, which a status-only feed could not otherwise compute.
- Changed settlement_latency_ms from measure:avg to measure:median because RTGS time-to-finality is heavily right-skewed.
- Changed settlement_date from attr to dim: it is the interbank settlement value date consumers group and reconcile by.
- Made uetr a foreign key to DP200, added the missing BIC regex to creditor_agent_bic, and demoted both role-qualified agent BICs from fk to dim because no product owns those names.
- Dropped clearing_system_ref as redundant tracing data, freeing column budget within the 16-column limit.
- Added four KPI metrics: settled value, rejected value, rejected value share and median time to finality.

Open questions for the data owner:

- Does the operator resend pacs.002 for the same original_tx_id after a delivery failure, and must duplicates be deduplicated on msg_id?
- Will CHAPS and Fedwire finality feeds land in this product or in separate UK and US variants?

### DP204 Nostro Account Reconciliation

[Contract](silver/dp204_nostro_account_reconciliation.fluid.yaml) - silver - 12 columns before review, 16 after.

- Balances were measure:avg; opening, closing, internal ledger and variance are now measure:sum declared nonadd on statement_date, the correct snapshot semantics.
- Retyped the four balance columns to DECIMAL(24,2), the precision of ISO 20022 statement amounts.
- Added total_debit_amount and total_credit_amount from the statement entry summary so balance movement can be explained, not merely counted.
- Added legal_entity_id as a foreign key to DP001 so breaks can be grouped and owned by booking entity.
- Added unmatched_entry_count, the break measure this product is named for and which reconciliation_status alone cannot quantify.
- Demoted correspondent_bic from fk to dim: no product owns that column name, the BIC master being keyed on bic.
- Renamed processed_timestamp to reconciliation_run_ts so consumers can see the vintage of the derived comparison.
- Removed sepa from regs: correspondent nostro reconciliation is not governed by the SEPA scheme rulebooks.

Open questions for the data owner:

- When a correspondent sends both, does closing_balance follow the CLBD booked balance or the CLAV available balance?
- What variance tolerance and ageing threshold turn a difference into a reportable break for financial control?

### DP205 Vostro Account Statement

[Contract](gold/dp205_vostro_account_statement.fluid.yaml) - gold - 12 columns before review, 16 after.

- Opening and closing balances were measure:avg; they are now measure:sum declared nonadd on statement_date, the correct snapshot semantics.
- Retyped every money column to DECIMAL(24,2), the precision ISO 20022 statement amounts carry.
- Replaced the unowned fk respondent_legal_entity_id with counterparty_id referencing the Counterparty Master DP007.
- Added legal_entity_id so the servicing group entity that carries the vostro liability can be identified and grouped.
- Added closing_available_balance because respondents fund payments against the available, not the booked, balance.
- Renamed total_debit_postings and total_credit_postings to total_debit_amount and total_credit_amount, matching DP204 so both sides of a relationship compare.
- Added delivery_status and delivery_ts: a file delivered to an external bank must evidence transmission and acknowledgement.
- Removed sepa from regs, declared camt053_file_id a unique key and added four KPI metrics.

Open questions for the data owner:

- Respondent banks are often outside the EU; does delivering their statements abroad require xborder true and a transfer safeguard?
- Which balance types must the file carry beyond opening, closing and closing available, for example forward available, per respondent agreement?

### DP206 Correspondent Banking Fee Accrual

[Contract](silver/dp206_correspondent_banking_fee_accrual.fluid.yaml) - silver - 11 columns before review, 15 after.

- Replaced the message_type enum with real billable SWIFT MT and CBPR+ codes; MT100 was withdrawn long ago and MT860 does not exist.
- Made unit_price an attribute in DECIMAL(18,6) because averaging a contractual per-message rate across types and tiers is meaningless.
- Added legal_entity_id and fee_direction to the key so an accrual row is unique per booking entity and per payable or receivable side.
- Added bic as a foreign key to DP024 so fee lines can be matched to the correspondent on its invoice and on the nostro statement.
- Added rebate_amount so tiered volume rebates are visible and net fee accrual can be derived instead of being netted silently.
- Dropped sepa from regs because correspondent processing-fee accrual is not governed by the SEPA scheme rulebooks.
- Renamed processed_timestamp to accrual_calculated_ts so the timestamp says which event it marks.
- Added four KPI metrics, expressing effective fee per message as a ratio rather than storing a computed rate.

Open questions for the data owner:

- Which system is authoritative for the tier when a correspondent renegotiates mid-month, the billing engine or the relationship master?
- Are CBPR+ messages billed at MT-equivalent rates during coexistence, or on a separate price list?

### DP207 Payment Scheme Directory

[Contract](bronze/dp207_payment_scheme_directory.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed the duplicate FASTER_PAYMENTS and FPS_IMMEDIATE pair plus the generic ACH and SWIFT entries, and replaced TARGET2 with T2_RTGS after the March 2023 T2 consolidation.
- Dropped T2S from the scheme code list: it is a securities settlement platform, not a payment clearing scheme, and is covered by DP208.
- Reclassified maximum_single_transfer_amount from measure:max to an attribute, because a scheme value cap is a published parameter, not an additive fact.
- Replaced the invalid QUEUED settlement method with DEFERRED_NET and PREFUNDED, the real interbank settlement models used by bulk and instant schemes.
- Made currency_code mandatory and country_code optional: SEPA and T2 span many countries, but each listed scheme clears in a single currency.
- Added scheme_type, operating_calendar, settlement_finality_flag and supported_message_types so routing can select an eligible scheme and validate formats.
- Renamed intraday_cutoff_utc to customer_cutoff_utc, the last time a customer payment can be submitted for value on the same operating day.
- Added sepa to regs and pointed currency_code and country_code at the ISO code masters as foreign keys.

Open questions for the data owner:

- Does routing need effective-dated history of cut-off changes, or is current state with effective_from_date sufficient?
- Who verifies the non-EU scheme parameters, and how quickly must operator notices be reflected here?

### DP208 Target2-Securities (T2S) Cash Leg

[Contract](bronze/dp208_target2_securities_t2s_cash_leg.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed the unowned fks cash_account_id and settling_party_lei to account_id and lei, so both resolve to the masters that own those keys.
- Added currency_code: T2S settles Danish krone as well as euro, so the amount could not safely be read as a euro figure.
- Added instrument_id so a cash leg can be tied to the security delivered and reconciled against its securities leg.
- Replaced the settlement_method enum, whose DCA and DEDICATED_CASH_ACCOUNT values meant the same thing, with settlement_transaction_type DVP, RVP, DWP and PFOD.
- Renamed settlement_date to intended_settlement_date (ISD) and added settled_amount, so partial settlement and settlement efficiency are measurable.
- Replaced the bare exception_flag with hold_release_status and fail_reason_category, the dimensions a fails desk needs to explain a pending instruction.
- Dropped the unverified sese.026 code and added camt.053 and camt.054, the messages that evidence dedicated cash account movements.
- Stated that rows are lifecycle events, so cash value must be filtered to settled or latest events instead of summed across the lifecycle.

Open questions for the data owner:

- Are Danish krone dedicated cash accounts in scope, or is the feed limited to euro T2S settlement?
- Should each partial settlement emit its own event, or one cumulative event per instruction?

### DP209 B2B Direct Debit Notice

[Contract](bronze/dp209_b2b_direct_debit_notice.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Renamed the unowned fk creditor_legal_entity_id to creditor_id so it points at the SEPA Mandate Registry (DP192) that owns the creditor key.
- Added sequence_type (FRST/RCUR/FNAL/OOFF) because the SDD sequence type drives R-transaction handling and cannot be derived from the other columns.
- Added notice_lead_days so the 14-calendar-day pre-notification obligation in the SDD B2B Rulebook can be measured rather than assumed.
- Added notice_channel for dispatch-failure analysis and renamed origination_timestamp to notice_created_ts for naming consistency.
- Replaced the vague debtor_reference with end_to_end_id, the reference the later collection carries, so debtors can reconcile notice to debit.
- Changed latency from near_realtime to intraday because notices are generated in a daily cycle at least 14 days ahead, with delivery confirmations landing through the day.
- Widened mandate_status to include AMENDED and SUSPENDED, real SDD mandate states the draft enum omitted.
- Added four KPI metrics because the draft declared a measure but no consumer-facing indicators.

Open questions for the data owner:

- Is mandate_id unique across all creditor identifiers, or only within a creditor as the SEPA Mandate Registry (DP192) key implies?
- Which mandates agree a pre-notification period shorter than 14 calendar days, and where is that agreed term stored?

### DP210 Cheque Clearing Image (ICD)

[Contract](bronze/dp210_cheque_clearing_image_icd.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed sepa from regs because cheques are explicitly out of scope of the SEPA schemes, which cover credit transfers and direct debits only.
- Added bic as an fk to the BIC master (DP024) so the presenting institution that captured and truncated the item is identified.
- Added account_id as an fk to the internal account master (DP035) so deposited items can be reconciled to the credited account.
- Renamed image_quality_score to micr_read_confidence_pct to match its stated meaning and retyped it DECIMAL(9,6) per the percent convention.
- Added image_quality_status so the IQA test outcome is separate from MICR read confidence, since the two drive different repair queues.
- Added return_reason_code with no enum, because return reason code lists differ by clearing scheme and invented values would mislead.
- Raised cheque_image_reference to confidential because the referenced image carries a handwritten signature and payee details.
- Renamed capture_timestamp to capture_ts and added four KPI metrics, since the draft declared measures but no indicators.

Open questions for the data owner:

- Which MICR font applies per originating country, E-13B or CMC-7, and is the read line normalised before it is stored here?
- How long must the cheque image itself be kept, and does that differ from the seven years set for this record?

### DP556 FX Settlement Risk and PvP Status

[Contract](silver/dp556_fx_settlement_risk_and_pvp_status.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain kept at trade currency leg, settlement date and settlement method, with leg_direction_code BOUGHT/SOLD so principal risk attaches to bought-currency legs as in the BCBS 2013 guidance.
- principal_risk_status_code uses the five CPSS/BCBS FX settlement-risk lifecycle statuses (Revocable, Irrevocable, Uncertain, Settled, Failed) rather than an invented status list.
- settlement_method_code follows the BIS Triennial Survey and BCBS 2013 settlement-method categories: CLS, other PvP, on-us with or without loss protection, bilateral net and bilateral gross.
- Added unilateral_cancellation_deadline_ts and receipt_identified_ts so the exposure window can be measured, and leg_amount_eur_equivalent so exposure and PvP share aggregate across currencies.
- No stored exposure column: principal risk is derived as bought legs in IRREVOCABLE, UNCERTAIN or FAILED status, avoiding a second figure that could drift from leg_amount.
- Counterparty settlement limits, replacement-cost valuation of failed trades and NDFs are left out; NDFs settle net in one currency and carry no principal risk, limits belong to a limit product.
- Sold legs link to their payment via uetr (DP201) and every leg to its nostro (DP204) so status is traceable to the payment instruction and to the reconciliation that closes the window.

Open questions for the data owner:

- Which product owns the counterparty FX settlement limit that exposure is monitored against: DP403 Concentration Risk Limit or a new limit master?
- When a CLS submission is rescinded and the leg settles bilaterally, should the CLS row be retained with a superseded status or deleted?

### DP557 APP Fraud Reimbursement Claim

[Contract](silver/dp557_app_fraud_reimbursement_claim.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain is one row per claim and decision stage; claim-level parties, scam type and the claimed payments stay in DP523 (APP Scam Claim and Reimbursement), whose stages this ledger records.
- Amounts are event measures populated only on the stage row where they arise (claimed, approved after the GBP 85,000 cap, reimbursed net of excess, PSP contribution), so plain sums never double count.
- decision_stage_code and stage_outcome_code are internal tokens for the PSR-defined process: claim receipt, assessment with stop-the-clock, decision, reimbursement, 50:50 contribution, appeal, closure.
- decline_reason_code lists the PSR grounds only: the four consumer-standard-of-caution elements plus civil dispute, first-party fraud, unlawful purpose and out-of-scope payments.
- Added psp_role_code because the bank can be the sending PSP (reimburses, recovers 50%) or the receiving PSP (pays 50%); psp_contribution_amount is signed from the bank's perspective.
- business_days_elapsed (net of stopped days) and clock_stopped_days evidence the five-business-day clock and the 35-business-day maximum; the excess is derivable as approved minus reimbursed.
- cop_request_id links each claim to its Confirmation of Payee result so PSD3/PSR and IPR name-check liability can be assessed; customer_id makes the product pii with ai restricted.

Open questions for the data owner:

- Should CHAPS and Faster Payments claims be distinguished by a scheme column here, or is the scheme held on the claimed payments in DP523?
- For EU-regime claims (PSD3/PSR, IPR name-check liability) which stage list, cap and clock apply once the final PSR text is adopted?

## 4. Capital Markets, HFT, and Derivatives Execution

### DP211 Raw Tick Data (Equities)

[Contract](bronze/dp211_raw_tick_data_equities.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Reclassified price from measure:avg to attr: unweighted averages of tick prices are meaningless, so VWAP is now a ratio metric over turnover and volume.
- Added session_date to the primary key because venue sequence numbers reset each session, so the old three-column key was not unique across days.
- Renamed size to quantity and added trade_notional so turnover and VWAP are computable without multiplying prices inside a query.
- Added capture_ts and feed_latency_us, the headline quality measures of a tick capture product under MiFID II RTS 25 clock synchronisation.
- Added venue_order_ref: ITCH execution and cancel messages identify the resting order only by reference, so the book cannot be rebuilt without it.
- Replaced the invented QUOTE event type with the real ITCH 5.0 message set including CROSS_TRADE, BROKEN_TRADE, ORDER_DELETE and TRADING_ACTION.
- Demoted isin from fk to attr because no product in the index owns isin as its primary key.
- Declared venue_mic, session_date and sequence_number as the minimal unique key and added a sequence-gap completeness rule.

Open questions for the data owner:

- Is the ITCH stock locate to instrument_id mapping versioned intraday, or restated only after the session closes?
- Does the venue licence permit captured ticks to be used for internal AI model training, not just research?

### DP212 Raw Tick Data (FX)

[Contract](bronze/dp212_raw_tick_data_fx.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Dropped the venue_code enum: EUREX is a derivatives exchange, not an FX ECN, so the code is now regex-validated against the venue directory.
- Demoted bid_price and ask_price to attributes because averaging raw quote prices across ticks is meaningless, and added spread_bps as the comparable liquidity measure.
- Declared bid_size and ask_size non-additive over event_ts: they are top-of-book snapshots, so summing them across ticks double counts the same standing liquidity.
- Replaced settlement_currency, an NDF concept absent from spot FX, with base_currency_code and quote_currency_code so the units of sizes and prices are explicit.
- Added business_date to the primary key because ECN sequence numbers reset each session, leaving the original three-column key non-unique across days.
- Added capture_ts and feed_latency_us so venue latency and quote staleness, the stated purpose of the product, are actually measurable.
- Recast quote_status in FX terms as FIRM, INDICATIVE, STALE or WITHDRAWN; spot FX pairs are not halted the way listed equities are.
- Removed mifid-ii and mifir and cut retention to P13M because spot FX is not a MiFID II financial instrument and carries no seven-year record-keeping duty.

Open questions for the data owner:

- Which ECN feeds are anonymised and which disclose the liquidity provider, so quotes can be attributed?
- Is a sampled tick archive needed beyond thirteen months for client best-execution disputes?

### DP213 Raw Tick Data (Crypto)

[Contract](bronze/dp213_raw_tick_data_crypto.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Demoted price to an attribute and added trade_notional, so turnover and VWAP come from a ratio metric instead of an unweighted average of tick prices.
- Renamed size to quantity and widened it to DECIMAL(24,8), because DECIMAL(24,6) cannot hold a single satoshi and silently rounds small trades to zero.
- Added business_date to the primary key: venue sequence numbers restart on every WebSocket reconnect, so the original three-column key was not unique.
- Added capture_ts and feed_latency_us so feed staleness and venue performance, the product's stated purpose, can actually be measured.
- Replaced the mandatory fiat_code with base_asset_code and quote_asset_code, since crypto-to-crypto and stablecoin pairs have no fiat leg at all.
- Renamed trade_id to venue_trade_ref: a venue-assigned public reference must not share a name with the bank canonical internal trade_id.
- Widened the crypto_pair regex to accept digits and two to ten character symbols, and separated book snapshots from deltas in event_type so depth is not double counted.
- Replaced mifir with mica and cut retention to P13M, as spot crypto-assets are outside MiFIR scope and carry no seven-year record-keeping duty.

Open questions for the data owner:

- Should base_asset_code be resolved to an ISO 24165 DTI so one asset consolidates across venues with different tickers?
- Are all five captured venues MiCA-authorised for EU business, and what happens to history if one loses authorisation?

### DP214 Order Book Snapshot (L1)

[Contract](silver/dp214_order_book_snapshot_l1.fluid.yaml) - silver - 11 columns before review, 14 after.

- Redefined instrument_id as the firm canonical instrument identifier and added venue_symbol, because a venue-native ticker was masquerading as the shared key.
- Demoted isin from fk to attr: no product in the index owns isin as its primary key, so the reference pointed at nothing.
- Dropped the stored bid_ask_spread_bps and its malformed range rule, replacing it with derived mid, spread and spread-in-bps metrics.
- Declared all four quote measures non-additive over event_ts, since resting size and quoted prices are snapshot stocks that must never be summed across time.
- Added trading_phase so consumers exclude auction, halt and pre-open states before measuring spreads or depth.
- Added sequence_number and capture_latency_us for lineage to the raw tick feed, feed-gap detection and a stale-book signal.
- Reclassified the product and its quote columns as internal rather than confidential, because MiFIR Article 3 makes the displayed best bid and offer public, licence-restricted data.
- Sharpened purpose to name the permitted venue-selection use and forbid attributing quotes to individual participants.

Open questions for the data owner:

- Is snapshot_ts the feed-handler capture clock on venues that publish only millisecond event timestamps?
- Which market-data licences allow displayed quotes to be exposed to AI agents and downstream consumers?

### DP215 Order Book Snapshot (L2)

[Contract](silver/dp215_order_book_snapshot_l2.fluid.yaml) - silver - 11 columns before review, 16 after.

- Redefined instrument_id as the firm canonical instrument identifier and added venue_symbol, because a venue-native ticker was masquerading as the shared key.
- Demoted isin from fk to attr: no product in the index owns isin as its primary key, so the reference pointed at nothing.
- Made price an attribute, because averaging the price of a depth level across levels, sides or instruments has no meaning.
- Made cumulative_quantity an attribute, because summing a running total double-counts every level below it.
- Added order_count and notional_value so depth can be weighted, yielding a depth-weighted price and an average resting order size.
- Declared quantity, notional_value and order_count non-additive over event_ts, because resting depth is a snapshot stock and not a flow.
- Added trading_phase and sequence_number for auction exclusion, feed-gap detection and lineage to the raw equity tick feed.
- Reclassified the product and its depth columns as internal, since MiFIR Article 3 makes depth of trading interest published, licence-restricted data.

Open questions for the data owner:

- How many levels does each venue licence us to store, and is the published band constant through the trading day?
- Should implied depth from linked derivative venues be included in quantity or held separately?

### DP216 Order Book Snapshot (L3)

[Contract](silver/dp216_order_book_snapshot_l3.fluid.yaml) - silver - 12 columns before review, 16 after.

- Redefined instrument_id as the firm canonical instrument identifier and added venue_symbol, because a venue-native ticker was masquerading as the shared key.
- Dropped the unowned isin fk at order grain, where no product owns isin as a key and the instrument master already supplies it.
- Made price an attribute, because averaging limit prices across resting orders has no meaning.
- Replaced cumulative_quantity with queue_ahead_quantity, the volume queued ahead at the same price, because a running total across levels double-counts and does not model priority.
- Added order_entry_ts and is_own_order so time priority can be modelled and third-party orders cannot be profiled.
- Declared quantity and queue_ahead_quantity non-additive over event_ts, because resting order size is a snapshot stock and not a flow.
- Raised order_id, queue and own-order columns to confidential, since order-level book state reveals the firm's own trading intent.
- Cut retention to P13M and removed mifir, because order-by-order depth is model calibration data rather than Article 3 transparency data, and the regulated order record lives in DP271 and DP484.

Open questions for the data owner:

- Which venues let us persist order-level identifiers, and for how long does each licence permit retention?
- Is order_entry_ts reliable for venues that do not publish priority resets on amendment?

### DP217 Trade Capture Report (FIX)

[Contract](bronze/dp217_trade_capture_report_fix.fluid.yaml) - bronze - 11 columns before review, 15 after.

- Corrected msg_id and exec_id to FIX TradeReportID (571) and ExecID (17); MsgSeqNum is a per-session counter and cannot key a fill.
- Fixed order_id to FIX OrderID (37) assigned by the venue or broker, because ClOrdID is assigned by the order originator, not the executing party.
- Replaced measure:avg on price with attribute execution_price plus a gross_consideration measure, so average price is volume-weighted, not flat.
- Narrowed exec_type to real FIX ExecType(150) trade values and side to real Side(54) values so cancels and corrections can be filtered out.
- Added settlement_date, counterparty_id and capacity so fills can be aged to value date, netted per counterparty and explained for reporting.
- Removed iso-20022 from regs because FIX is not an ISO 20022 syntax, and added mifir for RTS 22 transaction-reporting scope.
- Set latency to realtime: matching-engine fills stream continuously rather than arriving in intraday batches.

Open questions for the data owner:

- Which venues supply a TradeReportID rather than only an ExecID, and is exec_id unique per venue and business date?
- Is counterparty_id backfilled once the CCP novates an anonymous order-book fill, or left null permanently?

### DP218 Market Maker Quote

[Contract](bronze/dp218_market_maker_quote.fluid.yaml) - bronze - 11 columns before review, 13 after.

- Renamed market_maker_id to lei so the quoting member resolves to the LEI Directory; no product owned a key called market_maker_id.
- Changed bid_price to measure:max and ask_price to measure:min so aggregation yields the best bid and best offer rather than a meaningless average.
- Declared all four quote measures non-additive over event_ts: quoted price and size are standing snapshots, not flows that accumulate.
- Added currency_code, which was missing even though the table carries prices that cannot otherwise be interpreted or compared.
- Replaced the invented quote_status values with real FIX QuoteStatus (297) members so expiries and cancellations can be filtered out.
- Added market_making_obligation_flag so quotes made under an RTS 8 market-making agreement are separable from voluntary quoting.
- Rewrote purpose to name one permitted AI use (obligation and spread monitoring) and its boundary (no live quote generation).

Open questions for the data owner:

- Which venues attribute quotes to the quoting member, and is the LEI supplied directly or mapped from a venue member code?
- Is quote_id unique across venue segments and business dates, or only within a single venue session?

### DP219 Bid-Ask Spread Matrix

[Contract](silver/dp219_bid_ask_spread_matrix.fluid.yaml) - silver - 11 columns before review, 13 after.

- Made snapshot_ts the time column and dropped the duplicate event_ts, which restated it and left the true grain ambiguous.
- Corrected the best bid and ask definitions: venue_mic is part of the key, so these are per-venue touches, not cross-venue bests.
- Set best_bid_price to measure:max and best_ask_price to measure:min so aggregating across venues yields the consolidated best bid and offer.
- Dropped stored spread_bps and spread_pct, which duplicated each other and carried an invalid range rule, for a derived spread metric.
- Split the vague cumulative_depth_mid into bid_depth_quantity, ask_depth_quantity and depth_price_levels so depth is comparable across venues.
- Declared the touch and depth measures non-additive over snapshot_ts, because quoted liquidity is standing stock rather than a flow.
- Made isin a plain attribute since no product owns isin as a single-column key, and added trading_venue_type and quote_age_ms.

Open questions for the data owner:

- How many L2 price levels must depth cover for cross-venue comparison, and is that level count constant per venue?
- Are venue snapshots aligned to one clock before comparison, and what timestamp tolerance is acceptable?

### DP220 TWAP Execution Signal

[Contract](gold/dp220_twap_execution_signal.fluid.yaml) - gold - 12 columns before review, 15 after.

- Replaced the DATE execution window with execution_start_ts and execution_end_ts because a TWAP horizon is intraday and dates cannot express it.
- Set latency to intraday since a schedule is produced when a parent order arrives, not in a daily batch.
- Demoted reference_price from measure:avg to an attribute because averaging benchmark prices across orders and instruments is meaningless.
- Added target_notional_amount and made slice_count a sum measure so scheduled value and router-bound child order counts can be totalled.
- Replaced the free-text execution_strategy enum with algo_id, a foreign key to the algo parameter configuration that owns the tested parameter set.
- Added signal_status so consumers can exclude cancelled schedules, and slice_interval_seconds so the TWAP cadence is explicit rather than inferred.
- Widened order_side to include SELL_SHORT and moved target_quantity to DECIMAL(24,6) to carry fractional and non-integer quantities.
- Dropped mifir from regs and made isin a plain attribute: no transaction report is produced here and no product owns isin as its key.

Open questions for the data owner:

- Can one parent order hold several TWAP schedule versions after amendment, or is the row overwritten in place with no history?
- Is target_notional_amount struck at reference_price or at price_limit when a price veto is set?

### DP221 VWAP Execution Signal

[Contract](gold/dp221_vwap_execution_signal.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced the DATE execution window with execution_start_ts and execution_end_ts because a VWAP horizon is intraday and dates cannot express it.
- Set latency to intraday since a schedule is produced when a parent order arrives, not in a daily batch.
- Demoted reference_vwap from measure:avg to an attribute because volume-weighted benchmark prices cannot be averaged across orders or instruments.
- Added forecast_market_volume as the denominator measure so implied participation is computable instead of being taken on trust from the stored target.
- Added target_notional_amount so scheduled order value is additive within one currency and comparable with the TWAP product.
- Replaced vague min_trade_size with min_slice_quantity in instrument units and added algo_id, a foreign key to the algo parameter configuration.
- Added signal_status so cancelled and completed schedules are excluded from totals, and widened order_side to include SELL_SHORT.
- Corrected percentage and basis-point columns to DECIMAL(9,6) and quantities to DECIMAL(24,6), dropped mifir and made isin a plain attribute.

Open questions for the data owner:

- Is forecast_market_volume primary-venue or consolidated volume, and over what lookback is the intraday profile fitted?
- Are amendments to the participation cap versioned, or does the row hold only the latest instruction?

### DP222 Price Impact Analysis Model

[Contract](silver/dp222_price_impact_analysis_model.fluid.yaml) - silver - 11 columns before review, 16 after.

- Added valuation_date to the primary key: a model re-published each session cannot be unique on scenario and instrument alone.
- Added currency_code, without which the prices and the new cash impact measures cannot be interpreted or compared.
- Demoted estimated_price_impact_bps to an attribute and added order_notional_amount and estimated_impact_cost_amount so impact is notional-weighted, not averaged.
- Replaced the open-ended range:0.. rule on estimated_price_impact_bps with range:0..10000 and moved percentage columns to DECIMAL(9,6).
- Added arrival_mid_price and estimated_execution_price so the basis-point figure is reproducible from the stored inputs.
- Added venue_mic and model_id foreign keys so every estimate names the order book it was built from and the governed model version that produced it.
- Dropped free-text data_source and the undefined confidence_level_pct, carrying lineage through model_id and the declared upstream products instead.
- Declared both cash measures non-additive across valuation dates and removed mifir, which does not apply to a pre-trade estimate.

Open questions for the data owner:

- Should intraday recalibrations be versioned, or is one latest estimate per valuation_date enough for best-execution evidence?
- Which book is authoritative for an instrument trading on several venues, and should a consolidated scenario also be published?

### DP223 Latency Arbitrage Alert

[Contract](silver/dp223_latency_arbitrage_alert.fluid.yaml) - silver - 12 columns before review, 15 after.

- Repriced primary_bid_price and stale_ask_price from measure:avg to attr: averaging venue quotes across alerts is meaningless.
- Added currency_code; the price and value columns carried no currency, so figures could be summed across markets.
- Renamed liquidity_available_units to executable_quantity and added theoretical_gross_pnl_amount so the opportunity is valued in money.
- Added action_taken so signal capture and false-positive rates can be measured against what the desk actually did.
- Made stale_quote_age_ms a measure:avg, the only latency figure on the record that is meaningful to aggregate.
- Removed mifir from regs: an internal trading signal is neither a MiFIR transaction report nor a transparency record.
- Tightened sensitivity: observed venue quotes are internal market data, while the modelled opportunity is confidential.
- Rewrote purpose to state the permitted AI use, ranking and explaining alerts, and its boundary against order placement.

Open questions for the data owner:

- Which clock defines staleness: the venue sending time carried in the feed, or our capture time at the switch?
- Must suppressed alerts be retained as algorithmic trading evidence, or only those that generated an order?

### DP224 Tick-to-Trade Latency (Hardware)

[Contract](bronze/dp224_tick_to_trade_latency_hardware.fluid.yaml) - bronze - 9 columns before review, 15 after.

- Added tick_to_trade_latency_ns with ingress and egress counters: the product is named tick-to-trade but measured only the decision loop.
- Renamed fpga_timestamp_ns to measurement_ts because the column is a TIMESTAMP, not a nanosecond counter.
- Dropped decision_end_ns as it is exactly decision_start_ns plus decision_latency_ns, freeing room for grouping dimensions.
- Added fpga_instance_id, firmware_version, venue_mic and instrument_id; thermal_state alone could not explain a latency regression.
- Raised class to confidential and ai to controlled: a firm's tick-to-trade profile is proprietary competitive information.
- Extended retention to P13M for year-on-year capacity trending; the five-year RTS 6 record set sits in the order and algo config products.
- Rewrote purpose with a permitted AI use and its boundary, replacing the blanket claim that the data has no regulatory relevance.

Open questions for the data owner:

- Which clock disciplines the epoch counters, the PTP grandmaster or the FPGA local oscillator, and what accuracy is claimed?
- Are decisions that produced no order published at all, or is the feed silently filtered to order-generating signals?

### DP225 Tick-to-Trade Latency (Software)

[Contract](bronze/dp225_tick_to_trade_latency_software.fluid.yaml) - bronze - 9 columns before review, 15 after.

- Added tick_to_trade_latency_us and userspace_processing_latency_us: the product is named tick-to-trade but measured only the bypass hop.
- Retyped the microsecond latencies from BIGINT to DECIMAL(12,3): whole microseconds quantise a five-microsecond path beyond use.
- Replaced network_stack_bypass_flag with bypass_technology so the actual transport, not just a yes or no, can be compared.
- Added host_id, software_version and a venue_mic foreign key; thread and core numbers alone cannot say which machine, build or market regressed.
- Made context_switch_count a measure:sum, since event counts are additive across the rows in a window.
- Replaced the stored cpu_utilisation_pct with busy and elapsed cycle counters so utilisation is a ratio metric that reconciles at any level.
- Raised class to confidential with ai controlled and rewrote purpose with a permitted AI use and its boundary.
- Extended retention to P13M so year-on-year capacity trending and post-incident forensics are possible on the software path.

Open questions for the data owner:

- Does the platform TIMESTAMP preserve microsecond resolution, or must the raw TSC counter be carried in its own column?
- Should KERNEL_STACK fallback rows stay in this product, or move to a separate degraded-path feed?

### DP226 FIX Message Log

[Contract](bronze/dp226_fix_message_log.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Rewrote the message_type enum to the MsgType codes actually logged, adding 8 ExecutionReport, F, G, 9 and the session-level messages the draft omitted.
- Renamed timestamp to event_ts and defined it as FIX SendingTime tag 52 so the canonical event-time name and meaning are used.
- Added session_date, message_direction and poss_dup_flag, without which MsgSeqNum cannot be scoped, interpreted or deduplicated.
- Added instrument_id and venue_mic, the dimensions surveillance and TCA need to group and explain messages.
- Corrected raw_message_text: FIX fields are SOH 0x01 delimited, not pipe-delimited, and constrained message_checksum to three digits.
- Replaced the downstream replay_status workflow flag with gateway_latency_us, a real measure the log can actually evidence.
- Restated purpose with one concrete permitted AI use and an explicit boundary against re-identifying clients from raw message text.

Open questions for the data owner:

- Are PossDupFlag resends stored as separate rows, making session and MsgSeqNum non-unique and forcing replay to deduplicate?
- Is raw_message_text kept unmasked for the full seven years, or tokenised once RTS 22 client identifiers have been extracted?

### DP227 ITCH Feed Handler Output

[Contract](bronze/dp227_itch_feed_handler_output.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Rebuilt the message_type enum: the draft listed T, dropped in ITCH 5.0, and omitted A, F, E, C and P, the add, execute and trade messages.
- Price became an attribute and notional_amount was added as the measure, because averaging tick prices is meaningless and VWAP needs a numerator.
- Renamed size to quantity and defined it per message type, so order-add quantities are no longer mistaken for traded volume.
- Added side and venue_order_ref, without which the order book cannot be rebuilt from add, execute, cancel and delete messages.
- Removed mifir from regs: MiFIR transparency and transaction reporting bind the venue and the reporting firm, not a market-data capture.
- Cut retention to P13M because a nanosecond raw capture is an operational log and the venue data licence limits how long it may be held.
- isin became a plain attribute since no product in the index owns isin as its own primary key, so it cannot be a foreign key.
- Defined event_ts as venue event time resolved from exchange_timestamp_ns, and added capture_latency_ns as the capture-versus-venue clock delta.

Open questions for the data owner:

- Are MITCH-based venues normalised to the same ITCH 5.0 message_type letters, or does message_type vary by venue?
- Does the venue data licence permit thirteen-month retention and AI querying, or must rows be aggregated sooner?

### DP228 OUCH Order Output

[Contract](bronze/dp228_ouch_order_output.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the invented time_in_force codes GTL and GTM with the real set IOC, FOK, DAY, GTC, GTD and GTX.
- Added message_type: with sequence_number in the key a row is one message in the order chain, so its kind must be stated.
- limit_price became a nullable attribute, because averaging limit prices is meaningless and the zero sentinel for market orders corrupts aggregates.
- Added notional_amount so submitted exposure and cancel intensity ratios are derivable without re-multiplying price by quantity.
- Replaced the redundant client_order_id with order_token, the fourteen-character OUCH token the venue echoes on every acknowledgement.
- Added algo_id as a foreign key to the algo parameter config, so every order can be attributed to an algorithm under RTS 6.
- Added trading capacity and widened side to carry short-sale flags, which the order record needs for MiFIR and the short-selling regulation.
- Corrected submission_ts to the firm gateway send time and instrument_id to the instrument master key rather than a venue symbol.

Open questions for the data owner:

- Are venue acknowledgements, rejects and fills captured here, or does this product hold outbound instructions only?
- Is order_id the order management system identifier that DP271 owns, or a gateway-local id that needs mapping?

### DP229 FPGA Trading Logic State

[Contract](bronze/dp229_fpga_trading_logic_state.fluid.yaml) - bronze - 8 columns before review, 16 after.

- Added algo_id, venue_mic and instrument_id as foreign keys so a register can be tied to the algorithm, gateway and instrument the kill switch must cut.
- Added value_unit and currency_code: current_value mixed quantities, notionals and rates with no unit, so the values were uninterpretable.
- Added limit_value and limit_breach_flag so the hardware-evaluated threshold and its breach sit on the row the kill switch consumes.
- Added hardware_clock_ns because TIMESTAMP cannot hold the nanosecond precision the description claimed; update_ts is now the microsecond host clock.
- Added bitstream_version for RTS 6 change control and forensics; dropped previous_value as derivable by lag over update_sequence.
- Retention cut from P7Y to P13M: this is hardware telemetry, not a MiFID II order record; order records live in DP226 and DP228.
- Kind changed from feature_store to time_series; variable_category extended with PNL, ORDER_RATE and HEARTBEAT; update_sequence sensitivity set to internal.
- Declared the unique key fpga_instance_id plus update_sequence and rewrote purpose to name the permitted AI use and its boundary.

Open questions for the data owner:

- Is the register list per bitstream version documented so state_variable_id stays stable across releases, and is every write captured or only sampled?
- Is P13M enough, or must writes around a kill-switch trigger be kept for the five-year MiFID II algo record period as incident evidence?

### DP230 Microstructure Flow Toxicity

[Contract](silver/dp230_microstructure_flow_toxicity.fluid.yaml) - silver - 9 columns before review, 16 after.

- bucket_trade_count was measure:count_distinct on a count column, which would count distinct count values; renamed trade_count and made measure:sum.
- Replaced the stored ratio directional_volume_imbalance with abs_directional_volume (measure:sum) so VPIN over any window is a ratio of sums, not an average of ratios.
- Buy and sell volumes changed to DECIMAL(24,6) because bulk volume classification assigns fractional volume; bucket_volume_sum renamed bucket_volume.
- Added bucket_end_ts, bucket_seq and bucket_size_volume: volume buckets have variable duration, and bucket_seq stays unique when one trade fills several buckets.
- Added vpin_window_buckets, vpin_cdf, classification_method and model_version so the rolling VPIN and its toxicity percentile are reproducible and comparable.
- vpin_value changed from measure:avg to measure:max: averaging a rolling probability across instruments is meaningless; worst toxicity in a window is the KPI.
- Removed mifir from regs: an internal toxicity feature is not transaction-reporting or transparency data; mifid-ii kept for algo governance of the routing use.
- instrument_id redefined as the FIRD instrument identifier rather than a venue symbol so the key joins to the instrument base; purpose restated with the AI boundary.

Open questions for the data owner:

- How is bucket_size_volume set (fixed fraction of trailing ADV or fixed shares) and does the bucket clock reset each session or roll continuously?
- Is vpin_cdf computed against a trailing per-instrument distribution (what window) and who owns the 0.9 toxicity threshold used by the quoting rules?

### DP231 Queue Position Model

[Contract](silver/dp231_queue_position_model.fluid.yaml) - silver - 8 columns before review, 16 after.

- Added venue_mic, side, order_price, currency_code and order_remaining_qty: a queue position is meaningless without the venue, side and price level it refers to.
- Replaced queue_depth_at_price (measure:sum) with estimated_volume_ahead (measure:avg) plus volume_ahead_std; adding shares ahead across orders sharing a queue double counts.
- Added level_displayed_volume so relative queue position is a ratio metric, and expected_time_to_fill_ms as the model's time output.
- Dropped fill_probability_estimate: fill probabilities are owned by DP232 at the same order grain; this product now covers queue priority only, per its taxonomy.
- estimated_queue_position changed from measure:avg to attr: an average ordinal rank across orders at different price levels is meaningless.
- Added book_snapshot_ts to tie each estimate to the L3 book state it used (DP216); input_feature_hash given a 32-hex regex.
- Removed mifir from regs: an internal model feature is not transaction-reporting or transparency data.
- Declared the snapshot measures non-additive over model_sample_ts, defined instrument_id as the FIRD identifier and rewrote purpose to state the AI boundary.

Open questions for the data owner:

- DP232 shares the order_id grain: does it consume DP231's volume-ahead estimates or recompute them, creating two sources of queue state?
- What triggers a sample (each L3 event at the level, a timer, or both), and is P7Y needed for per-event samples when DP237 holds the routing decisions?

### DP232 Fill Probability Estimator

[Contract](silver/dp232_fill_probability_estimator.fluid.yaml) - silver - 8 columns before review, 16 after.

- Added venue_mic, order_type, limit_price, currency_code and horizon_ms: a fill probability is meaningless without the venue, order type, price and time window it refers to.
- Made predicted_fill_probability an attribute and added additive expected_fill_quantity so fill rates are quantity-weighted ratio metrics, never sums or plain averages of probabilities.
- Added realised_fill_quantity, backfilled once the horizon has elapsed, so predicted and realised fill rates can be compared for model calibration.
- Dropped confidence_score: for a probabilistic classifier it duplicated the probability and had no defined meaning.
- Renamed order_size to order_quantity (FIX OrderQty) and split the model reference into model_id (fk to the model inventory) and model_version.
- Removed mifir from regs: a routing model output is not transaction-reporting data; MiFID II RTS 6 algorithmic-trading record keeping applies.
- Stated that each row is a re-score of the same order, so quantities must be de-duplicated to the latest prediction per order before summing; added a features JSON of the book inputs used.
- Fixed the instrument_id definition (internal FIRD identifier, not a venue symbol) and defined three KPI metrics for predicted and realised fill rates.

Open questions for the data owner:

- Is horizon_ms fixed per SOR strategy or chosen per order, and can one order have several horizons at one prediction_ts (needing horizon_ms in the key)?
- Which feed backfills realised_fill_quantity (drop copy or OMS audit trail) and with what lag after the horizon elapses?

### DP233 Execution Slippage Report

[Contract](gold/dp233_execution_slippage_report.fluid.yaml) - gold - 10 columns before review, 16 after.

- Fixed the grain: execution_id is a single fill (FIX ExecID), so actual_fill_price became fill_price (LastPx) with fill_quantity and additive fill_value; VWAP is now a ratio metric.
- Replaced the ambiguous expected_fill_price with benchmark_type and benchmark_price: slippage versus arrival mid and versus VWAP are different numbers and must not be mixed.
- Renamed slippage_amount_currency to slippage_amount with an explicit sign convention (positive = worse than benchmark) and added side and currency_code needed to interpret and sum it.
- Dropped stored slippage_pct and implementation_cost_bps: ratios must not be averaged across fills; slippage_bps is now a derived metric over additive amounts.
- Added venue_mic, algo_id and portfolio_id so slippage can be attributed by venue, algorithm and portfolio, which is the purpose of the report.
- Renamed execution_timestamp to execution_ts and made it required; as_of_date is defined as the trade date of the fill so daily and monthly totals are natural.
- Removed mifir from regs (TCA is best-execution evidence under MiFID II Art. 27, not transaction reporting) and set retention to the P7Y record-keeping convention.

Open questions for the data owner:

- Is one benchmark per fill sufficient, or should several benchmark_type rows per execution be kept (which would add benchmark_type to the key)?
- Should FIX LastLiquidityInd (liquidity added or removed) be carried per fill so spread capture can be separated from market impact?

### DP234 DMA Access Audit Log

[Contract](bronze/dp234_dma_access_audit_log.fluid.yaml) - bronze - 9 columns before review, 16 after.

- Replaced the check_type values with the MiFID II RTS 6 pre-trade controls a DEA provider must apply (price collar, max order value and volume, message rate, credit and position limits).
- Fixed the grain contradiction: check_passed now records the result of this control and enforcement_action the final outcome of the order message; breach_detected_flag was a duplicate and was dropped.
- Split trader_client_id into counterparty_id (fk to the Counterparty Master, the DMA client) and a pseudonymised trader_id kept as pii, so events can be attributed correctly.
- Added instrument_id, venue_mic, side and currency_code: a risk-check audit that cannot say what was ordered where is useless for incident investigation.
- Replaced limit_breach_amount_currency with checked_value and threshold_value in the unit of the control, and added order_value as the only additive measure.
- Added check_sequence so per-order metrics count each order message once, and defined value-based KPIs (submitted, rejected and overridden notional, reject rate).
- Removed mifir from regs: DMA pre-trade control records are governed by MiFID II RTS 6 Articles 15 and 20, not by MiFIR transaction reporting.

Open questions for the data owner:

- Does the gateway stop at the first failed control or evaluate every control and record each failure for the same order message?
- Are sponsored access clients in scope alongside DMA clients, and is kill-switch activation logged here or in a separate stream?

### DP235 Cross-Connect Latency Monitor

[Contract](bronze/dp235_cross_connect_latency_monitor.fluid.yaml) - bronze - 8 columns before review, 16 after.

- Dropped link_quality_percentile, a derived rank with no stated baseline; added baseline_latency_ns and a signed latency_delta_ns so drift is explicit and auditable.
- Added colocation_site_code, media_type and fiber_length_m so latency can be grouped by facility and normalised by path length (about 5 ns per metre of fibre).
- Added an optional venue_mic fk to DP023 for cross-connects that terminate at an exchange handoff, linking physical latency to the venue it serves.
- Added measurement_method, sample_count, optical_power_dbm and link_state: a latency sample is only interpretable with its method, sample size and link health.
- Replaced carrier_name with colocation_site_code; cross-connects inside a facility are provided by the site operator, and the site is the grouping consumers need.
- Rewrote purpose to state the permitted AI use (explain drift, rank links) and its boundary (no automated failover or route changes).
- Added four KPI metrics: minimum one-way latency on UP links, anomalous and total sample counts, and the anomaly share ratio.

Open questions for the data owner:

- Is latency_ns always one-way from hardware timestamps, or is a halved loopback round trip mixed in? Probes must populate measurement_method consistently.
- Who re-baselines baseline_latency_ns after a re-patch or media change: is it taken from the new acceptance test automatically or set by hand?

### DP236 Microwave Link Status

[Contract](bronze/dp236_microwave_link_status.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Replaced link_uptime_pct with window_seconds and unavailable_seconds measures; availability is now a derived KPI instead of an averaged percentage.
- Renamed latency_ms to one_way_latency_us and retyped DOUBLE fields to DECIMAL: microwave paths are compared at microsecond resolution.
- Added path_length_km and frequency_ghz so latency can be checked against 3.34 us per km (speed of light in air) and rain fade explained by band.
- Added modulation_scheme (adaptive modulation state) and failover_active so routing can see capacity step-downs and whether traffic is already on fibre.
- Renamed signal_strength_dbm to received_signal_level_dbm with min aggregation (deepest fade); jitter aggregation set to max, the worst case a router cares about.
- Promoted source_location and destination_location from attr to dim and marked them confidential: microwave site geography is a competitive secret.
- Extended retention from P90D to P13M so a full seasonal weather cycle is available for rain-fade planning; rewrote purpose with the AI boundary.
- Added DUCTING to weather_condition and four KPI metrics: total window and unavailable seconds, availability_pct and average RF latency on healthy links.

Open questions for the data owner:

- Is one_way_latency_us measured end-to-end across all hops with GPS-disciplined clocks, or derived from a single hop's radio round trip?
- When failover_active is true, does one_way_latency_us report the fibre backup path or the last RF reading? Routing needs the path actually serving traffic.

### DP237 Smart Order Routing (SOR) Tree

[Contract](silver/dp237_smart_order_routing_sor_tree.fluid.yaml) - silver - 12 columns before review, 16 after.

- Made decision_ts a TIMESTAMP (it was a DATE named as a timestamp) and dropped execution_start_ts, which duplicated it; the time column is now the actual routing decision instant.
- Changed parent_qty from measure:sum to attr: it repeats on every child row, so summing across children multiplied the parent quantity by the number of children.
- Replaced avg_fill_price (measure:avg averages VWAPs without volume weighting) with filled_notional plus currency_code and a routed_vwap ratio metric.
- Made venue_mic an fk to DP023 and currency_code an fk to DP021; instrument_id now references the FIRD instrument_id rather than a venue-native symbol.
- Added venue_category, routing_reason and algo_id so consumers can explain why a slice went to a venue, the core question a routing tree exists to answer.
- Added child_status (FIX OrdStatus terms) and reference_mid_price (decision-time mid) so the TCA engine can compute fill rates and arrival slippage per child.
- Renamed qty_filled to filled_qty for naming consistency and dropped execution_end_ts: lifecycle timestamps live in the order audit trail (DP271).
- Added SELL_SHORT to side and four KPI metrics: dark_routed_quantity, dark_routed_share, fill_rate and routed_vwap.

Open questions for the data owner:

- Are re-routed slices (cancel and replace to a new venue) new child_order_id rows or updates in place? The tree must keep the full path for the RTS 6 record.
- Is reference_mid_price taken from the primary market or the consolidated European best bid and offer at decision_ts?

### DP238 Order Book Imbalance

[Contract](silver/dp238_order_book_imbalance.fluid.yaml) - silver - 12 columns before review, 16 after.

- Redefined imbalance_ratio as the standard order imbalance (bid minus ask over bid plus ask, range -1..1) instead of an unbounded bid/ask quotient that fails when the ask side is empty.
- Made isin a plain attribute: no product in the index owns isin as its key, so the fk pointed at nothing.
- Best bid and ask prices are per-snapshot attributes, not averaged measures; mid_price dropped because it is trivially derived from them.
- Replaced the malformed spread_pct (open-ended range) with spread_bps, the market-convention quoted spread in basis points of mid.
- Added currency_code (fk to the Currency Master), trading_phase and depth_levels so prices carry a currency and auction-phase rows can be excluded.
- Split the ambiguous level-1 cumulative volumes into touch quantities and cumulative depth over depth_levels, all declared non-additive across time.
- Removed mifir: a derived signal carries no transparency or transaction-reporting obligation; MiFID II RTS 6 record-keeping and RTS 25 still apply.
- Downgraded licensed market-data fields to internal and kept only the proprietary imbalance signal confidential.

Open questions for the data owner:

- Is more than one depth_levels configuration published for the same venue and instrument? If so depth_levels must join the primary key.
- Are snapshots emitted on every book update or sampled on a fixed clock? This decides whether averages of imbalance_ratio need time-weighting.

### DP239 Liquidity Sweep Alert

[Contract](silver/dp239_liquidity_sweep_alert.fluid.yaml) - silver - 11 columns before review, 16 after.

- Added currency_code (fk to the Currency Master) because total_sweep_value was a monetary amount with no currency.
- Replaced the vague aggression_score with qty_beyond_touch, a summable numerator, and defined aggression_ratio as a quantity-weighted metric over sweep_quantity.
- Dropped the isin fk: no product owns isin as its key, and instrument_id already resolves to the ISIN through the Financial Instrument Base.
- Added sweep_end_ts, levels_consumed, severity and flow_class so a sweep can be timed, sized and triaged as an institutional-flow indicator.
- Added model_id (fk to the Model Governance Policy Map) so every alert is traceable to the detection model version that raised it.
- Replaced mifir with mar: sweep detection serves MAR Article 16 surveillance and MiFID II RTS 6 controls, not MiFIR reporting.
- Widened market_impact_bps to DECIMAL(12,6) and defined it as the signed mid-price move in the direction of the sweep.

Open questions for the data owner:

- What minimum quantity, level count or venue count qualifies a burst of fills as a sweep, and does the threshold vary by instrument liquidity tier?
- Is market_impact_bps measured at the mid at sweep_end_ts or at a fixed horizon after it, for example one second?

### DP240 Volatility Spike Alert

[Contract](silver/dp240_volatility_spike_alert.fluid.yaml) - silver - 10 columns before review, 15 after.

- Renamed the ambiguous volatility_measure to realised_vol_annualised, a decimal fraction, and made it a max measure: a volatility level is never summed or averaged across instruments.
- Added baseline_vol_annualised and breach_multiple so a spike can be explained against its normal level and ranked across instruments with different thresholds.
- price_change_pct is a signed move over the window and is now an attribute; averaging signed moves across alerts cancels rises against falls.
- Dropped the isin fk (no product owns isin as a key) and pointed instrument_id at the Financial Instrument Base and venue_mic at the Exchange Directory.
- Added halt_id (fk to Trading Halt / Circuit Breaker), cleared_ts, severity and model_id so each alert links to the halt it caused, its resolution and its detection model.
- Added CANCEL_ORDERS to circuit_breaker_action, the kill functionality MiFID II RTS 6 Article 12 requires, and removed mifir, which imposes no obligation on internal alerts.
- Sharpened the purpose to the RTS 6 control use and its AI boundary: explain and rank alerts, never issue, cancel or override orders.

Open questions for the data owner:

- Is realised volatility computed from consolidated-tape trade returns or venue mid-price returns, and at what sampling interval within lookback_window_sec?
- When an alert escalates, for example THROTTLE then HALT, is a new alert_id raised or the existing row updated? The pk includes event_ts and allows either.

### DP241 CDM TradableProduct

[Contract](bronze/dp241_cdm_tradableproduct.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the unowned fk floating_index_code with rate_code (fk to the Interest Rate Master DP020) so the floating index resolves to a real reference product.
- Split maturity_tenor, which mixed tenor strings and dates, into tenor_code with a regex; dropped initial_fixing_ts and coupon_type as trade- or leg-level attributes, not product-level ones.
- Added upi (fk DP466), product_qualifier, payment_frequency, day_count_fraction, settlement_type and clearing_obligation_flag so booking and reporting can classify the product directly.
- Renamed base_currency and term_currency to currency_code (fk DP021) and counter_currency_code; asset_class now uses the CDM AssetClassEnum members instead of IR/FX shorthand.
- Replaced free-text notional_schedule with a notional_schedule_type enum; product_type_code now lists OTC product families only, since listed futures are not CDM tradable products here.
- Class lowered from confidential to internal because a standard product definition carries no trade economics; isda-simm replaced by emir in regs since the product shelf is not SIMM data.
- Freshness tightened from P7D to P1D so a newly approved product is bookable on the next business day.

Open questions for the data owner:

- Is one product_id issued per bookable template (currency, index, tenor) or per ISDA taxonomy leaf, and who approves new rows?
- Where is the history of superseded definitions kept, given pk product_id holds only the current version?

### DP242 CDM TradeLot

[Contract](bronze/dp242_cdm_tradelot.fluid.yaml) - bronze - 12 columns before review, 16 after.

- counterparty_id identifies a legal entity, not a person, so its sensitivity moved from pii to confidential and ai from restricted to controlled.
- price changed from measure:avg to attr: averaging lot prices across products and units is meaningless, so weighted averages must be derived from notional_amount over quantity.
- trade_value replaced by notional_amount with currency_code (fk DP021); quantity_unit now follows the CDM UnitType (currency, financial or capacity unit) instead of an invented enum.
- settlement_type dropped because it is defined on the product and NET_CASH is not a CDM value; added price_type (CDM PriceTypeEnum) and price_unit so a rate is never read as an asset price.
- Added product_id (fk DP241) and legal_entity_id (fk DP001) so each lot resolves to its product and booking entity; counterparty_side became booking_entity_role (CDM BuyerSeller/PayerReceiver).
- Replaced the unowned netting_set_id fk with cleared_flag and csa_id (fk to the CSA master DP042), which is what margin and netting engines actually key on.
- Regs: isda-simm removed because lots are valuation inputs, not SIMM outputs; emir added for the notional, price and cleared fields it reports.

Open questions for the data owner:

- After a partial termination is the lot restated in place (current state) or is a new lot_id issued, which decides whether notional sums are point-in-time?
- For multi-leg products such as cross-currency swaps, does the row hold the first leg only or is there one row per leg sharing lot_id?

### DP243 CDM EventModel (Execution)

[Contract](silver/dp243_cdm_eventmodel_execution.fluid.yaml) - silver - 12 columns before review, 16 after.

- event_type enum (AMENDMENT, NOVATION, TERMINATION, EXERCISE) is out of scope for an execution model; replaced by event_qualifier (EXECUTION, CONTRACT_FORMATION) plus action (CDM ActionEnum).
- event_status replaced by position_status using the CDM PositionStatusEnum (CANCELLED, CLOSED, EXECUTED, FORMED, SETTLED); PENDING and REJECTED are not CDM states.
- execution_type enum corrected to the CDM ExecutionTypeEnum (ELECTRONIC, OFF_FACILITY); VOICE and ELECTRONIC_WITH_VOICE are not members.
- Time column changed to event_ts (execution timestamp); event_effective_date and event_effective_ts were merged into it and trade_date kept as the business date.
- booking_entity_id renamed legal_entity_id (fk DP001); counterparty_id sensitivity corrected from pii to confidential; execution_venue_mic renamed venue_mic as fk to DP023.
- Added product_id (fk DP241), price and uti (fk DP465); gross_trade_value renamed notional_amount with currency_code (fk DP021) and made required.
- pricing_method dropped as an invented enum with no CDM counterpart; isda-simm removed from regs (execution events are not SIMM data) and emir added.
- ai lowered from restricted to controlled: no pii remains after the counterparty fix, and the purpose now names the permitted use and its boundary.

Open questions for the data owner:

- Are corrections republished under the same event_id with action CORRECT, or issued a new event_id linked to the original?
- Does the stream emit a CONTRACT_FORMATION event for every execution or only for confirmed trades, so that qualifier filters are stable?

### DP244 CDM EventModel (Allocation)

[Contract](silver/dp244_cdm_eventmodel_allocation.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed sub_account_id to account_id and added counterparty_id: no product owned sub_account_id, and settlement needs the fund legal party of each allocated trade.
- allocation_price changed from measure:avg to attr and allocated_amount added as measure:sum so a quantity-weighted VWAP metric can be derived instead of averaging prices.
- Time column changed from settlement_date to event_ts: an event model is positioned by the allocation event time, while settlement_date can move on fails.
- Added allocated_trade_id (CDM child trade), trade_side and affirmation_status; dropped broker_id, which is an attribute of the block trade in DP243, not of each leg.
- Latency raised from daily to intraday: CSDR settlement discipline requires same-day written allocation and confirmation for professional clients.
- Added csdr to regs; four KPI metrics, a unique key on allocated_trade_id and a sum-of-legs reconciliation rule against the block quantity.

Open questions for the data owner:

- Is allocation_price always the block average price on every leg, or can the middle office apply price-differentiated allocations per leg?
- Does a re-allocation cancel the original allocation_id and create new legs, or are existing rows mutated in place?

### DP245 CDM Smart Contract Reset

[Contract](gold/dp245_cdm_smart_contract_reset.fluid.yaml) - gold - 12 columns before review, 16 after.

- Removed isda-simm from regs, an initial-margin model unrelated to rate resets, and added eu-bmr, which governs the benchmarks the resets observe.
- rate_fixing_source enum contained LIBOR, which has ceased publication; replaced by floating_rate_index with live benchmarks plus an index_tenor dimension.
- reset_type enum replaced: AMORTISATION and BARRIER_OBSERVATION are not rate resets and FIXING duplicated FLOATING_RATE; now SCHEDULED, CORRECTION, FALLBACK.
- Added notional_amount, calculated_payment_amount and currency_code so the ledger effect of a reset can be explained; old_rate_pct dropped to stay within 16 columns.
- Added trade_id fk to the CDM execution event so each smart contract maps to the booked trade; new_rate_pct renamed reset_rate_pct.
- Four KPI metrics added, notional declared non-additive across reset dates, and a fixing accuracy rule against the published index.

Open questions for the data owner:

- Is calculated_payment_amount the full period cash flow or the incremental accrual since the previous reset, and is the sign from the bank's perspective?
- Is the Tokenovate ledger the golden source for the reset, or does the booking system remain authoritative when the two disagree?

### DP246 Option Implied Volatility (IV)

[Contract](silver/dp246_option_implied_volatility_iv.fluid.yaml) - silver - 11 columns before review, 16 after.

- option_type added to pk: a call and a put at the same strike and expiry are distinct surface points, so the original key did not identify a row.
- Removed mifid-ii and mifir: a volatility surface is a valuation input, not conduct or transaction-reporting data; regs are now ifrs-13 and frtb.
- Added currency_code, forward_price, option_mid_price and option_delta so each IV point can be reproduced from its inputs and skew read by delta.
- quote_venue_mic renamed venue_mic and made an fk to the MIC directory; model_id fk added to tag the inversion model for model-risk traceability.
- implied_vol_pct range fixed to 0..1000 (the open-ended range was invalid) and the three IV measures declared non-additive snapshots over valuation_ts.
- Purpose rewritten with a concrete boundary: analytics and risk explain only, never an executable quote; data_quality_flag made mandatory.

Open questions for the data owner:

- When the same option is quoted on several venues, is only the primary listing venue loaded, or must venue_mic join the key?
- Is the forward built from the desk discount curve and dividend estimates, or taken from the listed futures price where one exists?

### DP247 Greeks (Delta, Gamma, Vega)

[Contract](silver/dp247_greeks_delta_gamma_vega.fluid.yaml) - silver - 12 columns before review, 16 after.

- Re-expressed the five Greeks as monetary sensitivities in currency_code with DECIMAL(24,6), since per-unit DECIMAL(12,8) Greeks cannot be aggregated and FRTB wants reporting-currency sensitivities.
- Changed the five Greeks from measure:avg to measure:sum and declared them non-additive over reporting_date, since sensitivities add across positions at one snapshot but never across dates.
- Added instrument_id and book_id so consumers can resolve the contract terms and aggregate to desk level; without them the Greeks cannot be netted or explained.
- Added risk_factor_class to make the netting dimension explicit and to map each row onto the FRTB sensitivities-based risk classes.
- Replaced the free-text pricing_model attribute with a required model_id foreign key to the model inventory, so every sensitivity is traceable to a validated pricing model.
- Added calculation_ts because BCBS 239 lineage, restatement and margin dispute handling all need the moment the sensitivity was struck.
- Raised retention from P7Y to P10Y since these sensitivities feed Basel III and FRTB capital calculations, which carry the longer regulatory retention.
- Added four KPI metrics (net delta, net gamma, net vega and a convexity ratio) because the spec defined no metrics at all despite being a pure measures product.

Open questions for the data owner:

- Are delta and gamma quoted per 1 percent underlying move or per unit of underlying, and is that convention identical across asset classes?
- Should cross-gamma, vanna and volga for exotic books live here, or in a separate FRTB sensitivities product?

### DP248 Swap Curve Construction

[Contract](silver/dp248_swap_curve_construction.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the curve_type enum, which mixed curve roles with index names and included ceased LIBOR and the invented PLUS_OIS, with DISCOUNT|PROJECTION plus a rate_code fk to the Interest Rate Master.
- The eight-value tenor_code enum could not hold 2Y, 7Y, 15Y or 30Y pillars; replaced by a regex accepting ON, TN, SN and nD, nW, nM, nY tenors.
- par_rate_pct kept as the only avg measure, declared non-additive over curve_date (latest curve); discount_factor became an attribute because averaging discount factors across pillars is meaningless.
- Added forward_rate_pct, day_count_convention, par_rate_change_bps and calibration_instrument_type so projection curves, rate conventions and pillar provenance can be read and explained.
- Replaced the vague data_quality_score with repricing_error_bps, the standard curve fit-quality check, and the source_instruments array with the calibration_instrument_type dimension.
- Added LOG_LINEAR, the most common discount-factor interpolation, to curve_interpolation_method.
- Removed mifid-ii and isda-simm from regs because neither governs curve construction; the curves serve IFRS 9 fair-value measurement and Basel III market-risk capital.
- Purpose now names the permitted AI use (read and explain official curves) and its boundary (no construction, override or publication of curves).

Open questions for the data owner:

- Is only the official end-of-day close stored, or are intraday and preliminary builds kept too (which would need a snapshot label in the key)?
- Which CSA collateral currencies need dedicated discount curves, and is the cross-currency basis curve in scope here or a separate product?

### DP249 CDS Spread Matrix

[Contract](silver/dp249_cds_spread_matrix.fluid.yaml) - silver - 12 columns before review, 16 after.

- Added seniority_tier and currency_code to the key: senior and subordinated quotes, and EUR versus USD quotes, exist for the same entity and maturity, so the old key was not unique.
- Renamed curve_point_label to tenor_code as a required regex-validated dimension, since consumers ask for the 5Y or 10Y point, and added doc_clause (ISDA restructuring clause).
- Replaced implied_recovery_pct with recovery_rate_pct, the ISDA standard model recovery assumption, and added upfront_pct and standard_coupon_bps because CDS trade on upfront plus fixed coupon.
- reference_entity_name sensitivity changed from confidential to none: reference entities are public companies and sovereigns, not persons.
- Added lei as an fk to the LEI Directory so the reference entity joins to issuer, rating and counterparty data; dropped quote_source_id, whose content quote_quality already conveys.
- quote_quality value HALT replaced (CDS quotes do not halt) by EXECUTABLE, INDICATIVE, COMPOSITE and STALE, the states a vendor feed actually reports.
- Spreads stay avg measures but are declared non-additive over quote_ts (latest quote) with 5Y, 10Y, curve slope and bid-ask width KPIs; spreads are never summed.
- Removed mifid-ii and emir from regs (quotes are neither transaction reports nor conduct data); added basel-iii and ifrs-9 because spreads feed CVA capital and fair value.

Open questions for the data owner:

- Are conventional spreads computed in-house with the ISDA standard model from upfront quotes, or taken as quoted by the vendor, and with which recovery input?
- Is LEI coverage complete for all reference entities, including sovereigns and private issuers, so that lei can become mandatory?

### DP250 EOD Valuation (Mark-to-Market)

[Contract](silver/dp250_eod_valuation_mark_to_market.fluid.yaml) - silver - 12 columns before review, 16 after.

- market_price changed from measure:avg to an attribute: averaging prices across positions is meaningless; it is the per-unit official mark, dirty for bonds.
- Added legal_entity_id and book_id so values can be grouped, netted and posted to the ledger, and typed instrument_id as an fk to the Financial Instrument Base.
- position_quantity and accrued_interest_amount became snapshot measures summed across positions at one date; every stock measure is declared non-additive over valuation_date.
- Added mtm_value_base_ccy for cross-currency totals and daily_price_pnl_amount as the additive day-on-day price P&L; dropped previous_close_price, which it supersedes.
- Added valuation_status (OFFICIAL, PRELIMINARY, RESTATED) so consumers can exclude preliminary marks and track restatements.
- valuation_methodology enum replaced by IFRS 13 style methods QUOTED_MARKET, EVALUATED_PRICE, BROKER_QUOTE, MODEL and NAV; BENCHMARK was not a valuation method.
- Removed mifid-ii from regs (marks are not conduct data) and added emir, whose Article 11 requires daily mark-to-market of outstanding OTC derivatives.
- Purpose now states the permitted AI use (explain marks and moves) and its boundary (never set, adjust or restate a mark).

Open questions for the data owner:

- Which model inventory identifier priced each MODEL-marked position, and should it be added as a foreign key for IFRS 13 and prudent valuation audit?
- Is the reporting currency for mtm_value_base_ccy the entity's functional currency or group EUR, and which official FX fixing is used?

### DP251 Corporate Action Announcement

[Contract](bronze/dp251_corporate_action_announcement.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Replaced invented event and status enums with ISO 15022 code lists: CAEV event type (regex, e.g. DVCA, SPLF, MRGR) and :23G: message function NEWM|REPL|CANC|WITH|ADDB|REPE|RMDR.
- amount_per_unit was measure:sum; a per-unit dividend rate cannot be summed, so it is now the attribute gross_rate_per_unit expressed in currency_code.
- Added action_id (:20C::CORP// event reference), mandatory_voluntary_indicator (MAND|VOLU|CHOS), custody_account_id and response_deadline_date so events can be linked, versioned and chased.
- Added eligible_balance_quantity (:93B::ELIG//) as the only measure, declared non-additive across time, with three balance KPIs for the corporate actions desk.
- Time column changed from announcement_date to received_ts so REPL and CANC messages order correctly; announcement_date and record_date dropped to stay within 16 columns.
- settlement_date dropped: the notification carries payment and deadline dates, settlement is confirmed later in MT566, so the column had no source field.
- Event terms and dates are public issuer information, so their sensitivity is none; only the safekeeping account and eligible balance remain confidential.
- Removed mifid-ii from regs (not conduct data) and added srd-ii, the regulation that mandates intermediary corporate event notifications; ex_date made optional as :98A::XDTE// is.

Open questions for the data owner:

- For CHOS events with several options, which option's rate and ratio populate gross_rate_per_unit and the ratio columns: the default option or the first?
- Are MT564 messages with :97A::SAFE//GENR (all accounts) received, and if so what custody_account_id value is stored?

### DP252 Corporate Action Election

[Contract](bronze/dp252_corporate_action_election.fluid.yaml) - bronze - 11 columns before review, 16 after.

- pk extended with custody_account_id and option_number: an instructing party can split one event across options and accounts, so action_id plus party did not identify a row.
- Time column changed from election_deadline_date (an attribute of the event) to instructed_ts, the moment the instruction was sent; the deadline is kept as response_deadline_date.
- isin (no product owns that key) renamed to instrument_id with an fk to the FIRD instrument base; corporate_action_type now uses ISO 15022 CAEV codes instead of an invented enum.
- election_code replaced by the MT565 option identifiers: option_number (:13A::CAON//) and option_type (:22F::CAOP// codes such as CASH, SECU, NOAC).
- settlement_amount mixed cash and units in one summed column; replaced by instructed_quantity (:36B::QINS//) in units of the underlying, with four election KPIs.
- Added instruction_status, status_reason_code and status_ts from the custodian's MT567 status advice so rejections and pending acknowledgements are visible before the deadline.
- Removed sepa and mifid-ii from regs (payments and conduct rules do not govern elections) and added srd-ii; settlement_date and custodian_case_reference dropped as they have no MT565 source.
- Latency raised from daily to intraday because instructions and custodian statuses are deadline-critical within the day.

Open questions for the data owner:

- Are elections for the bank's own positions and for client accounts both routed through this product, or only the portfolio-management flow?
- Where is the eligible balance for coverage checks sourced: the DP251 eligible balance or the custody holding statement (DP317) at record date?

### DP253 Intraday Position Blotter

[Contract](silver/dp253_intraday_position_blotter.fluid.yaml) - silver - 12 columns before review, 16 after.

- current_price was measure:avg; averaging prices across positions is meaningless, so it is now a per-unit attribute, as is average_entry_price.
- quantity, mtm_pnl, notional_exposure and accumulated_fees are snapshots at as_of_time: declared non-additive across time, and quantity became signed DECIMAL net_quantity so longs and shorts net.
- Added realized_pnl so day P&L (unrealised plus realised minus fees) is derivable; four desk P&L metrics defined.
- isin (no product owns that key) renamed to instrument_id with an fk to the FIRD instrument base; added book_id and ISO 10962 cfi_category to group and net positions.
- Added last_trade_ts for staleness checks and FLAT to the side enum, since a flattened position must remain visible at zero quantity.
- Removed mifid-ii from regs (a desk blotter is internal risk data, not conduct or transaction reporting); retention cut from P7Y to P1Y as intraday snapshots are operational logs.
- Market prices are public data, so current_price sensitivity is none; P&L, quantities and notional stay confidential.
- Upstream lineage set to the drop copy execution feed (DP254) and L1 order book (DP214) that supply fills and marks.

Open questions for the data owner:

- Are monetary columns held in the instrument's trading currency or converted to the desk's base currency, and which FX rate snapshot is used?
- What is the snapshot cadence of as_of_time: event-driven per fill, or fixed intervals such as every minute?

### DP254 Drop Copy Feed

[Contract](bronze/dp254_drop_copy_feed.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced measure:avg execution_price with an attribute plus a volume-weighted price ratio metric, because averaging fill prices across executions is meaningless.
- Added exec_type and exec_ref_id (FIX 150/19) so fills can be separated from acknowledgements, busts and corrections before quantities are summed.
- Added venue_mic (fk to the Exchange Directory) and transact_time (FIX 60), because the venue and the true execution time were missing from a multi-venue feed.
- Made isin an attribute and added instrument_id as fk to the FIRD base, because no product owns isin as its key.
- Kept clearing_member_id as an attribute (no product owns that key) and dropped broker_identifier, which a venue drop copy does not populate.
- Renamed account_code to canonical account_id, quantity to last_quantity (FIX LastQty) and widened side with SELL_SHORT and SELL_SHORT_EXEMPT for short-sale flagging.
- Removed csdr from regs: the feed is pre-settlement execution data; the MiFID II RTS 6 post-trade reconciliation control is the applicable obligation.
- Added four KPI metrics: executed notional, executed quantity, VWAP of fills and busted quantity, all filtered on exec_type.

Open questions for the data owner:

- Does the drop copy carry order acks and cancels (exec_type NEW, CANCELED) or trade reports only? This decides whether order-state reconciliation is possible.
- Are broker or DEA-provider drop copies in scope besides venue sessions? If so an executing broker_id (fk to the Intermediary Broker Master) is needed.

### DP255 Best Execution Policy Record

[Contract](bronze/dp255_best_execution_policy_record.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Removed approved_counterparty_count: a count_distinct measure on a stored count is meaningless and the policy table has no additive quantities, so metrics are intentionally empty.
- Replaced the five-value asset_class with instrument_class using the MiFID II RTS 28 Annex I classes, because best-execution policies are defined per class of financial instrument.
- Added client_category (RETAIL, PROFESSIONAL, ELIGIBLE_COUNTERPARTY): MiFID II Art. 27 makes total consideration decisive for retail clients, so rules differ by category.
- Made venue_mic an fk to the Exchange Directory and added eligible_venue_mics, because a routing rule names a set of permitted venues rather than one primary venue.
- Replaced selection_criteria with execution_method and an ordered execution_factor_priority list of the Art. 27 factors (price, costs, speed, likelihood, size, nature).
- Replaced min_order_notional_eur and min_order_size_shares with min/max notional bounds plus a currency_code fk, so rules are not hard-wired to EUR and block routing is expressible.
- Added outside_venue_execution_allowed, approval_date and next_review_date and dropped last_modified_date: Art. 27(5) consent for off-venue execution and the annual review must be evidenced.

Open questions for the data owner:

- Is policy_id a single routing rule or the whole policy document? If the document, the key must add instrument_class and client_category to stay unique.
- Are US equity (Reg NMS) routing rules held here under the same client categories, or in a separate US policy register?

### DP256 Trading Halt / Circuit Breaker

[Contract](bronze/dp256_trading_halt_circuit_breaker.fluid.yaml) - bronze - 11 columns before review, 15 after.

- Added halt_end_ts, halt_status and an actual halt_duration_seconds measure, because the input held only the expected resumption and gave no way to know a halt had ended.
- Made venue_mic an fk to the Exchange Directory and replaced the unowned isin fk with an optional instrument_id fk plus isin attribute, both null for market-wide halts.
- Added market_wide_indicator and dropped the vague orderly_market_indicator, since market-wide circuit breakers carry no instrument and need venue-level algo suspension.
- Re-cut halt_type as the venue mechanism and halt_reason_code as the cause, removing the overlap between the two enums (NEWS_PENDING and REGULATORY appeared in both).
- Added price_deviation_pct so MiFID II Art. 48(5) circuit-breaker triggers can be explained and calibrated per venue.
- Turned notification_source into an enum, renamed affected_order_book_segment to market_segment_code and dropped halt_duration_minutes in favour of the actual duration.
- Added three KPI metrics for total and volatility-driven halted time.

Open questions for the data owner:

- Is halt_id derived from a venue message reference or minted by the capture layer? Venue references differ per exchange and may repeat across days.
- Are auction call extensions (price monitoring extensions) in scope as AUCTION_EXTENSION halts, or only interruptions of continuous trading?

### DP257 Short Interest Report

[Contract](silver/dp257_short_interest_report.fluid.yaml) - silver - 11 columns before review, 16 after.

- Replaced the stored ratio short_position_pct_outstanding with shares_outstanding and free_float_shares measures so short interest is computed as a ratio metric, not averaged.
- Renamed short_position_notional_eur to short_market_value_eur (equity shorts carry market value, not notional) and added closing_price in the instrument currency.
- Added instrument_id, venue_mic and currency_code as foreign keys to the equity master, exchange directory and currency master; primary_exchange_mic renamed to venue_mic.
- Replaced largest_short_position_pct with largest_short_position_shares (max) so concentration is derivable; unique_short_holders_count became short_holder_count with sum semantics.
- Added average_daily_volume_30d so days_to_cover is computable; squeeze_probability_score changed from avg to max and linked to model_id in the model inventory.
- Replaced mifid-ii and mifir with the Short Selling Regulation and MAR, which govern net short position reporting and squeeze surveillance.
- Declared every position, count and value measure non-additive across reporting_date (daily snapshots) and added four KPI metrics.

Open questions for the data owner:

- Does the report cover only positions financed through the bank's prime brokerage, or is it merged with SSR net short positions published by NCAs?
- Which source supplies free_float_shares (index provider or issuer filings) and how often is it refreshed?

### DP258 Indications of Interest (IOI)

[Contract](bronze/dp258_indications_of_interest_ioi.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added ioi_transaction_type (FIX IOITransType N/C/R) and ioi_ref_id so cancels and replaces can be resolved and advertised quantity is not double counted.
- Replaced the non-standard price_low and price_high pair with a single indicative_price (FIX Price, tag 44) and added currency_code as a foreign key to the currency master.
- Renamed quantity_advertised to ioi_quantity as an additive measure and added ioi_quantity_band for the FIX S/M/L/U relative sizes used when no number is disclosed.
- Replaced the vague dark_pool_operator_id with broker_id (intermediary broker master) and made venue_mic the identifier of the broadcasting dark pool or MTF.
- Made isin a plain dimension and added instrument_id as the foreign key, since no product owns isin as its sole key.
- Added natural_flag (FIX IOINaturalFlag) and actionable_flag, and dropped liquidity_score, a derived score that does not belong in a bronze source stream.
- Dropped min_executable_quantity, an order attribute not carried on FIX IOI messages, and added MAR to regs for information leakage surveillance.
- Added four KPI metrics over new IOIs: advertised, natural and actionable quantity plus the natural share.

Open questions for the data owner:

- Does the stream carry the bank's own outbound IOIs as well as inbound ones from venues and brokers? If both, a direction flag is needed.
- Are actionable IOIs also published in the quote stream for MiFIR pre-trade transparency, or is this product the record of them?

### DP259 Request for Quote (RFQ)

[Contract](bronze/dp259_request_for_quote_rfq.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced initiating_counterparty_id, which no product owns, with desk_id for the requesting desk and an optional order_id foreign key to the OMS audit trail.
- Made isin optional and a plain dimension, adding instrument_id as the foreign key, since bespoke structured products have no ISIN and no product owns isin alone.
- Changed quantity to DECIMAL(24,6) and replaced the quantity_unit values BASIS_POINTS and PIECES, which are not size units, with NOMINAL, CONTRACTS and UNITS.
- target_dealer_count was count_distinct on a stored count; it is now an avg measure so dealers in competition per RFQ can be reported for best execution.
- Added quote_type (FIX QuoteType 537), settlement_date (FIX SettlDate 64) and a TWO_WAY side for requests that do not disclose direction.
- Renamed execution_currency to currency_code with a foreign key to the currency master, and venue_code to venue_mic with a foreign key to the exchange directory.
- Added four KPI metrics: nominal requested, tradeable nominal, tradeable share and average dealers per RFQ.

Open questions for the data owner:

- Which product records the RFQ outcome (traded, expired, cancelled) needed for hit-rate metrics: DP260 or the trade capture product?
- Does the stream also carry inbound client RFQs where the bank is the dealer, or only outbound requests raised by the bank's desks?

### DP260 Dealer Quote Response

[Contract](bronze/dp260_dealer_quote_response.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the mixed FIRM|INDICATIVE|WITHDRAWN status with quote_type (FIX QuoteType 537) and a lifecycle quote_status that records PASS, TRADED and TRADED_AWAY outcomes.
- bid_price and ask_price made optional because one-way RFQs are quoted on one side only and PASS responses carry no price.
- bid_price now aggregates as max and ask_price as min so the semantic layer returns best bid and best offer across dealers instead of a meaningless average price.
- Added rfq_side (BUY|SELL|TWO_WAY) so the competitive side of each quote is known without joining the RFQ product.
- Added quote_id (FIX QuoteID 117) as a count_distinct measure so hit rate can be computed and quotes reconciled to the FIX log.
- Added response_latency_ms and venue_mic (fk to the MIC directory) for dealer responsiveness scorecards and on-venue versus bilateral analysis.
- Dropped the optional isin column, redundant with instrument_id resolved through the FIRD base, to stay within 16 columns.
- currency_code made an fk to the Currency Master and purpose rewritten to name dealer scorecards and best-execution evidence as the permitted AI use with a no-quote-sharing boundary.

Open questions for the data owner:

- Does a dealer re-quote update the (rfq_id, dealer_id) row or create a new row, and is the superseded quote retained for best-execution evidence?
- Which directory maps platform dealer_id codes to counterparty_id so dealer scorecards can be aggregated across RFQ platforms?

### DP261 Dark Pool Pegged Order

[Contract](bronze/dp261_dark_pool_pegged_order.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed mifid-ii and mifir: a US dark pool order pegged to the NBBO is governed by Regulation NMS, Regulation ATS, Reg SHO and CAT reporting, which now populate regs.
- Renamed the isin fk to instrument_id (fk to the FIRD base) because no product owns a single-column isin key.
- side enum extended with SELL_SHORT and SELL_SHORT_EXEMPT (FIX Side 54) because Reg SHO requires short-sale marking on US equity orders.
- Added peg_price_type (FIX PegPriceType 1094), limit_price, min_quantity and time_in_force: the parameters that define a dark pegged order were missing.
- pegged_offset lost its malformed range:0.. rule and is now a signed price-unit offset (FIX PegOffsetValue 211); negative offsets are legitimate.
- Added executed_notional (sum of fills in currency_code) so quantity-weighted average fill price is a ratio metric instead of an averaged price.
- order_status re-based on FIX OrdStatus 39 (NEW, PARTIALLY_FILLED, FILLED, CANCELED, REJECTED, EXPIRED, PENDING_CANCEL); executed_quantity made required, 0 until filled.
- Dropped oms_reference (duplicate of order_id; the parent link lives in the SOR tree DP237), made currency_code an fk to the Currency Master and rewrote purpose.

Open questions for the data owner:

- Is the stream compacted to the latest state per (order_id, venue_mic), or are intermediate states retained, in which case last_update_ts belongs in the key?
- Is order_id the OMS ClOrdID (11) or the venue OrderID (37), and which one do venue drop copies in DP254 carry for reconciliation?

### DP262 Consolidated Tape (Equities)

[Contract](silver/dp262_consolidated_tape_equities.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced mifir with reg-nms: a US consolidated tape keyed on the SIP is governed by Regulation NMS (Rule 603 and the CTA and UTP plans), not MiFIR.
- Split the ambiguous price and volume pair into trade_price, trade_volume, trade_notional and NBBO bid_price, bid_size, ask_price, ask_size so trade and quote events keep their own semantics.
- Removed side (the SIP does not publish aggressor side; inferred flow direction belongs in DP230) and the INDEX_ADJUSTMENT event type; event_type now follows SIP message classes.
- Removed participant_count (a count_distinct of a count) and its duplicate source_venue_count; venue_mic (fk to the MIC directory) identifies the market centre on every event.
- Added sale_condition and participant_timestamp: sale conditions decide last-sale and volume eligibility, and SIP minus participant time is the latency researchers measure.
- event_sequence redefined as a non-resetting per-isin sequence so the curated key (isin, event_sequence) stays unique across sessions.
- Dropped session_date (derivable from event_timestamp) to stay within 16 columns; currency_code made an fk to the Currency Master.
- Added VWAP as a ratio of trade_notional to trade_volume plus quoted-spread metrics; NBBO prices and sizes declared non-additive over time (latest snapshot).

Open questions for the data owner:

- Does the silver tape apply SIP trade corrections and cancels in place, or must consumers net TRADE_CORRECTION and TRADE_CANCEL rows themselves?
- Is the source the SIP direct or a vendor-normalised tape, and does the licence allow derived analytics to be shared with clients?

### DP263 Algo Parameter Config

[Contract](bronze/dp263_algo_parameter_config.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced fk modified_by_officer_id, which no product owns, with plain attr modified_by_user_id marked pii because an employee identifier is person-related data.
- Added approved_by_user_id, modified_ts and change_ticket_id so every change records maker, approver, time and change ticket as MiFID II RTS 6 Art 11 requires.
- Added strategy_type dimension (VWAP, POV, market making...) so parameters can be grouped and compared across algorithm families.
- Replaced parameter_type values THRESHOLD and RATE, which are not value domains, with PERCENT, BPS, NOTIONAL, DURATION_MS, COUNT and TEXT so values can be parsed.
- Added mifid-ii to regs: algorithm parameter records are MiFID II Art 17 / RTS 6 change-control evidence, DORA alone understates the obligation.
- Made compliance_approved required, rewrote purpose to state that no AI use is permitted, and tightened every column definition.

Open questions for the data owner:

- Are per-instrument or per-venue parameter overrides stored here (needing a scope key) or only algorithm-level defaults?
- Can a parameter legitimately change more than once per trading day? If so the key needs a timestamp or version sequence.

### DP264 Outlier Trade Flag

[Contract](silver/dp264_outlier_trade_flag.fluid.yaml) - silver - 12 columns before review, 16 after.

- Added instrument_id as fk to the Financial Instrument Base (DP008) and made isin a plain attribute, because no master product owns isin as its key.
- Changed trade_price and reference_price from measure:avg to attributes: averaging per-trade prices across instruments is meaningless.
- Added currency_code and replaced trade_quantity with trade_notional in that currency, since quantity is not additive across instruments while notional is within a currency.
- Made price_deviation_pct a signed DECIMAL(12,6) measure:max and removed the malformed rule range:0.., as deviations can be negative or exceed 100 percent.
- Added side and reference_price_type so the sign of the deviation and the benchmark it was measured against can be explained.
- Marked trader_id as pii and set ai to restricted, because a trader identifier in a surveillance record is personal data.
- Added four KPI metrics (max deviation, flagged and unresolved notional, unresolved share) and rewrote the purpose with an explicit AI boundary.

Open questions for the data owner:

- When reference prices are revised and a trade is re-flagged on a later date, which row is authoritative for the STOR decision?
- Should rows carry MiFIR trading capacity (DEAL/MTCH/AOTC) and a client id so own-account outliers can be separated from client executions?

### DP265 Front-Running Detection Score

[Contract](silver/dp265_front_running_detection_score.fluid.yaml) - silver - 13 columns before review, 16 after.

- Renamed suspicious_order_id to order_id (fk to the OMS audit trail DP271) and subsequent_trade_id to execution_id (fk to the drop copy feed DP254): no product owned the original names.
- Added instrument_id as fk to the Financial Instrument Base and dropped isin, which is reachable through it, to stay within 16 columns.
- Added trader_id (pii) for the person who placed the own-account order and set ai to restricted; a front-running record without the trader cannot be investigated.
- Added client_order_received_ts, currency_code and estimated_profit_amount so the trading-ahead timeline and the harm captured can be evidenced for a STOR.
- Replaced pattern values LAYERING (spoofing, owned by DP267) and vague ADVANCE_KNOWLEDGE with concrete front-running patterns CLIENT_ORDER, BLOCK_TRADE, RESEARCH_PUBLICATION and PRE_HEDGING.
- Changed suspicious_score to measure:max and time_delta_ms to measure:median, since scores and skewed lead times must not be summed or naively averaged.
- Renamed free-text submitted_by_system to model_id, an fk to the model risk inventory (DP380), so surveillance models are governed like other models.
- Added four KPI metrics (total and referred estimated profit, referred share, peak score) and an explicit AI boundary in the purpose.

Open questions for the data owner:

- Which suspicious_score threshold triggers mandatory human review, and is it set per pattern_type or globally?
- Is estimated_profit_amount measured against the client execution price or the post-trade market move, and over what horizon?

### DP266 Wash Trade Detection Score

[Contract](silver/dp266_wash_trade_detection_score.fluid.yaml) - silver - 13 columns before review, 16 after.

- buy_order_id and sell_order_id were fk columns that no product owns; made them plain attributes and added instrument_id, venue_mic, counterparty_id and currency_code as real foreign keys.
- Replaced buy_price and sell_price (measure:avg, meaningless to average across instruments) with one matched_price attribute: a self-match is a single execution at a single price.
- Added matched_notional_amount (measure:sum) with currency_code so the artificial turnover the product exists to measure can be totalled per currency and referral shares computed.
- Renamed trade_quantity to matched_quantity and added execution_ts, the venue execution time a STOR must quote; detection_timestamp stays the time axis.
- Dropped timestamp_delta_ms: an average order-entry gap across incidents is not a meaningful statistic and the rapid-sequence signal lives in pattern_indicators.
- Corrected the pattern_indicators examples: RAPID_CANCEL is a spoofing signal, not a wash-trade one; added an ISIN regex and made venue_mic mandatory.
- Sharpened purpose to the permitted AI use (rank and explain incidents for STOR decisions) and its boundaries; added four KPI metrics.

Open questions for the data owner:

- Which model version produced suspicious_score? A model_id linked to the model inventory is missing and is needed as model-validation evidence.
- Are pre-arranged two-execution wash trades and cross-venue matches in scope, or only single-execution self-matches on one venue?

### DP267 Spoofing/Layering Alert

[Contract](silver/dp267_spoofing_layering_alert.fluid.yaml) - silver - 13 columns before review, 16 after.

- primary_order_id was an fk that no product owns; renamed to order_id referencing the Order Management Audit Trail and defined as the genuine order the layers were placed against.
- Replaced the stored cancel_ratio_pct (measure:avg) and order_quantity with layered_quantity and genuine_executed_quantity so the layering imbalance is a ratio metric over summable quantities.
- Added layer_side, the side of the book on which the non-bona-fide orders were placed; without it the pattern can be neither explained nor netted.
- Fixed the pattern_name enum: CELLING does not exist and PAINTING (the tape) is a wash-trade practice; now SPOOFING, LAYERING, QUOTE_STUFFING, FLIPPING, MOMENTUM_IGNITION.
- Replaced free-text submitted_by_system with model_id, a foreign key to the model inventory, so every score is traceable to a validated model version.
- Added instrument_id and counterparty_id foreign keys and an ISIN regex; venue_mic now references the Exchange Directory and investigation_status is mandatory.
- Sharpened purpose to the permitted AI use and its boundaries and added four KPI metrics.

Open questions for the data owner:

- Is trader-level attribution (a natural person, hence PII) required for STOR filing? That would force ai to restricted and change the class.
- Can one alert span several venues (cross-venue layering on the same instrument), or is an alert always confined to one venue_mic?

### DP268 Primary Market Issuance (IPO)

[Contract](bronze/dp268_primary_market_issuance_ipo.fluid.yaml) - bronze - 13 columns before review, 16 after.

- lead_underwriter_id was an fk no product owns and issuer_id was described as an LEI; the underwriter is now lead_underwriter_lei (validated LEI attribute) and issuer_id references the Issuer Master.
- offer_price was measure:avg; an average of offer prices across deals is meaningless, so it is an attribute (per unit for equity, per 100 nominal for debt).
- syndicate_count (measure:count_distinct on a stored integer) and the redundant allocation_date were dropped to make room for the firm's own role and allocation.
- Added offering_type, syndicate_role, firm_allocation_quantity, pricing_date and the listing venue_mic; total_shares_offered renamed offered_quantity since debt is issued in nominal.
- allocation_status became issuance_status with the real deal lifecycle ANNOUNCED to CLOSED plus WITHDRAWN, so pulled deals are not counted as proceeds.
- Removed fibo and mifir from regs (an ontology, and primary allotments sit outside MiFIR transaction reporting); added market-abuse-regulation for stabilisation and soundings.
- Purpose restated around the permitted use (reconcile allocations, answer pipeline questions) with a pre-announcement disclosure boundary; four KPI metrics added.

Open questions for the data owner:

- Is the over-allotment (greenshoe) option and its exercise under the MAR Article 5 stabilisation safe harbour recorded here or in a separate record?
- Does firm_allocation_quantity include units retained for the firm's own book as well as units allocated onward to clients under the allocation policy?

### DP269 Asset Allocation Strategy

[Contract](bronze/dp269_asset_allocation_strategy.fluid.yaml) - bronze - 12 columns before review, 15 after.

- strategy_id changed from fk to attr: no product in the index owns strategy_id as a key, so the reference could not resolve to anything real.
- target_weight_pct kept as measure:avg (a policy percentage with no numerator or denominator) but declared non-additive over effective_from_date; sum-to-100 is enforced as a DQ rule instead.
- min_weight_pct and max_weight_pct changed from min/max measures to attributes: a minimum of lower bounds across sleeves has no business meaning.
- Added approval_status (DRAFT|APPROVED|SUPERSEDED|RETIRED) so rebalancers and agents use only approved allocation versions, never drafts.
- Added allocation_type (STRATEGIC|TACTICAL) to separate long-run policy weights from tactical tilts that are governed and reviewed differently.
- Added index_code as fk to the Index Master (DP018): the benchmark of each sleeve, needed for performance attribution and proxy instrument selection.
- geography_code description corrected: the regex admits only two-letter codes, so regional sleeves carry two-letter internal region codes; rebalance_frequency gained SEMI_ANNUAL and THRESHOLD.
- Added KPI metrics avg_equity_target_weight, avg_fixed_income_target_weight and avg_cash_target_weight; purpose restated with the permitted AI use and its boundary.

Open questions for the data owner:

- Is portfolio_id a model portfolio or a client portfolio? If client-level, rows are indirectly personal and ai must move to restricted.
- Which two-letter internal region codes are used in geography_code for regional and global sleeves, and where is that list mastered?

### DP270 Portfolio Rebalancing Orders

[Contract](silver/dp270_portfolio_rebalancing_orders.fluid.yaml) - silver - 12 columns before review, 16 after.

- isin changed from fk to attr: no product owns isin as its sole key; instrument_id (fk to the Financial Instrument Base DP008) is the resolving reference.
- order_type enum replaced with FIX OrdType (tag 40) values MARKET|LIMIT|STOP|STOP_LIMIT|PEGGED; PRICEABLE and EXECUTION_ALGO are not order types (the algo is execution_algorithm).
- target_weight_delta_pct (measure:avg) replaced by pre_trade_weight_pct and target_weight_pct attributes: averaging weight gaps across orders is meaningless; the gap is their difference.
- Added order_notional_amount and currency_code so turnover is measured in money and never by summing quantities across instruments.
- Added filled_quantity (OMS feedback, FIX CumQty) so fill rate is derivable, and rebalance_run_id to group the orders of one rebalancing run.
- order_status aligned to FIX OrdStatus (tag 39) names: PARTIAL became PARTIALLY_FILLED, EXPIRED added, ACCEPTED dropped (acceptance is a DP271 lifecycle event).
- Dropped target_completion_ts (algo end time is an OMS order parameter visible in DP271) to stay within 16 columns; execution_algorithm gained POV and TARGET_CLOSE.
- Added KPI metrics gross_order_notional, rejected_notional, rejection_rate and fill_rate; refs resolved to DP269, DP008 and DP021.

Open questions for the data owner:

- Is order_id the FIX ClOrdID carried into the OMS so DP271.order_id joins directly, or does the OMS assign its own identifier needing a cross-reference?
- Are pre_trade_weight_pct values computed from EOD valuations (DP250) or from intraday blotter positions (DP253)?

### DP271 Order Management Audit Trail

[Contract](bronze/dp271_order_management_audit_trail.fluid.yaml) - bronze - 12 columns before review, 16 after.

- changed_by_user_id changed from fk to attr and reclassified pii: no product owns a user key, and an OMS login identifies an employee (personal data under GDPR).
- order_desk_id renamed org_unit_id and pointed at the Organization Direction Master (DP026): no desk master exists and a desk is an organisation unit.
- Added algo_id (fk to Algo Parameter Config DP263): MiFID II RTS 6 requires the algorithm responsible for an order event to be identifiable in the record.
- new_state enum aligned to FIX OrdStatus (tag 39) names, adding PENDING_NEW, DONE_FOR_DAY, PENDING_CANCEL, PENDING_REPLACE and SUSPENDED and dropping ACCEPTED; previous_state shares the enum.
- quantity_before_change (summed snapshot) replaced by order_quantity and leaves_quantity attributes (FIX OrderQty, LeavesQty): outstanding quantity repeats per event and must not be summed.
- fill_price (measure:avg) replaced by fill_notional_amount plus currency_code, so the achieved price is a volume-weighted ratio metric instead of an unweighted average of prices.
- amendment_count dropped: a cumulative running count summed across events is wrong and amendments are countable as REPLACED events; instrument_id and limit_price added (RTS 24 fields).
- state_change_reason made a dimension with pre-trade risk reject, venue reject, trader amendment, algo child action and time-in-force expiry reasons; KPI metrics added.

Open questions for the data owner:

- Is changed_by_user_id the RTS 24 execution-within-firm identifier (national ID based) or the OMS login? Compliance needs the mapping between the two.
- Are venue-initiated events (expiry, done-for-day) delivered with changed_by_user_id and algo_id null, or stamped with a system user?

### DP272 Trade Novation Event

[Contract](silver/dp272_trade_novation_event.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed original_trade_id to the canonical trade_id (fk to the CDM execution event) because no product owned the original key name.
- Renamed original_counterparty_id to counterparty_id (fk to Counterparty Master) and added legal_entity_id so the bank-side party to the trade is explicit.
- cleared_trade_id became an attribute and uti was added as fk to the UTI Master, since the CCP-generated UTI is what EMIR reporting keys on.
- clearing_member_id became an attribute because no product in the index owns that key.
- Dropped trade_price (measure:avg): averaging prices of heterogeneous derivatives is meaningless; added mtm_at_novation_amount for exposure reconciliation.
- Added asset_class (EMIR ISO 20022 codes) and clearing_ts (EMIR clearing timestamp) so cleared notional can be grouped and sequenced intraday.
- Replaced novation_status values with CCP outcomes PENDING|ACCEPTED|REJECTED|WITHDRAWN; an effective novation cannot be reversed, only rejected beforehand.
- Removed isda-simm from regs: SIMM governs non-cleared margin and stops applying once a trade is cleared; added four KPI metrics.

Open questions for the data owner:

- Under principal-model client clearing, is the post-novation counterparty recorded as the clearing member or the CCP, and how is self-clearing flagged?
- Are backloaded portfolios novated in bulk stored one row per trade with novation_date equal to the CCP acceptance date, not the original trade date?

### DP273 Block Trade Registration

[Contract](bronze/dp273_block_trade_registration.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed publication_waiver_type to deferral_flag with the MiFIR RTS 1/2 post-trade flags NONE|LRGS|ILQD|SIZE; waivers are pre-trade, deferrals govern post-trade publication.
- Replaced the unowned fks seller_id and buyer_id with legal_entity_id (bank's executing entity), counterparty_id (other side) and a side dimension.
- unit_price (measure:avg) became price as an attribute; added trade_value_amount (quantity x price) so turnover sums and VWAP can be derived correctly.
- isin became an attribute because no product owns isin as its key; added venue_mic (fk to the MIC directory) for the publishing APA or venue.
- Renamed trade_timestamp to trade_ts and added publication_ts so time-to-publication against the MiFIR deadline can be measured.
- publication_status values changed to SUBMITTED|DEFERRED|PUBLISHED|REJECTED|CANCELLED; EXPIRED is not a MiFIR publication state, cancellation (CANC flag) is.
- Added four turnover and deferral KPI metrics and sharpened the purpose to timeliness monitoring with a no-redistribution boundary.

Open questions for the data owner:

- Are blocks where the counterparty, as seller or SI, holds the publication obligation included, and if so under which publication_status?
- Is the LIS or SSTI threshold in force at trade time stored anywhere so a claimed deferral_flag can be validated against ESMA transparency calculations?

### DP274 Fractional Share Ledger

[Contract](silver/dp274_fractional_share_ledger.fluid.yaml) - silver - 13 columns before review, 16 after.

- Recast the grain as one row per ledger posting: fractional_quantity became signed movement_quantity, with post_entry_quantity as the running balance declared non-additive over time.
- Dropped current_market_price and current_position_value: daily valuations are not ledger postings and belong to the position valuation products.
- cost_per_unit (measure:avg) removed; post_entry_cost_amount is stored as a non-additive balance and average_cost_per_share is defined as a ratio metric.
- Added account_id (fk Internal Account Master), entry_type, consideration_amount, currency_code and settlement_date so postings can be explained and reconciled.
- Renamed source_trade_id to trade_id with fk to Retail Trade Execution, and made isin an attribute because no product owns it as a key.
- position_status replaced by entry_status PENDING_SETTLEMENT|SETTLED|REVERSED, and position_entry_date dropped as redundant with entry_ts.
- Added gdpr to regs (customer-level personal data) and rewrote the purpose with an explicit no-cross-customer-profiling boundary for AI use.

Open questions for the data owner:

- Is the firm-owned fractional residual per instrument held in this ledger under a house account_id, or only in the nominee reconciliation?
- Are cash dividends on fractional units posted here as entries, or only reinvested units?

### DP275 Synthetic Prime Brokerage Swap

[Contract](bronze/dp275_synthetic_prime_brokerage_swap.fluid.yaml) - bronze - 12 columns before review, 16 after.

- pk swap_id is one row per contract, but valuation_date and daily mark_to_market_pnl were daily-grain fields; removed them (marks live in DP250) and made trade_date the time column.
- underlying_isin was an fk that no product owns; replaced by instrument_id referencing the Equity Instrument Master, from which the ISIN is resolved.
- Rate columns were measure:avg; contract rates must not be averaged, so the spread is now the attribute financing_spread_bps and the benchmark a rate_code fk to the Interest Rate Master.
- Added legal_entity_id, uti, client_direction, underlying_quantity, initial_price and dividend_pass_through_pct so synthetic exposure can be netted, reported and explained.
- swap_status values ROLLED and DEFAULTED are lifecycle events, not contract states; enum replaced with PENDING|ACTIVE|TERMINATED|MATURED.
- Removed isda-simm from regs: SIMM is a margin model applied to sensitivities and does not govern the contract record.
- Purpose reworded to state the permitted AI use (summarise terms, net exposure) and its boundary (no pricing, margin calls or collateral decisions).

Open questions for the data owner:

- Are portfolio swaps captured as one swap_id per underlying line (assumed) or as one swap_id with a basket, which would need a constituent product?
- Is notional_amount restated here after each reset, or is the reset price applied only in the booking system?

### DP276 Position Transfer (ACATS)

[Contract](bronze/dp276_position_transfer_acats.fluid.yaml) - bronze - 12 columns before review, 16 after.

- pk transfer_id,from_broker_id,to_broker_id,as_of_date was not minimal: the NSCC control number identifies a transfer; for a status stream the key is now transfer_id plus status_ts.
- as_of_date (a requested effective date, not a key) and the second time role were dropped; instruction_ts is kept as the initiation attribute and status_ts is the event time.
- quantity_shares summed shares of unrelated securities; replaced by asset_count and total_asset_value from the delivering firm asset list, with cash_component_amount kept.
- from/to broker ids are NSCC participant numbers, not FINRA ids; kept as attributes (the broker master key is broker_id) and our_role added to show asset flow direction.
- transfer_status and rejection_code enums were invented; replaced with the ACATS lifecycle stages in plain language and rejection_reason categories mapped from NSCC reject reasons.
- Added account_id fk to the Internal Account Master and transfer_type (full, partial, residual credit, reclaim, fail reversal) so transfers can be grouped and reconciled.
- Removed trade-reporting from regs: ACATS is an account transfer service governed by FINRA Rule 11870 and NSCC rules, not a trade reporting regime.
- All value measures declared non-additive across status events (latest status_ts per transfer) so repeated events are not double counted.

Open questions for the data owner:

- Is the product fed from NSCC ACATS output directly or via the firm's ACATS gateway, which may add internal statuses not in the enum?
- Should the identity fields ACATS matches on (tax id, account title) stay excluded so the product remains free of PII?

### DP277 Margin Loan Balance

[Contract](silver/dp277_margin_loan_balance.fluid.yaml) - silver - 12 columns before review, 16 after.

- All balance columns were plain measure:sum; they are end-of-day stocks, so each is declared non-additive over as_of_date and only the new daily_interest_amount is a true flow.
- interest_rate_daily_pct as measure:avg averaged rates across accounts; replaced by the annualised attribute interest_rate_pct plus the daily_interest_amount flow so a weighted rate is derivable.
- excess_margin (a signed difference that nets surpluses against deficits) replaced by margin_call_amount, the non-negative shortfall that sums to calls outstanding.
- days_loan_outstanding is ill-defined for a revolving margin loan; replaced by days_in_margin_call, which operations track against call deadlines.
- Added legal_entity_id, counterparty_id and MiFID client_category so balances can be grouped by lender, borrower and client type; loan_currency renamed to canonical currency_code.
- collateral_securities_value and haircut_adjusted_value renamed to collateral_market_value and haircut_adjusted_collateral_value with precise definitions.
- Added sftr to regs: margin lending in the prime brokerage context is a securities financing transaction reportable under SFTR.
- margin_call_flag redefined as strictly in call (equity below the maintenance requirement) rather than the vague in or near call.

Open questions for the data owner:

- Is maintenance_margin_required set by house rules only, or does a regulatory schedule apply to retail clients in some EU jurisdictions?
- Are margin loans reported to SFTR at this account grain, and if so where is the SFTR UTI held?

### DP278 ETF Authorized Participant Flow

[Contract](bronze/dp278_etf_authorized_participant_flow.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the unowned fk authorized_participant_id with legal_entity_id (FIBO Legal Entity Master) because no product owns an AP key and the AP is a legal entity.
- Added issuer_id (Issuer Master) so orders can be grouped and reconciled per ETF issuer, the receiving party in the AP-to-issuer lineage.
- Dropped the basket_securities JSON blob: the daily basket lives in DP014 keyed by fund_id and basket_date equal to trade_date, and copying it into a flow record breaks the single source of truth.
- Added trade_date, settlement_type, nav_per_share and order_value_amount so net creation and redemption flow can be valued and netted per dealing day.
- Renamed cash_currency to the canonical currency_code (fk to Currency Master), made it required and applied it to all amount columns.
- Corrected fee_amount sensitivity from none to confidential; creation and redemption fees paid are commercial figures.
- Replaced the US-only regs sec and finra with ucits for an EU-jurisdiction product; kept mifid-ii for AP order record-keeping.
- Made settlement_date a dimension and added four KPI metrics: creation, redemption and net creation value plus value pending settlement.

Open questions for the data owner:

- Are orders re-emitted (upserted on ap_order_id) when the NAV strike populates nav_per_share and order_value_amount, or only on status change?
- Are negotiated custom baskets in scope, and if so where is their composition held, since DP014 carries only the standard daily basket?

### DP279 NAV Calculation Output

[Contract](gold/dp279_nav_calculation_output.fluid.yaml) - gold - 12 columns before review, 15 after.

- Changed nav_per_share (renamed from nav_value_per_share) from measure:avg to an attribute because a per-share price must never be summed or averaged across funds.
- Declared net assets, gross assets, liabilities and shares outstanding as non-additive snapshots over nav_date; the draft let them sum across dates.
- Renamed total_assets_under_management to net_assets_amount and defined the identity GAV minus liabilities equals net assets, enforced by a DQ rule.
- Added isin as a unique share-class key with nav_date because NAV is struck per share class, not per umbrella fund.
- Replaced auditor_verified (NAVs are not audited daily) with nav_status PRELIMINARY|FINAL|RESTATED and swing-pricing fields, which is how administrators qualify a NAV.
- Replaced the unowned fk fund_administrator_id with legal_entity_id (Legal Entity Master) and fund_currency with the canonical currency_code fk.
- Removed mifid-ii from regs: NAV calculation is governed by UCITS and AIFMD valuation rules, not MiFID II conduct rules.
- Replaced nav_calculation_method with pricing_basis, added three KPI metrics and upstream lineage from EOD valuations and the Fund Master.

Open questions for the data owner:

- Is fund_id in the Fund Master keyed at share-class level, or do multi-class funds need a share_class_id added to the key?
- Which per-fund-type NAV tolerance thresholds govern the pre-release check, and which product holds them so the DQ rule can reference them?

### DP280 Crypto Custody Wallet State

[Contract](bronze/dp280_crypto_custody_wallet_state.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Scoped network_code to UTXO-model chains (Bitcoin, Litecoin, Bitcoin Cash, Dogecoin, Cardano); Ethereum, Solana, Polygon and XRP are account-based with no UTXOs, so the old enum was wrong.
- Restricted asset_code to a ticker: contract addresses never matched its regex; added dti_code (ISO 24165) as the regulatory asset identifier.
- Declared utxo_amount a non-additive snapshot over block_timestamp; the draft summed it across states, double counting every output that changed state.
- Replaced redundant transaction_hash and transaction_index (both already inside utxo_id) with spending_transaction_hash and script_type.
- Added deposit_address, account_id (custody account), custody_tier and segregation_type so balances reconcile to the client ledger and MiCA segregation is visible.
- Replaced last_confirmed_ts with observed_ts (custody node observation time) to separate chain time from the time the bank saw the state.
- Replaced mifid-ii with mica: spot crypto-asset custody is regulated by MiCA, not MiFID II; kept dora; retention raised from P3Y to P5Y for MiCA record-keeping.
- Added three KPI metrics: unspent balance, pending spend amount and orphaned output amount.

Open questions for the data owner:

- Do any custody wallets belong to natural-person clients? If so wallet and address identifiers are pseudonymous personal data under GDPR and must become pii.
- Account-based chains (Ethereum, Solana, Polygon, XRP Ledger) have no UTXOs; which product will hold their balance state now this one is scoped to UTXO chains?

### DP281 Gas Fee Optimization Algo

[Contract](silver/dp281_gas_fee_optimization_algo.fluid.yaml) - silver - 11 columns before review, 16 after.

- priority_fee_per_unit redefined as the per-unit validator tip (maxPriorityFeePerGas), not a multiplier; added max_fee_per_unit, the cap the signer must actually set.
- Added fee_unit_code: per-unit fees are gwei per gas on EVM networks but micro-lamports per compute unit on Solana, so one implicit unit was wrong.
- Added gas_units_assumed and native_token_usd_price so total_estimated_fee_usd is reproducible; widened it to DECIMAL(24,6) as a money amount.
- Inclusion probabilities restated as percent DECIMAL(9,6), renamed with a _pct suffix and tied to the recommended max fee they refer to.
- Public on-chain observables (base fee, mempool, price) reclassified to sensitivity none; the desk's recommendations stay internal.
- Added latest_block_number to anchor each sample to chain state and estimator_version for model governance; dropped last_block_timestamp as derivable from the block.
- mempool_size_txs declared a snapshot (non-additive over fee_sample_ts) and four KPI metrics added; purpose now states the AI boundary explicitly.

Open questions for the data owner:

- Which eth_feeHistory reward percentile maps to each fee tier, and is the same mapping used on rollups where the sequencer sets the priority fee?
- Does the signer treat max_fee_per_unit as a hard cap, and who may override the recommended tier when congestion is CRITICAL?

### DP282 Tokenized Security Transfer

[Contract](bronze/dp282_tokenized_security_transfer.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced unowned fk underlying_isin with instrument_id (FIRD, DP008); ISIN is held on the instrument master rather than repeated here.
- Replaced unowned fk custody_counterparty_id with instr_id, the sese.023 instruction the transfer settles, which is what reconciliation actually needs.
- Added token_address and chain_identifier as fks to the Tokenized Asset Master (DP046) so each event resolves to its contract and network.
- Added token_standard, transfer_type_code (issuance, transfer, redemption, forced transfer, recovery), partition_code and operator_address to explain who moved what under which right.
- Removed the invented transfer_restriction_code enum and the mutable settlement_status: a source stream carries on-chain facts, not a downstream workflow state.
- Wallet addresses reclassified as pii: on permissioned security tokens every address maps to a KYC-verified holder, so they are personal data under GDPR.
- Widened quantity_transferred to DECIMAL(36,18) for 18-decimal token units and added EVM address regexes; ledger fields set to internal, not public.
- Added a chain-level unique key, four issuance, redemption and forced-transfer metrics, and a supply replay DQ rule.

Open questions for the data owner:

- Is instr_id embedded in the transaction data by the DLT platform, or matched later by the settlement system (which would make this field a silver enrichment)?
- Are FORCED_TRANSFER and RECOVERY classified from the contract's own events or inferred from the operator address?

### DP283 Protocol Staking Yield

[Contract](silver/dp283_protocol_staking_yield.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the invented estimated_daily_reward with gross_rewards_amount, commission_amount and slashed_amount so net income and effective commission are computed from flows.
- annual_percentage_yield_pct became an attribute (a quote) with a valid 0..100 range: yield is now a ratio metric of rewards over stake, not an average of quotes.
- Replaced vague slashing_risk_flag with validator_status (ACTIVE, WAITING, EXITING, EXITED, JAILED, SLASHED) and dropped validator_commission_pct, derivable from the amounts.
- Added legal_entity_id (fk DP001), staked_value_usd for cross-asset totals and unbonding_period_days for liquidity treatment.
- Declared total_staked_amount, staked_value_usd and accumulated_reward_balance as end-of-day snapshots, non-additive over as_of_date.
- Removed mifid-ii (staking is not a MiFID service) and added mica; retention raised to P7Y as staking rewards are booked income records.
- Purpose now names the AI boundary: explanation and reporting allowed, no automated re-staking or unbonding decisions.

Open questions for the data owner:

- Can more than one legal entity delegate to the same staking_pool_id? If so, legal_entity_id must join the key or rows will collide.
- On epoch-based protocols (Cardano, Polkadot) are daily rewards estimated then trued up at epoch end, and is the true-up restated or posted on the day?

### DP284 Liquidity Pool (AMM) Price

[Contract](bronze/dp284_liquidity_pool_amm_price.fluid.yaml) - bronze - 12 columns before review, 14 after.

- Replaced mifir with mica in regs: a DEX AMM pool price feed is crypto-asset market data governed by MiCA, not MiFIR transaction reporting.
- Added chain_identifier to the key: pool addresses and block numbers are only unique within one chain (CAIP-2 id, same column name as DP046).
- token_a_address and token_b_address became public dims with an address regex: no product owns those column names and contract addresses are public on-chain data.
- Reserves and total_liquidity_usd are per-block stocks: declared non-additive across blocks and summable only for the same token on one chain at one block.
- price_token_b_per_a widened to DECIMAL(38,18) because token-pair prices span many orders of magnitude; it is averaged only within one pool as a TWAP proxy.
- Dropped price_impact_pct (undefined reference trade size, derivable from reserves) and added per-block swap_volume_usd and swap_count as additive flow measures.
- Class lowered to internal with none/internal column sensitivity because the content is public on-chain state; ai stays controlled per the purpose boundary.
- Added four KPI metrics (TVL, swap volume, average swap size, mean block price) and extended the dex_platform enum with UNISWAP_V4 and PANCAKESWAP.

Open questions for the data owner:

- Are rows emitted for every block or only for blocks with swap, mint or burn events on the pool, and are rows for re-orged blocks retracted?
- Which reference price source values total_liquidity_usd and swap_volume_usd, and at what timestamp is that price sampled?

### DP285 Financial Information eXchange Dictionary

[Contract](bronze/dp285_financial_information_exchange_dictionary.fluid.yaml) - bronze - 13 columns before review, 12 after.

- Removed fix from regs: FIX is a messaging standard, not a regulation; it is now recorded under standards (FIX 4.x/5.0, FIX Orchestra, FIX Latest).
- fix_version enum changed to FIX Repository version identifiers (FIX.4.0 to FIX.5.0SP2 and FIX.Latest) instead of the shorthand 4.2 to 5.0SP2.
- Dropped is_required: in FIX a field is required per message type, not per field, so requiredness cannot be held at tag-and-version grain.
- Dropped field_length_min (FIX defines no minimum field length) and renamed field_length_max to max_length as the gateway validation limit.
- Removed the data_type enum: FIX defines about 30 datatypes (Qty, Amt, Currency, LocalMktDate, data...), so a 14-value enum would reject valid rows.
- Added internal_field_name so the dictionary carries the tag-to-internal-field mapping the taxonomy promises; deprecated_in_version now uses the version enum.
- Added the unique key (field_name, fix_version) and a purpose that permits AI decoding of FIX logs but forbids changing live gateway configuration.

Open questions for the data owner:

- Do counterparty-specific custom tags with different meanings per venue exist? If so the key needs a dictionary or session scope.
- Is the FIX Orchestra XML file the authoritative source for standard tags, and who approves additions or retirements of custom tags?

### DP558 Post-Trade Transparency Publication Record

[Contract](bronze/dp558_post_trade_transparency_publication_record.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain fixed at one row per publication event keyed by publication_id, so initial, deferred full-details, amendment and cancellation prints are separate rows sharing transaction_identification_code.
- Fields follow the RTS 1 Table 3 and RTS 2 Table 2 post-trade field set: trade and publication times, venue of execution and publication MICs, price, currency, notional and flag codes.
- obligation_basis_code is a described string (DPE, SELLER, SI) because no standard code list exists for the Art 21a designated publishing entity logic; the ESMA DPE register is not modelled here.
- Deferral is carried by deferral_flag, the RTS deferral flags inside transparency_flags and publication_deadline_ts; a deferral category label waits until the amended RTS 2 flag list is confirmed.
- price and notional_amount hold the firm's own transaction values even when a print withheld them, so deferral and lateness can be measured by value; quantity was left out as recoverable.
- notional_amount is the only measure (a flow, summed within one currency); price is an attribute because prices are not additive; no snapshot measures, so no nonadd entries.
- DP273 Block Trade Registration is not referenced by key: large-in-scale prints carry the LRGS flag; a block_trade_id fk can be added if the join is needed.
- Counterparty identity is excluded (DP007 is silver and is never published) and venue-executed trades are out of scope because the venue, not the firm, prints them.

Open questions for the data owner:

- Which product will master the ESMA DPE register (counterparty DPE status per instrument class) that obligation_basis_code depends on?
- Is a per-print deferral category label needed under the amended RTS 2, or are the deferral flags plus publication_deadline_ts sufficient for compliance?

## 5. Securities Lending, Repo, and Collateral Management

### DP286 Securities Lending Contract (CDM)

[Contract](bronze/dp286_securities_lending_contract_cdm.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Renamed security_id to the canonical instrument_id (fk to DP008) because no product owns a security_id key, and loan_currency_code to the canonical currency_code (fk to DP021).
- loan_fee_rate_bps changed from measure:avg to attr with DECIMAL(12,8): averaging per-contract fee rates across loans unweighted is meaningless.
- haircut_pct changed from measure:avg to attr and its malformed rule range:0.. fixed to range:0..100.
- Replaced collateral_required_flag with collateral_type (CDM CollateralTypeEnum CASH|NON_CASH|CASH_POOL) and added rebate_rate_bps so cash-collateralised loan economics are captured.
- Added loan_value_amount (DECIMAL(24,6), measure:sum) so on-loan exposure can be totalled per currency, borrower and collateral type.
- loan_status enum aligned to CDM PositionStatusEnum (EXECUTED|FORMED|SETTLED|CLOSED|CANCELLED): AMENDED is an event, not a state, and hid open loans from ACTIVE filters.
- Removed iso-20022 from regs: the contract is codified in CDM; ISO 20022 applies to the settlement and SFTR messages, not to this register.
- Added four KPI metrics: open loan value, cash-collateralised loan value and its share, and open loan quantity per instrument.

Open questions for the data owner:

- Is the SFTR UTI assigned at booking or only in DP460? If at booking, add uti as an fk to the UTI Master (DP465).
- For agency loans, must the agent lender and the lending programme be identified on the row, or are they implied by legal_entity_id?

### DP287 Triparty Repo Agreement

[Contract](bronze/dp287_triparty_repo_agreement.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Added legal_entity_id, counterparty_id and repo_direction: a repo snapshot without the bank entity, the counterparty and REPO versus REVERSE_REPO cannot be netted, reported or risk-managed.
- triparty_agent_id had no owning product; replaced by triparty_agent_code (BNYM|JPM|EUROCLEAR|CLEARSTREAM|SIX_SIS), consistent with the triparty feed products DP348 to DP350.
- collateral_basket_id made a plain attribute: no product owns that key, eligibility is held at asset level in DP294.
- repo_rate_bps changed from measure:avg to attr and daily_interest_amount (flow) added so a principal-weighted average rate can be derived instead of an unweighted average.
- Added collateral_value_amount (post-haircut, from the agent) so coverage can be tested; it and repo_principal_amount are declared non-additive across as_of_date.
- principal_currency_code renamed to the canonical currency_code (fk DP021); repo_term_days dropped as derivable from the dates; term_type added for open and evergreen repos.
- Removed isda-simm from regs: SIMM governs initial margin on uncleared derivatives, not repo; statuses replaced by PENDING|OPEN|MATURED|TERMINATED|DEFAULTED since AMENDED is an event, not a state.
- Added four KPI metrics: open principal, collateral coverage ratio, open daily interest and principal-weighted average repo rate.

Open questions for the data owner:

- Which day-count convention (ACT/360 or ACT/365) drives daily_interest_amount per currency, and is it applied identically across the three agents?
- Do all agent feeds deliver collateral value post-haircut, or must the basket haircuts be applied before the coverage ratio is computed?

### DP288 General Collateral (GC) Rate

[Contract](silver/dp288_general_collateral_gc_rate.fluid.yaml) - silver - 10 columns before review, 14 after.

- Added currency_code to the key: GC rates are published per currency (EUR, USD, GBP) and a date-tenor key could not hold more than one currency.
- quote_count changed from measure:count_distinct to measure:min: it is already a per-fixing count of contributors, count-distinct of a count is meaningless and min flags thin fixings.
- bid_rate_bps and offer_rate_bps changed from min and max to avg: the minimum bid and maximum offer across dates answer no business question, average levels do.
- Replaced the undefined rate_volatility_bps with underlying_volume_amount (sum, in currency_code) and ois_rate_bps so fixing robustness and the GC-OIS spread are derivable.
- Added rate_code (fk DP020) for benchmark provenance and publication_ts; collateral_basket_ref renamed collateral_basket_code as a plain attribute.
- Removed mifir and sftr from regs: repo benchmarks sit outside MiFIR transparency and a rate series is not an SFTR-reportable transaction; bmr added for benchmark use.
- Purpose rewritten to state the permitted AI use (explain and chart published fixings) and its boundary (no new benchmark values, no pricing off ESTIMATED or SUSPENDED rows).
- Added four KPI metrics: average GC rate, average OIS rate, GC-OIS spread and total underlying volume.

Open questions for the data owner:

- Which administrator series (RepoFunds Rate, Eurex GC Pooling, DTCC GCF) is authoritative per currency, and is the bank a BMR user or administrator?
- Should the ECB and ECB Extended baskets be separate EUR series with the basket in the key, or is a single EUR GC rate published?

### DP289 Special Repo Spread

[Contract](silver/dp289_special_repo_spread.fluid.yaml) - silver - 10 columns before review, 16 after.

- Fixed the sign convention: specialness is GC minus the special repo rate, positive when the bond is scarce; the draft described a premium above GC.
- Added special_repo_rate_pct and gc_repo_rate_pct so the spread is explainable and reconcilable to the GC Rate product instead of an unexplained stored figure.
- Added currency_code as an fk to the Currency Master because repo rates and traded nominal are currency-specific.
- Replaced repo_type_code, which mixed GC/special with overnight/term, with rate_source_code; the grain is fixed to the overnight special rate per security and date.
- Replaced bid/offer spread min/max with daily low and high traded repo rates and replaced transacted_volume_qty with traded_nominal_amount plus trade_count.
- Added instrument_id as an fk to the Financial Instrument Base and made isin a plain attribute because no product owns isin as its sole key.
- Added ctd_flag and a threshold-based specialness_band; removed mifir from regs because repo rate series are not MiFIR transaction data.
- Added four KPI metrics (mean special and GC rates, implied specialness, special traded nominal) and a spread reconciliation DQ rule.

Open questions for the data owner:

- Are the specialness_band thresholds (5 / 25 / 100 bps) the desk's agreed cut-offs, and are they reviewed per currency?
- Which interdealer platforms and vendors feed rate_source_code COMPOSITE, and how are own-desk trades weighted in it?

### DP290 Securities Lending Fee

[Contract](bronze/dp290_securities_lending_fee.fluid.yaml) - bronze - 11 columns before review, 15 after.

- Removed market_side_code (BUY|SELL is meaningless for a lending fee) and price_impact_bps, which had no definable source or use.
- Renamed fee_currency_code to the canonical currency_code with an fk to the Currency Master; a fee in bps is a rate, the currency belongs to the loan value and rebate.
- Added new_loan_vwaf_bps and rebate_rate_pct so both fee-based (non-cash collateral) and cash-rebate lending markets are represented.
- Replaced available_qty and transacted_qty with lendable_quantity, on_loan_quantity, new_loan_quantity and on_loan_value_amount; stocks declared non-additive across dates.
- Replaced supply_demand_indicator with a threshold-based borrow_difficulty_code (GC|WARM|HARD_TO_BORROW) and added data_source_code for provenance.
- Added instrument_id as an fk to the Financial Instrument Base and made isin a required plain attribute because no product owns isin as its sole key.
- Removed mifir from regs: securities loans are SFTs outside MiFIR transaction reporting.
- Added four KPI metrics including market utilisation ratio and hard-to-borrow on-loan value, plus DQ rules for on-loan versus lendable and fee jumps.

Open questions for the data owner:

- Which vendor or agent-lender feed is the system of record for lending_fee_rate_bps, and is it the fee on open loans or the new-loan VWAF?
- Are the borrow_difficulty_code thresholds (GC below 50 bps, WARM 50 to 250, HARD_TO_BORROW above 250) agreed by the lending desk?

### DP291 Asset Utilisation Rate

[Contract](silver/dp291_asset_utilisation_rate.fluid.yaml) - silver - 11 columns before review, 15 after.

- Renamed asset_manager_legal_entity_id to the canonical legal_entity_id with an fk to the FIBO Legal Entity Master, which owns that key.
- Replaced quantity-based lendable and on-loan totals with market values in currency_code: summing unit quantities of different securities in a pool is meaningless.
- Demoted utilisation_rate_pct to an attribute reconciled by a DQ rule and defined a value-based utilisation_ratio metric from on-loan and lendable values.
- Replaced earnings_mtd_amount (cumulative, not summable across dates) with the daily flow gross_lending_revenue_amount; merged earnings_currency_code into currency_code.
- Added restricted_value_amount, security counts and weighted_avg_fee_bps so low utilisation can be explained and return to lendable computed.
- Replaced the code-less custody_location_code with programme_type_code (AGENCY|PRINCIPAL|EXCLUSIVE), the dimension pools are actually managed on.
- Declared all value and count measures non-additive across dates and set retention to P7Y (business records, not capital data).
- Added four KPI metrics including return_to_lendable_bps and a reconciliation DQ rule against the Securities Lending Income Accrual.

Open questions for the data owner:

- Is lendable_value_amount struck after client restrictions and record-date blocks (net lendable), and at which price source and time of day?
- Does gross_lending_revenue_amount include cash-collateral reinvestment spread, or only intrinsic loan fees?

### DP292 Short-Selling Borrow Cost

[Contract](silver/dp292_short_selling_borrow_cost.fluid.yaml) - silver - 10 columns before review, 16 after.

- Removed mifir from regs: securities financing transactions are exempt from MiFIR transaction reporting and the borrow fee is an SFTR-reportable field.
- Added short_market_value, borrowed_quantity and daily_borrow_cost_amount so the billed cost can be computed, summed and reconciled per client and day.
- Renamed borrow_cost_rate_bps to borrow_rate_bps and made it an attribute: an annualised rate must not be summed or simple-averaged; the value-weighted rate is a metric.
- Replaced INDEX_FUTURE in asset_class_code, since futures are shorted without a borrow, with the borrowable classes ETF, SOVEREIGN_BOND and CONVERTIBLE_BOND.
- Renamed cost_currency_code to the canonical currency_code and added day_count_convention, required to accrue an annual bps fee into a daily amount.
- Added borrow_classification (GC, WARM, HARD_TO_BORROW) and street_borrow_rate_bps to explain the client rate and the desk financing spread.
- Dropped effective_to_date and cost_status at daily grain; kept rate_effective_from_date and added accrual_status so billing can exclude REVERSED rows.
- client_id, rates, values and cost set to confidential as client-specific pricing; isin now references the Securities Lending Benchmark and instrument_id the FIRD.

Open questions for the data owner:

- When a client short in one security is sourced from several street loans at different rates, is borrow_rate_bps a blended rate or is a row per loan required?
- Are cash-collateral (rebate) borrows normalised into an all-in fee, or should a rate_type column distinguish fee and rebate conventions?

### DP293 Repo Haircut Schedule

[Contract](gold/dp293_repo_haircut_schedule.fluid.yaml) - gold - 12 columns before review, 15 after.

- Removed sa-ccr from regs: it is the counterparty exposure method for derivatives, not a repo collateral haircut rule; Basel III (CRR haircuts, FSB floors) and SFTR remain.
- Dropped isin: a security-specific haircut breaks the collateral-type grain; issue-level overrides belong in a separate table (raised as an open question).
- Added maturity_bucket: supervisory and FSB haircuts scale with residual maturity, so a schedule without it cannot be applied to a bond.
- Renamed min_haircut_pct (a floor under stress is contradictory) to regulatory_floor_haircut_pct, the FSB/CRR minimum for uncleared SFTs, and max_haircut_pct to stressed_haircut_pct.
- Haircut percentages changed from avg to max aggregation with a 0..100 range: averaging haircuts across buckets is meaningless, max gives the conservative bucket view.
- Added fx_mismatch_addon_pct, holding_period_days and haircut_method (supervisory, own estimate, CCP, negotiated) so the margin engine can apply and explain the haircut.
- Renamed rating_floor_code to rating_grade to match the encumbrance haircut matrix; asset classes now list repo collateral types (supranational, agency, covered bond, ABS) and drop COMMODITY.
- Removed AMENDED from haircut_status: an amendment produces a new DRAFT or APPROVED version and is not a state; purpose now states the AI boundary explicitly.

Open questions for the data owner:

- Are issue-specific haircut overrides (by ISIN) held in a separate table, or must the grain be extended with isin?
- Does one schedule apply group-wide, or do booking entities and triparty agents maintain their own approved versions?

### DP294 Eligible Collateral Schedule (ECS)

[Contract](bronze/dp294_eligible_collateral_schedule_ecs.fluid.yaml) - bronze - 13 columns before review, 15 after.

- Removed bcbs-239 from regs: it governs risk data aggregation and reporting, not collateral eligibility; the EMIR margin RTS and Basel collateral rules remain.
- Dropped loan_to_value_pct, a lending concept that duplicated 100 minus haircut, and added concentration_limit_pct, the EMIR RTS Article 8 limit an ECS must carry.
- Replaced the invented credit_quality_tier (TIER_1..3) with min_credit_quality_step 1-6, the CRR credit quality step the EMIR eligibility rules are written in.
- Replaced the asset_class enum (REPO and BANK_DEPOSIT are not collateral assets) with the EMIR RTS Annex I collateral types from cash and gold to UCITS shares.
- Added margin_purpose (VM, IM, VM_AND_IM) because IM eligibility is stricter than VM under EMIR, and instrument_id and issuer_id foreign keys to the instrument and issuer masters.
- isin made an attribute since no product owns isin as its key; issuer_lei replaced by issuer_id so issuer-group concentration limits resolve through the Issuer Master.
- haircut_rate_pct renamed haircut_pct at DECIMAL(9,6) with max aggregation (never averaged); maturity bounds renamed residual maturity, the term the eligibility rules use.
- issuer_country_code made optional (cash and gold have no issuer); purpose restated as an eligibility check with an explicit no-override boundary.

Open questions for the data owner:

- Is this the house standard schedule only, or must CSA-specific negotiated schedules be represented, which requires an agreement-level grain?
- Where are superseded rule versions retained, given pk asset_id holds only the current state of each entry?

### DP295 Initial Margin (IM) Call

[Contract](silver/dp295_initial_margin_im_call.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the stored coverage_ratio_pct (a ratio held as measure:avg) with collateral_held_amount and im_requirement_amount measures and an im_coverage_ratio metric.
- Renamed im_amount to call_amount (Delivery or Return Amount IM) and added threshold_amount so each call reconciles to requirement minus threshold minus collateral held.
- Added csa_id as an fk to the Margin Agreement Master because IM calls are made under a specific IM CSA whose threshold, MTA and base currency govern the amount.
- Added pledgor_side and call_type: regulatory IM is exchanged gross in both directions, so a call must state who posts and whether it is a delivery or a return.
- Replaced simm_model_version with im_model covering ISDA SIMM 2.5 to 2.7 and the standardised schedule, since not every netting set is margined with SIMM.
- Renamed the time column effective_from_date to call_date and added due_date; dropped calculation_timestamp and previous_im_amount as derivable audit filler.
- Call status lifecycle changed to ISSUED, AGREED, PARTIALLY_AGREED, DISPUTED, SETTLED and CANCELLED to match real margin call workflow states.
- Declared the IM requirement and collateral held as snapshot measures non-additive across call dates and added four KPI metrics.

Open questions for the data owner:

- Is threshold_amount the EUR 50m regulatory threshold as allocated to this netting set, or the contractual CSA threshold?
- When the counterparty is the calculating party, is im_requirement_amount our own SIMM figure or the counterparty's stated figure?

### DP296 Variation Margin (VM) Call

[Contract](silver/dp296_variation_margin_vm_call.fluid.yaml) - silver - 12 columns before review, 16 after.

- Reduced pk to call_id: a VM call identifier is unique on its own, so counterparty_id and settlement_date in the key were redundant and misstated the grain.
- Made call_date the time column (date the call is issued), kept settlement_date as the due-date attribute and replaced mark_timestamp with valuation_date to join EOD marks.
- Replaced the prior_mark_amount and current_mark_amount attributes with exposure_amount and collateral_balance_amount measures, the two figures a CSA call is computed from.
- Renamed vm_amount to call_amount with an explicit sign convention (positive = we receive) and added agreed_amount so disputed VM can be derived.
- Added csa_id as an fk to the Margin Agreement Master and collateral_type, and replaced the dispute_indicator flag with an optional dispute_id fk to the Margin Valuation Dispute product.
- Call status lifecycle changed to ISSUED, AGREED, PARTIALLY_AGREED, DISPUTED, SETTLED and CANCELLED; WAIVED is not a margin call state (calls below the MTA are simply not issued).
- Declared exposure and collateral balance as snapshot measures non-additive across call dates and added four KPI metrics for net, receivable, agreed and disputed VM.

Open questions for the data owner:

- When the counterparty issues the call, is exposure_amount our own mark or the counterparty's stated exposure from its call notice?
- Are CCP settled-to-market VM cash flows in scope, or only bilateral CSA variation margin?

### DP297 Cash Collateral Reinvestment

[Contract](bronze/dp297_cash_collateral_reinvestment.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Added as_of_date to the pk: the row carries a market value and status that change daily, so the grain is one placement per as-of date, not one row per placement.
- Removed REPO from instrument_type because deploying cash is a reverse repo; the enum now lists real reinvestment vehicles (reverse repo, deposits, MMF, CP, CD, T-bill).
- Changed interest_rate_pct from measure:avg to an attribute: per-deal rates must be principal-weighted, so the weighted average is a derived metric from daily accrual.
- Renamed cash_amount to principal_amount and valuation_amount to market_value_amount, both snapshot measures non-additive across as_of_date; added daily_accrual_amount for the ledger.
- collateral_pool_id made an attribute because no product masters collateral pools; added legal_entity_id and instrument_id fks and cash_source to identify holder, asset and origin.
- Replaced mifid-ii and mifir with sftr: cash collateral reinvestment is an SFTR Article 4 reporting item (type, amount, rate), not MiFID conduct data.
- Dropped haircut_applied_pct (a reverse-repo trade term averaged as a measure, better held on the repo trade) to stay within 16 columns.
- Status lifecycle changed to ACTIVE, MATURED, EARLY_TERMINATED, CANCELLED and IMPAIRED; MATURING is a derived condition, not a state, and impairment is the key reinvestment risk.

Open questions for the data owner:

- Which product will master collateral_pool_id? DP311 keys pools as pool_id and DP312 as collateral_pool_id, so the fk cannot be resolved today.
- Is cash received as OTC variation margin actually routed through this reinvestment book, or only securities-lending cash collateral?

### DP298 Triparty Collateral Allocation

[Contract](silver/dp298_triparty_collateral_allocation.fluid.yaml) - silver - 13 columns before review, 16 after.

- Renamed fk triparty_transaction_id to agreement_id (owned by DP287 Triparty Repo Agreement) because no product owns triparty_transaction_id.
- Dropped collateral_pool_id (unowned key, not triparty terminology) and next_optimization_date (agents optimise continuously); added allocation_status and collateral_role instead.
- Replaced the asset_isin fk with an instrument_id fk to DP008 plus an isin attribute, because no master product owns isin on its own.
- Split the valuation into market_value_amount (pre-haircut) and collateral_value_amount (post-haircut); haircut_rate_pct became an attribute, since averaging haircuts across lines is meaningless.
- Replaced the non-standard TIER_1/TIER_2 collateral_class with collateral_type asset classes and added counterparty_id so lines can be netted and explained per counterparty.
- Renamed valuation_currency to the canonical currency_code (fk DP021), set haircut precision to DECIMAL(9,6) and marked quantities confidential.
- Added sftr to regs because triparty repo and lending collateral is SFT collateral data, and declared all values non-additive across valuation dates.
- Added four KPI metrics (market value, collateral value, effective haircut, substitution-eligible value) filtered to ALLOCATED lines.

Open questions for the data owner:

- Is the daily row the end-of-day allocation only, or does each intraday optimisation cycle produce a new allocation_id?
- Does agreement_id in DP287 also cover triparty margin segregation agreements for uncleared derivatives, or only repo?

### DP299 Margin Valuation Dispute

[Contract](silver/dp299_margin_valuation_dispute.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced netting_set_id (no owning master, derivable via the CSA) with csa_id fk to DP042 Margin Agreement Master, the agreement that legally governs the dispute.
- Added call_id fk and margin_type so each dispute links to the disputed IM or VM call and mark-to-market disputes are separated from IM model disputes.
- Renamed variance_amount to disputed_amount (the unagreed portion of the call) and removed variance_pct, a stored ratio that was being averaged.
- Added dispute_reason, business_days_outstanding and regulatory_reportable_flag so the EMIR EUR 15m and 15 business day reporting threshold can be applied.
- Corrected resolution_method: PENDING is a status, not a method; values now follow CSA dispute resolution (negotiation, market quotation, reconciliation, third-party valuation, withdrawn).
- Renamed valuation_currency to currency_code (fk DP021); declared both valuations non-additive across dispute dates and stated the sign convention.
- Removed bcbs-239 (not a dispute-log regulation) and added crr because CRR Article 285 doubles the margin period of risk after repeated long disputes.
- Added KPI metrics for outstanding and EMIR-reportable disputed amounts, mean business days outstanding and the reportable share.

Open questions for the data owner:

- Is regulatory_reportable_flag computed at EUR 15m using the ECB reference rate on dispute_date, and which business day calendar drives the 15 day count?
- When a VM and an IM call on the same CSA are disputed on the same day, are they logged as two disputes or one?

### DP300 Settlement Instruction (sese.023)

[Contract](bronze/dp300_settlement_instruction_sese_023.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Corrected the key definitions: sese.023 has no GrpHdr or PmtId; msg_id is the BAH BizMsgIdr and instr_id is the TxId, with creation_timestamp taken from BAH CreDt.
- Dropped instruction_status, which is not an element of sese.023; matching and settlement status come from the sese.024 status advice product (DP301).
- Replaced the vague settlement_reference and depository_code with trade_id (TradDtls/TradId) and depository_bic (place of settlement AnyBIC).
- Made isin and counterparty_bic plain attributes because no master owns those keys; renamed settlement_currency to currency_code (fk DP021).
- Added payment_type (APMT/FREE), securities_transaction_type (SctiesTxTp codes), trade_date and safekeeping_account_id, all real sese.023 elements consumers need.
- Renamed instruction_type to securities_movement_type (SctiesMvmntTp) and changed settlement_quantity to DECIMAL(24,6) because face amounts and fund units are not integers.
- Removed emir from regs (not a securities settlement regulation); settlement_amount made optional since free-of-payment instructions carry no cash leg.
- Relaxed ai from restricted to controlled (no pii or restricted columns) and added four cash-projection KPI metrics split by movement type.

Open questions for the data owner:

- Is the stream the bank's outbound instructions only, or also inbound sese.023 received as account servicer from clients?
- Should cancellations (sese.020) and replacements be linked here via Lnkgs, or only via the sese.024 status advices in DP301?

### DP301 Settlement Status (sese.024)

[Contract](bronze/dp301_settlement_status_sese_024.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed settlement_reference to instr_id (TxId/AcctOwnrTxId) so the fk resolves to the sese.023 instruction product DP300.
- Split the mixed status enum into ISO 20022 processing_status, matching_status and settlement_status; sese.024 carries no SETTLED value, that comes from sese.025.
- Replaced the invented failure_reason_code enum with a four-letter ISO reason_code covering the PendingReason, FailingReason and RejectionReason lists.
- Renamed settled_quantity/settled_amount to settlement_quantity/settlement_amount because SttlmQty/SttlmAmt are instructed values; quantity is DECIMAL with a quantity_type.
- Added securities_movement_type (DELI/RECE) and payment_type (APMT/FREE) so fails can be netted by direction and cash relevance.
- Renamed settlement_date to intended_settlement_date (SttlmDt is the ISD) and status_currency to canonical currency_code with an fk to DP021.
- Made isin a plain attribute (no product owns isin), renamed csd_transaction_id to account_servicer_tx_id and corrected msg_id to the BAH BizMsgIdr (sese has no GrpHdr).
- Removed emir from regs, set retention to P7Y for operational records and opened ai to controlled with an explanation-only boundary in purpose.

Open questions for the data owner:

- Should sese.025 settlement confirmations be merged into this product so consumers see settled and partially settled, or stay separate?
- Is msg_id unique across all sending CSDs and custodians, or must the sender BIC be added to the key?

### DP302 Automated Securities Lending (ASL)

[Contract](silver/dp302_automated_securities_lending_asl.fluid.yaml) - silver - 11 columns before review, 16 after.

- Renamed settlement_instruction_id to instr_id so the fk resolves to the sese.023 instruction product DP300.
- Renamed security_isin to isin as a plain attribute (no product owns isin) and added instrument_id fk to the instrument base DP008.
- Added shortfall_quantity, borrow_value_amount and borrow_fee_rate so coverage and the cost of the auto-borrow can be computed; quantities became DECIMAL(24,6).
- Replaced trigger_type CASH_SHORTFALL (ASL borrows securities, not cash) with DELIVERY_FAIL_COVER and RETURN_SHORTFALL.
- Replaced borrow_status INITIATED/MATCHED (auto-borrows are not matched) with OPEN, PARTIALLY_RETURNED, RETURNED, REVERSED and added return_date.
- Dropped fail_amount (available from DP300 via instr_id) and renamed settlement_currency to canonical currency_code with an fk to DP021.
- Added optional loan_id fk to DP286 to link the trigger to the securities loan contract it created.
- Changed kind from stream to table with near_realtime latency because rows carry a mutable borrow_status keyed by trigger_id.

Open questions for the data owner:

- Does the CSD report the fee rate per trigger, or only on the monthly lending invoice, in which case borrow_fee_rate must be derived and lagged?
- In agent-model programmes, is counterparty_id the disclosed pool lender or the ICSD itself? The principal-model convention must be stated.

### DP303 HQLA Tokenised Basket

[Contract](silver/dp303_hqla_tokenised_basket.fluid.yaml) - silver - 11 columns before review, 16 after.

- Re-grained to one row per token and as_of_date (pk token_id, as_of_date; time as_of_date) so market and collateral values are semi-additive stocks with history; issued_ts became an attribute.
- Renamed token_holder_id to legal_entity_id (fk DP001) because no product owns token_holder_id; added optional counterparty_id (fk DP007) for the pledgee.
- Replaced free-text settlement_venue with venue_code fk to the Settlement Venue Directory DP060 and added token_address (fk DP046) and chain_identifier as the ledger identity.
- Replaced total_notional_amount (fixed at issuance) with market_value_amount, collateral_value_amount and valuation_ts so the mobilisable value is current and the haircut is checkable.
- Changed token_status to ACTIVE, LOCKED, SUSPENDED, REDEEMED: ISSUED duplicated ACTIVE and LOCKED is the state that matters for mobilisation.
- Dropped maturity_date (a basket wrapper has no contractual maturity); redemption is visible as token_status REDEEMED on that date's snapshot.
- Made currency_code an fk to DP021 and added dlt-pilot-regime to regs; the token is a financial instrument under MiFID II, not a MiCA crypto-asset.
- Added four KPI metrics (circulating and unencumbered value, mobilised share) and a unique key on token_address plus chain_identifier.

Open questions for the data owner:

- Should the current day's row be refreshed intraday from ledger events, or only by the end-of-day valuation run (this decides whether near_realtime is honest)?
- Which haircut schedule governs haircut_applied_pct: the DLT platform's, the triparty agent's, or the bank's internal schedule (DP041)?

### DP304 Central Bank PSPP Lending Log

[Contract](bronze/dp304_central_bank_pspp_lending_log.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Renamed security_isin to isin as a plain attribute and added instrument_id fk to the Financial Instrument Base, because no product owns an ISIN key.
- lending_rate_pct changed from measure:avg to attr: a per-annum rate must not be averaged across loans of different size; its meaning is now read with collateral_type.
- Replaced the tautological collateral_eligible flag (every PSPP-eligible bond is Eurosystem-eligible collateral) with collateral_type CASH|SECURITIES.
- Added legal_entity_id fk, loan_settlement_amount, collateral_amount and rollover_count so collateral coverage, borrowing cost and open loans can be explained.
- Renamed amount_lent to nominal_amount and lending_currency to currency_code (canonical names); nominal is defined as a per-transaction flow, not a balance.
- Replaced the lending_status enum with the loan lifecycle PENDING|OPEN|RETURNED|RECALLED|CANCELLED (ACTIVE became OPEN, MATURED became RETURNED).
- Retention cut from P10Y to P7Y: a funding transaction log is an ordinary business record, not a regulatory or capital return.
- Purpose rewritten: PSPP securities lending is not allotted; it now names the permitted AI use (summarising open loans and collateral) and its boundary.

Open questions for the data owner:

- Are loans arranged through CSD lending programmes (Euroclear/Clearstream ASL) captured with the CSD or the underlying NCB as counterparty_id?
- Is PEPP lending included alongside PSPP, and should a programme code column distinguish them?

### DP305 Fails Mitigation Penalty (CSDR)

[Contract](silver/dp305_fails_mitigation_penalty_csdr.fluid.yaml) - silver - 11 columns before review, 16 after.

- Removed sftr from regs (penalties are CSDR settlement discipline data, not SFT reporting) and replaced the non-existent citation RTS 970/2015 with Regulation (EU) 909/2014 and 2017/389.
- Renamed settlement_instruction_id to instr_id (fk to the sese.023 Settlement Instruction product) because no product owns settlement_instruction_id.
- Added penalty_type SEFP|LMFP and debit_credit_indicator: CSDR penalties are bilateral, so paid and received amounts must be separable; counterparty_id is now mandatory.
- Replaced penalty_rate_basis_pct (a percentage) with penalty_rate_bps and added asset_liquidity_category, reference_price and failed_quantity so each amount can be recomputed.
- Renamed security_isin to isin as an attribute (no product owns an ISIN key), penalty_currency to currency_code and penalty_period_date to penalty_date; amount now DECIMAL(24,6).
- Dropped days_overdue (derivable) in favour of intended_settlement_date, and replaced the billing-style status enum with the CSD penalty lifecycle including appeal and removal.
- Added four KPI metrics (payable, receivable, net position, late-matching penalties) and an accuracy rule recomputing the penalty from quantity, price and rate.

Open questions for the data owner:

- Which CSDs feed this product (T2S, Euroclear Bank, Clearstream) and should a csd_bic column distinguish their penalty references?
- Are penalties on client-caused fails recharged to clients, and if so where is the recharge recorded?

### DP306 Collateral Substitution Request

[Contract](bronze/dp306_collateral_substitution_request.fluid.yaml) - bronze - 12 columns before review, 16 after.

- original_collateral_isin and requested_collateral_isin changed from fk to attr: no product owns an ISIN key, and two instrument fks cannot both be named instrument_id.
- Added csa_id fk to the Margin Agreement Master: the agreement decides eligibility, haircuts and the consent rule, so a request cannot be assessed without it.
- Replaced the single quantity measure with original and requested quantities (attributes) plus haircut-adjusted original and requested collateral amounts as the additive measures.
- Added requesting_party COUNTERPARTY|OWN_ENTITY because under a two-way CSA either side can request a swap; inbound and outbound requests belong in one product.
- Regs corrected to emir: CSA substitution is governed by the EMIR margin RTS; csdr applies to the resulting settlement instructions, not the request, and sftr only to SFT collateral.
- reason_code and request_status enums replaced with the real substitution workflow (delivery need, corporate action, ineligibility, limits; PENDING through SETTLED, CANCELLED, EXPIRED).
- ai changed from restricted to controlled: no personal or restricted data is present and the purpose already bounds AI to pre-checks with human acceptance.
- Dropped priority_flag (no defined SLA behind it) to stay within 16 columns; added four KPI metrics including the replacement coverage ratio.

Open questions for the data owner:

- Do GMRA/GMSLA repo and lending substitutions also flow here? If so, SFTR collateral updates apply and an SFT agreement key is needed beyond csa_id.
- Is there a contractual response deadline per CSA that should be stored so expiry can be computed?

### DP307 Substitution Acceptance

[Contract](bronze/dp307_substitution_acceptance.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed substitution_request_id to request_id so the fk matches the key owned by DP306 Collateral Substitution Request.
- Replaced approver_officer_id fk (no product owns an employee key) with a tokenized approver_user_id attribute, keeping the audit chain without raw staff PII.
- Added counterparty_id and csa_id so acceptances can be grouped by collateral giver and governing agreement, which SFTR and EMIR collateral updates both need.
- Replaced quantity_swapped with released_quantity and new_quantity: the two legs involve different securities, so a single swapped quantity is meaningless.
- Added released_collateral_amount, new_collateral_amount and currency_code so the substitute-covers-released test and the value coverage KPI can be computed.
- Added REJECTED to acceptance_status so declined substitutions are captured; dropped reversal_flag (a reversal is a CANCELLED status) and free-text approval_comments.
- Renamed settlement_executed_date to settlement_date (the contractual date of both legs, known at acceptance) and made it required.
- Added emir to regs because substitutions under an ISDA CSA are EMIR collateral updates, and stated the permitted AI use and its boundary in purpose.

Open questions for the data owner:

- Does DP042 hold GMRA and GMSLA collateral annexes as well as ISDA CSAs, or do repo and lending substitutions need a different agreement key?
- Are collateral values marked after haircut at approval time only, or re-marked at settlement so that coverage can be re-tested?

### DP308 CDM Lifecycle Event (Return)

[Contract](silver/dp308_cdm_lifecycle_event_return.fluid.yaml) - silver - 11 columns before review, 16 after.

- Removed isda-simm from regs: SIMM governs initial margin on uncleared derivatives and has no bearing on securities-loan returns; added csdr for the CSD settlement leg.
- Renamed security_isin to instrument_id (fk to the FIRD, DP008) because no product owns a bare isin key; the ISIN is resolved from the instrument master.
- Added bank_role and return_trigger so the transfer direction and the recall-versus-voluntary-return distinction can be read from the event itself.
- Added remaining_loan_quantity, non-additive with the latest event per loan, so the product actually updates loan state as the taxonomy describes.
- Replaced currency-less collateral_returned with collateral_released_amount plus returned_market_amount and currency_code so amounts can be netted and fail rates computed.
- Corrected counterparty_id (the lender only when the bank borrows), replaced ANNOUNCED with NOTIFIED (a return notice) and added CANCELLED to event_status.
- Stated the permitted AI use and its boundary in purpose.

Open questions for the data owner:

- When the bank is agent lender, is one return event booked per underlying principal or one per loan with the principal split held elsewhere?
- Is collateral_released_amount populated at notice time as an expected value or only once the collateral leg has actually settled?

### DP309 CDM Lifecycle Event (Reallocation)

[Contract](silver/dp309_cdm_lifecycle_event_reallocation.fluid.yaml) - silver - 12 columns before review, 16 after.

- Removed isda-simm from regs: SIMM covers initial margin on uncleared derivatives and does not apply to securities-loan reallocations between principals.
- Made original_principal_id and new_principal_id attributes (no product owns a principal key) and added counterparty_id for the unchanged borrower so concentration can be monitored.
- Renamed security_isin to instrument_id (fk to the FIRD, DP008) because no product owns a bare isin key.
- Renamed allocation_quantity to reallocated_quantity and added reallocated_market_amount, collateral_reallocated_amount and currency_code so value moved can be netted.
- Replaced settlement_date with effective_date and added an optional transfer_id fk to the Internal Transfer of Title, since reallocations settle only when custody accounts differ.
- Reworked reallocation_reason around real agency-lending drivers (PRINCIPAL_SALE, BORROWER_ELIGIBILITY), made it required, and dropped new_term_months, which a reallocation does not change.
- Replaced event_status values ANNOUNCED/SETTLED with PROPOSED/EFFECTIVE and stated the permitted AI use and its boundary in purpose.

Open questions for the data owner:

- How is a one-to-many split represented: one event per receiving principal (assumed here) or one event with an allocation array?
- Does a reallocation between principals with different custodians always create a DP339 transfer, or can it be a book-entry re-attribution only?

### DP310 Borrowing Limit Utilization

[Contract](silver/dp310_borrowing_limit_utilization.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed facility_currency to the canonical currency_code and made every amount column explicitly denominated in it.
- approved_limit changed from measure:max to measure:sum (a stock summed across facilities at one date), renamed approved_limit_amount; all stocks declared non-additive over as_of_date.
- Dropped the stored ratio utilization_pct; utilisation is now the ratio metric borrowing_limit_utilisation over utilised_amount and approved_limit_amount.
- Added pending_utilisation_amount, approved_excess_amount, breach_flag and limit_status so headroom and excesses can be explained, plus legal_entity_id as the lending entity.
- Replaced tenor_days and modified_date with limit_expiry_date and last_review_date, which are what credit officers actually monitor on a facility.
- Replaced uncommitted_flag with committed_flag and reset facility_type to real line types (STOCK_LOAN, REPO, MARGIN_LOAN, CREDIT_LINE, SETTLEMENT_LINE).
- Removed sftr and csdr from regs (transaction and settlement-discipline rules do not govern credit limits); added basel-iii for committed undrawn lines.
- Purpose rewritten to name the permitted AI use (explain utilisation and headroom) and its boundary (no limit setting or credit decisions).

Open questions for the data owner:

- Is pending utilisation reserved at trade date or only from intended settlement date, and does it count towards breach_flag?
- Which FX fixing converts facility-currency amounts when a counterparty's aggregate headroom is reported in base currency?

### DP311 Collateral Concentration Risk

[Contract](silver/dp311_collateral_concentration_risk.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced asset_class (not determined by the issuer at pool-issuer grain) with issuer_type, country_code and credit_quality_step, the dimensions concentration limits are actually set on.
- Dropped the stored ratios concentration_pct and haircut_applied; added market_value beside post-haircut collateral_value so concentration and effective haircut are derivable.
- pool_total_value changed from measure:sum to measure:max because it is a pool-level figure repeated on every issuer row and must never be summed across issuers.
- concentration_limit became the attribute concentration_limit_pct (a policy percentage is not additive) and excess_over_limit_value was added as the actionable measure.
- Added counterparty_id (collateral giver), pool_type and isin_count so a concentration can be traced to its arrangement and explained; dropped pool_currency_mismatch_flag as filler.
- Removed sftr and csdr from regs and added emir, whose margin RTS sets the single-issuer concentration limits on initial margin collateral.
- All value measures declared non-additive over as_of_date; ratio metric issuer_concentration_ratio and total_excess_over_limit added as the product's KPIs.

Open questions for the data owner:

- Is concentration measured on pre-haircut market value or post-haircut collateral value in each schedule, and does that differ by pool_type?
- How are issuers in the same corporate group aggregated for the single-issuer limit, and are sovereign issuers exempt?

### DP312 Wrong-Way Risk Indicator

[Contract](silver/dp312_wrong_way_risk_indicator.fluid.yaml) - silver - 12 columns before review, 16 after.

- Latency changed from intraday to daily: the pk is grained on as_of_date (DATE) and the indicator comes from the daily counterparty risk run, so intraday rows could not be keyed.
- Free-text collateral_stress_scenario replaced by scenario_id, a foreign key to the Stress Test Scenario Matrix, so every result ties to a governed scenario.
- Added wrong_way_risk_type, linked_collateral_value and total_collateral_value so collateral issued by the counterparty or its group can be quantified and excluded from credit risk mitigation.
- correlation_score changed from measure:avg to measure:max and the PDs and stressed haircut became attributes: averaging correlations, probabilities or haircuts across counterparties is meaningless.
- Renamed default_probability_stress to stressed_pd, added the base counterparty_pd and renamed haircut_at_stress to stressed_haircut_pct for clarity of units.
- Dropped alert_triggered_flag (derivable from alert_severity, which now includes NONE) and replaced the free-text recommendation with the coded recommended_action.
- Added legal_entity_id as the entity holding the exposure and collateral; all value measures declared non-additive over as_of_date and only meaningful within one scenario_id.
- Added emir to regs because the margin RTS restricts collateral issued by the posting counterparty or its group, the specific wrong-way case this product detects.

Open questions for the data owner:

- Which group definition (accounting consolidation or CRR group of connected clients) decides whether a collateral issuer is linked to the counterparty?
- Is correlation_score estimated from CDS spreads or from internal PD history, and over what look-back window?

### DP313 Margin Transit Account Balance

[Contract](bronze/dp313_margin_transit_account_balance.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Replaced creation_ts with snapshot_ts as the time column: a balance must carry its as-of instant, not the time the delivery line was first recorded.
- Renamed required_amount to call_amount and made it an attribute: it repeats on every delivery line of the same call and would double count if summed.
- Added agreed_amount (the portion of the call settling through this line) so unsettled and completion ratios are additive at any grain.
- Added legal_entity_id, csa_id, margin_type and call_direction: without booking entity, agreement, IM/VM and pay/receive direction the balance cannot be netted or explained.
- Dropped correspondent_bank_bic (no product owns that key) and ccy_conversion_flag (filler); renamed settlement_currency to canonical currency_code as an fk to the Currency Master.
- delivery_status gains INSTRUCTED and CANCELLED; settlement_method lists real rails (CASH_PAYMENT, FOP, DVP, TRIPARTY); settlement_date_expected renamed expected_settlement_date.
- Added emir to regs (margin calls on OTC derivatives fall under the EMIR margin RTS) and declared both amounts non-additive across time with four KPI metrics.
- Rewrote purpose to state the permitted AI use (explaining and prioritising unsettled deliveries) and its boundary (no settlement instruction).

Open questions for the data owner:

- Do settled lines stay in the table until the margin call is closed, or are they purged on settlement, which changes how completion is computed?
- Is securities collateral carried at post-haircut value in currency_code or at nominal, and does the CSA haircut or the internal haircut schedule apply?

### DP314 ISDA SIMM Sensitivities

[Contract](silver/dp314_isda_simm_sensitivities.fluid.yaml) - silver - 12 columns before review, 16 after.

- Moved the grain from netting set x risk class to the CRIF line (product class, risk type, qualifier, bucket, label1, label2): a risk-class total cannot be fed through SIMM weights and correlations.
- Fixed risk_category to the SIMM risk classes (Credit split into Qualifying and Non-Qualifying, Inflation folded into Interest Rate) and added product_class and risk_type as in CRIF.
- Replaced the delta, vega and curvature columns with one CRIF sensitivity_amount plus its currency and calculation-currency equivalent; the risk measure is implied by risk_type.
- Dropped total_simm_initial_margin: the IM result is the margin engine's output, not a pricing input, and storing it here makes the lineage circular.
- Dropped correlation_scenario, computation_method, historical_volatility_window_days and as_of_timestamp: SIMM correlations and calibration are fixed by ISDA, so simm_version replaces them.
- Added counterparty_id and legal_entity_id so netting sets resolve to the Counterparty Master; removed sftr and csdr from regs because SIMM covers only non-cleared OTC derivatives.
- Corrected purpose: SIMM applies to non-cleared, not cleared, derivatives; stated the permitted AI use (explaining IM drivers) and its boundary.
- Declared sensitivities non-additive across dates and across risk classes, with four unit-consistent KPI metrics (IR delta, IR vega, credit delta, FX delta).

Open questions for the data owner:

- Is trade-level CRIF retained anywhere so that IM can be attributed to individual trades, or is netting set level the only grain kept?
- Who owns the FX rate used for sensitivity_amount_calc_ccy, and is the calculation currency taken from the CSA or fixed to USD for all netting sets?

### DP315 CCP Default Fund Contribution

[Contract](bronze/dp315_ccp_default_fund_contribution.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added clearing_service_code to the pk: CCPs run separate default funds per clearing service (e.g. SwapClear, RepoClear), so ccp_id x participant x date is not unique.
- Replaced contribution_type with separate prefunded_contribution_amount and unfunded_commitment_amount measures; funded and unfunded amounts coexist on one membership.
- Dropped the stored participant_contribution_pct and made the haircut an attribute (securities_haircut_pct): ratios and haircuts are never summed or averaged across CCPs.
- Renamed fund_total_amount to members_prefunded_fund_total (Basel DF_CM) and added kccp_amount so the CRR Art. 308 default fund capital requirement K_CM is derivable.
- Replaced ccp_class (contained the garbage value CCPS) with service_asset_class and added qccp_flag, which decides between K_CM and the 1250 percent risk weight.
- Added legal_entity_id and renamed contribution_currency to canonical currency_code (fk to the Currency Master); settlement_reference became optional ccp_statement_reference.
- Removed csdr from regs (CSDR governs CSDs, not CCP default funds) and added crr; all stocks declared non-additive across dates with four KPI metrics including K_CM.
- Rewrote purpose with the permitted AI use (explaining contribution and capital changes) and its boundary (no membership or funding decisions).

Open questions for the data owner:

- Does members_prefunded_fund_total exclude the CCP's own skin-in-the-game (DF_CM per CRR Art. 308), or is it the total fund printed on the CCP statement?
- Is unfunded_commitment_amount available on every CCP statement, or must it be derived from the rulebook multiple of the funded contribution?

### DP316 Securities Lending Income Accrual

[Contract](silver/dp316_securities_lending_income_accrual.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed borrower_counterparty_id to the canonical counterparty_id and pointed it at the Counterparty Master so the borrower can be joined and netted.
- Renamed accrual_currency to currency_code as a foreign key to the Currency Master; every accrual amount and the loan value must be read in that one currency.
- Replaced free-text lending_agent_name and recall_eligible_flag with legal_entity_id (booking entity) and loan_market_value (the basis on which fees and rebates accrue).
- lending_fee_rate changed from measure:avg to an attribute: averaging contractual rates across loans is meaningless; the effective rate is derived from fee over loan value.
- Added rebate_rate, rebate_accrual, reinvestment_income_accrual and agent_fee_accrual so cash-collateralised loans and agency fee splits are represented, not only fees.
- program_type enum corrected to AGENCY|PRINCIPAL|EXCLUSIVE|MATCHED_BOOK; REPO_BASED is a repo, not a securities lending programme.
- Removed ias-18 from regs because IAS 18 was superseded by IFRS 15 from 2018; ifrs and sftr retained.
- Declared lent_quantity and loan_market_value as end-of-day snapshots that must not be summed across dates, and added four income KPI metrics.

Open questions for the data owner:

- Which day-count basis (ACT/360 or ACT/365) applies per agreement, and is it stored on the agreement master or fixed by programme?
- Do agents allocate reinvestment earnings to loans daily, or only at month-end billing so that daily reinvestment_income_accrual is an estimate?

### DP317 Custody Holding Statement (semt.002)

[Contract](silver/dp317_custody_holding_statement_semt_002.fluid.yaml) - silver - 13 columns before review, 16 after.

- Replaced settlement_status and blocked_flag with the semt.002 aggregate-balance structure: available_quantity and not_available_quantity beside quantity_held (AggtBal).
- Added statement_basis (SETT|TRAD|CONT) and quantity_type (UNIT|FAMT|AMOR) so settled and traded positions, and units and face amounts, are never mixed.
- market_price_ccy changed from measure:avg to the attribute market_price: prices are not additive and averaging them across ISINs is meaningless.
- Renamed valuation_currency to currency_code (fk Currency Master) and added bic for the place of safekeeping and legal_entity_id for the account-servicing entity.
- Dropped custodian_reference as filler and renamed statement_seq_number to report_number, the semt.002 statement report number (RptNb).
- Corrected accrued_interest: coupon interest accrued to the statement date, not dividends; declared every balance and value a date snapshot in nonadd.
- Removed sftr from regs since a custody statement is not SFT reporting; added mifid-ii for client asset statements (Delegated Regulation 2017/565 Art 63).
- Added KPI metrics for total and settled-basis holding value, available-quantity ratio and total accrued interest.

Open questions for the data owner:

- Do any custodians deliver both a SETT and a TRAD basis statement for the same account and date? If so statement_basis must join the key.
- Should the semt.002 balance breakdown by sub-balance type (LOAN, BLOK, PLED, PEND) become a separate product for the lending and collateral desks?

### DP318 Nostro Securities Reconciliation

[Contract](silver/dp318_nostro_securities_reconciliation.fluid.yaml) - silver - 12 columns before review, 16 after.

- ledger_balance_units and csd_balance_units changed from BIGINT measure:avg to DECIMAL(24,6) snapshot measures; averaging depot quantities is meaningless and BIGINT cannot hold fund units.
- variance_units made a signed difference (ledger minus CSD) instead of an absolute value so long and short breaks can be told apart; variance_amount renamed variance_market_value.
- isin demoted to an attribute because no product owns isin alone; instrument_id added as the foreign key to the Financial Instrument Base.
- Added custody_account_id (fk to the semt.002 holding statement that supplies the CSD side) and quantity_type so UNIT and FAMT balances are never added together.
- Dropped last_verified_officer_id: an employee identifier is personal data with no owning product; replaced by break_case_id and break_age_days for break ageing.
- reconciliation_status and variance_reason_code recoded to real break lifecycle states and causes; INTEREST_ACCRUAL cannot cause a securities quantity break.
- Renamed settlement_currency_code to currency_code (fk Currency Master); removed bcbs-239 and bian from regs and added mifid-ii for the client asset reconciliation duty.
- Added open-break count, open-break market value, oldest-break and explained-break KPI metrics and declared all balances non-additive across dates.

Open questions for the data owner:

- Can one custody location hold more than one nostro safekeeping account? If so custody_account_id must join the key.
- Is the ledger side compared on settled-date basis with pending settlements excluded, or on trade-date basis with in-flight instructions netted first?

### DP319 Repo Term Structure

[Contract](silver/dp319_repo_term_structure.fluid.yaml) - silver - 12 columns before review, 16 after.

- Added currency_code and collateral_basket_code to the primary key: EUR, USD and GBP curves and different GC baskets collided at the same tenor and observation time.
- Rate columns retyped from DECIMAL(9,8) with a 0.. floor to DECIMAL(12,8) with no floor: EUR repo rates were negative for years and 9,8 cannot hold rates above 9.99.
- Dropped implied_funding_rate_pct (duplicate of the mid) and undefined market_stress_flag; added traded volume-weighted rate, OIS reference rate, tenor_days and day_count_basis.
- volume_traded_units (BIGINT, described as notional) became traded_notional_amount DECIMAL(24,6); number_of_trades became trade_count summed, not count_distinct.
- Tenor enum aligned to money-market labels ON, TN, 1W to 12M; curve_point_method added to state whether a point is traded, quoted, interpolated or implied.
- Removed emir from regs because a repo curve is market data, not a derivative subject to EMIR; settlement_currency_code renamed to the canonical currency_code.
- Bid and offer defined per repo quoting convention (bid at or above offer) with a DQ rule; four KPI metrics added including the repo-OIS spread in basis points.

Open questions for the data owner:

- Is one row the consolidated house curve per currency and basket, or must quote_source join the key when several venues are captured at the same time?
- Which official basket definitions (Eurex GC Pooling, sovereign GC, US GCF) map to collateral_basket_code, and who maintains that list?

### DP320 Open Repo Rate Reset

[Contract](bronze/dp320_open_repo_rate_reset.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the rate_fixing_source enum (EONIA was discontinued in January 2022, EURIBOR is a term rate) with rate_code, an fk to the Interest Rate Master, null when the dealer sets the rate.
- Reset rates were measure:avg DECIMAL(9,8); averaging contract rates across repos and currencies is meaningless, so repo_rate_pct is a DECIMAL(12,8) attribute with fixing and spread stored beside it.
- Added legal_entity_id and side (repo or reverse repo): without them interest cannot be netted into payable and receivable or grouped by booking entity.
- Added accrual_days and day_count_basis so accrued interest can be recomputed and reconciled; dropped previous_reset_rate_pct (prior row) and the confirmation timestamp.
- Principal and cumulative accrued interest declared non-additive over reset_date (snapshots); the day's accrued interest is the only flow that sums over time.
- Replaced csdr with sftr in regs: rate changes on open repos are reportable SFTR modifications, whereas CSDR settlement discipline does not govern resets.
- reset_status enum reworded (SETTLED is a settlement state, not a reset state) to PENDING, APPLIED, CONFIRMED, DISPUTED, FAILED; settlement_currency_code renamed currency_code.
- Four KPI metrics added: principal outstanding, interest receivable, interest payable and net interest income.

Open questions for the data owner:

- Does the source book payable interest as a negative amount, or are amounts unsigned with direction taken only from side?
- For dealer-set resets, where is the notice date of the rate change held, and is it needed for the SFTR modification report?

### DP321 Manufactured Dividend

[Contract](bronze/dp321_manufactured_dividend.fluid.yaml) - bronze - 13 columns before review, 16 after.

- isin was declared an fk although no product owns isin alone; added instrument_id as fk to the Financial Instrument Base and kept isin as a regex-validated attribute.
- declared_dividend_rate_pct (a percent, measure:avg) was wrong: dividends are declared as cash per share, so it became dividend_per_share_amount DECIMAL(18,6), a per-unit attribute.
- Added legal_entity_id, side (lender or borrower) and the contractual manufactured_payment_rate_pct; renamed borrower_counterparty_id to the canonical counterparty_id.
- units_on_loan changed from measure:avg to a sum that is non-additive over ex_date (snapshot at record date) and renamed quantity_on_loan.
- Dropped record_date to stay within 16 columns (it is on the corporate action announcement); settlement_currency_code renamed to currency_code.
- Removed csdr from regs (settlement discipline does not govern income claims); retention raised to P10Y because manufactured payments are tax-relevant records.
- payment_status lifecycle reordered with DISPUTED added; latency set to daily to match the corporate actions cycle; four KPI metrics added.

Open questions for the data owner:

- Can an ordinary and a special dividend share an ex-date on the same loan? If so the key needs the corporate action reference added.
- Is manufactured_payment_rate_pct the lender's own treaty entitlement or a commercially agreed rate, and who approves rates above the lender's tax position?

### DP322 Corporate Action Collateral Block

[Contract](silver/dp322_corporate_action_collateral_block.fluid.yaml) - silver - 13 columns before review, 16 after.

- Blocked and held quantities changed from measure:avg to DECIMAL(24,6) measure:sum with nonadd over record_date, because they are stocks per event and averaging units across securities is meaningless.
- isin had no owning product so it became an attr, and instrument_id (fk to DP008 FIRD) was added as the canonical instrument link next to the collateral system's security_id.
- Added counterparty_id (fk DP007) because blocked collateral must be netted and explained per counterparty and agreement, not only per collateral set.
- Replaced free-text settlement_location_code with venue_code (fk DP060) so the CSD or ICSD holding the blocked position is a governed reference value.
- Added corporate_action_event_id to trace each block to its seev.031 announcement, and replaced the invented event labels with ISO 20022 CAEV codes such as DVCA, RHTS and MRGR.
- unblocked_quantity_units replaced by held_quantity_units, and blocked_market_value_amount with currency_code added, so blocked share and blocked value can be computed and reconciled.
- Dropped ex_date and block_reason_code as filler duplicated by the announcement and the event type; latency set to daily with P1D freshness because blocks are raised as record dates approach.

Open questions for the data owner:

- Is a row the current state of the block, overwritten on release, or must status history be kept with an as-of date for audit?
- Is collateral_set_id the triparty agent's basket identifier or the bilateral collateral account under the agreement, and are both in scope?

### DP323 Cross-Currency Repo Swap

[Contract](bronze/dp323_cross_currency_repo_swap.fluid.yaml) - bronze - 14 columns before review, 16 after.

- Spot and forward FX rates, haircut and repo rate changed from measure:avg to attr because per-trade rates cannot be averaged meaningfully without notional weighting.
- repo_rate_pct widened to DECIMAL(12,8) and haircut_pct to DECIMAL(9,6) to match the rate and percent conventions; the old DECIMAL(9,8) could not hold a rate above 9.99.
- Added repo_direction (REPO or REVERSE_REPO) because without it cash borrowed cannot be separated from cash lent and funding totals are meaningless.
- Added legal_entity_id (fk DP001) so cross-currency funding can be grouped by booking entity within the group.
- repo_principal_amount_funding renamed purchase_price_amount and repurchase_price_amount added, both GMRA terms, so the contractual interest cost is derivable at trade level.
- accrued_financing_cost dropped: a running accrual is a stock that needs an as-of date and does not fit a trade-level record keyed by repo_id alone.
- collateral_value_amount renamed collateral_market_value_amount and defined as the pre-haircut value in the collateral currency at the purchase date.
- Added sftr to regs because cross-currency repos are SFTs reportable under SFTR, and corrected counterparty_id to the internal identifier rather than an LEI.

Open questions for the data owner:

- Is the FX swap a separately booked derivative with its own UTI and EMIR report, or embedded in the repo terms with only the forward rate recorded here?
- Is the collateral a single security or a basket, and should the SFTR UTI of the repo be carried here or only on the SFTR report product?

### DP324 ETF Margin Eligibility

[Contract](silver/dp324_etf_margin_eligibility.fluid.yaml) - silver - 13 columns before review, 16 after.

- eligible_from_date added to the pk because eligibility and haircuts are versioned: one row per ETF cannot hold the effective-dated history that the eligible_from and eligible_to dates imply.
- haircut_rate_pct retyped DECIMAL(9,6) and declared nonadd (latest version wins); minimum_daily_volume_units became an attr because a threshold is a criterion, not an aggregatable measure.
- index_reference replaced by index_code (fk DP018) and fund_id (fk DP013) added so each ETF links to the Index Master and the Fund Master instead of free text.
- Added ucits_flag and replication_method because EMIR RTS 2016/2251 Art. 4 eligibility hinges on UCITS status and synthetic swap-based ETFs are commonly excluded.
- Added concentration_limit_pct so the schedule carries the per-line concentration cap that real eligibility schedules specify alongside the haircut.
- credit_rating_floor renamed underlying_rating_floor with real rating grades, because ETF issuers are not rated; the floor applies to the fund's underlying holdings.
- Dropped etf_ticker_symbol as filler (meaningless without a venue, held in the fund master) and removed csdr from regs since settlement discipline does not govern eligibility.

Open questions for the data owner:

- Who approves haircut and status changes, and should the approval reference (committee minute) be stored on each version?
- Does this schedule also govern ETFs posted to CCPs as initial margin, or do CCP eligibility lists override it?

### DP325 Rehypothecation Flag

[Contract](bronze/dp325_rehypothecation_flag.fluid.yaml) - bronze - 13 columns before review, 15 after.

- Removed gross_collateral_held_amount, rehypothecated_amount and available_for_reuse_amount: daily balances do not belong in a legal-terms table keyed by agreement.
- Added effective_from_date to the primary key so amended reuse terms are versioned rather than overwritten.
- Dropped haircut_adjustment_on_reuse_pct (not a real agreement term) and added SFTR Article 15 consent evidence: reuse_consent_date and reuse_risk_disclosure_flag.
- Added agreement_type and collateral_arrangement_type (title transfer vs security collateral) because reuse rights depend on them; IM CSAs never permit reuse.
- Added legal_entity_id (fk to Legal Entity Master) and reuse_cap_ratio for the indebtedness-multiple caps used in prime brokerage agreements.
- Renamed settlement_currency_code to currency_code and made max_rehypothecation_amount additive only across agreements at one version date.
- Replaced csdr, bcbs-239 and bian in regs with sftr, emir and mifid-ii, the rules that actually govern collateral reuse and client asset use.

Open questions for the data owner:

- Is the prime brokerage reuse cap maintained here as reuse_cap_ratio, or only in the prime brokerage system of record?
- Are suspensions of reuse rights (counterparty default, dispute) recorded as new versions here or in a separate event log?

### DP326 Client Asset Segregation (CASS)

[Contract](silver/dp326_client_asset_segregation_cass.fluid.yaml) - silver - 12 columns before review, 15 after.

- Reframed the measures as the CASS reconciliation: internal client record value against the bank or custodian statement with a signed difference, replacing the encumbered/unencumbered split.
- Added asset_category (client money vs custody assets), custodian_bic and an optional counterparty_id (fk to Counterparty Master) so shortfalls can be located and attributed.
- Replaced the ambiguous segregation enum with INDIVIDUAL, OMNIBUS and UNSEGREGATED, the terms used by CASS 6, CSDR Art. 38 and EMIR Art. 39.
- Renamed compliance_flag to compliance_status with SHORTFALL and EXCESS outcomes, and breach_notification_required to fca_notification_required.
- Added assets_under_right_of_use_value for the CASS 9 prime brokerage daily report and dropped the vague csd_reference column.
- Removed emir from regs and added fca-cass: CASS 6/7 and MiFID II Art. 16 govern client asset segregation, CSDR Art. 38 the custody account structure.
- Declared all values as daily stocks (non-additive across dates) and added shortfall, coverage and right-of-use KPI metrics.

Open questions for the data owner:

- External custody reconciliations may be monthly (CASS 6.6): on days without one, does external_record_value carry forward the last statement or stay null?
- Are prime brokerage right-of-use values sourced from the collateral system per client, or apportioned from the omnibus custody account?

### DP327 Unencumbered Asset Inventory

[Contract](silver/dp327_unencumbered_asset_inventory.fluid.yaml) - silver - 12 columns before review, 16 after.

- Added custody_location_code to the primary key: whether an asset can be pledged immediately depends on the depot where it sits, and one asset can sit in several.
- Turned the isin fk (no product owns isin alone) into an attribute and added instrument_id as fk to the Financial Instrument Base.
- Replaced fair_value_per_unit (measure:avg) with the attribute market_price: unit prices are never averaged across positions.
- Added available_market_value and pledgeable_value_after_haircut as summable measures, replacing the row-level haircut_pct that could not be aggregated.
- Dropped clearing_venue (an unencumbered asset is not tied to one clearing house) and added asset_class and hqla_level so treasury can group by liquidity quality.
- Changed quantities from BIGINT to DECIMAL(24,6) to carry bond nominal amounts and fractional fund units.
- Declared every quantity and value as a snapshot stock, non-additive across inventory_ts, and added crr to regs for asset encumbrance and LCR use.

Open questions for the data owner:

- Are assets in transit (pending settlement) excluded from available_quantity, or shown within encumbered_quantity?
- Which price feeds market_price intraday: the last EOD valuation (DP250) or a live market data snapshot?

### DP328 Asset Encumbrance Ratio

[Contract](gold/dp328_asset_encumbrance_ratio.fluid.yaml) - gold - 11 columns before review, 16 after.

- Dropped stored asset_encumbrance_ratio_pct (measure:avg): a ratio must never be summed or averaged; numerator and denominator are now stored and the ratio is a metric.
- Replaced total_assets_market_value with the EBA F 32 components: carrying amounts of encumbered and unencumbered assets plus fair values of encumbered and available collateral received.
- Added encumbered_assets_and_collateral_amount and total_assets_and_collateral_amount so the CRR asset encumbrance ratio is computed exactly as the EBA defines it.
- Added matching_liabilities_carrying_amount (F 32.04 sources of encumbrance) and unencumbered_hqla_carrying_amount to explain over-collateralisation and free liquidity.
- Added consolidation_scope to the primary key: solo and consolidated rows for the same entity and date would otherwise collide.
- Dropped source_gl_batch_id, an fk that no product owns; added lei as the external filing identifier referencing the LEI directory.
- Renamed regulatory_threshold_pct to encumbrance_limit_pct (it is an internal risk-appetite limit, not a regulatory threshold), typed DECIMAL(9,6) with range 0..100.
- Removed emir from regs and added crr; all balance amounts declared non-additive across dates; freshness tightened from P31D to P2D to match daily latency.

Open questions for the data owner:

- Are rows period-end values or the 12-month rolling medians that Pillar 3 templates EU AE1-AE3 require?
- Does collateral received include own debt securities issued other than covered bonds and ABS, as F 32.02 requires?

### DP329 Sponsored Repo Execution

[Contract](bronze/dp329_sponsored_repo_execution.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Changed the time column from settlement_date to execution_ts and dropped as_of_date and trade_date: an execution record is timed by when the trade was done.
- Replaced sponsor_bic (an fk no product owns) with legal_entity_id for the sponsoring member and added ccp_id referencing the CCP master.
- Replaced security_isin with instrument_id referencing the instrument master; US Treasury and agency collateral is CUSIP-identified and ISIN is derived there.
- Replaced margin_call_status, a lifecycle state that does not belong on an execution record, with trade_status carrying FICC comparison and settlement states.
- Added direction (REPO or REVERSE_REPO from the sponsored member's side), maturity_date, repurchase_price_amount and collateral_delivered_amount to net, price and explain trades.
- Renamed quantity to par_amount DECIMAL(24,2): Treasury and agency collateral is expressed as face amount, not units.
- Retyped repo_rate_pct to DECIMAL(12,8) with no lower bound (special collateral can trade negative) and kept it as an unweighted average measure only.
- Removed emir, sftr and iso-20022 from regs for a US-cleared product; kept basel-iii (leverage-ratio netting drives sponsored repo) and added sec-17ad-22.

Open questions for the data owner:

- Does the feed include done-away sponsored trades executed with a third-party dealer, and if so which column identifies the executing dealer?
- Are trade_status transitions overwritten in place, or should a lifecycle history be kept for margin dispute evidence?

### DP330 Peer-to-Peer Repo Match

[Contract](bronze/dp330_peer_to_peer_repo_match.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced initiating_counterparty_id and responding_counterparty_id (fks no product owns, with vague roles) by cash_lender_lei and cash_borrower_lei, the LEIs SFTR requires.
- Replaced matching_platform_id with venue_mic referencing the MIC directory: an EU multilateral repo matching system is an MTF or OTF and carries a MIC.
- Added uti referencing the UTI master because every SFTR-reportable repo needs one, and maturity_date for the repurchase leg.
- Renamed security_isin to the canonical isin and quantity to nominal_amount DECIMAL(24,2): bond collateral is delivered by face value, not units.
- Renamed cash_exchanged to cash_amount and added repurchase_price_amount and collateral_delivered_amount so interest and collateralisation can be derived.
- Retyped repo_rate_pct to DECIMAL(12,8) and removed the 0.. floor: euro repo rates traded negative for years.
- Replaced DEFAULT in settlement_status with INSTRUCTED, FAILED and CANCELLED, the states a custodian actually observes.
- Removed emir from regs (repos are securities financing, not EMIR derivatives); sftr and iso-20022 (auth.052 TR reporting) retained.

Open questions for the data owner:

- Which party generates the SFTR UTI for a P2P match: the platform, the cash lender or the custodian?
- Does the platform send one record per match, or one per client side, when both participants custody with the bank?

### DP331 Smart Contract Payment Obligation

[Contract](gold/dp331_smart_contract_payment_obligation.fluid.yaml) - gold - 11 columns before review, 16 after.

- Renamed cdm_event_reference to event_id and added trade_id so the triggering CDM business event resolves to DP243 and DP242 instead of a reference no product owns.
- Added legal_entity_id and payment_direction: without the obligated entity and the pay/receive side the amounts can neither be netted nor reconciled to RTGS.
- Added contract_id, settlement_rail, value_date and uetr to link each obligation to its smart contract, its settlement route and the ISO 20022 payment it produced.
- Changed kind from stream to table: payment_status is mutable, so an event stream would double count amounts unless deduplicated per obligation.
- Dropped settlement_confirmations (summing block confirmations is meaningless) and dlt_network_name (derivable from contract_id); dlt_tx_hash became transaction_hash, an fk to DP353.
- Fixed currency_code: it is the ISO 4217 settlement currency (fk to DP021), not a token identifier; tokenised cash settlement is expressed through settlement_rail.
- Refined obligation_type to the payment types that CDM events actually produce in the repo, lending and margin space, and added four KPI metrics with a currency-aware AI instruction.

Open questions for the data owner:

- Is obligation_amount the contractual amount at trigger time or the amount actually transferred on-ledger after rounding or partial execution?
- Which product is the system of record for event_id when the trigger is a margin call rather than an execution or lifecycle event?

### DP332 Tokenized Collateral Lock

[Contract](bronze/dp332_tokenized_collateral_lock.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed the restricted class and encrypted sensitivities: lock ids, token addresses and hashes are public ledger data, so the product is confidential with controlled AI access.
- Replaced unowned fks: collateral_asset_id is now asset_id (DP294), pledge_agreement_id is csa_id (DP042), collateral_token_address is token_address plus chain_identifier (DP046).
- Split the conflated custodian_party_id into legal_entity_id (pledgor) and counterparty_id (secured party) so locks can be grouped by agreement and counterparty.
- Added locked_quantity, pledge_amount (value at lock creation) and currency_code: without them the register cannot answer how much collateral is encumbered.
- Replaced unlock_authorized_party (no owner) and free-text unlock_conditions with a release_authority dimension; added release_ts and transaction_hash (fk DP353) for audit.
- Dropped hash_algorithm and hash_value: the ledger transaction hash is the cryptographic proof of the freeze, and the certificate hash duplicated it without a defined source.
- Extended lock_status with PENDING and ENFORCED, added four KPI metrics and an AI instruction to filter ACTIVE locks and never add values across currencies.

Open questions for the data owner:

- Is pledge_amount revalued daily by the platform or fixed at lock creation, and is it quoted before or after the agreement haircut?
- Does the platform allow partial release of a lock, which would require a released_quantity column and a lock-level history rather than in-place updates?

### DP333 Repo Netting Matrix

[Contract](silver/dp333_repo_netting_matrix.fluid.yaml) - silver - 12 columns before review, 16 after.

- Swapped the gross amount definitions: a repo is cash borrowed (liability) and a reverse repo is cash lent (asset); the draft had them backwards.
- Removed security_isin and maturity_profile: a netting set holds many ISINs and maturities, so neither can be a non-key attribute at netting-set grain.
- Replaced net_exposure_amount and the IFRS 9 netting_adjustment with offset_amount under IAS 32, plus leverage_netting_amount (CRR Art. 429b) and collateral fair values for IFRS 7.
- Dropped consolidation_scope, which would duplicate rows per scope inside the pk, and added intragroup_flag so consolidated views can eliminate group sets.
- Added counterparty_id, ccp_id, master_agreement_type and enforceability_opinion_flag: offsetting is only valid per counterparty under an enforceable agreement.
- Defined currency_code as the entity reporting currency so one row per netting set holds translated amounts and the pk stays valid for multi-currency sets.
- Fixed regs (ias-32 and ifrs-7 replace ifrs-9; emir and sftr do not govern netting), set fresh to P2D for a daily product and declared all six measures non-additive over as_of_date.
- Added four KPI metrics: gross repo total, offset total, balance sheet offset ratio and leverage netting total.

Open questions for the data owner:

- Are amounts translated to the entity reporting currency at the closing rate, and is translation done before or after the IAS 32 offset is measured?
- Is a netting set defined per counterparty and master agreement only, or also split by settlement date and currency as the IAS 32 net settlement test requires?

### DP334 Buy-in Execution Event

[Contract](bronze/dp334_buy_in_execution_event.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Changed execution_price from measure:avg to attr because an unweighted mean of prices across instruments is meaningless; the weighted price is now a ratio metric of total_cost over quantity.
- Added legal_entity_id, loan_id and bank_role so each buy-in can be attributed to the bank entity, the securities loan whose return failed and the direction of the charge.
- Replaced the invented fail_reason enum with ISO 20022 sese.024 failing reason codes (LACK, CLAC, MONY, CMON, LATE, LINK, CYCL, OTHR) in fail_reason_code.
- Added buy_in_status because partial, failed and cancelled buy-ins and cash compensation are real CSDR outcomes that change how quantity and cost may be summed.
- Added price_difference_amount, the buy-in price differential charged to the failing party, which is the figure finance actually recovers or pays.
- Renamed settlement_date to intended_settlement_date (the CSDR term) and dropped the optional csd_reference to stay within 16 columns.
- Sharpened purpose to one permitted AI use and added four KPI metrics: total cost, differential payable, differential receivable and weighted buy-in price.

Open questions for the data owner:

- Should the CSD settlement reference of the buy-in delivery leg be captured to reconcile against sese.024 status messages?
- When a buy-in fails and cash compensation is paid, is the compensation carried in price_difference_amount or booked elsewhere?

### DP335 Cash Reinvestment Yield

[Contract](silver/dp335_cash_reinvestment_yield.fluid.yaml) - silver - 11 columns before review, 16 after.

- Redefined the grain: fund_id is the lending fund whose cash collateral pool is reinvested, not a money market fund vehicle, so balances, income and rebate reconcile per pool.
- Replaced the unowned fk fund_manager_id with legal_entity_id (owned by DP001) and made reference_rate_code an fk rate_code to the Interest Rate Master, fixing the invented ESTER code.
- Added reference_rate_value, rebate_expense and rebate_rate; without the benchmark fixing and the rebate paid to borrowers the net spread this product exists for cannot be derived.
- Renamed yield_earned to gross_reinvestment_income and added valuation_gain_loss so total return separates accrued income from mark-to-market on the reinvestment holdings.
- Changed gross_yield_rate from measure:avg to attr DECIMAL(12,8) and removed the malformed range rule; negative yields are valid and the rate is derivable as income over balance.
- Changed counterparty_count from measure:count_distinct (a distinct count of an integer) to attr and renamed duration_days to wam_days, the weighted average maturity used for cash pools.
- Replaced deployed_amount with reinvested_cash_amount as a stock at close (the SFTR re-invested cash amount), added closing_balance, and declared all balances non-additive over time.
- Added sftr to regs because re-invested cash amount and reinvestment rate are reportable re-use data under SFTR; kept ifrs for income recognition.

Open questions for the data owner:

- Is fund_id the beneficial-owner lending fund whose pool is reinvested, or the money market fund vehicle? The spec now assumes the former.
- Are repo and deposit reinvestments in scope alongside money market funds, requiring an SFTR reinvestment type split of reinvested_cash_amount?

### DP336 Securities Lending Benchmark

[Contract](bronze/dp336_securities_lending_benchmark.fluid.yaml) - bronze - 10 columns before review, 14 after.

- Removed mifid-ii from regs; vendor securities lending benchmarks are licensed market data, not MiFID II conduct or transparency data.
- Replaced the invented vendor enum (MARKIT, REFINITIV, BLOOMBERG) with the actual securities finance data vendors S&P Global Markit, EquiLend DataLend and FIS Astec.
- Added on_loan_value, lendable_value, on_loan_quantity and lendable_quantity as non-additive snapshots so utilisation is a ratio metric instead of a stored percentage.
- Renamed borrowing_rate_bps to vwaf_bps (the vendor's volume weighted average fee) and lending_rebate_bps to rebate_rate_bps, both DECIMAL(12,8) rates that are never summed.
- Dropped collateral_type, which contradicted the two-rate design and would have broken the isin plus benchmark_date key, and the undefined vendor_quality_flag.
- Added cost_to_borrow_score (the vendor's 1 to 10 daily cost-to-borrow score) and an optional instrument_id fk so rows join to the Financial Instrument Base.
- Set latency to daily because vendor files arrive T+1, and renamed last_update_ts to vendor_publish_ts and sample_size_trade_count to loan_transaction_count.

Open questions for the data owner:

- Is more than one vendor licensed concurrently? If so data_vendor_code must join the primary key or the feeds be merged into one golden rate.
- Does the vendor licence permit storing derived internal-versus-benchmark spreads for the full 7-year retention period?

### DP337 Agency Lending Split

[Contract](silver/dp337_agency_lending_split.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed agent_bank_id to legal_entity_id (fk DP001) because no product owns agent_bank_id and Finance needs the booking entity of the agent lender.
- Renamed beneficial_owner_id to fund_id (fk DP013 Fund Master) so the lending principal resolves to an owned key, consistent with DP335 Cash Reinvestment Yield.
- Added counterparty_id (borrower) and instrument_id so revenue can be netted and explained by borrower and by security.
- Added billing_period so Finance can recognise revenue in the period it was earned rather than on the later settlement date.
- Added lending_fee_amount, rebate_amount and reinvestment_income_amount because revenue on cash-collateralised loans is reinvestment income less rebate, not a fee.
- Dropped finance_batch_id (no owning product, operational artefact) and split_calculation_method (contract metadata) to stay within 16 columns.
- Gave billing_status a real lifecycle enum and changed commission_rate_pct to DECIMAL(9,6) per the percent convention.
- Added four KPI metrics and a sum-of-parts DQ rule requiring gross revenue to equal agent commission plus owner net share.

Open questions for the data owner:

- Are reversals recorded as a status change on the original row or as a negative offsetting row with a later settlement_date?
- Is reinvestment income allocated to loans pro rata by cash collateral balance, and is it split at the same rate as intrinsic fees?

### DP338 Proxy Voting Election (Lent Shares)

[Contract](bronze/dp338_proxy_voting_election_lent_shares.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced mifid-ii with srd-ii in regs: recall-to-vote is governed by the Shareholder Rights Directive II engagement rules, not MiFID II conduct rules.
- Renamed portfolio_id to fund_id (fk DP013) and borrower_id to counterparty_id (fk DP007) because no product owns the original keys.
- Added loan_id (fk DP286) so each recall instruction ties to the specific loan being recalled.
- Added meeting_date and record_date; without them the recall deadline cannot be validated and voting eligibility cannot be assessed.
- Renamed lent_quantity to recalled_quantity and added returned_quantity so recall completion can be measured.
- Replaced acknowledged_flag with a recall_status lifecycle enum and made vote_instruction an enum dim instead of free text.
- Renamed execution_report_ref to vote_confirmation_ref, referencing the ISO 20022 seev.007 vote execution confirmation.
- Added four KPI metrics (recalled, returned, return rate, unreturned shares) and two DQ rules on date ordering and completeness.

Open questions for the data owner:

- Is one instruction raised per loan and borrower, or one per meeting covering several loans, which would change the grain?
- Should the vote actually cast (from seev.007) be stored here or in a separate proxy voting product?

### DP339 Internal Transfer of Title

[Contract](bronze/dp339_internal_transfer_of_title.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced from_sub_position_id and to_sub_position_id fks (no owning product) with from_client_account_id and to_client_account_id dims aligned to the CASS client account identifier.
- Dropped approver_id (personal data with no owning product) in favour of approval_workflow_ref; the approver identity stays in the custody workflow system.
- Replaced transfer_cost, which internal book entries rarely carry, with transfer_value_amount and currency_code because CSDR Article 9 requires the value of internalised settlement.
- Added legal_entity_id (fk DP001) as the settlement internaliser that reports the transfer, plus transfer_status and settled_ts so failed internalised settlements are visible.
- Renamed settlement_reference to related_transaction_ref because an internalised transfer has no CSD instruction; it references the loan, trade or collateral event instead.
- Changed transfer_quantity to DECIMAL(24,6) so bond nominal amounts as well as share counts fit.
- Extended transfer_type with CLIENT_SALE, REPO_DELIVERY, REPO_RETURN and OTHER to cover the CSDR internalised settlement categories.
- Added four KPI metrics on settled, failed and instructed value and the fail rate, plus two DQ rules on account pairing and settlement timestamps.

Open questions for the data owner:

- Are house (proprietary) positions inside the omnibus represented as a client account id, and if so which one?
- Is transfer_value_amount taken from the same EOD price source as DP250 so Article 9 values reconcile?

### DP340 Triparty Exposure Match

[Contract](silver/dp340_triparty_exposure_match.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed broker_counterparty_id to the canonical counterparty_id so it resolves to the Counterparty Master.
- Replaced fk triparty_agent_id, which no product owns, with triparty_agent_bic, an attribute validated by a BIC regex.
- Dropped stored variance_pct (measure:avg of a ratio with a malformed range rule); coverage and break share are now ratio metrics.
- Added agent_exposure_amount so the match compares our exposure with the agent's agreed exposure, not only with allocated collateral.
- Renamed allocated_basket_amount to allocated_collateral_value and defined it as the post-haircut value reported by the agent.
- Added legal_entity_id, exposure_type (ISO 20022 codes), collateral_role and tolerance_amount so breaks can be grouped and explained.
- Declared all exposure and collateral measures non-additive over reconciliation_ts; variance_amount is now signed, ours minus agent.
- Added sftr to regs (the triparty agent is an SFTR field) and rewrote purpose to state the permitted AI use and its boundary.

Open questions for the data owner:

- Does principal_exposure_amount include accrued repo interest and the contractual margin ratio, or bare principal only?
- Which agent report is authoritative intraday: pushed colr.022 messages or the agent portal end-of-cycle extract?

### DP341 Over-collateralization Buffer

[Contract](silver/dp341_over_collateralization_buffer.fluid.yaml) - silver - 12 columns before review, 16 after.

- Dropped stored over_collateral_pct (measure:avg with a malformed range rule); over-collateralisation is now a ratio metric of two measures.
- Replaced vague risk_committee_approval_flag with buffer_status and added policy_buffer_target_amount so the buffer is judged against a stated target.
- Added legal_entity_id, agreement_type and collateral_direction so excess can be grouped by booking entity and read as posted or received.
- Added collateral_market_value and defined total_collateral_pledged as post-haircut value so the effective haircut is visible.
- Replaced invented margin_calculation_method values (STANDARD, VaR, STRESSED) with real methods: MTM, SIMM, SCHEDULE, CCP_MODEL, HAIRCUT.
- Declared all amounts non-additive over as_of_date and defined over_collateral_amount as signed, negative meaning a shortfall.
- Set primary_collateral_type sensitivity to internal (a classification, not a figure) and added sftr to regs for GMRA and GMSLA agreements.
- Rewrote purpose to state the permitted AI use (explain buffer moves, flag agreements below target) and its boundary.

Open questions for the data owner:

- Is required_margin_amount net of CSA threshold and MTA, and does it combine IM and VM for agreements that carry both?
- Is policy_buffer_target_amount set per agreement by the margin committee or derived from a group-wide percentage of the requirement?

### DP342 Minimum Transfer Amount (MTA)

[Contract](bronze/dp342_minimum_transfer_amount_mta.fluid.yaml) - bronze - 10 columns before review, 15 after.

- Removed csdr from regs: settlement discipline does not govern minimum transfer amounts; the EMIR margin RTS does.
- Added effective_from_date to pk so successive MTA versions (SUPERSEDED, ACTIVE) of one agreement no longer collide on the same key.
- Replaced unowned fk source_agreement_ref with csa_id referencing the Margin Agreement Master (DP042).
- Split mta_amount into our_mta_amount and counterparty_mta_amount because a CSA elects a separate MTA for each party.
- Added agreement_type, regulatory_csa_flag, rounding_amount and amendment_ref so the EMIR cap can be tested and each version traced to its amendment.
- Declared MTA amounts non-additive over effective_from_date and limited summing to active versions in one currency through the metrics.
- Rewrote purpose to state the permitted AI use (explain suppressed calls, flag cap breaches) and forbid any threshold change.

Open questions for the data owner:

- For GMRA and GMSLA agreements, is the MTA taken from the Annex I or Schedule elections or from an internal operational tolerance?
- When a CSA states a single MTA for both parties, is it loaded into both columns or only into counterparty_mta_amount?

### DP343 Independent Amount (IA)

[Contract](bronze/dp343_independent_amount_ia.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Added ia_posting_party and effective_from_date to pk: each party to an agreement can have its own IA and terms are versioned, so the old key could not hold both sides or superseded rows.
- Replaced ambiguous ia_direction (PARTY_A/PARTY_B/BILATERAL) with ia_posting_party COUNTERPARTY|OWN_ENTITY expressed from the booking entity's perspective.
- Added ia_basis and ia_percentage because IA is often a percentage of transaction notional rather than a fixed amount, and the margin engine must know which applies.
- Added csa_id fk to the Margin Agreement Master and agreement_type so the IA links to the threshold, MTA and eligible collateral terms of the same credit support document.
- Added margin_approach (ISDA 2018 IM CSA/CSD election) because it decides whether contractual IA stacks with, is allocated against, or is compared to regulatory IM.
- Dropped collateral_type (eligibility is a CSA schedule term, not an IA term) and last_verified_date (filler); added legal_document_ref for explainability.
- Removed csdr and isda-simm from regs: settlement discipline does not govern IA terms and SIMM is a calculation model, not a regulation; kept emir.
- Declared ia_amount non-additive across effective dates and posting parties, made currency_code an fk, and re-scoped purpose from secured lending to CSA margin terms.

Open questions for the data owner:

- Does Legal supply per-transaction IA (percentage of notional in confirmations) as separate rows, or only agreement-level elections?
- Which system is golden source for the Margin Approach election, and is it captured for every IM CSA/CSD in scope?

### DP344 Collateral Velocity

[Contract](silver/dp344_collateral_velocity.fluid.yaml) - silver - 10 columns before review, 15 after.

- Replaced stored ratios velocity_ratio and substitution_frequency_pct (measure:avg of a rate is meaningless) with numerator and denominator measures and ratio metrics.
- Replaced isin fk with instrument_id fk to the Financial Instrument Base: no product owns isin as its sole key, and ISIN stays reachable through the instrument master.
- Added market_value, reused_market_value and reuse_permitted_flag so the FSB and SFTR collateral re-use rate can be computed on re-use-eligible value.
- Replaced days_outstanding (a stored average) with days_in_inventory asset-days so mean time between substitutions and velocity per asset-day are derivable.
- Added legal_entity_id, pool_id, collateral_asset_class, collateral_source and currency_code, the dimensions needed to group, net and explain velocity.
- Declared market values and the trailing-window counts non-additive across measurement dates (overlapping windows) and values across currencies; dropped last_updated_date as filler.
- Replaced csdr with sftr in regs: SFTR Article 15 governs re-use of collateral, CSDR settlement discipline does not govern this analytic; kept bcbs-239.

Open questions for the data owner:

- Is the measurement window a trailing 30 calendar days or month-to-date, and is it identical for reuse_count, substitution_count and days_in_inventory?
- Does reused_market_value include deliveries to CCPs as margin and triparty allocations, or only bilateral re-pledges?

### DP345 Settlement Cut-off Matrix

[Contract](bronze/dp345_settlement_cut_off_matrix.fluid.yaml) - bronze - 10 columns before review, 15 after.

- Added effective_from_date to pk so cut-off changes (for example T2S schedule updates and the EU move to T+1) are versioned instead of overwritten.
- Replaced the closed settlement_system_code enum (unverifiable LT_CVPS, T2S is a platform not a CSD, DTC, CREST and Clearstream missing) with a regex-validated code.
- Corrected settlement_type to the T2S instruction types DVP|FOP|DWP|PFOD: TRIPARTY and OTC are not settlement types that carry a CSD cut-off.
- Replaced cut_off_time_utc with local-time deadlines plus an IANA time_zone: CSD deadlines are published in market local time and a fixed UTC value breaks at daylight-saving changes.
- Split the single cut-off into instruction_deadline_local (custodian or CSD acceptance) and settlement_cut_off_local (platform cut-off) and added night_time_settlement_start_local.
- Dropped settlement_window_minutes (measure:sum of a duration is meaningless and the window is derivable) so the product is pure reference data with no measures.
- Replaced vague csd_identifier with bic fk to the BIC master, made currency_code an fk, and added standard_settlement_cycle, same_day_settlement_flag and source_document.

Open questions for the data owner:

- Is the golden source for deadlines the CSD-published schedule or the sub-custodian SLA, and who approves a DRAFT version into ACTIVE?
- Should settlement_system_code align to venue_code in the Settlement Venue Directory (DP060) so holiday calendars can be joined?

### DP346 Target2-Securities Auto-Collateral

[Contract](bronze/dp346_target2_securities_auto_collateral.fluid.yaml) - bronze - 10 columns before review, 16 after.

- Fixed the grain: the pk means one row per party, DCA and settlement day, so per-credit fields (credit_generation_ts, credit_status, maturity_date) were replaced by daily snapshot fields.
- Added the T2S concepts the draft lacked: collateralisation_type (central bank vs client), collateralisation_procedure (repo, pledge, pledge sub), CMB limit, on-flow split, relocation and peak usage.
- Renamed collateral_pledged_amount to collateral_value_mobilised_amount because NCBs use repo or pledge procedures, and defined it post-haircut in the DCA currency.
- Declared limit, outstanding credit and peak utilisation as end-of-day stocks (nonadd over settlement_date); generated, on-flow and relocated credit stay daily flows.
- Removed csdr from regs: auto-collateralisation is NCB intraday credit governed by the ECB TARGET Guideline, not CSD settlement-discipline data.
- Made currency_code a foreign key to the Currency Master and added KPI metrics for peak limit utilisation, relocation rate, on-flow share and reimbursed total.
- Rewrote purpose with a concrete permitted AI use and its boundary; kept clearing_account as the key name but defined it as the T2S dedicated cash account.

Open questions for the data owner:

- Does the feed include client-collateralisation rows (secondary CMBs of the bank's clients), or only the payment bank's primary CMB?
- Is peak_credit_utilised_amount taken from the T2S limit-utilisation journal or derived from our own intraday snapshots?

### DP347 LCH Repoclear Margin

[Contract](bronze/dp347_lch_repoclear_margin.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Fixed the grain: margin_type was a dim outside the pk, so IM and VM rows for one account and day would collide; margin components are now separate measures per member, account and date.
- Replaced the internal portfolio_type classification with the EMIR account segregation type (house, omnibus client, individual client) and added ccp_id to separate LCH Ltd from LCH SA.
- Dropped haircut_applied_pct (an averaged haircut is meaningless at account level) and concentration_charge; added post-haircut collateral_value_amount, cash_collateral_amount and total requirement.
- Replaced the invented status enum with call_status (NONE, ISSUED, SETTLED) and added margin_call_amount and gross_notional_cleared_amount so calls and IM rates can be analysed.
- Declared requirement, add-on, collateral and notional amounts as end-of-day stocks (nonadd over as_of_date); variation margin and margin calls stay daily flows.
- Set regs to emir and sftr (CCP margin data feeds SFTR Table 3 margin reporting) and removed csdr and bcbs-239, which do not govern this data.
- Added KPI metrics for margin coverage, collateral excess or deficit, initial margin rate and cash collateral share, plus foreign keys to the CCP and Currency masters.

Open questions for the data owner:

- Are LCH Ltd and LCH SA statements both loaded, and is clearing_account unique across the two CCPs or only within ccp_id?
- Is variation_margin_amount the day's signed VM cash settlement or the cumulative VM balance shown on the LCH statement?

### DP348 BNY Mellon Triparty Feed

[Contract](bronze/dp348_bny_mellon_triparty_feed.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Removed pci-dss and csdr from regs (card-data and CSD rules do not govern a triparty collateral feed) and replaced them with sftr and emir, which do.
- Added the dimensions needed to explain the numbers: counterparty_id, agreement_id, collateral_role (giver or taker), deal_type and allocation_status.
- Replaced collateral_total_value and securities_component_value with required_collateral_value_amount (RQV), collateral_market_value_amount and post-haircut collateral_value_amount.
- Dropped api_response_code as ingestion noise; renamed data_quality_flag to valuation_status and substitution_activity_flag to substitution_in_progress_flag with precise definitions.
- Declared all collateral amounts as snapshot stocks (nonadd over valuation_ts) and added KPI metrics for coverage ratio, excess or deficit, effective haircut and cash share.
- Added foreign keys to the Counterparty Master, Triparty Repo Agreement and Currency Master, and rewrote purpose with a concrete AI use and boundary.

Open questions for the data owner:

- Is portfolio_id a BNY deal-level collateral account or a counterparty-level grouping of deals, and is it stable across rollovers?
- Does the feed report amounts in the deal currency or converted to a base currency, and at which FX rate?

### DP349 Euroclear Triparty Feed

[Contract](bronze/dp349_euroclear_triparty_feed.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Replaced pci-dss and csdr in regs with sftr and emir: the feed values SFT and initial-margin collateral, not card data or CSD settlement instructions.
- Added legal_entity_id, counterparty_id and collateral_role so each portfolio is tied to both parties and to whether the bank gives or receives the collateral.
- Added exposure_amount and required_collateral_value so coverage, excess and shortfall can be computed instead of reading an unexplained total.
- Added transaction_type to separate repo, securities lending and initial-margin segregation portfolios that Euroclear reports through one service.
- Dropped api_response_code: an HTTP status is transport metadata with no business meaning at row level, and a failed call yields no valuation row.
- Declared every value a snapshot stock, non-additive across valuation_ts, and defined the total as cash plus securities with accrued interest as a memo item.
- Sharpened purpose to one concrete AI use (flag under-collateralised portfolios) bounded by no allocation instructions and no vendor data redistribution.

Open questions for the data owner:

- Is required_collateral_value delivered by Euroclear (exposure plus agreed margin) or computed in-house from the eligibility profile?
- Does the API return portfolios where the bank is the collateral giver, or only taker-side exposures?

### DP350 Clearstream Triparty Feed

[Contract](bronze/dp350_clearstream_triparty_feed.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added status_ts to pk: a realtime feed is append-only, so each row is one status update of a collateral position rather than a mutable current-state record.
- market_value changed from measure:avg to measure:sum and all four values declared snapshot stocks: summed across positions at one status_ts, never across time.
- haircut_pct became a DECIMAL(9,6) attribute and the effective haircut is now a ratio metric of haircut_value over market_value instead of an averaged percentage.
- Added the missing currency_code so market_value, haircut_value and eligible_value can be interpreted and are never added across currencies.
- Added legal_entity_id, counterparty_id and collateral_role so positions can be netted per counterparty and split between collateral given and received.
- isin changed from fk to dim because no product owns isin as its sole key; the instrument master is keyed by instrument_id and the mapping is done downstream.
- Renamed status to collateral_status and replaced the mixed asset-class and credit-quality enum of collateral_type with a pure asset-class list.
- Added emir to regs: Clearstream triparty accounts also hold segregated initial margin under the EMIR margin rules, alongside SFTR-reportable repo collateral.

Open questions for the data owner:

- Does Clearstream push every status transition, or does the feed expose a polled current state, which would make status_ts a poll time rather than an event time?
- Are values reported in the security's trading currency or converted by Clearstream into the exposure currency of the allocation?

### DP351 Intraday Margin Call

[Contract](bronze/dp351_intraday_margin_call.fluid.yaml) - bronze - 10 columns before review, 16 after.

- Added call_direction and legal_entity_id: without them inbound calls (collateral we must post) and outbound calls (collateral we demand) were indistinguishable.
- settlement_deadline_date became settlement_deadline_ts: an intraday call has a same-day cut-off time that a DATE cannot express.
- Added delivered_amount and settled_ts so satisfaction ratio, open amount and time-to-settle can be computed rather than inferred from the status alone.
- Added exposure_amount (snapshot at issuance, non-additive over time) and agreement_id so each call can be explained against the exposure and the governing agreement.
- Replaced the call_type enum with the margin types actually called intraday (initial, variation, additional, ad-hoc stress) and added MARKET_MOVE to stress_trigger.
- Added emir to regs because margin rules for cleared and uncleared derivatives govern these calls, and dropped bcbs-239, a data-aggregation principle, not a rule on the table.
- Resolved netting_set_id to the counterparty credit exposure product that owns the key and tightened purpose to prioritising and explaining calls without acting on them.

Open questions for the data owner:

- Is call_id unique on its own, making counterparty_id redundant in the pk, or can one call reference several counterparties?
- For CCP calls, is call_amount the incremental demand or the total intraday requirement, and is the CCP recorded as the counterparty_id?

### DP352 Portfolio Compression Event

[Contract](silver/dp352_portfolio_compression_event.fluid.yaml) - silver - 11 columns before review, 16 after.

- Grain was one row per provider cycle with unattributable totals; added legal_entity_id, asset_class and currency_code to the key so figures are the bank's own and can be netted.
- Replaced before/after notionals with the additive flows gross_notional_submitted, gross_notional_terminated and gross_notional_added, matching the MiFIR Art 31 compression definition.
- Dropped the averaged notional_reduction_pct measure and defined notional_reduction_ratio as a ratio metric over the stored notionals.
- Replaced the vendor enum (FPML_REGISTRY is not a compression provider) with compression_mode and the EMIR-reportable provider LEI.
- asset_classes_affected array became the EMIR asset_class code dimension; participant_legal_entities used count_distinct on an integer and was dropped.
- Added cleared_indicator, ccp_id, trades_added_count and cash_settlement_amount so cleared and uncleared cycles and the NPV-compensating cash payment can be reconciled.
- Removed iso-20022 (no ISO 20022 message carries compression results), added mifir for the Art 31 publication duty and dropped free-text reconciliation_notes.

Open questions for the data owner:

- Do provider cycles ever span more than one asset class, and is compression_event_id then issued per sub-cycle or per run?
- Is cash_settlement_amount the net cycle payment per entity and currency, and does it exclude the provider fee?

### DP353 DLT Node Consensus Log

[Contract](bronze/dp353_dlt_node_consensus_log.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added chain_identifier to the key: transaction hashes are unique only within one ledger network and the bank runs repo contracts on more than one.
- Removed sftr: the consensus log is ICT audit telemetry, not the repo trade data reported under SFTR; kept dora and added the EU DLT Pilot Regime.
- contract_address and initiating_party_id were fks owned by no product; the address is now an attribute and the initiator is legal_entity_id referencing the legal entity master.
- Added trade_id (repo trade executed by the transaction) and currency_code so on-ledger events reconcile to books and notionals are not mixed across currencies.
- validator_count used count_distinct on an integer; it is now endorsing_validator_count with min aggregation for quorum-floor monitoring.
- Replaced the vague audit_hash with state_root_hash and added block_hash so chain linkage and state changes can be verified independently.
- Renamed the ambiguous SETTLEMENT type to MARGIN_SETTLEMENT and added EARLY_TERMINATION and RATE_RESET to cover the full repo smart-contract lifecycle.

Open questions for the data owner:

- Which ledger networks are in scope, and are they all permissioned so that ledger_gas_cost is null rather than zero where no fee model exists?
- Is legal_entity_id resolved from the node identity at ingestion, or must consumers map node identifiers themselves?

### DP354 Repo Trade Novation

[Contract](bronze/dp354_repo_trade_novation.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed emir from regs: repos are securities financing transactions reported under SFTR, not derivative contracts under EMIR.
- Unowned fks original_counterparty_id, clearing_house_mic and repo_instrument_isin became counterparty_id, ccp_id and instrument_id, keys owned by the counterparty, CCP and instrument masters.
- Replaced the muddled novation_effective_date and novation_settlement_date with submission_ts (time column) and the SFTR clearing timestamp clearing_ts, null until the CCP registers the trade.
- Added legal_entity_id, uti of the cleared trade and prior_uti of the bilateral trade, which SFTR requires as the report tracking number linking the two reports.
- Added value_date and maturity_date, the repo term without which exposure roll-off and backloading versus same-day novation cannot be explained.
- Renamed notional_amount to principal_amount (SFTR principal amount on value date) and repo_currency_code to the canonical currency_code.
- repo_rate_pct was measure:avg; an unweighted average of trade rates is meaningless, so it is now the attribute repo_rate in per cent per annum.
- Collapsed ACCEPTED and LIVE into REGISTERED (registration is the novation moment), renamed CLOSED to TERMINATED and dropped the filler novation_confirmation_reference.

Open questions for the data owner:

- Does the CCP return a structured rejection reason code that should be captured, or only free text in the registration report?
- Is a resubmission after rejection recorded under a new clearing_reference_id, or does it overwrite the rejected row?

### DP355 Synthetic Securitization Repack

[Contract](bronze/dp355_synthetic_securitization_repack.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced arranger_legal_entity_id with legal_entity_id (originator, fk DP001): no product owns an arranger key and the originator is the entity that carries the tranched risk.
- underlying_collateral_pool_id became the attribute collateral_pool_id because no product in the index owns a collateral pool or reference portfolio key.
- Renamed tranche_currency_code to the canonical currency_code and made it an fk to DP021 Currency Master.
- Replaced the tranche_code enum with a regex and added tranche_seniority, attachment_point_pct and detachment_point_pct: CLO classes such as A-1 broke the enum and loss position was undefined.
- Dropped subordination_level, weighted_avg_credit_rating and expected_loss_pct: rank is implied by attachment point, a tranche has an assigned not weighted rating, and EL is a dated model output.
- coupon_rate_pct (measure:avg with a malformed range) replaced by annual_coupon_amount (sum) so a notional-weighted coupon can be derived; unweighted tranche coupon averages are meaningless.
- Added retained_notional, protection_form and legal_final_maturity_date for SECR risk retention, CRR funded/unfunded protection and maturity; added counterparty_id (fk DP007) as protection seller.
- Rewrote deal_status as real lifecycle phases, narrowed purpose to one permitted AI use with its boundary, and added four KPI metrics: total, protected, retained share and weighted coupon.

Open questions for the data owner:

- Which product will own the reference portfolio or collateral pool master that collateral_pool_id should reference as a foreign key?
- Should SRT recognition, STS designation and current outstanding balances be carried here with an as-of date, or only in DP406 Securitization Retained Tranche?

## 6. Risk Management, BCBS 239, and Data Governance

### DP356 Data Quality Indicator (DQI) Alert

[Contract](bronze/dp356_data_quality_indicator_dqi_alert.fluid.yaml) - bronze - 12 columns before review, 16 after.

- rule_id had no owning product in the index, so it is now a plain attribute of the rule catalogue rather than a foreign key.
- actual_value was measure:avg; averaging observed values across rules that measure different statistics is meaningless, so it is now an attribute in the unit named by quality_metric.
- threshold_value and actual_value widened from DECIMAL(12,8) to DECIMAL(18,6) because record-count thresholds above 9999 could not be stored.
- entities_affected replaced by records_failed plus a new records_checked measure so the failure rate can be derived as a count-based ratio metric.
- remediation_owner_id had no owner in the index and would carry personal data; replaced by domain_id, an fk to the Data Mesh Ownership Directory (DP411) that resolves the steward.
- Added cde_id (fk to the CDE Inventory DP360), column_name and threshold_operator so BCBS 239 consumers can tie each alert to a critical data element and read the breach direction.
- breach_type enum extended with CONSISTENCY and VALIDITY so it covers the standard DAMA data quality dimensions, and the column now names the dimension tested.
- Added three KPI metrics (the product had measures but none) and sharpened purpose to state the AI triage boundary: route and summarise, never suppress or disable rules.

Open questions for the data owner:

- Is an alert de-duplicated while a rule stays breached across runs, or does every run mint a new alert_id?
- Which platform owns the rule catalogue behind rule_id, and can it be published as a product so rule_id becomes a foreign key?

### DP357 Completeness Threshold Report

[Contract](silver/dp357_completeness_threshold_report.fluid.yaml) - silver - 11 columns before review, 13 after.

- cde_compliance_gap was a simple metric over an averaged percentage and could not express a shortfall; replaced by count-based completeness, missing-record and breach metrics.
- completeness_pct changed from measure:avg to measure:min in DECIMAL(9,6): averaging percentages across CDEs of different population sizes misstates completeness.
- records_total and records_complete are snapshots of a population at reporting_date and are now declared non-additive across dates.
- remediation_owner_id had no owning product in the index and would carry personal data; replaced by domain_id, an fk to the Data Mesh Ownership Directory (DP411).
- threshold_pct redefined as the internal tolerance set by the data owner because BCBS 239 prescribes no numeric completeness threshold; type widened to DECIMAL(9,6).
- Added consecutive_breach_days and remediation_status so persistent breaches and their remediation state are visible on the CDO dashboard.
- Purpose now states the permitted AI use (explaining and summarising breaches) and forbids AI changing thresholds or breach flags.

Open questions for the data owner:

- Is records_total the whole product table or only the rows in scope for regulatory aggregation on reporting_date, and where is that population rule kept?
- Who approves changes to threshold_pct per CDE, and is the threshold history retained so past breach flags can be re-evidenced?

### DP358 Timeliness Breach Log

[Contract](silver/dp358_timeliness_breach_log.fluid.yaml) - silver - 11 columns before review, 16 after.

- resolution_owner_id had no owning product and would carry a personal identifier; replaced with domain_id, an fk to the Data Mesh Ownership Directory (DP411).
- Added sla_record_id (fk to the SLA Commitment Record DP064) so the breached target is traceable to the committed SLA rather than a free-standing number.
- Added business_date, sla_deadline_ts and delivered_ts: hours alone cannot show which reporting date was late or reproduce the breach duration.
- Added breach_status so breaches still undelivered can be separated from late-but-delivered ones; breach_duration_hours is defined for both cases.
- Renamed data_domain to risk_category and extended the enum with CAPITAL and REGULATORY_REPORTING to match the BCBS 239 risk-data scope; domain now means mesh domain.
- Added four KPI metrics (total, critical and open breach hours plus mean late delivery time); the product had measures but no metrics.
- Purpose now states the permitted AI use (root-cause summaries and escalation drafts) and forbids AI closing or re-classifying breaches.

Open questions for the data owner:

- Is a new breach_id minted each day a product stays undelivered, or does one breach persist with a growing breach_duration_hours?
- Is the SLA trigger the end of business_date or the completion of an upstream dependency, and is that clock recorded in DP064?

### DP359 Source-to-Target Lineage Map

[Contract](gold/dp359_source_to_target_lineage_map.fluid.yaml) - gold - 11 columns before review, 16 after.

- Replaced business_owner_id and technical_owner_id, fk columns that no product owns, with domain_id referencing the Data Mesh Ownership Directory DP411.
- Renamed transformation_layer to target_layer and defined it as the medallion layer of the target product, removing the ambiguity of layer affected.
- Added source_columns, target_columns and code_reference so the map carries column-level lineage and code provenance, which BCBS 239 auditors actually test.
- Added capture_method, effective_to_date and carries_cde so harvest method, validity windows and CDE-bearing edges can be filtered and audited.
- Extended transformation_type with PASSTHROUGH and MASKING so straight copies and privacy masking steps are classified instead of being forced into MAPPING.
- Rewrote purpose to state the permitted AI use (graph traversal for provenance and impact analysis) and its boundary (the map is not run evidence).

Open questions for the data owner:

- Is transformation_rule_id version-specific (a new id per code change) or stable across versions? The key assumes version-specific.
- Is column-level lineage harvested automatically for legacy pipelines, or declared manually, and who signs off DECLARED edges?

### DP360 CDE (Critical Data Element) Inventory

[Contract](bronze/dp360_cde_critical_data_element_inventory.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Replaced data_owner_id, an fk that no product owns, with domain_id referencing the Data Mesh Ownership Directory DP411, through which the steward is resolved.
- Replaced cde_code, which duplicated cde_id, with regulatory_reference, the regulatory data point (report, row, column) the element feeds.
- Renamed regulatory_standard to primary_regulatory_use and removed BCBS_239 from its enum: BCBS 239 governs the inventory itself and is not a report an element feeds.
- Added data_classification, dq_rule_count and lineage_documented so control coverage, lineage evidence and privacy class of each element are auditable.
- Added a unique key on product_id and data_field_name so one physical field cannot be registered as two elements.
- Rewrote purpose to state the permitted AI use (look up criticality and ownership) and its boundary (no adding, retiring or re-scoring without steward approval).

Open questions for the data owner:

- Is criticality_score assigned by stewards or computed by a scoring model, and is a tier (1, 2, 3) the official classification instead?
- Which DQ tool supplies dq_rule_count, and does it count only rules that executed in the last cycle or all bound rules?

### DP361 Value at Risk (VaR) Aggregate

[Contract](gold/dp361_value_at_risk_var_aggregate.fluid.yaml) - gold - 12 columns before review, 16 after.

- Documented var_amount as each node's diversified VaR (summing rows gives undiversified VaR) and added component_var_amount, the Euler allocation that sums across siblings to the parent's VaR.
- Added parent_portfolio_id so consumers can roll component VaR up the hierarchy and find the diversified figure at the parent node.
- Replaced the stored var_in_bps column (a non-additive average) with portfolio_market_value_amount plus ratio metrics var_to_market_value_ratio and var_in_bps_of_value.
- Removed risk_scenario_id: VaR is computed over a full scenario set, so a single scenario foreign key was wrong; run lineage stays on model_version and computation_ts.
- Added var_methodology (HISTORICAL_SIMULATION | MONTE_CARLO | PARAMETRIC) so readers know which estimator produced the number.
- Added var_limit_amount and backtesting_exceptions_250d, the two figures read next to VaR: limit utilisation and the Basel traffic-light zone.
- Retyped confidence_level to the DECIMAL(9,6) percent convention and bounded time_horizon_days to 1..10 business days.

Open questions for the data owner:

- Is stressed VaR (Basel 2.5) still produced next to 1-day 99% VaR, and if so does it belong here or in a sibling product?
- Which node is the top of the hierarchy per legal entity, and is group-level VaR held under a synthetic legal_entity_id?

### DP362 Expected Shortfall (ES) Metric

[Contract](gold/dp362_expected_shortfall_es_metric.fluid.yaml) - gold - 12 columns before review, 16 after.

- Renamed var_threshold_pct to confidence_level_pct as DECIMAL(9,6): ES is defined by its one-tailed confidence level (97.5 under FRTB), not by a VaR threshold.
- Replaced the stored ratio es_in_bps with portfolio_market_value plus an es_to_market_value_ratio metric, because averaging basis points across nodes is meaningless.
- Removed regulatory_method and distribution_assumption: ES exists only under the FRTB internal models approach, and the method now comes from model_id, an fk to the validated model record.
- Added es_current_full_amount, es_current_reduced_amount and es_undiversified_amount so the FRTB stress scaling, the 75% reduced-set floor and the IMCC blend are reproducible.
- Added es_limit_amount for utilisation, and portfolio_level with parent_portfolio_id to state which hierarchy node each row is, because ES must never be summed across nodes.
- Renamed time_horizon_days to liquidity_horizon_days (range 1..120) to use FRTB terminology, and dropped computation_ts to stay within 16 columns; timeliness is tracked in DP358.
- Declared all six amount measures non-additive over as_of_date and added four KPI metrics: limit utilisation, ES to market value, reduced-set coverage and diversification ratio.
- Rewrote purpose to name the permitted AI use (explaining ES moves and utilisation) and its boundary (no restating of regulatory capital for external disclosure).

Open questions for the data owner:

- Is the stressed 12-month window behind es_amount recorded per model version in DP380, or should stress_period_start_date be carried on every row?
- Are rows produced for desks capitalised under the standardised approach (ES for information only), and if so how are they flagged?

### DP363 Counterparty Credit Exposure

[Contract](silver/dp363_counterparty_credit_exposure.fluid.yaml) - silver - 13 columns before review, 16 after.

- Dropped the stored limit_utilisation_pct (its range rule was malformed and averaging a ratio across netting sets is meaningless); utilisation is now a ratio metric over PFE and credit_limit.
- Retired CEM from exposure_method because CRR2 removed it in 2021; the enum now lists SA_CCR, SIMPLIFIED_SA_CCR, OEM, IMM and FCCM (the comprehensive method used for SFT netting sets).
- Added exposure_at_default and net_mtm_value so replacement cost, PFE and EAD can be reconciled and explained (RC = max(V - C, 0); EAD = alpha x (RC + PFE) or alpha x effective EPE).
- Added csa_id as an fk to the Margin Agreement Master so margined and unmargined netting sets can be separated; a null csa_id means the netting set is unmargined.
- Added specific_wwr_flag so the wrong-way-risk explanation promised in the purpose is actually supported by a column.
- Declared every exposure, collateral and limit measure a stock snapshot (non-additive across as_of_date); credit_limit is a counterparty-level figure repeated per netting set and aggregated by max.
- Replaced the single metric with four KPIs: total EAD, PFE-to-limit utilisation, EAD on netting sets flagged for specific wrong-way risk and EAD on unmargined netting sets.

Open questions for the data owner:

- Is credit_limit a counterparty-level PFE limit or set per netting set, and is PFE, EAD or RC the figure monitored against it?
- Are SFT netting sets included on the same rows as derivatives, and is FCCM or IMM used for them?

### DP364 Credit Valuation Adjustment (CVA)

[Contract](silver/dp364_credit_valuation_adjustment_cva.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced calculation_method (CEM, IMM and SA_CCR are regulatory EAD methods, not CVA pricing methods) with spread_source, which drives the IFRS 13 fair-value level and audit review.
- Dropped the vague effective_notional; added expected_positive_exposure and mark_to_market_value, the exposure inputs that actually drive trade-level CVA.
- probability_of_default_pct changed from measure:avg to attr: it is the counterparty's cumulative risk-neutral PD repeated on every trade row, so averaging it is meaningless.
- Added recovery_rate_pct because CVA is LGD x expected exposure x default probability and cannot be explained without the loss-given-default assumption.
- Added netting_set_id as an fk to DP363 so trade-allocated CVA reconciles to the netting-set exposure it was allocated from.
- Added cva_change_1d, a daily flow, so CVA P&L can be explained without differencing snapshots across dates.
- Replaced sa-ccr with ifrs-13 in regs: this product is the accounting fair-value adjustment, not the regulatory CVA capital charge held in DP469.
- Declared cva_amount, EPE and MTM non-additive across dates and added total CVA, daily CVA P&L, proxy-spread CVA and proxy-spread share KPIs.

Open questions for the data owner:

- Is the allocation of netting-set CVA to trades marginal (Euler) or pro-rata by exposure, and is it re-run daily?
- Is cva_amount the unilateral accounting CVA or the bilateral CVA net of DVA, and does it exclude the funding component (FVA)?

### DP365 Debit Valuation Adjustment (DVA)

[Contract](silver/dp365_debit_valuation_adjustment_dva.fluid.yaml) - silver - 11 columns before review, 15 after.

- Replaced the invented methodology_version enum (V1, V2, V3) with model_id, an fk to the model inventory, plus a free-text model_version so the pricing model is governed, not guessed.
- Replaced the vague total_notional_exposure with expected_negative_exposure and derivative_liability_mtm, the liability-side exposures that actually drive DVA.
- own_probability_default_pct changed from measure:avg to attr: it is one entity-level cumulative PD repeated on every book row, so averaging it is meaningless.
- Added own_recovery_rate_pct and spread_source so DVA = LGD x expected negative exposure x own PD can be explained and entities priced off a parent proxy spread identified.
- Dropped valuation_date (redundant with as_of_date) and renamed credit_rating to own_credit_rating so it is clear whose rating is meant.
- Added dva_change_1d as a daily flow so DVA P&L can be explained without differencing snapshots across dates.
- Replaced sa-ccr with ifrs-13 in regs; basel-iii retained because DVA gains are derecognised from CET1 under CRR Art. 33.
- Declared dva_amount, ENE and liability MTM non-additive across dates and added total DVA, daily DVA P&L, DVA-to-liability and proxy-spread DVA KPIs.

Open questions for the data owner:

- For subsidiaries without a quoted CDS, is the parent's curve used unadjusted or with a subordination or funding spread add-on?
- Is dva_amount the pure own-credit component, or does it overlap with the funding benefit inside FVA (double counting risk)?

### DP366 Liquidity Coverage Ratio (LCR)

[Contract](gold/dp366_liquidity_coverage_ratio_lcr.fluid.yaml) - gold - 12 columns before review, 16 after.

- Added currency_scope to the key: the all-currency LCR and the significant-currency LCR for the reporting currency otherwise collide on the same key.
- Dropped scenario_type, maturity_ladder_date and stress_horizon_days: the scenario broke key uniqueness, the ladder date belongs to C 66.00 and the horizon is a constant 30.
- Replaced the single HQLA total with Level 1, 2A and 2B amounts after haircuts plus the capped liquidity buffer so the Art 17 composition caps can be checked.
- Split net outflows into gross outflows, gross inflows and net outflows after the 75% inflow cap (DR 2015/61 Art 20) so the denominator can be explained.
- lcr_ratio_pct changed from measure:avg to the attribute reported_lcr_pct; the LCR is now a ratio metric of buffer over net outflows because averaging a ratio is meaningless.
- Renamed buffer_over_minimum to liquidity_surplus_amount with a sign convention (negative = shortfall) and added internal_limit_pct for risk-appetite headroom.
- All amounts declared non-additive across as_of_date and currency scope; minimum_requirement_pct made an attribute rather than a dimension.

Open questions for the data owner:

- Are solo and consolidated LCR perimeters both held under the same legal_entity_id? If so, the consolidation basis must join the key.
- Is the daily row a management estimate later replaced by the final month-end COREP figure, and is that replacement versioned?

### DP367 Net Stable Funding Ratio (NSFR)

[Contract](gold/dp367_net_stable_funding_ratio_nsfr.fluid.yaml) - gold - 12 columns before review, 16 after.

- Added currency_scope to the key: the all-currency NSFR and the significant-currency NSFR for the reporting currency (CRR Art 428b) otherwise collide on the same key.
- Dropped asset_encumbrance_pct, funding_profile_date and stress_horizon_months: encumbrance is owned by DP328, the date duplicated as_of_date and the horizon is a constant 12.
- nsfr_ratio_pct (measure:avg with a malformed range) became the attribute reported_nsfr_pct; the NSFR is now a ratio metric of ASF over RSF because averaging a ratio is meaningless.
- Added the ASF components (capital, retail deposits, wholesale funding) and RSF components (HQLA, loans and securities, other assets, off-balance sheet) so NSFR moves can be explained.
- Dropped the stored excess_stable_funding column; the surplus is now the derived metric stable_funding_surplus (ASF minus RSF) and a sum-of-parts DQ rule guards the RSF components.
- All amounts declared non-additive across as_of_date and currency scope; minimum_requirement_pct made an attribute rather than a dimension.

Open questions for the data owner:

- Is the daily row a management estimate later replaced by the quarter-end COREP figure, and is that replacement versioned?
- Are solo and consolidated NSFR perimeters both held under the same legal_entity_id? If so, the consolidation basis must join the key.

### DP368 KYC Anomaly Alert

[Contract](silver/dp368_kyc_anomaly_alert.fluid.yaml) - silver - 12 columns before review, 16 after.

- assigned_reviewer_id was an fk that no product owns; made a plain pii attribute (it identifies an employee) rather than pointing at a non-existent reviewer master.
- Added model_id (fk to the model inventory DP380) and model_version so false-positive rates and drift can be tracked per release; the ML product had no model reference.
- review_status recoded to OPEN|IN_REVIEW|CLOSED_FALSE_POSITIVE|CLOSED_CONFIRMED|ESCALATED so false-positive and escalation rates are derivable; REVIEWED was ambiguous.
- Dropped the free-text recommendation: it duplicates the severity and anomaly-type playbook and reads as an automated decision under GDPR Art 22; PEPS_EXPOSURE corrected to PEP_EXPOSURE.
- Added customer_risk_rating (CDD rating at detection) and disposition_ts so alerts can be prioritised and handling time measured; field_name renamed kyc_field_name.
- anomaly_type extended with SOURCE_OF_FUNDS_INCONSISTENT and EXPECTED_ACTIVITY_DEVIATION so the behaviour-based anomalies named in the product description have a home.
- Four KPI metrics added (open backlog, closed count, false positives, false-positive rate) on a new alert_count measure; confidence_score kept as measure:avg with a drift rule.

Open questions for the data owner:

- Should previous_value and current_value be tokenized via the PII vault rather than held in clear outside the KYC system of record?
- Which system assigns severity_level: the model or the case-management workflow? The answer decides whether severity can change after detection.

### DP369 AML Transaction Flag

[Contract](silver/dp369_aml_transaction_flag.fluid.yaml) - silver - 12 columns before review, 16 after.

- Time column moved from transaction_ts to new flag_ts: structuring rules fire days after the transaction over a lookback window, so the flag event time is the as-of column; transaction_ts kept as attr.
- typology_code dropped because no FATF or FIU typology code list exists; replaced by rule_id, the stable identifier of the monitoring scenario, with rule_name folded into it.
- flag_type enum rebuilt: LAYERING and INTEGRATION are laundering stages, not detectable scenarios; values are now real monitoring scenarios such as RAPID_MOVEMENT and MULE_PATTERN.
- Added transaction_amount, currency_code, window_amount and window_transaction_count so flagged value and pattern size can be netted and explained; threshold_breach dropped as tautological.
- case_id dropped because the only owner of case_id is the retail fraud case product; replaced by optional sar_id referencing the Suspicious Activity Report product.
- investigation_status and sar_id set to restricted and class raised to restricted: SAR_FILED reveals SAR existence (tipping-off, SAR confidentiality); FALSE_POSITIVE added for the core TM KPI.
- bsa removed from regs as a US statute on an EU-jurisdiction product; gdpr added because customer_id and account_id are personal data.
- match_score renamed alert_score since match implies name screening; account_id added as the focal account of the flagged pattern.

Open questions for the data owner:

- Does one triggering transaction create one flag per rule, or does the engine consolidate several rule hits on the same transaction into one flag?
- Which system masters the rule catalogue behind rule_id, and is the version carried in the identifier or in a separate field?

### DP370 Fraud Detection Score

[Contract](silver/dp370_fraud_detection_score.fluid.yaml) - silver - 12 columns before review, 16 after.

- Dropped challenge_recommended as redundant with model_decision CHALLENGE, and dropped device_risk_score and velocity_score, model internals better held as feature attributions.
- Added event_type and channel_code: without the scored action and channel a score on a login cannot be explained or compared with one on a payee add or payment.
- Added transaction_amount and currency_code so declined and challenged value can be measured; both null for non-monetary events such as logins.
- Added country_code (IP geolocation) and device_id, the two signals investigators use to link account-takeover rings across customers.
- Added model_id as fk to the model inventory beside model_version, so every score traces to a governed model record.
- Added optional case_id to Fraud Case Status so confirmed outcomes can be joined for precision and false-positive rates.
- Replaced pci-dss with psd2: no cardholder data is held, while the score is the transaction risk analysis PSD2 SCA relies on; P13M retention matches the PSD2 dispute window.
- primary_risk_factor made a groupable dim with sensitivity raised to internal; four KPI metrics added.

Open questions for the data owner:

- Is the full per-feature attribution for each scored event held in the XAI SHAP product keyed by event_id, or must secondary reason codes be carried here?
- Can the authentication engine override model_decision by policy, and if so where is the final outcome recorded for false-positive measurement?

### DP371 Sanctions Screen Match

[Contract](silver/dp371_sanctions_screen_match.fluid.yaml) - silver - 12 columns before review, 16 after.

- screening_date became screening_ts TIMESTAMP: near real-time screening needs a timestamp to measure time to disposition and to order re-screens within one day.
- Added list_entry_id and sanctions_program so each hit names the exact list entry and program, as OFAC audits and whitelisting require.
- list_source values corrected to the real consolidated lists (EU_CONSOLIDATED, UN_CONSOLIDATED, UK_OFSI); list_type renamed list_entry_type, the OFAC SDN type values.
- Added screening_trigger (ONBOARDING, PERIODIC_RESCREEN, LIST_UPDATE, PROFILE_CHANGE): list-update re-screens drive alert volume and must be separable.
- Replaced free-text reviewer_notes with disposition_reason, a coded discount reason (DOB_MISMATCH, COMMON_NAME, TRUE_MATCH) usable for tuning and audit; added reviewed_ts.
- action_taken recast as actions on the relationship (HOLD, BLOCKED, REJECTED, EXITED); UNDER_REVIEW moved to review_status where it belongs.
- jurisdiction_code renamed country_code as fk to the Country Code Master; original_customer_name renamed screened_name.
- Retention raised from P7Y to P10Y because OFAC extended its recordkeeping requirement to ten years in 2024; regs now ofac and bsa, fincen removed as it does not administer sanctions.

Open questions for the data owner:

- Are related parties (directors, UBOs, authorised signatories) screened under the account holder's customer_id, or do they need their own party_id?
- Which list version is recorded against a match: the issuer publication date of the list file or the vendor feed version?

### DP372 Policy-as-Code (OPA) Decision Log

[Contract](bronze/dp372_policy_as_code_opa_decision_log.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed policy_id to policy_version_id (fk to DP373): no product owns policy_id and each decision is rendered by exactly one committed policy version.
- Dropped audit_trail_ref: the decision log is itself the audit record and no product owns that key; added decision_request_id fk to DP498 to join the OPA input document.
- Added policy_path, subject_type, resource_classification, opa_instance_id and a decision_count measure so decisions can be counted, rated and explained by rule, principal type and classification.
- Extended decision_outcome with UNDEFINED and ERROR, which OPA logs distinctly and which auditors need to evidence fail-closed enforcement.
- Replaced evaluation_time_ms with eval_time_us: OPA evaluations are sub-millisecond, so integer milliseconds would be zero for most rows.
- subject_id marked tokenized (masked by the OPA decision-log mask policy) because raw principal identifiers of employees are personal data under GDPR.
- Renamed decision_reason_code to decision_reason (OPA has no rule-id concept) and dropped the context_attributes blob: its members are now typed columns and the full input is in DP498.
- Added dora to regs, as authorization decision logs are ICT access-control evidence, and restated purpose with an explicit AI boundary.

Open questions for the data owner:

- Is P1Y retention enough for internal audit and DORA look-back, or must decision logs match the P7Y access audit trail?
- Is the subject token issued by the OPA mask policy or by the ingestion pipeline, and which vault resolves it?

### DP373 OPA Rego Policy Repository

[Contract](bronze/dp373_opa_rego_policy_repository.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Dropped rule_name and rego_rule_text: they implied one row per rule while pk and rule_count are per policy version; source is retrievable via repository_commit_hash and source_path.
- policy_version_id redefined as package_path@semantic_version because a bare semver is not unique across policies; added package_path and semantic_version as separate columns.
- Added bundle_revision (OPA bundle manifest revision) so decisions in DP372 can be tied to the exact policy source that was loaded into the engine.
- Added domain_id as fk to the Data Mesh Ownership Directory (DP411) so DOMAIN and PRODUCT tier policies are attributed to their owning domain.
- Added approved_by and made committed_by tokenised, raising class to confidential: four-eyes approval is the segregation-of-duties evidence auditors need; committer identities are personal data.
- Replaced commit_date with commit_ts (TIMESTAMP) so several versions committed on one day order correctly; added SUPERSEDED to policy_status to separate history from the enforced version.
- Declared rule_count non-additive across versions (a snapshot per version), added ACTIVE and DEPRECATED rule-count metrics, and made repository_commit_hash required with a SHA-1 regex.
- Retention cut from P10Y to P7Y (governance records, not capital returns), dora added to regs as access-limiting policies are DORA ICT security evidence, purpose restated with an AI boundary.

Open questions for the data owner:

- Is the activation timestamp of each version captured anywhere, so the version in force at a given decision time can be proven without the bundle revision?
- Are Rego unit-test results (opa test) recorded per version, so untested policies can be blocked from reaching ACTIVE status?

### DP374 DPDS (Data Product Descriptor)

[Contract](bronze/dp374_dpds_data_product_descriptor.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Dropped port_name, schema_format and schema_definition_url: they are per output port, not per descriptor version, and port API specs live in DP495 and DP497; added port counts instead.
- descriptor_version redefined as the product descriptor document version (DPDS info.version), not the specification version; added dpds_spec_version for the dataProductDescriptor field.
- owner_team_id made a plain attribute because no product owns that key; added domain_id as fk to the Data Mesh Ownership Directory (DP411), which is the DPDS info.domain element.
- Replaced downstream_consumer_count: a CI/CD-sourced descriptor cannot know its consumers, so the measure was unsourced; input_port_count and output_port_count come from the descriptor.
- Replaced last_published_date with published_ts: a descriptor version is published once and immutable, so a last-published date contradicted versioning and DATE could not order same-day releases.
- Replaced is_deprecated with descriptor_status (DRAFT|PUBLISHED|SUPERSEDED|DEPRECATED|RETIRED) so the currently published version can be told apart from superseded history.
- Added fully_qualified_name (DPDS info.fullyQualifiedName), repository_commit_hash and validation_run_id (fk DP415) so each publication traces to its commit and validation run.
- Dropped catalog_link in favour of product_description (DPDS info.description) and declared port counts non-additive across versions; purpose restated with an explicit AI boundary.

Open questions for the data owner:

- Does info.owner.id in the descriptors hold personal email addresses, which would make an owner column personal data and change the AI classification?
- Are input ports in the descriptor the authoritative product lineage, or does the Source-to-Target Lineage Map (DP359) take precedence when they disagree?

### DP375 Schema Registry Version

[Contract](bronze/dp375_schema_registry_version.fluid.yaml) - bronze - 11 columns before review, 15 after.

- Renamed registered_date (DATE) to registered_ts (TIMESTAMP): several versions can be registered on one day and a date loses the ordering.
- Replaced invented enums with real registry values: the seven Confluent compatibility levels including TRANSITIVE variants, and ACTIVE/DEPRECATED/DISABLED/SOFT_DELETED states.
- Renamed upstream_product_id to the owned key product_id so the fk resolves to the Enterprise Data Mesh Index (DP510).
- Added subject_name: without the registry subject the schema cannot be mapped to the topic payload it describes.
- Added schema_fingerprint (MD5 of the parsing-canonical form) for deduplication and as the anchor for drift detection in DP376.
- Dropped subject_count, which double counts subjects across versions; added referenced_by_count and field_count with correct aggregation.
- Added is_latest_version so consumers can select the current schema without a window query.
- Renamed registered_by to registered_by_principal and defined it as a service identity, keeping the product free of personal data.

Open questions for the data owner:

- Can humans register schemas in production, or only the CI/CD principal? If humans can, registered_by_principal becomes personal data.
- Is the registry Confluent (integer versions, global IDs) or Apicurio (groups, artifacts)? This fixes the exact meaning of schema_id and schema_version.

### DP376 Schema Drift Alert

[Contract](bronze/dp376_schema_drift_alert.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added schema_version as a second fk to DP375 and renamed current_schema_version to candidate_schema_version: the alert must carry the baseline version it was compared against.
- Renamed data_engineering_team_id, which no product owns, to the owned key domain_id (Data Mesh Ownership Directory, DP411) and added product_id (DP510) for the producing stream.
- Added field_path, compatibility_level and detection_method: without them an engineer cannot tell which field broke, which rule it violated or whether the change reached production.
- Replaced the alert_type list with real compatibility-violation categories including UNREGISTERED_SCHEMA, the classic drift case where a payload matches no registered version.
- Removed acknowledged_flag and remediation_action: a stream of detection events is immutable, and the acknowledgement lifecycle belongs to the incident record.
- Added affected_message_count and affected_consumer_count as additive impact measures with four KPI metrics; the draft had no measures at all.
- Class lowered from confidential to internal (topic names are operational metadata, not commercial figures) and retention raised from P90D to P1Y as control evidence.

Open questions for the data owner:

- Is the acknowledgement and resolution lifecycle recorded on this stream or only in the incident tool? If here, the product must become a mutable table.
- Does payload validation inspect every message or a sample? If sampled, affected_message_count is an estimate and must be labelled as such.

### DP377 API Rate Limit Exceeded Log

[Contract](bronze/dp377_api_rate_limit_exceeded_log.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed data_product_id to the owned key product_id (DP510) and made it required: every throttled route in scope belongs to a registered data product.
- client_id demoted from fk to dim because no product owns it; added domain_id (DP411) so the consuming domain accountable for the client can be identified.
- Added api_id (DP495 DSAPI port), limit_type, limit_scope and window_start_ts so a 429 can be explained: which port, which kind of limit, whose bucket overflowed and in which window.
- Dropped http_response_code (always 429 in a 429 log), excess_requests_count (derivable) and severity_level, which belongs to the alert product DP103, not the raw log.
- requests_in_window changed from sum to max and declared non-additive: it is a running counter snapshot, so summing it across rejections double-counts.
- Added rejected_request_count (1 per response) and retry_after_seconds as the additive and averageable measures with four KPI metrics; the draft had none that summed correctly.
- Removed gdpr from regs (no personal data once client_id is an application identity), added dora for capacity and logging controls, and lowered class to internal.
- Retention raised from P90D to P13M so quarter-end and year-end peaks remain available for capacity planning.

Open questions for the data owner:

- Does the gateway accept user-delegated (SSO) tokens? If so client_id can identify a person, the log becomes personal data and gdpr must return to regs.
- Are 429s from platform APIs (catalog, auth) in scope? If yes product_id must become optional and limit_scope needs a PLATFORM value.

### DP378 Access Request Audit Trail

[Contract](silver/dp378_access_request_audit_trail.fluid.yaml) - silver - 12 columns before review, 16 after.

- Re-modelled as an append-only event log: event_type and event_ts replace the mutable approval_status, approval_date and requested_date, so the trail is genuinely immutable.
- Added access_request_id, approval_step and actor_role so multi-step approver chains can be reconstructed per request.
- Dropped requester_name and approver_name (GDPR data minimisation); identities are carried as IDM ids and resolved in IDM.
- Renamed data_product_id to product_id pointing at the Enterprise Data Mesh Index; requester_department became org_unit_id referencing the Organization Direction Master.
- requester_id and approver_id had no owning product; kept as pii attributes (requester_id, actor_id) instead of dangling foreign keys.
- Added decision_id (OPA decision), sod_conflict_flag, business_justification and decision_lag_hours so decisions can be explained and SLA and SoD KPIs computed.
- Retention raised from P5Y to P7Y because this is audit evidence, not a transient log; dora added to regs as an ICT access-management record.
- Purpose now states the permitted AI use (summarise chains, flag SoD conflicts for human review) and its boundary (never grant, deny or revoke access).

Open questions for the data owner:

- Does the IDM feed emit one entry per approval step in multi-approver workflows, or only the final decision?
- Are automated leaver and dormancy revocations written by the SYSTEM actor, or only human-actioned requests?

### DP379 Internal Fraud Suspicion Score

[Contract](silver/dp379_internal_fraud_suspicion_score.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced free-text employee_job_title with a role_category enum and added org_unit_id (Organization Direction Master) so alerts group by desk without exposing job titles.
- risk_score and pattern_match_score changed from measure:avg to measure:max: averaging suspicion scores across employees dilutes the one rogue trader; max is the surveillance default.
- Added risk_band, triggered_indicators and block_leave_compliant so a reviewer can see why a score is high; renamed high_risk_trading_indicators to indicator_hit_count.
- Dropped unusual_trading_volume_detected, one of many indicators now carried in triggered_indicators; unusual_access_pattern kept because it is sourced from IAM logs, not trade data.
- alert_status extended with closure dispositions (false positive, substantiated, no action) so the false-positive rate of the surveillance model can be measured.
- reviewing_analyst_id had no owning product and cannot be required on newly GENERATED rows: now an optional pii attribute; added model_version for score explainability.
- employee_id is a pseudonymised token (sens tokenized), key and date columns are internal; only the suspicion scores, flags and case reference remain restricted.
- Purpose now states that no AI use is permitted (GDPR Art. 22 and 88) and that the product must never drive automated employment decisions; employee_id count_distinct enables headcount KPIs.

Open questions for the data owner:

- Which population is in scope: front-office traders only, or every employee with trading-system entitlements, including support and technology staff?
- Do works-council agreements and the GDPR Art. 35 DPIA cover this monitoring, and are escalated assessments retained beyond P1Y in the case system?

### DP380 Model Risk Validation Score

[Contract](silver/dp380_model_risk_validation_score.fluid.yaml) - silver - 12 columns before review, 16 after.

- accuracy_score, a 0-1 number not comparable across model types, replaced by tests_passed_count and tests_total_count with a test_pass_rate ratio metric.
- Added model_version, model_tier, validation_type and independent_validation_flag: a validation applies to one version, and tier, type and independence drive committee decisions.
- Added org_unit_id (Organization Direction Master, the model-owning unit) and validation_report_id so results slice by business unit and validations are counted and traced to the report.
- validating_quant_id had no owning product and is personal data that would force ai restricted; dropped in favour of the independence flag and report reference.
- Dropped parameter_stability_score (one quantitative test, not comparable across types), the single-enum validation_methodology and the flag implied by rating and finding counts.
- validation_rating simplified to APPROVED, APPROVED_WITH_CONDITIONS, NOT_APPROVED; model_type enum rebuilt from a model-inventory taxonomy (FX_FORECAST and CORRELATION removed).
- assumption_quality_score aggregation changed from avg to min: the weakest model in a slice is the governance signal; averages across model types are meaningless.
- dora removed from regs (model risk is not ICT risk); four KPI metrics added covering validations completed, not-approved rate and quantitative test pass rate.

Open questions for the data owner:

- Is model_id the enterprise model inventory identifier, and will an inventory product be published so it can become a foreign key?
- Are GenAI and other EU AI Act high-risk systems validated under this scorecard or a separate AI governance process?

### DP381 Backtesting Exception Log

[Contract](silver/dp381_backtesting_exception_log.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced var_metric (10-day VaR, ES and stressed VaR are not backtested under FRTB MAR32) with backtest_level and pnl_type, the dimensions the FRTB test actually uses.
- confidence_level changed from measure:avg to a dimension bounded to 97.5..99: FRTB backtests 1-day VaR at both levels and averaging confidence levels is meaningless.
- P&L definitions corrected: FRTB actual P&L includes intraday trading and new deals but excludes fees, so actual_pnl_clean became actual_pnl_amount; hypothetical P&L is now required.
- Stored ratio breach_magnitude replaced by breach_loss_amount and the ratio metric exceedance_ratio; var_threshold renamed var_amount and declared non-additive across dates and portfolios.
- book_id replaced by portfolio_id referencing the VaR aggregate DP361, the node that was backtested; added legal_entity_id and currency_code so exceptions net by entity and never mix currencies.
- var_model_id renamed model_id so it resolves to the model inventory key owned by DP380.
- Added trailing_250d_exception_count, the FRTB count that sets the traffic-light zone and desk eligibility, and an EXCLUDED status for exceptions supervisors allow to be disregarded.
- Removed mifid-ii (conduct rules, not applicable), added capital-req (CRR implements FRTB in the EU) and extended retention to P10Y because the log is capital-model evidence.

Open questions for the data owner:

- Is the bank-wide count taken as the greater of the APL and HPL exception counts in the engine, or must consumers apply that rule themselves?
- Which source is authoritative for APL (product control ledger or risk engine) and at what cut-off is it locked for backtesting?

### DP382 Stress Test Scenario Matrix

[Contract](bronze/dp382_stress_test_scenario_matrix.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Shock columns changed from measure:avg to attributes or min/max measures: averaging a +200bp rate shock across scenarios is meaningless, only comparison or worst case is.
- scenario_duration_months (range 1..36) replaced by horizon_quarters (1..20): Fed scenarios run 13 quarters and BoE scenarios five years, which the old bound could not hold.
- Added gdp_shock_pct, unemployment_rate_peak_pct and house_price_shock_pct, the macro variables every regulator scenario headlines and the credit-loss drivers DP383 needs.
- Added rate_shock_shape with the six BCBS 368 IRRBB shocks plus MACRO_PATH, and currency_code (fk DP021) because IRRBB shock sizes are calibrated per currency.
- regulator_source and scenario_severity enums corrected to real publishers and categories (ESRB, BOE, BCBS, INTERNAL; SEVERELY_ADVERSE, EXPLORATORY, REVERSE_STRESS).
- effective_date redefined as the jump-off date the paths start from; last_published_date renamed published_date because a new scenario vintage is a new scenario_id, not an update.
- Dropped vague volatility_shock_pct, added ccar to regs, bounded the purpose (AI may compare and explain scenarios, never create or alter them) and marked shock values internal.

Open questions for the data owner:

- Are the full quarterly variable paths by country stored elsewhere, or is this header table the only representation of a scenario?
- Does the library hold the trading-book global market shock sets, or only the macro headline shocks recorded here?

### DP383 CCAR / EBA Stress Test Output

[Contract](gold/dp383_ccar_eba_stress_test_output.fluid.yaml) - gold - 12 columns before review, 15 after.

- stress_date redefined from a single horizon-end date (a function of scenario_id) to the projection period end, so the pk holds the full quarterly path and the minimum-ratio quarter is derivable.
- Unnamed capital_ratio_* measure:avg columns replaced by cet1_capital_amount and rwa_amount stocks with a cet1_ratio metric; averaging ratios across entities or periods is meaningless.
- projected_losses split into credit, market (incl. counterparty and securities) and operational loss flows per period; revenues_projection renamed ppnr_amount, the Fed and EBA revenue concept.
- Added net_income_amount and capital_distribution_amount so CET1 can be rolled forward period to period, plus currency_code because CCAR is filed in USD and EBA results in EUR.
- Dropped derivable minimum_capital_ratio_quarter and the stored capital_buffer_consumption_pct; added projection_quarter dim and stress_run_id for run lineage in place of last_updated_ts.
- Declared CET1 and RWA non-additive across periods and warned against adding across nested reporting perimeters; purpose now bounds AI to summarising, never editing or filing.

Open questions for the data owner:

- Is cet1_capital_amount on a transitional or fully loaded basis, and does one exercise store both?
- Are rows restricted to perimeters with their own regulatory filing, or are all internal sub-consolidations included?

### DP384 Climate Risk Physical Exposure

[Contract](silver/dp384_climate_risk_physical_exposure.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced exact latitude and longitude with nuts3_region_code so this silver product carries no borrower-identifying location; exact coordinates stay in the collateral master.
- Renamed hazard_type to primary_hazard_type and defined the score and loss as composites across hazards so the asset plus as-of date key holds exactly one row.
- collateral_value changed from measure:max to a summable stock in DECIMAL(24,6) declared non-additive over as_of_date; added currency_code because amounts had no currency.
- Dropped loss_probability_pct (an averaged probability is meaningless) and replaced the undefined loss estimate with expected_annual_loss_amount plus an expected loss ratio metric.
- Added counterparty_id, asset_type, climate_scenario_code, time_horizon_year and insured_flag so losses can be netted, explained and disclosed per EBA Pillar 3 ESG template 5.
- Replaced free-text assessment_method with model_id referencing the model inventory; the model record states the method and vendor.
- Removed esma from regs (physical-risk collateral data is an EBA/ECB prudential matter), added csrd, set latency to periodic with quarterly freshness and retention to P10Y.
- Rewrote purpose to name the permitted AI use (ranking and explaining concentrations, drafting disclosures) and its boundary (no haircuts, no lending decisions).

Open questions for the data owner:

- Does the vendor deliver several scenarios or horizons per asset and date? If so climate_scenario_code and time_horizon_year must join the key.
- Is collateral_value the last full appraisal or an indexed value, and is its revaluation date available for staleness checks?

### DP385 Scope 3 Financed Emissions

[Contract](silver/dp385_scope_3_financed_emissions.fluid.yaml) - silver - 12 columns before review, 16 after.

- Removed the emission_scope dim whose TOTAL value double counted on summation and clashed with the three-column key; scope 1+2 and scope 3 financed emissions are now separate measures.
- Replaced the summed portfolio_ownership_pct with the PCAF attribution_factor plus its numerator outstanding_amount and denominator attribution_denominator_amount in currency_code.
- Replaced the 0..1 data_quality_score with the integer PCAF data quality score 1..5 and the GHG-Protocol corporate methods with PCAF data-source options; added emissions_reference_year.
- Dropped carbon_intensity_ratio (an averaged ratio); economic emissions intensity is now a ratio metric over total financed emissions and total outstanding exposure.
- Added pcaf_asset_class and nace_division_code, the breakdowns PCAF and EBA Pillar 3 ESG template 1 require; renamed carbon_goal_alignment to sbti_target_status with real SBTi statuses.
- Removed esma from regs and added csrd, since financed emissions are disclosed under ESRS E1-6 and EBA Pillar 3 ESG, not ESMA securities-market rules.
- Rewrote purpose to state the permitted AI use (explain and trend, draft template 1 narrative) and its boundary (no client targets, exits or attribution changes).

Open questions for the data owner:

- Is outstanding_amount the drawn balance only, or drawn plus undrawn commitments? PCAF attributes business loans on drawn amounts.
- For sovereign debt rows, which PPP-adjusted GDP source and year populate attribution_denominator_amount?

### DP386 Cyber Risk Vulnerability Scan

[Contract](bronze/dp386_cyber_risk_vulnerability_scan.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added vulnerability_id to the key: a scan of one asset yields many findings, so scan_id plus asset_id could not identify a row carrying a CVE, score and remediation state.
- vulnerability_id was an fk that no product owns; it is now a key column, with the public MITRE identifier split out as cve_id with a CVE regex and a distinct-count role.
- Replaced scan_date with scan_ts TIMESTAMP to match intraday latency, and renamed asset_name to hostname as the scanner-reported FQDN or image name.
- Fixed the scan_tool enum (NESSUS and TENABLE were the same vendor) and replaced INFO with the CVSS v3.1 rating NONE; renamed cvss_score to cvss_base_score in DECIMAL(3,1).
- Added asset_environment, asset_criticality and known_exploited_flag so findings can be prioritised by DORA criticality and CISA KEV status; added FALSE_POSITIVE status.
- Declared cvss_base_score, cve_id and days_open non-additive over scan_ts because every scan run re-reports open findings; metrics must use the latest scan per asset.
- Rewrote purpose to state that no AI use is permitted and what operational risk may receive (severity counts without asset identifiers).

Open questions for the data owner:

- asset_id here is an IT configuration item, but DP294 and DP384 own asset_id as loan collateral; should this key be renamed ci_id to avoid a false join?
- Is the CVSS score the v3.1 base score or a scanner temporal or environmental score? Mixed sources make max_cvss_base_score misleading.

### DP387 Phishing Click-Rate Metrics

[Contract](bronze/dp387_phishing_click_rate_metrics.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced stored opened, clicked and reported percentages held as measure:avg with event counts plus ratio metrics, because averaging department rates ignores department size.
- Changed total_recipients (measure:count_distinct) to recipients_count with measure:sum; count_distinct is meaningless on a stored integer count.
- Dropped training_assigned_flag, training_completion_date and prior_campaign_improvement_flag: one flag or date is undefined at department grain; replaced by training and repeat-clicker counts.
- Added lure_type and NIST Phish Scale difficulty so click rates are only compared across campaigns of similar detection difficulty.
- Added credentials_submitted_count and first_report_minutes, the outcomes Information Security and the SOC actually track, and a resilience-factor metric.
- Downgraded class from restricted to confidential and ai from none to controlled: rows are department aggregates, not employee records; restricted is for secrets, biometrics and SARs.
- Rewrote purpose to state the permitted AI use (explain and trend department KRIs) and its boundary: never score or identify individuals, never drill below department grain.

Open questions for the data owner:

- Is department_id the org_unit_id of DP026 Organization Direction Master, so results can roll up the organisation hierarchy?
- What minimum cell size applies before a department row is suppressed under the works-council agreement on employee monitoring?

### DP388 Third-Party Vendor Risk Score

[Contract](silver/dp388_third_party_vendor_risk_score.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced bcbs-239 in regs with dora and eba-outsourcing-guidelines: third-party ICT risk is governed by DORA Articles 28-30 and EBA/GL/2019/02, not by risk data aggregation principles.
- Added supports_critical_function_flag and risk_tier: the critical-or-important-function dimension is the primary axis of vendor risk under DORA and the EBA outsourcing guidelines.
- Added annual_contract_value with currency_code and open_findings_count so concentration_risk_flag and score movements can be explained from the data rather than asserted.
- Added country_code (fk to the ISO 3166 master) for geographic concentration and data-transfer analysis.
- Dropped last_audit_date and next_review_date: assessment-workflow scheduling belongs in the vendor master, not in the score fact.
- Defined score direction (0-100, higher means more risk) on all three scores and declared them and the contract value non-additive across assessment dates.
- Revised vendor_category enum to remove the TECHNOLOGY/CLOUD overlap and add data-provider, payment-processing and outsourced-operations classes.
- Extended retention from P3Y to P7Y so assessment history outlives the arrangement for supervisory review of outsourcing records.

Open questions for the data owner:

- Which spend-share and single-provider thresholds set concentration_risk_flag, and are they the same as those used for the DORA register of information?
- Is vendor_id the identifier used in the DORA register of information (LEI or EUID), or is there a separate vendor master to reference?

### DP389 Operational Loss Event Data (ORX)

[Contract](bronze/dp389_operational_loss_event_data_orx.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the invented loss_category enum with event_type_level1 holding the seven Basel/CRR Level 1 event types that ORX and COREP C 17 require.
- Replaced the business_line enum with the eight Basel business lines of CRR Table 2 used for COREP operational risk reporting.
- Gave root_cause_code the Basel cause taxonomy (people, process, systems, external events) instead of an unconstrained code.
- Added accounting_date, legal_entity_id, currency_code and credit_boundary_flag: the Basel SMA loss data set needs all three dates, the entity, the currency and boundary-event exclusion.
- Renamed loss_amount to gross_loss_amount and affected_customers to affected_customer_count with measure:sum; count_distinct on a stored count is meaningless.
- Extended retention from P7Y to P10Y because the Basel III SMA loss component uses a ten-year loss history.
- Added crr and basel-iii to regs alongside bcbs-239: loss data criteria come from the CRR operational risk articles, not from data aggregation principles.
- Rewrote purpose to state the permitted AI use (summarise frequency, severity and causes) and the boundary against attributing losses to individuals.

Open questions for the data owner:

- Are insurance recoveries captured separately from other recoveries, as the Basel SMA loss data criteria require?
- When one event has impacts on several dates, which loss_date row carries the event-level discovery_date and closure_status?

### DP390 Capital Adequacy Ratio (CET1)

[Contract](gold/dp390_capital_adequacy_ratio_cet1.fluid.yaml) - gold - 13 columns before review, 15 after.

- Dropped the stored cet1/tier1/total ratio columns (measure:avg averaged ratios across entities); the ratios are now ratio metrics over the capital and RWA measures.
- Added consolidation_scope to the pk: a parent entity reports individual and consolidated ratios for the same date, so the old key was not unique.
- Replaced excess_cet1_pct (invalid range rule on a stored ratio) with cet1_headroom_amount plus the P2R, P2G, combined buffer and overall CET1 requirement percentages.
- Added currency_code as an fk to the Currency Master so amounts are not silently assumed to be EUR and are never added across currencies.
- Declared CET1, Tier 1, total capital, RWA and headroom non-additive over as_of_date: they are stocks at a date, latest snapshot only.
- Removed calculation_method (the SA/IRB mix is not an entity-level attribute of the ratio and lives in DP391) and added output_floor_binding for CRR3.
- Moved amounts to DECIMAL(24,6) and percentages to DECIMAL(9,6) with range 0..100 per house conventions.

Open questions for the data owner:

- Are fully-loaded (post-transitional) capital figures needed as separate rows or columns alongside the applicable transitional basis?
- Are non-quarter-end as_of_date rows daily estimates from finance, and should they be excluded from regulatory-facing reconciliation?

### DP391 Risk-Weighted Asset (RWA) Calc

[Contract](silver/dp391_risk_weighted_asset_rwa_calc.fluid.yaml) - silver - 10 columns before review, 13 after.

- Added calc_approach to the pk: under permanent partial use an entity holds standardised and IRB rows for the same exposure class and date, so the old key was not unique.
- Dropped average_risk_weight_pct (measure:avg on a stored ratio); RWA density is now a ratio metric of risk_weighted_assets over exposure_value.
- Renamed exposure_amount to exposure_value (EAD after CRM and CCFs, the RWA base) and added original_exposure_amount so the CRM and CCF effect can be explained.
- Replaced the vague collateral_haircut_amount with crm_reduction_amount; removed cva_adjustment (a separate own funds requirement, DP469) and filler rounding_difference.
- Added standardised_equivalent_rwa and expected_loss_amount for the CRR3 output floor and IRB EL shortfall, plus exposure_count and calculation_run_id for traceability.
- Extended asset_class to the CRR exposure classes (institutions, real estate, securitisation) and dropped INTERNAL_MODEL, which is not a credit risk RWA approach.
- Added currency_code (fk Currency Master), moved amounts to DECIMAL(24,6) and declared every amount and count non-additive over as_of_date.

Open questions for the data owner:

- Are counterparty credit risk exposures (SA-CCR or IMM) included under these exposure classes or reported as a separate class?
- Which output floor phase-in factor applies at each as_of_date, and is the floor applied at group level only or also per entity?

### DP392 Interest Rate Risk in Banking Book

[Contract](gold/dp392_interest_rate_risk_in_banking_book.fluid.yaml) - gold - 10 columns before review, 15 after.

- Added shock_scenario to the pk (six EBA standard shocks plus BASELINE): the draft kept a free-text scenario outside the key while hard-coding +100bp in column names, so rows were not unique.
- Replaced nii_impact_bps_100, pfe_impact_bps_100 (PFE is a counterparty credit term) and asymmetric_shock_impact_bps with delta_nii_amount and delta_eve_amount in currency_code.
- Dropped duration_months (measure:avg of a per-unit figure) in favour of pv01_amount, a cash sensitivity that is additive across buckets at one date.
- Dropped confidence_level_pct (deterministic standard shocks have no confidence level) and added shock_size_bps per the EBA RTS calibration.
- Added repricing_assets_amount and repricing_liabilities_amount to explain the gap, and tier1_capital_amount and delta_eve_limit_amount for the outlier test and limit utilisation.
- Added currency_code (fk Currency Master) and behavioural_model_version for traceability to the deposit decay and prepayment models.
- Declared all amounts non-additive over as_of_date and added basel-iii to regs (IRRBB is Basel Pillar 2, CRD Art. 84 and 98).

Open questions for the data owner:

- Is a per-currency grain required (EBA material-currency outlier test with 50% offset of gains), or is the reporting-currency aggregate sufficient?
- Are bucket-level delta_eve contributions produced by the ALM engine directly or allocated from the entity total, and by which method?

### DP393 Behavioral Deposit Decay Model

[Contract](silver/dp393_behavioral_deposit_decay_model.fluid.yaml) - silver - 10 columns before review, 16 after.

- Added calibration_balance_amount, core_balance_amount and expected_monthly_runoff_amount so the core/non-core split and decay can be balance-weighted instead of averaged across products.
- Changed monthly_decay_rate_pct from measure:avg to attr: a decay rate cannot be averaged across cohorts, so a balance-weighted ratio metric replaces the average.
- Added irrbb_deposit_category (retail transactional, retail non-transactional, wholesale): the BCBS IRRBB category whose core-proportion and average-maturity caps apply.
- Added weighted_average_life_months and pass_through_rate_pct: behavioural maturity and deposit beta are the NMD parameters the ALM engine actually consumes.
- Added currency_code (fk to the Currency Master) and model_status so balances are not mixed across currencies and only the production calibration is used.
- Fixed sample_deposit_count from count_distinct to a summed snapshot count; renamed confidence_interval_95_pct to decay_rate_ci95_halfwidth_pct and made it an attr.
- Dropped model_performance_r2 and data_quality_flag: fit statistics belong in the model validation record and completeness is covered by sample size, window and a DQ rule.
- Retention raised from P3Y to P7Y and basel-iii added to regs because the calibrations underpin IRRBB Pillar 2 measures and must stay reproducible for supervisors.

Open questions for the data owner:

- Are multi-currency deposit products calibrated per currency? If so currency_code must join the primary key.
- Who signs off the PRODUCTION model_version each quarter, and is the sign-off recorded in the model validation record (DP380)?

### DP394 Prepayment Risk Model

[Contract](silver/dp394_prepayment_risk_model.fluid.yaml) - silver - 10 columns before review, 16 after.

- Changed quarterly_prepayment_rate_pct, rate_incentive_elasticity and the confidence band from measure:avg to attr: rates and elasticities cannot be averaged across cohorts.
- Added outstanding_balance_amount and expected_quarterly_prepayment_amount so prepayment can be balance-weighted through a ratio metric and annualised to a CPR.
- Added refinancing_incentive_bps and weighted_average_remaining_term_months: the drivers an ALM user needs to explain the modelled speed and its duration impact.
- Added currency_code (fk to the Currency Master), rate_type and model_status so amounts stay single-currency and only the production calibration feeds the ALM engine.
- Fixed sample_loan_count from count_distinct to a summed snapshot count and renamed confidence_interval_95_pct to prepayment_rate_ci95_halfwidth_pct.
- Replaced the cohort_quarter regex with the YYYY-Qn form (2021-Q3) so vintages sort chronologically and match the cohort naming used elsewhere.
- Dropped model_performance_rmse: fit statistics belong in the model validation record (DP380), not in the parameter table the ALM engine consumes.
- Retention raised from P3Y to P7Y and basel-iii added to regs because prepayment assumptions underpin IRRBB Pillar 2 measures and must stay reproducible.

Open questions for the data owner:

- Does the quarterly rate cover only voluntary full and partial prepayments, or also curtailments and defaults as in a total-termination CPR?
- Which market reference rate defines refinancing_incentive_bps per product: the bank's own new-business rate or a swap rate of matching tenor?

### DP395 Probability of Default (PD)

[Contract](silver/dp395_probability_of_default_pd.fluid.yaml) - silver - 12 columns before review, 16 after.

- Renamed observation_period to pd_horizon: the values (1Y, 3Y, 5Y, LIFETIME) are the forward PD horizon, not the historical observation window, which observation_years already holds.
- Added model_date to the primary key so successive calibrations are kept rather than overwritten; IFRS 9 and IRB need prior PDs to explain provision and RWA movements.
- Changed pd_pct and its confidence bounds from avg/min/max measures to attrs: probabilities cannot be summed or averaged; added exposure_amount and pd_weighted_exposure_amount for a weighted PD metric.
- Added pd_ttc_pct so the through-the-cycle PD used for IRB capital sits beside the point-in-time PD used for IFRS 9 ECL, with pd_pct defined as the PIT estimate.
- Renamed non_default_count to obligor_count (cohort total) so the observed default rate is a direct ratio metric for back-testing against the modelled PD.
- Replaced rating_transition_matrix_id, an fk no product owns, with model_id referencing the model risk record (DP380) and a model_version attr; added currency_code for exposures.
- Dropped model_stability_index: population stability monitoring belongs in the model drift alert product (DP418), not in the PD table the ECL engine consumes.
- Retention raised from P7Y to P10Y because PD estimates underpin IRB capital and must be reproducible for supervisory model reviews.

Open questions for the data owner:

- Is the LIFETIME PD stated to the segment's weighted remaining maturity, or should the ECL engine receive a per-year PD term structure to match each contract?
- Is internal_rating_grade the bank masterscale expressed as agency-equivalent letters, or should the native masterscale codes be used instead?

### DP396 Loss Given Default (LGD)

[Contract](silver/dp396_loss_given_default_lgd.fluid.yaml) - silver - 12 columns before review, 15 after.

- Replaced measure:avg on lgd_estimate with an attribute plus ead_amount and loss_given_default_amount measures, so LGD aggregates exposure-weighted via a ratio metric, not a simple average.
- Dropped rating_agency, confidence_level and volatility, which are not outputs of an LGD model, and recovery_rate, which is simply one minus lgd_estimate.
- Replaced collateral_haircut, a rate that cannot be averaged, with collateral_value_amount, the post-haircut collateral value that drives secured LGD.
- Removed the invented BASE|STRESS|RECOVERY enum from scenario_id, which now takes values from the Stress Test Scenario Matrix, and added scenario_type (IFRS 9 scenarios and Basel DOWNTURN).
- Added currency_code so amounts are never added across currencies, plus margin_of_conservatism (EBA/GL/2017/16) and facility_grade (CRR Art. 170).
- Added model_id as a foreign key to the model inventory beside model_version, and replaced the vague JUNIOR value with JUNIOR_SUBORDINATED in seniority_class.
- Declared all amounts non-additive across as_of_date, added four KPI metrics and two DQ rules, and rewrote purpose with the permitted AI use and its boundary.

Open questions for the data owner:

- Are DOWNTURN rows the final regulatory LGD after margin of conservatism and the Basel III LGD floors, or the pre-floor model output?
- Is ead_amount the regulatory (CCF-based) EAD identical to DP397 ead_estimate for the same key, or the IFRS 9 exposure path?

### DP397 Exposure at Default (EAD)

[Contract](silver/dp397_exposure_at_default_ead.fluid.yaml) - silver - 12 columns before review, 15 after.

- Changed ead_estimate from measure:avg to measure:sum, non-additive over as_of_date: EAD is a monetary stock that sums across facilities at one date and is never averaged.
- Made the credit conversion factor (renamed from ccf_factor) an attribute instead of an averaged measure; the effective CCF is now a derived metric from EAD, drawn and undrawn totals.
- Dropped draw_probability and margin_rate_bps, which are not EAD parameters (pricing belongs to the facility master), and renamed undrawn_commitment to undrawn_commitment_amount.
- Added exposure_class (CRR Art. 147 classes) and ead_method (SA, FIRB, AIRB, SA_CCR, IMM) so EAD can be grouped by portfolio and its calculation explained.
- Added netting_set_id and model_id foreign keys tying derivative and SFT rows to their netting-set exposure and CCF model, plus model_version for traceability.
- Replaced SWAP and REPO in facility_type with DERIVATIVE and SFT, added LETTER_OF_CREDIT, and added ifrs-9 to regs because EAD feeds ECL.
- Added four KPI metrics (total EAD, drawn, undrawn, effective CCF), two DQ rules (EAD identity and day-on-day anomaly) and a purpose with the AI boundary.

Open questions for the data owner:

- Is ead_estimate the regulatory 12-month EAD only, or is the IFRS 9 lifetime EAD term structure for revolvers held elsewhere?
- Are defaulted facilities carried with ead_estimate equal to current exposure and credit_conversion_factor null, or excluded from the product?

### DP398 Expected Credit Loss (IFRS 9 / CECL)

[Contract](gold/dp398_expected_credit_loss_ifrs_9_cecl.fluid.yaml) - gold - 12 columns before review, 16 after.

- Changed ead_input from measure:avg to measure:sum and pd_input and lgd_input from averaged measures to attributes; probabilities and loss rates must not be averaged across contracts.
- Dropped net_carrying_amount, which is gross_carrying_amount minus total_ecl_provision, and exposed it as a derived metric instead.
- Added legal_entity_id and currency_code, without which allowances cannot be reconciled to the general ledger or reported by entity, and facility_id linking to the EAD and LGD rows.
- Added accounting_framework (IFRS9 or CECL) and the POCI value to ecl_stage, because CECL has no stages and purchased or originated credit-impaired assets are never staged.
- Added days_past_due, the objective backstop behind stage 2 (30 days) and stage 3 (90 days) classification that explains most stage assignments.
- Declared all allowance, carrying and EAD amounts non-additive across as_of_date and added coverage-ratio and net carrying metrics plus stage-consistency and GL reconciliation DQ rules.
- Pointed customer_id at Customer Demographics as its owning product and rewrote purpose with the permitted AI use (explaining stage and coverage) and its boundary.

Open questions for the data owner:

- Does the engine also produce the period impairment charge and write-offs, or must Financial Control derive them from allowance movements?
- Should the ECL engine model_id and the macro-scenario weights of each run be carried on the row for BCBS 239 traceability?

### DP399 Macroeconomic Overlay Factors

[Contract](bronze/dp399_macroeconomic_overlay_factors.fluid.yaml) - bronze - 11 columns before review, 16 after.

- overlay_factor changed from measure:avg to attr DECIMAL(12,8): a per-overlay multiplier is never meaningfully averaged across overlays.
- Added modelled_ecl_amount so each overlay can be expressed relative to the model ECL it adjusts, the KPI auditors and the EBA monitor.
- Added currency_code (fk DP021) and legal_entity_id (fk DP001): the ECL amounts had neither a currency nor a reporting entity.
- Replaced free-text macro_variable with indicator_code, an fk to the Economic Indicator Master (DP019).
- Added stage_scope and next_review_date: overlays are stage-specific and supervisors expect a defined review date; EXPIRED added to status.
- overlay_type enum aligned to EBA overlay reason classes (macro, sector, model limitation, data limitation, geopolitical, climate).
- Both ECL amounts declared non-additive across as_of_date as snapshot stocks and typed as money DECIMAL(24,6).
- purpose rewritten to state the permitted AI use and its boundary; four overlay KPIs added.

Open questions for the data owner:

- Is modelled_ecl_amount the pre-overlay ECL at exactly the overlay scope (entity, portfolio, stage), sourced from the same ECL engine run as DP398?
- Does an overlay keep its overlay_id across quarterly re-approvals, or is a new id issued each time it is re-sized?

### DP400 Trade Surveillance Alert

[Contract](silver/dp400_trade_surveillance_alert.fluid.yaml) - silver - 12 columns before review, 16 after.

- trader_id renamed employee_id and pointed at the Employee Trading Policy Master (DP051): no product owns trader_id, so the fk was dangling.
- Added communication_id and execution_ts and replaced communication_date_ts with communication_ts, so each alert links to its recorded evidence and the comms-to-trade lag is explicit.
- Added disposition (FALSE_POSITIVE, TRUE_POSITIVE, STOR_FILED) so false-positive rate and STOR outcomes are measurable; compliance_escalation dropped as redundant with investigation_status.
- Added currency_code (fk DP021) and desk_id; execution_amount renamed execution_notional_amount, since a notional without a currency is unusable.
- instrument_id made a required fk to the Financial Instrument Base (DP008) instead of an optional public dim.
- alert_type enum reworked to comms-to-trade scenarios (keyword match, pre-trade contact, counterparty pattern) alongside the volume, price and timing rules.
- mifir removed from regs: transaction reporting is not the governing rule here; MAR Article 16 and MiFID II Article 16(7) are.
- purpose rewritten to state the permitted AI use and its boundary; three KPI metrics added.

Open questions for the data owner:

- Which communications archive (voice, chat, e-mail) is the system of record behind communication_id, and is it exposed as a data product?
- Is risk_score calibrated on one scale across all alert types, or per scenario, so that averages across scenarios are comparable?

### DP401 Insider Trading Probability

[Contract](silver/dp401_insider_trading_probability.fluid.yaml) - silver - 12 columns before review, 16 after.

- trader_id renamed employee_id and pointed at the Employee Trading Policy Master (DP051): no product owns trader_id, so the fk was dangling.
- confidence_interval (a single percent labelled as an interval) replaced by model_id, an fk to the model inventory (DP380), so every score traces to a validated model version.
- Free-text correlated_event and event_disclosure_date replaced by an event_type enum and event_disclosure_ts, since intraday correlation needs the announcement time.
- Added insider_list_match (MAR Article 18 insider-list membership at execution) and profit_or_loss_avoided_amount, the two strongest insider-dealing indicators.
- Added executed_notional_amount with currency_code (fk DP021) so flagged exposure can be sized; instrument_id made an fk to DP008.
- as_of_date replaced by scored_ts: with pk trade_id the row holds the latest score, and the time it was produced matters for audit and rescoring.
- position_direction renamed side (FIX tag 54 term); purpose rewritten to state the permitted AI use and its boundary; four KPI metrics added.

Open questions for the data owner:

- Is there an announcement or event master (ad-hoc disclosure or RNS identifier) that trades should reference instead of event_type plus disclosure timestamp?
- Does the scored population include client trades (STOR obligation) or only employee and firm trades, and where does the account identifier live?

### DP402 Limit Breach Exception

[Contract](bronze/dp402_limit_breach_exception.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Made trader_id a plain pii attribute: no product in the index owns trader_id as a key, so it cannot be a foreign key.
- Added legal_entity_id and currency_code foreign keys so breach amounts are attributed to an entity and are never added across currencies.
- Renamed the vague limit_name to limit_id and added limit_level (BOARD, CRO, DESK, TRADER) so the escalation path of a breach is explicit.
- Added book_id so a breach can be reconciled to the book whose VaR, notional or P&L was measured by the limits engine.
- Renamed approved_by to approver_id and marked it pii because it identifies a person; ESCALATED added to the status enum.
- Removed dora from regs (a risk-limit breach is not an ICT incident), added crd-iv, and raised retention from P1Y to P7Y as a risk-governance record.
- Declared limit_value, actual_value and breach_amount as snapshot measures (max), non-additive across time, limit types or currencies.
- Added KPI metrics for total breach minutes, peak excess and utilisation ratio, and rewrote purpose with one concrete permitted AI use.

Open questions for the data owner:

- Does one limits master own limit_id across VaR, notional and stop-loss limits, or do limit_ids come from several engines?
- Are soft-limit (warning threshold) crossings recorded here, or only hard-limit breaches?

### DP403 Concentration Risk Limit

[Contract](bronze/dp403_concentration_risk_limit.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the overlapping dimension values (SECTOR/INDUSTRY, COUNTRY/GEOGRAPHY) with SINGLE_NAME, CONNECTED_GROUP, ISSUER, SECTOR, COUNTRY, REGION and CURRENCY as used in the CRR large-exposure regime.
- Removed the stored utilisation_pct (open-ended range, non-additive) and defined limit_utilisation as a ratio metric of current_exposure over max_exposure_limit.
- Added legal_entity_id and currency_code foreign keys: a concentration limit belongs to an entity and its amounts need a currency.
- Added exposure_type, limit_category and limit_basis so consumers know which exposure measure the cap applies to and what max_exposure_pct is a percentage of.
- max_exposure_pct became an attribute (a policy parameter, never averaged); money columns moved to DECIMAL(24,6); dimension_code sensitivity raised from none to internal.
- Declared max_exposure_limit and current_exposure as snapshot measures, additive across limits at one date only and never across dates.
- Replaced large-exposure-regulation with crr in regs, replaced the AMENDED status with EXPIRED, and set fresh to P1D to match the daily latency.
- Rewrote purpose with one concrete permitted AI use and added total limit, total exposure, utilisation and headroom KPI metrics.

Open questions for the data owner:

- Which engine is the golden source of current_exposure (credit-risk EAD or front-office positions), and is it net of eligible credit risk mitigation per CRR?
- Are group-of-connected-clients limits maintained here, or only in COREP Large Exposures (DP453)?

### DP404 Initial Margin Margin Period of Risk

[Contract](bronze/dp404_initial_margin_margin_period_of_risk.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed netting_agreement_id to the canonical netting_set_id: MPOR is set per netting set (CRR Article 285) and no other product referenced the old name.
- mpor_days changed from measure:avg to measure:max and confidence_level_pct to an attribute; averaging a horizon or a confidence level across netting sets is meaningless.
- Replaced estimation_method (HISTORICAL, CONSERVATIVE, STRESS) with mpor_basis, the regulatory reason for the MPOR: floor, large netting set, illiquid collateral, disputes or override.
- Replaced asset_class with netting_set_type (OTC derivatives, SFT, long settlement, cleared client), which is what determines the MPOR floor.
- Added counterparty_id, remargin_period_days, trade_count and margin_dispute_count so the MPOR determination can be reproduced and explained.
- Removed approval_officer_id (no owning product, personal data) in favour of approval_reference; renamed source_model_id to model_id referencing the model inventory.
- Added crr to regs, closed the open-ended ranges, made approval_date optional for DRAFT rows and rewrote purpose with one concrete permitted AI use.
- Added KPI metrics for the longest MPOR, trades under an extended MPOR and total margin disputes.

Open questions for the data owner:

- Is MPOR held per netting set and IM currency because CSAs have separate currency silos, or is currency_code redundant in the key?
- Does margin_dispute_count follow the CRR test (disputes lasting longer than the MPOR in the previous two quarters) or count all disputes?

### DP405 Step-In Risk Exposure

[Contract](silver/dp405_step_in_risk_exposure.fluid.yaml) - silver - 12 columns before review, 16 after.

- Dropped scenario_name: it was not in the pk, so stress variants would have broken row uniqueness; stress overlays belong in DP383.
- Replaced exposure_rationale with step_in_indicator using the BCBS 2017 indicator list; CONTRACTUAL contradicts step-in risk, which is non-contractual by definition.
- Replaced consolidation_treatment (mixed IFRS derecognition and US GAAP VIE terms) with consolidation_scope covering accounting versus prudential scope.
- Dropped assessment_confidence_pct (vague averaged score) in favour of conversion_factor_pct as an attribute plus contractual_exposure_amount as a measure.
- Added currency_code fk, step_in_risk_rating, step_in_response and past_support_flag so exposures can be filtered, explained and tied to the BCBS response menu.
- Declared the three amounts as point-in-time stocks (nonadd over as_of_date) and renamed implicit_exposure_amount to step_in_exposure_amount.
- Recast vehicle_type around real entity types (ABCP conduit, MMF, SIV, covered bond vehicle); SECURITISATION_TRANCHE is a position, not an entity.
- Changed latency to periodic with monthly freshness: step-in self-assessments are periodic, not daily, under the BCBS guidelines.

Open questions for the data owner:

- Are conversion factors set per vehicle_type by group policy, or entity by entity by the assessor?
- Does scope include funds managed by the group's asset manager, or only sponsored SPVs and conduits?

### DP406 Securitization Retained Tranche

[Contract](silver/dp406_securitization_retained_tranche.fluid.yaml) - silver - 13 columns before review, 16 after.

- Removed sa-ccr and ifrs-9 from regs: SA-CCR covers derivative counterparty risk and IFRS 9 derecognition is accounting; added the EU Securitisation Regulation.
- Replaced capital_treatment (F-IRB/A-IRB apply to the underlying pool, not to securitisation positions) with capital_approach: SEC-IRBA, SEC-SA, SEC-ERBA, IAA or 1250 percent.
- Replaced the averaged retained_percentage with retained_nominal_amount next to nominal_value_amount and a retained_share_of_tranche ratio metric.
- Dropped capital_relief_amount (a deal-level figure that double counts across tranche rows) for pool_rwa_unsecuritised_amount as a deal-level attribute plus rwa_amount per tranche.
- Made risk_weight_pct an attribute (a rate is never averaged) with range 0..1250 and added attachment_point_pct and detachment_point_pct per CRR Art 256.
- Added currency_code fk, tranche_seniority, retention_method (SecReg Art 6(3)) and srt_status (CRR Art 244/245) so SRT and retention compliance can be filtered.
- Dropped tranche_rating, origination_date, maturity_date and audit_sign_off_date to stay within 16 columns; ratings and dates belong in the deal and instrument masters.
- Set originator_lei sensitivity to none (LEIs are public) and declared the nominal and RWA columns as stocks, non-additive over as_of_date.

Open questions for the data owner:

- Is pool_rwa_unsecuritised_amount recomputed by the RWA engine each as_of_date, or frozen from the SRT notification at closing?
- Is STS designation and the 10 percent senior floor already reflected in risk_weight_pct, or is an sts_flag column needed?

### DP407 Cloud Concentration Risk

[Contract](silver/dp407_cloud_concentration_risk.fluid.yaml) - silver - 13 columns before review, 16 after.

- Added assessment_date to the pk: with weekly snapshots, system_id plus csp_name alone cannot identify a row, so history would have overwritten itself.
- Fixed contractual_sla_pct: DECIMAL(5,4) cannot hold 99.9; now contractual_availability_pct DECIMAL(9,6) as an attribute, since availability is a rate never summed or averaged.
- Replaced remediation_owner_id (an fk no product owns) with org_unit_id referencing the Organization Direction Master.
- Replaced criticality_tier (not a DORA classification) with cif_flag for critical or important functions, and contingency_plan_status with exit_plan_status per DORA Art 28(8).
- Dropped the summed redundancy counts and dependency_type; added substitutability and ctpp_designated_flag as used in the DORA register of information.
- Added country_code (hosting location) and annual_cost_amount with currency_code so concentration can be measured by spend, as the register requires.
- Made failover_time_sla_minutes a per-system attribute rto_minutes and declared outage hours and cost as snapshot measures, non-additive over assessment_date.
- Removed bcbs-239 from regs (not a risk data aggregation product) and raised class to confidential because annual provider spend is a commercial figure.

Open questions for the data owner:

- Is annual_cost_amount allocated per system from provider invoices, or is the contract value repeated on each system row?
- Are sub-outsourcing chains (a SaaS vendor hosted on a hyperscaler) captured as a second row with the underlying CSP?

### DP408 Data Privacy Incident Log

[Contract](bronze/dp408_data_privacy_incident_log.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced discovery_date (DATE) with awareness_ts (TIMESTAMP): the GDPR Article 33 72-hour clock starts at the moment of awareness and cannot be measured in whole days.
- Split notification tracking into sa_notification_status and sa_notification_ts (Article 33) and data_subject_notification_status (Article 34); the draft conflated the two duties.
- Added risk_to_individuals (UNLIKELY|RISK|HIGH_RISK), the EDPB threshold that decides whether Article 33 and Article 34 apply; the draft carried no risk assessment at all.
- Merged the overlapping data_categories and personal_data_types into data_categories plus special_category_flag (Article 9/10 data) and added records_affected_count per Article 33(3)(a).
- Rebased incident_type on real breach causes and added breach_nature (confidentiality, integrity, availability per EDPB); ENCRYPTION_FAILURE is a control failure, not a breach type.
- Replaced the unowned fk investigation_officer_id with legal_entity_id (controller, DP001) and org_unit_id (accountable unit, DP026); dropped forensic_reference and containment_date for case_status.
- Removed bcbs-239 from regs (not risk data aggregation), added dora_major_incident_flag for the DORA Article 19 overlap, set kind to table and retention to P7Y for limitation periods.
- Set ai to restricted with a purpose permitting only aggregate breach KPIs; the draft named no permitted AI use, which the product policy requires.

Open questions for the data owner:

- Is a data subject present in several breaches counted once per breach? Confirm the counting basis before totals go to the board or the supervisory authority.
- Which system is the golden source of the breach register: the GRC tool, the ITSM ticketing system or the DPO case file?

### DP409 Right to be Forgotten Request

[Contract](bronze/dp409_right_to_be_forgotten_request.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced customer_reference, wrongly described as not PII (pseudonymised data is personal data), with token_id, a vault token owned by DP416 whose mapping is destroyed when erasure completes.
- Replaced the unowned fk dpo_reference_id with legal_entity_id, the controller entity answering the request (DP001); the DPO is a function per controller, not a per-request dimension.
- Corrected the deadline to the GDPR Article 12(3) one-month period (extendable by two months) and added response_date, the date the data subject was answered, so timeliness is measurable.
- Renamed denial_reason to refusal_ground with real Article 12 and 17 grounds (legal obligation, legal claims, manifestly unfounded, identity not verified); the draft values were not exemptions.
- Added PARTIALLY_COMPLETED, IDENTITY_PENDING, REFUSED and WITHDRAWN states and retention_expiry_date, because banks must keep AML and tax records and erase the remainder later.
- Added systems_erased_count so erasure progress per request can be computed, and data_subject_type because Article 17 also covers prospects, former customers and employees.
- Raised retention from P1Y to P7Y: the register is the accountability evidence for supervisory enquiries and Article 82 claims and holds only a token, never an identity.
- Set ai to restricted with a purpose allowing deadline and backlog monitoring only; the draft named no permitted AI use.

Open questions for the data owner:

- Is the token-to-identity mapping actually destroyed on completion, or does a suppression list keep a hash to prevent re-marketing?
- Which lineage source determines affected_systems_count: the data catalogue, the CDE inventory or a manual DPO checklist?

### DP410 Cross-Border Data Transfer Log

[Contract](silver/dp410_cross_border_data_transfer_log.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced transfer_date with transfer_ts: the product is intraday event monitoring and a DATE cannot order or window transfer events within the day.
- Renamed source/destination_jurisdiction to source/destination_country_code (ISO 3166-1 alpha-2 is a country code) and added adequacy_decision_flag, the Article 45 status the mechanism depends on.
- Replaced the unowned fk approval_authorization_id with transfer_register_id (Article 30 arrangement reference) and added monitoring_outcome so unregistered movements become visible.
- Replaced the vague recipient_identity with legal_entity_id (importer, DP001) and importer_role, and added org_unit_id (exporting unit, DP026) so transfers can be netted by exporter and importer.
- Extended legal_mechanism to the real Chapter V transfer tools (Article 45 adequacy, Article 46 SCC, BCR, code, certification, ad hoc clauses, Article 49 derogation) plus NONE_IDENTIFIED.
- Fixed risk_assessment_flag, whose TIEA label is a tax-treaty term: replaced by tia_review_date (transfer impact assessment per EDPB 01/2020), which also absorbs compliance_review_date.
- Added data_volume_bytes (network-sourced) as a second measure and widened data_category with IDENTITY, HEALTH and MIXED so special-category transfers are visible.
- Set ai to restricted with a purpose allowing mechanism and TIA monitoring only, and added upstream DP057 and DP022 for data-category and destination-country enrichment.

Open questions for the data owner:

- Does the network source identify data subjects reliably enough to populate individuals_count, or is it estimated from record counts?
- Which system holds the Article 30 transfer register that transfer_register_id points to, and is it the golden source for legal_mechanism?

### DP411 Data Mesh Ownership Directory

[Contract](bronze/dp411_data_mesh_ownership_directory.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Replaced primary_steward_id, secondary_steward_id and steward_email (fks no product owns, person-level data) with a roster_id fk to DP430 and a functional contact mailbox.
- Replaced free-text owning_business_unit with an org_unit_id fk to DP026 Organization Direction Master so ownership rolls up the organisation hierarchy.
- Fixed slo_availability_pct: DECIMAL(5,4) cannot even hold 99.99; now DECIMAL(9,6) range 0..100 aggregated by min, because averaging SLO targets across domains is meaningless.
- Domain archetype enum aligned to data mesh canon (SOURCE_ALIGNED, AGGREGATE, CONSUMER_ALIGNED); the old values mixed data classes with domain types.
- Replaced the single compliance_framework (with an unusable MULTI value) by personal_data_in_scope and highest_data_classification, which are decidable per domain.
- Added lifecycle_status, parent_domain_id, accountable_owner_role and cde_count so retired domains can be excluded and BCBS 239 CDE accountability can be rolled up.
- Retention raised from P3Y to P7Y because ownership assignments are governance evidence kept as records; purpose now names the permitted AI use and its boundary.
- Dropped creation_date as filler, declared domain_name unique and added four KPI metrics (product and CDE totals, personal-data product share).

Open questions for the data owner:

- Is a deputy or secondary steward recorded per domain in the DP430 roster, or does this directory need a second roster reference for continuity?
- Are availability and freshness objectives set per domain or per data contract (DP412)? If per contract, the domain values should be derived minima.

### DP412 Data Contract SLA Definition

[Contract](bronze/dp412_data_contract_sla_definition.fluid.yaml) - bronze - 12 columns before review, 16 after.

- product_id was described as the downstream consumer; it is the provider product that publishes under the contract, now an fk to DP510 Enterprise Data Mesh Index.
- reviewed_by_officer_id was an fk that no product owns; replaced by a roster_id fk to DP430 Federated Governance Roster for the approving member.
- quality_check_type dropped: a contract carries many DQ rules, so one type per contract row was wrong; quality_threshold_pct kept as the overall DQ pass gate.
- Percent targets moved from DECIMAL(5,2) to DECIMAL(9,6) and from avg to min, because averaging committed availability across contracts is meaningless.
- Added domain_id fk to DP411, contract_version, status and sla_driver so versions, live commitments and regulatory-driven contracts can be told apart.
- Added refresh_frequency and time_of_availability_utc, the ODCS slaProperties that express a delivery deadline; renamed uptime_sla_pct and recovery_objective_hours.
- notification_recipient_email removed: alert routing belongs to the owning domain mailbox in DP411 reached via domain_id, not duplicated per contract.
- ai changed from open to controlled to match the internal class, fresh set to P1D, and four KPI metrics on the weakest active guarantees added.

Open questions for the data owner:

- Is a contract scoped to a whole data product or to one output port? If per port, an output_port_id is needed and product_id alone is not enough.
- Where do the individual DQ rules behind quality_threshold_pct live (DP415 results or the contract YAML) so a breach can be attributed to a rule?

### DP413 Outbox Pattern CDC Stream

[Contract](bronze/dp413_outbox_pattern_cdc_stream.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Redesigned to the actual outbox pattern: table_name, primary_key_value, before_image_json and after_image_json leaked internal schemas, the very thing the pattern isolates consumers from.
- Events are now modelled as domain events with aggregate_type, aggregate_id, event_type and a schema-registered payload_json, routed to topic_name as the Debezium outbox router does.
- transaction_id fk pointed at business-transaction products (DP073, DP183) that own an unrelated key; dropped as an internal database detail consumers must not depend on.
- Added event_id UUID as unique idempotency key with a count_distinct measure, is_replay to separate snapshots from live commits, plus published_ts and payload_bytes.
- schema_version alone was unresolvable; added schema_id fk to DP375 Schema Registry Version so every payload resolves to its registered schema.
- Retention cut from P7Y to P90D: the stream is a transport carrying full payloads and the system of record keeps history; gdpr added because payloads carry customer data.
- payload_json marked pii and ai set to restricted; consumer_partition_key and operation_type dropped as redundant with aggregate_id and event_type.
- Four KPI metrics added (events, replays, replay share, mean lag), a gap-free sequence DQ rule and a lag and volume anomaly rule.

Open questions for the data owner:

- Is sequence_number global per source system or per outbox table or partition? If per partition, the key needs a partition column to stay unique.
- Which aggregate types carry personal data, so GDPR retention and masking can be enforced per topic instead of restricting the whole stream?

### DP414 Dead Letter Queue (DLQ) Dump

[Contract](bronze/dp414_dead_letter_queue_dlq_dump.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Changed original_message_id from fk to a count_distinct measure: no product owns that key, and the DLQ needs a countable message measure for its KPIs.
- Dropped assigned_to_engineer_id (no owner, and assignment is ticketing state); added product_id fk to DP510 so each rejection routes to its owning data product.
- Replaced free-text expected_schema_version with schema_id and schema_version fks to DP375 so rejections tie to a registered schema version.
- Added source_partition, source_offset and resolved_ts so engineers can locate the original record for replay and measure time to resolution.
- Raised raw_message_bytes, class and ai to restricted and added gdpr to regs: dead-lettered payloads inherit customer PII or card data from their source topics.
- Extended rejection_category with DESERIALIZATION_FAILURE and PROCESSING_EXCEPTION, the two most common DLQ causes the original enum could not express.
- Set latency to near_realtime to match kind stream: records land on rejection and SRE alerting depends on them within minutes.
- Added four KPI metrics: dead-lettered messages, unresolved messages, unresolved share and total retry attempts.

Open questions for the data owner:

- Are payloads from PCI-scoped card topics landed here or diverted to the PCI vault; if here, is raw_message_bytes tokenised before landing?
- Who updates error_resolution_status (ticketing webhook or engineers directly), and is resolved_ts set for IGNORED as well as RESOLVED?

### DP415 Automated Schema Validation Result

[Contract](silver/dp415_automated_schema_validation_result.fluid.yaml) - silver - 12 columns before review, 16 after.

- Changed pipeline_build_id from fk to a count_distinct measure: no product owns build ids, and distinct builds are the denominator for gate KPIs.
- Added schema_id and schema_version fks to DP375 plus baseline_schema_version so each run states exactly which registered versions were compared.
- Added compatibility_mode with the Schema Registry levels so the rule under which drift was judged is explicit.
- Redefined drift_detected_flag as any difference from the deployed baseline, breaking or additive, so it is not a duplicate of breaking_change_count > 0.
- Made breaking_change_count and additive_field_count required: a completed gate run always yields counts, zero included.
- Added dora to regs: the gate is an ICT change-management control as well as a BCBS 239 data-architecture one.
- Purpose now names the permitted AI use (summarising outcomes) and its boundary (never altering a gate decision).
- Added four KPI metrics: builds validated, builds blocked, block rate and total breaking changes.

Open questions for the data owner:

- Where is the approver of a manual override recorded (change ticket or IAM log), and should a change_ticket_id be added here for audit?
- Should runs that gated a production deployment be retained P7Y as change-management evidence while branch builds keep P1Y?

### DP416 PII Masking Token Map

[Contract](bronze/dp416_pii_masking_token_map.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Renamed the capability from anonymisation to pseudonymisation: tokens are reversible in the vault, so the data stays personal data under GDPR Art. 4(5).
- Replaced unsalted original_value_hash with original_value_hmac, a keyed digest used only as a count_distinct measure: a plain SHA-256 of IBANs or birth dates is reversible by dictionary attack.
- Replaced custody_agreement_id with policy_id and data_field_id fks to DP057 and made issuing_hsm_id a plain attribute: no product owns those keys.
- Added legal_entity_id fk to DP001 as the GDPR controller on whose behalf the value was tokenised.
- Added CARD_PAN and POSTAL_ADDRESS to pii_category since pci-dss is in regs, plus a tokenisation_method dim naming the NIST FF1, FF3-1, vault or HMAC method.
- Replaced token_revocation_flag with token_status (ACTIVE, EXPIRED, REVOKED, ROTATED), added last_detokenized_ts and dropped the per-token detokenization_audit_enabled_flag.
- Downgraded encryption_key_version and expiry_ts from restricted: key identifiers are not key material and hiding them blocks rotation reporting.
- Added KPI metrics for protected values, active protected values, active token share and detokenisation requests; purpose now states that no AI use is permitted.

Open questions for the data owner:

- How does a right-to-be-forgotten request (DP409) reach this map: crypto-shred of the key version, deletion of the token row, or both?
- Is tokenisation deterministic per data_field_id and key version so one value yields one token, or are random vault tokens also issued?

### DP417 Vaulted Token Lookup

[Contract](silver/dp417_vaulted_token_lookup.fluid.yaml) - silver - 12 columns before review, 14 after.

- Renamed customer_ref to the canonical customer_id and pointed the fk at DP084, because no product in the index owned customer_ref.
- Added card_bin so the gateway can take scheme, domestic and debit-versus-credit routing decisions without detokenising the PAN.
- Added denied_detokenize_count so the failed access attempts that PCI DSS Requirement 10 obliges us to log can be monitored per token.
- Downgraded expiry_month_year from restricted to confidential: card expiry is cardholder data, not sensitive authentication data.
- Constrained token_id to 13-19 digits to match the stated format-preserving design, which keeps the ISO/IEC 7812 PAN length.
- Extended card_scheme with DINERS, JCB and UNIONPAY, which an EU acquiring gateway routes routinely.
- Retention raised from P1Y to P5Y so card-on-file tokens outlive the card validity period; purge is driven by expiry or revocation.
- Added four KPI metrics for lifetime detokenisations, denied attempts, total attempts and the denial rate.

Open questions for the data owner:

- Is the mapping purged at card expiry or on revocation, and has the PCI DSS retention policy signed off the P5Y cap?
- Is one token issued per PAN and domain (multi-use) or per transaction, which decides whether a keyed PAN hash plus token_domain is a unique key?

### DP418 Model Drift Detection Alert

[Contract](silver/dp418_model_drift_detection_alert.fluid.yaml) - silver - 12 columns before review, 16 after.

- Replaced the mixed drift_metric_name enum with drift_type (what degraded) and drift_statistic (which test), so PSI and AUC values are no longer pooled.
- metric_value became observed_value DECIMAL(18,8) aggregated with max instead of avg: averaging statistics on different scales across alerts is meaningless.
- Added baseline_value, model_version, feature_name and resolved_ts so an alert can be explained, attributed to a version and timed to closure.
- Dropped check_ts as a duplicate of alert_raised_ts to stay within 16 columns.
- records_analyzed changed from measure:sum to attr: detection windows of alerts for the same model overlap, so summing sample sizes double counts.
- Replaced dora with eu-ai-act: DORA covers ICT risk, while post-market monitoring of model drift is an EU AI Act Article 72 duty.
- Retention raised from P1Y to P7Y because drift history is model-risk evidence used across annual validation cycles and supervisory reviews.
- Added KPI metrics for the worst live drift value, detector confidence overall and on dismissed alerts, and the count of drifted features.

Open questions for the data owner:

- Which inventory is authoritative for model_id and model_version, and are challenger and shadow models monitored under the same identifiers?
- Is the breach direction per statistic held in the monitoring config, so threshold_value can be interpreted without reading the detector code?

### DP419 Explainable AI (XAI) SHAP Values

[Contract](gold/dp419_explainable_ai_xai_shap_values.fluid.yaml) - gold - 11 columns before review, 16 after.

- Replaced dora and ifrs-9 with gdpr and eu-ai-act: decision explanations serve GDPR Article 22 and the AI Act right to explanation, not ICT risk or ECL accounting.
- shap_value changed from avg to sum: contributions add up within a decision to prediction minus base value; added abs_shap_value (avg) for global importance and widened values to DECIMAL(18,8).
- Added output_scale and explainer_method because SHAP values cannot be interpreted without knowing the output space and the approximation used.
- Added decision_outcome and customer_id so declines can be explained to the data subject and adverse-action drivers analysed.
- feature_value re-classified from confidential to pii: it is the applicant's actual input (income, age band), personal data under GDPR.
- importance_rank made mandatory and (decision_id, importance_rank) declared unique so explanations can be presented in a stable order.
- Kind changed from feature_store to table: this is an explanation log of model outputs, not a store of input features.
- Retention raised from P1Y to P7Y: an explanation must outlive complaints, litigation and supervisory review of the underlying credit decision.

Open questions for the data owner:

- Are SHAP values stored in the model's raw output space (log-odds) or transformed to probability, and is that fixed per model version?
- Which decisions must be explained: all scored applications or only declines and referrals, and does the P7Y retention follow the loan record?

### DP420 AI Tool Access Log (OPA)

[Contract](bronze/dp420_ai_tool_access_log_opa.fluid.yaml) - bronze - 10 columns before review, 16 after.

- Dropped duration_seconds: an OPA authorization decision is point-in-time and has no session length; replaced by request_count, an additive counter for volume and denial-rate KPIs.
- Added org_unit_id (DP026), model_id (DP507), policy_version_id (DP373) and decision_id (DP372) as foreign keys so each decision ties to the org unit, governed model and policy that produced it.
- Added data_classification and request_channel dimensions: policies deny by data class, and auditors must separate human-initiated from agent-initiated use.
- Replaced the muddled tool_category and access_action enums with distinct AI-tool categories and gateway actions; access_result now uses the OPA outcomes ALLOW, DENY and ERROR.
- denial_reason became a coded enum, populated on every DENY or ERROR, so refusals can be classified in entitlement reviews instead of parsed from free text.
- Declared decision_id as an additional unique key and added four KPI metrics: request volume, denied requests, denial rate and RESTRICTED data allowed through.

Open questions for the data owner:

- Are agent-initiated requests logged under the delegating human user_id or under a separate machine identity, and does the policy treat them differently?
- Is data_classification asserted by the calling application or inferred by a gateway DLP scan before the OPA decision, and is it available for INVOKE calls?

### DP421 Generative AI Prompt Audit

[Contract](bronze/dp421_generative_ai_prompt_audit.fluid.yaml) - bronze - 10 columns before review, 16 after.

- Replaced compliance_status, a mutable workflow state that contradicts an immutable log, with dlp_action, the gateway outcome recorded at ingestion (ALLOWED, REDACTED, WARNED, BLOCKED).
- Replaced content_classification with data_classification (PUBLIC to RESTRICTED) and added detected_entity_types so leakage can be explained without storing prompt text.
- prompt_hash sensitivity corrected from encrypted to internal (a SHA-256 digest is not encryption); stored base64url-encoded with a 43-character regex.
- Added org_unit_id (DP026), tool_name and access_log_id (DP420) so prompts aggregate by unit and tool and trace back to the OPA decision that authorised them.
- Added attachment_count and a prompt_count additive counter; risk_score stays a 0-1 score that is averaged or maximised, never summed.
- Added four KPI metrics: prompt volume, blocked prompts, block rate and RESTRICTED prompts forwarded unredacted.

Open questions for the data owner:

- Does the DLP scan cover retrieved RAG context and agent tool outputs as well as the typed prompt, and are agent calls logged under the delegating user_id?
- Where is the raw prompt text retained for investigations, for how long, and who may retrieve it by prompt_hash?

### DP422 Market Abuse Regulation (MAR) Alert

[Contract](silver/dp422_market_abuse_regulation_mar_alert.fluid.yaml) - silver - 12 columns before review, 16 after.

- regs corrected: the alert is governed by MAR (EU) 596/2014 Art. 16, not MiFIR transaction reporting; mifid-ii kept for the underlying order and transaction record-keeping.
- pattern_type enum rebuilt on MAR typologies: the catch-all MANIPULATION removed; wash trading, marking the close, quote stuffing, benchmark manipulation, insider dealing and unlawful disclosure added.
- volumes_involved (units undefined) replaced by order_count, notional_amount in currency_code (DP021) and an alert_count counter; isin dropped as derivable from instrument_id via DP008.
- Added legal_entity_id (DP001) for the entity holding the STOR obligation and event_end_ts to bound the activity window; trader_id definition widened to the client account case.
- trader_id reclassified as pii because it identifies a person, so ai moved from controlled to restricted; confidence_score sensitivity lowered from confidential to internal.
- investigation_status end state REFERRED renamed STOR_SUBMITTED to match the MAR outcome; four KPI metrics added including the STOR conversion rate.
- Declared upstream typology detectors DP266, DP267 and DP401 and a DQ rule that the activity window must lie inside the alert time.

Open questions for the data owner:

- Should the STOR submission reference and NCA be carried on the alert, or only on the case record, so filings can be reconciled to alerts?
- Which surveillance model or scenario raised each alert is not carried; should model_id (DP507) be added for model-risk traceability?

### DP423 Whistleblower Report File

[Contract](bronze/dp423_whistleblower_report_file.fluid.yaml) - bronze - 10 columns before review, 15 after.

- Replaced the unowned fk assignee_officer_id with attr case_handler_id: audit committee members oversee, the Directive's impartial case handler investigates.
- Added legal_entity_id (fk DP001) and org_unit_id (fk DP026) so reports can be grouped by the entity whose channel received them and by the unit concerned.
- Added acknowledgement_date and feedback_provided_date, the Directive (EU) 2019/1937 Art. 9 seven-day and three-month deadlines the Audit Committee must evidence.
- Added case_outcome and reporting_channel dimensions; dropped the vague follow_up_required flag and replaced the raw SHA-256 hash column with evidence_vault_ref.
- Corrected purpose: confidentiality of reporting persons (Art. 16) bars AI access, not AML tipping-off rules; added the Whistleblowing Directive to regs.
- reporter_anonymity changed from attr to dim; ACKNOWLEDGED added to investigation_status; case_handler_id marked pii and optional until triage assigns it.

Open questions for the data owner:

- Is P7Y retention justified per case, or must records be purged once follow-up ends, as Directive Art. 18 and GDPR minimisation suggest?
- Which product owns the employee identifier used in case_handler_id, so it can become a governed foreign key rather than an attribute?

### DP424 Regulatory Fine Provision

[Contract](bronze/dp424_regulatory_fine_provision.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Replaced ifrs-9 with ias-37 in regs: provisions for regulatory fines and penalties are governed by IAS 37, not by the financial-instruments standard.
- Added as_of_date to the pk: the spec describes a period-end snapshot, so provision_id alone cannot identify a row; all amounts declared non-additive across dates.
- Split provision_status (PROBABLE|POSSIBLE|RESOLVED|WITHDRAWN) into IAS 37 outflow_likelihood PROBABLE|POSSIBLE|REMOTE and a lifecycle status OPEN|SETTLED|RELEASED.
- Renamed estimated_penalty_amount to provision_amount at DECIMAL(24,6) and added maximum_exposure_amount and settled_amount so contingent disclosure and utilisation can be reported.
- Added legal_entity_id (fk DP001) because a provision belongs to one reporting entity; replaced the regulator_code enum and jurisdiction_code with regulator_id (fk DP006).
- legal_case_id has no owning product, so it is now a plain attribute; added matter_opened_date and expected_settlement_date for ageing and timing of the outflow.
- last_update_date renamed last_reassessment_date (IAS 37.59 review at each reporting date); four KPI metrics and a GL reconciliation rule added.

Open questions for the data owner:

- Are provisions discounted to present value when settlement is more than twelve months out (IAS 37.45), and if so where is the discount rate held?
- Does Legal raise one provision per matter or one per legal entity affected, so can a single legal_case_id map to several provision_id values?

### DP425 Board Risk Appetite Statement

[Contract](bronze/dp425_board_risk_appetite_statement.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Made appetite_limit, early_warning_trigger and risk_capacity attributes instead of measure:max: RAS lines mix percentages, amounts and counts, so aggregating limits is meaningless.
- Replaced the ambiguous lower/upper thresholds with limit_direction (MAX cap or MIN floor), early_warning_trigger and FSB-style risk_capacity; DECIMAL(12,2) widened to (24,6).
- Added metric_unit and made currency_code optional: the old spec assumed every limit was a base-currency amount, which is false for CET1, LCR or loss-count appetites.
- Added legal_entity_id (fk DP001) and statement_version with a unique key over entity, version and metric_code; replaced unowned fk risk_owner_id with org_unit_id (fk DP026).
- Switched time to effective_from_date because validity drives limit-in-force lookups; approval_date kept as an attribute; no metrics because there are no additive measures.
- Replaced the eba pseudo-regulation with crd-iv in regs, corrected the BCBS 239 risk-type claim, extended risk_category, and set fresh to P1Y for at-least-annual re-approval.

Open questions for the data owner:

- Is the RAS approved per legal entity or only at group level with cascades, so can legal_entity_id ever be a subsidiary?
- Are qualitative appetite statements (for example zero tolerance for sanctions breaches) carried as SCORE lines or kept outside this product?

### DP426 KRI (Key Risk Indicator) Matrix

[Contract](silver/dp426_kri_key_risk_indicator_matrix.fluid.yaml) - silver - 13 columns before review, 16 after.

- measurement_value was measure:sum; KRIs have heterogeneous units, so it is now measure:max, non-additive across dates and never summed across indicators.
- Added appetite_id (fk to DP425) so every KRI is mapped to the Board appetite statement that the product is named for.
- Replaced the unowned fks owner_id and data_source_id with legal_entity_id (DP001) and org_unit_id (DP026), the keys that products actually own.
- Added warning_threshold and threshold_direction so AMBER/RED status can be derived for both higher-is-worse and lower-is-worse indicators.
- Replaced escalation_flag and escalation_level with rag_status (GREEN|AMBER|RED) and a 0/1 appetite_breach_indicator so breaches can be counted.
- trend_direction recoded from UP|DOWN|STABLE to IMPROVING|STABLE|DETERIORATING so the Board reads risk direction rather than arithmetic direction.
- Dropped previous_month_value (a derivable lag, wrong for non-monthly KRIs); unit_of_measure became an enum and currency_code was added for AMOUNT KRIs.
- Extended risk_category with CONDUCT and REPUTATIONAL; replaced the single ratio metric with breach-count and appetite-utilisation KPIs.

Open questions for the data owner:

- Is appetite_threshold on a row the version approved at measurement_date or the current statement, i.e. is the matrix restated when appetite changes?
- Are KRIs defined per legal entity (distinct kri_id per entity) or shared across entities with legal_entity_id as a scope attribute?

### DP427 RCSA (Risk Control Self-Assessment)

[Contract](bronze/dp427_rcsa_risk_control_self_assessment.fluid.yaml) - bronze - 13 columns before review, 16 after.

- assessment_period enum Q1|Q2|Q3|Q4 could not identify a period across years, so the key now carries a YYYY-Qn value validated by regex.
- Replaced business_unit_id (no owning product) with org_unit_id (DP026) and added legal_entity_id (DP001) so results roll up by entity.
- control_id kept but demoted to an attribute: no product owns a control library key, so it cannot be a foreign key.
- Added the missing RCSA core: risk_id, risk_title, inherent_risk_rating and residual_risk_rating; a control rating alone is not a risk and control self-assessment.
- risk_category mixed financial risk types an RCSA does not assess; replaced by basel_event_type using the seven Basel Level-1 operational risk event types.
- Removed assessor_name (a named employee is personal data that would force ai:restricted) and free-text notes; added control_type.
- remediation_required boolean and evidence_count replaced by a 0/1 control_gap_indicator measure so gaps and overdue remediations can be counted.
- Added control_gaps, overdue_remediations and high_residual_risk_gaps KPI metrics; the draft defined none.

Open questions for the data owner:

- Is rcsa_id stable across periods for the same risk-control pair, or re-issued each cycle (which would make assessment_period redundant in the key)?
- Does the register hold second-line challenge outcomes, and should a challenged rating overwrite the first-line rating or sit alongside it?

### DP428 Internal Audit Issue Log

[Contract](bronze/dp428_internal_audit_issue_log.fluid.yaml) - bronze - 13 columns before review, 16 after.

- audit_plan_id and responsible_manager_id were fks that no product owns; the first is now attribute audit_engagement_id, the second replaced by org_unit_id (DP026).
- Added legal_entity_id (DP001) so findings roll up to the entity whose Audit Committee owns them.
- OVERDUE removed from remediation_status (a derived condition, not a state) and replaced by overdue_flag; RISK_ACCEPTED added as a real closure route.
- days_open changed from measure:max to measure:avg so ageing is reported as average age, and defined as frozen at management completion.
- Added a 0/1 open_indicator measure so open, overdue and high-severity finding counts can be computed; the draft had no countable measure and no metrics.
- control_area extended with FINANCIAL_CRIME and DATA_GOVERNANCE, audit areas routinely reported to the committee but missing from the list.
- Added open_findings, overdue_open_findings, open_critical_high_findings and average_days_open KPI metrics.

Open questions for the data owner:

- Is the log a current-state table only, or should a status history (one row per finding and status change) be published for ageing analysis?
- Do regulator and external auditor findings sit in the same log, and if so is there a source flag to separate them from internal audit findings?

### DP429 BCBS 239 Maturity Scorecard

[Contract](silver/dp429_bcbs_239_maturity_scorecard.fluid.yaml) - silver - 13 columns before review, 16 after.

- Added bcbs_principle_id to the pk: with one principle per row, assessment_id and reference_date alone could not uniquely identify a row.
- Replaced the 1-5 CMMI-style maturity_level with compliance_rating on the BCBS progress-report scale (1 non-compliant to 4 fully compliant); target rating aligned to the same scale.
- remediation_plan_id and assessed_by_id were fks that no product owns: the plan id is now a plain attr and the accountable function is org_unit_id referencing DP026.
- Added legal_entity_id, assessment_type, principle_section, assessment_status and target_date so ratings can be scoped to an entity, filtered to approved rows and tracked to a deadline.
- Dropped the derivable previous_assessment_level and improvement_trajectory and the filler evidence count; added open_findings_count sourced from the DP428 issue log.
- Removed dora and eba from regs: DORA governs ICT risk, and RDARR compliance is reviewed by the ECB under BCBS 239, not by the EBA.
- Purpose now states the permitted AI use and its boundary; four KPI metrics and nonadd declarations for the snapshot measures were added.

Open questions for the data owner:

- Is the scorecard maintained at group level only, or also per material subsidiary as the ECB may request for local RDARR reviews?
- Should open findings be linked row-by-row to DP428 finding_id via a bridge product instead of a count?

### DP430 Federated Governance Roster

[Contract](bronze/dp430_federated_governance_roster.fluid.yaml) - bronze - 12 columns before review, 15 after.

- member_name and member_email are personal data: name tagged pii, email replaced by contact_id (DP025), class raised to confidential and ai moved from open to restricted.
- organization_unit_id and responsibility_domain pointed at nothing: renamed to the owned keys org_unit_id (DP026) and domain_id (DP411 Data Mesh Ownership Directory).
- Dropped tenure_days (summing tenure across people is meaningless and it is derivable) and last_activity_date (individual activity tracking conflicts with the no-profiling purpose).
- Added person_id as a count_distinct measure so headcount by role and domain counts people, not rows; a person may hold several roles.
- Governance roles re-based on data mesh practice (sponsor, lead, domain data owner, data product owner, steward, architect, platform, SME, audit observer); status lifecycle simplified.
- Added tenure_end_date, voting_member, deputy_roster_id and appointment_reference for point-in-time accountability, quorum checks and audit evidence.
- regs: replaced the unrecognised bia with gdpr (EU personal data) and bcbs-239 (Principle 1 roles and responsibilities); retention raised to P7Y as audit evidence.

Open questions for the data owner:

- Is the roster the system of record for appointments, or derived from HR and council minutes, and which one wins on conflict?
- Should member_name be dropped in favour of a join to DP029 so the bronze roster holds no directly identifying data?

### DP559 IFRS 9 Stage Assignment and Transition

[Contract](silver/dp559_ifrs_9_stage_assignment_and_transition.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain fixed at contract and reporting date as the brief requires; the prior stage is carried on the row so migrations are derived without self-joins.
- Stage values limited to the IFRS 9 and FINREP F 04 categories STAGE_1, STAGE_2, STAGE_3 and POCI; no transition codes were invented, transfers are derived from prior_stage_code versus stage_code.
- The SICR trigger is a staging-policy rule identifier (staging_rule_id) rather than an enum because IFRS 9 names indicators (5.5.9, 5.5.10, 5.5.11, B5.5.17) but defines no code list.
- Origination and current lifetime PD, days past due and the low-credit-risk exemption flag were added so every stage assignment can be re-derived and challenged.
- Gross carrying amount and currency were added as the only measure so F 12.02 transfers and stage shares can be computed; loss allowance and ECL stay in DP398.
- borrower_segment and internal_rating_grade reference DP395 so migrations can be grouped by the PD segment and grade that drive the quantitative test.
- Origination date, product and facility attributes were left out; DP595 owns them and is joined on contract_id.

Open questions for the data owner:

- Is the 30-DPD backstop applied per contract or propagated to all contracts of a retail obligor, as the EBA definition of default does at 90 DPD?
- Are POCI contracts carried here with stage_code POCI for their whole life, or held only in DP398?

### DP560 Non-Performing Exposure Status and Vintage

[Contract](silver/dp560_non_performing_exposure_status_and_vintage.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain fixed at exposure and reference date; DP449 is the FINREP F 18/F 19 template this product feeds, so it is a consumer and is not listed as upstream despite the taxonomy lineage.
- NPE status and its criterion use the FINREP Annex V Part 2 para 213 and 215 categories (over 90 days past due, unlikely to pay, defaulted under CRR Art 178, impaired); no other codes were invented.
- Forbearance status follows the F 19.00 categories including performing forborne under probation, so the probation period after leaving non-performing can be monitored.
- Entry date, vintage years and backstop_in_scope_flag were added because Art 47c factors depend on years since classification and Art 469a limits scope to exposures originated from 26 April 2019.
- The Art 47c minimum coverage requirement and the Art 36(1)(m) deduction are stored per exposure so the prudential backstop can be attributed and reconciled to COREP.
- Gross carrying amount and accumulated impairment were added so NPE ratio and coverage ratio are computable; collateral values and the secured/unsecured split stay in DP594.

Open questions for the data owner:

- Is the materiality threshold of Delegated Regulation (EU) 2018/171 (EUR 100 retail, EUR 500 non-retail, 1%) applied at obligor level before flagging NPE?
- Is the origination date behind backstop_in_scope_flag reset when a pre-April-2019 exposure is modified so as to increase exposure (CRR Art 469a)?

### DP561 Exposure-Level Regulatory Capital Ledger

[Contract](silver/dp561_exposure_level_regulatory_capital_ledger.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain fixed at exposure, approach, legal entity and as-of date; approach_code is a key because an IRB exposure also carries a parallel SA row for the CRR3 Art 92(3) output floor.
- binding_approach_flag was added so consumers can exclude parallel floor rows; without it RWA sums double count every IRB exposure.
- approach_code values are limited to SA, F_IRB, A_IRB and SLOTTING as used in CRR Art 143 and 153(5) and the Pillar 3 CR6 breakdown; exposure class is a described code, not an invented enum.
- Original exposure, applied CRM, exposure value, risk weight, RWA and IRB expected loss are stored per row so CR4, CR6 and CR8 attribution can be computed; PD and LGD stay in DP395 and DP396.
- gl_account_code references DP470 so the ledger reconciles to accounting balances as BCBS 239 principle 3 requires.
- DP391 is the entity x asset-class aggregate this ledger reconciles to and DP509 is gold, so neither is listed as upstream; DP397, DP396, DP437 and DP594 are.
- Amounts are held in the entity reporting currency; the original exposure currency needed for FX attribution remains in DP437.

Open questions for the data owner:

- Which exposure class code list is loaded (CRR3 Art 112 SA and Art 147 IRB) and how does it map to the asset_class dimension of DP391?
- Are parallel SA rows for IRB exposures produced every month or only at quarter-end COREP dates?

### DP562 Output Floor Calculation

[Contract](gold/dp562_output_floor_calculation.fluid.yaml) - gold - 0 columns before review, 16 after.

- Kept the binding pk but added a TOTAL member to risk_category_code because CRR3 Art 92(3) applies the floor to total TREA, not to each category.
- Risk categories follow the CRR Art 92(4) TREA components, with securitisation split out because S-TREA recalculates it under SEC-SA or SEC-ERBA.
- Stored U-TREA, S-TREA, the floor factor and the floored value separately so the floor test and the Art 465(2) 25 percent cap on the TREA increase are auditable.
- Added exposure_value_amount so RWA density under modelled and standardised approaches can be compared per category.
- Left exposure-level SA and IRB figures to DP561 and the capital ratios to DP390 and DP451; this product holds only the aggregated floor determination.
- Set retention to P10Y (capital records) and limited regs to CRR3, Basel III and COREP.

Open questions for the data owner:

- Entities reporting on both individual and consolidated bases cannot be keyed on legal_entity_id alone: are consolidated rows keyed to the parent entity only?
- Confirm the allocation key for spreading the entity-level floor add-on to risk categories; pro rata to the S-TREA share is assumed.

### DP563 Daily Desk P&L and P&L Attribution

[Contract](silver/dp563_daily_desk_p_l_and_p_l_attribution.fluid.yaml) - silver - 0 columns before review, 15 after.

- Coded pnl_measure_code with the three CRR3 measures APL, HPL and RTPL instead of a free-text P&L type, because those are the series the backtesting and PLA tests consume.
- Added attribution components (new deals, time effect, valuation adjustments) and the excluded fees and commissions so each measure reconciles to the finance desk P&L.
- Added legal_entity_id and model_id as foreign keys so desk results roll up to the entity-level backtest and each measure is traceable to its valuation or risk model.
- Left desk-level VaR out: it stays in DP361 and the backtest comparison in DP381, so this product holds only P&L.
- Defined the PLA inputs as metrics: actual, hypothetical, risk-theoretical and unexplained P&L (HPL minus RTPL).
- Set retention to P10Y because the 250-day PLA and backtesting windows and their audit trail are capital records.

Open questions for the data owner:

- DP381 is upstream per the taxonomy, yet exceptions are derived from this series and VaR: should DP381 become a consumer of DP563 instead?
- Should flash and signed-off P&L be kept as separate versions, or does the final row overwrite the flash as assumed here?

### DP564 FRTB Risk Factor Eligibility and NMRF Register

[Contract](silver/dp564_frtb_risk_factor_eligibility_and_nmrf_register.fluid.yaml) - silver - 0 columns before review, 16 after.

- Kept the fixed pk (risk factor and quarterly reference date) and made each row the bucket-inherited RFET outcome, with bucket_label and bucketing_approach_code from the RFET RTS.
- Stored both CRR3 Art 325be(1) criteria as measures (12-month count and the minimum 90-day count) so the modellability outcome can be re-performed, not just read.
- Risk classes use the CRR Art 325bd Table 2 broad categories and liquidity horizons (10 to 120 days) rather than the standardised approach risk classes.
- Added the Art 325bk stress scenario risk measure per NMRF with its currency and an idiosyncratic flag, because SES aggregation depends on it.
- Linked risk factors to the Pricing Curve, Volatility Surface and FIRD masters by foreign key instead of repeating their attributes.
- Left out per-observation evidence (each verifiable price) and vendor details; they belong in an observation log the data owner must confirm.

Open questions for the data owner:

- Should the individual verifiable price observations (date, source, price) be kept in a separate bronze log so the counts here can be re-performed by audit?
- For factors assessed through a bucket, confirm whether bucket_label references the RTS regulatory bucket table or the institution's own bucket catalogue.

### DP565 Independent Price Verification and Prudent Valuation

[Contract](gold/dp565_independent_price_verification_and_prudent_valuation.fluid.yaml) - gold - 0 columns before review, 16 after.

- Grain kept at valuation unit, date and AVA category; the nine core-approach categories of CDR (EU) 2016/101 Art 9-17 form the enum because COREP C 32 reports AVAs by category.
- Split the adjustment into gross_ava_amount, fair_value_adjustment_offset_amount and net ava_amount so the Art 8 offset of accounting fair value adjustments is auditable.
- fair_value_amount, ipv_variance_amount, ipv_tested_flag and independent_price_source are unit-level and repeated per category; the mandatory MPU row anchors unit-level totals.
- Referenced DP567 for desk_id and DP579 for model_id instead of free-text desk and model names; position_id is optional because a valuation unit may aggregate several positions.
- Left out the simplified approach (0.1% of absolute fair value) because it has no category grain; IFRS 13 levels come from DP474 rather than being re-derived here.
- Front-office and independent prices are not stored: they live in DP250 and the IPV price feeds; only the variance in the row currency is kept.

Open questions for the data owner:

- Are non-trading book fair-valued positions (FVOCI bonds) in scope with desk_id null, or does Finance run a separate prudent valuation feed for them?
- Which Annex aggregation method (Method 1 or 2) is applied for MPU, close-out and model risk AVAs, and should it be stored per row?

### DP566 SA-CCR Netting Set Exposure

[Contract](silver/dp566_sa_ccr_netting_set_exposure.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain kept at netting set, CRR Art 277(1) risk category and as-of date; the six categories form the enum plus a NETTING_SET roll-up row because RC, multiplier, PFE and EAD exist only per netting set.
- Asset-class rows carry only addon_amount and the NETTING_SET row carries V, C, RC, PFE, EAD and leverage exposure, so a plain sum of any measure is correct with no double counting.
- Added leverage_exposure_amount separately because CRR Art 429c restricts collateral recognition, so the leverage figure differs from the RWA EAD.
- Stored pfe_multiplier (floored at 0.05) and margin_period_of_risk_days rather than the maturity factor so PFE can be explained from its inputs.
- Referenced DP042 for csa_id and DP007 for counterparty_id; simplified SA-CCR, OEM and IMM netting sets are out of scope, so there is no method column.
- Alpha is not stored because CRR Art 274(2) fixes it at 1.4; the accuracy rule checks ead_amount against 1.4 x (RC + PFE).

Open questions for the data owner:

- Are IMM-permitted netting sets excluded entirely, or included with an IMM exposure value so that large exposures has a single feed?
- Who attests that a CSA meets the CRR Art 429c cash variation margin conditions that let leverage_exposure_amount recognise it?

### DP567 Trading Desk Register and Book Boundary

[Contract](bronze/dp567_trading_desk_register_and_book_boundary.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain is one SCD2 row per desk and effective_from_date with effective_to_date, so capital, PLA and permission history attach to the desk structure in force on any business date.
- desk_type_code separates Art 104b(1) trading desks from Art 104b(4) notional desks for non-trading book FX and commodity positions; that is the book boundary at desk level.
- IMA permission is a granted flag, date and decision reference rather than an invented status enum; market_risk_approach_code (ASA, AIMA, SSA per Art 325(1)) stays separate.
- A desk in the PLA red zone is capitalised under ASA while its permission stands, which is why approach and permission are distinct columns.
- Desk limits and the head trader are left out: limits belong to the limit framework, and a head trader is a person that would force the register to pii and ai-restricted.
- book_ids carries the front-office books mapped to the desk because every trading book position must sit in exactly one desk; org_unit_id is a plain attribute since DP026 is silver.
- Upstream is empty because a bronze register cannot depend on the silver DP026 and DP253 named in the taxonomy row.

Open questions for the data owner:

- DP026 (org units) is silver, so org_unit_id is a plain attribute; should DP567 move to silver or DP026 to bronze so the link becomes a resolvable fk?
- Where is the dealer-to-desk assignment required by CRR Art 104b(2) held: DP581 entitlements or a new mapping product?

### DP568 XVA Component Ledger (FVA, MVA, KVA)

[Contract](silver/dp568_xva_component_ledger_fva_mva_kva.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain fixed at netting set x XVA component x valuation date; CVA and DVA rows are carried at netting-set level from DP364/DP365 so total XVA reconciles, trade-level CVA stays in DP364.
- xva_component_code uses the established XVA taxonomy CVA, DVA, FVA, FCA, FBA, MVA, KVA, COLVA; there is no ISO code list, so the enum is limited to these industry-standard names.
- Amounts are cash values in currency_code, positive = cost to the bank; xva_amount, expected_exposure_amount and spread_sensitivity_amount are snapshots, non-additive across dates.
- pnl_change_amount added as the day-on-day flow so the ledger reconciles to DP563 desk P&L; desk_id, model_id and csa_id are foreign keys to DP567, DP579 and DP042, not free text.
- input_spread_bps kept as an attribute because spreads never sum; ifrs13_recognised_flag added so Finance can split IFRS 13 fair-value components from pricing-only reserves such as KVA.
- Regulatory CVA capital (SA-CVA/BA-CVA) is left to DP469 and exposure profiles to DP363 and DP566; this product carries only the resulting adjustments and their drivers.

Open questions for the data owner:

- Is KVA booked as an IFRS 13 fair-value adjustment or held as a pricing reserve only? This decides ifrs13_recognised_flag on KVA rows.
- Which components does the XVA desk hedge, so pnl_change_amount can be paired with hedge P&L in DP563 for a clean-P&L reconciliation?

### DP569 AI System Register

[Contract](bronze/dp569_ai_system_register.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain is one row per AI system and version; effective_from_date is the time column and the version's validity start, so the register keeps the history of re-classifications and status changes.
- operator_role_code takes the five operator roles of AI Act Art. 3 (provider, deployer, importer, distributor, authorised representative); an in-house system is recorded once as PROVIDER.
- risk_class_code follows the Act's risk tiers (Art. 5 prohibited, Art. 6 high-risk, Art. 50 transparency-only, minimal); annex_iii_point_code is a regex over Annex III points 1-8 plus sub-point.
- Added art6_3_exemption_flag, art50_obligations, fria_completed_date, eu_database_registration_id and obligations_applicable_date to evidence Art. 6(3), 27, 49 and 50 duties and the 2027 deferral.
- DP507 is named upstream but is silver, so this bronze register does not consume it; model_id links to the Model Inventory (DP579) and legal_entity_id to DP001, both bronze.
- Conformity assessment evidence, post-market monitoring and serious-incident reporting (Art. 43, 72, 73) are left to the model governance and incident products rather than repeated here.

Open questions for the data owner:

- DP507 is silver and cannot feed this bronze register; should DP507 consume DP569 instead so its policy map keys on ai_system_id?
- Who signs off risk_class_code and the Art. 6(3) exemption - Legal, the AI governance office or model risk - and where is that sign-off evidenced?

### DP570 Business Impact Analysis and Recovery Objective

[Contract](silver/dp570_business_impact_analysis_and_recovery_objective.fluid.yaml) - silver - 0 columns before review, 16 after.

- assessment_date joined the key so every BIA is retained and the RTO, RPO and tolerance in force at any past date can be shown to a supervisor; the grain is otherwise the review's.
- scenario_code is a described code from the bank's approved severe-but-plausible scenario library because neither DORA nor SS1/21 publishes a scenario code list; no enum was invented.
- RTO, RPO and impact tolerance are minutes-based measures aggregated by min, estimated recovery time and impacts by max, and none is ever summed; all are non-additive over assessment_date.
- tolerance_breach_indicator (0/1) was added so breaches count by plain sum, and third_party_dependency_flag so breaches on ICT-third-party-dependent functions are separable.
- minimum_service_level_pct carries the ISO 22301 minimum business continuity objective, so recovered means restored to that level, not merely switched back on.
- Supporting ICT assets, providers and incidents are deliberately not repeated here: DP574 maps dependencies, DP575 holds the Register of Information and DP576 the incidents.
- critical_function_id stays as the reviewed key name although the register key is function_id; legal_entity_id is carried as an fk so the DP571 entry can be found.

Open questions for the data owner:

- Is critical_function_id the same identifier as DP571.function_id so the two products join directly, or does the BIA keep its own register key?
- Are impact tolerances set only as time (minutes), or also as volume or value metrics that need their own columns under SS1/21?

### DP571 Critical or Important Function Register

[Contract](silver/dp571_critical_or_important_function_register.fluid.yaml) - silver - 0 columns before review, 15 after.

- Grain set to one row per function, legal entity and assessment date so each yearly DORA Art. 8(1) review adds a row and the register of information can be cut at any date.
- Columns follow RoI template B_06.01 of Implementing Regulation (EU) 2024/2956: licensed activity, criticality verdict and reasons, RTO, RPO and impact of discontinuation.
- Criticality verdict and discontinuation impact use the B_06.01 closed lists; licensed activity stays a described STRING because the RoI list depends on entity type.
- RTO and RPO are hour-valued measures with min aggregation so the tightest recovery target per entity is computable; never summed, never aggregated across assessment dates.
- Owner and domain are fks to the Organization Direction Master (org_unit_id) and BIAN Service Domain Directory (service_domain_id) instead of free text.
- Impact tolerances, scenario BIAs and ICT dependencies left out: DP570 owns the scenario BIA, DP574 the supporting ICT assets and DP575 the third-party arrangements.
- LEI is not repeated; the B_06.01.0040 LEI resolves from the legal entity master by legal_entity_id.

Open questions for the data owner:

- Does the RoI generator reuse function_id as the B_06.01 function identifier, or assign F-numbers per legal entity at submission time?
- For UK entities, is the important business service designation mastered here or on DP580, where impact tolerances are set per business service?

### DP572 Data Quality Measurement Result

[Contract](silver/dp572_data_quality_measurement_result.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain fixed at rule, measured object and run so reruns on the same business date never overwrite evidence; run_ts is the time column and counts are non-additive across runs.
- Results carry records_checked and records_failed as sum measures with a failure_rate ratio metric instead of a stored pass-rate percentage.
- The six DQ dimensions named by the taxonomy form the dq_dimension_code list; measured_object_type stays a described STRING because no named standard codes object types.
- Rule severity, threshold unit, owner and breach procedure are not repeated: DP573 owns them by rule_id and rule_version, which is the fk here.
- Every result links to the CDE (DP360), the data product descriptor (DP374) and the DQI alert raised (DP356), so BCBS 239 coverage and escalation are traceable.
- threshold_value is snapshotted per run because thresholds change between rule versions and historical breaches must stay reproducible.

Open questions for the data owner:

- Which engine assigns run_id when several DQ tools execute rules, and is a run one schedule execution or one data product load?
- Are historical DP357 and DP358 results back-loaded into this product, and on which date are those two products decommissioned?

### DP573 Data Quality Rule Catalogue

[Contract](bronze/dp573_data_quality_rule_catalogue.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain is one row per rule and version, keyed by rule_id and rule_version, so every DP572 result can cite the exact expression and threshold that produced it.
- Rules bind to the CDE Inventory (cde_id) and to the data product descriptor (product_id); cde_id is optional because dataset-level rules such as row counts have no CDE.
- Threshold is stored as a value plus a described unit (percent, count, hours) rather than an invented unit code list; the comparison logic lives in rule_expression.
- Severity uses the FLUID data-contract quality severity list (info, warn, error, critical) so catalogue severities match the contract quality rules generated from it.
- Breach procedure, accountable data-owner role and execution frequency were added because the ECB Guide on RDARR expects DQ indicators with thresholds, ownership and escalation.
- The system of record for each CDE is not repeated; DP069 resolves it by cde_id, and bronze products carry no upstream edges, so lineage flows through refs.
- No measures: rule counts by dimension or product are derived by counting rows; the measurement results and KPIs belong to DP572.

Open questions for the data owner:

- Is the rule catalogue mastered in one DQ tool or federated across engines, and who arbitrates duplicate rule_ids across data domains?
- Should threshold_unit become a governed code list once the DQ tooling standardises indicator units across dimensions?

### DP574 ICT Asset and Dependency Register

[Contract](bronze/dp574_ict_asset_and_dependency_register.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain fixed at one row per ICT asset per register version, with effective_from_date as the time column, so every change to an asset record is auditable as DORA Art. 8(6) periodic updates require.
- Columns follow the ICT asset record content of the RTS on ICT risk management framework (Del. Reg. (EU) 2024/1774): owner, location, supported service, RTO/RPO, exposure, dependencies, support end.
- asset_type_code enumerates the four asset types of the binding grain plus the network resources and hardware equipment named in DORA Art. 8(4); no standard code list for ICT asset types exists.
- Dependencies are held as an array of ict_asset_id values because the grain is per asset, not per dependency edge; a separate edge product was deliberately not created.
- Business functions are linked through the BIAN service_domain_id (DP063, bronze); the critical or important function mapping is owned by DP571 (silver), which references this register.
- DP069 (System of Record Directory), named as upstream, is really a consumer: it maps CDEs to the assets holding them and should carry ict_asset_id, so no cde_id column was added.
- RTO and RPO are max-aggregated snapshot measures declared non-additive over effective_from_date: a chain's recovery objective is its worst component, never a sum or an average.
- The asset owner is stored as a role or team identifier rather than a workforce identity, keeping the register free of personal data and usable by controlled AI agents.

Open questions for the data owner:

- DP386 (asset_id) and DP407 (system_id) predate this register: should both be re-keyed to ict_asset_id so scans and cloud concentration join one asset identity?
- Is an asset-to-contractual-arrangement link needed at asset grain for Art. 8(5), or is the function-level mapping in DP575 sufficient?

### DP575 ICT Third-Party Register of Information

[Contract](silver/dp575_ict_third_party_register_of_information.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain kept at one row per arrangement, provider, financial entity and reference date; subcontractors are further rows for the same arrangement with supply_chain_rank above 1, as in B_05.02.
- Field set taken from the RoI templates of Impl. Reg. (EU) 2024/2956 (B_02.01/02, B_05.01/02, B_06.01, B_07.01), with its closed lists for arrangement type, sensitiveness and substitutability.
- ict_service_type_code is a regex over the ITS closed list S01-S19 rather than a 19-value enum; S17-S19 identify cloud IaaS, PaaS and SaaS for concentration analysis.
- provider_id is the B_05.01 identification code (the LEI where the provider has one), so no separate lei column was added; provider name and headquarters resolve through the LEI directory (DP002).
- The supported function is an fk to the Critical or Important Function Register (DP571) rather than repeating its name, licence and criticality reasons; only the criticality flag is kept for filtering.
- annual_expense_amount is a per-reference-date figure in currency_code, declared non-additive over time and null on subcontractor rows, with direct-provider and critical-function spend metrics.
- The vendor risk score (DP388) is an upstream input to the B_07.01 assessment fields, not a column here: the register is the filing, the score is an assessment.
- Notice periods, governing law and data locations were left out of the 16 columns; they stay in the contract system and can be added if the NCA data request needs them at row level.

Open questions for the data owner:

- Arrangements delivering several ICT service types: split rows per service type as in B_05.02, or keep one row with the predominant type as the grain implies?
- On intra-group rows, is legal_entity_id the entity using the service (B_04.01) or the entity signing the arrangement (B_03.01)?

### DP576 ICT and Cyber Incident Record

[Contract](bronze/dp576_ict_and_cyber_incident_record.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain fixed at one row per incident per lifecycle state change, with state_change_ts as time column, so detection-to-closure timelines and DORA notification deadlines are measurable from the record.
- Lifecycle states follow the NIST SP 800-61 incident handling phases (detected, triaged, contained, eradicated, recovered, closed) because DORA Art. 17 names no state list.
- Root cause uses the five high-level categories of the DORA major incident reporting ITS (Impl. Reg. (EU) 2025/302); the free-text root cause narrative stays in the final report (DP480).
- Impact facts needed by the classification RTS (Del. Reg. (EU) 2024/1772) - downtime, clients and transactions affected, data loss - are recorded here; major-incident classification belongs to DP577.
- Economic impact was left out: direct and indirect losses are owned by the operational loss event data (DP389, ORX) and joined by incident, avoiding a second loss figure.
- The affected asset is an fk to the ICT asset register (DP574, bronze); the affected function cannot be referenced from bronze (DP571 is silver), so service_domain_id (DP063) bridges to it.
- Downtime and affected counts are cumulative snapshots per state, declared non-additive over state_change_ts; metrics take the CLOSED row so intermediate states are not double counted.
- No reporter or incident-manager identity is stored, keeping the record free of personal data; the record is confidential because it describes exploited weaknesses.

Open questions for the data owner:

- Do DP408 (privacy incident log) and DP480 (DORA report) share the incident_id namespace, so a personal-data breach joins 1:1 to its ICT incident record?
- Where do multiple affected assets belong: an array on the incident record, or an impact set derived from the DP574 dependency graph starting at ict_asset_id?

### DP577 Major Incident Classification Assessment

[Contract](silver/dp577_major_incident_classification_assessment.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain fixed at one row per incident and classification run so re-assessments as facts mature are kept; the latest classification_ts per incident_id is the incident's current classification.
- The seven RTS (EU) 2024/1772 criteria (Art. 1-7, thresholds Art. 9(1)-(6)) are one boolean each, plus is_major_incident and recurring_incident_flag (Art. 8(2)); no outcome code list was invented.
- DP480 is gold and reports what this product decides, so it is treated as a consumer; incident facts come from DP576 (bronze) and the critical-function register DP571.
- Only the two assessment-time quantities with an absolute threshold are measures (CIF service downtime, gross economic impact in currency_code); client counts and duration stay on DP576.
- initial_notification_due_ts starts the 4-hour clock capped at 24 hours from awareness; the 72-hour intermediate and one-month final deadlines chain from actual submissions held by DP480.
- legal_entity_id and awareness_ts are not repeated: both are carried by the incident record DP576 through incident_id.

Open questions for the data owner:

- Taxonomy shows DP480 -> DP577, but DP480 (gold) reports what this product decides; confirm DP480 consumes DP577 and holds the 72-hour and one-month deadlines.
- Which timestamp is the golden source of 'became aware' for the 24-hour cap: SOC detection time or ITSM ticket creation in DP576?

### DP578 Manual Adjustment and Override Register

[Contract](silver/dp578_manual_adjustment_and_override_register.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain kept at one row per adjustment, reporting object and run so re-runs and reversals are separate evidenced events; run_id is the same run key as DP572.
- Adjustment type, rationale and value are described STRING columns because neither BCBS 239 nor the ECB RDARR Guide defines code lists for them; no enum was invented.
- Maker and checker are pseudonymous person identifiers (pii), which sets ai to restricted; approval_ts null marks a pending four-eyes approval instead of an invented status code.
- adjusted_value is kept as text so numeric, code and date objects share one register; adjustment_amount (signed, in currency_code) is the only measure and applies to monetary objects only.
- DP359 (gold) cannot feed a silver product, so lineage linkage is left to DP359 as a consumer; the upstreams are the DQ results DP572 and the CDE inventory DP360.
- recurring_flag added because standing workarounds are the BCBS 239 finding this register exists to expose; materiality assessment is left to the attestation ledger DP585.

Open questions for the data owner:

- Taxonomy names DP359 (gold lineage map) as upstream; silver cannot consume gold - confirm DP359 consumes this register to flag manually adjusted nodes.
- Do adjustments to internal risk reports use the same reporting_object_id scheme as regulatory template cells, or a separate object registry?

### DP579 Model Inventory

[Contract](bronze/dp579_model_inventory.fluid.yaml) - bronze - 0 columns before review, 16 after.

- Grain fixed at one current-state row per model version (model_id, model_version) so DP380 and DP507 resolve model_id; the taxonomy lineage is reversed, they consume this key rather than feed it.
- Tier is an integer 1-4 (1 = highest materiality) following the SS1/23 Principle 1.2 tiering requirement; the number of tiers is the firm's own, so no external code list is claimed.
- Lifecycle and validation states are internal controlled vocabularies, not standard code lists; per-regulation usage is left to DP507 and validation history to DP380.
- The accountable owner is held as a role, not a person, to keep the inventory free of pii; ai_system_id links machine-learning models to the AI System Register DP569.
- Third-party flag, use restrictions and upstream model interdependencies added because SR 11-7 and SS1/23 both require vendor models, limitations and dependencies to be inventoried.
- open_findings_count is the single measure, a per-version snapshot declared non-additive across versions of the same model; upstream is empty because this is a bronze source register.

Open questions for the data owner:

- Should the accountable named owner be stored as workforce_identity_id (DP581) instead of the owner role, accepting that the inventory then carries pii?
- Do model interdependencies need their own many-to-many product instead of the upstream_model_ids array?

### DP580 Operational Resilience Posture

[Contract](gold/dp580_operational_resilience_posture.fluid.yaml) - gold - 0 columns before review, 16 after.

- Grain fixed at one row per important business service and reporting date as the review requires; business_service_id is owned here because no service master exists among the 608 products.
- Impact tolerance is carried in hours with the firm's within-tolerance assertion and the scenario-test evidence as booleans, because neither SYSC 15A nor DORA defines a code list for test outcomes.
- Dependency, finding and KRI figures are stocks at the reporting date and declared non-additive across dates; major incidents and tolerance breaches are period flows that sum.
- Linked to the DORA critical or important function register (DP571) through function_id instead of repeating function attributes; RTO and RPO stay in DP570 and are not duplicated.
- Owner and approver identities are deliberately left out so the board pack holds no personal data; accountable executives resolve through DP571 and DP581.
- Mapping completeness was dropped to stay within 16 columns; it is evidenced by dependency_count against the ICT asset and dependency register (DP574).

Open questions for the data owner:

- Is reporting_date monthly or quarterly, and do the period counts run from the previous reporting_date?
- Should a separate important business service master own business_service_id and the service name, or does DP580 remain the owner?

### DP581 Workforce Identity and Entitlement Register

[Contract](bronze/dp581_workforce_identity_and_entitlement_register.fluid.yaml) - bronze - 0 columns before review, 15 after.

- Grain set to one assignment period per workforce identity and entitlement, closed by effective_to_date, so approver, steward and officer keys across the mesh resolve to a dated row.
- Identity type and access class are booleans (non_human_identity, privileged_access, sod_conflict_flag) because neither DORA nor BCBS 239 names a code list for them.
- Human identities link to the BIAN Person Helper (DP029) and the employing entity (DP001); the entitlement links to the ICT asset it grants access to (DP574), all bronze.
- org_unit_id is a plain attribute rather than a foreign key because the Organization Direction Master (DP026) sits in silver, above this bronze register.
- Approver and access-request evidence are left to the Access Request Audit Trail (DP378), which references this register; no measures are held, so no metrics are defined.
- last_used_ts and last_certification_date are carried so dormant and uncertified access can be found in user access reviews.

Open questions for the data owner:

- org_unit_id is owned by DP026 (silver): keep it as a plain attribute here, or re-tier the organisation master to bronze so it can be a foreign key?
- Who is the accountable owner of a non-human identity: recorded as person_id on this row, or in a separate service-account owner register?

## 7. Regulatory Reporting and Financial Control

### DP431 BIRD Input Layer - Loan

[Contract](bronze/dp431_bird_input_layer_loan.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the invented loan_type_code enum with instrument_type_code carrying the AnaCredit/BIRD type-of-instrument codes 20, 51, 52, 71, 80, 100, 110, 120 and 1000.
- Renamed columns to the BIRD/AnaCredit elements: inception_date, legal_final_maturity_date, commitment_amount_at_inception and outstanding_nominal_amount.
- interest_rate_pct was measure:avg; a plain average of loan rates is meaningless, so it is now annualised_agreed_rate, an attribute to be balance-weighted on use.
- Dropped collateral_value: protection is a separate BIRD entity (DP435) linked many-to-many to instruments, so a value on the loan row double counts.
- Replaced arrears_flag with arrears_amount and date_of_past_due and added performing_status_code so the NPL ratio and past-due buckets are derivable.
- Added legal_entity_id (BIRD observed agent), off_balance_sheet_amount and accrued_interest, which the AnaCredit financial-data mapping requires.
- Declared every balance measure non-additive across as_of_date because rows are daily snapshots, and added anacredit to regs.

Open questions for the data owner:

- Is loan_id unique group-wide or only within legal_entity_id? If only within, legal_entity_id must join the primary key.
- Which product carries the instrument-to-protection link so DP435 collateral values can be allocated to loans without double counting?

### DP432 BIRD Input Layer - Bond

[Contract](bronze/dp432_bird_input_layer_bond.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Dropped coupon_rate_pct (measure:avg): the coupon is an attribute of the instrument held in DP010 and averaging it across holdings is meaningless.
- Dropped credit_rating: an agency-less rating grade is not a BIRD holding element and belongs to the issuer and instrument masters.
- Renamed holding_quantity to nominal_amount, the face value in currency_code, which is the SHS/BIRD quantity concept for debt securities.
- Added carrying_amount, accumulated_impairment, accounting_classification_code and impairment_stage_code so FINREP portfolios and coverage are derivable.
- Added legal_entity_id (BIRD observed agent) and encumbrance_source_code so holdings map to observed agents and to asset-encumbrance reporting.
- portfolio_id was an fk that no product in the index owns; it is now a plain grouping dimension.
- Removed csdr from regs because a holdings snapshot is not settlement-discipline data; added shs and finrep, which this layer feeds.
- Declared all position measures non-additive across as_of_date because rows are daily snapshots, and split clean market value from accrued interest.

Open questions for the data owner:

- Are holdings kept per tax lot or aggregated per instrument, portfolio and entity? This decides whether holding_id is stable across as_of_dates.
- Is market_value sourced from the CSDB price or the internal valuation, and which one is authoritative for SHS?

### DP433 BIRD Input Layer - Derivative

[Contract](bronze/dp433_bird_input_layer_derivative.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Dropped delta_amount, gamma and vega_amount (measure:avg): Greeks are not BIRD input-layer elements and averaging them is meaningless; they live in DP247.
- Replaced the invented contract_type_code enum with the EMIR contract-type codes (CFDS, FRAS, FUTR, FORW, OPTN, SPDB, SWAP, SWPT, OTHR) and added the EMIR asset_class_code.
- Replaced settlement_method (CLEARING is not a settlement method) with delivery_type_code using the EMIR values CASH, PHYS and OPTL, plus a separate cleared_flag.
- Renamed market_value to signed fair_value (positive asset, negative liability) so FINREP gross positive and gross negative fair values are derivable.
- Added legal_entity_id (BIRD observed agent), uti, venue_mic, hedge_accounting_flag and maturity_date, which the FINREP and EMIR mapping and tenor bucketing need.
- Changed latency from intraday to daily: the BIRD input layer is a reference-date snapshot, not an intraday risk feed.
- Raised retention from P7Y to P10Y in line with the other BIRD input layers and regulatory record keeping; added finrep to regs.
- Declared notional_amount and fair_value non-additive across as_of_date because rows are daily snapshots.

Open questions for the data owner:

- Are ETD positions held per trade or netted per contract series? If netted, trade_id must be a position identifier and the grain restated.
- Is fair_value the clean valuation before CVA/DVA and collateral, or the accounting carrying amount after adjustments?

### DP434 BIRD Input Layer - Counterparty

[Contract](bronze/dp434_bird_input_layer_counterparty.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Replaced the ad-hoc counterparty_type enum and the vague regulatory_sector_code with institutional_sector holding the ESA 2010 sector code that BIRD and AnaCredit actually use.
- Dropped external_credit_rating: agency ratings are not BIRD counterparty reference attributes and the enum mixed rating scales; AnaCredit carries PD and default status in separate datasets.
- Dropped large_exposure_flag, systemically_important_flag and country_of_risk: they are derived reporting outcomes that depend on the reporting entity, not source counterparty attributes.
- Added the AnaCredit counterparty reference attributes: national_identifier, economic_activity_code (NACE), legal_form, enterprise_size, turnover, balance sheet total, legal proceedings, parent IDs.
- Renamed jurisdiction_code to the canonical country_code and made it and lei foreign keys to the ISO 3166 and LEI masters; lei is now optional because not every counterparty holds one.
- Reclassified lei, legal_name and national_identifier from confidential to none (public GLEIF and register data); moved fibo from regs to standards and added anacredit as the applicable regulation.

Open questions for the data owner:

- Which counterparty roles are in scope (debtors only, or also protection providers, servicers, creditors) and does the MDM supply parent undertaking IDs?
- Are natural persons (IReF household loans) excluded here, or does a separate person-party product exist for them?

### DP435 BIRD Input Layer - Collateral

[Contract](bronze/dp435_bird_input_layer_collateral.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced the ad-hoc collateral_type_code values with the fourteen AnaCredit type-of-protection categories so BIRD protection received derives without remapping.
- Renamed pledged_quantity, pledged_value and adjusted_value to collateral_quantity, collateral_value and haircut_adjusted_value because rows cover received as well as pledged collateral.
- haircut_pct changed from measure:avg to an attribute: averaging haircuts is meaningless, so a value-weighted haircut is now derived from collateral_value and haircut_adjusted_value.
- Added AnaCredit protection attributes value_type_code, valuation_date and maturity_date; valuation_method_code became valuation_approach_code with the four AnaCredit approach values.
- Added legal_entity_id so collateral is attributable to the reporting entity, and made counterparty_id, instrument_id and currency_code foreign keys to their masters.
- instrument_id is now optional (real estate, guarantees and cash have none); removed emir and sftr from regs as trade-reporting regimes outside BIRD and added anacredit and crr.
- Declared value and quantity measures non-additive across as_of_date and added KPI metrics for total and received value, haircut-adjusted ratio and weighted haircut.

Open questions for the data owner:

- Is the allocation of protection to instruments (AnaCredit protection allocated value) held here or in a separate instrument-protection product?
- For real estate collateral, where is the property location (country, NUTS3 region, postcode) sourced for AnaCredit?

### DP436 BIRD Transformation Rule Log

[Contract](bronze/dp436_bird_transformation_rule_log.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Made source_product_id and target_product_id foreign keys to the Source-to-Target Lineage Map and added transformation_rule_id so each execution ties to a governed rule, not free text.
- Added reference_date, framework_code and legal_entity_id: without the reporting reference date, target framework and entity the counts cannot be reconciled to a submission.
- Added rule_checksum (hash of the executed rule definition) so the log is tamper-evident proof of which logic ran, as a BCBS 239 audit trail requires.
- Made error_record_count required (zero when clean) so the error rate is computable, and added metrics for error rate, derivation yield, records in failed runs and mean run time.
- Added an AI instruction to keep only the latest successful execution per rule, reference date and entity when reconciling so re-runs are not double counted.

Open questions for the data owner:

- Where are row-level error details for PARTIAL and FAILURE executions kept, and is the DQI Alert product (DP356) raised from this log?
- Is P10Y retention on a near-real-time stream backed by an archive, or should the stream keep P13M with the archive holding the remainder?

### DP437 BIRD Enriched Model - Credit Risk

[Contract](silver/dp437_bird_enriched_model_credit_risk.fluid.yaml) - silver - 12 columns before review, 16 after.

- Fixed exposure_class_code enum to the real CRR Article 112 classes; COMMODITY and HIGH_VOLATILITY are not CRR exposure classes.
- Added currency_code because every amount column lacked a currency and could not be safely aggregated or converted.
- Added approach_code and default_flag so SA and IRB rows and defaulted exposures can be separated; PD and LGD made optional because they are null under SA.
- PD, LGD and risk weight were measure:avg; averaging per-exposure parameters is meaningless, so PD and LGD became attributes and the risk weight is now the rwa_density ratio metric.
- Renamed pd_probability to pd_estimate and lgd_percentage to lgd_estimate (the value is a fraction, not a percent) with DECIMAL(12,8) and range 0..1.
- Added legal_entity_id (fk) for solo versus consolidated grouping, plus expected_loss_amount and credit_risk_adjustment_amount for EL shortfall and coverage analysis.
- Dropped optional instrument_id and the derivable risk_weight_pct to stay within 16 columns; renamed collateral_held to eligible_collateral_amount; rwa_amount made required.
- Replaced irb in regs with crr and corep; all stock measures declared non-additive across as_of_date and four KPI metrics added.

Open questions for the data owner:

- Does the exposure population include derivative CCR exposures (DP433) and debt securities (DP432), or only loans from DP431?
- Should exposures carry the source loan_id or instrument_id for trace-back to the BIRD input layer, or is DP436 rule lineage sufficient?

### DP438 BIRD Enriched Model - Market Risk

[Contract](silver/dp438_bird_enriched_model_market_risk.fluid.yaml) - silver - 13 columns before review, 16 after.

- Replaced asset_class_code (VOLATILITY is not an asset class) with risk_class_code holding the seven FRTB sensitivities-based-method risk classes.
- Greeks were per-unit DECIMAL(12,6) measure:avg; replaced with cash sensitivities in reporting currency (delta, vega, curvature up and down) as measure:sum, non-additive across dates.
- Dropped gamma, theta and rho: they are not FRTB SA inputs (curvature replaces gamma) and belong to the front-office Greeks product DP247.
- Dropped var_amount_99_10d: VaR is a portfolio measure that cannot be stored per position row, and FRTB uses expected shortfall; VaR is owned by DP361.
- Dropped counterparty_id (a counterparty credit risk attribute) and added issuer_id (fk) as the risk-factor owner for CSR and equity rows.
- Added legal_entity_id (fk), regulatory_book_code, trading_desk_code, risk_factor_code and currency_code so sensitivities can be netted, booked and explained.
- Latency changed from intraday to daily and retention from P7Y to P10Y: the model is an end-of-day regulatory capital input; crr added to regs.
- Purpose reworded to name FRTB SA sensitivities rather than Greeks; four net-sensitivity KPI metrics added.

Open questions for the data owner:

- Confirm sign and scaling: are delta and vega stored as P&L per standard shift (1 bp or 1 percent) and curvature as loss-positive CVR+ and CVR- per FRTB?
- Do banking-book FX and commodity positions, which attract market risk capital, appear here, or only trading-book positions?

### DP439 IReF MFI Balance Sheet

[Contract](gold/dp439_iref_mfi_balance_sheet.fluid.yaml) - gold - 11 columns before review, 16 after.

- Fixed balance_sheet_class enum to ASSETS|LIABILITIES: under the BSI Regulation capital and reserves are a liability item, there is no separate EQUITY class.
- Renamed carrying_amount to outstanding_amount: BSI stocks are nominal outstanding amounts gross of provisions, which differ from accounting carrying amounts.
- Added the BSI breakdown dimensions counterparty_sector_code (ESA 2010), counterparty_residency_code, original_maturity_bucket and denomination_currency_code that every IReF cell carries.
- Added revaluation_adjustment_amount and reclassification_adjustment_amount, the reported adjustments the ECB uses to derive transactions from stock changes.
- Dropped prior_period_amount (redundant with the time series and inconsistent after revisions) and consolidation_scope (IReF MFI reporting is on a solo host-country basis).
- source_gl_reference was an fk that no product owns; made it the plain attribute gl_extract_batch_id.
- Added revision_number and REJECTED to submission_status so resubmissions can be tracked; removed finrep from regs since the BSI return is statistical, not FINREP.
- Declared outstanding_amount non-additive across reference_date and added total assets, total liabilities, balance difference and revaluation KPI metrics.

Open questions for the data owner:

- Are loans reported at nominal outstanding gross of provisions (BSI default) or net as allowed by the NCB, and is the choice the same for every entity?
- Are quarterly-only breakdowns (for example by counterparty country) held as extra cells on quarter-end dates, or is the cell set fixed monthly?

### DP440 IReF Interest Rate Statistics

[Contract](gold/dp440_iref_interest_rate_statistics.fluid.yaml) - gold - 10 columns before review, 16 after.

- Replaced the invented rate_type list with the MIR rate concepts AAR, NDER and APRC, and moved the instrument breakdown into an instrument_category key using the real MIR instrument categories.
- Extended the primary key with business_coverage, instrument_category, counterparty_sector, maturity_code, loan_amount_category and collateral_coverage: the old key did not identify one MIR cell.
- Rates are volume-weighted in MIR, so effective_rate_pct became an attribute (negative values allowed) and interest-equivalent numerator columns plus ratio metrics give correct weighted averages.
- Split the weighting amount into new_business_volume (monthly flow) and outstanding_amount (end-month stock, non-additive over time) so stock and flow semantics are explicit.
- Dropped number_of_contracts: it is not a harmonised MIR data requirement and count_distinct was the wrong role for a stored count.
- Replaced the maturity buckets with the MIR original-maturity, notice-period and initial-rate-fixation buckets, and renamed the CORRECTED status to REVISED, the ECB revision term.
- Made currency_code a foreign key to the ISO 4217 master, rewrote purpose with one concrete permitted AI use, and moved ai from restricted to controlled as no personal data is held.

Open questions for the data owner:

- Will IReF collect MIR from contract-level data rather than aggregated cells, and if so should this product persist the contract-level input as well?
- Are outstanding-amount weights taken from the bank's own BSI figures or supplied by the NCB, and which rate concept (AAR or NDER) does the NCB require per cell?

### DP441 AnaCredit Instrument File

[Contract](gold/dp441_anacredit_instrument_file.fluid.yaml) - gold - 12 columns before review, 16 after.

- Moved dynamic financial data (outstanding principal, arrears days, status, collateral code) out of the instrument file: in AnaCredit they belong to the financial and protection datasets (DP443).
- Replaced credit_facility_type with instrument_type carrying the real AnaCredit types of instrument (overdraft, credit card debt, revolving credit, credit lines, reverse repos, leases, other loans).
- Added the AnaCredit contractual attributes a consumer needs: observed_agent_id, contract_id, interest rate type, reference rate, spread, reset frequency, amortisation type and purpose.
- Renamed original_amount, origination_date and maturity_date to the AnaCredit terms commitment_amount_at_inception, inception_date and legal_final_maturity_date.
- Fixed freshness from quarterly to monthly: AnaCredit instrument data are reported for every month-end reference date under Regulation (EU) 2016/867.
- Declared commitment_amount_at_inception non-additive across reference dates because it is re-reported every month, and added total and variable-rate share metrics.
- Kept anacreon_id for compatibility with DP443 and DP444 but redefined it as the AnaCredit contract plus instrument identifier pair, since Anacreon is not an AnaCredit term.
- Made currency_code a foreign key to the ISO 4217 master, moved ai to controlled (AnaCredit covers legal entities only, no personal data) and rewrote purpose with a bounded AI use.

Open questions for the data owner:

- anacreon_id is not an AnaCredit term: should DP441, DP443 and DP444 rename it to the contract plus instrument identifier pair used in the ECB templates?
- Which foreign branches report as observed agents, and are instruments below the EUR 25 000 threshold kept in the file or filtered before submission?

### DP442 AnaCredit Counterparty File

[Contract](gold/dp442_anacredit_counterparty_file.fluid.yaml) - gold - 10 columns before review, 16 after.

- Replaced counterparty_type, which mixed sector with size and listed natural persons that AnaCredit excludes, with institutional_sector (ESA 2010) and enterprise_size (Recommendation 2003/361/EC).
- Dropped total_facility_amount and credit_quality_step: exposures live in the AnaCredit financial data file (DP443) and CQS is not a counterparty reference attribute; the file now has no measures.
- Added the AnaCredit counterparty attributes national_identifier, legal_form, counterparty_roles, ultimate_parent_counterparty_id, number_of_employees, annual_turnover and legal_proceedings_status.
- Renamed sector_code to nace_code with a NACE Rev. 2 pattern, and gave institutional_sector an ESA 2010 code pattern.
- Reclassified counterparty_name from pii to confidential: AnaCredit counterparties are legal entities, so ai moves to controlled and the purpose names a bounded AI use.
- Made country_code a foreign key to the ISO 3166 master and fixed freshness from quarterly to monthly, matching the Template 1 transmission cycle.

Open questions for the data owner:

- Which national identifier types does each NCB accept in priority order, and is enterprise size refreshed annually from financial statements or on change?
- Do foreign branches (observed agents) report their counterparties under the head-office reporting_entity_id or their own identifier?

### DP443 AnaCredit Financial Data File

[Contract](gold/dp443_anacredit_financial_data_file.fluid.yaml) - gold - 12 columns before review, 16 after.

- Re-scoped to the AnaCredit financial dataset (Template 1), which is monthly: reference_date is month-end and fresh is P1M, not quarter-end P92D.
- Dropped impairment_allowance, gross_carrying_amount and cure_status: they belong to the quarterly AnaCredit accounting dataset, so ifrs was removed from regs.
- Renamed measures to the AnaCredit attribute names (outstanding_nominal_amount, accrued_interest_amount, arrears_amount) and added off_balance_sheet_amount and transferred_amount.
- Replaced arrears_principal with arrears_amount, because AnaCredit arrears cover principal, interest and fees past due, and replaced arrears_days with the reported date_of_past_due.
- Added default_status with the AnaCredit value set and date_of_default_status; a financial file without default status cannot support NPL or vintage analysis.
- interest_rate is now an attribute in DECIMAL(12,8) without a 0..100 range: averaging rates across instruments is meaningless and AnaCredit rates can be negative.
- Added observed_agent_id, contract_identifier and instrument_identifier so each row can be traced to the AnaCredit submission key and reconciled with NCB feedback.
- All stock measures declared non-additive across reference dates; four KPI metrics added (nominal totals, defaulted nominal, default rate, arrears ratio).

Open questions for the data owner:

- Is the quarterly AnaCredit accounting dataset (carrying amount, impairment, performing and forbearance status) delivered as a separate product?
- Which NCB-specific additional attributes beyond the ECB Regulation datasets are included in the national submission?

### DP444 AnaCredit Joint Liability File

[Contract](gold/dp444_anacredit_joint_liability_file.fluid.yaml) - gold - 10 columns before review, 11 after.

- Re-scoped to the AnaCredit joint liabilities dataset, which records the amount each co-debtor is liable for on a multi-debtor instrument; the draft modelled lender shares of a syndication instead.
- Renamed facility_id to anacreon_id: AnaCredit joint liability is keyed by instrument, and the shared key lets this file join to the instrument (DP441) and financial (DP443) files.
- Added reference_date to the primary key; the file is monthly and (reporting entity, instrument, counterparty) alone is not unique across reference dates.
- Dropped exposure_share_pct, lender_share_amount, member_rank and has_cross_default: lender-side or covenant attributes that AnaCredit does not collect for joint liabilities.
- Added joint_liability_amount (the only AnaCredit measure in this dataset) plus observed_agent_id, contract_identifier and instrument_identifier for traceability to the submission key.
- Replaced joint_liability_type (SYNDICATED and CONSORTIUM are lender concepts) with liability_type JOINT_AND_SEVERAL or SEVERAL, internal enrichment that governs how amounts add up.
- Added instrument_outstanding_nominal_amount as a context attribute so a debtor's liability can be compared with the whole instrument without being summed across debtors.
- Fresh set to P1M (monthly dataset); joint_liability_amount declared a stock, non-additive across dates, with a DQ rule that pro-rata shares sum to the instrument nominal.

Open questions for the data owner:

- Is liability_type sourced from the loan system's legal structure field or inferred from the amounts, and who owns it when a facility is renegotiated?
- Are joint liabilities for instruments whose co-debtors are booked at other group entities (outside the reporting agent's observed agents) in scope?

### DP445 Securities Holdings Statistics (SHS)

[Contract](gold/dp445_securities_holdings_statistics_shs.fluid.yaml) - gold - 12 columns before review, 16 after.

- Removed DERIVATIVE from security_type: SHS covers only debt securities, listed shares and investment fund shares (ESA 2010 F.3, F.511, F.52); enum aligned to those classes.
- Added number_of_units, the SHS position measure for listed shares and fund units; nominal_amount applies to debt securities only, so a debt-or-units DQ rule was added.
- Added the SHS flow items net_transactions_amount, revaluation_amount and other_volume_changes_amount so the position can be stock-flow reconciled quarter on quarter as the ECB checks it.
- coupon_rate_pct dropped: it is instrument reference data owned by the debt instrument master, not an SHS item, and averaging coupons across holdings is meaningless.
- issuer_sector_code given an ESA 2010 sector-code regex and issuer_id added as a foreign key to the Issuer Master so holdings can be explained by issuer, not only by sector and country.
- nominal_amount moved to DECIMAL(24,2) to match the other reported amounts; nominal is stated in the security's currency of denomination while market value and flows are in EUR.
- Stock measures declared non-additive across reference dates; four KPI metrics added (total market value, net transactions, debt securities value, debt share).

Open questions for the data owner:

- Are holdings kept with external custodians reconciled into this file, or only positions booked in the bank's own securities ledger?
- Is market_value_amount reported by the bank or back-filled from CSDB prices by the NCB? The source determines who owns the revaluation reconciliation.

### DP446 SHS Investor File

[Contract](gold/dp446_shs_investor_file.fluid.yaml) - gold - 10 columns before review, 16 after.

- Replaced the invented sector enum MFI|OFI|GG|SFI|HH|REST with the ESA 2010 sector codes S11 to S2 that SHS actually requires for holder classification.
- Added investor_country_code to the primary key: SHS breaks holdings down by holder sector and holder country, so the old key merged different countries into one row.
- Replaced the stored ratio percentage_of_issue (measure:avg) with issue_amount_outstanding from the CSDB and a share_of_issue_held ratio metric.
- Renamed market_value_held to market_value_eur as DECIMAL(24,6): SHS positions are valued in euro, and currency_code now means the security's currency of denomination only.
- Added holding_basis, quantity_type, instrument_class, issuer_sector and issuer_country_code so positions can be netted and explained the way the SHS return is structured.
- Added financial_transactions_eur, the SHS net-transactions flow that explains position changes, and submission_status to separate accepted returns from drafts.
- Dropped settlement_system, which is not an SHS attribute, and made currency_code a foreign key to the ISO 4217 Currency Master (DP021).
- Declared all positions non-additive across reference dates and restated the purpose with one concrete permitted AI use and its boundary.

Open questions for the data owner:

- Are non-euro-area holders reported with a full ESA 2010 sector, or only by country with investor_sector defaulted to S2?
- Does market_value_eur include accrued interest for debt securities, and at which ECB reference-rate cut-off is the euro conversion done?

### DP447 FINREP F01 Balance Sheet

[Contract](gold/dp447_finrep_f01_balance_sheet.fluid.yaml) - gold - 14 columns before review, 16 after.

- Added template_code to the primary key: row 010 exists in F 01.01, F 01.02 and F 01.03, so the old key of entity, date, row and column could not identify a cell.
- Dropped gross_carrying_amount and accumulated_impairment: F 01 cells hold only the carrying amount; gross amounts and allowances belong to F 04 and F 18 (DP449).
- Replaced the dangling fk source_gl_batch_id (no product owns that key) with gl_balance_amount and manual_adjustment_amount so each cell reconciles to the GL by construction.
- Corrected the accounting_portfolio enum to the FINREP IFRS 9 portfolios: held for trading, mandatorily at FVTPL, designated at FVTPL, FVOCI, amortised cost, hedge accounting.
- Added accounting_framework (IFRS or national GAAP), taxonomy_version and parent_row_code because row codes only mean something within a framework version and hierarchy.
- Made currency_code a foreign key to the ISO 4217 Currency Master (DP021) and declared all amounts non-additive across reference dates.
- Added total assets, total liabilities and manual-adjustment KPIs with balance and GL reconciliation DQ rules; set freshness to quarterly (P92D) and restated the AI boundary.

Open questions for the data owner:

- Does one reporting_entity_id ever carry both SOLO and CONSOLIDATED figures for the same date, which would require consolidation_scope in the key?
- Are national GAAP (NGAAP) F 01 templates in scope for any solo entity, and if so which taxonomy_version do they follow?

### DP448 FINREP F02 Income Statement

[Contract](gold/dp448_finrep_f02_income_statement.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced the invented template enum F_02_01|F_02_02: the FINREP income statement is the single template F 02.00, so template_code was dropped and the key stays entity, date, row, column.
- Renamed amount to amount_ytd and added period_start_date: F 02.00 amounts are cumulative from the start of the financial year, so quarters must be differenced, not summed.
- Replaced the dangling fk source_gl_batch_id (no product owns that key) with gl_balance_amount and manual_adjustment_amount so each cell reconciles to the GL by construction.
- Added accounting_framework, taxonomy_version and parent_row_code because row codes are only meaningful within a framework version and the row hierarchy.
- Made currency_code a foreign key to the ISO 4217 Currency Master (DP021) and declared all year-to-date amounts non-additive across reference dates.
- Added profit or loss, total operating income, operating expenses and cost-income ratio KPIs with GL reconciliation and row-arithmetic DQ rules; set freshness to quarterly (P92D).
- Renamed prior_year_amount to prior_year_amount_ytd and defined it as the comparative at the same point of the previous financial year.

Open questions for the data owner:

- For non-calendar financial years, is period_start_date the statutory year start or 1 January, and does prior_year_amount_ytd follow the same rule?
- Are expense rows stored as positive figures per the EBA sign convention, or with the signs used in the internal management P&L?

### DP449 FINREP Non-Performing Exposures

[Contract](gold/dp449_finrep_non_performing_exposures.fluid.yaml) - gold - 13 columns before review, 16 after.

- Replaced the invented npe_status_code values with the F 18.00 performing/non-performing past-due buckets plus OBS values where no ageing split is carried.
- Dropped aging_months, days_past_due and cure_count: exposure-level attributes and flow counts are undefined at a template-cell grain.
- Renamed gross_exposure_amount and provision_amount to the FINREP terms gross_carrying_amount and accumulated_impairment_amount.
- Replaced collateral_haircut_value with collateral_received_amount and financial_guarantees_received_amount capped at carrying amount, as F 18.00 requires.
- Added instrument_type and a mutually exclusive counterparty_segment so template rows and of-which rows roll up from leaves without double counting.
- Added defaulted_amount (of which defaulted, CRR Art. 178) and impaired_amount (of which impaired) plus submission_version for resubmissions.
- Changed fresh from P31D to P4M: quarterly reference dates with a 42-day remittance window.
- Declared all amounts non-additive across reference_date and added NPE amount, NPE impairment, NPE ratio and NPE coverage metrics.

Open questions for the data owner:

- Where a household loan is both collateralised by residential property and credit for consumption, which leaf does it fall in (mortgage precedence assumed)?
- Are F 18.01 NPE inflows/outflows and F 18.02 CRE detail to be added here or delivered as a separate product?

### DP450 FINREP Forbearance Data

[Contract](gold/dp450_finrep_forbearance_data.fluid.yaml) - gold - 13 columns before review, 16 after.

- Replaced the invented forbearance_type_code list (rate reduction, payment holiday...) with the F 19.00 classes PERFORMING_FORBORNE and NON_PERFORMING_FORBORNE.
- Moved the real forbearance measure types into modification_amount and refinancing_amount, the F 19.00 of-which columns, instead of an unreportable key.
- Dropped original and modified interest rate averages: averaging contractual rates across a portfolio cell is meaningless and not F 19.00 content.
- Dropped months_since_forbearance and the two exposure counts: exposure-level attributes and counts are not defined at template-cell grain.
- Renamed forbearance_amount to gross_carrying_amount and added accumulated impairment, collateral and guarantees received, and probation_reclassified_amount.
- Added instrument_type and a mutually exclusive counterparty_segment so sector rows and of-which rows roll up from leaves without double counting.
- Changed fresh from P31D to P4M for quarterly reference dates with a 42-day remittance window.
- Declared all amounts non-additive across reference_date and added non-performing forborne amount, impairment, share and coverage metrics.

Open questions for the data owner:

- When an exposure carries both a modification and a refinancing measure, is it reported in both of-which figures (template convention) or assigned one type?
- Is the two-year probation clock behind probation_reclassified_amount held per exposure in DP437, or recomputed in the reporting engine?

### DP451 COREP Capital Adequacy

[Contract](gold/dp451_corep_capital_adequacy.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced the invented gross/adjustment/net trio with a signed reported_amount (template column 0010) plus fully_loaded_amount; deductions are separate (-) rows in C 01.00, not a column.
- Fixed capital_tier: TIER_1 is CET1 plus AT1 and AT1 was missing; the enum is now CET1|AT1|T2|T1|OWN_FUNDS and the column is optional for risk-exposure rows.
- Added template_code and row_code (DPM address) and extended the grain to C 02.00 TREA and C 04.00 buffer rows so capital ratios and headroom are derivable in-product.
- Added line_type and parent_component_code so SUBTOTAL rows are not double counted and a sum-of-parts check can run per entity, date and scope.
- Dropped fk source_gl_batch_id (no product owns that key); added crr_article_reference and reporting_framework_version so rows stay explainable across DPM versions.
- Declared both amounts non-additive across reference_date and added CET1, TREA, CET1 ratio and own funds metrics with sum-of-parts and quarter-on-quarter anomaly checks.
- Set freshness to P3M to match the quarterly COREP remittance cycle, added crr to regs and rewrote the purpose with an explicit AI boundary.

Open questions for the data owner:

- Are COREP resubmissions versioned or do they overwrite the row? If versioned, a submission sequence must join the key.
- Does reporting_entity_id already encode the consolidation basis, or can one entity file SOLO and CONSOLIDATED rows under the same id and date?

### DP452 COREP Leverage Ratio

[Contract](gold/dp452_corep_leverage_ratio.fluid.yaml) - gold - 12 columns before review, 15 after.

- leverage_ratio_pct changed from measure:avg to attr with a ratio metric; averaging a ratio across entities or dates is meaningless.
- Exposure measure decomposed into SFT, derivative, off-balance-sheet, other on-balance-sheet and exempted components as on C 47.00 so the total can be reconciled and explained.
- All exposure and capital amounts declared non-additive over reference_date; they are period-end stocks, not flows.
- Dropped source_gl_batch_id: no product owns that key so the fk pointed at nothing; lineage is now carried by upstream DP451 and DP363.
- regulatory_minimum_pct renamed leverage_ratio_requirement_pct to cover the 3 % minimum plus G-SII buffer and Pillar 2 add-on; percent columns now DECIMAL(9,6) range 0..100.
- Added tier_1_capital_basis because C 47.00 reports Tier 1 and the ratio on both the fully phased-in and transitional definitions.
- Added reconciliation DQ rules: components must sum to the exposure measure and the reported ratio must equal Tier 1 / exposure measure.
- Added crr to regs and rewrote purpose to state the permitted AI use (explaining movements) and its boundary (no generation of figures for submission).

Open questions for the data owner:

- Does one reporting_entity_id ever file both SOLO and CONSOLIDATED C 47.00 returns for the same date? If so consolidation_scope must join the key.
- Are figures on the transitional Tier 1 definition still produced, and should both bases be stored side by side rather than one basis per row?

### DP453 COREP Large Exposures

[Contract](gold/dp453_corep_large_exposures.fluid.yaml) - gold - 13 columns before review, 16 after.

- regulatory_limit_pct called 10 % the limit; 10 % of Tier 1 is the reporting threshold (CRR Art. 392) and the limit is 25 % (Art. 395), so renamed large_exposure_limit_pct with the right default.
- exposure_to_capital_ratio_pct changed from measure:avg to the as-reported attr exposure_pct_of_tier_1; ratios are never averaged, a ratio metric over the measures is defined instead.
- tier_1_capital_amount changed to measure:max because it is one entity-level figure repeated on every counterparty row; summing it across counterparties would multiply it.
- Single total_exposure_amount replaced by exposure_before_crm_amount, exempted_exposure_amount and exposure_value_after_crm_amount, the C 28.00 chain the limit is tested against.
- Added client_type and group_of_connected_clients_id: large exposures are measured per client or group of connected clients, and member rows must not be double counted with the group row.
- Dropped exemption_type: the Art. 400 exemption is an amount on the template, and the draft enum was not a real code list.
- All exposure and capital amounts declared non-additive over reference_date; they are period-end stocks.
- Added crr to regs and rewrote purpose to state the permitted AI use (explaining concentrations and breaches) and its boundary (no limit setting or credit decisions).

Open questions for the data owner:

- Can one client be reported as a member of two groups of connected clients on the same date? If so the key needs group_of_connected_clients_id.
- Do natural persons ever appear as reported counterparties? If so counterparty_name becomes pii and ai must be set to restricted.

### DP454 COREP LCR (Liquidity Coverage)

[Contract](gold/dp454_corep_lcr_liquidity_coverage.fluid.yaml) - gold - 12 columns before review, 13 after.

- Grain fixed: net outflows and the LCR do not vary by HQLA category, so the product is now a long C 72.00-C 76.00 line model where liquidity_category spans assets, outflows, inflows and totals.
- lcr_ratio_pct measure:avg replaced by the as-reported attr lcr_pct and a ratio metric over the buffer and net outflow rows; ratios are never averaged.
- hqla_amount, haircut_pct and net_outflow_stress_30d replaced by unweighted_amount, applicable_weight_pct and weighted_amount, the amount, weight and value columns of the templates.
- Dropped stress_scenario_code: COREP LCR reports only the prescribed combined idiosyncratic and market-wide stress; internal scenarios belong to ILAAP, not this return.
- Added component_type and currency_scope so assets, outflows and inflows are never summed together and all-currency totals are not mixed with significant-currency reports.
- lcr_pct widened to DECIMAL(12,6) with range 0..100000 because the LCR routinely exceeds 100 % and can exceed 1000 % for small entities.
- All amounts declared non-additive over reference_date; they are 30-day-horizon stocks at the reference date, not flows.
- Added crr to regs, DQ rules for the 75 % inflow cap and the reported LCR, and a purpose stating the permitted AI use and its boundary.

Open questions for the data owner:

- Which currencies are significant (above 5 % of total liabilities) and reported separately, and is the all-currency return always in EUR?
- Are the C 75.00 collateral swap lines needed here, or are they folded into the SECURED_FUNDING and SECURED_LENDING rows?

### DP455 COREP NSFR (Net Stable Funding)

[Contract](gold/dp455_corep_nsfr_net_stable_funding.fluid.yaml) - gold - 12 columns before review, 16 after.

- Added consolidation_scope, currency_scope and maturity_bucket to pk: individual and consolidated returns and the all-currency versus EUR report collided on the old key.
- Replaced the invented funding_category enum with a regex-coded NSFR item line mapped to a C 80.00 or C 81.00 row through template_code and row_code.
- Replaced per-row ASF and RSF totals with unweighted_amount, applicable_factor_pct and weighted_amount so weighted equals unweighted times factor on every row.
- Demoted nsfr_ratio_pct from measure:avg to the attribute reported_nsfr_pct; the NSFR is now a ratio metric of total weighted ASF over total weighted RSF.
- Dropped regulatory_minimum_pct, a constant 100 percent under CRR Art. 428b, and expressed the surplus over the minimum as a derived metric instead.
- Set fresh to P92D and regs to crr, corep, eba and basel-iii: the NSFR return is quarterly and governed by CRR2 Part Six Title IV.
- Added lei as a foreign key to the LEI directory because EBA XBRL filings identify the reporting entity by its LEI.
- Rewrote purpose: the NSFR is a structural liquidity measure, and the permitted AI use is variance explanation, not capital planning.

Open questions for the data owner:

- Are SIGNIFICANT_CURRENCY rows stored in the reporting currency or in the currency of denomination?
- Which EBA reporting framework version drives row_code, and is a taxonomy_version attribute needed when rows are re-cut?

### DP456 Asset Encumbrance (AE-F32)

[Contract](gold/dp456_asset_encumbrance_ae_f32.fluid.yaml) - gold - 10 columns before review, 16 after.

- Renamed the three value columns to total_amount, encumbered_amount and unencumbered_amount and stated the EBA basis: carrying amount for own assets, fair value for collateral received.
- Added item_type so collateral received (F 32.02) sits beside own assets (F 32.01); without it the numerator and denominator of the EBA encumbrance ratio are incomplete.
- Replaced the asset_class enum with the F 32.01 row structure and added asset_sub_class for the of-which rows; derivatives are not a separate asset encumbrance row.
- Replaced the invented encumbrance_reason enum with the F 32.04 sources of encumbrance and a central_bank_source flag for the of-which central banks rows.
- Added encumbrance_maturity_bucket with the F 33 residual maturity bands and hqla_eligible for the notionally eligible HQLA columns.
- Dropped encumbrance_pct (measure:avg): a per-asset ratio cannot be averaged; the encumbrance ratio is now a ratio metric over the summed amounts.
- Added instrument_id as a foreign key to the Financial Instrument Base so securities join to reference data, and submission_status for the filing state.
- Set fresh to P92D for the quarterly return, regs to crr, eba and ecb, and rewrote purpose with one concrete permitted AI use and its boundary.

Open questions for the data owner:

- Can one asset be encumbered by two sources at once (part repo, part covered bond pool); if so encumbrance_source must join the pk or positions be split.
- Should the internal Asset Encumbrance Ratio (DP328) reconcile to the ratio computed here, and which of the two feeds Pillar 3 template EU AE1?

### DP457 Resolution Reporting (MREL)

[Contract](gold/dp457_resolution_reporting_mrel.fluid.yaml) - gold - 10 columns before review, 16 after.

- Replaced the TLOF-based mrel_requirement_ratio (a BRRD1 expression) with TREA- and TEM-based requirement percentages as set under BRRD2 Art. 45(2).
- Dropped total_liabilities_equity and haircut_amount: BRRD2 measures MREL against TREA and TEM, and eligible liabilities carry no regulatory haircut.
- Added total_risk_exposure_amount and total_exposure_measure so both MREL ratios are computable, and made mrel_resources a derived metric instead of the stored mrel_compliance_amount.
- Added subordinated_eligible_liabilities_amount and subordination_requirement_trea_pct, since the subordination requirement is a binding part of every MREL decision.
- Added combined_buffer_requirement_pct because the CBR sits on top of TREA-based MREL and its breach triggers M-MDA restrictions under BRRD2 Art. 16a.
- Added mrel_type (external or internal MREL) and resolution_entity_id so subsidiary rows can be tied to their resolution group and never summed with it.
- Fixed the resolution_authority_code enum: BNP is a bank and the ECB is not a resolution authority; replaced with SRB, BOE and named national resolution authorities.
- Replaced regs bird and srd-v (not applicable to MREL) with brrd and srmr alongside crr and eba; added currency_code and renamed mrel_shortfall to mrel_shortfall_amount.

Open questions for the data owner:

- Are G-SII TLAC minimums (CRR Art. 92a) reported here as the binding requirement, or does TLAC need its own requirement columns?
- Which decision date and binding-from date apply to the requirement percentages, and should both be carried as attributes for restatements?

### DP458 ISDA DRR EMIR Report

[Contract](gold/dp458_isda_drr_emir_report.fluid.yaml) - gold - 12 columns before review, 16 after.

- Renamed event_type to action_type with the EMIR Refit action-type codes NEWT|MODI|CORR|TERM|EROR|REVI|VALU|POSC|MARU; the draft used invented values.
- Added a separate Refit event_type dimension (TRAD|NOVA|COMP|ETRM|CLRG|EXER|ALOC|CLAL|CREV|CORP|INCP|UPDT), which the draft had conflated with the action type.
- Renamed underlying_type to asset_class with the EMIR asset-class codes COMM|CRDT|CURR|EQUI|INTR instead of free-text style values.
- Added uti and upi as foreign keys to the UTI and UPI masters; both are mandatory identifiers under EMIR Refit and were missing.
- Added legal_entity_id as the reporting counterparty (Counterparty 1) and report_level TCTN|PSTN so trade- and position-level notionals are not double counted.
- Dropped netting_set_id: EMIR trade reports carry no netting-set identifier and no product owns that key on its own.
- Removed sftr from regs (securities financing, not derivatives) and set freshness to P1D to match the EMIR T+1 reporting deadline.
- Declared notional_amount and valuation_amount non-additive across event dates, added four KPI metrics and rewrote purpose with a concrete AI boundary.

Open questions for the data owner:

- Is valuation_amount carried in Notional currency 1 or in the Refit valuation currency? If they can differ, add valuation_currency_code.
- Should the Cleared indicator and CCP identifier be carried so cleared and uncleared notional can be split?

### DP459 ISDA DRR MiFIR Report

[Contract](gold/dp459_isda_drr_mifir_report.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced execution_date with execution_ts TIMESTAMP: RTS 22 Trading date time is a UTC timestamp, and the draft described a DATE column as date and time.
- Dropped transaction_type (SPOT|FORWARD|SWAP is not an RTS 22 field) and added report_status NEWT|CANC and trading_capacity DEAL|MTCH|AOTC, which are.
- Renamed instrument_isin to isin as an attribute and added instrument_id as a foreign key to the FIRDS instrument base; no product owns isin as its key.
- Renamed execution_venue_mic to the canonical venue_mic key referencing the MIC directory; XOFF and XXXX are valid values.
- Made buyer_id and seller_id tokenised attributes: RTS 22 buyer and seller codes can be natural-person identifiers, so they cannot be legal-entity foreign keys.
- Added legal_entity_id as the executing entity and submission_status so ARM or NCA rejections and resubmissions can be tracked.
- Made execution_price an attribute: averaging prices across instruments is meaningless; quantity remains the only additive measure, with four KPI metrics.
- Corrected purpose: Article 26 transaction reporting is not post-trade transparency; set freshness to P1D for the T+1 deadline.

Open questions for the data owner:

- Are buyer_id and seller_id vault tokens for natural persons or the raw national identifiers? If raw, the product must become ai restricted.
- Does execution_id carry the FIX ExecID of the fill or the trading venue transaction identification code (TVTIC)?

### DP460 ISDA DRR SFTR Report

[Contract](gold/dp460_isda_drr_sftr_report.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced transaction_type (REPO|REVERSE_REPO|SECURITIES_LENDING|SECURITIES_BORROWING) with the SFTR Type of SFT codes REPO|SBSC|SLEB|MGLD plus a counterparty_side GIVE|TAKE dimension.
- Added uti as a foreign key to the UTI master and action_type NEWT|MODI|VALU|COLU|EROR|CORR|ETRM|POSC, without which collateral updates and valuations double count.
- Added legal_entity_id as the reporting counterparty, plus submission_status and reporting_timestamp for rejection and T+1 timeliness control.
- Renamed collateral_isin to isin as a plain attribute (no product owns isin as its key) and dropped collateral_quantity, a per-component nominal that cannot be summed across ISINs.
- Renamed cash_amount to principal_amount (SFTR Principal amount on value date), moved money to DECIMAL(24,6) and declared both money measures non-additive across event dates.
- Removed repo_rate_pct: unweighted averaging of financing rates is meaningless, repo rates can be negative so range 0..100 was wrong, and rates live in the repo rate products.
- Removed mifid-ii from regs (SFTs are outside MiFIR transaction reporting) and set freshness to P1D for the T+1 deadline.
- Rewrote purpose with a concrete AI boundary and added four KPI metrics including the collateralisation ratio.

Open questions for the data owner:

- Is collateral_market_value the sum of all collateral components converted to the principal currency, or only the security in isin? Baskets need component rows.
- Which entity is the report submitting entity when reporting is delegated to the counterparty or a triparty agent?

### DP461 ISDA DRR CFTC Report

[Contract](gold/dp461_isda_drr_cftc_report.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced execution_date as the time column with event_ts (CFTC Event timestamp): lifecycle events reported years after execution were being dated to the trade date.
- Split the mixed event_type enum into the CFTC Action type code list (NEWT|MODI|CORR|EROR|TERM|REVI|VALU|COLU|PRTO) and the CDE Event type code list (TRAD|NOVA|COMP|ETRM...).
- Renamed swap_class to asset_class using the CDE/ISO 20022 codes INTR|CURR|CRDT|COMM|EQUI instead of invented labels.
- Added uti (fk to the UTI master) and upi (fk to the UPI product), both mandatory CFTC identifiers since the Rewrite phases; uti plus event_id declared as a unique key.
- Added legal_entity_id for the reporting counterparty and cleared (Y|N|I); renamed maturity_date to the CFTC field name expiration_date.
- sdr_submission_id was an fk that no product owns; replaced by submission_id (fk to DP463) and submission_timestamp renamed reporting_ts (CFTC Reporting timestamp).
- Dropped fixed_rate_pct: DECIMAL(9,8) cannot hold 100 and averaging a fixed rate across swaps is meaningless; the rate belongs to the CDM trade state.
- Freshness corrected from P31D to P1D (Part 45 T+1 for swap dealers), retention set to P10Y with the life-plus-five-years rule flagged, and purpose rewritten.

Open questions for the data owner:

- CFTC 45.2 requires records for the life of the swap plus five years; does the P10Y retention get extended for swaps with longer remaining terms?
- Are Part 43 real-time public reports generated from the same event rows, or only Part 45 regulatory reports?

### DP462 ISDA DRR ASIC/MAS Report

[Contract](gold/dp462_isda_drr_asic_mas_report.fluid.yaml) - gold - 12 columns before review, 16 after.

- regs replaced: MiFID II does not govern APAC OTC derivative reporting; the ASIC Derivative Transaction Rules 2024 and the MAS Securities and Futures reporting regulations do.
- jurisdiction enum AU|SG|JP|HK|MY replaced by reporting_regime ASIC|MAS; JFSA, HKMA and Malaysia are separate regimes outside this product.
- event_type NEW|MODIFICATION|TERMINATION replaced by the CDE action_type list (NEWT|MODI|CORR|EROR|TERM|REVI|VALU|MARU) plus the ISO 20022 event_type code list.
- derivative_type (SPOT is not a reportable derivative, FUTURE is exchange traded) replaced by asset_class INTR|CURR|CRDT|COMM|EQUI, cleared (Y|N|I) and upi.
- trade_date replaced as the time column by event_ts: modifications and terminations must be dated by their event, not by the original trade date.
- Added uti (fk to the UTI master), legal_entity_id for the reporting entity and submission_id linking each report to its trade repository file (DP463).
- Dropped mark_to_market_value (a valuation without its currency and method is misleading); vague reporting_venue and submission_date DATE replaced by reporting_ts.
- Freshness corrected from P31D to P2D (ASIC and MAS T+2 deadlines), retention raised to P10Y and purpose rewritten with a concrete AI boundary.

Open questions for the data owner:

- juris is EU for an ASIC/MAS product; confirm whether the reporting entities are branches of the EU parent and whether AU and SG should be added.
- If one trade is reportable to both ASIC and MAS, is event_id regime-specific? Otherwise reporting_regime must join the primary key.

### DP463 Trade Repository Submission (XML)

[Contract](bronze/dp463_trade_repository_submission_xml.fluid.yaml) - bronze - 12 columns before review, 16 after.

- message_type enum pacs|pain|camt|acmt|sese was wrong: trade repository reports are ISO 20022 auth messages (auth.030 EMIR, auth.052 SFTR); replaced by a regex on auth.nnn.nnn.nn.
- message_variant EMIR|SFTR|MIFIR|CFTC renamed reporting_regime with UK_EMIR, ASIC and MAS added and MIFIR removed: MiFIR transaction reports go to an ARM or NCA, not a trade repository.
- repository_destination was an fk that no product owns; replaced by the trade_repository dimension with real operators (DTCC_GTR|REGIS_TR|UNAVISTA|KDPW_TR|ICE_TRADE_VAULT).
- Added legal_entity_id (submitting entity), sent_ts and file_name so delivery lag and file-level tracing per entity are possible; the time column was renamed generated_ts.
- Added rejected_record_count and a PARTIALLY_ACCEPTED status so record-level rejection rates can be computed; validation_errors renamed validation_error_count.
- regs iso-20022 is a standard, not a regulation; replaced by the regimes served (EMIR Refit, UK EMIR, SFTR, CFTC, ASIC, MAS); fresh P1D added and retention set to P10Y as submission evidence.
- Purpose rewritten to state the permitted AI use (submission health monitoring) and its boundary (no trade-level content); four KPI metrics added.

Open questions for the data owner:

- Are CFTC and ASIC/MAS submissions (DP461, DP462) routed through this product, or only the EU files to DTCC and Regis-TR named in the lineage?
- Is rejected_record_count written back from DP464 feedback synchronously, or does it stay null until the next feedback load?

### DP464 Regulatory Feedback (ACK/NACK)

[Contract](bronze/dp464_regulatory_feedback_ack_nack.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Added record_seq to the key: one auth.031 feedback message carries many record statuses, so msg_id alone cannot identify a rejected record.
- Replaced the invented repository_code and rejection_reason_code enums with repository_lei, message_status and record_status carrying ISO 20022 auth.031 status codes.
- Replaced free-text rejection_detail with validation_rule_id and validation_rule_desc, the auth.031 ValidationRule elements repositories actually return.
- Renamed internal_trade_id and counterparty_lei, which no product owns, to uti (DP465) and counterparty_id (DP007); reporting_entity_id became legal_entity_id (DP001).
- Added reporting_regime and action_type dimensions so rejections can be grouped by regime and by NEWT/MODI/CORR lifecycle action.
- Dropped submission_ts, already held on the submission product DP463, and removed bird from regs because BIRD does not govern repository feedback.
- Made orig_record_id a count_distinct measure so rejection counts and rates are well defined, and added four KPI metrics.

Open questions for the data owner:

- Do ARMs for MiFIR return auth.031 statuses, or proprietary codes that must be mapped to ACPT/RJCT before loading?
- For file-level rejections (CRPT, INCF) does the repository return any record entries, or only the record_seq 0 row?

### DP465 UTI (Unique Trade Identifier) Master

[Contract](silver/dp465_uti_unique_trade_identifier_master.fluid.yaml) - silver - 12 columns before review, 16 after.

- Gave uti and prior_uti the ISO 23897 structure rule (generating LEI plus up to 32 characters) and added uti_generator_lei so malformed identifiers are detectable.
- Replaced uti_assignment_source with uti_generator_type covering the full generation waterfall (CCP, trading venue, confirmation platform, counterparty, firm, third party).
- Renamed internal_trade_id, counterparty_lei and legal_entity_lei, which no product owns, to trade_id (a count_distinct measure), counterparty_id (DP007) and legal_entity_id (DP001).
- Replaced the vague status enum with uti_status (trade lifecycle) and reconciliation_status (repository pairing and matching outcome), the two states operations track.
- Added upi (DP466), asset_class (EMIR codes), prior_uti and reporting_regimes so a UTI can be explained by product, asset class, predecessor trade and regime.
- Dropped netting_set_id (irrelevant to identifier alignment and owned by no master) and record_version (a latest-state master has no version key).
- Removed mifir from regs because MiFIR transaction reports carry no UTI, added cftc for dual-reported trades, and raised latency to intraday to meet the T+1 10:00 UTC sharing deadline.
- Added three KPI metrics (active trades, unpaired trades, unpaired rate) computed by distinct trade_id, the pairing statistics supervisors monitor.

Open questions for the data owner:

- Which system is the golden source when our UTI and counterparty_uti differ: the repository pairing feedback or the confirmation platform?
- Are SFTR UTIs held in this master alongside EMIR ones, or does the SFT lifecycle keep its own registry?

### DP466 UPI (Unique Product Identifier)

[Contract](bronze/dp466_upi_unique_product_identifier.fluid.yaml) - bronze - 13 columns before review, 14 after.

- Renamed product_type to asset_class and contract_type to instrument_type using the DSB values; FUTURE, CLN and STRUCTURED are not UPI instrument types.
- Replaced regulatory_classification_code with cfi_code, the ISO 10962 classification the DSB derives for every UPI, with a six-letter format rule.
- Removed cleared_indicator, non_standard_indicator and tenor_range: clearing, non-standard terms and maturity are trade-level facts, not UPI product attributes.
- Split underlying_asset into underlier_id, underlier_id_source and reference_rate_term, mirroring the DSB attribute set, and added product_name and upi_short_name.
- Made currency_code a foreign key to the ISO 4217 Currency Master (DP021) and added delivery_type (CASH or PHYS) as a product attribute.
- Replaced effective_to_date, anna_update_date and data_source with record_status and dsb_last_update_ts; the DSB is the only source, so data_source was filler.
- Removed mifir from regs (MiFIR transaction reports use ISIN, not UPI) and added cftc; tightened freshness from P7D to P1D so new UPIs are available for T+1 reporting.

Open questions for the data owner:

- Is the DSB feed the full UPI universe or only identifiers the firm has requested, and who creates a UPI when a product is missing?
- Are exchange-traded derivatives kept out of this table (ISIN only), or must they also be mapped to a UPI for EMIR Refit?

### DP467 FRTB Standardized Approach (SA)

[Contract](gold/dp467_frtb_standardized_approach_sa.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced the five-value risk_class_name enum with the seven MAR21 risk classes plus the DRC and RRAO components as values of risk_class_id, so every part of the SA charge has a row.
- Removed bucket_id: a bucket dimension below the pk grain made rows non-unique; bucket detail belongs in a drill-down product.
- Replaced correlation_assumptions (STANDARD|MODIFIED) and stress_scenario with binding_correlation_scenario and the three scenario charges that MAR21.6 prescribes.
- Replaced the sensitivities, default, residual and capital_charge_usd columns with delta, vega, curvature and capital_requirement per component in a reporting currency_code.
- Added currency_code as fk to the Currency Master, position_count, calculation_run_id and is_final for traceability and sign-off filtering.
- Dropped bird from regs and added corep: FRTB SA output is reported through COREP market risk templates, not the BIRD input layer.
- Declared every charge a non-additive snapshot over as_of_date and added total, SbM, DRC and RWA-equivalent metrics.

Open questions for the data owner:

- Is the binding correlation scenario selected once at group level or separately for each solo entity that files its own COREP return?
- Does the product hold SA charges for IMA-eligible desks too (needed for the output floor and amber surcharge) or only for SA desks?

### DP468 FRTB Internal Models Approach (IMA)

[Contract](gold/dp468_frtb_internal_models_approach_ima.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced var_99_10d with the FRTB ES-based components: MAR33 capitalises 97.5% expected shortfall with liquidity horizons, and VaR is only used for backtesting.
- Added the full MAR33 aggregation: 60-day averages, non-modellable SES, DRC model charge, amber-desk surcharge, SA charge for non-IMA desks and the binding term.
- multiplier_discretionary became attr multiplier_mc bounded 1.5 to 3: a multiplier is a factor and must never be averaged across rows.
- Replaced backtesting_exceptions_ytd with a 250-business-day 99% count, the window MAR33 uses for the multiplier add-on.
- Dropped risk_class, model_name, approval and validation dates: risk class is below the model grain and the dates belong to the model inventory keyed by model_id.
- Added currency_code as fk to the Currency Master; dropped bird from regs and added corep since IMA output is reported through COREP.
- Declared all ES, SES, DRC and capital figures non-additive over as_of_date and added total, IMCC, SES and NMRF-share metrics.

Open questions for the data owner:

- Is model_id one entity-wide ES model or separate approved models per desk group, and if the latter may their capital requirements be summed?
- Who owns the desk zone assignment (green, amber, red) and the 60-day averages: the risk engine or this product's pipeline?

### DP469 CVA Capital Charge

[Contract](gold/dp469_cva_capital_charge.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced approach_type (SA_CVA|IMA_CVA|HYBRID) with cva_approach SA_CVA|BA_CVA_FULL|BA_CVA_REDUCED|SIMPLIFIED because the final Basel III CVA framework and CRR3 define no IMA-CVA or hybrid approach.
- Split cva_capital_charge into standalone_cva_capital (SCVA_c) and Euler-allocated allocated_cva_capital because stand-alone charges aggregate with 50% correlation and do not sum to the entity total.
- Dropped probability_default_annual, loss_given_default_pct and last_rating_update_date because regulatory CVA capital uses sector and credit-quality risk weights, not PD or LGD.
- Added counterparty_sector, credit_quality, counterparty_risk_weight_pct, exposure_value and effective_maturity_years so SCVA_c can be recomputed and explained from its regulatory inputs.
- Replaced cva_hedge_notional and the vague stored ratio cva_hedge_effectiveness with single_name_hedge_notional, single_name_hedge_offset and a hedge_coverage_ratio metric.
- Dropped netting_set_id because a counterparty has many netting sets at this grain and no product owns that key; exposure_value now sums SA-CCR EAD over the counterparty's netting sets.
- Renamed counterparty_lei to the canonical key lei (optional fk to the LEI Directory) and added currency_code because every amount needs its currency stated.
- Added crr_exemption_code for CRR Article 382(4) exemptions, replaced frtb and bird in regs with crr3 and corep because CVA risk has its own Basel and CRR3 framework, and added four KPI metrics.

Open questions for the data owner:

- How are index CDS hedges (the IH term) and SA-CVA non-counterparty risk classes allocated to counterparties in allocated_cva_capital: Euler or pro rata?
- Are rows for counterparties exempted under CRR Article 382(4) populated from the shadow calculation daily, or only at quarter-end COREP reference dates?

### DP470 General Ledger (GL) Balance

[Contract](bronze/dp470_general_ledger_gl_balance.fluid.yaml) - bronze - 13 columns before review, 16 after.

- Replaced net period_movements with period_debit_amount and period_credit_amount so the trial-balance roll-forward (opening + debits - credits = closing) can be checked.
- Corrected account_type to the five IFRS Conceptual Framework elements (asset, liability, equity, income, expense); GAIN and LOSS are not elements.
- Declared opening and closing balances as non-additive stocks over as_of_date and defined debit and credit amounts as period-to-date, also non-additive across dates.
- Dropped cost_center, which does not exist at legal-entity/account grain; added intercompany_flag and period_status for consolidation and close control.
- Replaced free-text business_unit with org_unit_id fk to the Organization Direction Master and added parent_account_code for hierarchy roll-up.
- Removed gdpr from regs because GL balances carry no personal data; made last_reconciliation_date optional and set chart-of-accounts fields to internal.
- Added four KPI metrics (total assets, period debits, period credits, net movement) plus roll-forward and trial-balance-nets-to-zero DQ rules.

Open questions for the data owner:

- Is the GL multi-currency with currency part of the ledger key? If so currency_code must join the pk and a functional-currency equivalent is needed.
- Are secondary ledgers (local GAAP, management) in scope, or is this the IFRS primary ledger only?

### DP471 Sub-Ledger Reconciliation Break

[Contract](silver/dp471_sub_ledger_reconciliation_break.fluid.yaml) - silver - 13 columns before review, 16 after.

- Added currency_code: the three amount columns had no currency, and breaks of a multi-entity group must not be added across currencies.
- Made as_of_date the time column: gl_balance, subledger_balance and variance_amount are stocks at the balance date and are declared non-additive across dates.
- Replaced assigned_to_officer_id (a personal identifier that no product owns) with org_unit_id fk to the Organization Direction Master, keeping the product free of PII.
- Added is_material and age_days so breaks can be prioritised by materiality and ageing, which is the stated purpose of the product.
- Extended variance_reason with FX_TRANSLATION and MAPPING_ERROR, two of the most common real causes of sub-ledger to GL breaks.
- Removed gdpr and bird from regs: the product holds no personal data and is an internal control record, not a BIRD input layer.
- Declared a unique key on legal_entity_id, gl_account_code, source_system_id and as_of_date and added four KPI metrics plus accuracy and volume DQ rules.

Open questions for the data owner:

- Is a persisting difference re-recorded on every balance date or carried as one case with a first-identified date? This decides ageing and double-count rules.
- Which materiality thresholds per account class define is_material, and who is authorised to set a break to WAIVED?

### DP472 Intercompany Elimination Entry

[Contract](silver/dp472_intercompany_elimination_entry.fluid.yaml) - silver - 12 columns before review, 16 after.

- Added elimination_type to the pk: several elimination types exist for one entity pair and date, so the original three-column key was not unique.
- Split the single gross amount into reporting-side, counterparty-side, intercompany difference and elimination amounts, all in group currency, so IC matching can be explained.
- Renamed elimination_currency to the canonical currency_code and defined it as the group presentation currency of the translated amounts.
- Corrected consolidation_method to the IFRS 10/11 and IAS 28 methods (FULL, JOINT_OPERATION, EQUITY_METHOD); PROPORTIONATE is the withdrawn IAS 31 term.
- Re-based elimination_type on real consolidation categories (receivable/payable, loan/deposit, investment/equity, unrealised profit, derivative).
- Made eliminating_journal_entry_id a plain attribute because no product owns a journal entry key; declared elimination_entry_id as a unique key.
- Replaced last_modified_ts with matching_status and added fx_translation_rate_type (IAS 21) so intercompany differences can be explained.
- Declared all amounts non-additive across consolidation dates and added four KPI metrics plus difference and coverage DQ rules.

Open questions for the data owner:

- Are eliminations recorded once per entity pair (one direction) or mirrored on both entities? This decides the mirror DQ rule and whether totals double count.
- Which consolidation scope is covered: the group top level only, or sub-consolidations that would need a consolidation_group_id in the key?

### DP473 IFRS 9 Classification & Measurement

[Contract](silver/dp473_ifrs_9_classification_measurement.fluid.yaml) - silver - 12 columns before review, 16 after.

- Added business_model: IFRS 9 classification depends on the business model as well as the SPPI test, so the SPPI outcome alone could not explain the category.
- Replaced measurement_basis (3 values) with measurement_category using the five real IFRS 9 categories, including the FVOCI equity election and designated FVTPL.
- sppi_test_result enum changed from PASSES|FAILS|UNCLEAR to PASS|FAIL|NOT_APPLICABLE: an assessment must conclude, and equity and derivatives are outside SPPI scope.
- Added legal_entity_id to the key: the same security can sit in different business models in different entities, so instrument and date alone were not unique.
- Dropped classification_reviewer_id (an unowned person identifier) in favour of review_status; the approver identity stays in the approval workflow system.
- Added carrying_amount and currency_code so category shares and SPPI failures can be quantified; added classification_event_type and prior_measurement_category.
- Dropped maturity_date (held in the instrument master), refined instrument_type and coupon_type enums to IFRS 9 relevant values, added finrep and ifrs-7 to regs.

Open questions for the data owner:

- Does one instrument_id ever sit in two business models within one legal entity (treasury and trading), which would require portfolio_id in the key?
- Should the approving reviewer identity be stored here (making the product PII and ai restricted) or remain in the approval workflow system?

### DP474 IFRS 13 Fair Value Hierarchy

[Contract](gold/dp474_ifrs_13_fair_value_hierarchy.fluid.yaml) - gold - 12 columns before review, 16 after.

- fair_value_amount changed from measure:avg to measure:sum and declared non-additive over valuation_date: fair values are stocks summed across positions at one date, never averaged.
- Renamed valuation_currency to the canonical currency_code (fk to the Currency Master) and added legal_entity_id and instrument_id so values can be netted and explained.
- Dropped valuation_manager_id (unowned person identifier) and observable_inputs_count (meaningless count); added model_id fk to the model inventory for Level 2 and 3 models.
- Replaced unobservable_inputs_present and hierarchy_adjustment_reason with prior_hierarchy_level and level_transfer_reason, the transfer disclosures required by IFRS 13.93(c) and (e).
- Added balance_sheet_side and fair_value_class (IFRS 13.94 classes) so assets and liabilities are disclosed separately by class, as in the hierarchy note and FINREP F 14.00.
- Added significant_unobservable_input and unobservable_input_sensitivity_amount for the Level 3 quantitative and sensitivity disclosures of IFRS 13.93(d) and (h).
- valuation_technique enum aligned to the three IFRS 13.62 approaches plus MULTIPLE; dropped valuation_source_reference; added finrep and ifrs-7 to regs.

Open questions for the data owner:

- Is the period-end hierarchy level frozen at the disclosure cut-off or restated when independent price verification completes after period end?
- Is the Level 3 sensitivity computed per position or only at fair value class level by product control?

### DP475 Tax Provision / Deferred Tax Asset

[Contract](silver/dp475_tax_provision_deferred_tax_asset.fluid.yaml) - silver - 13 columns before review, 16 after.

- Renamed key entity_id to canonical legal_entity_id: entity_id is owned by the AML Sanctions List (DP049), so any join would have resolved to sanctioned entities, not reporting entities.
- Added currency_code (fk Currency Master): every amount column lacked a currency, so provisions of a global tax footprint could not be added or translated safely.
- Replaced valuation_allowance (a US GAAP ASC 740 concept) with unrecognised_dta_amount, the IAS 12.24 notion of deferred tax assets not recognised.
- Added profit_before_tax_amount and deferred_tax_expense so the effective tax rate, the KPI the product exists for, can be computed; total tax expense is a derived metric.
- Added dta_from_tax_losses_amount (CRR Art. 36(1)(c) CET1 deduction input) and pillar_two_top_up_tax_amount (IAS 12.88A disclosure); dropped tax_authority_name and calculation_ts as filler.
- statutory_tax_rate_pct typed DECIMAL(9,6); jurisdiction_code regex widened to ISO 3166-2 subdivisions (US-NY, CH-ZH) because tax jurisdictions are not only countries.
- Declared DTA, DTL, unrecognised DTA and uncertain tax positions non-additive over reporting_date (balance sheet stocks); latency set to periodic, the real month-end provisioning cycle.
- provision_status FILED replaced by SIGNED_OFF and BOOKED: the provision is booked in the ledger and the tax return filed later; regs now ias-12, ifric-23, crr, oecd-pillar-two.

Open questions for the data owner:

- Are amounts in each entity's functional currency or translated to the group reporting currency at the period-end rate?
- Are profit and expense amounts year-to-date or discrete-period at each reporting_date, and are interim rows restated at year end?

### DP476 Transfer Pricing Margin

[Contract](silver/dp476_transfer_pricing_margin.fluid.yaml) - silver - 13 columns before review, 16 after.

- Removed bird from regs and added oecd-tpg: BIRD is the ECB reporting dictionary and has no bearing on transfer pricing, which the OECD Transfer Pricing Guidelines govern.
- Replaced the US-only COMPARABLE_PROFIT method with TNMM and used OECD method names (CUP, RESALE_PRICE, COST_PLUS, TNMM, PROFIT_SPLIT, OTHER) for an EU product.
- Added currency_code (fk to DP021): the draft summed cost and transfer price amounts with no currency, which makes cross-entity totals meaningless.
- Replaced margin_percentage (measure:avg with a malformed range) by tested_margin_pct as an attribute plus arm_length_range_low_pct and arm_length_range_high_pct.
- Added year_end_adjustment_amount so true-ups booked to bring margins into range are visible; dropped comparable_transaction_id, which only applies under CUP.
- Renamed source_jurisdiction and destination_jurisdiction to source_country_code and destination_country_code to match the canonical ISO 3166 key naming.
- Extended transaction_type with CASH_POOLING and GLOBAL_TRADING (OECD TPG Chapter X and global trading guidance) and renamed COST_SHARING to COST_CONTRIBUTION.
- Added four KPI metrics: total transfer price, total cost base, realised markup ratio and value of charges whose tested margin lies outside the arm's-length range.

Open questions for the data owner:

- Is the tested party always the supplying entity, or does it vary by transaction type (for example the borrower for intra-group loans)?
- Are amounts stated in the supplier's functional currency or a group reporting currency, and where is the FX rate sourced?

### DP477 FATCA / CRS Reporting File

[Contract](gold/dp477_fatca_crs_reporting_file.fluid.yaml) - gold - 13 columns before review, 16 after.

- Changed report_type to FATCA|CRS: FATCA (Form 8966 / FATCA XML) and CRS XML are separate schemas sent as separate messages, so one filing cannot be BOTH.
- Replaced reporting_institution_lei and its name with legal_entity_id (fk DP001) and reporting_fi_giin: FATCA identifies the FI by GIIN and neither schema carries an LEI.
- Added message_ref_id (MessageRefId, unique per sender) and message_type (NEW|CORRECTED|AMENDED|VOID|NIL) mirroring the FATCA DocTypeIndic and CRS MessageTypeIndic codes.
- total_accounts_count was tagged pii with count_distinct; it is a per-filing integer, so it is now measure:sum and confidential, and the duplicate account_holders count was dropped.
- Split total_amount_reported into total_account_balance_reported (year-end stock, non-additive across tax years) and total_payments_reported (flow for the year).
- Renamed reporting_currency to currency_code (fk DP021) and tax_authority_code to receiving_authority_country_code; tax_year became a dimension.
- Added rejected_records_count and filing_deadline_date so rejection-rate and late-filing KPIs are derivable; submission_confirmation_number dropped to stay within 16 columns.
- Added four KPI metrics: accounts submitted, rejected records, record rejection rate and accounts filed after the deadline.

Open questions for the data owner:

- Under a Model 1 IGA, is the FATCA file sent to the domestic tax authority or directly to IDES, and is that what receiving_authority_country_code records?
- Are corrected filings separate filing_id rows or versions of the original, and which row is authoritative for tax-year counts?

### DP478 Suspicious Activity Report (SAR)

[Contract](gold/dp478_suspicious_activity_report_sar.fluid.yaml) - gold - 14 columns before review, 16 after.

- filed_by_officer_id was an fk that no product owns; it is now a plain attribute (approving BSA officer), and legal_entity_id (fk DP001) identifies the filing institution.
- Replaced the invented SANCTIONS_EVASION value with the FinCEN SAR Part II categories (identification, cyber event, securities, mortgage fraud) so activity_category matches the form.
- Added case_id and initial_detection_date: the 30-day filing deadline in 31 CFR 1020.320(b)(3) runs from initial detection, which the draft could not evidence.
- Extended fiu_ack_status with ACCEPTED_WITH_WARNINGS, the third BSA E-Filing acknowledgement outcome, and gave fincen_bsa_id its 14-digit format rule.
- Dropped subject_reference: the case system reached through case_id already holds the subjects, and removing the pointer shrinks the tipping-off surface.
- currency_code is now an fk to DP021 and narrative_ref carries the encrypted sensitivity label; all other SAR fields stay restricted.
- Added four KPI metrics (amount reported, amount filed late, late-filing share, amount rejected) that exclude CORRECT_AMEND rows to avoid double counting restated amounts.

Open questions for the data owner:

- For continuing activity reports, is initial_detection_date the original detection or the start of the latest 90-day review period?
- Is the 5-year retention clock anchored to each report's filing_date or to the last filing in a continuing chain?

### DP479 Currency Transaction Report (CTR)

[Contract](gold/dp479_currency_transaction_report_ctr.fluid.yaml) - gold - 11 columns before review, 16 after.

- Split total_transaction_amount into cash_in_amount and cash_out_amount: Form 112 reports cash in (item 25) and cash out (item 27) separately; the USD 10,000 threshold applies per side, never netted.
- Added transaction_date as the time column and made filing_date optional: the 15-calendar-day BSA deadline runs from the transaction date and pending filings have no filing date yet.
- Added filing_lag_days (measure:avg) so timeliness against the 15-day deadline is measurable; filing_status enum aligned to BSA E-Filing acknowledgements (ACCEPTED_WITH_WARNINGS added).
- filing_type enum aligned to Form 112 item 1 (INITIAL, CORRECT_AMEND, BACKFILING) and prior_bsa_id added so amendment chains resolve to the prior report BSA Identifier.
- Renamed reporting_entity_id to legal_entity_id (fk DP001) and added branch_id (fk DP083) and customer_id (fk DP084) so filings can be attributed to filer, location and person.
- Dropped reporter_name (free-text employee PII with no analytic value) to stay within 16 columns; transaction_count kept as the additive count of aggregated transactions.
- Corrected purpose and ai: the SAR tipping-off prohibition does not apply to CTRs, so aggregate compliance MI is a permitted AI use (ai restricted) while person-level use stays barred.
- Latency set to daily (the aggregation runs per business day) and column sensitivities tiered: pii on customer_id, restricted on BSA identifiers and amounts, internal on codes and dates.

Open questions for the data owner:

- Are transactions of Phase I and Phase II exempt persons (FinCEN Form 110 DOEP) excluded upstream, or should exempt-person status be carried as a flag?
- For aggregated transactions with no identified person (Form 112 item 24e), is customer_id null or should a separate indicator be carried?

### DP480 DORA Incident Report

[Contract](gold/dp480_dora_incident_report.fluid.yaml) - gold - 11 columns before review, 16 after.

- Replaced the single filing_date with initial_notification_ts, intermediate_report_ts and final_report_ts: DORA Art 19 reporting is three-stage and each deadline needs its own timestamp.
- detection_date became detection_ts (TIMESTAMP) and classification_ts was added: the initial-notification clock runs in hours from classification as major and from awareness, not in days.
- Replaced incident_type (CIA triad with the non-DORA value AUTHENTICATION) and severity_level (not a DORA concept) with criteria_triggered listing the RTS 2024/1772 criteria met.
- Renamed financial_impact_amount to economic_impact_amount and customer_impact_count to clients_affected_count (DORA terms); added currency_code and service_downtime_minutes for the thresholds.
- Added legal_entity_id (fk DP001), regulator_id (fk DP006) and root_cause_category (template root-cause classes) so incidents attribute to the reporting entity, its authority and cause.
- Dropped impacted_systems (free text), root_cause_description_ref, remediation_status and remediation_completion_date; service_restored_ts and report_stage now carry lifecycle state.
- ai set to restricted with a stated boundary (aggregate incident and timeliness KPIs only) so resilience dashboards can use the product without exposing incident detail.

Open questions for the data owner:

- Does the product also hold incidents assessed as non-major, needed for the recurring-incident aggregation in RTS 2024/1772, or only incidents reported as major?
- Does each financial entity report to its own competent authority or does the parent report on a consolidated basis, and is regulator_id set accordingly?

### DP481 CSDR Article 9 Internalized Settlement

[Contract](gold/dp481_csdr_article_9_internalized_settlement.fluid.yaml) - gold - 12 columns before review, 16 after.

- Added transaction_type and client_type to the pk: the curated key was not unique once the CSDR breakdown dimensions were present, and the Art 9 report aggregates by those categories.
- Replaced settlement_volume, settlement_value_amount and average_settlement_price with total and failed instruction counts and values: Art 9 volume is instruction count and fails are mandated.
- transaction_type enum aligned to ITS 2017/393 (PURCHASE_SALE, COLLATERAL_MANAGEMENT, SECURITIES_LENDING, REPO, OTHER) and client_principal_indicator replaced by client_type PROFESSIONAL or RETAIL.
- Added instrument_type with the nine Art 9 instrument categories and issuer_csd_country_code, both mandated breakdowns missing from the draft.
- Dropped counterparty_type and settlement_method (not Art 9 breakdowns; internalised settlement is book-entry by definition) and made isin an attribute since no product owns isin as its key.
- Added lei (fk DP002), country_code (fk DP022) and regulator_id (fk DP006) so each reporting unit's report header and competent authority resolve; settlement_currency renamed currency_code.
- Added fail-rate metrics by volume and value and documented the Art 9 convention that totals include failed instructions in ai.instructions and the DQ rules.

Open questions for the data owner:

- Are transfers between the internaliser's own account and a client account counted as internalised settlement instructions, or only client-to-client transfers?
- Is total_value_amount converted to EUR daily at the ECB reference rate or at the quarter-end rate used in the submitted report?

### DP482 SEC Rule 605/606 Execution Quality

[Contract](gold/dp482_sec_rule_605_606_execution_quality.fluid.yaml) - gold - 12 columns before review, 16 after.

- Added order_type_code and order_size_bucket to the primary key: Rule 605 statistics are reported per security, order type and order size, so one row per symbol and month was not unique.
- Replaced the invented composite execution_quality_score and the TCA-only market_impact_bps with the actual Rule 605 statistics: covered, cancelled, executed, executed-away and price-improved shares.
- Replaced averaged effective and realized spreads in bps with share-weighted spread cost totals in USD, so averages re-aggregate correctly across symbols and categories via ratio metrics.
- Dropped reporting_venue_mic and order_destination_venue: a Rule 605 row belongs to one market center, and Rule 606 routing data is at venue by security-category grain, not per symbol.
- Replaced isin, which no product owns as a sole key, with instrument_id as a foreign key to the FIRD instrument base where the ISIN lives.
- Removed dodd-frank from regs (Rules 605 and 606 are Regulation NMS rules) and set latency to monthly to match the Rule 605 reporting period.
- Changed the order count from count_distinct to an additive sum measure covered_order_count, since the stored value is already a monthly count.
- Added price improvement rate, fill rate and share-weighted average effective and realized spread KPI metrics.

Open questions for the data owner:

- Should the Rule 606(a) quarterly routing and payment-for-order-flow disclosure (venue by security-category grain) be a separate product rather than folded in?
- Which order-size categories apply, legacy share buckets or the 2024 amended Rule 605 notional buckets, and from which report month?

### DP483 FINRA TRACE Reporting

[Contract](gold/dp483_finra_trace_reporting.fluid.yaml) - gold - 12 columns before review, 16 after.

- Renamed execution_quantity to par_value_quantity DECIMAL(24,6): TRACE reports the total par value in dollars, not a count of bonds.
- execution_price changed from measure:avg to attr because prices are not additive; trade_value_usd added so VWAP is derived as value over par.
- Replaced trade_status with report_type (NEW|CANCEL|CORRECTION|REVERSAL) and submission_status (ACCEPTED|REJECTED|PENDING), which TRACE treats separately.
- Removed the fk role from cusip and dropped isin: no product owns either key; cusip kept as an attribute and instrument_id added as fk to the instrument base.
- Replaced buyer_type and seller_type with the TRACE elements side, reporting_capacity (PRINCIPAL|AGENT) and contra_party_type (CUSTOMER|DEALER|AFFILIATE).
- Dropped trade_currency: TRACE-eligible securities are US-dollar denominated under FINRA Rule 6710, so amounts carry a _usd suffix instead.
- Added trace_sub_product and late_report_flag so Rule 6730 timeliness KPIs can be cut by product type.
- Rewrote purpose to name the permitted AI use (pre-validation and late-report triage) and its boundary.

Open questions for the data owner:

- Is late_report_flag computed on the 15-minute Rule 6730 window or on FINRA's shortened deadline and its manual-trade exemptions?
- Does the firm report under more than one MPID, and if so should reporting_party_mpid be added as a dimension?

### DP484 Consolidated Audit Trail (CAT)

[Contract](gold/dp484_consolidated_audit_trail_cat.fluid.yaml) - gold - 12 columns before review, 16 after.

- Changed the grain from one row per order to one row per CAT reportable event: event_sequence added to the pk and event_timestamp made the time column, because CAT reports events, not orders.
- Redefined order_timestamp as the CAT orderKeyDate, which together with order_id forms the CAT order key that links every event of an order.
- Dropped customer_id, clearing_firm_id and symbol: none is a CAT event field or an owned key; added firm_designated_id (the CAT FDID) and kept instrument_id as the fk.
- Replaced the order_type values with the CAT list MKT|LMT and side with the CAT codes B|SL|SS|SX; VWAP, TWAP and PEGGED are handling instructions, not order types.
- limit_price measure:avg became the attribute price and execution_count became event-level quantity, because prices are not additive and counts belong in metrics.
- Added event_type, firm_roe_id, submission_status, late_report_flag and destination so lifecycle linkage, CAT feedback and timeliness KPIs are derivable.
- Replaced regs reg-sho and dodd-frank with reg-nms and sec-rule-613, the rules that actually mandate CAT reporting.
- Rewrote purpose to name the permitted AI use (pre-submission validation and repair triage) and its boundary.

Open questions for the data owner:

- Are listed-option order events carried here with OSI option symbols, or only NMS and OTC equity events?
- Is late_report_flag evaluated against the 8:00 a.m. ET T+1 initial deadline only, or also the T+3 repair deadline for rejected records?

### DP485 Basel III Endpoint Output

[Contract](gold/dp485_basel_iii_endpoint_output.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced the four stored measure:avg ratio columns by own-funds and exposure amounts plus ratio metrics, because averaging capital ratios across entities is meaningless.
- Dropped liquidity_coverage_ratio_pct and net_stable_funding_ratio_pct: LCR and NSFR are liquidity ratios owned by DP366 and DP367, not capital ratios.
- Added tier1_capital_amount, total_capital_amount and leverage_exposure_amount so Tier 1, total capital and leverage ratios are derivable from numerator and denominator.
- Added currency_code as a foreign key because the capital amounts carried no currency and must not be added across currencies.
- Added pillar2_requirement_pct, combined_buffer_requirement_pct, mda_trigger_pct and leverage_ratio_requirement_pct so headroom to requirements can be computed as in template EU KM1.
- Added lei as a foreign key to DP002 to tie the internal reporting perimeter to the public identifier used in COREP and Pillar 3.
- Added sign_off_ts for BCBS 239 accountability of the approved figures and added crr to regs because the jurisdiction is EU.
- Declared every amount non-additive across dates (stocks) and narrowed the purpose to one permitted AI use with an explicit boundary.

Open questions for the data owner:

- Does reporting_entity_id already distinguish SOLO from CONSOLIDATED perimeters of one legal entity, or must consolidation_scope join the key?
- Are figures held on the CRR3 transitional (phased-in) basis only, or must a fully-loaded row set also be kept for EU KM1 and investor disclosure?

### DP486 Pillar 3 Disclosures

[Contract](gold/dp486_pillar_3_disclosures.fluid.yaml) - gold - 12 columns before review, 16 after.

- Removed DRAFT from publication_status: unpublished capital figures are inside information under MAR and cannot sit in a public, ai-open product; added RESTATED.
- Replaced the four measure:avg ratio columns by the disclosed own-funds, RWA and leverage exposure amounts plus ratio metrics, since averaging ratios across entities is meaningless.
- Added currency_code (fk) for the amounts, lei (fk to DP002) as the public institution identifier, and reference_date to separate the period end from the publication date.
- Added QUARTERLY to disclosure_type because large institutions must disclose the key metrics template quarterly under CRR Art. 433a.
- Added overall_capital_requirement_pct, liquidity_coverage_ratio_pct and net_stable_funding_ratio_pct to complete the EU KM1 key metrics set.
- Dropped risk_exposure_summary, remuneration_disclosure and report_version: free-text blobs are not queryable and restatements are identified by publication_status and disclosure_date.
- Added crr to regs because CRR Part Eight is the EU legal basis for Pillar 3, and declared all amounts non-additive across dates.

Open questions for the data owner:

- Which entities are large institutions under CRR Art. 433a (quarterly KM1) versus small and non-complex (annual only), so the completeness rule can be scoped?
- Should the 12-month average HQLA and net cash outflow amounts behind the disclosed LCR be added so the ratio can be recomputed rather than stored?

### DP487 ESG SFDR Principal Adverse Impacts

[Contract](gold/dp487_esg_sfdr_principal_adverse_impacts.fluid.yaml) - gold - 11 columns before review, 15 after.

- Added pai_indicator_code to pk: with one metric_value per indicator the input key (fund_id, reference_date) did not identify a row.
- Replaced the 14-value PAI enum by a regex code covering all Annex I tables and sub-metrics, since Table 1 alone has 18 mandatory indicators and GHG has scope splits.
- Replaced measurement_unit values USD and RATIO by the Annex I units (tCO2e, tCO2e per EUR million invested, revenue or GDP, GWh per EUR million revenue, tonnes, percent, count).
- Dropped compliance_flag, reporting_standard and last_validated_date: SFDR sets no PAI thresholds, the RTS version is constant, and regulators do not validate PAI values.
- Added investments_value, covered_investment_amount, estimated_investment_amount and currency_code so the coverage and estimation shares required by RTS Art. 7(2) are ratio metrics.
- Added sfdr_classification, value_status and explanation_text, renamed source_system_id to esg_data_provider, and redefined benchmark_value as the designated reference benchmark value.
- Removed gdpr from regs (no personal data), set fresh to P92D to match the quarter-end observations of RTS Art. 6(3), and made metric_value an avg (never sum) measure.

Open questions for the data owner:

- Should indicator definitions be versioned now, ahead of the SFDR RTS review (ESAs final report JC 2023 55) that redefines several Table 1 metrics?
- Is the entity-level PAI statement (all FMP investments) to be held here under a pseudo fund_id, or derived from holdings to avoid double counting fund-of-funds?

### DP488 EU Taxonomy Alignment Score

[Contract](silver/dp488_eu_taxonomy_alignment_score.fluid.yaml) - silver - 11 columns before review, 16 after.

- Removed alignment_category, environmental_objective and taxonomy_activity_code: they describe activity-level rows and cannot take one value on a fund-level row keyed by fund_id and reference_date.
- Replaced the stored taxonomy_alignment_pct (measure:avg) with aligned amounts on the turnover, CapEx and OpEx bases plus ratio metrics; percentages must never be averaged across funds.
- Dropped calculation_methodology: NAV is not a Taxonomy KPI basis; the SFDR RTS uses turnover as the default KPI with CapEx and OpEx shown alongside, now held in separate columns.
- Renamed total_aum_currency to total_investments_amount (the RTS denominator); added eligible_investments_amount, transitional and enabling splits and sovereign_exposure_amount for the Annex IV graphs.
- Added legal_entity_id (management company) and sfdr_product_category so funds roll up to the Article 8 Taxonomy KPI and the disclosure obligation of each product is known.
- Replaced validated_by_auditor with assurance_type (auditor assurance, third-party review, none), the distinction the SFDR RTS requires to be disclosed.
- Added estimated_data_amount and disclosure_status to show reliance on estimates and to separate draft from published figures.
- Declared every amount a period-end stock (non-additive across reference dates) and restated the purpose with one concrete AI use and its boundary.

Open questions for the data owner:

- Is a lower-grain product (fund x environmental objective x activity) required for the Annex IV objective breakdown, or is the fund-level KPI sufficient?
- Which data vendor supplies investee taxonomy KPIs, and how are vendor estimates distinguished from investee-reported values in estimated_data_amount?

### DP489 Corporate Sustainability Rep (CSRD)

[Contract](gold/dp489_corporate_sustainability_rep_csrd.fluid.yaml) - gold - 12 columns before review, 16 after.

- Added datapoint_code to the primary key: the spec holds one metric per row, so reporting_entity_id and reporting_period alone could not identify a row of a multi-datapoint statement.
- Replaced csrd_section_code (a TCFD-style enum with an invented IMPLEMENTATION value) and free-text disclosure_topic by esrs_standard_code and disclosure_requirement_code with ESRS code patterns.
- Added datapoint_type, reporting_status and period_start_date so narrative, omitted (not material or phased-in) and period-flow datapoints are distinguishable from reported values.
- Made prior_period_value a measure (ESRS 1 requires comparatives) and dropped baseline_year_value, which ESRS carries as its own target datapoints under MDR-T and E1-4.
- Added lei as a foreign key to the LEI directory because ESAP and ESEF filings identify the reporting entity by LEI.
- Removed gdpr from regs (workforce metrics are aggregates, no personal data) and added eu-taxonomy, since the Article 8 KPIs form part of the sustainability statement.
- Set freshness to one year (the CSRD statement is annual) and gave assurance_level an enum of the CSRD assurance levels (limited, reasonable, none).
- Declared metric values non-additive across periods and restated the purpose with one concrete AI use and boundary.

Open questions for the data owner:

- Should datapoint_code carry the EFRAG datapoint list ID or the ESRS XBRL element name used for ESAP tagging?
- Which subsidiaries publish their own statement and which rely on the consolidated statement exemption of the parent?

### DP490 Central Bank Reserve Requirement

[Contract](silver/dp490_central_bank_reserve_requirement.fluid.yaml) - silver - 10 columns before review, 16 after.

- Corrected reporting_entity_id: it is the credit institution subject to minimum reserves, not a central bank identifier; the NCB holding the reserve account is now the bic foreign key.
- Dropped reserve_type (INTRADAY and BUFFER are not reserve requirement types, and a type dimension broke the entity-plus-date key); required, held and excess are separate figures.
- Removed the stored reserve_compliance_ratio (measure:avg) and excess_shortfall_amount; both are now metrics derived from the held, average and required amounts.
- Added maintenance period start and end dates, days in period, days elapsed and cumulative_average_balance_amount, because Eurosystem compliance is judged on the period average, not a daily balance.
- Added reserve_ratio_pct, lump_sum_allowance_amount and reserve_base_reference_date so the required amount can be recomputed and traced to the BSI balance sheet month it came from.
- Removed crd-iv from regs: minimum reserves are governed by Regulation (EU) 2021/378 (ECB/2021/1) under the ESCB Statute, not by CRD IV.
- Replaced averaging_period_flag (always true in the Eurosystem) with compliance_status and set freshness to one day for the daily end-of-day balance.
- Declared all balances and requirements non-additive across dates and restated the purpose with one concrete AI use and boundary.

Open questions for the data owner:

- Are any subsidiaries' reserves held indirectly through an intermediary under ECB/2021/1, and if so which entity carries the requirement?
- Is the reserve base taken from the submitted BSI return or from the ledger, and how are BSI revisions reflected after the period starts?

### DP491 Asset Encumbrance Haircut Matrix

[Contract](bronze/dp491_asset_encumbrance_haircut_matrix.fluid.yaml) - bronze - 10 columns before review, 14 after.

- Added source_central_bank, coupon_type and currency_code to the pk: rows for different central banks, coupon types and denomination currencies otherwise collide on the same key.
- Replaced the maturity buckets with the Eurosystem residual-maturity buckets (0-1Y to >10Y plus ANY); the draft's 1-3M and 3-12M split matches no central bank haircut schedule.
- Widened asset_class_code to the Eurosystem haircut categories in business language and added ecb_haircut_category and credit_quality_step, the axes the ECB tables are actually keyed on.
- Replaced crisis_haircut_multiplier and liquidity_adjustment_floor with an explicit stressed_haircut_pct; a unitless multiplier and a floor cannot be applied consistently.
- Added is_eligible and source_document_ref so ineligible cells and the legal source of each haircut are explicit and auditable.
- Set the central bank haircut sensitivity to none because central banks publish their schedules; only the internal stressed haircut stays confidential.
- Retention raised to P10Y and eba added to regs: the matrix evidences asset-encumbrance contingent-stress and ILAAP submissions.
- Declared haircuts non-additive across effective dates and defined lendable-value and stress-uplift KPI metrics.

Open questions for the data owner:

- Are Federal Reserve margins (duration buckets 0-5Y, 5-10Y, >10Y; internal vs external pricing) expanded onto the Eurosystem buckets or stored on native buckets?
- Which framework owns stressed_haircut_pct (ILAAP stress test, AE contingent-encumbrance scenario, or both) and who approves changes to it?

### DP492 BIRD SMCube Output

[Contract](gold/dp492_bird_smcube_output.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced pk column dimension_code with cube_id and combination_id: a cube cell is identified by the full dimension-member tuple, not by one dimension code and value.
- Renamed dimension_value to a dimension_members JSON map carrying every variable=member pair of the cell, and added framework_code for the SMCube framework.
- Renamed the ownerless fk lineage_batch_id to rule_execution_id pointing at the BIRD Transformation Rule Log (DP436).
- Replaced measure_unit with measure_type, which decides additivity: only AMOUNT and COUNT observations may be summed, rates and percentages never.
- Renamed data_quality_flag to obs_status (SDMX observation status) and added validation_status so that only PASSED cells are submitted.
- Replaced mapping_version with bird_release; the internal mapping version is reachable through the rule execution.
- Added source_record_count for sum-of-parts reconciliation to the input layer and made currency_code optional for non-monetary observations.
- Declared measure_value non-additive across reference dates, added ecb and anacredit to regs, and defined total, record and validation-failure-rate metrics.

Open questions for the data owner:

- Are granular AnaCredit cubes (one cell per instrument) stored here alongside aggregated IReF cubes, or only the aggregated output layer?
- Which BIRD release and IReF version are in scope for the first delivery, and who signs off validation_status waivers?

### DP493 ISDA CDM JSON Serialization

[Contract](bronze/dp493_isda_cdm_json_serialization.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Renamed booking_entity_id to the canonical legal_entity_id (FIBO Legal Entity Master) because no product owns booking_entity_id.
- Added uti and upi as foreign keys to the UTI and UPI masters: the DRR engine cannot build an EMIR Refit report without them.
- Replaced the invented trade_status list with the CDM PositionStatusEnum (position_status) and ClosedStateEnum (closed_state).
- Added action_type (CDM ActionEnum New, Correct, Cancel) and event_id, and re-based event_type on CDM business-event intents and qualifiers.
- Renamed product_type to asset_class, notional_currency to currency_code and schema_version to cdm_version; dropped trace_id as filler.
- Declared notional non-additive across events of one trade (latest state only) and added total, open and open-share notional metrics.
- Purpose now names the DRR use and bars training on or disclosing counterparty positions; DQ rules require payload validity and UTI and UPI presence.

Open questions for the data owner:

- Is the payload a CDM WorkflowStep or a DRR ReportableEvent (workflow step plus reportableInformation), and who populates reportableInformation?
- Do any counterparties include natural persons (EMIR client codes), which would make the payload pii and force ai to restricted?

### DP494 Rosetta DSL Code Generator Log

[Contract](bronze/dp494_rosetta_dsl_code_generator_log.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced target_standard (BIRD, FINREP, AnaCredit are not DRR targets) with reporting_regime holding the DRR regimes actually covered: CFTC, EMIR Refit, UK EMIR, ASIC, MAS, JFSA, HKMA, CSA.
- Removed XML from target_language (not a code-generator output) and listed the real Rune generators: Java, Python, TypeScript, Scala, Kotlin, C#, Go, DAML.
- Split source_model_version into model_namespace, model_version (semver) and source_model_commit_sha so a generated code commit can be traced to an exact model revision.
- Added dsl_version: the Rune DSL compiler version determines the generated code and is needed to reproduce a build.
- Free-text transformation_step became pipeline_stage with an enum of pipeline stages; validation_check enum aligned to Rune checks (syntax, semantic, condition, expectation, compilation).
- execution_time_ms changed from avg to sum: step durations are flows that add up to the job duration; added error_count as an additive measure and three KPI metrics.
- regs: iso-20022 removed (a build log is not ISO 20022 data) and dora added for ICT change-management evidence; retention raised from P90D to P7Y so the audit trail outlives the reports it evidences.
- Added regex rules for commit SHAs and version strings; enum columns marked sensitivity none.

Open questions for the data owner:

- Are log rows emitted for every step including PASSED ones, or only when findings exist? The total time metric assumes every step is logged.
- For multi-regime builds, which team owns the mapping from Rune namespace to reporting_regime, and is it applied before or after the log is written?

### DP495 DPDS Sub-Specification: DSAPI

[Contract](bronze/dp495_dpds_sub_specification_dsapi.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed the REST-only attributes http_method, rate_limit_per_minute, pagination_supported and response_format: a DPDS Datastore API describes a datastore service, not an HTTP endpoint.
- Replaced endpoint_url with the DSAPI service and schema objects (platform, database_name, schema_name, access_protocol), which is what a tabular consumer needs in order to connect.
- Added port_name and port_type so the API is tied to the DPDS interface component (outputPorts, inputPorts) it is declared on; product_id alone does not identify a port.
- Added datastoreapi_version, the version of the Datastore API Specification the document conforms to, kept separate from the API contract version.
- Added contract_id as an fk to the Data Contract SLA Definition (DP412), the DPDS contracts object that governs the port SLA and terms.
- Added table_count as a snapshot measure (nonadd over effective_from_date) with two KPI metrics for tables exposed by active and deprecated versions.
- Authentication enum aligned to datastore access patterns (OAuth2, mTLS, Kerberos, IAM role, key pair); DRAFT added to the lifecycle states; version given a semver regex.
- Added the unique key (product_id, port_name, version) and a purpose that states the agent use and its boundary (connection metadata only, never credentials).

Open questions for the data owner:

- Are development and test service endpoints in scope, or only the production service? The model records one environment per API version.
- Is table_count derived automatically from schema.tables by the descriptor pipeline, or maintained by hand?

### DP496 DPDS Sub-Specification: SAS

[Contract](bronze/dp496_dpds_sub_specification_sas.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Replaced ISDA_SIMM in semantic_namespace (a margin model, not an ontology) with ISO_20022 and BIRD; FIBO, BIAN, CDM and CUSTOM kept.
- Added table_name: product_id plus column name does not identify a physical column when a product port exposes several tables.
- Added term_id (Metadata Registry DP034) and cde_id (CDE Inventory DP360) as fks so annotations link to the governed glossary and the BCBS 239 CDE register.
- Added key_role and sensitivity_classification, the annotations a catalogue and an OSI export actually need; dropped cardinality, which has no meaning for a single column.
- quality_score renamed mapping_confidence (it measures mapping confidence, not data quality) and kept as measure:avg because a score must never be summed.
- Removed lineage_source_product and validation_rule_count: lineage is owned by the Source-to-Target Lineage Map (DP359) and rule counts by the data quality products.
- Added mapping_method and approval_status so consumers can restrict themselves to APPROVED annotations; time column changed from last_validated_date to effective_from_date.
- regs: bcbs-239 added (Principle 2 integrated data taxonomy); unique key on product, table, column, namespace and effective date added.

Open questions for the data owner:

- Can one column carry several annotations in the same namespace (e.g. two FIBO classes), or is one element per namespace enforced?
- Who approves ML_SUGGESTED annotations, and is the approver recorded elsewhere? This table holds no approver to avoid personal data.

### DP497 DPDS AsyncAPI Specification

[Contract](bronze/dp497_dpds_asyncapi_specification.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed iso-20022 from regs: an AsyncAPI channel catalogue carries no ISO 20022 message content; only DORA ICT-asset and information-flow documentation applies.
- Clarified version as the AsyncAPI document info.version (semver regex) and added asyncapi_spec_version so 2.x and 3.0 documents can be parsed correctly.
- Renamed topic_or_subject to channel_address (the AsyncAPI 3 channel address) and added port_type using the DPDS interface port classes.
- Replaced free-text message_schema_ref with schema_id and schema_version referencing DP375, plus a schema_format dimension, so payload contracts resolve to the registry.
- Replaced the boolean schema_evolution_breaking with compatibility_mode using the registry compatibility levels; added security_scheme from the AsyncAPI scheme types.
- Dropped consumer_group_pattern (Kafka-only, optional, low value) to stay within 16 columns and gave retention_days a bounded range.
- Renamed throughput_events_per_sec to expected_events_per_sec as an additive capacity measure, non-additive across versions (latest wins), with two throughput KPIs.
- Rewrote purpose to state the permitted AI use (discovery and binding help) and its boundary (no payloads, credentials or broker secrets).

Open questions for the data owner:

- Is version the AsyncAPI info.version or the DPDS descriptor version, and must it bump when only the pinned schema_version changes?
- Are discovery, observability and control ports catalogued here, or only input and output data ports?

### DP498 OPA Rego Decision Input

[Contract](bronze/dp498_opa_rego_decision_input.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Set principal_id to pii and ai to restricted: USER principals are employees, so the log is personal data under GDPR and must not be open to AI profiling.
- Renamed resource_product_id to product_id (fk to DP510) so each decision resolves to a product in the mesh index; port-level detail stays in input_document.
- Added decision_id (fk to DP372) and policy_version_id (fk to DP373) so every input joins to its logged decision and to the Rego bundle revision applied.
- Replaced the vague context_tags with the raw input_document JSON and a base64 SHA-256 input_hash, giving DORA-grade tamper evidence for the audit trail.
- Aligned decision_outcome to the XACML 3.0 decision values PERMIT, DENY, INDETERMINATE and NOT_APPLICABLE; AUDIT is an obligation, not a decision.
- Added policy_path (Rego package queried), purpose_of_use (GDPR purpose limitation) and calling_application_id (the enforcement point) as dimensions.
- Renamed evaluated_ms to rego_eval_time_ns after the OPA metric timer_rego_query_eval_ns and added a decision_count measure so denial volumes and deny rate are derivable.
- Rewrote purpose to name the permitted AI use (pattern summaries by product and outcome) and its boundary (no profiling of principals, no training).

Open questions for the data owner:

- Is input_document stored verbatim or with OPA decision-log masking applied, and is input_hash computed before or after masking?
- Does the P1Y retention extend when a decision is cited in an incident or audit finding, and who owns that legal hold?

### DP499 Smart Contract State (Tokenovate)

[Contract](silver/dp499_smart_contract_state_tokenovate.fluid.yaml) - silver - 11 columns before review, 16 after.

- Changed previous_rate and new_rate from measure:avg to a single reset_rate attribute: averaging contract rates across resets is meaningless, and the prior rate is the previous reset row.
- Replaced asset_id, a key no product owns, with token_address and chain_identifier referencing the Tokenized Asset Master (DP046).
- Added reset_id, the CDM Smart Contract Reset key (DP245), to the primary key so two concurrent resets of one contract cannot collide at the same checkpoint.
- Added legal_entity_id, notional_amount, settlement_date and transaction_hash (fk to DP353) so amounts can be netted, explained and reconciled to the ledger.
- Declared notional_amount and settlement_amount non-additive across checkpoints (latest per contract and reset) with a signed convention from the legal entity's view.
- Renamed settlement_currency to the canonical currency_code (fk to DP021) and interest_rate_reset_date to reset_date after the CDM resetDate attribute.
- Added four KPIs (settled, pending and failed amounts, implied period rate) and DQ rules for accrual sanity and on-chain transaction hash completeness.
- Rewrote purpose to name the permitted AI use (explaining stage, delays and failures) and its boundary (no initiating or approving on-chain transactions).

Open questions for the data owner:

- Can two resets of one contract be open at once (for example two legs), and if so does reset_id alone separate them or is a leg identifier needed?
- Which day count fraction and spread apply per contract, and should they be carried here or resolved from the instrument master?

### DP500 VRP Consent Lifecycle Hash

[Contract](bronze/dp500_vrp_consent_lifecycle_hash.fluid.yaml) - bronze - 11 columns before review, 16 after.

- Replaced the AML tipping-off rationale in purpose, which has nothing to do with VRP consents, with a concrete permitted AI use (hash verification) and its boundary.
- Renamed psu_id to the owned key customer_id (refs DP084) and reclassified to class confidential, ai restricted: the record holds personal data but no secret, biometric or SAR.
- Dropped vrp_max_frequency_day: the Open Banking VRP ControlParameters define no per-day frequency cap, and its range rule was malformed.
- Aligned the caps to OB ControlParameters: max_individual_amount, periodic_limit_amount with period_type and period_alignment, valid_from_ts and valid_to_ts, plus currency_code.
- Made event_ts the time column and added lifecycle_event_type so each row is one anchored lifecycle event; revocation_timestamp became the REVOKED event.
- Added vrp_type and previous_hash_value so the per-consent hash chain is verifiable; hash_value is a digest, not encrypted data, so its sensitivity was corrected.
- Declared both caps non-additive across time, added three KPI metrics, removed fapi from regs (an API security profile, not a data regulation) and added gdpr.

Open questions for the data owner:

- Which canonical serialisation (field order, encoding, salt or nonce) feeds the digest, and is it versioned so historic hashes stay verifiable?
- Are commercial (VRPType Other) consents anchored as well as CMA9 sweeping consents, and does the ledger sit inside the bank or with a third party?

### DP501 Legacy Core Banking Extract

[Contract](bronze/dp501_legacy_core_banking_extract.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Made the grain explicit: extract_id is the feed code and batch_date the business date, with attempt_number to detect reruns that supersede an earlier file.
- Added rejected_record_count and control_total_amount so the warehouse can reconcile each file to source and to the GL, as BCBS 239 expects.
- Added schema_id (fk to the Schema Registry, DP375) and extract_completed_ts so loaders can apply the right layout and measure transfer latency.
- Renamed source_system_name to source_system_code, dropped the vague PARTIAL extract type, added PENDING to validation_status and OPENPGP to encryption_algorithm.
- Dropped retention_until_date as derivable from batch_date and the contract retention; added bcbs-239 to regs and four volume and reject-rate KPI metrics.
- Rewrote purpose with a concrete permitted AI use (count reconciliation and lateness alerts) and its boundary (no access to the payload).
- file_hash_sha256 stated as a base64 digest with a validating regex; record_count and file_size_bytes made mandatory because they are the control totals.

Open questions for the data owner:

- Is extract_id a stable feed code (one per record type) or a per-run identifier? The pk with batch_date only holds for the former.
- Which monetary field feeds control_total_amount per feed, and is it reconciled to the GL balance (DP470) after each load?

### DP502 Target2 RTGS ISO Output

[Contract](bronze/dp502_target2_rtgs_iso_output.fluid.yaml) - bronze - 12 columns before review, 15 after.

- Replaced the invented settlement_method (RTGS|NET|PERIODIC): T2 settles every payment gross in real time; DEFERRED priority replaced by the T2 classes URGENT|HIGH|NORMAL.
- transaction_status now uses ISO 20022 ExternalPaymentTransactionStatus codes (RCVD|PDNG|ACSP|ACSC|RJCT|CANC) and gained status_reason_code for rejections.
- Redefined sequence_number as the lifecycle event ordinal per message; T2 is gross settlement, so a settlement batch sequence did not exist.
- Removed pacs.002 from msg_type_code (it is the inbound status reply, now an event) and added pacs.010 and camt.050, which the hub also sends to T2.
- Added uetr, rtgs_account_id and end_to_end_id so payments can be traced end to end and reconciled to the RTGS liquidity position (DP190).
- Renamed settlement_amount, settlement_currency, value_date and the agent BICs to ISO 20022 element names; the BICs stay validated attrs since no product owns them by that name.
- Removed sepa from regs (T2 is not a SEPA scheme), added the ECB TARGET Guideline and the Settlement Finality Directive, and defined four value and rejection-rate KPIs.

Open questions for the data owner:

- Do pacs.004 returns and camt.056 recalls create a new msg_id or new events on the original message's msg_id?
- Does the hub originate pacs.010 direct debits and camt.050 liquidity transfers to T2, or only pacs.008 and pacs.009 credit transfers?

### DP503 CHAPS RTGS ISO Output

[Contract](bronze/dp503_chaps_rtgs_iso_output.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Replaced participant_bic, which no product owns and is ambiguous, with creditor_agent_bic, the receiving direct participant from CdtrAgt, kept as a dimension.
- Corrected debtor_name and creditor_name: Dbtr/Nm and Cdtr/Nm are the debited customer and the beneficiary, not the sending and receiving institutions.
- Added uetr, mandatory in CHAPS ISO 20022, as a foreign key to the UETR master, and message_type to separate pacs.008, pacs.009 and pacs.004 traffic.
- Replaced priority_level (DEFERRED is not a Priority2Code value) and the fictitious nanosecond processing_ts_ns with status_reason_code and settlement_ts taken from pacs.002.
- Recoded settlement_status to ISO 20022 TxSts values RCVD, PDNG, ACSC, RJCT, CANC and made it nullable until the RTGS status report arrives.
- Added currency_code (fixed GBP) so the feed unions with other RTGS outputs, and purpose_code as a foreign key to the Purpose Code Directory.
- Defined four metrics (submitted, settled and rejected sterling value, settlement rate by value) and made debtor and creditor names optional for pacs.009.
- Restated purpose to name the permitted AI use (summarising rejects and queued instructions for operations) and its boundary.

Open questions for the data owner:

- Does the stream carry pacs.009 COV cover payments and pacs.004 returns generated by the hub, or only pacs.008 customer payments?
- Is settlement_status updated in place from the pacs.002, or does each status change emit a new row, which would break the msg_id and instr_id grain?

### DP504 Repo Trade Execution State

[Contract](bronze/dp504_repo_trade_execution_state.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed emir from regs: repurchase agreements are securities financing transactions reported under SFTR, not derivatives under EMIR.
- Dropped the range 0.. rule on repo_rate_pct: repo rates are regularly negative for specials and in negative-rate currencies; the rate stays an attribute, never summed.
- Renamed booking_legal_entity_id to the owned key legal_entity_id and venue_code to venue_mic, both now foreign keys to their reference masters.
- Replaced counterparty_lei (no owning product) with counterparty_id to the Counterparty Master and added ccp_id, because most electronic repo is novated to a CCP.
- Removed SETTLED and FAILED from trade_status and dropped settlement_instruction_id: settlement state belongs to sese.024; execution state ends at matching and booking.
- Added direction, currency_code, value_date, haircut_pct and collateral_type (SFTR SPEC or GENE), and made collateral_isin optional for general collateral trades.
- Dropped credit_risk_flag: the pre-trade credit check is a separate control and a failed check surfaces as trade_status REJECTED.
- Added executed, matched and cancelled-or-rejected principal metrics with a match rate by value; purpose now names the permitted AI use and its boundary.

Open questions for the data owner:

- Is trade_id assigned at RFQ inception by the hub, or only at execution by the venue, leaving RFQ_SENT and QUOTED rows without a stable key?
- After novation, is counterparty_id kept as the original executing counterparty or overwritten with the CCP, and how is the anonymous order-book case shown?

### DP505 Securities Finance Benchmark Cost

[Contract](silver/dp505_securities_finance_benchmark_cost.fluid.yaml) - silver - 12 columns before review, 16 after.

- Removed iso-20022 from regs: a vendor benchmark of repo and lending rates is licensed market data, not ISO 20022 messaging, and no regulation governs it directly.
- Dropped the range 0.. rule on all rate columns: repo rates are negative in negative-rate currencies and for deeply special collateral.
- Replaced sec_lending_bid_pct and sec_lending_ask_pct, which vendors do not quote, with sec_lending_fee_bps (volume-weighted fee), on_loan_value and lendable_value.
- Replaced the vague market_volume (units, unstated market) with repo_volume in currency_code and added currency_code as a foreign key to the Currency Master.
- Added repo_tenor_label because a repo rate is meaningless without its term, and asset_class so equities and bonds form separate peer groups; days_to_maturity redefined as residual maturity.
- Added gc_rate_pct from the GC Rate product so the specialness spread is derivable; on_loan_value and lendable_value declared non-additive over benchmark_date.
- Defined metrics avg_special_rate, avg_gc_rate, specialness_spread_bps and lending_utilisation; source_data_provider made a dimension; update_ts dropped as platform metadata.
- Purpose restated to name the permitted AI use (indicative rates for trader review) and its boundaries: no autonomous rate-setting and no vendor data redistribution.

Open questions for the data owner:

- Does the vendor supply more than one provider or repo tenor per ISIN and date? If so, provider or tenor must join the key.
- What does the vendor licence permit: desk-internal use only, or may benchmark values appear in client pricing and AI-generated outputs?

### DP506 Triparty Exposure Gap

[Contract](silver/dp506_triparty_exposure_gap.fluid.yaml) - silver - 12 columns before review, 16 after.

- Added legal_entity_id to the key: uncollateralised exposure is borne by a specific bank entity, so aggregating a counterparty across entities is not meaningful.
- Corrected counterparty_id: it is the repo, lending or CCP counterparty being collateralised, not the triparty agent.
- Redefined settlement_cycle as intraday monitoring cycles (OVERNIGHT to EOD); the T0/T1/T2 values mixed settlement-date offsets with a time-of-day cut.
- Replaced notional_exposure with required_collateral_value and added allocated_collateral_value so the gap is computable and reconcilable to the triparty agent.
- Added currency_code (fk to the Currency Master) because the amounts were stored without a currency.
- Replaced free-text resolution_action with a gap_status enum and added gap_cause so settlement-timing gaps can be separated from true shortfalls.
- Renamed affected_securities_count to pending_delivery_count and made counts non-null; gap_duration_minutes is now a max measure rather than an attribute.
- Declared all value and pending-count measures non-additive across time, added four KPI metrics and set retention to P7Y for audit evidence.

Open questions for the data owner:

- Should the grain be per triparty arrangement rather than per counterparty when one counterparty is served through two triparty agents?
- Which FX rate and observation time convert multi-currency arrangements into currency_code at intraday cycles?

### DP507 Model Governance Policy Map

[Contract](silver/dp507_model_governance_policy_map.fluid.yaml) - silver - 12 columns before review, 16 after.

- Raised class to confidential and ai to controlled: compliance statuses, open findings and evidence references reveal regulatory exposure and are not for open AI use.
- Replaced compliance_owner (a person name, potential PII) with org_unit_id, an fk to the Organization Direction Master.
- Replaced governance_file_id, an fk that no product owns, with evidence_document_ref (attr) and added open_finding_count as the measure auditors track.
- Renamed validation_status to compliance_status with assessment outcomes; the model's own validation state lives in the Model Risk Validation Score.
- Renamed last_backtest_date to last_assessment_date (the description said validation, the name said backtest) and added next_review_date.
- Added provision_title, model_materiality_tier and an approval_authority enum; rebuilt the framework enum around EU rules (CRR, CRD, IFRS, EMIR, MiFID II, DORA, EU AI Act).
- Set regs to crr, eu-ai-act and bcbs-239: ifrs-9 and dora govern some mapped models, not this map itself; added a regex for regulation_code.
- Added two KPI metrics on open findings and a filter convention (effective_to_date IS NULL) for the active map.

Open questions for the data owner:

- Is regulation_code maintained as a controlled provision list by Compliance, or free-typed per mapping? A shared list is needed for joins.
- Are machine-learning and generative AI models in scope of the EU AI Act registered in the same model inventory as the risk models?

### DP508 Sovereign Risk Downgrade Alert

[Contract](bronze/dp508_sovereign_risk_downgrade_alert.fluid.yaml) - bronze - 12 columns before review, 16 after.

- Removed fibo from regs (an ontology, not a regulation) and added crr, which sets the ECAI credit quality step mapping and the collateral haircuts the alert affects.
- Added prior_cqs and new_cqs (CRR credit quality steps): the haircut band depends on the step, not on the raw agency rating symbol.
- Split change_event_type into rating_action (real agency action types) and outlook; the old enum mixed rating actions with outlooks.
- Made rating_agency and a new rating_scale_code fks to the Rating Agency Master, coded with the ECAIs the ECB accepts for sovereigns.
- Removed haircut_adjustment_pct (an averaged percentage with a broken range) and haircut_policy_ref (an fk nobody owns); haircut_review_required replaces margin_call_triggered.
- Renamed exposure_at_risk to affected_collateral_value with a currency_code fk, and declared it and affected_isin_count non-additive across alerts.
- Rating symbols are public licensed data, so prior_rating and new_rating are internal, not confidential; added vendor_action_id to de-duplicate replayed events.
- Added three KPI metrics on collateral value and securities needing a haircut review.

Open questions for the data owner:

- Does the vendor licence permit storing ratings for 7 years and exposing them to internal AI agents, or must rating symbols be masked in AI contexts?
- Is affected_collateral_value limited to collateral received, or does it include securities the bank has pledged out?

### DP509 Internal Ratings Based (IRB) Model

[Contract](gold/dp509_internal_ratings_based_irb_model.fluid.yaml) - gold - 12 columns before review, 16 after.

- Added legal_entity_id to the key: IRB outputs are produced per reporting entity (solo and consolidated), so borrower, exposure class and date alone do not identify a row.
- Replaced the invented portfolio_segment enum with the CRR Article 147 IRB exposure classes so every row maps directly onto a COREP C 08.01 exposure class.
- Dropped minimum_capital_ratio_pct, a stored ratio that averages wrongly; RWA density and the 8 percent capital requirement are derived from RWA and EAD instead.
- Added expected_loss_amount and provision_amount so the regulatory EL versus provisions comparison of CRR Article 159 (IRB shortfall or excess) can be computed.
- Added currency_code, counterparty_id, model_id and irb_approach as the dimensions needed to net, join and explain the parameters; dropped submitted_to_regulator as filler.
- Replaced model_version_number and last_validation_date with a model_id foreign key to the model validation product, which owns version and validation history.
- Removed the bank-specific 1-10 rating enum, kept DEFAULT as the required distinct default grade of CRR Article 170, and marked borrower_id as pii for retail obligors.
- Added effective_maturity_years and declared EAD, RWA, EL and provisions as snapshot measures that are non-additive across reference dates.

Open questions for the data owner:

- Are consolidated-scope rows carried under the parent legal_entity_id with intragroup exposures removed, or is the product solo scope only?
- Are PD and LGD stored as the final values used for RWA (after floors and margin of conservatism) or as raw model outputs?

### DP510 Enterprise Data Mesh Index

[Contract](gold/dp510_enterprise_data_mesh_index.fluid.yaml) - gold - 12 columns before review, 16 after.

- Replaced free-text data_steward_team and the personal steward_contact_email (personal data inside an ai:open product) with org_unit_id and domain_id foreign keys to the org and domain directories.
- Replaced governance_doc_url and freshness_sla_hours with a contract_id foreign key to the Data Contract SLA Definition, which owns the freshness SLA and the governing contract.
- Added layer, ai_access_policy and lifecycle_status so consumers and agents can filter by medallion level, AI permission and retirement state before choosing a product.
- Added column_count and pii_column_count so PII exposure per domain is measurable and the rule that any pii column forces a restricted AI policy can be checked.
- Constrained product_id to the DP### pattern and defined it as the data product identifier, distinct from the banking product_id owned by the Product Masters.
- Added gdpr and bcbs-239 to regs: the index carries the PII classification and the group-wide data taxonomy those regimes require.
- Rewrote purpose to name the permitted AI use (discovery and explanation) and its boundary (the index never makes access-control decisions).

Open questions for the data owner:

- Does domain_id in the Data Mesh Ownership Directory map one-to-one to the FLUID subdomain of every contract, or to a coarser section-level domain?
- Is the index rebuilt on every contract publish event, or on a schedule, and does it keep rows for RETIRED products?

### DP582 Suspicious Transaction and Order Report (STOR)

[Contract](gold/dp582_suspicious_transaction_and_order_report_stor.fluid.yaml) - gold - 0 columns before review, 16 after.

- Grain set to one row per STOR submitted, keyed by stor_id, with submitted_ts as the time column because MAR Art 16(2) timeliness is measured from suspicion to submission.
- suspicion_type_code holds only the four categories MAR Art 16(2) names: insider dealing, market manipulation and the attempted forms of each.
- The originating alert is an fk to DP422; DP400, DP267 and DP401 alerts reach the STOR through DP422 and stay declared as upstream evidence.
- The subject is customer_id (fk DP512, pii); employee-subject STORs leave it null and identify the person only in the case file.
- The regulator's acknowledgement reference, free-text reasons for suspicion and attached order records stay in the case-management system; this product is the register, not the filing.
- Retention P7Y exceeds the five-year record-keeping minimum of RTS (EU) 2016/957 so the register outlives the analysis records it indexes.

Open questions for the data owner:

- Should employee-subject STORs carry a workforce_identity_id (DP581) so the register itself distinguishes staff from client subjects?
- Is the competent authority's acknowledgement reference needed here for regulator reconciliation, or does the case file remain its only home?

### DP583 Finance Risk and Regulatory Reconciliation

[Contract](gold/dp583_finance_risk_and_regulatory_reconciliation.fluid.yaml) - gold - 0 columns before review, 16 after.

- Grain is one reconciliation point per GL account, DPM template cell (template, row, column) and risk aggregate, per entity and reference date, so the three legs are additive across points at one date.
- The three legs are stored as amounts in the reporting currency; break amounts are derived metrics (regulatory minus GL, risk minus regulatory), not stored, so they stay consistent under aggregation.
- risk_measure_code names the DPM metric of the risk leg (carrying amount, gross carrying amount, original exposure, exposure value, RWEA) so FINREP and COREP points are not compared on different bases.
- asset_class is an fk to DP391 so the risk leg joins the RWA calculation on entity, asset class and date; DP391 is reached through refs because the upstream list is capped at four.
- Tolerance, owner and the manual adjustment reference were left out for the column budget: tolerance sits in the reconciliation rulebook and adjustments in DP578, keyed by reporting object and run.
- Cells are addressed by the four-digit DPM row and column codes used in DP447 rather than a free-text template line, so the regulatory leg reconciles cell by cell.

Open questions for the data owner:

- For consolidated returns, is legal_entity_id the consolidating parent, and should reporting_entity_id (the DP447 and DP451 key) be added to align scope?
- Is tolerance set per point as an absolute amount or a percentage of the cell, and should it be stored here rather than read from the rulebook?

### DP584 Regulatory Liquidity Maturity Ladder

[Contract](gold/dp584_regulatory_liquidity_maturity_ladder.fluid.yaml) - gold - 0 columns before review, 16 after.

- Scoped to the maturity-ladder templates C 66.01 and PRA110; C 67 to C 71 have counterparty, product, price and roll-over grains that do not fit a line-by-bucket key and belong in their own products.
- Rows are stored per currency of denomination, contractual_amount in that currency and reporting_currency_amount converted at fx_rate: the all-currencies ladder is a sum, currency ladders a filter.
- template_line_code is template-qualified (template plus DPM row) because the fixed key has no template column; bucket_start_day and bucket_end_day make the canonical time_bucket_code computable.
- ladder_section_code carries the five C 66.01 sections (outflows, inflows, counterbalancing capacity, contingencies, memorandum items) and is_subtotal_line stops double counting of hierarchy lines.
- return_code is an fk to DP585 so each ladder ties to its attested submission; DP517 and DP327 supply flows and counterbalancing capacity, DP366 and DP367 the LCR and NSFR consistency checks.
- Both amounts are declared non-additive over reference_date: each date is a complete forward ladder and must never be summed across dates.

Open questions for the data owner:

- Which spot rate source and time (ECB reference rate or end-of-day treasury rate) fixes fx_rate for the significant-currency ladders?
- Is the all-currencies ladder always the sum of reporting_currency_amount across currency_code, or does the submitted return carry items with no currency?

### DP585 Regulatory Submission and Attestation Ledger

[Contract](silver/dp585_regulatory_submission_and_attestation_ledger.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain set at one submission attempt (return, entity, reference date, version) with submission_ts as event time, so the final state is the highest version and each resubmission is its own row.
- return_code holds the EBA framework module entry point (e.g. COREP_OF_Con), not a template code, because authorities accept or reject a module; consolidation level is embedded in it.
- Validation outcome is the blocking-failure count plus the failed EBA validation rule identifiers (v####_m blocking, v####_s non-blocking) from the ACK/NACK feedback; no invented rule taxonomy.
- submission_status is the ledger's own lifecycle vocabulary, not a regulator code list; resubmission_reason is a described string because the EBA resubmission policy publishes no reason code list.
- Sign-off is the attesting senior manager's workforce identity (fk DP581) and attestation_ts; that is personal data, so the class is confidential and AI use restricted.
- Gold COREP/FINREP outputs (DP451, DP447) are not consumed: silver cannot reference gold and the ledger records the filing event, not the figures; DP464 feedback is the source instead.
- rule_execution_id ties each filed version to the BIRD transformation run that produced it (DP436), the submission-to-source traceability BCBS 239 principle 4 requires.
- due_date per Implementing Regulation (EU) 2021/451 Art 3 is stored per row so timeliness needs no calendar join; the framework version derives from return_code and reference_date and is not repeated.

Open questions for the data owner:

- Is the golden source of submission_ts the reporting platform's outbound log or the portal receipt? They can differ by minutes across a remittance deadline.
- Are ad-hoc supervisory data requests (ECB short-term exercises, QIS) in scope, and if so who allocates their return_code?

### DP586 Resolution Valuation Data Set

[Contract](gold/dp586_resolution_valuation_data_set.fluid.yaml) - gold - 0 columns before review, 16 after.

- Grain fixed at one row per position or contract and valuation reference date; a data_cut_ts time column records when the set was cut, since the SRB expects delivery within days of a request.
- Categories use the FINREP main balance-sheet items and IFRS 9 measurement categories rather than an invented VDS template code, so the set reconciles to FINREP F01 and to the general ledger.
- Stocks (gross carrying amount, loss allowance, fair value) are declared non-additive across dates; the IFRS 13 level comes from DP474 on the same key so Level 3 concentration can be measured.
- Added the liability-side attributes an Article 74 no-creditor-worse-off valuation needs, insolvency_rank and bail_in_excluded_flag (BRRD Art 44(2)), and encumbered_flag from AE-F32 for assets.
- IFRS 9 stage, collateral and days past due are not repeated here: DP559, DP594 and DP560 own them and a valuer joins them on the contract key; counterparty_id is kept for exposure roll-ups.
- Ledger reconciliation is a DQ control against DP470 rather than a gl_account_code column, keeping the row a valuation record rather than an accounting posting.

Open questions for the data owner:

- Which SRB field list is the target: the Dec 2020 Valuation Data Set instructions or the data expectations in the Dec 2025 valuation capabilities paper?
- Are retail deposits included at account level as positions, or aggregated per depositor for the no-creditor-worse-off valuation?

### DP587 Active Account Requirement Clearing Activity

[Contract](gold/dp587_active_account_requirement_clearing_activity.fluid.yaml) - gold - 0 columns before review, 16 after.

- Grain is one row per reporting entity, AAR class or most relevant subcategory and reference period, with period_start_date as the time column so six- and twelve-month reference periods both fit.
- product_class_code carries the RTS subcategory (class, currency, maturity range, trade-size range) and derivative_category_code the Article 7a(6) parent category; no code list is invented for either.
- Activity is split between the EU CCP active account and Tier 2 third-country CCPs in both trade count and notional, because the 85% EU-clearing exemption and the Article 7b report need both.
- Representativeness is evidenced per subcategory by representative_trades_required (the RTS minimum) against representative_trades_cleared, with an exemption flag for below-threshold or 85% entities.
- outstanding_notional_amount is a stock at reference_date for the Article 7a(4) threshold test and is declared non-additive; counts and notionals cleared in the period are flows.
- Entity-level operational conditions (permanently functional account, systems, stress tests) are left to the attestation ledger DP585; repeating them per class would duplicate an entity-period fact.
- Trade-level evidence stays in DP458 and DP272; this product aggregates them so the AAR report can be produced and every figure traced back to reported and novated trades.

Open questions for the data owner:

- Is the representativeness reference period six or twelve months for this entity's size class under CDR (EU) 2026/305, and must the class code carry size?
- Do trades cleared at EU CCPs other than the designated active account, for example via a client clearing member, count toward the EU clearing share?

### DP588 Transaction Reporting Reconciliation and Accuracy Control

[Contract](silver/dp588_transaction_reporting_reconciliation_and_accuracy_control.fluid.yaml) - silver - 0 columns before review, 16 after.

- Grain is a daily snapshot: an unresolved exception recurs on each report date under the same exception_id, so open counts, notional and ageing are declared non-additive across dates.
- Regime codes split EU and UK obligations (EMIR_EU/EMIR_UK, MIFIR_EU/MIFIR_UK, SFTR_EU/SFTR_UK) because the drivers cite both go-live dates and the group reports to ESMA-registered TRs and to the FCA.
- Exception types mirror the regimes' tests: completeness, accuracy, rejection, pairing/matching (EMIR and SFTR only), T+1 timeliness; product class left out as derivable via uti and trade_id.
- trade_id is a count_distinct measure so trades under exception can be counted; the affected trade's notional and currency were added to size breaks for the significant-issue notification to the NCA.
- DP458-DP460 are gold and cannot feed a silver product; front-office lineage runs through DP242 (CDM TradeLot) and DP465 (UTI master) instead, with DP463 and DP464 kept as upstream.
- reported_value and expected_value are STRING because the compared element varies by regime; the regime field name is carried in field_name for INACCURATE and UNMATCHED breaks only.

Open questions for the data owner:

- Which trade repository or ARM receives each regime, and should the recipient LEI become a dimension where one regime is split across two TRs?
- DP458-DP460 DRR reports are gold, so a silver control cannot consume them: expose the generated population at silver, or move this product to gold?

### DP589 Payment Fraud Statistics Return

[Contract](gold/dp589_payment_fraud_statistics_return.fluid.yaml) - gold - 0 columns before review, 16 after.

- Period fixed to the EBA and ECB half-year: reporting_date is the period end date and every measure is a period flow, so annual EBA detail is the sum of two rows and nothing is non-additive.
- Instrument, channel and SCA codes come from the EBA GL 2018/05 data breakdowns A-H, its initiation-channel split and the RTS 2018/389 exemption list, not invented values.
- Fraud type and liability bearer are pivoted into value measures because they are not in the fixed key; fraud-type counts were left out to stay within 16 columns.
- The geographic split (domestic, cross-border EEA, non-EEA) is not in the fixed key, so the product holds the all-geography total; raised as an open question.
- Value-based and count-based fraud rate metrics were added because the RTS 2018/389 Art 19 TRA thresholds are tested on them; an SCA share metric was added for PSD3/PSR readiness.
- legal_entity_id is kept as the filing PSP although it is outside the fixed key; multi-entity deployment would need it in the key.

Open questions for the data owner:

- EBA GL 2018/05 also split each breakdown by domestic, cross-border EEA and non-EEA: add geography_code to the key, or hold the all-geography total here?
- The fixed key has no reporting entity: is one product instance deployed per licensed PSP, or must legal_entity_id join the key for group-wide use?

### DP590 Fund Supervisory Report (AIFMD Annex IV / UCITS / MMFR)

[Contract](gold/dp590_fund_supervisory_report_aifmd_annex_iv_ucits_mmfr.fluid.yaml) - gold - 0 columns before review, 16 after.

- Field sets are the regime articles a fund can report under (AIFMD Art 24(1), 24(2), 24(4), MMFR Art 37, UCITS Art 20a), so an MMF that is also an AIF gets one row per field set and period.
- Leverage is not stored as a ratio: gross and commitment exposure are measures and leverage is a ratio metric over net_asset_value, following Art 7 and 8 of Delegated Regulation (EU) 231/2013.
- Liquidity and investor concentration are stored as values (one-day and seven-day liquid assets, top-five investor NAV) with ratio metrics over NAV, unifying Annex IV buckets and MMFR liquid assets.
- All measures are period-end stocks declared non-additive across reporting_date; reporting frequency was dropped because stocks do not depend on period length and DP585 holds it.
- Submission and attestation status, LMT activations and fund type were left out because DP585, DP605 and DP013 own them; the complete filed field set travels as JSON in field_values.
- WAM and WAL are typed columns because the MMFR Art 24 and 25 limits are tested on them; they are null outside MMFR_ART_37 rows and guarded by a completeness rule.

Open questions for the data owner:

- AIFM-level Annex IV data (the Art 24(1) AIFM file: markets and instruments traded) is not fund-level; which product owns it?
- Do umbrella sub-funds and share classes report individually here, and does fund_id in DP013 identify the sub-fund?


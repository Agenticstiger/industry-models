# 05. The contract standard

Every data product is one FLUID Spec contract (`dpNNN_<slug>.fluid.yaml`). This chapter is the bar that the
Financial Services review set, written so any industry can meet it. Reference contracts to read before authoring:
- `financial-services/silver/dp595_loan_contract_master.fluid.yaml` (a versioned master, at the review standard);
- `financial-services/silver/dp512_customer_master_single_customer_view.fluid.yaml` (the website's deep dive);
- `tower-management/silver/dp005_active_tenancy.fluid.yaml` (FLUID Spec 0.7.6 with a Databricks binding and builds).

Workers do not write YAML. They write a compact **spec** plus **enrichment** (sections 2 to 4). A checker validates it, and
a generator turns it into the contract (section 9), so every contract is consistent and every rule is enforced in one place.

## 1. The contract, block by block

| Block | Required content (house defaults in brackets) |
|---|---|
| header comment | Pack and schema version. Taxonomy id and section. Tier and layer. Lineage in one line (`DP431, DP501 -> DP595 -> Data owners`). Grain. Standards. A semantics pointer. |
| `fluidVersion` | The newest stable version the pinned Forge Engine bundles (0.7.6 in November 2026) |
| `kind` | `DataProduct` |
| `id` | `<layer>.<domain_slug>.<product_slug>_v1`. A horizontal prefixes the domain slug with its pack prefix (`<layer>.cc_<domain_slug>.<product_slug>_v1`), because two horizontals share product names by design (Customer Anchor, Channel Code List) and ids are unique across the repository (1.6.0; 11 clashed with CVM) |
| `name`, `description` | Title Case name. Description: a business definition of 240 to 520 characters. Say what it is, what it holds, why it exists, who relies on it and the governing standard. Never a paraphrase of the name. |
| `domain` | The domain title, as one exact string |
| `tags` | Pack, layer, data category, domain slug, class, refresh class, standards and regulations, platform |
| `labels` | `taxonomy-id`, `taxonomy-section` or `taxonomy-domain`, `taxonomy-tier`, `industry`, `layer`, `criticality`, `data-classification`, `jurisdiction`, `retention`, `owner-team`, `business-value` (one sentence), `grain`, `consumers`, `standards`, `generated-by: industry-models` |
| `metadata` | `layer` (Bronze, Silver or Gold); `productType` (SDP, ADP or CDP; from 0.7.3, and it must agree with the layer). `owner` with `team`, `email`, `slack` and `oncall` (example.com until real owners are known). `createdAt`. `businessContext` with `domain`, `subdomain`, `businessCapability` and `valueStream`. |
| `exposes[0]` | `exposeId` (product slug), title, description, version `1.0.0`, `kind` (table, stream, api, file, time_series, graph or feature_store), tags, labels (sensitivity, retention, data category, refresh class) |
| `binding` | A plausible platform, format, location and region; `labels.deployment-mode: mock` and `environment: reference` until a real target exists |
| `contract.schema` | 8 to 16 columns. Each has `name`, `type`, `required`, `description`, `sensitivity`, `semanticType`, `businessName`, `businessDefinition`, `validationRules` where there is a code list, regex or range, and `tags` (primary-key, foreign-key, measure and the sensitivity). Its `labels` carry `example`, `synonyms` and, for foreign keys, `references: <owner contract id>.<key column>`. Columns starting `_` are platform metadata only. |
| `contract.guarantees` | Compatibility and evolution rules (`backward`; additive columns; no nullable-to-required change; field removal only with notice) |
| `contract.dq.rules` | Derived (section 6) plus at most two expert rules |
| `qos` | `availability`, `freshnessSLO`, `dataLossSLO`, `latencyP95`, `completenessTarget`, `errorBudget`, set by refresh class |
| `policy` | `authn`; `authz` (`readers` as persona groups plus the AI agent gateway service account, `writers` as the pipeline service account, and `columnRestrictions` for sensitive columns: `deny` for readers who must not see them, `mask` for masked identifiers, never `allow`, written by `workbench/tools/forge_policy.py`); no `privacy.masking` or `rowLevelPolicy` on Databricks exposes (Forge 0.27.0); `classification`; `agentPolicy` (section 5) |
| `semantics` | `name`, `description`, `defaultAggTimeDimension`. Entities: exactly one primary, foreign entities for every foreign key, and unique keys. Dimensions, including at least one time dimension. Measures, with `nonAdditiveDimension` for stocks. Metrics: simple, ratio or derived, each with an owner. Tags. Labels: `ossie-version`, `grain`, `ai-instructions`, `ai-questions`, `ai-synonyms`. |
| `lifecycle`, `observability`, `docs` | `state: preview`, retention, `deprecationPolicy.noticePeriod` (P90D); default SLIs, metrics, `onBreach` alerts; docs homepage and dictionary links into the repo |
| `builds` (0.7.3 and later, SDP) | Acquisition: pattern, engine, source kind (kafka, cdc, file, api), the topic or table, delivery guarantee, dead-letter queue, trigger. ADP and CDP: the transformation engine (dbt, spark-streaming) and schedule. |
| `consumes` | One entry per input port: `productId`, `exposeId`, `versionConstraint ^1.0.0`, `qosExpectations`, a one-sentence `purpose`. Tag `reference-join` for lookups. |
| `lineage` | `granularity: table_level`, upstream (relationship `direct_consumption`, `lookup_enrichment` or `aggregation`), downstream |
| `schemaEvolution` | `semantic_versioning`, `backward_compatible`, a change window and approvers (the owner team and the governance council) |
| `sovereignty` | `jurisdiction`, `allowedRegions`, `deniedRegions`, `dataResidency: true`, `crossBorderTransfer: false`, `regulatoryFramework`, `enforcementMode: strict`, `validationRequired: true` |
| `accessPolicy.grants` | One grant per reader group with permissions and resources |

## 2. The spec (what a worker writes)

```json
{"id","subdomain","capability","kind","latency","class","ai","juris","regs","retention","xborder","pk","time","purpose",
 "cols":[[name,type,required,role,sens,desc(,rule)], ...], "metrics":[...], "unique":[[col,...]], "fresh":"..."}
```
- **Roles:** `key`, `fk`, `dim`, `time`, `attr`, or `measure:<sum|avg|min|max|count_distinct|median>`.
- **Sensitivity:** `none`, `internal`, `confidential`, `restricted`, `pii`, `tokenized`, `encrypted` or `anonymized`.
- **Types:** `STRING`, `INTEGER`, `BIGINT`, `DOUBLE`, `BOOLEAN`, `DATE`, `TIMESTAMP`, `JSON`, `BINARY`, `array` or `ARRAY<STRING>` (as the target schema expects), and `DECIMAL(p,s)`.
  From 0.7.7, nested types are allowed (struct `fields`, `element`, map `key` and `value`). Use them only when consumers need them.
- **Rule** (the 7th element): `enum:A|B|C` (2 to 14 real code-list values), `regex:^...$` or `range:0..1`.
- **Class and AI tier:** class is `public`, `internal`, `confidential` or `restricted`. The AI tier is `open`, `controlled`, `restricted` or `none`. Any pii
  or restricted column means the tier is `restricted` or `none`. A confidential or restricted class is never `open`, and a restricted class is never `controlled`.
- **Metrics:** `{"name", "type", "description" (20 to 220 characters)}` plus, by type:
  - `simple`: `"measure"` and an optional `"filter"` (an SQL predicate);
  - `ratio`: `"numerator"` and `"denominator"`, each a measure or an earlier metric;
  - `derived`: `"inputs"` and `"expr"`.

  Metric names are snake_case and never equal a measure name. The aggregations the engine supports are `sum`, `avg`,
  `min`, `max`, `count_distinct` and `median`. There is no plain `count`: count distinct keys instead.
- **Fixed fields.** Once the taxonomy is agreed, `id`, `subdomain`, `juris`, `xborder` and `pk` are never changed by a worker.

## 3. Review rules (apply to every spec, new or revised)

1. **Accuracy against the named standard.** Use the element names, codes and identifiers of the industry's reference model
   (ISO 20022, FIX, FIBO and BIAN for finance; SID and the TMF Open APIs for telco; IEC CIM for utilities; FHIR for health).
   If you are not certain a code, template or element exists, use plain business language.
2. **Completeness.** Include every attribute a real consumer needs to net, group and explain the measures, and no filler (16
   columns at most).
3. **Keys.** `pk` is the true minimal business key at the stated grain. Snapshots and versions carry their date. Other
   products reference key columns by name.
4. **Sensitivity.**
   - Data about a person is `pii`.
   - Commercial figures are `confidential`.
   - Secrets, biometrics, suspicious-activity and market-sensitive data are `restricted`.
   - Public code lists are `none`.
   - The class and the AI tier must be coherent with these.
5. **Types.**
   - Money: `DECIMAL(24,6)`, or `(24,2)` for statement amounts.
   - Prices: `(18,6)`. FX rates: `(18,8)`. Interest rates: `(12,8)`.
   - Percentages: `(9,6)` with `range:0..100`.
   - Every amount has a currency column.
6. **Naming.** snake_case, with the industry's canonical shared keys exactly as `industry.yaml keys` lists them.
7. **Operational fit.**
   - Set the latency and the `regs`.
   - Retention: `P10Y` regulatory and capital; `P7Y` records; `P5Y` AML and KYC; `P13M` or `P1Y` logs; `P90D` transient.
   - Consent-bound retention (telecom, 1.8.0). Per-line traffic records kept for billing stay `P6M` (ePrivacy
     Directive Article 6(2)). Signals derived from them under the ePrivacy traffic-data consent (Article 6(3)) may be
     kept while the consent lasts, capped at `P13M`, and are deleted at the next build after withdrawal. The description
     says so, and a data protection officer confirms it before production.
   - Write a `purpose` that states one concrete permitted AI use and its boundary.
8. **Foreign keys resolve.** An `fk` column must be the primary key column of another product in `products_index.txt`, in the same
   or a lower layer. If nothing owns it, rename it to the key that is owned or make it an `attr`. A key owned by a higher
   layer (for example `tenancy_id`, owned by silver, in a bronze product) stays a plain attribute. A role-named foreign key
   (`a_end_fibre_node_id`, `z_end_fibre_node_id`) is right only where a product references one entity twice, and an
   existing column that holds a master's id under another name (`contractor_id`, `controller_id`) gets an fk without a rename.
9. **One name, one meaning.** A column name used in several products has one type and one code list. A new product that
   needs another vocabulary uses another name (`lease_clause_type`, not a second `clause_type`). `check_product.py --all`
   reports every clash; an exception in published products is recorded with its reason.
10. **Every column has a source.** Each column is filled by an input the product consumes or by its own feed. A column no
   input can fill (a damages rate no contract holds, credits without credit terms) is dropped and logged as a gap, never
   kept as an aspiration.
11. **Amounts carry a currency.** A `currency_code` column, a unit in the name (`_usd`), or the stated reporting currency
   in the definition. A portfolio product that adds markets together states its reporting currency and conversion. A
   `_ratio` column is exempt: a ratio of two amounts has no currency (`check_product.py` exempts it since 1.8.0).
12. **A later release keeps the earlier release's names** (telecom R2, 1.8.0). A column name that exists in a published
   release keeps its type, meaning and code list; a strict subset of the list is fine. A different list needs a
   different name. Before naming a column, search the published definitions (`grep -l '"<name>"' products/*.json`) and
   the canon file. In a clash the later release's column is renamed, never the published one, which use cases and the
   website already read (the seven telecom R2 reviews renamed about 20 R2 columns).
13. **Names and identifiers in text.** The data platform the contracts bind to (Databricks Unity Catalog, Delta,
   Kafka/Redpanda, dbt) may be named in build and acquisition text. Operator, equipment and software vendor and
   tower-company names, and their product names, never appear in any text or example. Example identifiers are test or
   fictional values (in telco the ITU test network MCC-MNC 001-01, fictional TADIG codes and number ranges), never a
   real operator's code copied from research.

## 4. Aggregation semantics (the most common serious defect)

| Kind of value | Rule |
|---|---|
| Flows (payments, trades, fees, volumes, counts of events) | `sum` |
| Stocks and snapshots (balances, positions, exposures, limits, inventory, capacity, outstanding amounts) | Sum across entities at one date, never across time. Declare `nonadd` with the time column and `window: max`. |
| Rates, ratios, percentages, scores, probabilities, yields | Never sum. Store the numerator and denominator as measures and define a `ratio` metric. A stored ratio is an `attr`, or an `avg`, `min` or `max` measure only when that is meaningful. |
| Quantiles and tail risk (VaR, ES, P95 latency) | Not additive across portfolios, nodes or time. Only Euler-allocated contributions sum to their parent. |
| Sensitivities (Greeks, DV01) | Per-unit values are attributes. Cash sensitivities in a stated currency add across positions at one date, within one risk class. |
| Prices, FX rates, curves, indices | Not additive. Use `avg`, `min`, `max` or `median` only when meaningful. |
| Distinct counts | `count_distinct` on a key. Use a filtered `simple` metric for subsets. A distinct count is never summed, so it never carries a non-additive window (the generator ignores one). |
| CDC version tables (one row per change of an entity) | Every metric filters `current_version_flag = true`; a status count without it counts an entity at every status it ever had. Never sum a stock over versions: filter the current version or sum it in a current-state product. Uniqueness is the key plus the change time (`unique`, or the generator's CDC default). Masters are bronze CDC version tables of this shape. In a time-dependent master (an ERP cost centre or GL account with `valid_from`), `current_version_flag` marks the version in force today: the latest `valid_from` on or before today, the last `changed_at` among equals; a future-dated version stays false until its date (telecom, 1.8.0). |
| Averages, minima, maxima, medians | A non-additive window on them reads only the latest date: right for a snapshot grain (one row per entity per date), wrong for events (one row per ticket, session or reading). |

The Financial Services pilot shows the depth expected. Per-unit Greeks were being averaged; they became position-level cash Greeks, summed and
non-additive over the reporting date, with the missing book and risk-factor dimensions added. A VaR with a stored
basis-point ratio became the portfolio value plus a ratio metric, declared sub-additive with a DQ rule and an AI instruction
against cross-portfolio summation.

## 5. Governance defaults

**Sovereignty:** strict on every product. Set the jurisdiction and the allowed and denied regions per pack (EU, UK or US
regions for Financial Services; `eu-west-1` and `eu-central-1` only for the Irish TowerCo). No cross-border transfer
unless the product is public.

**AI access tiers** (`labels.ai-access-tier`, tag `ai-tier-<tier>`, carried in `agentPolicy`):

| Tier | Data | Agents may |
|---|---|---|
| `open` | public or internal, no personal or commercially sensitive data | reason, search, embed; cache 30 days |
| `controlled` | confidential business data, no personal data | reason and answer; no caching; no embedding |
| `restricted` | personal data or restricted columns | classify and summarise through self-hosted models only |
| `none` | tipping-off, inside information, secrets, biometrics, card data | nothing |

Tier `none` must exist in the generator, not only in this table: no AI agent gateway reader or grant, every use in
`agentPolicy` denied, no `maxTokens`, and reasoning off. A generator copied from a pack with no `none` product will not
have it (the contact-centre voiceprint register hit this in 1.6.0); test it on one product before the first full run.

On every tier: `auditRequired: true`, `training` and `fine_tuning` denied, and a `purposeLimitation` sentence saying what
an agent may and may never do with this product.

**Protection: instructions reach agents, conditions never do** (telecom, 1.8.0). A handling code that tells an agent
what to do (`protection_handling_code`: NO_SALES_CONTACT, ACCESSIBLE_FORMAT, PRIORITY_REPAIR, REVIEW_BEFORE_BARRING) is
`internal` and may reach the AI agent gateway, so an agent can follow it. Whether a protection exists, its type, and any
vulnerability, health or debt condition behind it stay `pii` and never reach agents. The governance gate (`check_repo.py`) enforces strict sovereignty with
a jurisdiction and allowed regions, an `agentPolicy` with audit and training denied, a semantics block, a sensitivity
on every column, a binding and lineage.

## 6. Data quality rules (derived by the generator)

- `uniqueness` on the primary key (critical).
- `completeness` on the required columns (error).
- `valid_values` for every enum, regex or range rule.
- `freshness` from the refresh class.
- `schema` conformance.

Experts add up to two more: reconciliation (`accuracy`), sum-of-parts, `anomaly_detection` on volumes, or
`drift_detection` for models.

## 7. Lineage through ports

Lineage is traced through `consumes` entries and the exposed port, not through prose. Each upstream product becomes a `consumes` entry
naming the target's `productId` and `exposeId`, plus a `lineage.upstream` entry with its relationship. Each foreign key
becomes a `reference-join` port (relationship `lookup_enrichment`) unless it is already a consumed input. Never consume
upward, never self-consume, and never form a cycle. The port trace (`workbench/tools/trace_lineage.py`) must report 0 errors.
Every warning class must be explained; Financial Services carried 389 "not a key" joins to versioned masters and 97
references not consumed as ports.

## 8. Enrichment (written with the spec)

- `summary` (240 to 520 characters): the business definition.
- `why` (50 to 200 characters): one sentence of concrete value.
- `standards`: 0 to 4 entries.
- `consumers`: 2 to 4 kebab-case personas, including `ai-agents-...` where agents use the product.
- `cols`: for every column, a `def` (30 to 220 characters: units, sign convention, source), an `ex` (an example that
  satisfies the type and rule), and `syn` (1 to 3 terms, given for every key, time and measure column).
- `grain`, `nonadd`, `unique`, and `ai` (`instructions` of 40 to 320 characters, exactly three questions, 2 to 6 synonyms).
- `upstream` (0 to 4, each with a reason) and `refs` (an owner for every foreign key).
- `dq_extra` (0 to 2) and `open_questions` (0 to 2, for data owners).
- `verdict` (`keep` or `revised`) with up to 8 one-sentence `changes`.

## 9. The generator

**Compact definitions (from the first large extend run).** A generated pack keeps one definition per product in
`workbench/<pack>/products/DPnnn.json`, the format the authoring brief documents (`templates/product-author-brief-compact.md`)
and `scripts/check_product.py` enforces. Keys a definition may carry beyond the required set: `topic` and
`acquisition_mode` (bronze and event-sourced silver), `consumes` (`[[ref, purpose], ...]`), `derived` with
`build_schedule` or `build_sql` and `build_desc`, `partition_by`, `extra_dq`, `unique` (the business key at the grain when
the pk alone is not unique, for example account, definition version and change time), `wide_reason` (why a product needs
more than 16 columns), `sectors` and `notes`. Existing products are changed only additively and reproducibly (a local script): wider code lists, foreign keys on existing columns, new
inputs, wording patches. Metrics a use case needs are added to the definition, never to the generated YAML. The generator
also writes `metadata.productType`, the layer dictionaries and, with `--readme`, the pack README from a template.


Use one generator per pack, driven by the spec, the enrichment and `industry.yaml`. Two exist today:
- `workbench/tower-management/generate.py` (FLUID 0.7.6, about 800 lines) reads compact product definitions in
  `products.py`. It writes Databricks Unity Catalog bindings, Kafka acquisition builds, derived DQ, OSI semantics,
  `agentPolicy` and EU residency. **Start a new pack from this one:** copy it to `workbench/<pack>/generate.py` and set
  the pack constants (version, regions, platform, catalogue names, QoS classes).
- `workbench/tools/generate2.py` and `fslib.py` (Financial Services, FLUID 0.7.2) read the spec-plus-enrichment format
  above. They hold the richest enrichment logic: column definitions and synonyms, semi-additive measures, KPI metrics,
  AI context, persona-based access, the documentation links and the sample-record header.

The standing improvement is to merge the two into one generator that reads the section 2 spec format and writes the
target `fluidVersion` (see `CHANGELOG.md`). Until then, port the `generate2.py` enrichment logic into the copied tower
generator.

## 10. Gates for this phase

```bash
bash .github/scripts/validate_contracts.sh <pack>         # fluid validate on every contract (pinned engine)
python .github/scripts/check_repo.py                       # naming, layers, governance blocks
python tools/check_semantics.py                            # entities, dimensions, measures, metrics
python workbench/tools/trace_lineage.py . --json /tmp/trace.json   # ports: 0 errors, explain warnings
python skills/industry-model-builder/scripts/repoint_audit.py . --pack <pack>   # identifiers on their book of record
```

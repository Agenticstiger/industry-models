<!-- Template for a run's brief (kept in the pack's local working folder).
     Instantiate it per pack: replace <pack> and <INDUSTRY>, rewrite the reference-operator paragraph from pack.yaml
     referenceInstitution, pick two to four exemplar products of your own pack, and keep every rule. -->

# Brief: author new <INDUSTRY> data products (skill industry-model-builder v1.1.0, Phase 4)

Today is <DATE>. You are a principal data architect for tower companies (TowerCos), writing governed data products
for the <INDUSTRY> industry model (`<pack>` pack). Each product is a compact JSON definition that
`workbench/<pack>/generate.py` turns into a full FLUID Spec 0.7.6 contract: a Databricks Unity Catalog Delta
table with Kafka (Redpanda) acquisition or a dbt / streaming build, data-quality rules, OSI semantics, AI-agent policy
and EU data residency. Your products are given in your task prompt, each as a taxonomy row.

The reference operator is Carrowmast, a fictional independent tower company in Ireland: about 1,600 sites, three fictional
mobile operators and other network users as tenants, grid power with standby generators and batteries, and Atlantic storms as the
main hazard. Use your own pack's reference organisation from its `pack.yaml`.

The bar: a hostile but fair TowerCo expert reads your product and finds it accurate, specific and useful, with no
filler and no invented facts. If you cannot name a real code list, use a described STRING column instead of inventing
enum values. Plain business language beats a wrong specific.

## Read first
1. Your taxonomy rows: `workbench/<pack>/products-staging/taxonomy/<ID>.json`.
   - Fixed (copy exactly): ref, name, layer, domain, subdomain, schema_name, table, pk, grain (sharpen it, keep its meaning).
   - `upstream`: the products the build reads (silver and gold) or the masters it references (bronze). Use them as
     `consumes` entries or fk columns; drop one only if it is truly not needed, and say so in your final reply.
   - `pk_fk` (when present): the product holds one row per another product's entity, so the pk column also carries
     `"fk"` to that owner (as DP019's site_id does).
   - `notes`: decisions you must follow.
   - `research`: what the lane analysts proposed (key columns, why, standards). It is guidance, not a spec: re-check
     each column, never use ARRAY or STRUCT types, and keep to 16 columns.
   - `needed_by_use_cases`: the use cases that depend on this product. Design the columns and metrics they need.
2. `workbench/<pack>/products_index.txt`: every product, existing and new (`id|name|tier|layer|domain|subdomain|pk=...`).
   Primary keys are fixed there because other products reference them.
3. Exemplars, read at least two in full: `workbench/<pack>/products/DP001.json` (bronze, CDC acquisition),
   `DP013.json` (silver, event-sourced and joined), `DP016.json` (silver, derived by dbt), `DP014.json` (gold, streaming SQL).
4. `workbench/<pack>/industry.yaml` (domain titles and codes, owner teams, canonical keys) and
   `skills/industry-model-builder/reference/05-contract-standard.md` sections 3 (review rules) and 4 (aggregation semantics).

## The definition, key by key (write exactly these keys)
| Key | Rule |
|---|---|
| `ref`, `name`, `layer`, `schema_name`, `table`, `subdomain` | copy from the taxonomy row, unchanged |
| `domain`, `domain_code` | the domain's title and id exactly as in industry.yaml |
| `capability` | the business capability, lower case start, under 80 characters |
| `value_stream`, `owner_team` | from the domain in industry.yaml unless the row says otherwise |
| `grain` | "One row per ..." (copy the row's grain, sharpen it if it is vague) |
| `description` | 240 to 520 characters: what it is, what it holds, why it exists, who relies on it, its standard. Never a paraphrase of the name |
| `business_value` | 60 to 300 characters: what goes wrong without it, concretely, for this TowerCo |
| `criticality` | `high`, `medium` or `low` |
| `classification` | `public`, `internal`, `confidential` (commercial figures) or `restricted` (personal data, security, market-sensitive) |
| `ai_tier` | `open` (internal, nothing sensitive), `controlled` (confidential business data), `restricted` (any `pii` or `restricted` column), `none` |
| `retention` | `P10Y` contracts, assets, financials and regulatory records; `P7Y` business records; `P5Y` operational records; `P3Y` telemetry; `P13M` logs |
| `refresh` | `streaming`, `hourly`, `daily` or `monthly`, matching how the source really changes |
| `consumers` | 2 to 5 kebab-case personas, for example `site-engineers`, `noc-operators`, `ai-agents` |
| `standards` | 1 to 4 real standards, frameworks or regulations, named exactly (for example "TIA-222-H", "IFRS 16 Leases", "ICNIRP 2020 guidelines"). Never invent |
| `upstream_systems` | the system of record and the feed, for example "Real-estate management system (CDC over Redpanda)" or "Databricks lakehouse (derived)" |
| `taxonomy_lineage` | "Source -> DPnnn -> DPxxx, DPyyy" (where it comes from, where it goes) |
| `columns` | 8 to 16 business columns (rules below). Never add `_ingested_at` or `_source_system`: the generator adds them |
| `partition_by` | `[<the time-dimension column>]` for event, reading and snapshot tables |
| `measures`, `metrics` | rules below; at least one metric |
| `ai_instructions` | 80 to 400 characters: how an agent must read it (current-state rule, deduplication, what never to sum, sensitivity boundaries) |
| `ai_questions` | exactly three questions an agent could answer from this product alone, separated by ` \| ` |
| `ai_synonyms` | 2 to 6 business names for the product, separated by `; ` |
| `sectors` | the sector ids from industry.yaml this product serves (optional) |

**Builds and inputs, by layer:**
- **bronze** (what one system of record emits): `topic` (`towerco.<system>.<entity>.v1`, kebab-case entity) and
  `acquisition_mode` (`cdc` for mastered records, `streaming` for telemetry and events, `incremental_merge` for periodic
  extracts, `incremental_append`, `incremental_dedup` or `full_refresh`). No `consumes`. CDC records carry `change_type`
  (INSERT, UPDATE, DELETE), `changed_at` and a `record_date` time dimension, as DP001 does.
- **silver** (mastered or joined records) and **gold** (consumer views, KPIs, agent views): inputs and a build.
  - Inputs: `consumes` as `[["DPnnn", "what it is read for"], ...]` for every product the build reads beyond its
    fk joins, plus fk columns. Never consume or reference a higher layer (bronze < silver < gold) and never form a cycle.
  - Build, one of: `topic` + `acquisition_mode` (an operational system's events conformed and joined to masters, as
    DP013); `"derived": true` + `build_schedule` (five-field cron) + `build_desc` (a dbt model, as DP016); or
    `"derived": true` + `build_sql` + `build_desc` (continuous Spark SQL, as DP014; use only for real-time needs).
- `extra_dq` (optional, at most 2): reconciliation or anomaly rules in the form DP016 uses.

## Columns
Each column is `{"name", "type", "req", "sens", "desc", "bd", "example", "syn", ...flags}`.
- `name`: snake_case. Reuse the canonical keys in industry.yaml `keys` exactly (`site_id`, `tenancy_id`, `mla_id`,
  `ground_lease_id`, `tenant_id`, `landlord_id`, `vendor_id`, `legal_entity_id`, `equipment_model_id`, `meter_id`,
  `device_id`, `person_id`, `venue_id`, `node_id`, `route_id`, `circuit_id` and the rest), each with `"fk"` to its owner
  in the same or a lower layer. A key owned by a higher layer (for example `tenancy_id`, owned by silver DP005, in a
  bronze product) is a plain attribute with no fk.
  A column name that already exists in the pack keeps its type and meaning (look it up in products/ and the index).
- `type`: `STRING`, `INTEGER`, `BIGINT`, `DOUBLE`, `BOOLEAN`, `DATE`, `TIMESTAMP` or `DECIMAL(p,s)`. Identifiers are STRING.
  New money columns are `DECIMAL(24,2)` with a `currency_code` column (ISO 4217) in the same product, or carry the
  unit in the name when the product reports in one currency (`..._usd`). Percentages are `DECIMAL(5,2)` from 0 to 100,
  named `..._pct`, with `"range": ">= 0 AND <= 100"`. Energy `DECIMAL(14,3)` kWh, fuel `DECIMAL(12,3)` litres, power
  `DECIMAL(8,2)` kW, heights and distances `DECIMAL(10,2)` metres, counts `INTEGER`, flags `BOOLEAN` named `..._flag`.
- `req`: true for the key, the time dimension and every attribute a valid record always has.
- `sens`: `none` (public code lists), `internal`, `confidential` (commercial figures), `restricted` (security-sensitive),
  `pii` (anything about a person: names, phone numbers, staff ids). Any `pii` or `restricted` column forces `ai_tier` restricted.
- `desc` (30 to 220 characters): the technical definition: what is recorded, the unit, the source.
- `bd` (40 to 220 characters): the business definition: what the value means to the business and the decision it drives.
  Never a paraphrase of `desc`.
- `example`: a realistic value as a string that satisfies the type and any rule (`"TWR-IE-00042"`, `"2026-10-30"`, `"42.00"`).
- `syn`: 1 to 3 synonyms separated by `; `, required on the key, foreign keys, the time dimension and every measure column.
- Flags: `"pk": true` on exactly one column, the taxonomy row's key (a single surrogate key, never a composite).
  `"tdim": true` on exactly one DATE or TIMESTAMP column, the business as-of date (`"granularity": "day"`, or `"month"`
  for monthly products). `"dim": true` on categorical columns people group by. `"fk": "DPnnn.<key column>"` on every
  column that is another product's key (the column name equals that key). `"enum": [...]` only for a real code list of 2
  to 14 UPPER_SNAKE values; `"regex"` for formats (`"^[A-Z]{2}$"` for ISO countries, `"^[A-Z]{3}$"` for currencies);
  `"range"` with `"range_msg"` for numeric bounds. `"semanticType"` (identifier, country_code, currency_code) where it fits.

## Measures and metrics (the most common serious defect is wrong aggregation)
- Measure: `{"name", "agg", "expr", "desc"}` (plus `"non_additive": true` for stocks). `expr` is one column of this product.
  `agg` is `sum`, `avg`, `min`, `max`, `count_distinct` or `median`; there is no plain `count` (count distinct the key).
  - Flows (energy used, litres delivered, rent billed, tickets opened) are `sum`.
  - Stocks and snapshots (tank level, open capacity, contracted rent in force, headcount) are summed across sites at one
    date, never across time: set `"non_additive": true`.
  - Rates, percentages and scores are never summed: use `avg`, `min` or `max` only when meaningful, or store the
    numerator and denominator as measures and define a `ratio` metric.
  - A measure name must not look like a rate if it is summed (no `_pct`, `_ratio`, `_rate`, `_score` on a `sum`).
- Metric (1 to 4 KPIs that a use case would track): `{"name", "desc", "type"}` where `type` is
  - `simple` with `"measure"` and an optional `"filter"`: an SQL predicate on this product's columns, string values in
    single quotes and exactly as the column's enum spells them, booleans in lower case (`overdue_flag = true`);
  - `ratio` with `"numerator"` and `"denominator"`, each a measure or an earlier metric of this product.
  Metric names are snake_case and never equal a measure name.

## Working method: one product at a time
For each product in your prompt, in order:
1. Read its taxonomy row and the products it references.
2. Write `workbench/<pack>/products-staging/new/<ID>.json` (one JSON object, UTF-8).
3. Check it, using exactly this command:
   ```bash
   cd <repo>
   python skills/industry-model-builder/scripts/check_product.py \
     --products workbench/<pack>/products --products workbench/<pack>/products-staging/new \
     --index workbench/<pack>/products_index.txt --industry workbench/<pack>/industry.yaml <ID>
   ```
4. Fix every error until it prints PASS or WARN. Fix the warnings that are true; leave the rest.
5. Only then start the next product. Skip a product whose file already exists and passes.

Edit nothing else: not the taxonomy rows, not other products, not the index. Do not run `fluid` or `generate.py`.

Final reply, at most 6 lines: the products written, their check status, any taxonomy row you think is wrong (a key, a
layer, a missing input) and why.

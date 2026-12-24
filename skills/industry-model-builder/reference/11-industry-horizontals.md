# 11. Industry horizontals: one capability across many industries

A **vertical** models one industry end to end (Financial Services, Telco Towers, Energy and Utilities). A **horizontal**
models one capability that every industry runs, such as customer value management and marketing, finance and
procurement, workforce, cyber resilience or ESG reporting, and shows what each industry changes. The first horizontal is
`cvm-marketing` (CVM and Marketing, B2C, 22 November 2026); the second is `contact-centre` (Contact Centre and Service,
B2C, 23 November 2026, section 11); the third is `cyber-resilience` (Cyber Resilience, 24 November 2026, section 13).
Section 15 covers a vertical that lands after the horizontals that bind to it (telecom, 1 December 2026).
Everything in chapters 01 to 10 still applies; this chapter
lists what is different, and why. Set `kind: horizontal` in `industry.yaml`: the scripts and the checker read it.

## 1. What changes, at a glance

| Concern | Vertical | Horizontal |
|---|---|---|
| Sector axis | business types of one industry (retail banking, cards...) | the **industries** it runs in: a universal core (`cross-industry`) plus one sector per industry overlay |
| Functional areas | kinds of work (credit, risk, operations...) | the **lifecycle or value chain of the capability** (for CVM: acquire, onboard, grow, retain and win back, loyalty, pricing, experience, effectiveness, journeys, trust, data and identity) |
| Data domains | systems of record of the industry | systems of record of the **function** (for CVM: identity graph and consent platform, CDP, analytics, marketing automation, decisioning engine, ad platforms, loyalty, survey platform, model inventory), plus one **anchors** domain |
| Masters | the pack owns them | the pack masters only what its **function's systems** own and **never re-masters an industry entity**: it reads customers, accounts, holdings, catalogues, bills and usage through **anchor** products bound to each vertical. One horizontal may master what another anchors (section 11) |
| Identity | the industry's customer key | a **function identity** distinct from the industry key (CVM: `person_id` for any individual, prospects included; contact centre: `case_id`, with contacts as `interaction_id`; both versus `customer_id`, the industry's relationship holder) |
| Product kinds | one kind | three: `anchor`, `core`, `overlay` (section 3) |
| Reference institution | one operator | one reference business per industry overlay (reuse the verticals' references) plus a universal reference; every value example says which it is sized for |
| Value models | one set of drivers | one formula, **industry-specific drivers** (section 6) |
| Regulation | prudential or sectoral rules dominate | cross-cutting rules (for CVM: GDPR, ePrivacy, AI Act, consumer law) carry the core; sectoral rules (EECC, consumer credit, electricity market) carry the overlays |
| Website | one industry page | listed under **Industry Horizontals**, with the industry lens as the first level (section 8) |

## 2. Frame it (Phase 0 and 2)

1. **Name the capability's own systems of record.** A horizontal is worth building only if the function owns data the
   verticals do not: for CVM, the identity graph, consent ledger, segments, campaigns, offers, decisions, media spend,
   loyalty ledgers and survey responses. If the function owns nothing, it is a set of use cases on the verticals, not a pack.
2. **Make the sector axis the industries.** Use `cross-industry` for the universal core (rename it, for example
   "Universal B2C core") and one sector per industry overlay. Raise the universal floor in the ranking (the core carries
   most use cases) and give every overlay a floor of its own.
3. **Make the functional areas the capability's lifecycle**, so the grid reads industry × lifecycle stage.
4. **Add one anchors domain** (owned by a team that binds the industries) for the anchor products and the shared
   reference data. Put it last on the website: it is plumbing.
5. **Write two key families in `industry.yaml keys`**: the function's own keys (owned in the pack) and the anchored
   industry keys (owned by anchors, meaning "as the industry's book of record holds it, namespaced by `industry_code`").
   Add an `industry_code` canonical column with one code list for every product.

## 3. Three product kinds

| Kind | Layer | What it is | Test |
|---|---|---|---|
| `anchor` | bronze only | the horizontal's source-aligned view of one industry book of record: customer, account, product holding, product offering, bill, usage, interaction. Thin and stable; carries `industry_code` and the source record's key; lists `binds_to` | Would the vertical's owner recognise it as a read of their master, not a copy that competes with it? |
| `core` | any | data the function's own systems master, the same in every industry, with `industry_code` where a record belongs to one industry's business | Does a telco, a bank and a utility each fill every column? |
| `overlay` | any | data only one industry has, for one of two reasons: **(a)** a binding industry rule creates a record no core product holds (a telco's end-of-contract notice, a bank's product-governance target market, a supplier's fixed-price renewal notice), or **(b)** a signal only that industry has (network experience, transaction-derived life events, smart-meter consumption) | Name the rule or the signal; if neither, it is a core product with an `industry_code` |

Every definition carries `product_kind` and `industry_scope` (`universal` or a sector id), and `check_product.py`
enforces the rules: anchors are bronze and list `binds_to`; an overlay names one industry; a core or anchor product
scoped to one industry is warned (it is probably an overlay). The generator writes them as tags (`kind-*`, `scope-*`)
and labels (`product-kind`, `industry-scope`, `binds-to`).

**Overlay discipline.** Most capability data is universal. In CVM the overlays ended at 23 of 162 products (14%), and
all industry-specific products (overlays plus industry signal anchors) at 39 (24%). If overlays approach half, the core
is under-modelled: move the shared columns into core products with `industry_code`.

**Apply the test by rule, not by lane.** An industry lane proposes overlays for everything it finds. Ask instead which
industries the rule or the signal binds. In CVM the lens review moved five "overlays" to the core: consumer credit
(telcos sell handsets on instalments, energy retailers finance heat pumps), insurance demands and needs (device and
appliance cover), home moves, contract ends and renewals, and regulated customer notices. The industry rule then lives
in a `rule_code` or `notice_rule_code` value of the universal product, and only the industry-only evidence (EECC
best-tariff advice, a dynamic-tariff suitability assessment) stays an overlay.

**Industry signals feed universal models through one feature product per industry.** Telco Subscriber Feature
Snapshot, Energy Switching Risk Features and Bank Customer Feature Snapshot each carry their industry's signals into the
universal churn, uplift and CLV scores, so the models stay universal and the features stay industry-owned. A feature
that needs its own consent (telco traffic data, smart-meter data) carries `marketing_use_permitted_flag`.

## 4. Anchors and the binding crosswalk

An anchor is a contract whose system of record is another pack's product (or, where no pack exists yet, a standard's
entity, such as TM Forum TMF629 Customer for telco). Keep the binding out of the contract's lineage, which stays inside
the pack, and in a crosswalk the pack ships: `<pack>/bindings.yaml`, one entry per anchor and industry:

```yaml
bindings:
  - anchor: DP001            # Customer Anchor
    industry: financial-services
    source: {pack: financial-services, product: DP512, name: "Customer Master (Single Customer View)", key: customer_id}
    mapping: {customer_id: customer_id, industry_code: "'FINANCIAL_SERVICES'"}
    status: bound            # bound | standard-only (no pack yet) | gap
```

Rules:
- One anchor per entity, multi-industry (one Customer Anchor, not three). The overlay industries differ in what they
  hold, not in the anchor's grain.
- Anchors hold only what the horizontal needs to join and segment (keys, status, dates, product type, tenure, value
  band), never the vertical's full record. Sensitive industry attributes stay in the vertical.
- A binding to an industry with no pack is `standard-only`: name the standard entity and say so on the website. It
  is also the build list for that vertical. When the vertical lands, its release re-binds those rows (section 15).
- An anchor of another pack's record carries that pack's key formats and code lists, never invented ones. This holds
  both ways: a vertical's anchors of a horizontal's records too (telecom's Service Case Anchor took contact-centre's
  `case_id` CASE-2026-11-0091234 and its case lists; its Marketing Consent Anchor took CVM's channel codes).
- The crosswalk is how a client deploys the horizontal on their own vertical: replace each `source` and re-run the gates.

## 5. Governance specific to a horizontal

- **The function's regulation is the core's regulation.** For CVM: GDPR (lawful basis, the Article 21 objection to direct
  marketing, Article 22 automated decisions), the ePrivacy Directive (soft opt-in, cookies), the AI Act (Article 5
  manipulation and exploitation of vulnerabilities; Article 50 transparency), the Digital Services Act and consumer law
  (prior-price rule, personalised-price disclosure, green claims). Sectoral rules go on the overlays.
- **Protection, never targeting.** Signals that describe a vulnerability (financial difficulty, health, debt, energy
  poverty, priority services) enter a horizontal's products only as suppression or protection flags, never as features.
  Write it into the author brief, the review brief and the AI instructions of every product that carries one. Every
  horizontal states its own form of this rule at Phase 0: for cyber, **defend, never profile** (section 13).
- **Security-sensitive data is restricted like personal data.** Exploit detail, detection logic, exposure and secrets
  handling are `sens: restricted`; a definition names the personas who may read them in `restricted_readers` (each one
  of its `consumers`; `check_product.py` refuses others and warns when no column is restricted), and the generator
  writes them into `policy.authz.columnRestrictions` beside `pii_readers`, the AI agent gateway denied. In cyber, 36 of
  175 products carry restricted columns.
- **Personal data at scale.** A customer horizontal is personal data almost everywhere. Hash the contact points and
  device identifiers that products only join on (`masking`), and let the generator restrict every other personal-data
  column to the data stewards plus the personas a definition names in `pii_readers` (`policy.authz.columnRestrictions`,
  FLUID 0.7.6, enforced by `fluid apply`). The AI agent gateway is denied those columns.

## 5b. Review a horizontal

- **Lens review** (Phase 3), one strong reviewer before authoring, asking: which industries does each overlay's rule
  bind; can each gold score be trained from what it consumes (its label, treated and control outcomes, features); which
  product could turn a protection flag into a targeting input; which bronze product references a key owned higher up.
- **Cluster reviews** (Phase 4): the universal core by domain, each industry's anchors and overlays by one expert in
  that industry. Relay every finished reviewer's outside-cluster items to the reviewers still running.

## 6. Use cases and value models

- **Classify each use case by industry and lifecycle stage.** A universal use case is `segment: cross-industry` with
  `also_serves` naming the industries where it bites, and an `industry_nuance` line per industry (what changes: the
  driver, the rule or the signal). An overlay use case belongs to its industry.
- **One formula, industry drivers.** Churn: `base * churn_rate * reduction * annual_margin`. ARPU and monthly churn for
  a telco; product holdings, balances and net interest margin for a bank; gross margin per account and switching rate for
  a utility. Size each use case for one reference business and say which in the business context.
- **Prove incrementality.** CVM value is claimed against a control group, a holdout or a test. A use case names the
  experiment or holdout product it is measured by, or says why it cannot be.
- **Ranking.** Coverage floors per industry and a universal floor (40); a cell cap that suits fewer sectors (11 since
  CVM). The industry floor is min(15, (100 - 40 - 12) / overlays), rounded down: 15 each for three overlays (CVM,
  contact centre), 12 each for four (cyber; 15 would have filled the 100 with floors and left nothing to rank).

## 7. Reuse from the verticals

- Anchors bind to the verticals' masters (Financial Services DP512 and DP511; Energy and Utilities DP015, DP014, DP016
  and DP028).
- Vertical products that already do a horizontal's job (Financial Services DP106 Customer Offer Eligibility, DP142 Retail
  Cross-sell Propensity, DP118 Loyalty Point Balance) are recorded in the crosswalk as **equivalents**, so a client with
  that vertical knows which horizontal product replaces or feeds which.
- Verticals' gap registers point at the horizontal: the Energy and Utilities retail domain had no campaign, offer or
  churn products; Financial Services had a cross-sell score but no consent ledger, decision log or experiment record.

## 8. The website

Site contract v1 carries `group` (`vertical` | `horizontal`) on every registry entry and `industry.json`, read from
`site.group`, and `kind` and `scope` on each product of a horizontal pack (from the contract labels). The library shows
two groups, **Industry Verticals** and **Industry Horizontals**, in its bar, on the Industry Models page and in the
library band. A horizontal's landing is the **Core and Rings** wheel: the universal core at the hub, one ring per
industry, the FS wheel's lit grammar (hover light, a spark on the rim, a detail panel). Under it a quiet labelled link,
"See it as the customer lifecycle", opens the **lifecycle ring** (functional areas around a hub, heat-shaded by use
cases, with an industry lens) at `#<id>--lifecycle`; a clear "Back to Core and Rings" button, Escape and the browser
back button return. Products carry OVERLAY and ANCHOR badges; an industry's sector page marks the domains holding its
own products. The drill path stays Sector > Domain > Data product > Use case. The lifecycle view is per industry:
`site.lifecycle_view: false` in `industry.yaml` (site contract `lifecycleView`, default true for horizontals) gives the
Core and Rings landing only, with no lifecycle link, no lifecycle search entries and `#<id>--lifecycle` falling back to
the rings (the contact centre, on the sponsor's choice). **The lifecycle ring supports only the customer lifecycle
today**: the website hard-codes CVM's nine stages, its hub and the "customer lifecycle" label, so a horizontal whose
lifecycle is something else (cyber's seven NIST CSF functions) sets `lifecycle_view: false` until the ring reads its
stages from the data (a website change); then set it true. Each deep dive carries `compliance.restricted` beside
`masked`, and the panel counts a field as protected when it is either. Review locally first:
`python tools/site_export/build_site_bundle.py --out <dir> --mode preview --status-override <pack>=preview`, copy
`data/industries/` into a checkout of the fluidfabric.eu website and run its dev server.

## 9. The second review round (what reviewers asked for after the first hand-over)

Run it as part of every horizontal, not as an afterthought: (1) a use-case expert review, one reviewer per batch group
with an industry persona, which checks value models against the reference business, the "Industry nuance" lines, the
products and metrics that prove the case, and the binding instruments; (2) a model-level review of sectors, domain
summaries, area labels, the site copy and every regulation ask against its product and the primary text, the bindings
and the gap register. In CVM both rounds changed every one of the 100 use cases and 22 definitions.

## 10. Lessons the first horizontal left for the second (all applied in the contact-centre run)

- Reuse the CVM anchor pattern and its names and keys where the same entity is anchored in both (`customer_id`,
  `interaction_id`, `complaint_id`, `channel_code`, `industry_code`): done, with the same FS and E&U bindings.
- Decide the function identity at Phase 0 (the contact centre chose the case): done.
- Run a cross-industry regulation lane again (accessibility, complaint handling, ombudsman rules, AI Act Article 50 for
  bots, call recording, GDPR): done.
- Keep protection-never-targeting: in service, vulnerability drives support and routing, never sales: done (section 11).

## 11. The second horizontal: Contact Centre and Service (23 November 2026)

148 products (99 bronze, 24 silver, 25 gold) in 11 domains: 105 core and 18 anchors universal, and per industry telco
7 overlays and 3 anchors, financial services 5 and 5, energy and utilities 4 and 1 (overlays 11% of the pack). Top 100
use cases (universal 55, 15 per industry). What it taught:

- **Masters versus anchors across horizontals.** The contact centre's own systems (ACD, case management, complaints,
  WFM, QA, knowledge) master cases, contacts, complaints and their outcomes. CVM anchors interactions and complaints.
  The same entity is therefore a core master here and an anchor there: keep the names and keys identical, and record
  the link in `bindings.yaml` under `horizontal_links` (6 to CVM) so a client deploying both knows which is the book of
  record.
- **The case spine.** `case_id` is the function identity; every contact is an `interaction_id` (CVM's meaning) under it,
  with `interaction_segment_id` for transfers and legs; Case Contact Links and Case External Record Links tie a case to
  its contacts and to records in other systems (a complaint, a fraud case, a payment arrangement). Decide the spine at
  Phase 0; every bronze product keys to it.
- **Protection reaches other products only through one anchor.** Support needs (vulnerability, accessibility, priority
  services) enter only through a Customer Protection Signal Anchor; routing, scripts and outreach read that anchor's
  support flags, never the raw signal.
- **Unbundling as a row filter.** Energy network rows (outages, appointments, disruption impact) carry `operator_role`,
  and a supplier's service reads only its own rows. The compact format has no row-filter key yet (CHANGELOG Next).
- **Namespaced ids** (`<layer>.cc_<domain>.<product>_v1`), because two horizontals share product names by design.
- **AI tier `none`** for voiceprints, which the CVM generator had not implemented (reference/05 section 5).
- **Value models fell by about two thirds in the expert review** (avoided contacts priced at the variable cost, not the
  full cost; failure demand, churn and cost to serve counted once; no control group that withholds a legally required
  explanation or support).

## 12. Lessons for the next horizontal (written after the contact centre; section 14 adds the cyber run's)

- Start from both horizontals: list the entities each masters and anchors, and decide at Phase 0 which the new one
  masters. Namespace its ids with its own prefix from the first generation.
- Copy `build_bindings.py` from the newest horizontal until it is generic (CHANGELOG Next), with `horizontal_links` for
  every entity another horizontal masters.
- Ask the sponsor at Phase 0 whether the website shows the lifecycle view (`site.lifecycle_view`).
- Write the persona canon in `industry.yaml personas` at Phase 0, and stagger the strong-model reviews when compute is short
  (reference/08 section 3e).

## 13. The third horizontal: Cyber Resilience

175 products (115 bronze, 34 silver, 26 gold) in 11 domains on an asset-and-service spine (`ict_asset_id` mapped to
`business_service_id`; incidents as `security_incident_id`): 131 core and 14 anchors universal, and per industry telco
6 overlays and 3 anchors, financial services 7 and 2, energy and utilities 7, health care 5 (overlays 14%). Four
overlays, the first horizontal with health care. Top 100 use cases (universal 52, 12 per industry). bindings.yaml: 48
bound, 13 pending (the health pack was in build), 18 standard-only, 7 gaps, 67 equivalents, 13 horizontal links. What
it taught:

- **Industry floors scale with the number of overlays** (section 6): min(15, (100 - 40 - 12) / overlays). Agree them
  at Phase 0 and write them as each sector's `floor`.
- **The function-record equivalents rule.** When the horizontal's function is itself a corporate function the verticals
  already model (FS DP574 ICT assets, DP575 register of information, DP576 incidents under DORA; E&U DP277 incidents),
  the horizontal masters those function records in its core, and the vertical products become **equivalents** in
  `bindings.yaml`, not anchors. "Never re-master an industry entity" still holds for the industry's own entities
  (customers, network elements, OT assets, medical devices), which stay anchors. Keep the verticals' key names
  (`ict_asset_id`, `business_service_id`, `security_incident_id`) and map any format difference in the crosswalk.
- **Defend, never profile.** Cyber's form of protection-never-targeting: staff monitoring serves security
  investigations only and never scores people (no use case ranks workers); exploit detail stays with the security
  personas (`restricted_readers`, section 5); secret values never enter a product (only their metadata); threat
  intelligence keeps its TLP label. Written into the author, review and use-case briefs, and checked by the reviewers.
- **`restricted_readers`** (section 5) is the security twin of `pii_readers`.
- **The leaner review plan** (chosen when compute was short): 8 strong-model cluster reviews over merged clusters
  (the universal core in six, the four industries by two experts: telco with energy, banking with health) instead of
  12, and 4 use-case expert reviewers instead of 6, then the model-level review. Measured: the 8 cluster reviews revised 142 of 175 products and the 4
  use-case reviews revised 97 of 100. Quality held (0 fail, 0 cycles, 0 canon warnings), but merged clusters left more
  outside-cluster items to the orchestrator. Record the skipped depth as a deferred deep-review phase in `STATE.md`
  (split-cluster re-review, two more use-case reviewers, a second model-level review) so it is not lost.
- **Lifecycle view.** The sponsor chose the NIST CSF ring, the website could draw only the customer lifecycle, so the
  pack went live with `lifecycle_view: false` (section 8); the CSF ring is a website follow-up.
- **The website's grid test was wrong.** It assumed every horizontal serves consumers (B2C); cyber serves every
  essential entity. The website test now checks the business-only grid against consumer horizontals only, and the
  illustrative placeholder for a cyber horizontal was replaced by the real one.

## 14. Lessons for the next horizontal (after cyber)

- Work in a git worktree when the main checkout is busy (SKILL.md "Before you start").
- Freeze every taxonomy id, the lens review's additions included, before the first author starts (reference/08
  section 3f); keep a batch-to-agent map; file review notes by product id.
- Check at Phase 0 whether a vertical already masters the function's own records (the equivalents rule above).
- Give use-case authors the lanes' nuance lines (`show_batch.py` prints them since 1.7.0) and make every metric
  request name its use case (`apply_metric_requests.py --attach`).
- Ask whether the website can draw the horizontal's lifecycle before promising the lifecycle view.

## 15. When a vertical lands after its horizontals (telecom, 1 December 2026)

Four horizontals (cvm-marketing, contact-centre, cyber-resilience, hr-workforce) were live before a Telecommunications
vertical existed, so their telco rows were `standard-only` (a TM Forum entity) or `gap`. The vertical's release
re-binds them: it is part of the vertical's run, not a later chore. Plan a bindings research lane in S1 (rows with the anchor, the vertical's feed and the columns needed, plus any joins
to related packs), with its own local brief.

- **One binding agent per horizontal**, run in parallel. It reads sections 4, 11 and 13; its pack's `STATE.md`, bindings and
  anchors; the vertical's frozen index and definitions; and the vertical's own anchors of the horizontals, so the two
  directions agree. It edits its own pack only.
- **Re-bind** each `standard-only` and `gap` row to the vertical product that masters the record (the book of record),
  and only to a product of a release (R1 or R2), never the Backlog. Write the entry in the form the builder parses (for
  example `telecom DP001 Customer Account Register (current version, CDC)`) and keep the industry code (`TELCO`). A
  row that no vertical product fits stays `gap` or `standard-only` with a precise reason. Never force a binding.
- **`build_bindings.py` learns the new pack** and checks every bound id and name against the vertical's frozen index
  (`products_index.txt`), not its catalogue, which lists only the live release until the next is generated. It fails on
  an id not in the index, a name that does not match, or a Backlog id, and `--check` proves the file is current.
- **`mapping` of anchor keys.** Where the anchor's key differs from the vertical's, map it in `mapping` (or the `note`):
  telecom maps `subscription_id` to `product_holding_id` (with a TEL prefix), contact-centre `porting_request_id` to
  `port_request_id`, `network_incident_id` to `service_disruption_id` and `resource_id` to `industry_asset_id`. Code
  mappings go in the `note` (contact-centre DP001 maps telecom DP141's dunning steps to its own codes).
- **Horizontal links.** Where another horizontal masters the record, bind to that horizontal, never to a vertical
  product, and never bind one record twice: telco calls, chats and complaints are mastered by contact-centre DP031 and
  DP060, so CVM's telco interaction rows bind there.
- **Equivalents.** Where a vertical product already does part of a horizontal product's job, add it to `equivalents`
  after reading both products (telecom candidates: contact-centre DP067 against telecom DP159, statutory compensation;
  CVM DP091 against telecom DP084). Add only what is true.
- **Text.** Update the anchors' `upstream_systems`, `taxonomy_lineage`, description and column text that said
  "standard-only" or "no telco pack". Change no column name, type, key, metric or measure.
- **A patch release per horizontal, with its gates:** its generator, `build_bindings.py` and `--check`,
  `check_product.py --all` with the pack's flags, `validate_pack.py --fluid` and `check_repo.py`. Bump the patch
  version and add a dated line to its `STATE.md`. The orchestrator then runs `tools/build_index.py` (the horizontals'
  index and catalogue digests are stale until it does) and the site checks with `--previous` (reference/07).
- **Refresh its gap register** in the same release: `gap_register.json`, then `build_library_data.py --today <the
  pack's research date>` and `build_repo_research.py`, and diff the result. Cyber's G01 still said "no telecom pack" and
  G16 that roaming data was held nowhere.
- **Route "vertical change needed" items** from the binding logs to the vertical's cluster reviewers, or to its central
  pass if they have finished; a binding agent never edits the vertical. Telecom: once DP265 carried the ITU-T X.736
  alarm types, cyber DP170 was bound to it.
- **The telecom results** (logs `workbench/<pack>/review/telco-rebinding-2026-12-01.md`): cvm-marketing 1.1.3, 25
  standard-only to 28 bound; contact-centre 1.0.1, 22 standard-only to 37 bound and 1 gap; cyber-resilience 1.0.2, 14
  standard-only and 1 gap to 27 bound; hr-workforce 1.0.1, 6 standard-only and 3 gap to 20 bound and 1 gap.

**A vertical the horizontals never knew (Shipping and Logistics, 14 Dec 2026).** Telecom's horizontals had telco rows
(standard-only) to re-bind; the four horizontals had no shipping rows at all, so the ring adds an industry overlay:
- the orchestrator fixes one industry id and code for all horizontals before the binding agents start
  (`shipping-logistics`, `SHIPPING_LOGISTICS`) and each pack adds the code to every `industry_code` list it holds
  (contracts enforce the list: CVM 116 columns, contact-centre 109, cyber 110, HR 56);
- one key convention across the horizontals for keys minted from the vertical's records (`'SL-' || <vertical key>`);
  the orchestrator relays the first agent's convention to the others by message (cyber and HR both minted an incident key
  for the same record until aligned);
- add a row only where the industry truly keeps the record; a row no product holds is a `gap` with the reason; the
  vertical's privacy rulings bind the horizontal (parcel recipients never reach CVM; tachograph data never reaches HR
  pay or scores; injury rows carry counts, never `worker_id`);
- "Shipping change needed" items go to the vertical's central pass by message as each log lands (47 rows: 27 bound,
  20 gap; the central pass added four columns to the parcel shipper account and widened four products);
- refresh every gap text in each horizontal that names the vertical or an older one (two horizontals still said "No telco
  pack exists" two weeks after telecom went live).


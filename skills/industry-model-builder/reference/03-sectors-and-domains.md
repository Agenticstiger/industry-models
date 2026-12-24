# 03. Sectors, data domains, subdomains and functional areas

Four different groupings are in play. Mixing them up was the most common source of confusion in the Financial Services
build, so name each one precisely and keep each in its own field.

| Grouping | What it is | Where it lives | Financial Services | Tower Management |
|---|---|---|---|---|
| **Sector** (business type) | A business a large operator runs, with its own customers, P&L and often its own regulation | use case `segment`; website "sectors"; `industry.yaml sectors` | 12 sectors plus cross-industry (retail banking, mortgages, cards, commercial, transaction banking, CIB, markets, custody, wealth, asset management, insurance, leasing) | one business; the sectors could be business lines (colocation, build-to-suit, power as a service) or omitted |
| **Data domain** | Who owns the system of record; a product belongs to exactly one | contract `domain`, `metadata.businessContext.domain`, contract id segment, website "domains" | 14 | 6 (A to F) |
| **Subdomain** | An owning team inside a domain | `metadata.businessContext.subdomain`, `labels.owner-team` | 104 | 1 to 3 per domain |
| **Functional area** | The kind of work a use case is (customer, pricing, risk, operations...) | use case `domain` in the research data, shown as "area" on the website | 12 | 3 to 4 |
| **Function folder** | The Command Centre domain team a use case belongs to | `use-cases/<function>/`, `metadata.function` | 11 (legacy, not aligned to the 14 data domains) | commercial, esg, finance, ops |

**Rule for new packs:** make the function folders the data-domain slugs (or their owning-team slugs). The Command
Centre then has one vocabulary across the catalogue lens, the domain registry and the use cases.

## 1. Sectors

Derive them from how the industry earns money and how it is regulated:

1. List the revenue lines and regulated activities from the dossier (licences, permissions, distinct supervisors).
2. Merge lines that share customers, systems and regulation; split those that do not.
3. Add **cross-industry** for corporate functions that run in every sector (HR, finance, procurement, technology,
   data, ESG). Use cases owned there carry `also_serves` lists naming the sectors where they bite hardest.
4. Test it: would the head of each sector recognise the use cases filed under them as theirs, and miss nothing
   obvious? This test exposed the Financial Services holes: insurance had one data product and HR had none.

Omit sectors when the industry is one business (a TowerCo, a single utility type). The website then shows domains directly.

Each sector in `industry.yaml` needs:
- an `id` slug;
- a `name`;
- a `short` label of up to 16 characters;
- an `icon` key (see `reference/01-output-contract.md` section 5);
- a one-sentence description;
- the coverage floor for ranking (default 5 use cases).

## 2. Data domains

Derive them from the systems of record and the reference model, not from the org chart:

1. Start from the reference model's top-level areas: SID's Customer, Product, Service, Resource, Party and Enterprise for
   telco; BIAN's business areas for banking; IEC CIM packages for utilities.
2. Group products by the system that is the system of record for them. A domain is something one data-owner
   organisation could run.
3. Add the platform domains every industry needs: reference and master data; risk, resilience and data governance;
   regulatory reporting and financial control; and, where relevant, ESG and climate.
4. Size check: 8 to 15 domains for a large industry, 4 to 8 for a focused one. No domain should hold more than 20% of the
   products. Every domain needs at least one consumer-aligned product, or say why not.
5. Independent review. One lens per major capability area asks: does any capability have no home? Does a domain mix
   unrelated systems? Is a layer too thin? Financial Services started with 7 domains from its source taxonomy. The
   review re-cut them into 14, separating lending, treasury, financial crime, cards, post-trade, wealth and insurance,
   and ESG, because capabilities had no home.

Each domain in `industry.yaml` needs:
- `id` (a slug, also the contract id segment);
- `title` (one exact string, used everywhere; never a variant spelling);
- `short` (at most 24 characters, for small spaces);
- `icon`;
- `summary` (one paragraph of 40 to 80 words for the website, written for a reader in the industry);
- `owner_team` (slug);
- `value_stream`;
- `reference_areas` (the reference-model areas it covers);
- an `order` for the website: what a reader meets first (customers, products, channels), plumbing last.

## 3. Subdomains

A subdomain is one owning team's estate inside a domain: typically 3 to 15 products, with one owner team slug
(`<pack-prefix>-<subdomain-slug>`, for example `fs-loan-book-core`). Name them by capability, not system
("Loan Book Core", not "T24 extracts"). Financial Services needed 104; a focused pack needs one to three per domain.

## 4. Functional areas for use cases

Keep the list stable across industries so the library is comparable, and swap in industry-specific areas only where
the generic one does not fit. The Financial Services list:

`customer-and-front-office` · `product-and-pricing` · `credit-and-underwriting` · `risk-and-capital` ·
`finance-and-control` · `treasury-and-liquidity` · `operations-and-servicing` · `compliance-and-financial-crime` ·
`technology-and-resilience` · `data-and-governance` · `people-and-workforce` · `sustainability`

For telco, replace `credit-and-underwriting` and `treasury-and-liquidity` with `network-and-service-operations` and
`wholesale-and-partners`, for example. Record the choice in `industry.yaml areas`, with a short label for each area.

## 5. Coverage matrix

Use cases are placed on a sector × functional-area grid. Each use case is counted once, where it is owned, and in
"reach" mode it is counted again in every sector it also serves. Products are placed by data domain. The website
derives a sector's domains from the products its use cases need, so every number traces back to a named use case.
Coverage rules for ranking are in `reference/06-use-case-library.md`.

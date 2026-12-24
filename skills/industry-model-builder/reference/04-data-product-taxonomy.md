# 04. The data-product taxonomy

The taxonomy is the list of products, each with its domain, subdomain, layer, grain, primary key and upstream
products, fixed before any contract is written. Mistakes here (a key without a date, a master in the wrong layer, one
identifier with two meanings) multiply across every contract that references them, so settle them first.

## 1. What counts as a data product

A governed table, stream, API, file, time series, graph or feature set with an owner, a grain and named consumers. Not
a report template, a process, a team or a tool. If you cannot write "One row per ..." for it, it is not a product yet.

## 2. Layers

| Layer | `productType` | Holds | May reference |
|---|---|---|---|
| Bronze | SDP, source-aligned | what one system of record emits: messages, events, extracts, master records as the source holds them | bronze only |
| Silver | ADP, aggregate | mastered, conformed, joined, domain-modelled: books of record, golden records, registers, positions | bronze and silver |
| Gold | CDP, consumer-aligned | analytics, KPIs, regulatory returns, scores, agent-facing views | any layer |

References never point upward. A bronze product that needs a silver master means the master is in the wrong layer or
the column belongs elsewhere. Financial Services left 168 upward references and 12 cycle-forming references undeclared
because its masters (counterparty, customer demographics, org unit, the data mesh index) sat in silver and gold while
bronze products joined to them. Decide each master's layer from who must reference it:
- an identity master that source products need (party, customer, account, instrument, site, asset) goes in bronze,
  as the source-aligned master;
- golden-record consolidation goes in silver, and bronze products never reference it.

## 3. Masters and identifiers first

1. List every shared identifier from the dossier (customer, party, account, contract, product, instrument, site, asset,
   meter, subscriber and so on).
2. Give each **one owning product** (its book of record), whose primary key is that identifier alone (or the identifier plus
   an effective date for versioned masters; see below).
3. Give each **one meaning**. Financial Services used `product_id` for both a financial product and a data product,
   `contract_id` for a loan contract and a data contract, and `account_id` for four kinds of account. Prefix the variants
   (`data_product_id`, `data_contract_id`, `gl_account_id`, `deposit_account_id`).
4. Record the registry in `industry.yaml keys`: identifier, meaning, owning product, format, standard.

**Versioned masters.** If a master is keyed on identifier plus `valid_from` (SCD2), other products will join on the
identifier alone, and those joins cannot be declared as OSI relationships (389 such joins in Financial Services). Either
give the master a current-view port keyed on the identifier alone, or key the master on the identifier and keep history in
a separate product.

**Snapshot keys.** Any product whose grain is "as at a date" needs that date in its primary key. Check this against the
declared grain, not by pattern. A product of "latest status per goal" does not need it; "one row per line per end-of-day
valuation date" does.

## 4. Building the list, domain by domain

1. **Capability map.** For each domain, list 30 to 60 capabilities the industry must run, from the reference model, the
   regulatory calendar and what large operators actually run.
2. **Products per capability.** For each capability, name the bronze sources, the silver books of record and the gold outputs it
   needs. Reuse before adding. One product can serve many capabilities.
3. **Taxonomy rows.** Write each product as: `id` (DPnnn, dense per pack), `name` (Title Case, distinct), `tier` (Source,
   Aggregate or Consumer), `layer`, `domain`, `subdomain`, `grain` ("One row per ..."), `pk` (column list), `description`,
   `upstream` (product ids, same or lower layer), `standards`, `regs`.
   Once a product is written and reviewed, its definition is the truth for its inputs: rebuild the row's `upstream`
   from the definition's `consumes` and foreign-key owners and mark it `upstream_source: definition` (a `_written_inputs` helper in the local taxonomy script). Review logs then need no hand edits to rows.
4. **Sizing.** The size follows the evidence, not a quota. Financial Services: 608 products, typically 40 to 100 per domain, with a
   few thin, focused domains. Tower Management: 170, one industry slice deeply specified. For a new large industry, plan
   150 to 300 products in the first release (all P1 capabilities), then extend.

## 5. Independent gap review

Before authoring, run reviewers who did not write the taxonomy, one per lens, with `templates/taxonomy-lens-brief.md`.
Financial Services used eight lenses:
- balance sheet;
- ESG and climate;
- financial crime, conduct and customer lifecycle;
- lending and credit;
- markets;
- payments and channels;
- resilience and governance;
- wealth and funds.

Each lens:
1. builds its capability map and marks each capability `covered`, `partial` or `missing` against the existing ids;
2. proposes at most 25 additions, each with a priority:
   - **P1**: a regulator-level or board-level need, or a widely referenced foundation;
   - **P2**: clearly valuable;
   - **P3**: nice to have;
3. proposes tweaks (rename, re-tier, move, merge, split, retire, extend), with the reason for each;
4. notes structural problems with the domain split.

Merge the lens outputs into `research/proposal.json`. Drop duplicates of existing products, then decide with the sponsor.
Financial Services: 479 capabilities mapped (116 covered, 138 partial, 225 missing) and 196 additions proposed (98 P1, 77
P2, 21 P3). The 98 P1 additions were built, and three months later they carried 42% of all the data-product references
in the top 100 use cases. That is the evidence the review was worth it.

Keep the unbuilt P2 and P3 items: the use-case research (Phase 6) re-ranks them by demand.

## 6. Files

- `workbench/<pack>/taxonomy.json`: the rows above.
- `workbench/<pack>/products_index.txt`: one line per product, `id|name|tier|layer|domain-or-section|subdomain|pk=col,col`.
  Every worker reads it to resolve references, so it must stay current.
- `workbench/<pack>/research/proposal.json`: the lenses, coverage, additions, tweaks and structure notes.

# Curation rules for product-level alignment

These are the rules the AI curators, the independent AI verifiers and the AI judge all used, in the same words, when
they aligned the data products of a pack to the terms of a published standard. They are published so that a
subject-matter expert can see what a mapping claims and correct it. See [`README.md`](README.md) for the method.

Every mapping made under these rules is pending subject-matter-expert review. If you find a wrong one, please open an
issue with the Standards-mapping correction template.

## The task

Align ONE data product at a time to ONE term of the standard's term list (the pinned index under `standards/`).
Each product comes with: its name, layer (bronze = source-aligned, silver = curated, gold = consumer or aggregate),
grain (what one row is), description, business key, key terms (hints for key columns), foreign-key terms (terms its
foreign keys point at) and the standard citations in its own contract.

First decide what ONE ROW of the product is (read the grain first). Then pick the single best term and predicate.

| predicate | use when |
|---|---|
| `skos:exactMatch` | one row is one instance of the term, same concept and scope (a current-state register of that entity) |
| `skos:closeMatch` | one row is one instance of the term with a small difference: a version or change-history of the entity, a periodic snapshot of one entity's state (one row per entity per date), or a slightly narrower or wider scope |
| `skos:broadMatch` | one row is an instance of a MORE SPECIFIC kind of thing than the term (the term is broader), for example a microwave hop register against a generic resource |
| `skos:narrowMatch` | one row is an instance of a BROADER concept than the term (rare) |
| `skos:relatedMatch` | rows are not instances of the term, but EACH row is keyed by exactly one instance of the term: events, measurements, scores or forecasts about one instance (the grain reads "one row per <term instance> per ..." or "one row per event on a <term instance>") |
| `sssom:NoTermFound` | nothing in the term list fits as an instance or as a close subject; prefer this over a weak `relatedMatch` |

A product counts as aligned when its best predicate is exact, close, broad or narrow. `relatedMatch` is "related, not
aligned". `NoTermFound` is a decision too.

## Rules

- Use ONLY ids that appear in the term list. Never invent an id.
- If the term itself is a record or event type (for example a usage record, an alarm, a trouble ticket, an
  appointment), rows that are such records are instances of it.
- Foreign-key terms are what a product REFERENCES, not what it IS: a product with a `customer_id` column is not a
  Customer unless one row is a customer.
- Gold-layer aggregates, scores and KPIs: `relatedMatch` only when each row is keyed by one instance of the term.
  Aggregates across many instances, or rows keyed by something the term list lacks (a partner, a month, a region, a
  rule), are `NoTermFound`.
- A product that merely REFERENCES the term (a foreign key, a mention in the description) is `NoTermFound`, not
  `relatedMatch`.
- Rules, policies, eligibility or relationship tables ABOUT a term are `NoTermFound` unless the term list has a term for
  that rule or relationship.
- Pick the most specific term that fits: an order line is not the order. A status-change history of an entity is
  `closeMatch` to the entity unless the list has an event-record term for it, in which case that term.
- For a secondary standard, decide only for the products the brief lists; never guess for the others.
- One decision per product.
- Confidence: exact 0.95, close 0.85, broad 0.75, narrow 0.75, related 0.6, NoTermFound 0.8.
- Evidence: 25 words at most, citing the grain or name words that decided it. For `NoTermFound`, say what the row is
  and why no term fits.

## Clarifications from the judge

The judge settled every disagreement between a curator and a verifier. These readings of the rules came out of that
work and apply from here on.

1. **"Keyed by" means one instance of the term.** The row's subject is one instance of the term. Extra qualifier keys
   (time, period, type, a scoping entity) are allowed beside it. Rows whose key lacks a term instance, or that
   aggregate across instances, are `NoTermFound`.
2. **Outcomes, clocks and scores versus views.** A table with its own key and a foreign key to X, holding outcomes,
   clocks or scores for X, is `relatedMatch` to X. A view that carries X's own attributes, one row per X, is
   `closeMatch`.
3. **Specific kind and version history together.** When a row is both a more specific kind of the term and a version
   history, `broadMatch` wins.
4. **Type class and occurrence class.** Where an ontology has both a type class and an occurrence class (for example
   FIBO `*LifecycleEvent` and `*LifecycleEventOccurrence`), rows of actual events take the occurrence class.
5. **Generic catch-all terms.** Generic terms (for example FHIR Task, Device or Account; TM Forum Resource) are
   acceptable as `broadMatch` when no specific term exists.

## Output

One JSON object per line, with these keys:

```json
{"product_id": "DP001", "predicate": "skos:closeMatch", "object_id": "tmf666:BillingAccount", "confidence": 0.85, "evidence": "...", "curator": "<label>"}
```

For `NoTermFound` use `"object_id": "sssom:NoTermFound"` and `"predicate": "skos:exactMatch"` (the tooling writes the
row as `sssom:NoTermFound` with no term).

## Verification and judging

A verifier receives the same rules and the same product facts, but not the curator's decision, and decides blind. When the
verifier's decision differs from the curator's, the judge reads both with the rules and writes the final decision, with
its evidence. Items that no verifier saw but that the judge reviewed carry the label `AI judge`.

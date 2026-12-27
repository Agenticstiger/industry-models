# Standards alignment (`tools/align`)

Each pack's data products are mapped to the terms of a published standard (FHIR for health care, TM Forum Open APIs for
the telecom packs, FIBO for financial services, and so on). The mappings are SSSOM files, one per pack and standard, in
`<pack>/alignment/`.

**Every mapping is pending subject-matter-expert review.** The checks below make the mappings consistent and
reviewable; they do not make them correct. If you find a wrong one, please open an issue with the Standards-mapping
correction template. A mapping states a relationship between names and identifiers. It is not a certification, and no
standards body has reviewed or endorsed it.

## Method

1. **Heuristic candidates** (`propose.py`). From a pinned index of the standard's identifiers it proposes column-level
   rows (a column that is a standard's term, such as a key) and first product-level candidates from names, business keys
   and citations in the contracts. These are machine proposals with a low confidence.
2. **AI curation** (`dossier.py`, `apply_curation.py`). AI curators read one dossier per product (grain, business key,
   description, candidate terms) and decide one term and one predicate for each product, or `sssom:NoTermFound`, under
   the written rules in [`CURATION_RULES.md`](CURATION_RULES.md). Their decisions replace the heuristic product-level
   rows; the column-level rows stay.
3. **Blind AI verification.** Independent AI verifiers re-decide, without seeing the curator's answer, every product the
   curator aligned, plus a sample of at least 10% of the other decisions.
4. **Judge settlement.** An AI judge settles every disagreement and writes the final decision. Products that no verifier
   saw but that the judge reviewed are labelled as judge-reviewed.

Human rows (`semapv:ManualMappingCuration`, `semapv:MappingReview`) are never overwritten by any of these steps.

## SSSOM columns

| column | meaning |
|---|---|
| `subject_id`, `subject_label`, `subject_category` | the product (`<prefix>:DP001`, category `product`) or a column (`<prefix>:DP001.column`, category `column`) |
| `predicate_id` | `skos:exactMatch`, `closeMatch`, `broadMatch` (the term is broader), `narrowMatch` (the term is narrower) or `relatedMatch` |
| `object_id`, `object_label` | a term of the pinned standard index, or `sssom:NoTermFound` |
| `mapping_justification` | `semapv:LexicalMatching` (heuristic), `semapv:BackgroundKnowledgeBasedMatching` (AI curation), `semapv:ManualMappingCuration` or `semapv:MappingReview` (a human) |
| `confidence` | 0 to 1 |
| `comment` | the evidence for the decision |
| `mapping_tool` | `AI-assisted curation` for AI rows |
| `author_label` | the curator label |
| `reviewer_label` | `AI verifier` (the verifier agreed), `AI verifier (disagreed; judge final)` (the row is the judge's final decision after a disagreement), `AI judge` (no verifier saw it; the judge decided), empty (not reviewed) |

The file header records the mapping set, license, date and the pinned version of the standard, and says that the AI rows
are pending subject-matter-expert review.

## The stable rule

`check_alignment.py` writes `<pack>/alignment/coverage.json` and fails on any structural error (unknown term,
unknown product, duplicate row, a product both aligned and without a term, stale coverage file).

A standard is `stable` when the gates pass and ALL of these hold:

- **(a)** every in-scope product has a decision (decided is 100%);
- **(b)** every aligned claim (exact, close, broad or narrow) has a review row: the verifier agreed, the verifier
  disagreed and the judge's final decision is the row, or the judge reviewed it;
- **(c)** the other decisions (related and no term found) have a review sample of at least min(30, their count).

A pack is `stable` only when its primary standard is. Anything else is `preview`. Aligned percentage is information
about how much of a pack a standard describes; it is not a quality bar, because many products (operational logs,
aggregates, policies) have no term in a standard.

`coverage.json` also records, for information only: `agreement_aligned` and `agreement_rest` (the share of reviewed
products on which the verifier agreed with the curator before the judge), and the number of judge-settled and
judge-only products. A low agreement means the judge changed many decisions; the final rows are the judge's.

A standard configured with `scope: decisions` (a secondary standard that covers only some products, for example OMOP
CDM for health care) has in scope only the products its decisions list.

## Commands

```
propose.py          --pack P --standard S                       # heuristic candidates (needed once, writes the column rows)
dossier.py          --pack P --standard S --out DIR                     # one dossier per product for the curators
apply_curation.py   --pack P --standard S --decisions D.jsonl [--review R.jsonl]
check_alignment.py  [--pack P] [--write]                        # the gate; --write refreshes coverage.json
```

Review lines are `{"product_id", "verdict": "agree"|"disagree"|"judge", "final": {...}}`; `disagree` and `judge` carry
the judge's final decision. Validate the files with `sssom validate <file>` (sssom-py) in addition.

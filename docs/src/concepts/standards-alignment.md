---
title: Standards alignment
description: How products are mapped to published standards with SSSOM, what stable and preview mean, and how the mappings are reviewed.
---

# Standards alignment

Each pack maps its data products to the terms of a published standard of its industry: FHIR for Health Care, TM Forum
Open APIs for the telecom packs, FIBO for Financial Services, and so on. The mappings are
[SSSOM](https://mapping-commons.github.io/sssom/) files, one per pack and standard, in `<pack>/alignment/`.

**Every mapping is pending subject-matter-expert review.** The checks make the mappings consistent and reviewable. They
do not make them correct. A mapping states a relationship between names and identifiers. It is not a certification, and
no standards body has reviewed or endorsed this repository.

## SSSOM predicates

| Predicate | Meaning |
|---|---|
| `skos:exactMatch` | The same concept. |
| `skos:closeMatch` | Very close, not identical. |
| `skos:broadMatch` | The standard's term is broader than the product. |
| `skos:narrowMatch` | The standard's term is narrower than the product. |
| `skos:relatedMatch` | Related, with no match relationship. |
| `sssom:NoTermFound` | A decision was recorded: the standard has no matching term. |

Each row also carries a justification, a confidence between 0 and 1, the evidence in a comment, and a reviewer label.
The file header records the mapping set, the date and the pinned version of the standard, and says that the AI rows are
pending expert review.

## Stable and preview

A standard is **`stable`** only when the checks pass and all of these hold:

1. every in-scope product has a recorded decision;
2. every aligned claim (exact, close, broad or narrow) has a review row;
3. the other decisions (related and no term found) have a review sample of at least min(30, their count).

A pack is `stable` only when its primary standard is. Anything else is **`preview`**, including every pack whose
alignment has not started.

`stable` is not a production-readiness rating. The aligned percentage is not a quality bar either: many products
(operational logs, aggregates, policies) have no term in any standard.

## The review method

1. **Heuristic candidates.** Tooling proposes column-level rows and first product-level candidates from a pinned index
   of the standard's identifiers. These are machine proposals with a low confidence.
2. **AI curation.** AI curators read one dossier per product and decide one term and one predicate, or no term, under
   written rules.
3. **Blind AI verification.** Independent AI verifiers re-decide, without seeing the curator's answer, every product the
   curator aligned, plus a sample of at least 10% of the other decisions.
4. **Judge settlement.** An AI judge settles every disagreement and writes the final decision.

Human rows are never overwritten. An AI verifier is a check, not a sign-off. The full method and the commands are in
[`tools/align/README.md`](https://github.com/Agenticstiger/industry-models/blob/main/tools/align/README.md).

## Where the numbers are

Each pack's `alignment/coverage.json` is written by `tools/align/check_alignment.py` and holds the aligned, related and
no-term counts, the review figures and the status. The [pack pages](../packs/index.md) render it. If you find a wrong
mapping, see [Propose a standards-mapping correction](../guides/correct-a-mapping.md).

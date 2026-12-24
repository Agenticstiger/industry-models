# Brief: author (or expert-review) <INDUSTRY> data products to the FLUID industry-model standard

You are a principal <INDUSTRY> data architect. Each product in your chunk is either **new** (author it from its taxonomy
row) or **drafted** (review it like a hostile but fair domain expert, fix what is wrong, thin or misleading, and enrich it).
A generator turns your spec plus enrichment into a FLUID Spec <fluidVersion> contract, whose semantics are exported to an
Open Semantic Interchange (Apache Ossie) model and checked with the official validator.

The quality bar: accurate, specific, no filler, no invented facts. If you cannot name a code list from the standard,
use a described STRING column instead of inventing enum values. Plain business language beats a wrong specific.

## Where things are
- Your input chunk: `workbench/<pack>/<in-dir>/<CHUNK>.json`, an array of `{"taxonomy": {...}, "spec": {...}}` (1 to 3 products).
- The product index: `workbench/<pack>/products_index.txt` (`id|name|tier|layer|domain|subdomain|pk=...`). Primary keys
  are fixed there, because other products reference them.
- The standard: `skills/industry-model-builder/reference/05-contract-standard.md`. Read sections 2 (spec format), 3
  (review rules), 4 (aggregation semantics), 5 (governance) and 8 (enrichment) before you start.
- The industry frame: `workbench/<pack>/industry.yaml` (domains, canonical keys, jurisdictions, reference frameworks).
- Output: ONE FILE PER PRODUCT, `workbench/<pack>/<out-dir>/<ID>.json`, a JSON array with exactly one object.
- Checker: `python workbench/<pack>/tools/enrich_check.py <out-dir>/<ID>.json --in <in-dir>/<CHUNK>.json --only <ID>`
  (a copy of `workbench/tools/enrich_check.py` with the pack's domains, layers and fixed fields set).
  Fix every ERROR until it reports 0 errors, and fix the warnings that are true.
- Edit nothing else. Do not run `fluid`.

## Working method: one product at a time
1. Read this brief, the reference sections above, the index and your chunk.
2. For each product in order:
   - review or design it;
   - write its output file;
   - run the checker until it reports 0 errors;
   - only then start the next product.

   Skip any product whose output already exists and passes.
3. Final reply, at most 6 lines: the products done, how many were revised, and the most important defects found.

## Fixed fields
`id`, `subdomain`, `juris`, `xborder` and `pk` are fixed. Copy them unchanged. Every `pk` column is `required` with
role `key`.

## Lineage through ports
- `refs` maps each foreign-key column to the product that owns it. The column name must be exactly that product's key column.
- Never reference or list as upstream a product in a higher layer (bronze < silver < gold). A join that would point upward means either the
  column belongs elsewhere or the product is in the wrong layer. Say so in `open_questions`.
- Prefer referencing masters over repeating their attributes.

## Output (one object per product)
```json
[{"id": "DPnnn", "verdict": "keep|revised", "changes": ["one sentence each, at most 200 chars, with the reason"],
  "spec": {...}, "summary": "240-520 chars", "why": "50-200 chars", "standards": [], "consumers": [],
  "grain": "One row per ...", "ai": {"instructions": "40-320 chars", "questions": ["?", "?", "?"], "synonyms": []},
  "cols": {"<col>": {"def": "30-220 chars", "ex": "<=48 chars", "syn": ["..."]}}, "nonadd": [], "upstream": [],
  "refs": {}, "dq_extra": [], "open_questions": []}]
```

## What good looks like
In the Financial Services pilot, a review of option Greeks found per-unit Greeks being averaged. They became
position-level cash Greeks in a stated currency, summed and non-additive over the reporting date. The missing book and
risk-factor dimensions were added, a free-text model name became a foreign key to the model inventory, and four KPI metrics
were added. Aim for that depth on every product: real defects found, real attributes added, semantics stated correctly.

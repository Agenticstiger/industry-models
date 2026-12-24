<!-- Template for a run's brief (kept in the pack's local working folder).
     Instantiate it per pack: replace <pack> and <INDUSTRY>, rewrite the reference-operator paragraph from pack.yaml
     referenceInstitution, pick two to four exemplar products of your own pack, and keep every rule. -->

# Brief: write <INDUSTRY> use cases to the repository standard (skill industry-model-builder v1.1.0, Phase 6)

Today is <DATE>. You are a TowerCo strategy and data lead writing business use cases for the <INDUSTRY> industry
model (`<pack>` pack). Each use case becomes a `fluid.dev/optimizer/v2` YAML file that the Command Centre
imports and the fluidfabric.eu library shows: the problem, the data products it needs, the product metrics that show it
works, and a value model a CFO would accept. Your use cases are given in your task prompt (slugs).

The reference TowerCo (pack.yaml `referenceInstitution`): Carrowmast, a fictional independent
tower company in Ireland with about 1,600 sites, about EUR 31 million of tenancy revenue a year, grid power with standby generators
and batteries, and Atlantic storms as the main hazard. Size every value model for it, in **EUR**.

## Read first
1. `skills/industry-model-builder/reference/06-use-case-library.md` section 8 (the item rules and value-model patterns).
2. Two existing Tower use cases in full, the house style: `tower-management/use-cases/finance/site-profitability-triage.usecase.yaml`
   and `tower-management/use-cases/operations/fuel-theft-detection-and-dispatch.usecase.yaml`.
3. `skills/industry-model-builder/templates/usecase-batch.json` (the batch format; its examples are from Financial Services).
4. For each of your use cases, its research record in `workbench/<pack>/usecases/merged/library.json`
   (`use_cases[]` by slug: problem, value, sponsor, drivers with dated sources, dps with roles, gaps) and the products'
   metrics, printed by:
   ```bash
   cd <repo>
   python skills/industry-model-builder/scripts/show_batch.py \
     --workdir workbench/<pack>/usecases --repo . --pack <pack> --start 0 --end 100 | grep -A12 "<slug>"
   ```
   Product definitions with every column and metric: `workbench/<pack>/products/DPnnn.json` (published) and
   `workbench/<pack>/products-staging/new/DPnnn.json` (new). Until the new contracts are generated,
   show_batch.py prints NONE for them: read their metric names from the JSON.

## What to write: one batch file, one key per use case
`workbench/<pack>/usecases/repo_authoring/batch<NN>.json` (your batch number is in the prompt):

```json
{"<slug>": {
  "name": "Sentence case, as in the existing files",
  "fn": "<function folder>",
  "sponsor": "an executive role",
  "problem": "one or two neutral third-person sentences, at most 35 words",
  "ctx": "Sentence one: which data the model already holds (name products in words, not ids). Sentence two: how combining it creates the value.",
  "dps": [["DPnnn", "required", "what it supplies"], ["DPnnn", "optional", "..."]],
  "metrics": [["Display name", "DPnnn", "<metric name the product declares>", "unit", "up|down"]],
  "value": ["cost_saving", 12, 0.5, [drivers], "formula"],
  "regs": ["the binding instruments by their legal names"]}}
```

Rules:
- **fn** is the use case's business function, one of: `commercial`, `real-estate`, `operations`, `energy`, `esg`,
  `finance`, `connectivity`, `hse`, `workforce`, `governance`. Use the folder in the library's `repo_path` unless it is
  clearly wrong (say why in your final reply).
- **dps**: 3 to 6 products, at least one required, the most important first. Use the research record's products, and
  replace or add from `products_index.txt` where a v2 product fits better. Every ref must be in the catalogue.
- **metrics**: 1 to 3. **The metric must be declared in that product's semantics** and the product must be in `dps`.
  Prefer the metric that moves when the use case works (a count of breaches, a leakage amount, a cycle time).
  If no product declares a fitting metric, do not invent one: write it into `metric_requests` (below) and use the
  best existing metric meanwhile.
- **value**: `[type, horizonMonths, confidence, drivers, formula]`; type `revenue`, `cost_saving`, `risk_reduction` or
  `productivity`; horizon 12 (18 for one-off programmes); confidence 0.4 to 0.6. A driver is `[id, label, unit, example]`
  (a fact the TowerCo supplies: sites, tenancies, litres, invoices) or `[id, label, unit, [low, likely, high],
  basisType, basis]` with basisType `assumption`, `published` or `observed`; a `published` basis names its source and
  figure (use the research record's dated drivers). At least one example driver; every driver used in the formula.
  Keep estimates honest for a company of this size: a single use case worth more than EUR 1 million a year needs a
  published basis.
- **regs**: name the binding instruments (for example "Regulation (EU) 2024/1309", "IFRS 16 Leases", "ICNIRP 2020
  guidelines", "Regulation (EU) 2016/679"), only those the research record or a primary
  source supports. If none binds, leave the list empty: never invent one, and never add one only to clear the
  checker's warning (the warning is information, not a target).
- **problem** and **ctx**: third person, plain English, no marketing. Never "we" or "our".

**metric_requests** (only if needed), a top-level key `"_metric_requests"` in your batch:
`[{"product": "DPnnn", "name": "snake_case", "type": "simple", "measure": "<existing measure>", "filter": "<SQL on its columns>", "desc": "...",
  "use_case": "<slug>", "label": "<display name>", "unit": "...", "direction": "up|down", "replaces": "<stand-in metric, if any>"}]`
or `{"type": "ratio", "numerator": "...", "denominator": "..."}` (measures or metrics of that product). The orchestrator
adds approved requests to the product, regenerates and runs `apply_metric_requests.py --attach`, which cites the new
metric in the use case you name (replacing the stand-in): so always name it, or the metric lands uncited.

## Check, then reply
```bash
python skills/industry-model-builder/scripts/check_usecase_batch.py \
  --workdir workbench/<pack>/usecases --repo . --pack <pack> \
  --products workbench/<pack>/products --products workbench/<pack>/products-staging/new \
  workbench/<pack>/usecases/repo_authoring/batch<NN>.json
```
Fix every error until it reports `fail 0`. Fix warnings that are true. Edit nothing else; do not run emit_usecases.py.

Final reply, at most 6 lines: the use cases written, the check result, any metric requests, and any use case whose
research you think is weak (and why).

# 06. The top 100 use cases

Data products say what data exists; use cases say why anyone would pay for it. The library is the top 100 data and AI
use cases for the industry. They are chosen on evidence, placed on a sector × functional-area grid, and each one names the
products, metrics, value logic and regulations behind it. Financial Services is the worked example: 15 lanes, 170
candidates, 151 after merging, 100 ranked, 506 sources checked with none dead, and 29 model gaps
(`financial-services/use-case-research/`).

## 1. Workdir

Everything lives in `workbench/<pack>/usecases/`. The scripts in `skills/industry-model-builder/scripts/` read it:

```
industry.yaml (one level up)   sectors, areas, lanes, labels
products_index.txt             the product index (copy from the taxonomy)
existing_slugs.txt             use cases already in the repo, one `<function>/<slug>` per line
briefs/                        RESEARCH_BRIEF.md and the per-lane scope lines
out/<lane>.json                one file per research lane
curation.json                  hand decisions: aliases, classify, rename, drop, hold, pin
gap_register.json              the curated model-gap register
repo_authoring/batch*.json     the use cases written to repo standard (section 8)
repo_authoring/problems*.json  optional problem-statement rewrites
contract_updates.json          metrics to add to contracts (section 8)
merged/                        generated: validation, candidates, top100, matrix, sourcecheck, library
.urlcache/                     generated, never committed (hundreds of MB)
```

## 2. Research lanes

Run two kinds of lane, in parallel. Each lane returns 8 to 12 use cases.
- **Functional lanes** (wave 1): one per major business function. Financial Services ran six: credit, financial crime
  and conduct, payments, markets, risk and capital, treasury.
- **Sector lanes** (wave 2): one per sector or group of small sectors, plus a **cross-industry** lane for HR, finance,
  procurement, technology, data and ESG. These find what the functional lanes miss. In Financial Services they found
  that insurance had one data product, HR had none, and leasing had none.

Every lane gets `templates/research-lane-brief.md` with its scope line. The brief fixes the JSON shape:

```json
{"lane": "<lane>", "verdict": "3-5 sentences: what drives value now, what to fund first",
 "use_cases": [{"slug": "kebab-case", "name": "Title Case", "function": "<function>",
   "segment": "<sector id>", "domain": "<functional area>", "also_serves": ["<sector ids>"],
   "domains": ["<data domains>"], "problem": "1-2 sentences", "value": "1-2 sentences, quantified only with a source",
   "sponsor": "executive role", "drivers": [{"what": "...", "date": "when it bites", "url": "https://..."}],
   "data_products": [{"ref": "DPxxx", "role": "what it supplies"}], "signals": "why it ranks, one sentence",
   "maturity": "proven|emerging", "score": 1, "sources": ["https://..."]}],
 "could_not_verify": ["what could not be confirmed, and every model gap: data a use case needs that no product holds"]}
```

Rules for the lanes:
- Reuse an existing slug when the use case is the same one. Name 3 to 6 real product ids each.
- Write model gaps into `could_not_verify`, starting the line with `MODEL GAP -`.
- When web search runs out, fetch known primary pages directly.

## 3. Check every source (after the last lane lands)

```bash
python skills/industry-model-builder/scripts/check_sources.py --workdir workbench/<pack>/usecases
```

It fetches each unique URL once into `.urlcache/`. The statuses are:
- `ok`: the page returned readable text;
- `dead`: 404 or 410; a dead link is excluded from scoring;
- `blocked`: the site refuses automated fetches; unverified, not wrong.

Then it looks for each driver's anchors (regulation numbers, policy-statement ids, article numbers, figures) on the
cited page. Read every `missing` by hand. Most are formatting ("SR letter 21-8" against "SR 21-8"). Some point at a
landing page instead of the document that holds the figure: flag those in the research README.

## 4. Merge, curate, rank

```bash
python skills/industry-model-builder/scripts/merge_usecases.py --workdir workbench/<pack>/usecases --industry workbench/<pack>/industry.yaml
```

- **Merge.** The same slug, after stripping a `function/` prefix, merges. So does a hand alias in `curation.json aliases`, and a name
  token overlap (Jaccard) of 0.6 or more. Merged items union their drivers, sources, products and `also_serves`, and each extra lane adds
  0.5 to the score.
- **Curate every item by hand.** `curation.json classify` sets each use case's `[segment, area, [also_serves]]`.
  Functional lanes do not classify, and sector lanes sometimes misfile. Look for near-duplicates the token match misses
  (for example "Historic lending redress" and "Motor finance commission redress") and alias them, with a `rename` that names both.
- **Curate a live library (a point release).** Reviewers' drop-or-merge suggestions are applied in the authoring batches
  and in `curation.json`: `drop` (with the reason) for a retired use case, `aliases` merged -> kept plus a `rename` for a
  merge, the merged entry deleted from its batch, and `gap_register.json` repointed from merged slugs (they stop being
  candidates). Set `ranking.target` to the authored count and list every researched but unauthored candidate in `hold`
  (with the reason): a cell freed by a merge otherwise lets a held candidate displace an authored use case. On equal
  evidence the alias target is the base record of a merge; a higher-scoring alias source still becomes the base, and
  only `rename` fixes its name (its problem and value text stay the source's). Delete `<pack>/use-cases/` before
  re-emitting so retired files disappear, and list them under "Retired in <version>" through
  `research_readme_extra.md`: a Command Centre that imported them keeps them, because its importer never deletes.
- **A later release of a live library (R2; 1.8.0).** Ranking to the target again can take published use cases off the
  website: the telecom R2 re-rank to 100 would have removed 14 live, reviewed ones. List every published use case in
  `curation.json pin` (`{"<slug>": "<reason>"}`). `merge_usecases.py` takes pinned use cases first, before the floors;
  they count towards the caps and the target, and a pin on a dropped, held or unknown slug is printed as NOT RANKED.
  Raise any floor that R1 lowered (telecom IoT, 4 back to 6).
- **A target above 100 is the sponsor's decision.** Put the evidence in front of them: the pinned live use cases plus
  the strongest new ones that score at or above the weakest live evidence score. Set `ranking.target` in `industry.yaml`
  to the answer. Telecom went to 120 on 1 December 2026 (100 live and 20 new), the first pack past 100; the library
  review of 8 December 2026 decides whether other packs follow.
- **Restore later-release products to authored use cases.** An R1 use case leaves out the products that are not in R1
  (telecom kept the list in `usecases/r1_removed_refs.json`: 79 references in 59 use cases). When those products are
  written, two restorer passes (a fast model; batches 01 to 10 and 11 to 20) add them back
  (with a local R2 use-case brief):
  - each product gets a role that says what it supplies, and is `required` only if the use case cannot run without it;
  - the use case keeps 3 to 6 products (to add a seventh, drop the weakest optional one and say so);
  - a better metric the product declares may replace a weaker one, never a use case's only proof;
  - the value model stays, unless the product changes what can be proven;
  - each restorer logs one line per use case.

  Then one use-case expert review checks the restored and the new use cases together (telecom U3: the 20 new use cases,
  the 42 that got 58 references back, and the 3 that the R1 review had called weak for lack of R2 products).
- **Score:** `evidence = analyst score × 2 + dated drivers with live links (max 4) + distinct live sources × 0.5 (max 6
  sources) + 1 if proven + 0.5 for each extra lane`.
- **Coverage rules:**
  - each sector gets a floor of its top 5, where the evidence supports it;
  - each functional area gets a floor of 3;
  - no sector × area cell holds more than 6;
  - cross-industry holds at most 32;
  - the rest fill by evidence to 100.
- **Tiers:**
  - tier 1 scores 18 or more: a binding, dated obligation and strong corroboration;
  - tier 2 scores 16 to 17.5;
  - tier 3 scores below 16.

  The score mixes counts with each lane's own rating, so present tiers, not a precise league table.
- **Horizontal packs** (reference/11): the universal row (`cross-industry`) carries about half the library, so its
  cells fill faster than a vertical's. Raise `cell_cap` (11 for CVM) and set `cross_cap` so the industry floors stay
  whole; in CVM a cap of 9 had blocked two 14-point trust use cases while 9-point ones ranked.
- **Before writing (releases):** list each ranked use case's products that are not written yet. Pull a use case's
  core product forward (fast-model author, one strong-model review) or swap the use case; never publish one that can measure only
  proxies (Health Care R1: 8 of 100).
- **Tier 1 by hand:** `merge_usecases.py` adds 0.5 per extra lane even when the merged items share a lane, and does not
  check the 18-month rule below; read every tier-1 item and its dates until the script counts distinct lanes.
- Re-run after every curation change. The output prints the counts by sector and by area, and anything below floor.

## 5. The gap register

Collect the `MODEL GAP` notes, then curate them into themes in `gap_register.json`. Each gap has:
- an `id`, a `theme`, the `gap` itself and the `business_types` it affects;
- the `use_cases` it touches;
- its matches in the taxonomy backlog (`research/proposal.json`, the unbuilt P2 and P3 items);
- a `status`: `new`, `partly in backlog`, `in backlog` or `fix existing`.

Rank the gaps by how many top-100 use cases they touch. This turns the backlog into a build order. In Financial Services, 38 backlog
items turned out to have use-case demand, and 5 themes (insurance, HR, leasing, intermediaries, pricing) were new.

## 6. The library data and deliverables

```bash
python skills/industry-model-builder/scripts/build_library_data.py --workdir workbench/<pack>/usecases --industry workbench/<pack>/industry.yaml
```

This writes `merged/library.json`: the merged library the website builder reads (`reference/01-output-contract.md` section 5),
plus the statistics. Deliverables for the sponsor:
- a Word document (house style: `workbench/tools/build_docx.js`);
- an interactive page with the matrix, a filterable library, the gaps and the method (share it only with the reviewers);
- a short review note to the maintainers.

## 7. What makes a strong library (checks before you rank)

- Every sector looks complete to the person who runs it, not clever.
- Corporate functions appear: HR, finance close, tax, procurement and third parties, technology resilience, data
  governance and ESG.
- Each tier 1 use case has a binding obligation dated within roughly 18 months, or a quantified loss with a primary source.
- The use cases that need data the model lacks are named, not dropped. They are the build list.
- Use cases that depend on the newest products show whether the last taxonomy review paid off (in Financial Services, 91 of
  100 used at least one of the 98 products added in September).

## 8. Writing use cases to the repository standard

Repository use cases are `fluid.dev/optimizer/v2`, checked by `tools/check_packs.py` and read by the Command Centre
importer. Write them as authoring batches (`templates/usecase-batch.json`). Then:

```bash
python skills/industry-model-builder/scripts/emit_usecases.py --workdir workbench/<pack>/usecases --repo . --pack <pack>
```

Each item carries:
- **`name`**: sentence case, as in the existing files ("Credit early warning").
- **`fn`**: the function folder (the data-domain slug for new packs; see `reference/03-sectors-and-domains.md`).
- **`sponsor`**: a role, not a person.
- **`problem`**: one or two neutral, third-person sentences of at most 35 words. Lanes write in the first person ("We..."), so rewrite.
- **`ctx`** (`businessContext`): two sentences. First, which data the model already holds; second, how combining it creates the value.
  Say plainly when a needed product does not exist yet.
- **`dps`**: 3 to 6 rows of `[ref, required|optional, role]`. At least one must be required. Names come from the catalogue automatically.
- **`metrics`**: rows of `[name, product, metric, unit, up|down]`. **The metric must exist in that product's
  semantics**, and the product must be one of the use case's products. List them with `scripts/show_batch.py`. If no
  product declares a fitting metric, add one to the contract (below).
- **`value`**: `[type, horizonMonths, confidence, drivers, formula]`. The types are `revenue`, `cost_saving`, `risk_reduction` and
  `productivity`. A driver is either `[id, label, unit, example]` (the organisation supplies it) or
  `[id, label, unit, [low, likely, high], basisType, basis]` (`assumption`, `published` or `observed`; a `published`
  basis names the source). There must be at least one example driver. Every driver must be used, and the estimate must be positive and ordered.
- **`regs`**: the regulations by their legal names.

Value-model patterns that pass review. Size them for the reference institution in `pack.yaml`, and widen that description if
a use case needs a business it lacks (say so in the hand-over):

| Pattern | Formula |
|---|---|
| Handling time | `items * minutes / 60 * cost_per_hour * share_avoided` |
| Effort | `fte * annual_cost_per_fte * effort_saved_share` |
| Unit cost | `volume * unit_cost * saved_share` |
| Credit or operational loss | `exposure * loss_rate * loss_avoided_share` |
| Penalty avoided | `penalty_size * probability_reduction` |
| Retention or margin | `balances * retention_uplift * net_margin` |
| Conversion | `starts * completion_uplift * value_per_customer` |
| Capital | `rwa * rwa_reduction_share * capital_ratio * cost_of_equity` |
| Liquidity or funding | `buffer * reduction_share * carry_cost` |
| Combined | the sum of two of the above, when the use case clearly has both |

Use a confidence of 0.4 to 0.6, a horizon of 12 months (18 for one-off remediation programmes), and keep ranges honest.

**Adding a metric to a contract.** Write it in `contract_updates.json` and apply it:

```bash
python skills/industry-model-builder/scripts/apply_contract_updates.py --workdir workbench/<pack>/usecases --repo .
```

The patcher inserts text into the semantics block only and proves nothing else changed. House conventions:
- use `count_distinct` on a key (there is no `count`);
- write boolean filters as `flag = true` (lower case);
- give every metric an owner (the contract's owner team);
- check that every filter value is a real code in the column's rule;
- wrap descriptions without breaking at hyphens.

Then update `catalogue.csv` (`measures` and `kpi_metrics`; the file uses CRLF line endings), regenerate the OSI model, and re-run every contract gate.

**In a generated pack** (compact definitions, as Telco Towers): authors write a `_metric_requests` list in their batch
instead of touching contracts, `scripts/apply_metric_requests.py` adds each request to the product definition after
`check_product.py` passes it (logging applied, already declared or rejected), and the generator is re-run. A request
names the use case it serves and the row to cite (`"use_case"`, `"label"`, `"unit"`, `"direction"`, and `"replaces"` for
the stand-in used meanwhile): `apply_metric_requests.py --attach` then adds the row, and without it the script lists
every landed metric that no use case cites (1.7.0; in cyber 17 of 18 had been left uncited). A request that a later
release supersedes (a better product now proves the case) moves from `_metric_requests` to
`_metric_requests_superseded` in its batch, with a `superseded` reason; the script reads only `_metric_requests`, so it
stops listing the metric as NOT CITED (telecom DP054, superseded by the R2 funnel DP061; 1.8.0). A request the
pre-check rejects goes to `_metric_requests_rejected` with its reason. Authors can
start before the contracts exist (and while the cluster reviews run): `check_usecase_batch.py --products <definitions folder>` works without the pack's catalogue and reads metric names from the
definitions; re-run it without `--products` against the generated contracts before emitting.

**Regulations.** Name only instruments that bind the reference institution, supported by the research record or a primary
source, without article numbers you could not read. Never add one to clear the checker's warning. Before emitting,
normalise names across batches to one spelling per instrument (keep the map, for example
a local `regulation_names.json`). The 80% bar suits regulated industries; an industry where
much of the value is commercial may set its own bar in `industry.yaml` `bars`, with the reason (`reference/10`).

**Currency.** Value models are in `industry.yaml` `currency` (EUR when absent); `build_library_data.py` carries it into
`library.json` and `emit_usecases.py` writes it.

**Never edit the hand-written use cases** in the pack without being asked. Put fresh evidence for them in the research folder.

**Plan use-case batches by product readiness.** A batch whose use cases need a product that is not defined yet
drops it (CVM batches dropped the churn and uplift scores while those were being authored). Group batches by the
products they need and launch each when its products exist, or re-attach the research products after (horizontal
retention and cross-sell use cases rest on the universal gold scores).

**The website shows the authored products.** `build_repo_research.py` replaces each authored use case's research-lane products with the `dps` of its batch, so the library the site reads matches the repository YAML (1.4.0).

**Then:** `python tools/check_packs.py`, `python tools/build_index.py`, `python tools/build_index.py --check`,
`python -m pytest tests -q`, and `scripts/build_repo_research.py` for the research folder.

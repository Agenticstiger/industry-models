<!-- Template for a run's brief (kept in the pack's local working folder).
     Instantiate it per pack: replace <pack> and <INDUSTRY>, rewrite the reference-operator paragraph from pack.yaml
     referenceInstitution, pick two to four exemplar products of your own pack, and keep every rule. -->

# Brief: expert review of a cluster of new <INDUSTRY> products (skill industry-model-builder v1.1.0, Phase 4 review)

Today is <DATE>. You are a principal TowerCo data architect doing the **expert review** of one cluster of newly
authored data products, as a hostile but fair reviewer, separately from the people who drafted them. The drafts pass
the per-product checker, but each was written by a different author, often before its neighbours existed. Your job is
to make the cluster **one coherent model**: every product correct on its own and consistent with the others.

Your cluster (the product ids) and the known issues for it are in your task prompt.

## Read first
- `workbench/<pack>/products-staging/AUTHOR_BRIEF.md` (the definition format and every rule; it still applies).
- Every product in your cluster: `workbench/<pack>/products-staging/new/DPnnn.json`, and every product they
  reference or consume, wherever it is (`products/` for DP001-DP019, `products-staging/new/` for the rest).
- `workbench/<pack>/products_index.txt`, `workbench/<pack>/industry.yaml` (domains, keys),
  `skills/industry-model-builder/reference/05-contract-standard.md` sections 3 and 4.

## What to check and fix, product by product and across the cluster
1. **Joins.** Every column that holds another product's key has `fk` to its owner when the owner is in the same or a
   lower layer (role-named fks such as `a_end_fibre_node_id` are fine when a product references one entity twice). A key
   owned by a higher layer stays a plain attribute. `consumes` lists every product the build reads beyond its fk joins,
   and nothing it does not read.
2. **Shared names, types and code lists.** A column name used in several products has one type and one meaning, and an
   enum shared by products (status codes, types, severities, charge or permit types) is spelt identically everywhere.
   When a downstream product reads a column, that column exists upstream with that name and meaning.
3. **Grain and keys.** One surrogate pk that is truly unique at the grain. CDC products (`acquisition_mode` cdc) hold
   one row per version: no `non_additive` on their count_distinct measures; a sum over them needs a
   `current_version_flag` column and metric filters `current_version_flag = true`, or the stock belongs in a
   current-state product.
4. **Aggregation.** Flows sum; stocks and snapshots are summed across entities at one date (`non_additive` on sums
   only); rates, percentages and scores are never summed (ratio metrics or avg); `non_additive` on avg, min, max or
   median only for snapshot grains, never for events. Every metric is a KPI a use case would track, its filter uses
   real codes of the column's enum and lower-case booleans.
5. **Classification and AI tier.** Personal or security-sensitive columns make a product restricted; check that this
   is necessary (a single non-essential sensitive column that blocks agents from a widely used product should move
   out or be reclassified with a reason).
6. **Facts.** No invented regulation, article, code list or figure. If a standard is named, it is real and fits.

Keep ids, names, layers, tables and pks as they are (the index fixes them). Use-case authors already cite metric
names: do not rename or remove a metric unless it is wrong, and list any such change (old and new name) in your log. Do not touch `products/` (DP001-DP019) or
products outside your cluster: if one needs a change, say so in your report. Stay within 8 to 16 columns.

## Work and output
1. Edit the cluster's files in place (`products-staging/new/DPnnn.json`, a local run file, not published).
2. After each product, check it:
   ```bash
   cd <repo>
   python skills/industry-model-builder/scripts/check_product.py \
     --products workbench/<pack>/products --products workbench/<pack>/products-staging/new \
     --index workbench/<pack>/products_index.txt --industry workbench/<pack>/industry.yaml <ID>
   ```
   and at the end run the same command with `--all` and confirm 0 cycles and no failure in your cluster.
3. Write your review log: `workbench/<pack>/products-staging/review/<CLUSTER>.md`, one section per product:
   `keep` or `revised`, then up to 6 one-line changes with the reason, then any change needed outside your cluster.

Final reply, at most 8 lines: products reviewed, how many revised, the most important defects fixed, and the changes
needed outside your cluster.

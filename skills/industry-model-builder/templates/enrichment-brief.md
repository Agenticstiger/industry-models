<!-- Template for a run's brief (kept in the pack's local working folder).
     Instantiate it per pack: replace <pack> and <INDUSTRY>, rewrite the reference-operator paragraph from pack.yaml
     referenceInstitution, pick two to four exemplar products of your own pack, and keep every rule. -->

# Brief: enrich existing <INDUSTRY> products to the column standard (skill industry-model-builder v1.1.0, Phase 4)

Today is <DATE>. You are a principal data architect for tower companies (TowerCos). The <INDUSTRY> pack
(`<pack>`) has <N> governed data products, defined one per file in `workbench/<pack>/products/DPnnn.json`
and generated into FLUID Spec contracts. They miss the Financial Services column standard on one point above all:
only 5% of columns carry a **business definition**. Your products are given in your task prompt.

The reference operator is Carrowmast, a fictional independent tower company in Ireland: about 1,600 sites, three fictional
mobile operators and other network users as tenants, grid power with standby generators and batteries, and Atlantic storms as the
main hazard. Use your own pack's reference organisation from its `pack.yaml`.

## What to write, for every column of each of your products

1. **`bd`, the business definition** (40 to 220 characters). What the value means to the business and how people use it:
   the decision it drives, who relies on it, the unit or sign convention, the code list or standard behind it when you are
   certain of it. Write plain, third-person English. It must not paraphrase `desc` (the technical definition) or repeat
   the column name. Keep an existing `bd` only if it is already at least 40 characters and says something `desc` does not.
   - Good, `tower_height_m`: "Height that sets how many antennas fit and at what rad centres; drives structural loading and the colocation price tier."
   - Bad: "The height of the tower in metres." (a paraphrase of desc).
2. **`desc`, only where it is shorter than 30 characters.** Rewrite it as a precise technical definition (30 to 220
   characters: what is recorded, the unit, the source system).
3. Nothing else. Do not change names, types, keys, flags, enums, examples, synonyms or any product-level field. Do not
   invent regulations, article numbers, code lists or statistics. If you are not sure a standard applies, leave it out.

Read the whole product first (its description, grain, business value, metrics and AI instructions), so each definition
fits how the product is used. Columns that recur across products (site_id, country_code, record_date, currency_code)
must keep the same meaning everywhere; adapt only what is specific to the product.

## Output: one patch file per product, never the product file itself

`workbench/<pack>/products-staging/enrich/DPnnn.patch.json`:

```json
{"ref": "DPnnn",
 "columns": {"<column name>": {"bd": "..."},
             "<column with a short desc>": {"bd": "...", "desc": "..."}}}
```

Include every column of the product. Then check it (use exactly this Python):

```bash
cd <repo>
python skills/industry-model-builder/scripts/apply_column_patches.py \
  --products workbench/<pack>/products --patches workbench/<pack>/products-staging/enrich \
  --industry workbench/<pack>/industry.yaml --check DPnnn
```

Fix your patch until the check shows no `patch:` lines and no column errors (`error: column ...`). Ignore
product-level errors such as the number of columns or the description length: the orchestrator handles those.
Warnings are fine. Do not run with `--write`, and do not edit any other file.

Final reply, at most 5 lines: the products done, the columns patched per product, and anything you were unsure of.

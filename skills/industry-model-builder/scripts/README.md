# Use-case pipeline scripts

These scripts turn research-lane JSON into the ranked use-case library, the repository YAML, contract metric additions
and the research folder. They are driven by `workbench/<pack>/industry.yaml` and work in
`workbench/<pack>/usecases/`. Python 3.9 or later with PyYAML (`show_batch.py` also imports the repo's `tools/packlib.py`).

**Taxonomy and products (generated packs, from the first large extend run):**

```bash
P=<pack>; W=workbench/$P; S=skills/industry-model-builder/scripts
python $S/list_proposals.py --research $W/research/out --industry $W/industry.yaml --json $W/research/proposals.json
#   ...write $W/research/taxonomy_draft.py (rows with `from` and inputs; drops with reasons) and run it...
python $S/build_taxonomy.py --pack-dir $W --taxonomy $W/research/taxonomy.json --proposals $W/research/proposals.json
python $S/check_product.py --products $W/products --products $W/products-staging/new --index $W/products_index.txt \
    --industry $W/industry.yaml <ID>            # per product, then --all (references, layers, cycles, one name one meaning)
python $S/apply_column_patches.py --products $W/products --patches <dir> --industry $W/industry.yaml --check|--write
python $S/lineage_readers.py --defs $W/products-staging/new [--write]   # a release's central pass: readers in taxonomy_lineage
python $S/check_key_registry.py --industry $W/industry.yaml --index $W/products_index.txt --defs $W/products-staging/new   # Phase 3 and before each release
python $S/sync_taxonomy_from_written.py --workbench $W [--write]   # after a release's central pass: taxonomy upstream and sectors
python $S/map_needs.py --research $W/research/out --taxonomy $W/research/taxonomy.json \
    --proposals $W/research/proposals.json --out $W/usecases/out     # lane needs -> product ids, before the merge
python $S/check_usecase_batch.py --workdir $W/usecases --repo . --pack $P [--products <definitions>] <batch files>
python $S/apply_metric_requests.py --batches $W/usecases/repo_authoring --products $W/products --industry $W/industry.yaml \
    --index $W/products_index.txt --log $W/usecases/metric_requests_applied.json
```

**The use-case pipeline.** Run them from the repository root, in this order:

```bash
P=<pack>; W=workbench/$P/usecases; I=workbench/$P/industry.yaml
S=skills/industry-model-builder/scripts

python $S/check_sources.py      --workdir $W                     # fetch every cited URL (cache: $W/.urlcache, never committed)
python $S/merge_usecases.py     --workdir $W --industry $I       # validate, merge, curate, score, rank to 100
#   ...edit $W/curation.json (aliases, classify, rename, drop, hold) and re-run until every item is curated...
#   ...write $W/gap_register.json from merged/gaps.json...
python $S/build_library_data.py --workdir $W --industry $I --backlog workbench/$P/research/proposal.json
python $S/show_batch.py         --workdir $W --repo . --pack $P --start 0 --end 10   # what each product's contract can measure
#   ...author $W/repo_authoring/batch*.json (templates/usecase-batch.json) and $W/contract_updates.json if needed...
python $S/apply_contract_updates.py --workdir $W --repo . --pack $P   # only if a use case needs a new metric
python $S/emit_usecases.py      --workdir $W --repo . --pack $P  # write the v2 YAML (use --check to compare with disk)
python tools/check_packs.py && python tools/build_index.py && python tools/build_index.py --check
python $S/build_repo_research.py --workdir $W --industry $I --repo . --pack $P
python $S/validate_pack.py $P --fluid                             # FLUID schema + fluid validate, after every generation
python $S/repoint_audit.py . --pack $P                            # identity audit, at any time
python $S/post_run_review.py --repo . --pack $P --industry $I --gates   # LAST STEP OF EVERY RUN (reference/10)
```

| Script | Reads | Writes |
|---|---|---|
| `check_sources.py` | `out/*.json` | `merged/sourcecheck.json`, `.urlcache/` |
| `merge_usecases.py` | `out/*.json`, `curation.json`, `products_index.txt`, `existing_slugs.txt`, `merged/sourcecheck.json` | `merged/validation.json`, `candidates.json`, `top100.json`, `matrix.json`, `gaps.json` |
| `build_library_data.py` | `merged/*`, `gap_register.json`, the backlog | `merged/gap_register.json`, `merged/library.json` |
| `show_batch.py` | `merged/library.json`, the pack's contracts | prints only; the lane's industry nuance lines (1.7.0) |
| `apply_contract_updates.py` | `contract_updates.json` | the pack's contracts (semantics block only) |
| `emit_usecases.py` | `repo_authoring/batch*.json`, `problems*.json`, `merged/library.json`, `catalogue.csv` | `<pack>/use-cases/<function>/<slug>.usecase.yaml` |
| `build_repo_research.py` | `merged/library.json`, the batches, `contract_updates.json`, `research_readme_extra.md` | `<pack>/use-case-research/` |
| `repoint_audit.py` | the pack's contracts | prints; `--json` for the full table |
| `list_proposals.py` | lane `products` | prints; `--json` proposals with ids, groups and needs |
| `build_taxonomy.py` | `taxonomy.json`, the proposals, `products/` | `products_index.txt`, `products-staging/taxonomy/<ref>.json` |
| `map_needs.py` | lane files, `taxonomy.json`, the proposals | `usecases/out/<lane>.json` with needs as product ids, `unmapped_needs.json` |
| `check_product.py` | definitions, `industry.yaml`, the index | prints; `--json` results |
| `apply_column_patches.py` | definitions, `<ref>.patch.json` | definitions (wording only) |
| `check_key_registry.py` | industry.yaml `keys`, products_index.txt, optional definitions and CANON_NOTES | every join key's owner is keyed on it; GS1 examples (SSCC, GTIN, GLN) carry valid check digits; exit 1 on a finding (1.11.0, from the shipping S3 run) |
| `sync_taxonomy_from_written.py` | `--workbench`, the written definitions | rewrites each taxonomy row's `upstream` (consumes plus fk targets) and `sectors` from the reviewed definitions; `--write` to apply (1.11.0) |
| `lineage_readers.py` | definitions (`--defs`), their `consumes` | prints the count of `taxonomy_lineage` texts missing build readers; `--write` appends "; also read by DPxxx" (1.8.0, from the telecom R2 central pass) |
| `check_usecase_batch.py` | batches, `merged/library.json`, contracts or definitions, `industry.yaml` kind | prints; the horizontal nuance sentence is not counted, and each file is counted once (1.7.0) |
| `apply_metric_requests.py` | batches' `_metric_requests`, definitions | definitions, the log; NOT CITED list, and with `--attach` the use-case rows (1.7.0) |
| `validate_pack.py` | the pack's contracts, `schemas/fluid-schema-0.7.6.json` | prints; `--fluid` adds `fluid validate` on the local engine (1.6.0) |
| `postreview_fix.py` | definitions after a review wave | definitions (key examples by format, CDC uniqueness, subdomains, index); `*_code` keys exempt (1.6.0); same-family contextual examples left alone and `--dq-only` (1.7.0) |
| `post_run_review.py` | the pack's contracts and use cases, the previous review | `workbench/<pack>/review/metrics-<date>.json`, `post-run-review-<date>.md`; `--ci` prints a summary for every pack |

Regression test: on the financial-services worked example (its working folder is not published), `merge_usecases.py` reproduces the committed
top 100 exactly, and `emit_usecases.py --check` reports 0 of the 74 files differing. Run both after changing a script.

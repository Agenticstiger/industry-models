# Installing the Industry Model Builder skill

This folder (or an archive of it) is `skills/industry-model-builder/` from the Industry-Models repository
(GitHub `Agenticstiger/industry-models`). The live copy in the repository is
canonical. Improve the skill there, not in a copy.

The skill is written to run inside a clone of that repository, because its paths (`workbench/`, `tools/`, the packs)
are repository paths.

## Claude Code
- **In a clone of the repository:** copy (or symlink) this folder to `.claude/skills/industry-model-builder/` in the
  clone, or into your user-level skills folder, so that `industry-model-builder/SKILL.md` exists there. Then open a
  Claude Code session in the clone and ask it to use the industry-model-builder skill, for example to build a
  Utilities model. The repository does not ship a `.claude/` folder, and `.gitignore` leaves yours out of version control.

## Any other AI coding tool
Give it repository access and point it at `AGENTS.md` in the repository root, which points to `skills/industry-model-builder/SKILL.md`.
Or paste `SKILL.md` and ask it to follow the method, reading the `reference/` chapters as each phase needs them.

## What is inside
- `SKILL.md`: the method (ten phases with exit gates), quality bars and vocabulary.
- `reference/`: eleven chapters (the output contract, research, sectors and domains, taxonomy, the contract standard, use cases, gates, orchestration, lessons, the post-run review, industry horizontals).
- `templates/`: `industry.yaml`, `pack.yaml`, the briefs, the use-case authoring batch and `STATE.md`.
- `scripts/`: the taxonomy, product, use-case and review scripts (Python 3.9 or later with PyYAML; see `scripts/README.md`).
- `CHANGELOG.md`: versions and the lessons log. Add an entry after every run.

## What works in a bare clone

A clone of the repository has the packs, the tools and the skill, but not the authors' local working folders
(`workbench/<pack>/research/`, `products-staging/`, `review/`, `usecases/`, `STATE.md`). These work without them:

- Validate a contract or a pack with the Forge Engine (`fluid validate`; see the README Quick start).
- Every gate in [`CONTRIBUTING.md`](../../CONTRIBUTING.md#running-the-gates): `.github/scripts/check_repo.py`,
  `tools/check_semantics.py`, `tools/check_packs.py`, `tools/build_index.py --check`, `tools/align/check_alignment.py`,
  `tools/readme_table.py --check`, `workbench/tools/trace_lineage.py` and `pytest tests`.
- `scripts/repoint_audit.py` (identity audit of a pack) and `scripts/post_run_review.py` (the quality review of a pack).
- `scripts/check_product.py` and `scripts/validate_pack.py`, on the generator definitions a pack publishes under
  `workbench/<pack>/` (`--help` lists the inputs; `check_product.py` also reads a pack's `industry.yaml`).
- `scripts/_industry.py`, the loader for `industry.yaml`, and the templates in `templates/`.

These need local run files that a new run creates, and cannot run on a clone alone: the taxonomy, needs-mapping and
dossier scripts (`build_taxonomy.py`, `map_needs.py`, `build_dossier.py`), the proposal and patch scripts
(`list_proposals.py`, `apply_column_patches.py`, `apply_metric_requests.py`) and `sync_taxonomy_from_written.py`.
`scripts/check_sources.py` checks the links in use-case research and needs network access.

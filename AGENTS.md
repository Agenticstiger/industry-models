# AGENTS.md: working in Industry-Models

This repository holds FLUID industry models: industry packs of data-product contracts (FLUID Spec), use cases
(`fluid.dev/optimizer/v2`) and their research. Any AI or person working here should read this first.

## To build, extend or refresh an industry model
Agree a new pack with the maintainers first (the **New industry pack** issue template). To change an existing pack, edit
its source in `workbench/<pack>/` and regenerate; the schemas in `schemas/` and the live packs show the expected form.

## Rules
- Work on a branch and open a pull request. Sign off every commit (DCO, see `CONTRIBUTING.md`).
- Run the gates before committing. The canonical list, exactly as CI runs it (strict validation included), is in
  [`CONTRIBUTING.md`](CONTRIBUTING.md#running-the-gates). Set up with
  `pip install --require-hashes -r requirements/dev.txt`.
- Never edit generated files by hand (`pack-index.json`, `pack.bundle.json`, `pack.catalogue.json`, `use-cases/README.md`).
- Never invent a regulation, code list, statistic or date. Cite primary sources.
- Vocabulary: FLUID Spec, Forge Engine, the `fluid` CLI, data-product-forge, Command Centre (Command Center in code), Outcome Optimiser.

# AGENTS.md: working in Industry-Models

This repository holds FLUID industry models: industry packs of data-product contracts (FLUID Spec), use cases
(`fluid.dev/optimizer/v2`) and their research. Any AI or person working here should read this first.

## To build, extend or refresh an industry model
Follow the skill at [`skills/industry-model-builder/SKILL.md`](skills/industry-model-builder/SKILL.md). It is the method
(ten phases with gates), the contract and use-case standards, the output contract for the Forge Engine, the Command Centre
and the fluidfabric.eu industry library, templates, and the pipeline scripts. Read its `CHANGELOG.md` for the lessons so far,
and add yours when you finish: improving the skill is part of every run.

## Rules
- Work on a branch and open a pull request. Sign off every commit (DCO, see `CONTRIBUTING.md`).
- Run the gates before committing. The canonical list, exactly as CI runs it (strict validation included), is in
  [`CONTRIBUTING.md`](CONTRIBUTING.md#running-the-gates); the tool inventory is in
  `skills/industry-model-builder/reference/07-gates-and-tools.md`. Set up with
  `pip install --require-hashes -r requirements/dev.txt`.
- Never edit generated files by hand (`pack-index.json`, `pack.bundle.json`, `pack.catalogue.json`, `use-cases/README.md`).
- Never invent a regulation, code list, statistic or date. Cite primary sources.
- Vocabulary: FLUID Spec, Forge Engine, the `fluid` CLI, data-product-forge, Command Centre (Command Center in code), Outcome Optimiser.

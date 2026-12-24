---
title: Contributing
description: How to report, propose and send changes to Industry Models, and the rules for content.
---

# Contributing

This page summarises [`CONTRIBUTING.md`](https://github.com/Agenticstiger/industry-models/blob/main/CONTRIBUTING.md), which is the source of truth. By taking part you
agree to the [Code of conduct](./code-of-conduct.md).

## Ways to contribute

- **Report a bug** with the Bug report issue template.
- **Propose a new industry pack** with the New industry pack template before you build anything. The method is in
  [Build a new industry pack](../guides/build-a-pack.md).
- **Correct a standards mapping** with the Standards-mapping correction template. See
  [Propose a standards-mapping correction](../guides/correct-a-mapping.md).
- **Send a pull request.** Fork, branch from `main` and use a prefix such as `feat/`, `fix/`, `docs/` or `chore/`.

## Rules for content

- Never invent a regulation, code list, statistic or date. Cite primary sources.
- Cite standards by name and identifier. Do not copy licensed text, codes or descriptions.
- Never edit generated files by hand.
- Use the repository vocabulary: FLUID Spec, Forge Engine, the `fluid` CLI, data-product-forge, Command Centre.
- Do not put client names, personal data or credentials in any file.

## Set up and sign off

```bash
python3.11 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements/dev.txt
git config core.hooksPath .githooks
```

Every commit must be signed off under the Developer Certificate of Origin: `git commit -s`. The DCO check compares the
whole sign-off line with the commit author's `user.name` and `user.email`.

## Gates and pull requests

Run the gates for what you touched, as listed in [The gates](../reference/gates.md) and the
[canonical list](https://github.com/Agenticstiger/industry-models/blob/main/CONTRIBUTING.md#running-the-gates). Fill in the pull request template and keep a pull
request to one pack or one topic.

## Work on this documentation

```bash
python tools/docs_site.py --write      # regenerate the pack pages and the release notes
cd docs && npm ci && npm run docs:dev   # preview the site
```

The pages under `docs/src/packs/` and `docs/src/reference/release-notes.md` are generated. Edit the packs or
`CHANGELOG.md`, then regenerate.

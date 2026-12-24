<!-- Adapted from CONTRIBUTING.md in Agenticstiger/forge-cli. -->
# Contributing to Industry Models

Thank you for helping. This repository holds industry packs of data-product contracts (FLUID Spec), use cases and
their research. By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Ways to contribute

- **Report a bug**: open an issue with the **Bug report** template.
- **Propose a new industry pack**: open an issue with the **New industry pack** template before building anything. The
  method is in [`skills/industry-model-builder/SKILL.md`](skills/industry-model-builder/SKILL.md).
- **Correct a standards mapping**: open an issue with the **Standards-mapping correction** template, naming the product
  or column, the identifier now mapped, the identifier it should map to, and the primary source.
- **Send a pull request**: fork, branch from `main`, and use a prefix such as `feat/`, `fix/`, `docs/` or `chore/`.

## Rules for content

- **Never invent a regulation, code list, statistic or date. Cite primary sources.**
- Cite standards by name and identifier. Do not copy licensed text, codes or descriptions (see
  [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)).
- Never edit generated files by hand (`pack-index.json`, `pack.bundle.json`, `pack.catalogue.json`,
  `use-cases/README.md`); regenerate them.
- Use the repository vocabulary: FLUID Spec, Forge Engine, the `fluid` CLI, data-product-forge, Command Centre.
- Do not put client names, personal data or credentials in any file.

## Set up

```bash
git clone https://github.com/<you>/industry-models.git && cd industry-models   # your fork
python3.11 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements/dev.txt   # pyyaml, jsonschema, sqlglot, pytest, data-product-forge 0.50.3
git config core.hooksPath .githooks                    # re-validates the contracts a commit changes
export FLUID_OWNER_EMAIL=you@your-company.example      # any address; contracts read the owner from the environment
```

Python 3.10 or later works; CI uses 3.11. `requirements/ci.txt` holds the same tools without the engine.

## Developer Certificate of Origin (DCO)

Every commit must be signed off to certify the [Developer Certificate of Origin 1.1](https://developercertificate.org/):

```bash
git commit -s -m "fix(telecom): correct the TMF633 mapping"
```

This adds a `Signed-off-by: Your Name <you@example.com>` line. The DCO check compares the whole line, so it must match
the commit author's `user.name` and `user.email` exactly. Check them with `git config user.name` and
`git config user.email`.

- **Fix the last commit:** `git commit --amend -s --no-edit`, then push with `git push --force-with-lease`.
- **Fix several commits:** in a fork, add the main repository as `upstream`
  (`git remote add upstream https://github.com/Agenticstiger/industry-models.git`), then
  `git fetch upstream && git rebase --signoff upstream/main` and force-push your branch.
- **Edits in the GitHub web UI:** the web editor does not sign off for you. Type the line
  `Signed-off-by: Your Name <you@example.com>` at the end of the commit message yourself.

## Running the gates

This is the canonical list. It is exactly what CI runs (`.github/workflows/validate.yml` and `alignment.yml`);
the README, `AGENTS.md` and the pull request template point here. Run the gates for what you touched before opening a
pull request, and say which you ran.

```bash
# Contracts (validate.yml: fluid-validate; replace <pack> with the pack you changed)
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh <pack>
source .github/scripts/validation_env.sh && python tools/export_standards.py <pack>

# Governance and semantics (validate.yml: governance-policy, semantic-model)
python .github/scripts/check_repo.py
python tools/check_semantics.py
python tools/export_ossie.py --fetch --check --per-contract

# Use cases, index, tests (validate.yml: use-case-packs)
python tools/check_packs.py
python tools/build_index.py --check
python -m pytest tests -q

# Lineage and identity (validate.yml: lineage-and-identity)
python workbench/tools/trace_lineage.py .
python skills/industry-model-builder/scripts/repoint_audit.py . --pack <pack>

# README table (validate.yml: readme-table)
python tools/readme_table.py --check

# Documentation site (docs.yml): generated pages current, then the site builds with no dead link
python tools/docs_site.py --check
(cd docs && npm ci && npm run docs:build && npm run docs:check-links)

# Generators reproduce the packs (validate.yml: generators): the output must leave git status clean
for defs in workbench/*/products.py; do python "$(dirname "$defs")/generate.py"; done && git status --porcelain

# Standards alignment (alignment.yml)
python tools/standards/fetch.py --only omop-cdm-54 en16931 schemaorg
python tools/standards/build_index.py --only omop-cdm-54 en16931 schemaorg
python tools/standards/build_index.py --check
python tools/align/check_alignment.py
pip install --require-hashes -r requirements/alignment.txt && sssom validate <pack>/alignment/<standard>.sssom.tsv   # each SSSOM file you changed
```

`FLUID_VALIDATE_STRICT=1` is what CI sets for every pack: a warning fails the contract. Validating a whole pack can take
a long time (the first ADP or CDP contract alone can take several minutes); validate the contracts you changed first.
The use-case job also runs an informational review, `python skills/industry-model-builder/scripts/post_run_review.py
--repo . --ci`, which does not fail a pull request.

CI also runs the licence check (`reuse lint`), a secret scan and the DCO check.

## Pull requests

Fill in the pull request template. Keep a pull request to one pack or one topic. A maintainer reviews it; content the
website publishes needs approval from the owners in [CODEOWNERS](.github/CODEOWNERS).

## Licence

Contributions are licensed under [Apache-2.0](LICENSE), as the rest of the repository.

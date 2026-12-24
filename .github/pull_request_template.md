<!-- Adapted from .github/pull_request_template.md in Agenticstiger/forge-cli. -->
## Description

<!-- What does this change, and why? Link the issue if there is one. -->

Closes #

## Type of change

- [ ] New industry pack
- [ ] Change to an existing pack (contracts, use cases, research)
- [ ] Standards-mapping correction
- [ ] Tooling, CI or documentation

## Gates

The canonical list of gate commands, exactly as CI runs them, is in
[`CONTRIBUTING.md`](../CONTRIBUTING.md#running-the-gates). Say which you ran.

- [ ] I ran the gates for what I changed, as listed in CONTRIBUTING (contract validation with `FLUID_VALIDATE_STRICT=1`,
      the repository checks, `python tools/readme_table.py --check` and `python -m pytest tests -q`).
- [ ] Gates I did not run, and why:

## Content

- [ ] I cite primary sources and invented no regulation, code list, statistic or date.
- [ ] I copied no licensed standard text or codes (see THIRD-PARTY-NOTICES.md).
- [ ] I did not edit generated files by hand.

## DCO

- [ ] Every commit is signed off (`git commit -s`) under the [Developer Certificate of Origin](https://developercertificate.org/).

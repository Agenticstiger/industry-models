---
title: Validate a pack as CI does
description: Run the strict validation of a whole pack, or of one contract with the same engine settings as CI.
---

# Validate a pack as CI does

CI validates every contract of a pack with the Forge Engine release the pack pins, in strict mode: a warning fails the
contract. This guide reproduces that run locally. Set up the tools first, as in the [Quickstart](../get-started/README.md).

## A whole pack

```bash
FLUID_VALIDATE_STRICT=1 bash .github/scripts/validate_contracts.sh <pack>
```

Replace `<pack>` with a folder name from the [pack overview](../packs/index.md), for example `contact-centre`. The script
sources `.github/scripts/validation_env.sh`, names the pack's products as the reference allowlist and validates the
contracts in parallel. Success ends with a line such as:

```text
contracts: 148 | pass: 148 | pass with advisory warning: 0 | FAIL: 0
```

Validating a whole pack can take a long time. The first ADP or CDP contract (the `silver/` or `gold/` folder) alone can take several minutes.
Validate the contracts you changed first.

## One contract, with CI's settings

```bash
source .github/scripts/validation_env.sh
export FLUID_QUALITY_REFERENCE_ALLOWLIST="$(fluid_pack_product_ids <pack>)"
fluid validate --strict <pack>/<layer>/<file>.fluid.yaml
```

Without the allowlist, SDP (`bronze/`) contracts fail `--strict` on their foreign-key rules, because they consume nothing.

## Validate on every commit

```bash
git config core.hooksPath .githooks
```

The hook in `.githooks/pre-commit` re-validates the contracts a commit changes.

## The rest of the gates

Contract validation is one of several gates. The governance policy, the semantic model, the use cases and the index
have their own checks. [The gates](../reference/gates.md) summarises them, and the canonical commands are in the
[Contributing guide](https://github.com/Agenticstiger/industry-models/blob/main/CONTRIBUTING.md#running-the-gates).

## Troubleshooting

- **`fluid: command not found`.** Activate the virtual environment where you ran `pip install --require-hashes -r
  requirements/dev.txt`.
- **A failure about the owner email.** Set `FLUID_OWNER_EMAIL`, or source `validation_env.sh`, which sets a reserved
  `.invalid` address when you have not.
- **A foreign-key rule fails on an SDP contract.** Set `FLUID_QUALITY_REFERENCE_ALLOWLIST` as above.

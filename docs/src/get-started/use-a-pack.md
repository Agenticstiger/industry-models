---
title: Use a pack in your platform
description: Copy contracts from a pack, replace the placeholders and set the engine settings.
---

# Use a pack in your platform

A pack is plain files, so using one means copying the contracts you need and making them yours. Read
[Synthetic data and placeholders](../concepts/synthetic-data.md) first: the packs are reviewed drafts with fictional
example values.

## Steps

1. Pick a pack from the [overview](../packs/index.md) and read its `README.md` and `catalogue.csv`.
2. Copy the contracts you need, or all of them, into your own repository. File names are
   `dpNNN_<product>.fluid.yaml`. Keep the layer folders (`bronze/`, `silver/`, `gold/`): contracts consume each other
   across layers.
3. Replace the placeholders (see below).
4. Run `fluid validate --strict` on each contract.
5. Give a contract a real binding before you plan or apply it. `fluid plan` and `fluid apply` need real bindings;
   nothing is deployed from a mock.
6. Publish to a catalogue with `fluid publish`, in the order SDP (`bronze/`), then ADP (`silver/`), then CDP (`gold/`). It needs a catalogue
   target that you have configured. Run `fluid publish --help` for the options of your release.

## Placeholders to replace

| Where | What it is | What to do |
|---|---|---|
| `metadata.owner.email` | `{{ env.FLUID_OWNER_EMAIL }}` | Set the variable to a real mailbox of your workspace in the environment that applies the contract. |
| every `binding` | a mock (`deployment-mode: mock`) | Give each contract a real binding for your platform. |
| AWS S3 bucket names | start with `amzn-s3-demo-`, a prefix AWS reserves | Use your own buckets. |
| Google Cloud project ids and bucket names | contain `google`, which Google Cloud refuses | Use your own projects and buckets. |
| example domains and mailboxes | the reserved `.example` top-level domain | Use your own domains. |
| `allowedModels` | `approved-model-a`, `approved-model-b` | List the models your organisation approves. |
| financial-services principals | AWS's documentation account `123456789012`, groups on a reserved example domain | Replace them with your own principals. See the pack README. |

## Engine settings

Two environment variables matter when you validate or test the contracts.

```bash
export FLUID_OWNER_EMAIL=you@your-company.example
source .github/scripts/validation_env.sh
export FLUID_QUALITY_REFERENCE_ALLOWLIST="$(fluid_pack_product_ids <pack>)"
```

- **`FLUID_OWNER_EMAIL`** supplies the owner's mailbox. CI sets it to a reserved, undeliverable `.invalid` address.
- **`FLUID_QUALITY_REFERENCE_ALLOWLIST`** names the products whose tables a data-quality foreign-key rule may read, as
  comma-separated product ids. Source-aligned products consume nothing, so without it `fluid validate --strict` fails
  on their foreign-key rules and `fluid test` does not run them. Set it in the environment of the run, never in a
  project file. In your own repository, list the ids of the products you copied.

`.github/scripts/validation_env.sh` also holds the other operator stand-ins a validation run needs. See
[Adopt a pack](../guides/adopt-a-pack.md) for overlays and environments.

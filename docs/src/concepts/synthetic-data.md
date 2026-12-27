---
title: Synthetic data and placeholders
description: What in the packs is fictional, which values are placeholders and what to replace before use.
---

# Synthetic data and placeholders

The packs are researched starting points, not real organisations' data. Read this page before you rely on one.

## What is fictional

- The **reference institution** of each pack, described in its `pack.yaml`, is a fictional organisation. The example
  organisations, owners and figures in the packs are illustrative.
- The **use-case figures** are planning assumptions for that institution, not benchmarks. See
  [Use cases and value models](./use-cases.md).
- **Example column values** are synthetic. Clinical examples do not use identifiers from licensed code systems. In the
  Health Care pack, ATC examples start with `Z`, which is not an ATC anatomical group, DRG examples read `SYN62A`, and
  SNOMED CT examples use a form whose check digit fails the Verhoeff test, so none is a real concept id. Load the real
  codes from the licensed source when you adopt a product.

## Placeholders that cannot name a real resource

Every value that names an account, bucket, project or mailbox comes from a scheme that cannot name a real resource.

| Placeholder | Scheme |
|---|---|
| S3 bucket names | start with `amzn-s3-demo-`, a prefix AWS reserves |
| Google Cloud project ids and bucket names | contain `google`, which Google Cloud refuses |
| domains and mailboxes | the reserved `.example` top-level domain |
| owner mailbox | `{{ env.FLUID_OWNER_EMAIL }}`, set by the environment |
| AWS principals (financial-services) | AWS's documentation account `123456789012` |
| `allowedModels` | `approved-model-a` and `approved-model-b` |
| bindings | `deployment-mode: mock` |

Replace each with your own value. The steps are in [Use a pack in your platform](../get-started/use-a-pack.md).

## Other things to know

- The contracts are reviewed drafts, not approved standards. Data owners and compliance should confirm them before use.
- Lineage labelled `content-inferred` or `proposed` wants a domain owner's confirmation.
- Alignment status says nothing about production readiness.
- Standards are cited by name and identifier. The packs do not reproduce their text, definitions or code lists. See
  [Licence and notices](../community/licence.md).

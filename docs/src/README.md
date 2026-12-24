---
home: true
title: Data-product contracts for regulated industries
description: Open-source industry packs of FLUID Spec data-product contracts, use cases and standards alignment for financial services, telecoms, health care and more.
head:
  - - script
    - type: application/ld+json
    - '{"@context":"https://schema.org","@type":"SoftwareSourceCode","name":"Industry Models","description":"Industry packs of FLUID Spec data-product contracts, business use cases and standards alignment for regulated industries.","url":"https://agenticstiger.github.io/industry-models/","codeRepository":"https://github.com/Agenticstiger/industry-models","license":"https://www.apache.org/licenses/LICENSE-2.0","programmingLanguage":"YAML","keywords":["data products","data contracts","FLUID Spec","Data Mesh","industry data models","ODCS","ODPS","SSSOM"]}'
heroText: Industry Models
tagline: Pre-built, validated data-product contracts for regulated industries, defined with the open FLUID Spec and aligned to each industry's standard models.
actions:
  - text: Get started
    link: /get-started/
    type: primary
  - text: Browse the packs
    link: /packs/
    type: secondary
  - text: Concepts
    link: /concepts/
    type: secondary
  - text: Contribute
    link: /community/contributing.md
    type: secondary

features:
  - title: 11 industry packs
    details: 3,293 data-product contracts and 1,250 use cases across financial services, telecommunications, health care, energy and utilities, shipping and logistics, and six more industries. A test checks every count against the repository's pack index.
    link: /packs/
  - title: Strict-validated on Forge Engine 0.50.3
    details: Every contract is checked with fluid validate --strict on Forge Engine 0.50.3, the release each pack pins. A warning fails the contract.
    link: /guides/validate-a-pack.md
  - title: Standards alignment
    details: Products are mapped to published standards in SSSOM files. The mappings are curated with AI assistance, checked by independent verifiers and pending expert review.
    link: /concepts/standards-alignment.md
  - title: Use cases with value models
    details: Each use case names the data products it needs, the metrics that show it works and a value model with stated drivers, ranges and bases. The figures are illustrative.
    link: /concepts/use-cases.md
  - title: ODCS 3.1.0 and ODPS 1.0.0 export
    details: Every contract exports to the Open Data Contract Standard 3.1.0 and the Bitol Open Data Product Standard 1.0.0, and each document is checked against the engine's JSON Schema.
    link: /guides/export-odcs-odps.md
  - title: Generators reproduce the packs
    details: The generator source for the ten generator-built packs is in the repository, and CI fails when regenerating does not reproduce the committed contracts byte for byte.
    link: /guides/regenerate-a-pack.md

footer: Apache-2.0
---

## What this is

An industry pack is a folder of data-product contracts, a library of business use cases that name the products
they need, and a mapping of those products to the published standards of the industry. Everything is plain files in
open formats, so you can read it, validate it, copy it and build on it.

This site is for data architects, data-governance teams and platform teams who want a researched starting point for
the data products of a regulated industry, instead of a blank page. You do not need the Command Centre or any
commercial product.

## Where to go next

- New here? Follow the [Quickstart](./get-started/README.md): validate one contract and browse a pack.
- Want to reuse contracts? Read [Use a pack in your platform](./get-started/use-a-pack.md).
- Want to know how it is built? Start with [Concepts](./concepts/README.md).
- Want to change something? See [Guides](./guides/README.md) and [Contributing](./community/contributing.md).

The contracts are reviewed drafts, not approved standards, and the example organisations, owners and figures are
fictional. Read [Synthetic data and placeholders](./concepts/synthetic-data.md) before relying on a pack.

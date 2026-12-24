---
title: Export to ODCS and ODPS
description: Export a contract to the Open Data Contract Standard 3.1.0 and the Bitol Open Data Product Standard 1.0.0.
---

# Export to ODCS and ODPS

The Forge Engine can export a FLUID contract to two Bitol standards:

- **ODCS**, the Open Data Contract Standard, version 3.1.0, one data contract per expose;
- **ODPS**, the Bitol Open Data Product Standard, version 1.0.0, one data product per contract, with its per-port
  contracts.

## Export one contract

```bash
source .github/scripts/validation_env.sh
fluid generate standard --format odcs <contract>
fluid generate standard --format odps <contract>
```

Run `fluid generate standard --help` for the options of your release, such as where the document is written.

## Check a whole pack

CI exports every contract of every pack in memory and checks each document against the JSON Schema the engine bundles:

```bash
source .github/scripts/validation_env.sh
python tools/export_standards.py <pack>
```

With no pack named, it checks every pack. The script writes nothing and exits 1 when any document fails its schema. It
needs the Forge Engine release the pack pins.

## What to expect

The documents come from the Forge Engine's own exporters, so the field mapping is the engine's. Read the Forge Engine
documentation for your release, and check the result against your consumers before you rely on it.

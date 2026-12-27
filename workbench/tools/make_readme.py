#!/usr/bin/env python3
"""Generate the repository README.md (structure, conventions, governance model, product register).

Usage: make_readme.py ROOT --val-default LOG --val-strict LOG [--stub]
  --stub writes only the scaffold README (used for the first commit).
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

SECTION_TITLES = {
    1: "Reference Data and Core Master Data", 2: "Open Banking, VRPs, and Retail Channels",
    3: "Payments, Clearing, and Cash Management", 4: "Capital Markets, HFT, and Derivatives Execution",
    5: "Securities Lending, Repo, and Collateral Management", 6: "Risk Management, BCBS 239, and Data Governance",
    7: "Regulatory Reporting and Financial Control",
}

STUB = """# fluid-industry-accelerators

Pre-configured **industry accelerators** for the FLUID data-product ecosystem: FLUID v0.7.2 data contracts,
organised by industry and by medallion layer.

```
fluid-industry-accelerators/
  financial-services/
    bronze/   (source-aligned data)
    silver/   (domain-aggregated data)
    gold/     (consumer / agent-aligned data)
  telecom/    (placeholder for future use)
  retail/     (placeholder for future use)
  README.md
```

Contracts are validated with the FLUID Forge CLI (`pip install data-product-forge`, then `fluid validate <file>`)
before they are committed.
"""


def latest(log):
    out = {}
    for line in open(log):
        r = json.loads(line)
        out[r["id"]] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--val-default")
    ap.add_argument("--val-strict")
    ap.add_argument("--stub", action="store_true")
    a = ap.parse_args()
    out = os.path.join(a.root, "README.md")
    if a.stub:
        open(out, "w").write(STUB)
        print("stub README written")
        return

    tax = L.load_taxonomy()
    vd, vs = latest(a.val_default), latest(a.val_strict)
    docs = {}
    for t in tax:
        p = os.path.join(a.root, t["relpath"])
        docs[t["id"]] = yaml.safe_load(open(p, encoding="utf-8"))

    n = len(tax)
    ok_default = sum(1 for t in tax if vd.get(t["id"], {}).get("valid"))
    ok_strict = sum(1 for t in tax if vs.get(t["id"], {}).get("valid"))
    warn_ids = [t["id"] for t in tax if vd.get(t["id"], {}).get("warnings")]
    layer_ct = collections.Counter(t["layer"] for t in tax)
    total_cols = sum(len(d["exposes"][0]["contract"]["schema"]) for d in docs.values())
    juris = collections.Counter(d["sovereignty"]["jurisdiction"] for d in docs.values())
    ai = collections.Counter(d["exposes"][0]["policy"]["agentPolicy"]["labels"]["ai-access-tier"] for d in docs.values())
    cls = collections.Counter(d["exposes"][0]["policy"]["classification"] for d in docs.values())

    L_ = []
    w = L_.append
    w("# fluid-industry-accelerators\n")
    w("Pre-configured **industry accelerators** for the [FLUID](https://open-data-protocol.github.io/fluid/) "
      "data-product ecosystem: FLUID v0.7.2 data contracts organised by industry and by medallion layer. "
      "Every contract is validated with the FLUID Forge CLI before it is committed.\n")
    w("| Industry | Status | Data products |")
    w("|---|---|---|")
    w(f"| `financial-services` | {ok_default}/{n} contracts pass `fluid validate` | "
      f"{layer_ct['bronze']} bronze, {layer_ct['silver']} silver, {layer_ct['gold']} gold |")
    w("| `telecom` | placeholder | none yet |")
    w("| `retail` | placeholder | none yet |\n")
    w("## Repository structure\n")
    w("```")
    w("fluid-industry-accelerators/")
    w("  financial-services/")
    w("    bronze/   source-aligned data       (taxonomy tier: Source)")
    w("    silver/   domain-aggregated data    (taxonomy tier: Aggregate)")
    w("    gold/     consumer/agent-aligned    (taxonomy tier: Consumer)")
    w("  telecom/    placeholder for future use")
    w("  retail/     placeholder for future use")
    w("  README.md")
    w("```\n")
    w("## Financial Services accelerator\n")
    w(f"The accelerator turns the *Architectural Taxonomy of Financial Data Products* "
      f"({n} products, DP001-DP{n:03d}, seven sections) into one FLUID contract per product. "
      f"Together they declare **{total_cols:,} columns**, each with a type and a sensitivity classification.\n")
    w("### Layer mapping\n")
    w("| Taxonomy tier | Folder | Meaning |")
    w("|---|---|---|")
    w(f"| Source | `bronze/` | Immutable, source-aligned data as emitted by operational systems ({layer_ct['bronze']}) |")
    w(f"| Aggregate | `silver/` | Conformed, domain-aggregated, cross-source data ({layer_ct['silver']}) |")
    w(f"| Consumer | `gold/` | Curated, consumer-, regulator- and agent-aligned data ({layer_ct['gold']}) |\n")
    w("### Naming and identifiers\n")
    w("- **File**: `financial-services/<layer>/dpNNN_<product_slug>.fluid.yaml` - the `dpNNN` prefix is the taxonomy ID, so every file traces back to the source list.")
    w("- **Contract id**: `<layer>.<domain>.<product_slug>_v1` (for example `silver.risk_governance.counterparty_credit_exposure_v1`).")
    w("- **Expose id**: the product slug. One expose per product.\n")
    w("### What every contract contains\n")
    w("`fluidVersion: \"0.7.2\"`, `kind: DataProduct`, `metadata` (owner, layer, business context), `exposes` (column schema with types, "
      "`sensitivity` per column, data-quality rules, QoS, `policy` with masking and column restrictions, `policy.agentPolicy`, "
      "semantic model, observability, `binding`), a root-level `sovereignty` block, `lineage`, `consumes` (where the taxonomy "
      "declares an upstream product), `schemaEvolution`, `lifecycle`, `docs` and `accessPolicy`. "
      "Each layer adds two technical columns automatically (`_ingested_at`/`_source_system` in bronze, "
      "`_processed_at`/`_lineage_run_id` in silver, `_published_at`/`_contract_version` in gold).\n")
    w("### Governance model\n")
    w("**Classification** follows the most sensitive column: " + ", ".join(f"{k} {v}" for k, v in sorted(cls.items())) + ".\n")
    w("**AI / agent access** is set per product in `policy.agentPolicy`. Training and fine-tuning are denied everywhere; "
      "every tier requires audit (`auditRequired: true`).\n")
    w("| Tier | Data it covers | Reasoning | Caching | Models |")
    w("|---|---|---|---|---|")
    w(f"| `open` ({ai.get('open', 0)}) | public or internal data with no personal or commercially sensitive content | yes | 30 days | any approved |")
    w(f"| `controlled` ({ai.get('controlled', 0)}) | confidential business data, no personal data | yes | no | any approved; embedding denied |")
    w(f"| `restricted` ({ai.get('restricted', 0)}) | any personal data or restricted columns | no | no | self-hosted only (`approved-model-a`, `approved-model-b`) |")
    w(f"| `none` ({ai.get('none', 0)}) | tipping-off, MNPI, secrets, biometrics, card data | no | no | none - all use cases denied |\n")
    w("**Sovereignty** is declared at the root of each contract with `enforcementMode: strict`: "
      + ", ".join(f"{k} {v}" for k, v in sorted(juris.items()))
      + " products. Bindings sit in regions inside the declared jurisdiction; `allowedRegions` and `deniedRegions` are set per jurisdiction.\n")
    w("### Bindings are mock deployments\n")
    w("Bronze contracts bind to AWS (Iceberg on S3, or Kafka topics for streams), silver to Snowflake, gold to BigQuery "
      "(or an HTTP API gateway for served endpoints). Nothing has been deployed; every `binding` is labelled `deployment-mode: mock`.\n")
    w("### Placeholders to replace before deployment\n")
    w("Owner teams, e-mail addresses, Slack channels, documentation URLs and API base URLs use the reserved `example.com` domain. "
      "Account, project, bucket and topic names are illustrative. Lifecycle state is `preview`.\n")
    w("### Status of the column schemas\n")
    w("Column lists, sensitivity classes and AI-access tiers are domain-informed drafts modelled on the standards each product names "
      "(ISO 20022, FIX, BIRD, FINREP, COREP, Open Banking, CDM and others). Contracts are checked for schema conformance, not tested against live data "
      "or infrastructure, and have not been reviewed by the data owners. Treat them as a strong starting point and have each domain owner review them before use.\n")
    w("### Validate\n")
    w("```bash\npip install data-product-forge\nfluid --version\nfluid validate financial-services/gold/dp447_finrep_f01_balance_sheet.fluid.yaml\n```\n")
    w(f"Validation status at commit time (data-product-forge 0.8.0, schema v0.7.2): **{ok_default}/{n} pass** `fluid validate`; "
      f"{ok_strict}/{n} also pass `--strict`. ")
    if warn_ids:
        w(f"The {len(warn_ids)} that do not are the UK-jurisdiction contracts: the CLI's built-in region map has no UK entry and "
          "classifies London regions as EU, so it emits one advisory warning per UK contract (`Region 'eu-west-2' (jurisdiction: EU) does not match required jurisdiction: UK`). "
          "This is a tool limitation, not a contract defect.\n")
    w("## Product register\n")
    for sn in sorted(SECTION_TITLES):
        items = [t for t in tax if t["section_no"] == sn]
        w(f"### Section {sn}: {SECTION_TITLES[sn]} ({len(items)})\n")
        w("| ID | Data product | Layer | Jurisdiction | Class | AI tier |")
        w("|---|---|---|---|---|---|")
        for t in items:
            d = docs[t["id"]]
            ex = d["exposes"][0]
            w(f"| {t['id']} | [{t['name']}]({t['relpath']}) | {t['layer']} | {d['sovereignty']['jurisdiction']} | "
              f"{ex['policy']['classification']} | {ex['policy']['agentPolicy']['labels']['ai-access-tier']} |")
        w("")
    open(out, "w", encoding="utf-8").write("\n".join(L_) + "\n")
    print(f"README written: {len(L_)} lines")


if __name__ == "__main__":
    main()

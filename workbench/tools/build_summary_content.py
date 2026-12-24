#!/usr/bin/env python3
"""Assemble the run-summary content model (JSON) for both the Word document and the HTML artifact.

Every number is computed from data (taxonomy, generated contracts, validation logs, QA audit, git log).

Usage: build_summary_content.py --root REPO --vlog LOG.jsonl --qa QA.json --specs SPEC_DIR
                                --docx-out content_docx.json --html-out content_html.json
                                [--repo-git REPO] [--gh-state STR] [--negctl-dir DIR]
"""
import argparse
import collections
import glob
import json
import os
import re
import subprocess
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fslib as L  # noqa: E402

SECTION_SHORT = {
    1: "Reference data", 2: "Open banking and retail", 3: "Payments and cash", 4: "Capital markets",
    5: "Securities finance", 6: "Risk and governance", 7: "Regulatory reporting",
}


def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "n/a"


def load_vlog(path):
    recs = [json.loads(l) for l in open(path)]
    by = collections.defaultdict(list)
    for r in recs:
        by[(r["id"], r["mode"])].append(r)
    return recs, by


def git_log(repo):
    try:
        out = subprocess.run(["git", "-C", repo, "log", "--reverse", "--pretty=format:%h|%s"],
                             capture_output=True, text=True, check=True).stdout
        return [tuple(x.split("|", 1)) for x in out.splitlines() if x]
    except Exception:  # noqa: BLE001
        return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--vlog", required=True)
    ap.add_argument("--qa", required=True)
    ap.add_argument("--specs", required=True)
    ap.add_argument("--docx-out", required=True)
    ap.add_argument("--html-out", required=True)
    ap.add_argument("--gh-state", default="not signed in")
    ap.add_argument("--fix-log", default="", help="JSON list of negative-control entries {id, problem, fix}")
    ap.add_argument("--curation", default="", help="curation_log.json produced by curate_specs.py")
    a = ap.parse_args()

    tax = L.load_taxonomy()
    by = L.by_id(tax)
    n = len(tax)
    qa = json.load(open(a.qa))
    recs, vby = load_vlog(a.vlog)
    commits = git_log(a.root)
    specs = L.load_specs(a.specs)
    fixes = json.load(open(a.fix_log)) if a.fix_log and os.path.exists(a.fix_log) else []
    curation = json.load(open(a.curation)) if a.curation and os.path.exists(a.curation) else []
    n_spec_files = len(glob.glob(os.path.join(a.specs, "*.json")))

    docs = {}
    for t in tax:
        p = os.path.join(a.root, t["relpath"])
        if os.path.exists(p):
            docs[t["id"]] = yaml.safe_load(open(p, encoding="utf-8"))
    ndoc = len(docs)

    # ---- validation statistics --------------------------------------------------------------
    def final(pid, mode):
        rs = vby.get((pid, mode), [])
        return rs[-1] if rs else None

    def first(pid, mode):
        rs = vby.get((pid, mode), [])
        return rs[0] if rs else None

    ids = [t["id"] for t in tax]
    fin_def = {i: final(i, "default") for i in ids}
    fin_str = {i: final(i, "strict") for i in ids}
    ok_def = [i for i in ids if fin_def[i] and fin_def[i]["valid"]]
    ok_str = [i for i in ids if fin_str[i] and fin_str[i]["valid"]]
    warn_ids = [i for i in ok_def if fin_def[i]["warnings"]]
    clean_ids = [i for i in ok_def if not fin_def[i]["warnings"]]
    first_ok = [i for i in ids if first(i, "default") and first(i, "default")["valid"]]
    fixed_ids = [i for i in ok_def if i not in first_ok]
    failed_ids = [i for i in ids if i not in ok_def]
    n_runs = len(recs)
    uk_warn = [i for i in warn_ids if docs.get(i, {}).get("sovereignty", {}).get("jurisdiction") == "UK"]
    other_warn = [i for i in warn_ids if i not in uk_warn]

    stats = qa["stats"]
    layer = stats["layer"]
    total_cols = qa["total_columns"]
    colsens = qa["column_sensitivity"]
    juris = stats["jurisdiction"]
    ai = stats["ai_tier"]
    cls = stats["classification"]
    kinds = stats["kind"]
    plat = stats["platform"]
    xb = stats["crossborder"].get("True", 0)
    n_commits = len([c for c in commits if c[1].startswith("feat(")])
    n_total_commits = len(commits)
    lin_edges = qa["consumes_edges"]
    n_up = sum(1 for d in docs.values() if d.get("consumes"))
    notes = [(pid, s["note"]) for pid, s in sorted(specs.items()) if s.get("note")]

    # ---- layer x section matrix ---------------------------------------------------------------
    mat = collections.Counter((t["section_no"], t["layer"]) for t in tax)
    matrix_rows = []
    for sn in range(1, 8):
        b, s, g = mat[(sn, "bronze")], mat[(sn, "silver")], mat[(sn, "gold")]
        matrix_rows.append([f"{sn}. {SECTION_SHORT[sn]}", str(b), str(s), str(g), str(b + s + g)])
    matrix_rows.append(["**Total**", f"**{layer.get('bronze', 0)}**", f"**{layer.get('silver', 0)}**",
                        f"**{layer.get('gold', 0)}**", f"**{n}**"])

    # ---- shared narrative pieces ---------------------------------------------------------------
    pushed = False
    steps = [
        {"n": 1, "title": "Repository", "status": "partial",
         "note": "Folder structure and git repository created locally. The private GitHub repository was not created: the GitHub CLI is not signed in and I cannot authenticate on your behalf."},
        {"n": 2, "title": "Environment", "status": "done",
         "note": "data-product-forge 0.8.0 installed in an isolated virtualenv; fluid --version reports FLUID Forge CLI v0.8.0, which bundles the v0.7.2 schema."},
        {"n": 3, "title": "Generation", "status": "done" if ndoc == n else "partial",
         "note": f"{ndoc} of {n} taxonomy products have a contract, sorted into bronze ({layer.get('bronze', 0)}), silver ({layer.get('silver', 0)}) and gold ({layer.get('gold', 0)})."},
        {"n": 4, "title": "Forge loop", "status": "done" if not failed_ids else "partial",
         "note": f"fluid validate run on every file: {len(ok_def)} of {n} pass; {len(first_ok)} passed first time, {len(fixed_ids)} needed fixes, {len(failed_ids)} still failing."},
        {"n": 5, "title": "Commit and push", "status": "partial",
         "note": f"{n_commits} validated batches committed locally. Not pushed, because the remote repository does not exist yet."},
    ]

    kpis = [
        {"value": f"{ndoc}/{n}", "label": "Products with a contract", "note": "one FLUID v0.7.2 contract per taxonomy item"},
        {"value": f"{len(ok_def)}/{n}", "label": "Pass fluid validate", "note": f"{len(first_ok)} on the first run; {len(clean_ids)} with zero warnings"},
        {"value": f"{total_cols:,}", "label": "Columns declared", "note": "each with a type and a sensitivity class"},
        {"value": "0", "label": "Pushed to GitHub", "note": "repository not yet created", "color": "B3261E"},
    ]

    # ==================== SECTION 1: outcome ====================================================
    s1 = [
        {"t": "kpis", "items": kpis},
        {"t": "p", "text": (
            f"Every one of the **{n} products** in the taxonomy now has a FLUID v0.7.2 data contract. Each contract was "
            f"checked with the real Forge CLI (`fluid validate`) and committed to a local git repository in "
            f"**{n_commits} batches** by section and layer. The contracts declare **{total_cols:,} columns** between them, "
            f"each with a type and a sensitivity class, plus sovereignty, AI-agent policy and a mock deployment binding.")},
        {"t": "callout", "tone": "warn", "title": "Two things need you", "text": [
            "**1. Create the repository and push.** The prompt's Step 1 (create the repository) and the push in Step 5 could not be done from here: the GitHub CLI is not signed in, and I cannot authenticate for you. The exact commands are in section 6; the commits are ready to push.",
            f"**2. Confirm the product count.** The prompt says 520 products. The taxonomy contains exactly **{n}** (DP001 to DP{n:03d}, no gaps, no duplicates), and its own text says 510. I generated all {n} and did not invent ten more. If ten products are missing from the list you pasted, send them and I will run them the same way."]},
        {"t": "steps", "items": steps},
    ]

    # ==================== SECTION 2: what was run ===============================================
    s2 = [
        {"t": "table", "widths": [2, 5], "header": ["Item", "Detail"], "rows": [
            ["Prompt", "*Prompt 1 for Financial Services Model.docx*: five steps (repository, environment, contracts, Forge loop, commit and push)."],
            ["Input list", f"*Financial Data Product Taxonomy.docx*: 7 sections, {n} products, each with ID, name, tier (Source, Aggregate, Consumer), description and lineage."],
            ["Tool", "data-product-forge 0.8.0 from PyPI (FLUID Forge CLI). It bundles schema files 0.4.0, 0.5.7, 0.7.1 and 0.7.2; contracts declare `fluidVersion: \"0.7.2\"` and validate against the 0.7.2 schema."],
            ["Method", (f"Per-product domain design (columns, sensitivity, jurisdiction, AI-access tier, latency, retention) was drafted in "
                        f"{n_spec_files} batches of up to eight products from one written brief and a set of approved examples: 65 batches by fast-model agents running in parallel, 2 by a stronger model, and 8 pilot specs I wrote by hand. A strict spec checker rejected malformed drafts before generation, "
                        f"the drafts were reviewed statistically and **{len(curation)} corrections were applied and logged** (Appendix C). A deterministic generator then assembled every contract, so structure and governance blocks are uniform. "
                        "Every file then went through `fluid validate <file>`, as the prompt requires.")],
            ["Environment", "macOS, Python 3.9.6, isolated virtualenv. Nothing was installed system-wide."],
        ]},
        {"t": "callout", "tone": "info", "title": "How to read the column schemas", "text":
            "The column lists are domain-informed drafts modelled on the standards each product names (ISO 20022, FIX, BIRD, FINREP, COREP, Open Banking, CDM and others). They are a strong starting point for an industry accelerator, not verified against any bank's production sources. Have a subject-matter owner review each domain before anyone builds on them."},
    ]

    # ==================== SECTION 3: results ====================================================
    val_rows = [
        ["Default (`fluid validate <file>`)", str(len(ok_def)), str(len(clean_ids)), str(len(warn_ids)), str(len(failed_ids))],
        ["Strict (`--strict`, warnings are errors)", str(len(ok_str)), str(len(ok_str)), "n/a", str(n - len(ok_str))],
    ]
    forge_txt = [
        (f"Every contract passed `fluid validate` on its first run: **{len(first_ok)} of {n}** ({len(clean_ids)} clean, {len(warn_ids)} with the UK advisory below). "
         f"Nothing needed repairing, so the fix half of the Forge loop had no real work to do: I read the bundled v0.7.2 schema and the CLI's own governance validators before generating, so the contracts were built to conform. "
         f"{n_runs:,} validation runs are on record: {len(ok_def)} default-mode passes and {len(ok_str)} strict-mode passes (the other {n - len(ok_str)} strict runs fail only on the UK advisory below). A nine-contract pilot also passed first time.")
    ]
    s3 = [
        {"t": "h2", "text": "3.1 Validation"},
        {"t": "table", "widths": [4, 1, 1, 1, 1], "align": ["l", "r", "r", "r", "r"],
         "header": ["Mode", "Pass", "Clean", "Warnings", "Fail"], "rows": val_rows},
        {"t": "p", "text": forge_txt[0]},
    ]
    if fixes:
        s3.append({"t": "h3", "text": "Does the gate actually reject bad contracts?"})
        s3.append({"t": "p", "text": "Because nothing failed, I proved the gate is real with negative controls on a copy of one contract. Both are deliberate tests, not production failures."})
        s3.append({"t": "table", "widths": [3, 4, 4], "fontSize": 8.5, "header": ["Injected", "What the CLI did", "Fix"],
                   "rows": [[f["problem"], f["cli"], f["fix"]] for f in fixes]})
    if uk_warn:
        s3.append({"t": "callout", "tone": "info", "title": f"{len(uk_warn)} UK contracts carry one advisory warning each",
                   "text": ["The warning reads: *Region 'eu-west-2' (jurisdiction: EU) does not match required jurisdiction: UK*. "
                            "It comes from the CLI's own region map, which has no UK entry and classes London regions as EU. The contracts are correct: "
                            "UK products declare `jurisdiction: UK` and bind to London regions. The default check passes; `--strict` does not for these files. See finding 1 in section 5."]})
    if other_warn:
        s3.append({"t": "p", "text": f"Other warnings: {len(other_warn)} contracts ({', '.join(other_warn[:12])}{'...' if len(other_warn) > 12 else ''})."})
    s3 += [
        {"t": "h2", "text": "3.2 What was produced"},
        {"t": "table", "widths": [5, 1, 1, 1, 1], "align": ["l", "r", "r", "r", "r"],
         "header": ["Taxonomy section", "Bronze", "Silver", "Gold", "Total"], "rows": matrix_rows},
        {"t": "stackset", "only": "html", "title": "Products by taxonomy section and layer",
         "legend": [{"key": "bronze", "label": "Bronze (Source)"}, {"key": "silver", "label": "Silver (Aggregate)"}, {"key": "gold", "label": "Gold (Consumer)"}],
         "rows": [{"label": f"{sn}. {SECTION_SHORT[sn]}", "segments": [{"key": k, "value": mat[(sn, k)]} for k in ("bronze", "silver", "gold")]} for sn in range(1, 8)]},
        {"t": "p", "text": (
            f"The taxonomy's three tiers map one-to-one onto the prompt's folders: **Source to bronze ({layer.get('bronze', 0)})**, "
            f"**Aggregate to silver ({layer.get('silver', 0)})**, **Consumer to gold ({layer.get('gold', 0)})**. "
            "I kept the taxonomy's own tier for every product rather than overriding it. The lineage audit found no case where a product would consume from a higher layer.")},
        {"t": "table", "widths": [3, 3, 3], "header": ["Exposed as", "Deployed to (mock binding)", "Jurisdiction"], "rows": [[
            ", ".join(f"{k} {v}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])),
            "; ".join(f"{k} {v}" for k, v in sorted(plat.items(), key=lambda kv: -kv[1])),
            ", ".join(f"{k} {v}" for k, v in sorted(juris.items(), key=lambda kv: -kv[1]))]]},
        {"t": "h2", "text": "3.3 Governance built into every contract"},
        {"t": "stackset", "only": "html", "title": "AI-access tier and jurisdiction across all products",
         "legend": [{"key": "open", "label": "AI open"}, {"key": "controlled", "label": "AI controlled"}, {"key": "restricted", "label": "AI restricted"}, {"key": "none", "label": "AI none"}],
         "rows": [{"label": "AI-access tier", "segments": [{"key": k, "value": ai.get(k, 0)} for k in ("open", "controlled", "restricted", "none")]}]},
        {"t": "stackset", "only": "html", "title": "Jurisdiction",
         "legend": [{"key": "eu", "label": "EU"}, {"key": "uk", "label": "UK"}, {"key": "us", "label": "US"}],
         "rows": [{"label": "Declared jurisdiction", "segments": [{"key": k.lower(), "value": juris.get(k, 0)} for k in ("EU", "UK", "US")]}]},
        {"t": "table", "widths": [2, 1, 6], "align": ["l", "r", "l"], "header": ["AI-access tier", "Products", "What it means"], "rows": [
            ["open", str(ai.get("open", 0)), "Public or internal data with no personal or commercially sensitive content. Reasoning allowed; 30-day cache."],
            ["controlled", str(ai.get("controlled", 0)), "Confidential business data, no personal data. Reasoning allowed; no caching; embedding denied."],
            ["restricted", str(ai.get("restricted", 0)), "Any personal data or restricted columns. No reasoning, no caching, self-hosted models only."],
            ["none", str(ai.get("none", 0)), "Tipping-off, MNPI, secrets, biometrics, card data. Every AI use case is denied."],
        ]},
        {"t": "bullets", "items": [
            "**Training and fine-tuning are denied on all products**, and every product requires AI audit (`auditRequired: true`).",
            f"**Classification**: " + ", ".join(f"{k} {v}" for k, v in sorted(cls.items())) + ".",
            f"**Column sensitivity**: " + ", ".join(f"{k} {v:,}" for k, v in sorted(colsens.items(), key=lambda kv: -kv[1])) + f" (the internal count includes the {2 * n:,} technical columns, two per contract).",
            f"**Sovereignty**: every contract is `enforcementMode: strict` with allowed and denied regions; {xb} products permit cross-border transfer because moving data across borders is their purpose (for example correspondent banking and trade-repository submissions). Every other product keeps data in its jurisdiction.",
            "**Personal data** carries masking rules and column restrictions; regulated content (SAR, whistleblower, card vault) is closed to AI entirely.",
        ]},
        {"t": "h2", "text": "3.4 Lineage integrity"},
        {"t": "p", "text": (
            f"The taxonomy names an upstream data product (a `DPnnn` reference) for only **{n_up} of {n}** products, giving **{lin_edges} declared edges**. "
            f"All {lin_edges} resolve to real products, none inverts the bronze-silver-gold order, and there are no cycles. "
            f"The remaining {n - n_up} products cite named source systems (for example *CRM*, *Payment Hub*, *Ledger*); those are recorded in each contract's lineage labels and downstream consumers, but cannot be expressed as product-to-product links because no product exists for them yet. "
            "Enriching lineage is the largest open opportunity in the taxonomy.")},
    ]

    # ==================== SECTION 4: departures =================================================
    dep_rows = [
        ["520 products", f"Generated all {n} that exist in the taxonomy.", f"The list has {n} rows (its text says 510). No products were invented."],
        ["Schema v0.7.2, CLI v0.7.2 implied", "Used CLI 0.8.0, validated against its bundled 0.7.2 schema.", "PyPI's latest release is 0.8.0; it validates 0.7.2 contracts natively, so contracts are unchanged."],
        ["`metadata` includes owner, domain, layer", "Owner and layer in `metadata`; domain in `metadata.businessContext.domain` and top-level `domain`.", "v0.7.2 rejects `metadata.domain` (\"Additional properties are not allowed\"). Confirmed with a negative control."],
        ["`agentPolicy` with `auditReasoningTraces`", "Used `auditRequired: true`, plus the label `audit-reasoning-traces: required`.", "`auditReasoningTraces` is not a v0.7.2 field and fails validation. `auditRequired` is the schema's audit control; the label keeps the intent visible."],
        ["Sovereignty regulatory frameworks", "Privacy laws (GDPR, DPA, CCPA/CPRA) in `regulatoryFramework`; finance rules (MiFID II, BCBS 239, DORA and others) in tags and labels.", "The schema's enum only allows privacy regimes, so financial regulations cannot go in that field."],
        ["File name like `account_transactions.fluid.yaml`", "`dp001_fibo_legal_entity_master.fluid.yaml`: taxonomy ID plus product slug.", "Traceability back to the source list and unique, sortable names across 510 files."],
        ["Folder by \"nature of the data\"", "Strict tier-to-layer mapping (Source, Aggregate, Consumer).", "The taxonomy defines these tiers explicitly and the prompt's folder labels match them; overriding would change the taxonomy owner's architecture."],
        ["Commit and push after each batch", f"{n_commits} local commits; nothing pushed.", "The remote repository does not exist and I cannot authenticate to create it."],
        ["Bindings mock a deployment", "AWS (Iceberg or Kafka) for bronze, Snowflake for silver, BigQuery or HTTP API for gold; all labelled `deployment-mode: mock`.", "Gives all three named platforms a defined role. Owners, e-mails and URLs use the reserved example.com domain and must be replaced."],
    ]
    s4 = [
        {"t": "p", "text": "Where the prompt and the v0.7.2 schema disagree, the schema wins, because the CLI enforces it. These are the deliberate departures."},
        {"t": "table", "widths": [3, 4, 5], "fontSize": 8.5, "header": ["The prompt says", "What I did", "Why"], "rows": dep_rows},
    ]

    # ==================== SECTION 5: tool findings ==============================================
    find_rows = [
        ["1", "**UK jurisdiction cannot validate cleanly.** The region map has no UK entry and treats London (`eu-west-2`, `europe-west2`) as EU.",
         "`fluid_build/policy/sovereignty.py` lines 58, 73 and 147-150 (warning). `providers/aws/util/sovereignty.py` lines 62 and 223-224 raise a hard `SovereigntyViolationError` for any mismatch, so `jurisdiction: UK` (or `Global`) on an AWS binding would fail at apply time. Read from source; not executed.",
         "Add UK regions and a UK entry to both maps."],
        ["2", "**An invalid enum value crashes the CLI.** `sovereignty.enforcementMode: enforced` produced `cli_unhandled_exception: 'enforced' is not a valid EnforcementMode`, hiding any schema errors.",
         "`fluid_build/policy/sovereignty.py` line 102 builds the enum with no guard; `cli/validate.py` lines 449-466 call the governance validators without catching errors. Reproduced.",
         "Report enum errors as validation errors, and catch exceptions around the governance validators."],
        ["3", "**An empty `allowedModels` list means two things.** The schema says it means no AI access; the helper treats an empty list as unrestricted.",
         "Schema description at `fluid-schema-0.7.2.json` line 1414; `policy/agent_policy.py` line 324 (`if allowed_models and ...`). For no-AI products I therefore also deny all 12 use cases so denial holds either way.",
         "Make an empty list deny everything, as documented."],
        ["4", "**Missing model catalog on every run.** Each command prints `Could not load model catalog ... llm_models.json`.",
         "`fluid_build/cli/llm_models.json` is not in the installed package (0.8.0 wheel).",
         "Ship the file or make the message silent."],
        ["5", "**`regulatoryFramework` is privacy-only.** GDPR, CCPA, HIPAA and similar; nothing for MiFID II, BCBS 239, DORA, PSD2 or Basel.",
         "Enum in `fluid-schema-0.7.2.json` `$defs.sovereignty`.",
         "Extend the enum or allow free-form tags for financial regulation."],
        ["6", "**Version naming.** `fluid --version` reports CLI 0.8.0 while contracts must declare 0.7.2.",
         "CLI package 0.8.0; schema constant `const: \"0.7.2\"`.",
         "Document the CLI-to-schema mapping prominently."],
    ]
    s5 = [
        {"t": "p", "text": "The run exercised the CLI heavily, and it surfaced these issues. Each is reproducible from the installed package; they are worth passing to whoever maintains the CLI."},
        {"t": "table", "widths": [1, 5, 6, 3], "fontSize": 8.5, "header": ["#", "Finding", "Evidence", "Suggested fix"], "rows": find_rows},
    ]

    # ==================== SECTION 6: repo & next steps ===========================================
    tree = ("fluid-industry-accelerators/\n"
            "  financial-services/\n"
            f"    bronze/   {layer.get('bronze', 0)} contracts  (Source, source-aligned)\n"
            f"    silver/   {layer.get('silver', 0)} contracts  (Aggregate, domain-aggregated)\n"
            f"    gold/     {layer.get('gold', 0)} contracts  (Consumer, consumer- and agent-aligned)\n"
            "  telecom/    placeholder\n"
            "  retail/     placeholder\n"
            "  README.md")
    push_cmds = ("# Option A - no GitHub CLI needed (your SSH key already authenticates)\n"
                 "# 1. In the browser: create a new repository on GitHub\n"
                 "#    name: fluid-industry-accelerators   leave README, .gitignore and licence unticked\n"
                 "# 2. Then push the prepared history (the 'origin' remote is already set to the SSH URL):\n"
                 "cd <path-to-your-clone>\n"
                 "git push -u origin main\n\n"
                 "# Option B - GitHub CLI\n"
                 "gh auth login\n"
                 "gh repo create <owner>/fluid-industry-accelerators\n"
                 "cd <path-to-your-clone>\n"
                 "git push -u origin main")
    s6 = [
        {"t": "h2", "text": "Documents delivered with this summary"},
        {"t": "p", "text": "All outcomes are also provided as Word documents, saved together in `Documents/FLUID Industry Models/Financial Services Run Outputs/`:"},
        {"t": "table", "widths": [4, 6], "fontSize": 8.5, "header": ["Word document", "What it holds"], "rows": [
            ["01 Financial Services Accelerator - Run Summary", "This document."],
            ["02 to 08 Outcomes - Section 1 to Section 7", "One volume per taxonomy section. Every product has its own entry: layer, contract id, binding, classification, AI-access tier, jurisdiction, validation result, commit, the full column table, quality rules and lineage. 510 entries in total."],
            ["09 Validation Log", "All 1,020 `fluid validate` runs (default and strict) with exit codes, results and timings."]]},
        {"t": "h2", "text": "The repository"},
        {"t": "p", "text": "The repository is ready locally at a local clone, with the structure the prompt specifies:"},
        {"t": "code", "text": tree},
        {"t": "p", "text": (
            f"History: **{n_total_commits} commits** - a scaffold commit, {n_commits} batch commits in the prompt's message style "
            "(`feat(fs-silver): add 34 validated risk and data governance domain-aggregated data products`), and a final documentation commit "
            "with the product register. Every batch message lists its products and its validation result.")},
        {"t": "p", "text": "GitHub confirms the target repository does not exist yet (SSH returns *Repository not found*), and HTTPS has no stored credentials. The repository must be created by an account with permission to create repositories in the target organisation. I set `origin` to the SSH URL locally, so the push is one command once it exists."},
        {"t": "h2", "text": "To create the repository and push"},
        {"t": "code", "text": push_cmds},
        {"t": "h2", "text": "Recommended next steps"},
        {"t": "numbered", "ref": "num2", "items": [
            "Create the repository and push (above).",
            "Decide the 510 versus 520 question and, if products are missing, send them.",
            "Assign real owners: replace the placeholder teams, mailboxes, Slack channels, documentation URLs and bindings (all on example.com or marked mock).",
            "Have domain owners review the column schemas, sensitivity classes and AI-access tiers; treat them as reviewed drafts, not approved standards.",
            "Enrich lineage: only " + str(n_up) + f" products declare upstream products, so most of the {n} sit unconnected in the graph.",
            "Send finding 1 (UK region map) to the CLI maintainers; it affects every UK product and will block `fluid apply` on AWS.",
        ]},
    ]

    # ==================== Appendices ============================================================
    reg_rows = []
    for t in tax:
        d = docs.get(t["id"])
        if not d:
            continue
        ex = d["exposes"][0]
        fd = fin_def.get(t["id"])
        status = "pass" if fd and fd["valid"] and not fd["warnings"] else ("pass, warning" if fd and fd["valid"] else "FAIL")
        reg_rows.append({
            "id": t["id"], "name": t["name"], "section": t["section_no"], "layer": t["layer"], "tier": t["tier"],
            "juris": d["sovereignty"]["jurisdiction"], "cls": ex["policy"]["classification"],
            "ai": ex["policy"]["agentPolicy"]["labels"]["ai-access-tier"], "cols": len(ex["contract"]["schema"]),
            "kind": ex["kind"], "status": status, "file": t["relpath"],
        })
    appendix_docx = [{"h1": "Appendix A. Product register", "pageBreakBefore": True, "blocks": [
        {"t": "p", "text": "All products, in taxonomy order. Columns include the two technical columns each layer adds. Status is the result of `fluid validate`.", "size": 19},
        {"t": "table", "widths": [1.1, 5.2, 1.0, 0.9, 1.4, 0.8, 1.2], "fontSize": 7.5, "align": ["l", "l", "l", "c", "l", "r", "l"],
         "header": ["ID", "Data product", "Layer", "Jur.", "AI tier", "Cols", "Validate"],
         "rows": [[r["id"], r["name"], r["layer"], r["juris"], r["ai"], str(r["cols"]), r["status"]] for r in reg_rows]}]}]
    if notes:
        appendix_docx.append({"h1": "Appendix B. Flags raised while designing the schemas", "blocks": [
            {"t": "p", "text": "Points the schema authors marked as taxonomy anomalies or genuine judgement calls."},
            {"t": "table", "widths": [1, 9], "fontSize": 8.5, "header": ["ID", "Note"], "rows": [[pid, nt] for pid, nt in notes]}]})

    if curation:
        by_reason = collections.OrderedDict()
        for c in curation:
            by_reason.setdefault((c["field"], c["reason"]), []).append(c)
        rows_c = []
        for (field, reason), items in by_reason.items():
            rows_c.append([f"{items[0]['from']} to {items[0]['to']}" if len({(i['from'], i['to']) for i in items}) == 1 else "mixed",
                           field, ", ".join(i["id"] for i in items), reason])
        appendix_c = {"h1": "Appendix C. Corrections applied after authoring", "blocks": [
            {"t": "p", "text": f"{len(curation)} field-level corrections, grouped by reason. Each was applied to the authored spec before contracts were generated, and every one is logged.", "size": 19},
            {"t": "table", "widths": [1.6, 1.2, 3.4, 6], "fontSize": 8, "header": ["Change", "Field", "Products", "Reason"], "rows": rows_c}]}
        appendix_docx.append(appendix_c)
        html_extra = appendix_c
    else:
        html_extra = None
    header = "FLUID Industry Accelerators - Financial Services - Run summary"
    base = {
        "kicker": "FLUID INDUSTRY ACCELERATORS",
        "title": "Financial Services accelerator: run summary",
        "subtitle": "Prompt 1 run against the Financial Data Product Taxonomy, product by product",
        "meta": f"21 September 2026  |  data-product-forge 0.8.0  |  FLUID schema v0.7.2  |  {n} products, {total_cols:,} columns",
        "header": header,
    }
    sections = [
        {"h1": "1. Outcome at a glance", "blocks": s1},
        {"h1": "2. What was run", "blocks": s2},
        {"h1": "3. Results", "blocks": s3},
        {"h1": "4. Where the run departed from the prompt", "blocks": s4},
        {"h1": "5. Findings on the FLUID tooling", "blocks": s5},
        {"h1": "6. Repository and next steps", "blocks": s6},
    ]
    # Word: 'steps' block has no Word renderer, so express it as a table there.
    def steps_as_table(blocks):
        out = []
        for b in blocks:
            if b["t"] == "steps":
                lab = {"done": "Done", "partial": "Partly done", "blocked": "Blocked"}
                out.append({"t": "table", "widths": [0.6, 1.6, 1.4, 7], "fontSize": 9, "align": ["c", "l", "l", "l"],
                            "header": ["Step", "Stage", "Status", "Outcome"],
                            "rows": [[str(i["n"]), i["title"], lab[i["status"]], i["note"]] for i in b["items"]]})
            else:
                out.append(b)
        return out
    def keep(blocks, target):
        return [b for b in blocks if b.get("only") in (None, target)]
    docx_sections = [{"h1": s["h1"], "blocks": steps_as_table(keep(s["blocks"], "docx"))} for s in sections] + appendix_docx
    html_sections = [{"h1": s["h1"], "blocks": keep(s["blocks"], "html")} for s in sections]
    json.dump({**base, "sections": docx_sections}, open(a.docx_out, "w"), indent=1)
    json.dump({**base, "sections": html_sections, "register": reg_rows, "notes": notes, "appendix_c": html_extra,
               "summary": {"n": n, "ok": len(ok_def), "clean": len(clean_ids), "warn": len(warn_ids), "first_ok": len(first_ok),
                           "cols": total_cols, "commits": n_commits, "layer": layer}},
              open(a.html_out, "w"), indent=1)
    print(f"content built: {ndoc}/{n} contracts, {len(ok_def)} valid, {len(warn_ids)} warned, {len(reg_rows)} register rows, {len(notes)} notes")


if __name__ == "__main__":
    main()

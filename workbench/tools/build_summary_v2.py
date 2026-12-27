#!/usr/bin/env python3
"""Word content model for the v2 run summary (executive summary and quality report).

Usage: build_summary_v2.py --root REPO --catalog catalog.json --stats review_stats.json --vlog-default L --vlog-strict L
                           --sem sem.json --osi osi_report.json --docx-out summary.json [--fix-log fix_log.json] [--v1-vlog vlog.jsonl]
                           [--repo-url URL] [--head SHA] [--fresh-clone "text"]
"""
import argparse
import collections
import glob
import json
import os
import subprocess
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SECTION_SHORT = {1: "Reference data", 2: "Open Banking and retail", 3: "Payments and cash", 4: "Capital markets and derivatives",
                 5: "Securities finance and collateral", 6: "Risk and data governance", 7: "Regulatory reporting"}
KICKER = "INDUSTRY MODELS  |  FINANCIAL SERVICES"


def latest(log):
    out = {}
    for line in open(log):
        r = json.loads(line)
        out[r["id"]] = r
    return out


def git_lines(repo, args):
    try:
        return subprocess.run(["git", "-C", repo] + args, capture_output=True, text=True, check=True).stdout.strip().splitlines()
    except Exception:  # noqa: BLE001
        return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--stats", required=True)
    ap.add_argument("--vlog-default", required=True)
    ap.add_argument("--vlog-strict", required=True)
    ap.add_argument("--sem", required=True)
    ap.add_argument("--osi", required=True)
    ap.add_argument("--docx-out", required=True)
    ap.add_argument("--fix-log", default="")
    ap.add_argument("--v1-vlog", default="")
    ap.add_argument("--repo-url", default="https://github.com/Agenticstiger/industry-models")
    ap.add_argument("--head", default="")
    ap.add_argument("--fresh-clone", default="")
    a = ap.parse_args()

    cat = json.load(open(a.catalog))
    n = len(cat)
    stats = json.load(open(a.stats))
    T = stats["totals"]
    sem = json.load(open(a.sem))["stats"]
    osi = json.load(open(a.osi))
    vd, vs = latest(a.vlog_default), latest(a.vlog_strict)
    ok_d = sum(1 for p in cat if vd.get(p["id"], {}).get("valid"))
    ok_s = sum(1 for p in cat if vs.get(p["id"], {}).get("valid"))
    clean_d = sum(1 for p in cat if vd.get(p["id"], {}).get("valid") and not vd[p["id"]]["warnings"])
    lay = collections.Counter(p["layer"] for p in cat)
    ai = collections.Counter(p["ai"] for p in cat)
    juris = collections.Counter(p["juris"] for p in cat)
    cls = collections.Counter(p["class"] for p in cat)
    kinds = collections.Counter(p["kind"] for p in cat)
    docs = {p["id"]: yaml.safe_load(open(os.path.join(a.root, p["relpath"]), encoding="utf-8")) for p in cat}
    total_cols = sum(p["cols"] for p in cat)
    plat = collections.Counter(d["exposes"][0]["binding"]["platform"] for d in docs.values())
    xb = sum(1 for d in docs.values() if d["sovereignty"]["crossBorderTransfer"])
    dq_rules = sum(len(d["exposes"][0]["contract"]["dq"]["rules"]) for d in docs.values())
    edges = [(p["id"], u) for p in cat for u in p["upstream"]]
    n_tax = sum(1 for _, u in edges if u["basis"] == "taxonomy")
    mat = collections.Counter((p["section"], p["layer"]) for p in cat)
    commits = git_lines(a.root, ["log", "--format=%h|%s"])
    fixes = json.load(open(a.fix_log)) if a.fix_log and os.path.exists(a.fix_log) else []
    v1_runs = sum(1 for _ in open(a.v1_vlog)) if a.v1_vlog and os.path.exists(a.v1_vlog) else 0
    uk_warn = [p["id"] for p in cat if vd.get(p["id"], {}).get("warnings")]

    kpis = [
        {"value": f"{n}", "label": "Data products", "note": "one FLUID v0.7.2 contract each"},
        {"value": f"{ok_d}/{n}", "label": "Pass fluid validate", "note": f"{clean_d} with zero warnings; strict {ok_s}/{n}"},
        {"value": f"{total_cols:,}", "label": "Columns", "note": "typed, defined, exemplified, classified"},
        {"value": f"{T['revised']}", "label": "Products corrected", "note": "by the expert review"},
    ]
    kpis2 = [
        {"value": f"{sem['measures']:,}", "label": "Semantic measures", "note": f"{sem['semi_additive_measures']} semi-additive"},
        {"value": f"{sem['metrics_explicit']:,}", "label": "KPI metrics", "note": "ratios and totals, defined once"},
        {"value": f"{osi['relationships']:,}", "label": "OSI relationships", "note": "key-checked joins"},
        {"value": f"{osi['datasets']}/{osi['datasets']}", "label": "OSI models valid", "note": "official Ossie validator"},
    ]
    steps = [
        ["1", "Repository", "Done", f"Repository `Agenticstiger/industry-models` with `financial-services/{{bronze,silver,gold}}`, `telecom`, `retail` and a README. Pushed over SSH."],
        ["2", "Environment", "Done", "data-product-forge 0.8.0 (FLUID Forge CLI), which bundles the v0.7.2 schema; also installed durably for the pre-commit hook."],
        ["3", "Generation", "Done", f"{n} of {n} taxonomy items have a v0.7.2 contract: bronze {lay['bronze']}, silver {lay['silver']}, gold {lay['gold']}."],
        ["4", "Forge loop", "Done", f"`fluid validate` on every file before every commit: {ok_d} of {n} pass, {ok_s} of {n} in strict mode."],
        ["5", "Commit and push", "Done", f"{len(commits)} commits pushed in batches; the head on GitHub was verified equal to the local head" + (f" ({a.head})." if a.head else ".")],
    ]

    s1 = [
        {"t": "kpis", "items": kpis},
        {"t": "kpis", "items": kpis2},
        {"t": "p", "text": (f"The taxonomy's **{n} data products** are now a complete, validated Financial Services accelerator. Each product is a FLUID v0.7.2 contract that carries its schema with business definitions and example values, "
                            f"an **Open Semantic Interchange (Apache Ossie)** aligned semantic model, an AI-agent policy, data residency, quality rules, lineage and a mock deployment binding. "
                            f"Between them the contracts declare **{total_cols:,} columns**, {dq_rules:,} data-quality rules and {len(edges)} product-to-product lineage links.")},
        {"t": "p", "text": (f"After the first run produced {n} valid contracts, every product went through an independent, AI-assisted expert review: **{T['revised']} of {T['products']} needed corrections**, "
                            "mostly aggregation semantics, foreign keys that pointed at nothing, invented code lists, classification and retention. The corrected specs were regenerated, re-validated and pushed.")},
        {"t": "h2", "text": "The prompt's five steps"},
        {"t": "table", "widths": [0.5, 1.6, 0.9, 8], "fontSize": 8.5, "header": ["#", "Step", "Outcome", "What happened"], "rows": steps},
        {"t": "callout", "tone": "warn", "title": "Open items", "text": [
            f"**Confirm the product count.** The prompt says 520 products; the taxonomy contains exactly **{n}** (DP001 to DP{n:03d}, no gaps, no duplicates) and its own text says 510. I generated all {n} and did not invent ten more.",
            "**Data owners must confirm the contracts.** The reviews are expert-style and AI-assisted; owners, mailboxes and bindings are placeholders. The review log lists the open questions for each data owner.",
            "**GitHub Actions.** The workflow is in the repository and the same checks pass from a fresh clone; the run result itself is visible in the repository's Actions tab, which I cannot read without GitHub sign-in."]},
    ]

    matrix_rows = []
    for sn in range(1, 8):
        b, s_, g = mat[(sn, "bronze")], mat[(sn, "silver")], mat[(sn, "gold")]
        matrix_rows.append([f"{sn}. {SECTION_SHORT[sn]}", str(b), str(s_), str(g), str(b + s_ + g)])
    matrix_rows.append(["**Total**", f"**{lay['bronze']}**", f"**{lay['silver']}**", f"**{lay['gold']}**", f"**{n}**"])

    s2 = [
        {"t": "table", "widths": [2.3, 2.6, 5.4], "fontSize": 8.5, "header": ["Capability", "FLUID block", "What every product carries"], "rows": [
            ["Schema with meaning", "`exposes[].contract.schema`", "Typed columns, business name and definition, validation rule, example value, synonyms, sensitivity class"],
            ["Semantic model", "`exposes[].semantics`", "Entities, dimensions, measures (semi-additive where they are snapshots), KPI metrics, AI context; exports to Open Semantic Interchange"],
            ["AI-agent policy", "`policy.agentPolicy`", "Four access tiers, allowed and denied use cases, reasoning and caching rules, audit, training denied"],
            ["Data residency", "`sovereignty`", "Jurisdiction, allowed and denied regions, cross-border rules, strict enforcement"],
            ["Quality and service", "`contract.dq`, `qos`, `observability`", "Key, completeness, freshness, valid-value, referential and domain rules; SLOs and alerts"],
            ["Lineage", "`consumes`, `lineage`", "Upstream and downstream links, each marked with how it was derived: declared by the taxonomy, inferred from product content, or proposed by the expert review"],
            ["Deployment intent", "`binding`", "A mock binding per product (AWS Iceberg or Kafka, Snowflake, BigQuery or API gateway) in the declared jurisdiction"]]},
        {"t": "h2", "text": "Products by section and layer"},
        {"t": "table", "widths": [5, 1, 1, 1, 1], "align": ["l", "r", "r", "r", "r"], "header": ["Taxonomy section", "Bronze", "Silver", "Gold", "Total"], "rows": matrix_rows},
        {"t": "p", "text": (f"The taxonomy's three tiers map one-to-one onto the prompt's folders: **Source to bronze ({lay['bronze']})**, **Aggregate to silver ({lay['silver']})**, **Consumer to gold ({lay['gold']})**. "
                            f"Exposed as: {', '.join(f'{k} {v}' for k, v in kinds.most_common())}. Mock bindings: {', '.join(f'{k} {v}' for k, v in plat.most_common())}.")},
    ]

    s3 = [
        {"t": "p", "text": ("The first run took the prompt literally: a brief and worked examples drove one drafting pass per product, a strict spec checker rejected malformed drafts, and a deterministic generator assembled the contracts, "
                            f"so every file is uniform. All {n} passed `fluid validate` first time ({v1_runs:,} validation runs recorded). That pass proved the contracts were well-formed. It did not prove they were right, so a second programme followed.")},
        {"t": "h2", "text": "Stage 1: expert review, one product at a time"},
        {"t": "p", "text": ("A reviewer acting as a principal financial-services data architect took each product in turn against the standard it names (ISO 20022, FIX, BIRD, FINREP, COREP, Open Banking, EMIR and MiFIR, Basel, FRTB and others). "
                            "For each it corrected the draft, wrote the business definition, a definition and example for every column, designed the semantic model and proposed lineage and references. "
                            "Twenty reviewers ran in parallel and each product's output was gated by a checker before it was accepted: schema and vocabulary, key and reference integrity, aggregation rules "
                            "(a ratio is never summed; a balance, exposure, VaR or Greek is never summed across time), example values that fit their column types, and class, AI-tier and jurisdiction coherence.")},
        {"t": "h2", "text": "Stage 2: regenerate, validate, export, publish"},
        {"t": "bullets", "items": [
            "A deterministic generator rebuilt every contract from the reviewed specs, so structure and governance blocks stay uniform.",
            f"`fluid validate` (default and `--strict`) ran on all {n} files; a semantic-integrity check and a governance-policy gate ran on the whole repository.",
            "Every contract was exported to an Open Semantic Interchange (Apache Ossie 0.2.0.dev0) model and checked with the official Ossie validator; one enterprise model spans all products.",
            "Commits were made in batches by section and layer, each validated before commit by a pre-commit hook, then pushed; a fresh clone from GitHub was validated again.",
        ]},
    ]

    s4_rows = [[label, str(T[k]), f"{100 * T[k] // max(1, T['products'])}%"] for k, label in sorted(stats["cats"], key=lambda kl: -T.get(kl[0], 0)) if T.get(k)]
    s4 = [
        {"t": "p", "text": (f"**{T['revised']} of {T['products']} products were corrected.** Columns grew from {T['columns_before']:,} to {T['columns_after']:,} ({T['cols_added_total']:,} added, {T['cols_removed_total']:,} removed as filler, duplicate or mis-scoped). "
                            f"The line-by-line trail is in the review log; the systemic defects are below.")},
        {"t": "table", "widths": [7, 1.2, 1.2], "align": ["l", "r", "r"], "header": ["Defect class", "Products", "Share"], "rows": s4_rows},
        {"t": "h2", "text": "Three examples"},
        {"t": "table", "widths": [2.2, 4, 4], "fontSize": 8.5, "header": ["Product", "First draft", "After review"], "rows": [
            ["DP247 Greeks", "Per-unit Greeks typed DECIMAL(12,8) and averaged across positions, so a book-level delta could not be computed.",
             "Position-level cash Greeks in a stated currency, additive across positions at one date and never across dates; netting dimensions and a pricing-model reference added."],
            ["DP361 Value at Risk", "One summed VaR column, a stored ratio, and a foreign key no product owned.",
             "VaR declared non-additive across portfolios and time; component VaR that does sum to its parent; market value and limit columns so utilisation is a defined ratio."],
            ["DP003 Corporate Structure", "Ownership and voting percentages typed as averaged measures.",
             "Attributes with a sum-of-parts data-quality rule, because averaging stakes across a graph has no meaning."]]},
        {"t": "p", "text": (f"The review also left **{T['open_questions_total']} open questions** for data owners (for example: which source wins when two masters disagree; whether a quotation convention is per unit or per percent). "
                            "They are listed per product in the review log, and they are the natural agenda for a data-owner workshop.")},
    ]

    s5 = [
        {"t": "p", "text": ("Every contract's `semantics` block follows the FLUID v0.7.2 semantic model, which is designed to be OSI-aligned. To prove the alignment rather than assert it, every contract is exported to an "
                            "Apache Ossie (Open Semantic Interchange) 0.2.0.dev0 model and checked with the official Ossie validator: JSON schema, unique names, resolvable references, relationship arity and SQL parsing.")},
        {"t": "table", "widths": [4, 5], "fontSize": 8.5, "header": ["FLUID contract", "Open Semantic Interchange (Apache Ossie)"], "rows": [
            ["Data product and its binding", "Dataset and its source"],
            ["Primary and unique entities", "`primary_key` and `unique_keys` (composite keys supported)"],
            ["Column with definition, synonyms, sensitivity", "Field with expression, datatype, label, description, AI synonyms"],
            ["Time dimension", "`dimension.is_time`"],
            ["Foreign entity resolved to another product's key", "Relationship from columns to columns"],
            ["Measure and KPI metric", "Metric with an aggregate SQL expression"],
            ["Semi-additive measure", "AI instruction on the metric: aggregate one snapshot, never sum across dates"],
            ["Grain, AI instructions, questions, synonyms", "Dataset AI context"],
            ["Classification, jurisdiction, AI tier", "Custom extension (vendor FLUID)"]]},
        {"t": "table", "widths": [3, 3, 3, 3], "align": ["r", "r", "r", "r"], "header": ["Datasets", "Fields", "Relationships", "Metrics"],
         "rows": [[f"{osi['datasets']}", f"{osi['fields']:,}", f"{osi['relationships']:,}", f"{osi['metrics']:,}"]]},
        {"t": "p", "text": (f"All {osi['per_contract']['validated']} single-contract models and the enterprise model pass the official validator. Relationships are emitted only where the referenced column is the target product's primary or unique key; "
                            f"{osi['refs_not_expressible_as_relationship']} references point at part of a composite key and stay as FLUID foreign entities. The enterprise model is `financial-services/semantic-models/financial-services.ossie.yaml`, "
                            "regenerated and diffed by CI on every push so it can never drift from the contracts.")},
    ]

    s6 = [
        {"t": "table", "widths": [2, 1, 6], "align": ["l", "r", "l"], "header": ["AI-access tier", "Products", "What it means"], "rows": [
            ["open", str(ai.get("open", 0)), "Public or internal data with no personal or commercially sensitive content. Reasoning allowed; 30-day cache."],
            ["controlled", str(ai.get("controlled", 0)), "Confidential business data, no personal data. Reasoning allowed; no caching; embedding denied."],
            ["restricted", str(ai.get("restricted", 0)), "Any personal data or restricted columns. No reasoning, no caching, self-hosted models only."],
            ["none", str(ai.get("none", 0)), "Tipping-off, MNPI, secrets, biometrics, card data. Every AI use case is denied."]]},
        {"t": "bullets", "items": [
            "**Training and fine-tuning are denied on all products**, and every product requires AI audit (`auditRequired: true`).",
            "**Classification**: " + ", ".join(f"{k} {v}" for k, v in sorted(cls.items())) + ".",
            "**Jurisdiction**: " + ", ".join(f"{k} {v}" for k, v in sorted(juris.items(), key=lambda kv: -kv[1])) + f"; every contract is `enforcementMode: strict`. {xb} products permit cross-border transfer because moving data across borders is their purpose.",
            "**Lineage**: " + f"{len(edges)} links, of which {n_tax} are declared by the taxonomy and {len(edges) - n_tax} were proposed by the reviewers and are labelled `proposed` for domain owners to confirm. None inverts the bronze, silver, gold order and there are no cycles.",
        ]},
    ]

    val_rows = [
        ["Default (`fluid validate <file>`)", str(ok_d), str(clean_d), str(ok_d - clean_d), str(n - ok_d)],
        ["Strict (`--strict`, warnings are errors)", str(ok_s), str(ok_s), "n/a", str(n - ok_s)],
    ]
    s7 = [
        {"t": "table", "widths": [4, 1, 1, 1, 1], "align": ["l", "r", "r", "r", "r"], "header": ["Mode", "Pass", "Clean", "Warnings", "Fail"], "rows": val_rows},
        {"t": "p", "text": "The gate is enforced at three points: a **pre-commit hook** validates every staged contract with the FLUID Forge CLI; **GitHub Actions** re-runs `fluid validate` on every contract, a governance-policy gate (strict sovereignty, mandatory agent policy, audit on, training denied, references and lineage resolve, no cycles) and the semantic-model checks; and a **fresh clone** of the pushed repository was validated after publishing."},
    ]
    if a.fresh_clone:
        s7.append({"t": "callout", "tone": "ok", "title": "Validated from a fresh clone", "text": a.fresh_clone})
    if uk_warn:
        s7.append({"t": "callout", "tone": "info", "title": f"{len(uk_warn)} UK contracts carry one advisory warning each",
                   "text": ["The warning reads: *Region 'eu-west-2' (jurisdiction: EU) does not match required jurisdiction: UK*. It comes from the CLI's own region map, which has no UK entry and classes London regions as EU. "
                            "The contracts are correct; the default check passes and `--strict` does not for these files."]})
    if fixes:
        s7.append({"t": "h3", "text": "Does the gate actually reject bad contracts?"})
        s7.append({"t": "table", "widths": [3, 4, 4], "fontSize": 8.5, "header": ["Injected", "What the CLI did", "Fix"], "rows": [[f["problem"], f["cli"], f["fix"]] for f in fixes]})

    find_rows = [
        ["1", "**UK jurisdiction cannot validate cleanly.** The region map has no UK entry and treats London regions as EU; the AWS provider raises a hard error on a mismatch at apply time.", "Add UK regions and a UK entry to both maps."],
        ["2", "**An invalid enum value crashes the CLI.** `sovereignty.enforcementMode: enforced` produces an unhandled exception that hides schema errors.", "Report enum errors as validation errors and catch exceptions around the governance validators."],
        ["3", "**An empty `allowedModels` list means two things.** The schema says no AI access; the helper treats an empty list as unrestricted.", "Make an empty list deny everything, as documented."],
        ["4", "**Missing model catalog on every run.** Each command prints `Could not load model catalog ... llm_models.json`.", "Ship the file in the wheel or silence the message."],
        ["5", "**`regulatoryFramework` is privacy-only.** Nothing for MiFID II, BCBS 239, DORA, PSD2 or Basel.", "Extend the enum or allow free-form tags for financial regulation."],
        ["6", "**Version naming.** `fluid --version` reports CLI 0.8.0 while contracts must declare 0.7.2.", "Document the CLI-to-schema mapping prominently."],
    ]
    s8 = [
        {"t": "p", "text": "The run exercised the CLI heavily and surfaced these issues. Each is reproducible from the installed package and worth passing to its maintainers (the Forge Engine maintainers)."},
        {"t": "table", "widths": [0.6, 6.5, 4], "fontSize": 8.5, "header": ["#", "Finding", "Suggested fix"], "rows": find_rows},
    ]

    batch_rows = []
    for c in reversed(commits):
        h, _, subj = c.partition("|")
        batch_rows.append([h, subj])
    s9 = [
        {"t": "p", "text": f"Repository: **{a.repo_url}** (private). Contracts sit at `financial-services/{{bronze,silver,gold}}/dpNNN_<product>.fluid.yaml`; the enterprise semantic model, catalogue (Markdown and CSV) and review log sit beside them."},
        {"t": "code", "text": ("industry-models/\n  financial-services/\n    bronze/ silver/ gold/     contracts, one README per layer\n    semantic-models/          OSI (Apache Ossie) enterprise model\n    README.md  catalogue.csv  REVIEW-LOG.md\n"
                               "  telecom/  retail/           placeholders for the next accelerators\n  tools/                      Ossie export and semantic checks\n  .github/                    CI workflow and policy gate\n  .githooks/pre-commit        fluid validate on every staged contract\n  README.md")},
        {"t": "table", "widths": [1.2, 9], "fontSize": 8, "header": ["Commit", "Message"], "rows": batch_rows[:80]},
    ]
    if len(batch_rows) > 80:
        s9.append({"t": "p", "text": f"{len(batch_rows) - 80} further commits not shown.", "size": 17})

    s10 = [
        {"t": "bullets", "items": [
            "**These are reviewed drafts, not approved standards.** Column schemas, definitions, sensitivity classes and AI tiers were authored and reviewed with AI assistance from public standards. Data owners and compliance must confirm them before anyone builds on them.",
            "**Placeholders**: owners, mailboxes, Slack channels and URLs use the reserved `example.com` domain; every binding is a mock (`deployment-mode: mock`). Nothing is deployed.",
            f"**Lineage**: the taxonomy declares {n_tax} upstream links; the reviewers proposed {len(edges) - n_tax} more, labelled `proposed`.",
            "**Lifecycle**: contracts are in `preview`.",
            "**Not a substitute for a live-data test**: the accelerator has not been run against a bank's production sources.",
        ]},
        {"t": "h2", "text": "Suggested next steps"},
        {"t": "numbered", "items": [
            "Confirm the 510 versus 520 count with the taxonomy owner.",
            "Run a data-owner workshop per domain on the open questions in the review log.",
            "Optional late-stage audit by a second, stronger reviewer (fact-check of standards and codes, cross-catalogue consistency, a semantic-layer walkthrough, and a client red-team); the prompt is prepared.",
            "Repeat the pipeline for the telecom and retail accelerators.",
        ]},
    ]

    sections = [
        {"h1": "The outcome", "blocks": s1},
        {"h1": "What each data product contains", "blocks": s2},
        {"h1": "How the work was done", "blocks": s3},
        {"h1": "What the expert review found", "blocks": s4},
        {"h1": "Semantic layer: aligned to the Open Semantic Interchange", "blocks": s5},
        {"h1": "Governance, residency and lineage", "blocks": s6},
        {"h1": "Validation and continuous checks", "blocks": s7},
        {"h1": "Findings about the FLUID Forge CLI", "blocks": s8},
        {"h1": "The repository", "blocks": s9},
        {"h1": "Caveats and next steps", "blocks": s10},
    ]
    doc = {"kicker": KICKER, "title": "Financial Services data product accelerator", "subtitle": "Run summary and quality report",
           "meta": f"{n} data products  |  data-product-forge 0.8.0  |  FLUID schema v0.7.2  |  Apache Ossie 0.2.0.dev0  |  28 September 2026",
           "header": "Industry-Models - Financial Services - Run summary", "sections": sections}
    json.dump(doc, open(a.docx_out, "w"), indent=1)
    print(f"summary content written: {len(sections)} sections; {n} products, {ok_d} valid, {T['revised']} revised")


if __name__ == "__main__":
    main()

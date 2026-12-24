#!/usr/bin/env python3
"""Post-run review: measure a pack against the skill's quality bars, compare with the last review, and write the
report that drives the next improvement of the skill.

Usage:
  post_run_review.py --repo . --pack <pack> [--industry workbench/<pack>/industry.yaml] [--gates]   # after a run
  post_run_review.py --repo . --ci                                                                # every pack, summary only

After a run it writes workbench/<pack>/review/metrics-<date>.json and post-run-review-<date>.md. The report lists:
the metrics; the change since the previous review; every finding below a quality bar (reference/10); the gate results
(with --gates); and the review questions the agent must answer before closing the run, each answer turning into a
skill change, a CHANGELOG entry or an explicit "no change". In --ci mode it prints a short summary for every pack
(and appends it to $GITHUB_STEP_SUMMARY) and always exits 0: it informs, it never blocks.
"""
import argparse
import datetime
import glob
import json
import os
import re
import statistics
import subprocess
import sys

import yaml

LAYERS = ("bronze", "silver", "gold")
BARS = {  # the quality bars from reference/05 and reference/06, as numbers; reference/10 explains each
    "columns_min": 8, "columns_max": 16, "description_min": 240, "description_max": 520,
    "col_definition_pct": 95.0, "col_example_pct": 95.0, "col_synonyms_pct": 60.0, "col_business_definition_pct": 95.0,
    "products_with_metric_pct": 90.0, "products_with_ai_instructions_pct": 95.0, "silver_gold_without_inputs": 0,
    "usecases_with_regulations_pct": 80.0, "usecase_metrics_min": 1, "review_months_max": 12,
}


def pct(n, d):
    return round(100.0 * n / d, 1) if d else 0.0


def load_contracts(repo, pack):
    out = []
    for layer in LAYERS:
        for f in sorted(glob.glob(os.path.join(repo, pack, layer, "*.fluid.yaml"))):
            try:
                out.append((f, layer, yaml.safe_load(open(f, encoding="utf-8"))))
            except yaml.YAMLError as e:
                out.append((f, layer, {"_error": str(e)}))
    return out


def contract_metrics(contracts, titles):
    m = {"products": len(contracts), "by_layer": {l: sum(1 for _, x, _ in contracts if x == l) for l in LAYERS}}
    cols_n, desc_bad, no_grain, no_metric, no_ai, no_inputs, unparsable = [], [], [], [], [], [], []
    cols = {"all": 0, "definition": 0, "example": 0, "synonyms": 0, "business_definition": 0, "sensitivity": 0}
    domains, versions, ptype, tiers, mock, example_owner, strict, dq_rules = {}, {}, 0, {}, 0, 0, 0, []
    few_cols, many_cols = [], []
    for f, layer, d in contracts:
        name = os.path.basename(f)
        if "_error" in d:
            unparsable.append(name)
            continue
        versions[str(d.get("fluidVersion"))] = versions.get(str(d.get("fluidVersion")), 0) + 1
        ptype += 1 if (d.get("metadata") or {}).get("productType") else 0
        domains[d.get("domain")] = domains.get(d.get("domain"), 0) + 1
        desc = " ".join(str(d.get("description", "")).split())
        if not BARS["description_min"] <= len(desc) <= BARS["description_max"]:
            desc_bad.append(f"{name} ({len(desc)} chars)")
        if not (d.get("labels") or {}).get("grain"):
            no_grain.append(name)
        ex = (d.get("exposes") or [{}])[0]
        schema = [c for c in (ex.get("contract") or {}).get("schema", []) if not str(c.get("name", "")).startswith("_")]
        cols_n.append(len(schema))
        if len(schema) < BARS["columns_min"]:
            few_cols.append(f"{name} ({len(schema)})")
        if len(schema) > BARS["columns_max"]:
            many_cols.append(f"{name} ({len(schema)})")
        for c in schema:
            cols["all"] += 1
            cols["definition"] += len(str(c.get("description", ""))) >= 30
            lab = c.get("labels") or {}
            cols["example"] += bool(lab.get("example"))
            cols["synonyms"] += bool(lab.get("synonyms"))
            cols["business_definition"] += bool(c.get("businessDefinition"))
            cols["sensitivity"] += bool(c.get("sensitivity"))
        sem = ex.get("semantics") or {}
        if not sem.get("metrics"):
            no_metric.append(name)
        if not (sem.get("labels") or {}).get("ai-instructions"):
            no_ai.append(name)
        if layer != "bronze" and not d.get("consumes"):
            no_inputs.append(name)
        tier = ((ex.get("policy") or {}).get("agentPolicy") or {}).get("labels", {}).get("ai-access-tier", "unset")
        tiers[tier] = tiers.get(tier, 0) + 1
        mock += ((ex.get("binding") or {}).get("labels") or {}).get("deployment-mode") == "mock"
        example_owner += "example.com" in str((d.get("metadata") or {}).get("owner", {}).get("email", ""))
        strict += (d.get("sovereignty") or {}).get("enforcementMode") == "strict"
        dq_rules.append(len(((ex.get("contract") or {}).get("dq") or {}).get("rules", [])))
    n = len(contracts) - len(unparsable)
    m.update({
        "fluid_versions": versions, "product_type_declared": ptype,
        "domains": domains, "domain_strings": len(domains),
        "domain_strings_not_in_industry_yaml": sorted(k for k in domains if titles and k not in titles),
        "columns_per_product": {"min": min(cols_n or [0]), "median": statistics.median(cols_n or [0]), "max": max(cols_n or [0])},
        "col_definition_pct": pct(cols["definition"], cols["all"]), "col_example_pct": pct(cols["example"], cols["all"]),
        "col_synonyms_pct": pct(cols["synonyms"], cols["all"]), "col_business_definition_pct": pct(cols["business_definition"], cols["all"]),
        "col_sensitivity_pct": pct(cols["sensitivity"], cols["all"]), "columns_total": cols["all"],
        "products_with_metric_pct": pct(n - len(no_metric), n), "products_with_ai_instructions_pct": pct(n - len(no_ai), n),
        "silver_gold_without_inputs": len(no_inputs), "ai_tiers": tiers, "sovereignty_strict": strict,
        "bindings_mock": mock, "owners_on_example_com": example_owner,
        "dq_rules_per_product_median": statistics.median(dq_rules or [0]),
        "_lists": {"description_out_of_range": desc_bad, "no_grain_label": no_grain, "no_metric": no_metric,
                   "no_ai_instructions": no_ai, "silver_gold_without_inputs": no_inputs, "few_columns": few_cols,
                   "many_columns": many_cols, "unparsable": unparsable},
    })
    return m


def usecase_metrics(repo, pack):
    files = sorted(glob.glob(os.path.join(repo, pack, "use-cases", "*", "*.usecase.yaml")))
    docs = [(f, yaml.safe_load(open(f, encoding="utf-8"))) for f in files]
    m = {"use_cases": len(docs)}
    if not docs:
        return m
    fn, vt, regs, prods, mets, drivers, published, low_metric = {}, {}, 0, [], [], [], 0, []
    for f, d in docs:
        sp = d["spec"]
        fn[d["metadata"]["function"]] = fn.get(d["metadata"]["function"], 0) + 1
        vt[sp["value"]["type"]] = vt.get(sp["value"]["type"], 0) + 1
        regs += bool(sp.get("regulations"))
        prods.append(len(sp["dataProducts"]))
        mets.append(len(sp["metrics"]))
        drivers.append(len(sp["value"]["drivers"]))
        published += any(x.get("basisType") == "published" for x in sp["value"]["drivers"])
        if len(sp["metrics"]) < 2:
            low_metric.append(d["metadata"]["slug"])
    m.update({"by_function": fn, "value_types": vt, "with_regulations_pct": pct(regs, len(docs)),
              "products_per_use_case_median": statistics.median(prods), "metrics_per_use_case_median": statistics.median(mets),
              "drivers_per_use_case_median": statistics.median(drivers), "with_published_basis": published,
              "_lists": {"one_metric_only": low_metric}})
    manifest = yaml.safe_load(open(os.path.join(repo, pack, "pack.yaml"), encoding="utf-8"))
    rb = datetime.date.fromisoformat(str(manifest["metadata"]["reviewBy"]))
    m["review_by"] = str(rb)
    m["review_months_ahead"] = round((rb - datetime.date.today()).days / 30.4, 1)
    return m


def run(cmd, repo):
    try:
        r = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, timeout=1800)
        tail = [l for l in (r.stdout + r.stderr).strip().splitlines() if l.strip()][-2:]
        return {"cmd": " ".join(cmd), "exit": r.returncode, "tail": tail}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"cmd": " ".join(cmd), "exit": None, "tail": [str(e)]}


def gates(repo, pack):
    py = sys.executable
    g = [run([py, ".github/scripts/check_repo.py"], repo), run([py, "tools/check_semantics.py"], repo),
         run([py, "tools/check_packs.py"], repo), run([py, "tools/build_index.py", "--check"], repo)]
    trace = os.path.join(repo, "workbench", "tools", "trace_lineage.py")
    if os.path.exists(trace):
        out = os.path.join("/tmp", f"trace-{pack}.json")
        g.append(run([py, trace, ".", "--json", out], repo))
        try:
            t = json.load(open(out))
            warn = [w for w in t.get("warnings", []) if f"{pack}/" in json.dumps(w)]
            classes = {}
            for w in warn:
                s = w if isinstance(w, str) else json.dumps(w)
                k = "not a key" if "not a key" in s else "not consumed" if "does not consume" in s else "other"
                classes[k] = classes.get(k, 0) + 1
            g[-1]["pack_warnings"] = classes
        except (OSError, ValueError):
            pass
    audit = os.path.join(os.path.dirname(os.path.abspath(__file__)), "repoint_audit.py")
    g.append(run([py, audit, ".", "--pack", pack], repo))
    return g


def pack_bars(ind_path):
    """The quality bars for one pack: the defaults, with any `bars:` overrides from its industry.yaml.

    An override needs a reason (reference/10 section 3: a bar is a default, not a law):
        bars:
          usecases_with_regulations_pct: {value: 60, reason: "TowerCo operations and efficiency use cases are commercial"}
    """
    bars, notes = dict(BARS), []
    if ind_path and os.path.exists(ind_path):
        for k, v in ((yaml.safe_load(open(ind_path)) or {}).get("bars") or {}).items():
            if k in bars and isinstance(v, dict) and "value" in v and str(v.get("reason", "")).strip():
                bars[k] = v["value"]
                notes.append(f"bar {k} set to {v['value']} for this industry (default {BARS[k]}): {v['reason']}")
            else:
                notes.append(f"ignored bar override {k}: it needs a known bar name, a value and a reason")
    return bars, notes


def findings(cm, um, bars=None):
    global BARS
    saved, BARS = BARS, (bars or BARS)
    try:
        return _findings(cm, um)
    finally:
        BARS = saved


def _findings(cm, um):
    f = []
    L = cm["_lists"]
    for key, label in [("unparsable", "contracts do not parse"), ("few_columns", f"products have fewer than {BARS['columns_min']} columns"),
                       ("many_columns", f"products have more than {BARS['columns_max']} columns"),
                       ("description_out_of_range", f"descriptions outside {BARS['description_min']}-{BARS['description_max']} characters"),
                       ("no_grain_label", "products have no grain label"), ("no_metric", "products declare no KPI metric"),
                       ("no_ai_instructions", "products have no AI instructions"), ("silver_gold_without_inputs", "silver or gold products consume nothing")]:
        if L.get(key):
            f.append(f"{len(L[key])} {label}: {', '.join(L[key][:8])}{' ...' if len(L[key]) > 8 else ''}")
    for k in ("col_definition_pct", "col_example_pct", "col_synonyms_pct", "col_business_definition_pct", "products_with_metric_pct",
              "products_with_ai_instructions_pct"):
        if cm.get(k, 100) < BARS[k]:
            f.append(f"{k} is {cm[k]}% (bar {BARS[k]}%)")
    if cm["domain_strings_not_in_industry_yaml"]:
        f.append(f"domain strings not in industry.yaml: {cm['domain_strings_not_in_industry_yaml']}")
    if cm["product_type_declared"] < cm["products"] and any(v not in ("0.7.2",) for v in cm["fluid_versions"]):
        f.append(f"metadata.productType declared on {cm['product_type_declared']} of {cm['products']} products (required from 0.7.3)")
    if um.get("use_cases"):
        if um["with_regulations_pct"] < BARS["usecases_with_regulations_pct"]:
            f.append(f"use cases with regulations: {um['with_regulations_pct']}% (bar {BARS['usecases_with_regulations_pct']}%)")
        if um.get("review_months_ahead", 99) > BARS["review_months_max"] or um.get("review_months_ahead", 0) < 0:
            f.append(f"pack.yaml reviewBy {um['review_by']} is {um['review_months_ahead']} months away (bar: 0-{BARS['review_months_max']})")
        if um["_lists"]["one_metric_only"]:
            f.append(f"{len(um['_lists']['one_metric_only'])} use cases have only one metric (info)")
    return f


QUESTIONS = [
    "Which phase took longest, and what would have made it faster (a script, a template field, a better brief)?",
    "Which gate failed first, why, and what rule or checker would have caught it earlier?",
    "What did reviewers or checkers keep fixing? Turn the most frequent fix into a rule in reference/05 or a checker.",
    "Which instruction in SKILL.md, a reference chapter or a template was ambiguous or wrong? Rewrite it.",
    "Which finding above is a real defect in the pack, and which is a quality bar that should change? Say which, and why.",
    "What did this industry need that the method did not anticipate (a sector shape, a reference model, a key, a regulation type)?",
    "Which manual step should become a script next time? Add it to the CHANGELOG 'Next' list with its priority.",
    "What would make the output more useful to the Command Centre, the website library or the Forge Engine?",
]


def delta(cur, prev):
    out = []
    for k, v in cur.items():
        if k.startswith("_") or not isinstance(v, (int, float)):
            continue
        p = prev.get(k)
        if isinstance(p, (int, float)) and p != v:
            out.append(f"{k}: {p} -> {v}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--pack", default="")
    ap.add_argument("--industry", default="")
    ap.add_argument("--gates", action="store_true")
    ap.add_argument("--ci", action="store_true")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    packs = [a.pack] if a.pack else sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(repo, "*", "pack.yaml")))
    summary = ["### Industry-model quality review (skills/industry-model-builder)", "",
               "| Pack | Products | Columns | Example % | Metric % | Use cases | Findings |", "|---|---:|---:|---:|---:|---:|---:|"]
    for pack in packs:
        ind = a.industry or os.path.join(repo, "workbench", pack, "industry.yaml")
        titles = set()
        if os.path.exists(ind):
            titles = {d["title"] for d in (yaml.safe_load(open(ind)) or {}).get("domains", [])}
        cm = contract_metrics(load_contracts(repo, pack), titles)
        um = usecase_metrics(repo, pack)
        bars, bar_notes = pack_bars(ind)
        fs = findings(cm, um, bars) + [f"(info) {n}" for n in bar_notes]
        summary.append(f"| {pack} | {cm['products']} | {cm['columns_total']} | {cm['col_example_pct']} | {cm['products_with_metric_pct']} | {um.get('use_cases', 0)} | {len(fs)} |")
        if a.ci:
            continue
        today = datetime.date.today().isoformat()
        rdir = os.path.join(repo, "workbench", pack, "review")
        os.makedirs(rdir, exist_ok=True)
        prev_files = sorted(f for f in glob.glob(os.path.join(rdir, "metrics-*.json")) if not f.endswith(f"metrics-{today}.json"))
        prev = json.load(open(prev_files[-1])) if prev_files else {}
        g = gates(repo, pack) if a.gates else []
        metrics = {"date": today, "pack": pack, "contracts": {k: v for k, v in cm.items() if k != "_lists"},
                   "use_cases": {k: v for k, v in um.items() if k != "_lists"}, "findings": fs, "gates": g}
        json.dump(metrics, open(os.path.join(rdir, f"metrics-{today}.json"), "w"), indent=1, default=str)
        changes = delta(metrics["contracts"], prev.get("contracts", {})) + delta(metrics["use_cases"], prev.get("use_cases", {}))
        md = [f"# Post-run review: {pack} ({today})", "",
              "Written by `skills/industry-model-builder/scripts/post_run_review.py`. Answer every question in section 5, then apply",
              "the answers to the skill (reference chapters, templates, scripts), add a CHANGELOG entry and bump the version.", "",
              "## 1. Metrics", "", "```json", json.dumps({"contracts": metrics["contracts"], "use_cases": metrics["use_cases"]}, indent=1, default=str), "```", "",
              "## 2. Change since the previous review", ""]
        md += [f"- {c}" for c in changes] or [f"- {'no previous review' if not prev else 'no change'}"]
        md += ["", "## 3. Findings against the quality bars", ""] + ([f"- {x}" for x in fs] or ["- none"])
        md += ["", "## 4. Gates", ""]
        md += [f"- `{x['cmd']}` exit {x['exit']}: {' / '.join(x['tail'])}" + (f" | pack lineage warnings {x['pack_warnings']}" if x.get("pack_warnings") else "") for x in g] or ["- not run (use --gates)"]
        md += ["", "## 5. Review questions (answer each; every answer becomes a skill change or an explicit no-change)", ""]
        md += [f"{i}. {q}\n   - Answer:" for i, q in enumerate(QUESTIONS, 1)]
        md += ["", "## 6. Skill changes made from this review", "", "- (list each change with the file it touched, then add the CHANGELOG entry)", ""]
        path = os.path.join(rdir, f"post-run-review-{today}.md")
        open(path, "w").write("\n".join(md))
        print(f"{pack}: {len(fs)} findings; report {os.path.relpath(path, repo)}")
        for x in fs:
            print("  -", x[:200])
    if a.ci:
        text = "\n".join(summary) + "\n"
        print(text)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as fh:
                fh.write(text)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # noqa: BLE001 - in CI this script informs, it never blocks
        if "--ci" in sys.argv:
            print(f"post-run review could not complete: {e!r}")
            sys.exit(0)
        raise

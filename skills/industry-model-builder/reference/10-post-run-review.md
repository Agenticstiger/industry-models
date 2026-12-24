# 10. The post-run review program (every run, before you close it)

The skill improves only if every run feeds back what it learned. The review program makes that automatic. A script
measures the pack against the quality bars and compares it with the last review. The agent then answers a fixed set of
questions, and each answer becomes a skill change or an explicit "no change, because ...".

## 1. Run it

```bash
python skills/industry-model-builder/scripts/post_run_review.py --repo . --pack <pack> --industry workbench/<pack>/industry.yaml --gates
```

It writes `workbench/<pack>/review/metrics-<date>.json` and `workbench/<pack>/review/post-run-review-<date>.md`, and
prints the findings. Commit both: the series of reviews is the pack's quality history.

CI runs the same script in summary mode (`--ci`) on every push and writes a table to the GitHub step summary. It never
fails the build: it informs.

## 2. What it measures

**Contracts:**
- products by layer, `fluidVersion`, and `productType` declared;
- columns per product, and per column the share with a definition, an example, synonyms, a business definition and a sensitivity;
- descriptions within 240 to 520 characters, and the grain label;
- products with at least one KPI metric and with AI instructions;
- silver and gold products that consume nothing;
- domain strings against `industry.yaml`;
- AI-tier mix, strict sovereignty, mock bindings and placeholder owners;
- DQ rules per product.

**Use cases:** the count, the function folders, the value types, the share naming regulations, the products, metrics and drivers per
use case, published bases, and how far away the review date is.

**Gates (with `--gates`):** `check_repo.py`, `check_semantics.py`, `check_packs.py`, `build_index.py --check`, the
lineage trace (with this pack's warning classes) and the identity audit.

## 3. The quality bars

| Bar | Value | Source |
|---|---|---|
| Columns per product | 8 to 16 (a gold 360-degree view may justify more: say so in the review) | `05` section 2 |
| Description | 240 to 520 characters | `05` section 1 |
| Columns with a definition of 30+ characters, an example, a business definition | at least 95% each | `05` sections 1 and 8 |
| Columns with synonyms | at least 60% (every key, time and measure column) | `05` section 8 |
| Products with a KPI metric | at least 90% | `05` section 2 |
| Products with AI instructions | at least 95% | `05` section 8 |
| Silver or gold products with no inputs | 0 | `05` section 7 |
| `productType` declared | every product, from 0.7.3 | `01` section 6 |
| Use cases naming regulations | at least 80% | `06` section 8 |
| Review date | within 12 months | `01` section 2 |

A bar is a default, not a law. If a finding is right for this industry (a wide gold view, an unregulated activity),
record why in the review. If it is right for the whole industry, set it in `industry.yaml` with the reason, and the
review applies it and reports it as information:

```yaml
bars:
  usecases_with_regulations_pct: {value: 60, reason: "why this industry differs"}
```

If it will recur in every industry, change the default here and in `post_run_review.py` together.

## 4. Closing the review

1. Fix the real defects the findings show, in the pack, and re-run the gates.
2. Answer the eight questions in section 5 of the report: speed, first gate failure, repeated fixes, ambiguous
   instructions, real defects versus wrong bars, what the industry needed that the method missed, the next automation, and
   value to the Command Centre, the website and the Forge Engine.
3. Turn each answer into a change. A new rule goes into the reference chapter it belongs to. A new failure mode goes into
   `09-lessons-learned.md`. A repeated manual step becomes a script, or an item in the CHANGELOG "Next" list. An unclear
   template field gets rewritten.
4. Add the CHANGELOG entry and bump `version` in `SKILL.md`:
   - patch for wording or fixes;
   - minor for new rules, templates or scripts;
   - major for a change to the method's phases.
5. Commit with the pack, or separately, as `skill: v<x.y.z> after the <pack> run`, and push.
6. Refresh any downloadable copies the maintainers keep (a zip of the skill folder and the single-file Markdown).

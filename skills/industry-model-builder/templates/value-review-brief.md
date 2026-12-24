<!-- Template (skill 1.10.0): the expert value review every pack runs before its use-case values go live (or soon after,
for packs already live). The brief and its logs live in the pack's local `usecases/` working folder (not committed).
How to run it: rank the pack's use cases by live "likely" value into sets of 20 (review/value_review_plan.json); one
strong-model reviewer per set; launch the top two sets first, the rest after the first log exists so they follow its
standard and settle double counts; pass cross-set findings to running reviewers by message. Replace the
industry-specific parts (reference institution, the industry's value traps, its regulations) and keep the rest. -->

# Brief: expert value review of Energy and Utilities use cases (skill industry-model-builder v1.9.1, Phase 6 review)

Today is 2026-12-07. You are one of several expert reviewers of the 120 live use cases of the **Energy and Utilities
industry model**, acting as the CFO and chief regulatory officer of an integrated European energy and utilities group.
The values for this pack have not been expert-reviewed, so drafted values tend to be too high: size them against a
reference group of the right scale, and compare with the totals of packs already reviewed. Make every use case true, defensible and
useful. Your prompt names your set (V1, V2...) and its 20 use cases, highest value first.

Work in your own checkout of this repository only (a git worktree is fine).
Never run git or emit_usecases.py.

## The reference group (size every value for it)
energy-utilities/pack.yaml `referenceInstitution`: an integrated European group in four EU member states with 9 GW of
generation (4 GW wind and solar, gas-fired and hydro plants, a minority nuclear stake), an independent transmission
operator with 8,000 km of lines, distribution networks with 5.5 million electricity and 2 million gas connections and 4.5
million smart meters, gas storage and an LNG terminal stake, a water concession serving 2.5 million people, district heating
in three cities, 15,000 public EV charge points, a trading desk and 6 million retail accounts; revenue about EUR 18bn,
EBITDA about EUR 3.6bn. EU law first; a GB-only or US-only rule (Ofgem RIIO, NERC, FERC) is never the basis of value or a
binding regulation here.

## Where each use case lives
`workbench/<pack>/usecases/review/value_review_plan.json` (`rows[]`: slug, live likely value, source): every one
is a key in a batch file `workbench/<pack>/usecases/repo_authoring/batch*.json` (format in
the run's use-case brief and reference/06 section 8). Edit that key there. Check with:
`python skills/industry-model-builder/scripts/check_usecase_batch.py --workdir workbench/<pack>/usecases --repo . --pack <pack> <batch file>` (fail 0).
Read each use case's research record in `workbench/<pack>/usecases/merged/library.json` (by slug) and the
products it names (`workbench/<pack>/products/DPnnn.json`).

## What to check and fix, use case by use case (most effort on 1)
1. **Value model.** Volume x unit value x change, each with a stated basis, sized for the reference group.
   - **Regulated networks (transmission, distribution, gas, water, heat where regulated):** cost savings largely pass to
     customers through the regulatory settlement. Value to the group is only the share it keeps (an efficiency-sharing
     factor, typically 20 to 50% within a period, say which you assume) or the return on capex avoided (WACC on the asset
     base, never the capex itself). Never value a whole regulatory allowance or the whole network capex as group gain.
   - No fine or penalty at its maximum; no industry-wide or sector-wide figure as the group's own.
   - No double counting across the pack: network losses, outage and interruption costs, imbalance costs, bad debt, EU
     ETS allowances, fuel, maintenance, inspection effort, staff effort and regulatory penalties each counted once; keep a
     pool in the use case whose products actually move it and cut the others.
   - Effort savings at a plausible loaded cost (EUR 70k to 110k an FTE) and a realistic share of the work.
   - One-off programmes (meter roll-outs, lead pipe replacement) value only the yearly effect of better data, not the
     programme budget.
   - Widen ranges and lower confidence where the basis is an assumption; a figure taken from a source must be in it.
   - Sense check: the whole pack should be credible for EUR 18bn revenue and EUR 3.6bn EBITDA (the reviewed telco sits near
     1% of revenue). Say in your log what share of revenue your set now represents.
2. **Unbundling.** A network use case never uses retail or trading data to benefit the group's supplier, and the reverse
   (Directive (EU) 2019/944 unbundling): fix or flag.
3. **Regulations.** Only binding EU instruments (or member-state law the record cites), one spelling each; proposals are
   never binding.
4. **Products and metrics.** 3 to 6 products, each metric declared by its product; if none fits, a `_metric_requests`
   entry, using the best existing metric meanwhile.
5. **Text.** `problem` at most 35 words, third person; no company, vendor or person names.
6. **Curate.** If a use case cannot be made credible for this group, mark it `curate-out` in your log with the reason;
   do not delete it.

## Log and reply
Write `workbench/<pack>/usecases/review/<your set>.md`: per use case `keep`, `revised` or `curate-out`, the old
and new likely annual value, and up to 4 one-line changes with reasons. End with your set's total likely value before
and after, and the double counts you found with other sets (slugs).
Final reply, at most 8 lines: use cases reviewed, revised, curate-out candidates, total likely before and after, the
three biggest corrections, and any metric requests.

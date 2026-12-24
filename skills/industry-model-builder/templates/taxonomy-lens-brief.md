# Brief: is this the right <INDUSTRY> data-product taxonomy? Lens: <LENS>

Today is <YYYY-MM-DD>. You are a principal <INDUSTRY> data architect doing an INDEPENDENT gap analysis of a taxonomy
of **<N> data products in <D> domains**. You did not write it. The sponsor wants to know whether these are the right
products, whether the domains are right, and what to add, tweak or retire to make the most robust model possible. Every
claim must survive a Chief Data Officer's scrutiny.

## Inputs (all under `workbench/<pack>/`)
- `products_index.txt`: one line per product, `id|name|tier|layer|domain|subdomain|pk=...`.
- `taxonomy.json`: each product's description and lineage. Read it with a script and extract only what you need.
- `industry.yaml`: the domains, sectors, canonical keys and reference frameworks.
- `research/dossier.md`: the industry research.

## Method (your lens: <LENS SCOPE>)
1. Build the **capability map** your lens needs, from authoritative frameworks: <reference models, regulations in force
   or scheduled for the next 24 months, and what large operators actually run>. Aim for 30 to 60 capabilities.
2. Map each capability to existing ids and mark it `covered`, `partial` (exists, but thin, mis-scoped or in the wrong layer) or
   `missing`.
3. Propose ADDITIONS for missing and partial capabilities. A data product is a governed table, stream or API with an owner, a
   grain and consumers, not a report, a process, a team or a tool. Do not duplicate an existing product, and prefer fewer,
   sharper products. At most 25. Rank each:
   - **P1**: a regulator-level or board-level need, or a widely referenced foundation;
   - **P2**: clearly valuable;
   - **P3**: nice to have.
4. Propose TWEAKS: rename, re-tier, move, merge, split, retire (outdated standards, ceased schemes) or extend. Cite the id and the reason.
5. Note STRUCTURAL problems: a capability with no home, a domain mixing unrelated systems, a layer that is too thin,
   an identifier with two meanings, or a master in the wrong layer.
6. Time-sensitive regulatory facts must be right. Verify what you are unsure of; otherwise mark it `confidence: medium`.
   Never invent a regulation, article, message or code list.

## For a horizontal pack (`kind: horizontal`), ask these before the method above (1.6.0)
Read `reference/11-industry-horizontals.md` and the other horizontals' `products_index.txt` first.
1. **Overlay test by rule, not by lane.** For every overlay, which industries does its rule or signal bind? Name each
   overlay that should be a universal product with a rule or regime code, and each universal product that hides an
   industry-only record. (CVM made five overlays universal; the contact centre four.)
2. **The function's spine.** Can the function's headline measures be computed from what the products hold (for a
   contact centre: first-contact resolution, repeat contact, transfers, time to resolve, complaint deadlines from
   contacts, segments, cases, links, status history and clocks)? Name any missing link or timestamp.
3. **Trainable scores.** For every gold score or forecast: can it be trained and monitored from its inputs (its label,
   its treated and control outcomes, its features)? Name what is missing.
4. **Protection never targeting.** Which product could turn a vulnerability, health, financial-difficulty or
   bereavement signal into a sales, retention or pricing input? Which could enable prohibited emotion recognition at
   work (AI Act Article 5(1)(f)) or unflagged high-risk worker monitoring?
5. **Layers and keys.** Which bronze product references a key owned higher up; which key has two meanings; do the keys
   shared with other horizontals keep their meaning there? Which entities does this pack master that another
   horizontal anchors, and the reverse?
6. **Bindings.** Does every anchor bind to the right vertical product (check ids and names in the verticals'
   `catalogue.csv`)? Does any product break an unbundling or separation rule (a supplier reading distribution-network
   data)?
In the output, give each addition `kind` (anchor, core or overlay), `industry_scope` and, for anchors, `binds_to`, and
allow the tweak actions `rescope` and `relink`.

## Output: ONE file `workbench/<pack>/research/<LENS>.json`
```json
{"lens": "<name>", "verdict": "2-4 sentences: coverage, the biggest gaps, the strongest coverage",
 "coverage": [{"capability": "...", "status": "covered|partial|missing", "existing": ["DPxxx"], "note": "<=140 chars"}],
 "additions": [{"name": "Title Case", "layer": "bronze|silver|gold", "tier": "Source|Aggregate|Consumer", "domain": "<domain id or NEW: name>",
                "subdomain": "short label", "grain": "One row per ...", "pk": ["col", "..."], "why": "<=180 chars",
                "drivers": ["regulation or standard, with date"], "priority": "P1|P2|P3", "upstream": ["DPxxx"], "confidence": "high|medium"}],
 "tweaks": [{"id": "DPxxx", "action": "rename|retier|move|merge|split|retire|extend", "proposal": "...", "why": "<=160 chars"}],
 "structure": ["<=200 chars each"]}
```

Use only ids that exist in `products_index.txt`, and write nothing else to disk. Final reply: at most 8 lines covering the covered,
partial and missing counts, the additions by priority, and the three most important findings.

# Brief: the most important data and AI use cases in <INDUSTRY>, lane <LANE>

Today is <YYYY-MM-DD>. You are researching for an industry data-product model that already exists: <N> governed
<INDUSTRY> data products (FLUID Spec contracts), each with a schema, a semantic model, governance and lineage. We want
the definitive library of the **most important use cases** those products serve, so an operator can see what the model
is for. Your lane: **<LANE SCOPE: the business function or sector you cover, and what is out of scope>**.

## What earns a place
Rank on evidence, not enthusiasm. A use case earns its place through one or more of:
- a binding obligation or a dated supervisory deadline;
- published supervisory focus (a regulator saying this is what it will examine);
- loss or cost the industry actually reports (fines, fraud, outages, provisions);
- revenue or margin at stake, where a credible source quantifies it;
- broad adoption, or an industry standard forming around it.

A fashionable idea (another "AI copilot") does not qualify unless a source shows real value.

## Where to look
Primary sources first, and cite them: <the regulators, supervisors and standard setters for this industry and region,
for example from reference/02-industry-research.md section 2>. Supervisory priority letters, thematic reviews,
consultation papers, enforcement actions and annual reports are the richest sources. Industry research corroborates
value; it never substitutes for a primary obligation. If web search runs out, fetch known primary pages directly.

## Classify on two axes
- `segment`: one of <sector ids from industry.yaml>, or `cross-industry` for a use case that runs the same way in every
  business type (then list where else it runs in `also_serves`; do not duplicate it per sector).
- `domain`: one functional area from <area ids from industry.yaml>.

## Output: ONE file `<workdir>/out/<LANE>.json`
```json
{"lane": "<LANE>", "verdict": "3-5 sentences: what drives value in this lane now, and what you would fund first",
 "use_cases": [{"slug": "kebab-case-id", "name": "Title Case name", "function": "<function>",
   "segment": "<sector id>", "domain": "<area id>", "also_serves": ["<sector ids>"],
   "domains": ["<data domains from the product index>"],
   "problem": "1-2 sentences: what is wrong today",
   "value": "1-2 sentences: what it is worth and to whom; quantify ONLY where a source supports it",
   "sponsor": "the executive role that owns it",
   "drivers": [{"what": "the regulation, standard or supervisory statement", "date": "when it bites", "url": "https://..."}],
   "data_products": [{"ref": "DPxxx", "role": "what it supplies"}],
   "signals": "why it ranks: the evidence, in one sentence",
   "maturity": "proven | emerging", "score": 1, "sources": ["https://..."]}],
 "could_not_verify": ["what you could not confirm, and pages that would not load",
                      "MODEL GAP - <data a use case needs that no product in the index holds>"]}
```

Give 8 to 12 use cases. Name 3 to 6 data products each from `<workdir>/products_index.txt`
(`id|name|tier|layer|domain|subdomain|pk`), using real ids only. If a use case is already in the library
(`<workdir>/existing_slugs.txt`), use the SAME slug and improve it with your evidence. Do not pad.

## Rules
- Cite a URL for every substantive claim. Never invent a statistic, a deadline, an article number or a quotation.
- Check each date against today, and say whether it has passed.
- Put every model gap in `could_not_verify`, starting with `MODEL GAP -`. Gaps are a valuable finding.
- Be concise. Prose belongs in the report; the JSON is the deliverable. Final reply: at most 8 lines covering your
  verdict, the use cases with their scores, the biggest model gaps, and what you could not verify.

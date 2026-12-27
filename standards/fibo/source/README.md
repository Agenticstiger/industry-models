# FIBO class list

`classes_prod.json` is the class list of the Financial Industry Business Ontology (FIBO) 2026 Q2 Production release:
one row per class with `qname`, `iri`, `label`, `definition` and `ns` (the module prefix). It is the source from which
`standards/fibo/index.json` is built (`python tools/standards/build_index.py --only fibo`); the index keeps only ids
and names, never the definitions.

Licence: MIT, (c) EDM Council. Attribution: "Financial Industry Business Ontology (FIBO), (c) EDM Council, MIT
License, https://spec.edmcouncil.org/fibo/". The file is annotated in `REUSE.toml`, and the licence text is in
`LICENSES/MIT.txt`.

The file is pinned by the sha256 recorded in `standards/registry.yaml` (entry `fibo`).

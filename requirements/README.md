# requirements

Hash-pinned installs for CI and contributors. Edit the `.in` file, then recompile from the repository root:

```
uv pip compile --universal --generate-hashes --python-version 3.11 requirements/<name>.in -o requirements/<name>.txt
```

Install with `pip install --require-hashes -r requirements/<name>.txt`.

`alignment.in` needs `--prerelease=allow`: sssom-py 0.4.23 reads SSSOM 1.1 through `sssom-schema` 1.1.0a6, a
pre-release, and the mapping files use SSSOM 1.1 terms. It is the only pre-release in the set.

`alignment.in` is also compiled with `--python-version 3.13` and installs on Python 3.13 or later. sssom-py brings in
Sphinx through linkml, and only the Sphinx releases for Python 3.13 accept docutils 0.23.1, which fixes two known faults.

| File | Used by |
|---|---|
| `ci.txt` | the pack checks (PyYAML, jsonschema, sqlglot, pytest) |
| `forge-0.50.3.txt` | `fluid validate` (Forge Engine 0.50.3, the release `.github/scripts/pick_packs.py` pins) |
| `alignment.txt` | `.github/workflows/alignment.yml` (adds sssom-py) |
| `dev.txt` | a contributor's environment: `ci` plus `forge-0.50.3` |

When `pick_packs.py` pins another Forge release, add `requirements/forge-<version>.in` and its `.txt`.
Dependabot (`pip` ecosystem on `/requirements`) proposes updates to the `.txt` files.

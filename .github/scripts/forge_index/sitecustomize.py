"""Hand the FLUID Forge CLI its composition index from a table built once per CI job.

Python imports `sitecustomize` at start-up when its folder is on PYTHONPATH. When FLUID_COMPOSITION_INDEX names a
table written by build_composition_index.py, `_index_entry` (the CLI function that parses one sibling contract for its
id and product type) answers from the table; a path the table does not hold falls through to the CLI's own function.
Nothing else in `fluid validate` changes. Without the variable this file does nothing.
"""
import json
import os

_TABLE_PATH = os.environ.get("FLUID_COMPOSITION_INDEX")
if _TABLE_PATH:
    try:
        from fluid_build.forge import product_types as _pt

        with open(_TABLE_PATH, encoding="utf-8") as _fh:
            _TABLE = json.load(_fh)
        _ORIGINAL = _pt._index_entry

        def _index_entry_from_table(candidate):
            key = os.path.realpath(str(candidate))
            if key in _TABLE:
                value = _TABLE[key]
                return None if value is None else (value[0], value[1])
            return _ORIGINAL(candidate)

        _pt._index_entry = _index_entry_from_table
    except Exception:  # noqa: BLE001 - any problem: the CLI scans as it always did
        pass

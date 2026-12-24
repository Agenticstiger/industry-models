"""Loader for the standards term index, for the alignment check.

    from tools.standards.load import load_index, term_ids   # or: import load (script dir on sys.path)

An index is read from standards/<id>/index.json when committed (redistribute: true), otherwise from
the cache (<IM_STANDARDS_CACHE or ~/.cache/industry-models/standards>/<id>/index.json), which
`build_index.py` writes after `fetch.py`. Names and ids only; there are no descriptions.
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
STANDARDS_DIR = REPO / "standards"


def _cache_dir() -> Path:
    env = os.environ.get("IM_STANDARDS_CACHE")
    return Path(env).expanduser() if env else Path.home() / ".cache" / "industry-models" / "standards"


def index_path(standard_id: str) -> Path:
    committed = STANDARDS_DIR / standard_id / "index.json"
    if committed.exists():
        return committed
    cached = _cache_dir() / standard_id / "index.json"
    if cached.exists():
        return cached
    raise FileNotFoundError(
        f"no index for standard {standard_id!r}: run `python tools/standards/fetch.py --only {standard_id}` "
        f"then `python tools/standards/build_index.py --only {standard_id}`"
    )


@lru_cache(maxsize=None)
def load_index(standard_id: str) -> dict:
    return json.loads(index_path(standard_id).read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def term_ids(standard_id: str) -> frozenset:
    return frozenset(t["id"] for t in load_index(standard_id)["terms"])


def available() -> list[str]:
    ids = {p.parent.name for p in STANDARDS_DIR.glob("*/index.json")}
    ids |= {p.parent.name for p in _cache_dir().glob("*/index.json")}
    return sorted(ids)

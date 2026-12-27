"""Shared helpers for the standards layer: registry reading, cache layout, archive members.

Stdlib only so that fetch.py runs anywhere.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import tarfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
REGISTRY = REPO / "standards" / "registry.yaml"
USER_AGENT = "industry-models-standards-fetch/1"


def cache_dir() -> Path:
    env = os.environ.get("IM_STANDARDS_CACHE")
    return Path(env).expanduser() if env else Path.home() / ".cache" / "industry-models" / "standards"


# ---------------------------------------------------------------- mini YAML
def _scalar(text: str):
    text = text.strip()
    if text.startswith('"'):
        return json.loads(text)
    if text == "true":
        return True
    if text == "false":
        return False
    if text == "[]":
        return []
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    return text


def parse_registry_text(text: str):
    """Parse the restricted YAML subset used by registry.yaml (see its header)."""
    lines = []
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        lines.append(raw.rstrip())
    pos = 0

    def indent_of(s: str) -> int:
        return len(s) - len(s.lstrip(" "))

    def parse(indent: int):
        nonlocal pos
        if lines[pos].lstrip().startswith("- "):
            out = []
            while pos < len(lines) and indent_of(lines[pos]) == indent and lines[pos].lstrip().startswith("- "):
                lines[pos] = " " * (indent + 2) + lines[pos].lstrip()[2:]
                out.append(parse(indent + 2))
            return out
        out = {}
        while pos < len(lines) and indent_of(lines[pos]) == indent:
            key, _, val = lines[pos].strip().partition(":")
            pos += 1
            if val.strip() == "":
                out[key] = parse(indent_of(lines[pos]))
            else:
                out[key] = _scalar(val)
        return out

    return parse(0)


def load_registry(path: Path = REGISTRY) -> dict:
    return parse_registry_text(path.read_text())


def entry(registry: dict, standard_id: str) -> dict:
    for e in registry["standards"]:
        if e["id"] == standard_id:
            return e
    raise KeyError(standard_id)


def allowed_urls(registry: dict) -> set[str]:
    return {s["url"] for e in registry["standards"] for s in e["sources"] if "url" in s}


# ---------------------------------------------------------------- cache layout
def url_key(url: str) -> str:
    return hashlib.sha1(url.encode()).hexdigest()[:8]


def download_path(std_id: str, url: str) -> Path:
    base = url.rstrip("/").rsplit("/", 1)[-1] or "download"
    return cache_dir() / std_id / f"{url_key(url)}-{base}"


def extract_dir(std_id: str, url: str) -> Path:
    return cache_dir() / std_id / f"{url_key(url)}-x"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe(rel: str) -> bool:
    p = Path(rel)
    return not p.is_absolute() and ".." not in p.parts


def extract_members(archive: Path, dest: Path, patterns: list[str]) -> list[str]:
    """Extract archive members matching any glob (tar: top directory stripped). Returns relative names."""
    got: list[str] = []
    dest.mkdir(parents=True, exist_ok=True)
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                name = info.filename
                if info.is_dir() or not _safe(name):
                    continue
                if any(fnmatch.fnmatchcase(name, p) for p in patterns):
                    target = dest / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(z.read(info))
                    got.append(name)
    else:
        with tarfile.open(archive) as t:
            for m in t:
                if not m.isreg():
                    continue
                name = m.name.split("/", 1)[1] if "/" in m.name else m.name
                if not _safe(name):
                    continue
                if any(fnmatch.fnmatchcase(name, p) for p in patterns):
                    target = dest / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    f = t.extractfile(m)
                    target.write_bytes(f.read())
                    got.append(name)
    return got


def source_files(entry_: dict, src: dict) -> list[Path]:
    """Local paths of the files a registry source provides (after fetch)."""
    if "local" in src:
        return [REPO / src["local"]]
    p = download_path(entry_["id"], src["url"])
    if "member" not in src:
        return [p]
    d = extract_dir(entry_["id"], src["url"])
    if not d.is_dir():
        return []
    pat = src["member"]
    return sorted(
        f for f in d.rglob("*") if f.is_file() and fnmatch.fnmatchcase(f.relative_to(d).as_posix(), pat)
    )

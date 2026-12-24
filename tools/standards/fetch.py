#!/usr/bin/env python3
"""Download the pinned standards sources into the cache and verify their sha256.

  fetch.py [--only id ...]        download missing or stale files, verify sha256
  fetch.py [--only id ...] --pin  also write observed sha256 values into the registry

Only URLs listed in standards/registry.yaml are ever fetched. Files go to the cache
(~/.cache/industry-models/standards, override with IM_STANDARDS_CACHE), never into the repo.
Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import std_common as common  # noqa: E402


def human(n: int) -> str:
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{n / 1e3:.1f} kB"


def download(url: str, dest: Path, allowed: set[str]) -> str:
    if url not in allowed:
        raise SystemExit(f"refusing URL not in registry: {url}")
    if not url.startswith("https://"):
        raise SystemExit(f"refusing non-https URL: {url}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": common.USER_AGENT})
    import hashlib

    h = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as out:
        while chunk := r.read(1 << 20):
            h.update(chunk)
            out.write(chunk)
    tmp.replace(dest)
    return h.hexdigest()


def pin_registry(path: Path, observed: dict[str, str]) -> int:
    """Rewrite empty/old sha256 lines in place, keyed by the preceding url:/local: line."""
    out, key, changed = [], None, 0
    for line in path.read_text().splitlines():
        s = line.strip().lstrip("- ").strip()
        if s.startswith("url:") or s.startswith("local:"):
            key = json.loads(s.split(":", 1)[1].strip())
        elif s.startswith("sha256:") and key in observed:
            indent = line[: len(line) - len(line.lstrip())]
            if line.lstrip().startswith("- "):
                indent += "  "
            new = f'{indent}sha256: "{observed[key]}"'
            if new != line:
                changed += 1
            line = new
        out.append(line)
    path.write_text("\n".join(out) + "\n")
    return changed


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only", nargs="+", metavar="ID", help="restrict to these standard ids")
    ap.add_argument("--pin", action="store_true", help="write observed sha256 into the registry")
    ap.add_argument("--registry", type=Path, default=common.REGISTRY)
    args = ap.parse_args(argv)

    reg = common.load_registry(args.registry)
    allowed = common.allowed_urls(reg)
    entries = [e for e in reg["standards"] if not args.only or e["id"] in args.only]
    unknown = set(args.only or []) - {e["id"] for e in reg["standards"]}
    if unknown:
        print(f"unknown standard id(s): {sorted(unknown)}", file=sys.stderr)
        return 2

    observed: dict[str, str] = {}
    failures = 0
    total = 0
    for e in entries:
        print(f"== {e['id']}  (redistribute={e['redistribute']})")
        done: set[str] = set()
        patterns: dict[str, list[str]] = {}
        for s in e["sources"]:
            if "member" in s:
                patterns.setdefault(s["url"], []).append(s["member"])
        for s in e["sources"]:
            if "local" in s:
                p = common.REPO / s["local"]
                sha = common.sha256_file(p)
                observed[s["local"]] = sha
                ok = (not s["sha256"]) or s["sha256"] == sha
                print(f"  local {s['local']}  {human(p.stat().st_size)}  {'ok' if ok else 'SHA MISMATCH'}")
                failures += 0 if ok else 1
                continue
            url = s["url"]
            if url in done:
                continue
            done.add(url)
            p = common.download_path(e["id"], url)
            want = s["sha256"]
            state = "cached"
            if p.exists() and want and common.sha256_file(p) != want:
                state = "stale"
                p.unlink()
            if not p.exists():
                state = "stale->downloaded" if state == "stale" else "downloaded"
                try:
                    download(url, p, allowed)
                except Exception as exc:  # network or HTTP error
                    print(f"  FAIL {url}: {exc}")
                    failures += 1
                    continue
            sha = common.sha256_file(p)
            observed[url] = sha
            size = p.stat().st_size
            total += size if state != "cached" else 0
            if want and sha != want:
                print(f"  FAIL sha256 mismatch for {url}\n       want {want}\n       got  {sha}")
                p.unlink()
                failures += 1
                continue
            note = "ok" if want else "unpinned (run --pin)"
            if url in patterns:
                names = common.extract_members(p, common.extract_dir(e["id"], url), patterns[url])
                note += f", extracted {len(names)} member(s)"
                if not names:
                    print(f"  FAIL no archive member matched {patterns[url]} in {url}")
                    failures += 1
            print(f"  {state:18} {human(size):>9}  {p.name[:60]}  {note}")
    if args.pin and not failures:
        n = pin_registry(args.registry, observed)
        print(f"pinned: {n} sha256 line(s) updated in {args.registry}")
    elif args.pin:
        print("not pinning: failures above", file=sys.stderr)
    print(f"downloaded this run: {human(total)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Financial Services parity: rebuild the website's former single file (public/data/phoenix-library.json) from the
compiled per-industry files and compare it, field by field, with a saved copy of that file.

Industries the old file did not have (added since) are left out of the comparison. Used once, to prove the move to
site contract v1 lost nothing; kept so the proof can be repeated.

    python tools/site_export/parity_fs.py --live phoenix-library.json [--fs-library ../fluid-accelerator-build/usecases/merged]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_site_bundle as bsb  # noqa: E402


def diff(a, b, path="", out=None):
    out = [] if out is None else out
    numbers = isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) and not isinstance(b, bool)
    if type(a) is not type(b) and not numbers:
        out.append((path, a, b))
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append((f"{path}.{k}", "<absent>", b[k]))
            elif k not in b:
                out.append((f"{path}.{k}", a[k], "<absent>"))
            else:
                diff(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append((f"{path}[len]", len(a), len(b)))
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out)
    elif a != b:
        out.append((path, a, b))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=str(bsb.ROOT))
    ap.add_argument("--live", required=True, help="a saved copy of the former public/data/phoenix-library.json")
    ap.add_argument("--fs-library", help="the FS use-case library the former file was built from")
    a = ap.parse_args()
    repo, live = Path(a.repo), json.loads(Path(a.live).read_text(encoding="utf-8"))
    files, _ = bsb.build(repo, "production", Path(a.fs_library) if a.fs_library else None)
    known = {i["id"] for i in live["industries"]}
    registry = [e for e in files["index.json"]["industries"] if e["id"] in known]
    fs = {k.split("/", 1)[1]: v for k, v in files.items() if k.startswith("fs/")}
    generated = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%cs"], capture_output=True, text=True).stdout.strip()
    rebuilt = bsb.legacy_view(registry, fs, files["index.json"]["source"]["commit"], generated)
    d = diff(live, rebuilt)
    print(f"{len(d)} differing values")
    for p, x, y in d[:40]:
        print(f"  {p}: {json.dumps(x, ensure_ascii=False)[:90]} -> {json.dumps(y, ensure_ascii=False)[:90]}")
    sys.exit(0)


if __name__ == "__main__":
    main()

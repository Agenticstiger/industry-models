#!/usr/bin/env python3
"""Top-level resources of TM Forum Open APIs, read from the OpenAPI `paths` of the cached specs.

Usage: tmf_resources.py [--pack P | --apis 620,621,...] [--root DIR] [--cache DIR]

A top-level resource is the first path segment of an API (`/productOffering`, `/productOffering/{id}`) other than the
notification plumbing (`/hub`, `/listener/...`), with its first letter upper-cased, kept when the pinned index holds
it as a class (a v5 `*_RES` wrapper never counts). This is how the `resources:` map of telecom/alignment/config.yaml
was built. With --pack the APIs are the TMF numbers its contracts cite (`standards:` labels) plus those its
column_map points to, and the result is printed as the YAML to paste under `resources:`.
"""
import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alignlib as A  # noqa: E402

SKIP = {"hub", "listener"}


def cache_dir():
    env = os.environ.get("IM_STANDARDS_CACHE")
    base = os.path.expanduser(env) if env else os.path.expanduser("~/.cache/industry-models/standards")
    return os.path.join(base, "tmf-openapi")


def api_paths(cache, num):
    """The `paths` keys of the cached spec of TMF<num>, or None when the API is not cached."""
    files = sorted(glob.glob(os.path.join(cache, f"*TMF{num}*")))
    if not files:   # a few specs carry no TMF number in the file name: go by the registry's `file:` of the prefix
        with open(os.path.join(A.REPO, "standards", "registry.yaml"), encoding="utf-8") as fh:
            m = re.search(r'prefix: "tmf%s"\s+prefix_iri: "[^"]*"\s+file: "([^"]+)"' % num, fh.read())
        files = sorted(glob.glob(os.path.join(cache, f"*-{m.group(1)}"))) if m else []
    if not files:
        return None
    f = files[0]
    with open(f, encoding="utf-8") as fh:
        doc = json.load(fh) if f.endswith(".json") else A.load_yaml(f)
    return list((doc or {}).get("paths") or {})


def resources_of(paths, prefix, terms):
    out = set()
    for p in paths:
        seg = p.strip("/").split("/")[0]
        if not seg or seg in SKIP or seg.startswith("{"):
            continue
        name = seg[0].upper() + seg[1:]
        if f"{prefix}:{name}" in terms:
            out.add(name)
    # `CancelX` is the cancellation task of X, not a resource of its own
    return sorted(n for n in out if not (n.startswith("Cancel") and n[6:] in out))


def apis_of_pack(root, pack, std):
    nums = set()
    for p in A.load_pack(root, pack).values():
        nums.update(re.findall(r"TMF\s?(\d{3})", str(p["standards"])))
    for q in std.get("column_map", {}).values():
        m = re.match(r"tmf(\d{3}):", q)
        if m:
            nums.add(m.group(1))
    return sorted(nums)


def build(root, nums, cache=None):
    index = A.load_index(root, "tmf-openapi")
    terms = A.terms_by_id(index)
    cache = cache or cache_dir()
    res, missing = {}, []
    for n in nums:
        paths = api_paths(cache, n)
        if paths is None:
            missing.append(n)
            continue
        r = resources_of(paths, f"tmf{n}", terms)
        if r:
            res[f"tmf{n}"] = r
        else:
            missing.append(n)
    return res, missing


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pack")
    ap.add_argument("--apis", help="comma-separated TMF numbers")
    ap.add_argument("--root", default=A.REPO)
    ap.add_argument("--cache")
    a = ap.parse_args(argv)
    root = os.path.abspath(a.root)
    if a.pack:
        cfg = A.load_config(root, a.pack)
        std = next(s for s in cfg["standards"] if s["id"] == "tmf-openapi")
        nums = apis_of_pack(root, a.pack, std)
    elif a.apis:
        nums = [x.strip() for x in a.apis.split(",") if x.strip()]
    else:
        ap.error("give --pack or --apis")
    res, missing = build(root, nums, a.cache)
    print("resources:")
    for k in sorted(res):
        print(f"  {k}: [{', '.join(res[k])}]")
    if missing:
        print("# no cached spec or no indexed resource for TMF" + ", TMF".join(missing), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())

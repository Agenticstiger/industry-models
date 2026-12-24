#!/usr/bin/env python3
"""Turn the v2 run-summary content model into the shape the HTML artifact page expects (adds the product register).

Usage: summary_html_v2.py --summary docbuild/v2/summary.json --catalog gen/catalog.json --vlog gen/vlog.jsonl --out docbuild/v2/summary_html.json
"""
import argparse
import json


def latest(path):
    out = {}
    for line in open(path):
        r = json.loads(line)
        out[r["id"]] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--summary", required=True)
    ap.add_argument("--catalog", required=True)
    ap.add_argument("--vlog", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    C = json.load(open(a.summary))
    cat = json.load(open(a.catalog))
    v = latest(a.vlog)
    reg = []
    for p in cat:
        r = v.get(p["id"], {})
        status = "pass" if r.get("valid") and not r.get("warnings") else ("pass, 1 advisory" if r.get("valid") else "fail")
        reg.append({"id": p["id"], "name": p["name"], "section": p["section"], "layer": p["layer"],
                    "juris": p["juris"], "ai": p["ai"], "cols": p["cols"], "status": status})
    C["register"] = reg
    json.dump(C, open(a.out, "w"))
    print(f"html content model: {len(C['sections'])} sections, {len(reg)} register rows")


if __name__ == "__main__":
    main()

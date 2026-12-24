#!/usr/bin/env python3
"""Check every source the research lanes cite: does the URL resolve, and does the cited page carry the claim's anchor?

Usage: check_sources.py --workdir workbench/<pack>/usecases [--workers 8] [--refetch] [--cache DIR]

For each unique URL in <workdir>/out/*.json (drivers[].url and sources[]) it fetches the page once with curl into
<workdir>/.urlcache/ (untrusted data; never executed; never committed), extracts text (HTML stripped; PDFs through
`pdftotext` when installed, else <workdir>/bin/pdftext, else no text), and records:
  ok       2xx after redirects
  dead     404 / 410: the citation is broken
  blocked  401 / 403 / 429 / 5xx / timeout / empty body: the site refuses automated fetches; unverified, not wrong
It also fetches the URLs a lane's `dossier` cites (regulations, kpis, reference_models, peer_evidence) and records each
under "dossier" in the report, with anchors for regulations (Phase 1 gate; added in 1.7.0).
For each driver it then looks for the claim's anchors on the cited page: regulatory identifiers named in `what`
(e.g. 2023/2225, PS26/1, SS1/23, SR 26-2, EBA/GL/2018/06, BCBS 239, Article 5d) and any 4+ digit figure.
  anchored     every anchor found;  partial  some found;  missing  none found;  no-anchor  claim names no identifier
Writes <workdir>/merged/sourcecheck.json and prints a per-lane summary. A 'missing' is a lead to read by hand, not proof of error.
"""
import argparse
import collections
import concurrent.futures as cf
import glob
import hashlib
import html
import json
import os
import re
import shutil
import subprocess

HERE = None   # the workdir, set in main()
# Dossier sections a new industry's lanes write (RESEARCH_BRIEF dossier block): section -> (claim field, url field).
DOSSIER_KEYS = {"regulations": ("what", "url"), "kpis": ("name", "source_url"),
                "reference_models": ("name", "url"), "peer_evidence": ("fact", "url")}
CACHE = None
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
ANCHOR_RES = [
    r"\b(?:19|20)\d{2}/\d{1,4}\b",                                  # EU acts: 2023/2225, 2024/856
    r"\b(?:PS|CP|SS|FG|GC|DP|TR)\s?\d{1,2}/\d{1,2}\b",   # UK: PS26/1, SS1/23, CP26/18
    r"\bSR\s?\d{2}-\d{1,2}\b",                                       # Fed SR letters
    r"\bEBA/(?:GL|RTS|ITS|Op|REC|DC)/\d{4}/\d{1,3}\b",
    r"\bBCBS\s?\d{2,3}\b", r"\bd\d{3}\b",
    r"\bArt(?:icle)?\.?\s?\d{1,3}[a-z]?\b",
    r"\bRTS\s?\d{1,2}\b", r"\bIFRS\s?\d{1,2}\b", r"\bMarket Watch\s?\d{2,3}\b",
]


def norm(s):
    return re.sub(r"\s+", " ", s).lower()


def anchors(what):
    found = []
    for rx in ANCHOR_RES:
        found += [m.group(0) for m in re.finditer(rx, what)]
    found += [m.group(0) for m in re.finditer(r"\d[\d,\.]{3,}\d", what) if len(re.sub(r"\D", "", m.group(0))) >= 4
              and not re.fullmatch(r"(19|20)\d{2}", re.sub(r"\D", "", m.group(0)))]
    out = []
    for a in found:
        a = a.strip()
        fy = re.fullmatch(r"(?:19|20)(\d\d)/(\d\d)", a)
        if fy and int(fy[2]) == (int(fy[1]) + 1) % 100:   # a financial year such as 2025/26, not an act (1.7.0)
            continue
        if a and a not in out:
            out.append(a)
    return out


def present(anchor, text):
    a = norm(anchor)
    if a in text:
        return True
    a2 = re.sub(r"[\s\.]", "", a)                       # "art. 5d" vs "article 5d" vs "art5d"
    t2 = text.replace(" ", "").replace(".", "")
    if a2.startswith("art"):                             # "Art 8" and "Article 8" both match "Article 8" (1.7.0),
        a2 = re.sub(r"^art(?:icle)?", "art", a2)         # and never "Article 80"
        return re.search(re.escape(a2) + r"(?![0-9])", t2.replace("article", "art")) is not None
    if re.fullmatch(r"[\d,\.]+", anchor):                # figures: ignore thousands separators
        digits = re.sub(r"\D", "", anchor)
        return digits in re.sub(r"[,\.\s]", "", text)
    return a2 in t2


def fetch(url, refetch=False):
    key = hashlib.sha1(url.encode()).hexdigest()
    meta_p, body_p = os.path.join(CACHE, key + ".json"), os.path.join(CACHE, key + ".body")
    if os.path.exists(meta_p) and not refetch:
        return json.load(open(meta_p))
    code, ctype, final = "000", "", url
    # curl would also speak file://, ftp://, gopher:// ...: only https is fetched, and a redirect may not leave https
    if url.startswith("https://"):
        try:
            # publications.europa.eu serves RDF metadata unless asked for the document (1.4.0 lesson): ask for XHTML
            accept = (["-H", "Accept: application/xhtml+xml, text/html;q=0.9"] if "publications.europa.eu" in url else [])
            r = subprocess.run(["curl", "-sSL", "--proto", "=https", "--proto-redir", "=https", "--compressed", "--max-time", "40",
                                "--max-filesize", "40000000", "-A", UA,
                                "-H", "Accept-Language: en-GB,en;q=0.9", *accept, "-o", body_p,
                                "-w", "%{http_code}|%{content_type}|%{url_effective}", "--", url],
                               capture_output=True, text=True, timeout=60)
            code, ctype, final = (r.stdout.split("|", 2) + ["", ""])[:3]
        except subprocess.TimeoutExpired:
            pass
    size = os.path.getsize(body_p) if os.path.exists(body_p) else 0
    text = ""
    if size:
        head = open(body_p, "rb").read(5)
        if head.startswith(b"%PDF") or "pdf" in ctype:
            tool = shutil.which("pdftotext")
            cmd = [tool, "-q", body_p, "-"] if tool else [os.path.join(HERE, "bin", "pdftext"), body_p]
            try:
                text = subprocess.run(cmd, capture_output=True, text=True, timeout=120).stdout if os.path.exists(cmd[0]) else ""
            except (subprocess.TimeoutExpired, OSError):
                text = ""
        else:
            raw = open(body_p, "rb").read().decode("utf-8", "ignore")
            raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
            text = html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))
    c = int(code) if code.isdigit() else 0
    status = ("ok" if 200 <= c < 300 and len(text.strip()) > 200 else
              "dead" if c in (404, 410) else "blocked")
    meta = {"url": url, "code": c, "ctype": ctype, "final": final, "bytes": size, "status": status,
            "text_chars": len(text)}
    json.dump(meta, open(meta_p, "w"))
    open(os.path.join(CACHE, key + ".txt"), "w").write(norm(text))
    return meta


def page_text(url):
    p = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest() + ".txt")
    return open(p).read() if os.path.exists(p) else ""


def main():
    global HERE, CACHE
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True, help="workbench/<pack>/usecases")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--refetch", action="store_true")
    ap.add_argument("--cache", default="", help="URL cache folder (default <workdir>/.urlcache)")
    a = ap.parse_args()
    HERE = os.path.abspath(a.workdir)
    CACHE = os.path.abspath(a.cache) if a.cache else os.path.join(HERE, ".urlcache")
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(os.path.join(HERE, "merged"), exist_ok=True)
    lanes = {}
    for f in sorted(glob.glob(os.path.join(HERE, "out", "*.json"))):
        try:
            lanes[os.path.basename(f)[:-5]] = json.load(open(f))
        except Exception:  # noqa: BLE001
            continue
    urls = set()
    for d in lanes.values():
        for u in d.get("use_cases", []):
            urls |= {x.get("url") for x in u.get("drivers", []) if str(x.get("url", "")).startswith("http")}
            urls |= {s for s in u.get("sources", []) if str(s).startswith("http")}
        for sec, (_, key) in DOSSIER_KEYS.items():   # a new industry's lanes also cite the Phase 1 dossier
            urls |= {x.get(key) for x in (d.get("dossier") or {}).get(sec, []) if str(x.get(key, "")).startswith("http")}
    with cf.ThreadPoolExecutor(a.workers) as ex:
        metas = dict(zip(sorted(urls), ex.map(lambda x: fetch(x, a.refetch), sorted(urls))))
    report = {"urls": metas, "drivers": [], "lanes": {}}
    for lane, d in lanes.items():
        s = {"urls": 0, "ok": 0, "dead": 0, "blocked": 0, "drivers": 0, "anchored": 0, "partial": 0, "missing": 0,
             "no-anchor": 0, "unfetchable": 0}
        lane_urls = set()
        for u in d.get("use_cases", []):
            for x in u.get("drivers", []):
                url, what = x.get("url", ""), x.get("what", "")
                s["drivers"] += 1
                m = metas.get(url)
                anc = anchors(what)
                if not m or m["status"] != "ok":
                    verdict, hits = "unfetchable", []
                elif not anc:
                    verdict, hits = "no-anchor", []
                else:
                    t = page_text(url)
                    hits = [x2 for x2 in anc if present(x2, t)]
                    verdict = "anchored" if len(hits) == len(anc) else "partial" if hits else "missing"
                s[verdict] += 1
                report["drivers"].append({"lane": lane, "slug": u.get("slug"), "what": what, "url": url,
                                          "status": (m or {}).get("status"), "anchors": anc, "found": hits,
                                          "verdict": verdict})
            lane_urls |= {x.get("url") for x in u.get("drivers", [])} | set(u.get("sources", []))
        for url in lane_urls:
            if url in metas:
                s["urls"] += 1
                s[metas[url]["status"]] += 1
        report["lanes"][lane] = s
    report["dossier"] = []                           # dossier citations: regulations get anchors, the rest a status
    for lane, d in lanes.items():
        for sec, (label, key) in DOSSIER_KEYS.items():
            for x in (d.get("dossier") or {}).get(sec, []):
                url, what = x.get(key, ""), str(x.get(label, ""))
                m = metas.get(url)
                anc = anchors(what) if sec == "regulations" else []
                if not m or m["status"] != "ok":
                    verdict, hits = "unfetchable", []
                elif not anc:
                    verdict, hits = "no-anchor", []
                else:
                    t = page_text(url)
                    hits = [x2 for x2 in anc if present(x2, t)]
                    verdict = "anchored" if len(hits) == len(anc) else "partial" if hits else "missing"
                report["dossier"].append({"lane": lane, "section": sec, "what": what, "url": url,
                                          "status": (m or {}).get("status"), "anchors": anc, "found": hits,
                                          "verdict": verdict})
    json.dump(report, open(os.path.join(HERE, "merged", "sourcecheck.json"), "w"), indent=1)
    print(f"{'lane':16s} urls  ok dead blk | drivers anch part miss none unf")
    for lane, s in report["lanes"].items():
        print(f"{lane:16s} {s['urls']:4d} {s['ok']:3d} {s['dead']:4d} {s['blocked']:3d} | {s['drivers']:7d} {s['anchored']:4d} "
              f"{s['partial']:4d} {s['missing']:4d} {s['no-anchor']:4d} {s['unfetchable']:3d}")
    if report["dossier"]:
        c = collections.Counter(x["verdict"] for x in report["dossier"])
        print(f"dossier citations {len(report['dossier'])}: " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    dead = [m["url"] for m in metas.values() if m["status"] == "dead"]
    print(f"unique urls {len(metas)}; dead {len(dead)}")
    for x in dead:
        print("  DEAD", x)


if __name__ == "__main__":
    main()

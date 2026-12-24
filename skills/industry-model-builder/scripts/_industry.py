"""Shared loader for industry.yaml (the single source the pipeline scripts read)."""
import os
import yaml


def check_entries(d, path):
    """An unquoted comma inside a flow mapping ({id: x, title: A, B}) silently cuts the value and adds a key with no
    value. Refuse that, so a truncated title never reaches a contract."""
    for sec in ("sectors", "domains", "areas", "keys", "lanes"):
        for x in d.get(sec) or []:
            if isinstance(x, dict) and any(v is None for v in x.values()):
                empty = [k for k, v in x.items() if v is None]
                raise SystemExit(f"{path}: {sec} entry {x.get('id') or x.get('name')!r} has keys with no value {empty}: "
                                 f"quote any value that contains a comma or a colon")


class Industry:
    def __init__(self, path):
        self.path = os.path.abspath(path)
        d = yaml.safe_load(open(self.path, encoding="utf-8"))
        check_entries(d, self.path)
        self.raw = d
        self.pack = d["pack"]
        self.title = d.get("title", self.pack)
        self.sectors = d.get("sectors", [])
        if not any(s["id"] == "cross-industry" for s in self.sectors):
            self.sectors.append({"id": "cross-industry", "name": "Cross-industry functions", "short": "Cross-industry", "icon": "cross"})
        self.areas = d.get("areas", [])
        self.lanes = d.get("lanes", [])
        self.domains = d.get("domains", [])
        r = d.get("ranking", {})
        self.ranking = {"target": r.get("target", 100), "segment_floor": r.get("segment_floor", 5),
                        "domain_floor": r.get("domain_floor", 3), "cell_cap": r.get("cell_cap", 6),
                        "cross_cap": r.get("cross_cap", 32), "tier1": r.get("tier1", 18.0), "tier2": r.get("tier2", 16.0)}
        h = d.get("heuristics", {})
        self.segment_hints = [tuple(x) for x in h.get("segment", [])]
        self.area_hints = [tuple(x) for x in h.get("area", [])]

    @property
    def sector_ids(self):
        return [s["id"] for s in self.sectors]

    @property
    def area_ids(self):
        return [a["id"] for a in self.areas]

    def sector_labels(self):
        return {s["id"]: (s["name"], s.get("short", s["name"])) for s in self.sectors}

    def area_labels(self):
        return {a["id"]: (a["label"], a.get("short", a["label"])) for a in self.areas}

    def function_area(self):
        out = {}
        for a in self.areas:
            for f in a.get("functions", []):
                out[f] = a["id"]
        return out

    def lane_default_segment(self):
        return {l["id"]: l["default_segment"] for l in self.lanes if l.get("default_segment")}

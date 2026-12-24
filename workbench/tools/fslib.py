#!/usr/bin/env python3
"""Shared library for the FLUID Financial Services accelerator build.

Loads the parsed taxonomy, derives layer / naming / lineage facts, and holds the
vocabulary shared by the spec checker and the contract generator.
"""
import json
import os
import re

# Scratch directory of the Financial Services build tools. No shared default under /tmp: when FS_SCRATCH is unset the
# path below cannot exist or be created, so a tool that needs it fails at first use, while importing this module (as
# trace_lineage.py does) stays safe.
SCRATCH = os.environ.get("FS_SCRATCH") or "/nonexistent/FS_SCRATCH-is-not-set"
REPO = os.environ.get("FS_REPO", os.getcwd())  # the repository checkout
TAXONOMY_JSON = SCRATCH + "/taxonomy.json"

# Taxonomy Tier -> repository layer (the prompt's bronze/silver/gold folders).
LAYER_OF_TIER = {"Source": "bronze", "Aggregate": "silver", "Consumer": "gold"}
LAYER_ROLE = {
    "bronze": "source-aligned",
    "silver": "domain-aggregated",
    "gold": "consumer-aligned",
}

# Taxonomy sections -> domain facts.
SECTIONS = {
    1: dict(slug="reference_data", stream="Reference Data Management"),
    2: dict(slug="open_banking", stream="Open Banking and Digital Channels"),
    3: dict(slug="payments", stream="Payments Processing and Liquidity"),
    4: dict(slug="capital_markets", stream="Trading and Execution"),
    5: dict(slug="securities_finance", stream="Securities Finance and Collateral Optimisation"),
    6: dict(slug="risk_governance", stream="Enterprise Risk and Data Governance"),
    7: dict(slug="regulatory_reporting", stream="Regulatory Reporting and Financial Control"),
    # domains opened by the 2026 taxonomy review, for the products it proposed
    8: dict(slug="lending_credit", stream="Lending and Credit Lifecycle"),
    9: dict(slug="wealth_insurance", stream="Wealth, Asset Management and Insurance"),
    10: dict(slug="treasury_alm", stream="Treasury, ALM and Capital Management"),
    11: dict(slug="financial_crime", stream="Financial Crime, Conduct and Customer Lifecycle"),
    12: dict(slug="cards_acquiring", stream="Cards, Issuing and Merchant Acquiring"),
    13: dict(slug="post_trade", stream="Post-Trade, Clearing and Settlement"),
    14: dict(slug="esg_climate", stream="ESG, Sustainable Finance and Climate"),
}

# ---- vocabulary shared by checker and generator --------------------------------------------
KINDS = {"table", "view", "stream", "api", "file", "time_series", "graph", "feature_store"}
LATENCY = {"realtime", "near_realtime", "intraday", "daily", "periodic"}
CLASSES = {"public", "internal", "confidential", "restricted"}
AI_TIERS = {"open", "controlled", "restricted", "none"}
JURISDICTIONS = {"EU", "UK", "US"}
SENSITIVITIES = {
    "none", "internal", "confidential", "restricted", "pii",
    "tokenized", "encrypted", "anonymized",
}
ROLES_SIMPLE = {"key", "fk", "dim", "time", "attr"}
MEASURE_AGGS = {"sum", "avg", "min", "max", "count_distinct", "median"}
TYPE_RE = re.compile(
    r"^(STRING|INTEGER|BIGINT|DOUBLE|BOOLEAN|DATE|TIMESTAMP|JSON|BINARY|ARRAY<STRING>|DECIMAL\(\d{1,2},\d{1,2}\))$"
)
NUMERIC_TYPE_RE = re.compile(r"^(INTEGER|BIGINT|DOUBLE|DECIMAL\(\d{1,2},\d{1,2}\))$")
TIME_TYPES = {"DATE", "TIMESTAMP"}
ISO_RETENTION_RE = re.compile(r"^P\d{1,3}[YMD]$")
KEBAB_RE = re.compile(r"^[a-z0-9][a-z0-9-]*[a-z0-9]$|^[a-z0-9]$")
COL_RE = re.compile(r"^[a-z][a-z0-9_]{0,47}$")

# Region / jurisdiction knowledge (aligned with the region map inside the FLUID CLI).
JURIS = {
    "EU": dict(
        aws="eu-central-1", gcp="europe-west3",
        allowed=["eu-central-1", "eu-west-1", "europe-west3", "europe-west4"],
        denied=["us-east-1", "us-west-2", "ap-southeast-1"],
        fw=["GDPR"], mechanisms=["SCCs", "BCRs", "Adequacy"], gov="eu",
    ),
    "UK": dict(
        aws="eu-west-2", gcp="europe-west2",
        allowed=["eu-west-2", "europe-west2"],
        denied=["us-east-1", "us-west-2", "ap-southeast-1"],
        fw=["DPA"], mechanisms=["Adequacy", "SCCs"], gov="uk",
    ),
    "US": dict(
        aws="us-east-1", gcp="us-east1",
        allowed=["us-east-1", "us-east-2", "us-east1", "us-central1"],
        denied=["eu-central-1", "eu-west-1", "ap-southeast-1"],
        fw=["CCPA", "CPRA"], mechanisms=["DPF", "SCCs"], gov="us",
    ),
}

FRESHNESS = {  # ISO-8601 maximum staleness by latency class
    "realtime": "PT5S", "near_realtime": "PT1M", "intraday": "PT1H",
    "daily": "PT26H", "periodic": "P1D",
}
LATENCY_P95 = {
    "realtime": "PT1S", "near_realtime": "PT2S", "intraday": "PT5S",
    "daily": "PT10S", "periodic": "PT30S",
}
AVAILABILITY = {
    "realtime": "99.95%", "near_realtime": "99.9%", "intraday": "99.9%",
    "daily": "99.5%", "periodic": "99.0%",
}
MONITOR_WINDOW = {
    "realtime": "PT5M", "near_realtime": "PT15M", "intraday": "PT1H",
    "daily": "P1D", "periodic": "P1D",
}

ACRONYMS = {
    "id", "lei", "isin", "cusip", "sedol", "figi", "bic", "mic", "iban", "uti", "upi", "uetr", "cfi",
    "ubo", "kyc", "aml", "fx", "otc", "etd", "ccp", "csd", "isda", "csa", "im", "vm", "pd", "lgd",
    "ead", "ecl", "rwa", "var", "cet1", "lcr", "nsfr", "cva", "dva", "eba", "ecb", "sec", "cftc",
    "url", "api", "pii", "gl", "ifrs", "sar", "ctr", "tpp", "psu", "vrp", "sca", "fapi", "oidc",
    "jws", "mtls", "utc", "ts", "dt", "cdm", "fix", "otc", "mtm", "dlt", "nav", "etf", "ipo",
    "iso", "swift", "sepa", "chaps", "bacs", "cass", "cop", "atm", "pos", "pan", "pin", "gpi", "rtgs",
    "mt", "mx", "sla", "dq", "cde", "opa", "llm", "ai", "ml", "esg", "csrd", "sfdr", "mrel", "irrbb",
    "alm", "hqla", "gc", "mta", "ia", "mpor", "ota", "ui", "uuid", "ip", "uk", "eu", "us", "ftp",
}


def slugify(text):
    s = text.lower()
    s = re.sub(r"[’'`]", "", s)
    s = re.sub(r"[^a-z0-9]+", "_", s)
    return s.strip("_")


def kebab(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s


def title_from_col(name):
    out = []
    for tok in name.split("_"):
        if not tok:
            continue
        out.append(tok.upper() if tok in ACRONYMS else tok.capitalize())
    return " ".join(out)


def _tokens(cell):
    return [t.strip() for t in re.split(r"/", cell) if t.strip()]


def load_taxonomy():
    """Return the taxonomy as a list of dicts with derived fields."""
    rows = json.load(open(TAXONOMY_JSON))
    out = []
    for r in rows:
        layer = LAYER_OF_TIER[r["tier"]]
        sec = SECTIONS[r["section_no"]]
        up, mid, down = [x.strip() for x in r["lineage"].split("->")]
        up_tokens = _tokens(up)
        up_dp = [t for t in up_tokens if re.fullmatch(r"DP\d{3}", t)]
        up_sys = [t for t in up_tokens if not re.fullmatch(r"DP\d{3}", t)]
        down_tokens = _tokens(down)
        slug = slugify(r["name"])
        rec = dict(r)
        rec.update(
            layer=layer,
            domain_slug=sec["slug"],
            value_stream=sec["stream"],
            slug=slug,
            contract_id=f"{layer}.{sec['slug']}.{slug}_v1",
            expose_id=slug,
            filename=f"{r['id'].lower()}_{slug}.fluid.yaml",
            relpath=f"financial-services/{layer}/{r['id'].lower()}_{slug}.fluid.yaml",
            up_dp=up_dp,
            up_sys=up_sys,
            down_tokens=down_tokens,
        )
        out.append(rec)
    return out


def by_id(taxonomy):
    return {p["id"]: p for p in taxonomy}


def load_specs(spec_dir):
    """Load every spec JSON file under spec_dir into {DPxxx: spec}."""
    specs = {}
    for fn in sorted(os.listdir(spec_dir)):
        if not fn.endswith(".json"):
            continue
        data = json.load(open(os.path.join(spec_dir, fn)))
        items = data if isinstance(data, list) else data.get("products", [])
        for s in items:
            specs[s["id"]] = s
    return specs


def parse_rule(rule):
    """Parse a column rule string ('enum:A|B', 'range:0..1', 'regex:^x$') -> validationRules entry."""
    kind, _, body = rule.partition(":")
    if kind == "enum":
        vals = body.split("|")
        if not (2 <= len(vals) <= 14) or any(not re.fullmatch(r"[A-Za-z0-9_.+\-]+", v) for v in vals):
            raise ValueError("enum needs 2-14 values of [A-Za-z0-9_.+-]")
        return {"type": "enum", "constraint": " | ".join(vals),
                "message": "Value must be one of: " + ", ".join(vals)}
    if kind == "range":
        m = re.fullmatch(r"(-?\d+(?:\.\d+)?)?\.\.(-?\d+(?:\.\d+)?)?", body)
        if not m or (m.group(1) is None and m.group(2) is None):
            raise ValueError("range must look like 0..1, 0.. or ..100")
        lo, hi = m.group(1), m.group(2)
        parts = []
        if lo is not None:
            parts.append(f">= {lo}")
        if hi is not None:
            parts.append(f"<= {hi}")
        return {"type": "range", "constraint": " AND ".join(parts),
                "message": "Value must satisfy " + " and ".join(parts)}
    if kind == "regex":
        re.compile(body)
        return {"type": "regex", "constraint": body, "message": "Value must match pattern " + body}
    raise ValueError("rule must start with enum:, range: or regex:")


# Controlled vocabulary of subdomains (each becomes one owning team, fs-<kebab>). Order = taxonomy section.
SUBDOMAINS = {
    1: ["Legal Entity and Party Data", "Instrument Reference Data", "Market and Rates Reference Data",
        "Financial Crime Reference Data", "Collateral and Margin Reference Data",
        "Enterprise Metadata and Governance Reference", "Product and Account Reference Data",
        "Settlement and Custody Reference Data"],
    2: ["Open Banking Account Information", "Open Banking Open Data", "Consent and Variable Recurring Payments",
        "Identity and API Security", "Retail Servicing and Channels", "Retail Lending and Credit",
        "Retail Cards and Payments", "Customer Data and Vulnerability", "Customer Analytics and Personalisation"],
    3: ["ISO 20022 Payment Messaging", "Legacy and Scheme Payment Formats", "Cash Management and Liquidity",
        "Payment Screening and Fraud", "Payment Operations and Reconciliation", "Payment Tracking and Directories",
        "RTGS and Settlement Finality"],
    4: ["Market Data Capture", "Order Book and Microstructure Analytics", "Execution and Algorithmic Trading",
        "Low-Latency Infrastructure", "Derivatives and CDM Modelling", "Post-Trade and Corporate Actions",
        "Market Surveillance", "Wealth and Portfolio Management", "Digital Assets and Tokenisation",
        "Prime Services and Primary Markets"],
    5: ["Securities Lending", "Repo and Funding", "Collateral and Margin Management",
        "Securities Settlement and Custody", "Triparty and CCP Connectivity", "Collateral Risk and Analytics",
        "Tokenised Collateral and DLT", "Securities Finance Revenue and Billing"],
    6: ["Data Quality and BCBS 239", "Market Risk", "Counterparty Credit Risk", "Liquidity and Capital Management",
        "Credit Risk and Provisioning", "Financial Crime Compliance", "Conduct and Trade Surveillance",
        "Operational and Technology Risk", "Model Risk and AI Governance", "Data Mesh Governance and Policy",
        "Privacy and Data Protection", "Enterprise Risk and Audit", "Climate and ESG Risk"],
    7: ["BIRD Regulatory Data Model", "ECB Statistical Reporting", "Supervisory Reporting",
        "Transaction and Trade Reporting", "Financial Control and Accounting", "Financial Crime Reporting",
        "Sustainability and Public Disclosure", "Data Mesh Specifications", "Capital and Resolution Reporting",
        "Legacy and Infrastructure Integration"],
}

# subdomains opened by the 2026 taxonomy review, for the products it proposed
SUBDOMAINS.setdefault(1, []).extend(["Customer and Party Master"])
SUBDOMAINS.setdefault(2, []).extend(["Deposits and Account Services", "Open Banking Payment Initiation"])
SUBDOMAINS.setdefault(6, []).extend(["Identity and Access Governance", "Operational Resilience and ICT Third-Party Risk"])
SUBDOMAINS.setdefault(7, []).extend(["Fund Supervisory Reporting"])
SUBDOMAINS.setdefault(8, []).extend(["Collections and Workout", "Credit Decisioning", "Credit Risk Mitigation", "Facilities and Limits", "Loan Book Core", "Loan Servicing"])
SUBDOMAINS.setdefault(9, []).extend(["Advice and Suitability", "Client Portfolios and Mandates", "Fund Accounting", "Fund Liquidity", "Mandate Compliance", "Performance and Attribution", "Product Disclosure", "Solvency II Reporting", "Transfer Agency"])
SUBDOMAINS.setdefault(10, []).extend(["ALM and IRRBB", "Capital Management", "Funding and Capital Instruments", "Funds Transfer Pricing", "Liquidity Risk", "Profitability and Cost Allocation"])
SUBDOMAINS.setdefault(11, []).extend(["Conduct and Consumer Outcomes", "Customer Due Diligence", "Fraud Operations", "Monitoring and Investigation", "Screening Operations"])
SUBDOMAINS.setdefault(12, []).extend(["Card Economics", "Card Issuing", "Disputes", "Merchant Acquiring"])
SUBDOMAINS.setdefault(13, []).extend(["Clearing", "Corporate Actions", "Trade Capture and Affirmation"])

ALL_SUBDOMAINS = {s for v in SUBDOMAINS.values() for s in v}

#!/usr/bin/env python3
"""Pick the industry packs that validate-contracts checks for one event (job `packs` in validate.yml).

A push or pull request validates the packs whose files it changes. A change to the validator itself
(the workflow, validate_contracts.sh, forge_index/, this script, schemas/) or to a contract outside
every known pack validates them all, and so do the weekly schedule and a manual run.

Every product a contract consumes is defined in that contract's own pack (no cross-pack `consumes`
on 2026-12-02), so a pack whose files did not change cannot be broken by another pack's change. The
weekly run of every pack is the backstop if that ever stops being true. One pack costs about 8
runner-minutes of `fluid validate`; all eleven cost about 90.

Writes `any` (true/false) and `matrix` ({"include": [...]}) to $GITHUB_OUTPUT.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

# Each pack pins the Forge CLI release its contracts were authored and reviewed against.
# The ten generator-built packs (fluidVersion 0.7.6, Databricks/Redpanda) are gated strict on 0.50.3: `fluid validate
# --strict` fails on warnings too (placeholder addresses, rules no release can run, notification channels a contract
# cannot name). Their generators call forge_050 in workbench/tools/forge_policy.py, which writes what that needs; rules
# no release can run yet sit in each contract's extensions.declaredNotRun (forge-cli #1270, `type: condition`).
PACKS = [
    # financial-services (fluidVersion 0.7.6, AWS, GCP and Snowflake bindings) is gated strict on 0.50.3 too: workbench/tools/migrate_fs_076.py migrated it from 0.7.2.
    {"pack": "financial-services", "forge-version": "0.50.3", "strict": "1"},
    # tower-management (fluidVersion 0.7.6, Databricks/Redpanda): the pack the strict gate was first built on (0.48).
    {"pack": "tower-management", "forge-version": "0.50.3", "strict": "1"},
    # The packs below (fluidVersion 0.7.6) come from the same Databricks/Redpanda generator.
    {"pack": "energy-utilities", "forge-version": "0.50.3", "strict": "1"},
    # cvm-marketing: the first industry horizontal.
    {"pack": "cvm-marketing", "forge-version": "0.50.3", "strict": "1"},
    # contact-centre: the second industry horizontal.
    {"pack": "contact-centre", "forge-version": "0.50.3", "strict": "1"},
    # cyber-resilience: the third industry horizontal.
    {"pack": "cyber-resilience", "forge-version": "0.50.3", "strict": "1"},
    # health-care: the vertical released P1-first.
    {"pack": "health-care", "forge-version": "0.50.3", "strict": "1"},
    # hr-workforce: the fourth industry horizontal, released R1-first.
    {"pack": "hr-workforce", "forge-version": "0.50.3", "strict": "1"},
    # telecom: the Telecommunications vertical, released R1-first.
    {"pack": "telecom", "forge-version": "0.50.3", "strict": "1"},
    # shipping-logistics: the Shipping and Logistics vertical (maritime-first freight), released R1-first.
    {"pack": "shipping-logistics", "forge-version": "0.50.3", "strict": "1"},
    # finance-procurement: the fifth industry horizontal (Finance and Procurement), released R1-first.
    {"pack": "finance-procurement", "forge-version": "0.50.3", "strict": "1"},
]

# Paths outside the packs that the validator itself reads: a change to any of them re-validates every pack.
VALIDATOR_PATHS = (
    ".github/workflows/validate.yml",
    ".github/scripts/validate_contracts.sh",
    ".github/scripts/validation_env.sh",
    ".github/scripts/forge_index/",
    ".github/scripts/pick_packs.py",
    "requirements/forge-",   # the hash-pinned engine release the matrix installs
    "schemas/",
)


def pick(event: str, changed: list[str] | None) -> tuple[list[dict], str]:
    """Return the packs to validate and why. `changed` is None when no diff could be listed."""
    if event not in ("push", "pull_request"):
        return list(PACKS), f"{event or 'manual'} run: every pack"
    if changed is None:
        return list(PACKS), "could not list the changed files: every pack"
    names = {p["pack"] for p in PACKS}
    hit = set()
    for path in changed:
        top = path.split("/", 1)[0]
        if top in names:
            hit.add(top)
        elif path.startswith(VALIDATOR_PATHS):
            return list(PACKS), f"{path} changed: every pack"
        elif path.endswith(".fluid.yaml"):
            print(
                f"::warning file={path}::This contract is in no pack listed in .github/scripts/pick_packs.py, "
                "so it is not validated until its pack is added there."
            )
            return list(PACKS), f"{path} is outside every known pack: every pack"
    return [p for p in PACKS if p["pack"] in hit], "the packs this change touches"


def changed_files(base: str) -> list[str] | None:
    """Files that differ between `base` and HEAD, renames listed under both names; None if unknown."""
    if not re.fullmatch(r"[0-9a-f]{40}", base or "") or set(base) == {"0"}:
        return None
    try:
        subprocess.run(["git", "fetch", "--no-tags", "--depth=1", "origin", base], check=True, capture_output=True)
        out = subprocess.run(
            ["git", "diff", "--name-only", "--no-renames", base, "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return [line for line in out.splitlines() if line]


def main() -> int:
    event = os.environ.get("GITHUB_EVENT_NAME", "")
    changed = changed_files(os.environ.get("BASE_SHA", "")) if event in ("push", "pull_request") else None
    selected, why = pick(event, changed)
    print(f"{why}: {', '.join(p['pack'] for p in selected) or 'none'}")
    lines = [
        f"any={'true' if selected else 'false'}",
        "matrix=" + json.dumps({"include": selected}, separators=(",", ":")),
    ]
    target = os.environ.get("GITHUB_OUTPUT")
    if target:
        with open(target, "a", encoding="utf-8") as out:
            out.write("\n".join(lines) + "\n")
    else:
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

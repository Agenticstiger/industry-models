#!/usr/bin/env bash
# Validate every FLUID contract with the FLUID Forge CLI, exactly as `fluid validate <file>`.
# Exit code is non-zero if any contract fails. Advisory warnings (exit 0) are reported but do not fail the run.
# Usage: validate_contracts.sh [pack-dir ...]   (default: every industry pack with contracts)
#
# Speed: Forge 0.2x re-parses every contract in the repository on each call to learn the product types it composes
# with (about two minutes a call here). forge_index/ builds that index once and hands it to every call; see
# forge_index/build_composition_index.py. Each result line is printed as it lands, so a stopped job still shows how far
# it got. FLUID_VALIDATE_JOBS sets the number of parallel calls (default: the number of CPUs).
set -uo pipefail
export PYTHONWARNINGS=ignore

if [ $# -gt 0 ]; then PACKS=("$@"); else PACKS=(financial-services tower-management energy-utilities cvm-marketing contact-centre cyber-resilience health-care hr-workforce telecom shipping-logistics finance-procurement); fi

# FLUID_VALIDATE_STRICT=1 adds --strict: warnings fail the contract too (set per pack in pick_packs.py).
STRICT_FLAG=""; [ -n "${FLUID_VALIDATE_STRICT:-}" ] && STRICT_FLAG="--strict"
export STRICT_FLAG

# Temporary files and folders this run creates; removed on every exit.
ALLOWLIST_DIR=""
table=""
results_file=""
cleanup() {
  [ -n "$ALLOWLIST_DIR" ] && rm -rf "$ALLOWLIST_DIR"
  [ -n "$table" ] && rm -f "$table"
  [ -n "$results_file" ] && rm -f "$results_file"
  return 0
}
trap cleanup EXIT

# GitHub workflow-command escaping for a property value (file=...): '%', CR and LF must not end or start a command.
# ':' and ',' are escaped too, as the toolkit does for properties.
escape_property() {
  local v="$1"
  v="${v//'%'/%25}"
  v="${v//$'\r'/%0D}"
  v="${v//$'\n'/%0A}"
  v="${v//':'/%3A}"
  v="${v//','/%2C}"
  printf '%s' "$v"
}

validate_one() {
  f="$1"
  # A file name is data: keep a CR or LF in it from starting a new log line.
  shown="${f//$'\n'/?}"; shown="${shown//$'\r'/?}"
  # Too many packs for one environment string: each call names its own pack's products (see below).
  if [ -n "${ALLOWLIST_DIR:-}" ] && [ -f "$ALLOWLIST_DIR/${f%%/*}" ]; then
    FLUID_QUALITY_REFERENCE_ALLOWLIST="$(cat "$ALLOWLIST_DIR/${f%%/*}")"; export FLUID_QUALITY_REFERENCE_ALLOWLIST
  fi
  out=$(fluid validate "$f" $STRICT_FLAG 2>&1); rc=$?
  if [ "$rc" -ne 0 ]; then
    # The engine's output is data too: between ::stop-commands:: and its token the runner ignores workflow commands in it.
    token="$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')"
    printf '%s\n' "FAIL $shown" "::error file=$(escape_property "$f")::fluid validate failed" \
      "::stop-commands::$token" "$(echo "$out" | tail -15 | sed 's/^/    /')" "::$token::"
  elif echo "$out" | grep -q "warning(s)"; then
    printf '%s\n' "WARN $shown"
  else
    printf '%s\n' "PASS $shown"
  fi
}
export -f validate_one escape_property

# Operator stand-ins (DATABRICKS_WAREHOUSE_ID, FLUID_ACQUISITION_SECRET_REF_ALLOWLIST, FLUID_OWNER_EMAIL) and
# fluid_pack_product_ids live in validation_env.sh, which .githooks/pre-commit sources too.
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=validation_env.sh
. "$here/validation_env.sh"

# CI plays the operator for `fluid test` style reference checks: a rule that reads a column of another product (a
# foreign-key existence check, labels.references) may read the contract itself, its consumes[] and the products the
# operator names in FLUID_QUALITY_REFERENCE_ALLOWLIST. Source-aligned products consume nothing, so CI names the
# pack's own products, the setting the engine documents for them. An environment that runs `fluid test` sets its own list.
if [ -z "${FLUID_QUALITY_REFERENCE_ALLOWLIST:-}" ]; then
  FLUID_QUALITY_REFERENCE_ALLOWLIST="$(fluid_pack_product_ids "${PACKS[@]}")"
  if [ "${#FLUID_QUALITY_REFERENCE_ALLOWLIST}" -gt 100000 ]; then
    # All eleven packs name about 177 KB, past the 128 KB limit of one environment string on Linux. A contract reads
    # only its own pack's products, so each call is given its own pack's list instead.
    ALLOWLIST_DIR="$(mktemp -d -t fluid-allowlist.XXXXXX)"
    for pack in "${PACKS[@]}"; do fluid_pack_product_ids "$pack" > "$ALLOWLIST_DIR/$pack"; done
    export ALLOWLIST_DIR
    FLUID_QUALITY_REFERENCE_ALLOWLIST=""
  fi
fi
export FLUID_QUALITY_REFERENCE_ALLOWLIST

workspace="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
if [ -z "${FLUID_COMPOSITION_INDEX:-}" ]; then
  table="$(mktemp -t fluid-composition-index.XXXXXX)"
  if fluid_python="$(head -1 "$(command -v fluid)" | sed 's/^#!//')" && "$fluid_python" "$here/forge_index/build_composition_index.py" "$workspace" "$table"; then
    export FLUID_COMPOSITION_INDEX="$table"
    export PYTHONPATH="$here/forge_index${PYTHONPATH:+:$PYTHONPATH}"
  else
    echo "composition index: not used (this Forge CLI has none, or the build failed); each call scans on its own"
    # Without the index every parallel worker would start with a cold engine composition scan (about 280 s of CPU
    # each on Forge 0.50.3), so one warm-up call on a contract that has consumes[] fills the engine's cache first.
    warm="$(grep -rl --include='*.fluid.yaml' -m1 '^consumes:' "${PACKS[@]}" 2>/dev/null | sort | head -1)"
    if [ -n "$warm" ]; then
      echo "warm-up: one validate of $warm to fill the engine's composition cache before the parallel run"
      fluid validate "$warm" $STRICT_FLAG >/dev/null 2>&1 || true
    fi
  fi
fi

jobs="${FLUID_VALIDATE_JOBS:-$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)}"
count=$(find "${PACKS[@]}" -name '*.fluid.yaml' | wc -l | tr -d ' ')
echo "validating $count contracts in ${PACKS[*]} with $jobs parallel calls${STRICT_FLAG:+ (strict)}"
results_file="$(mktemp -t fluid-validate-results.XXXXXX)"
find "${PACKS[@]}" -name '*.fluid.yaml' -print0 | sort -z | xargs -0 -n1 -P"$jobs" bash -c 'validate_one "$0"' | tee "$results_file"
results=$(cat "$results_file")
echo ""
echo "$results" | grep -E '^(FAIL|WARN) ' | sort || true

total=$(echo "$results" | grep -c -E '^(PASS|WARN|FAIL) ')
failed=$(echo "$results" | grep -c '^FAIL ' || true)
warned=$(echo "$results" | grep -c '^WARN ' || true)
passed=$(echo "$results" | grep -c '^PASS ' || true)
echo "contracts: $total | pass: $passed | pass with advisory warning: $warned | FAIL: $failed"

if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
  {
    echo "### FLUID Forge CLI validation"
    echo ""
    echo "\`fluid $(fluid --version 2>/dev/null | tail -1)\`"
    echo ""
    echo "| Contracts | Pass | Pass with advisory warning | Fail |"
    echo "|---:|---:|---:|---:|"
    echo "| $total | $passed | $warned | $failed |"
    if [ "$warned" -gt 0 ]; then
      echo ""
      echo "Advisory warnings are UK-jurisdiction contracts: the CLI's region map has no UK entry and classes London regions as EU."
    fi
  } >> "$GITHUB_STEP_SUMMARY"
fi

[ "$total" -gt 0 ] && [ "$failed" -eq 0 ]

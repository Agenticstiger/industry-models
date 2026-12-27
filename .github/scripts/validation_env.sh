#!/usr/bin/env bash
# The operator stand-ins `fluid validate` needs, shared by validate_contracts.sh (CI) and .githooks/pre-commit.
# Source it; it exports each variable only when the caller has not set it. Validation only: nothing is deployed,
# read or sent.

# A Databricks-bound contract (the tower-management pack) is validated against a stand-in
# warehouse id: `fluid validate` requires the environment to name one, but no workspace is touched.
export DATABRICKS_WAREHOUSE_ID="${DATABRICKS_WAREHOUSE_ID:-civalidationwarehouse}"

# The Redpanda acquisition builds (119 tower-management contracts) read the SASL credentials from the
# environment variable REDPANDA_SASL_CREDENTIALS and send them to the broker in REDPANDA_BOOTSTRAP_SERVERS.
# Forge 0.47+ requires the operator to allow that pairing; it is a property of where `fluid apply` runs, not
# of the contract, so it is set here and not in a contract. Validation only: nothing is read or sent. An
# environment that applies these contracts sets its own value, naming its broker host:
#   FLUID_ACQUISITION_SECRET_REF_ALLOWLIST="REDPANDA_SASL_CREDENTIALS@<broker host>"
export FLUID_ACQUISITION_SECRET_REF_ALLOWLIST="${FLUID_ACQUISITION_SECRET_REF_ALLOWLIST:-REDPANDA_SASL_CREDENTIALS}"

# The tower-management contracts take the owner's mailbox from the environment ({{ env.FLUID_OWNER_EMAIL }} in
# metadata.owner.email): the environment that applies a contract names a real user of its workspace. Validation
# emails no one, so it renders a reserved, undeliverable address (RFC 2606 .invalid).
export FLUID_OWNER_EMAIL="${FLUID_OWNER_EMAIL:-validation-only@example.invalid}"

# fluid_pack_product_ids <pack-dir>...: print the top-level `id:` of every *.fluid.yaml in the given directories,
# comma-separated on one line (the format of FLUID_QUALITY_REFERENCE_ALLOWLIST).
# Each directory is passed to find as ./<name>, so a name that starts with "-" is a path, never an option.
# Written to run unchanged in bash and zsh (this file is sourced from both).
fluid_pack_product_ids() {
  local dir
  local dirs=()
  for dir in "$@"; do
    case "$dir" in
      /* | ./*) dirs+=("$dir") ;;
      *) dirs+=("./$dir") ;;
    esac
  done
  [ "${#dirs[@]}" -gt 0 ] || return 0
  find "${dirs[@]}" -name '*.fluid.yaml' -print0 2>/dev/null | sort -z | xargs -0 awk '
    /^id:[[:space:]]/ { v = $2; gsub(/["\047]/, "", v); printf "%s%s", (n++ ? "," : ""), v; nextfile }
    END { if (n) printf "\n" }'
}

#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'

LOG() { echo -e "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }

trap 'LOG "ERROR: command failed: $BASH_COMMAND"; exit 1' ERR

WORKDIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$WORKDIR"

LOG "Starting pipeline in directory: $WORKDIR"

if [[ ! -f "raw_stock.csv" ]]; then
  LOG "ERROR: Required file \`raw_stock.csv\` not found in $WORKDIR"
  exit 1
fi

steps=(
  "add_features.py"
  "add_labels.py"
  "normalize_features.py"
  "feature_selection_pipeline.py"
  "training.py"
  "testing.py"
)

for script in "${steps[@]}"; do
  LOG "Running \`$script\`..."

  if [[ ! -f "$script" ]]; then
    LOG "ERROR: \`$script\` not found in $WORKDIR"
    exit 1
  fi

  LOG "Executing: python3 \`$script\`"
  python3 "$script"

  LOG "Completed \`$script\`"
done

LOG "All steps finished successfully."
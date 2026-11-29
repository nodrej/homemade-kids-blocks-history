#!/usr/bin/env bash
# Managed by orca-setup-sync — regenerated automatically; do not edit.
# Put custom steps in .orca/setup.local.sh (run last if present).
set -euo pipefail
cd "$(dirname "$0")/.."
printf '%s\n' 'orca-setup-sync: nothing to install for this project'
if [ -f .orca/setup.local.sh ]; then
  bash .orca/setup.local.sh
fi

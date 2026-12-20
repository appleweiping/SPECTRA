#!/usr/bin/env bash
# Build the clean, whitelisted, anonymized supplementary archive for double-blind review.
#
#   bash scripts/make_supplementary.sh [out.tar.gz] [--review|--lite|--full]
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHONPATH=. python3 scripts/make_supplementary.py "$@"

#!/usr/bin/env bash
# Wait until the pre-registered held-out suite is on <branch>, check out that commit, then run one shard.
#   bash scripts/worker_wait_and_run.sh <branch> <EXP> <methods> <seeds> <tasks.jsonl> <shard i/n> [extra run_bench args...]
set -uo pipefail
BRANCH="$1"; shift
cd "$(dirname "$0")/.."
if ! command -v ngspice >/dev/null 2>&1; then
  sudo DEBIAN_FRONTEND=noninteractive apt-get update -y >/dev/null
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ngspice >/dev/null
fi
python3 -c "import numpy, scipy, cma, optuna" 2>/dev/null || python3 -m pip install --quiet numpy scipy cma optuna
until git fetch -q origin "$BRANCH" && git cat-file -e FETCH_HEAD:data/bench/heldout_manifest.json 2>/dev/null; do
  echo "waiting for the held-out suite on $BRANCH ($(date -u +%H:%M))"; sleep 120
done
git checkout -q -B "$BRANCH" FETCH_HEAD
echo "suite available at $(git rev-parse --short HEAD); starting shard"
exec bash scripts/worker_shard.sh "$1" "$2" "$3" "$4" "$5" "$BRANCH" "${@:6}"

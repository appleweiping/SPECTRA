#!/usr/bin/env bash
# Run one shard of a SPECTRA benchmark matrix on a fresh cloud container and push the raw cells.
#
#   bash scripts/worker_shard.sh <EXP> <methods> <seeds> <tasks.jsonl> <shard i/n> <branch> [extra run_bench args...]
#
# The script installs ngspice and the Python dependencies when missing, runs
# scripts/run_bench.py for the shard, and commits only results/raw/<EXP> and the
# LLM cache back to <branch> with a rebase-and-retry loop (cells are disjoint
# files, so concurrent shards never conflict on content).
set -euo pipefail
EXP="$1"; METHODS="$2"; SEEDS="$3"; TASKS="$4"; SHARD="$5"; BRANCH="$6"; shift 6
cd "$(dirname "$0")/.."
if ! command -v ngspice >/dev/null 2>&1; then
  sudo DEBIAN_FRONTEND=noninteractive apt-get update -y >/dev/null
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ngspice >/dev/null
fi
python3 -c "import numpy, scipy, cma, optuna" 2>/dev/null || python3 -m pip install --quiet numpy scipy cma optuna
export PYTHONPATH=.
export SPECTRA_GLOBAL_SIM_SLOTS="${SPECTRA_GLOBAL_SIM_SLOTS:-$(nproc)}"
LOG="results/raw/${EXP}.shard${SHARD//\//of}.log"
mkdir -p results/raw
python3 -m scripts.run_bench --exp "$EXP" --methods "$METHODS" --seeds "$SEEDS" --tasks "$TASKS" \
  --shard "$SHARD" "$@" 2>&1 | tee -a "$LOG" || true
push() {
  git add -f "results/raw/${EXP}" "$LOG" data/llm_cache 2>/dev/null || true
  git commit -q -m "Add ${EXP} shard ${SHARD} raw cells" || return 0
  for attempt in 1 2 3 4 5 6; do
    if git pull -q --rebase origin "$BRANCH" && git push -q origin "HEAD:$BRANCH"; then return 0; fi
    sleep $((attempt * 15))
  done
  return 1
}
push

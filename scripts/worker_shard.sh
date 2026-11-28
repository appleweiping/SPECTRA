#!/usr/bin/env bash
# Run one shard of a SPECTRA benchmark matrix on a fresh cloud container and push the raw cells.
#
#   bash scripts/worker_shard.sh <EXP> <methods> <seeds> <tasks.jsonl> <shard i/n> <branch> [extra run_bench args...]
#
# Installs ngspice and the Python dependencies when missing, runs scripts/run_bench.py for the shard
# in the background, and every 30 minutes (and at the end) commits results/raw/<EXP>, the shard log and
# new LLM-cache entries to <branch> with a rebase-and-retry loop.  Cells are disjoint files, so
# concurrent shards never conflict on content.
set -uo pipefail
EXP="$1"; METHODS="$2"; SEEDS="$3"; TASKS="$4"; SHARD="$5"; BRANCH="$6"; shift 6
cd "$(dirname "$0")/.."
if ! command -v ngspice >/dev/null 2>&1; then
  sudo DEBIAN_FRONTEND=noninteractive apt-get update -y >/dev/null
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ngspice >/dev/null
fi
python3 -c "import numpy, scipy, cma, optuna" 2>/dev/null || python3 -m pip install --quiet numpy scipy cma optuna
export PYTHONPATH=.
export SPECTRA_GLOBAL_SIM_SLOTS="${SPECTRA_GLOBAL_SIM_SLOTS:-$(nproc)}"
TAG="${SHARD//\//of}"
LOG="results/raw/${EXP}.shard${TAG}.log"
mkdir -p results/raw
git config user.email >/dev/null 2>&1 || git config user.email "spectra-worker@users.noreply.github.com"
git config user.name >/dev/null 2>&1 || git config user.name "spectra-worker"

push() {
  git add -f "results/raw/${EXP}" "$LOG" 2>/dev/null || true
  git add -f data/llm_cache 2>/dev/null || true
  git commit -q -m "Add ${EXP} shard ${SHARD} raw cells" || return 0
  for attempt in 1 2 3 4 5 6 7 8; do
    if git pull -q --rebase --autostash origin "$BRANCH" && git push -q origin "HEAD:$BRANCH"; then
      echo "pushed ${EXP} shard ${SHARD} at $(date -u +%H:%M)"; return 0
    fi
    git rebase --abort >/dev/null 2>&1 || true
    sleep $((attempt * 20))
  done
  echo "push failed for ${EXP} shard ${SHARD}"; return 1
}

python3 -m scripts.run_bench --exp "$EXP" --methods "$METHODS" --seeds "$SEEDS" --tasks "$TASKS" \
  --shard "$SHARD" "$@" >> "$LOG" 2>&1 &
PID=$!
while kill -0 "$PID" 2>/dev/null; do
  for _ in $(seq 1 30); do
    kill -0 "$PID" 2>/dev/null || break
    sleep 60
  done
  push
done
wait "$PID" || true
push
echo "shard ${EXP} ${SHARD} finished: $(grep -c ' s[0-9] ' "$LOG") cells logged, $(grep -c 'DEFERRED' "$LOG") deferred"

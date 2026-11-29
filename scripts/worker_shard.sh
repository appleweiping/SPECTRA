#!/usr/bin/env bash
# Run one shard of a SPECTRA benchmark matrix on a fresh cloud container and push the raw cells.
#
#   bash scripts/worker_shard.sh <EXP> <methods> <seeds> <tasks.jsonl> <shard i/n> <branch> [extra run_bench args...]
#
# Installs ngspice and the Python dependencies when missing, runs scripts/run_bench.py for the shard
# in the background, and every 30 minutes (and at the end) pushes results/raw/<EXP>, a snapshot of the
# shard log and new LLM-cache entries to <branch>.  When a pass leaves DEFERRED (unrecovered LLM failure)
# or ERROR cells, or run_bench itself was killed, run_bench runs again (it skips finished cells), up to 3
# extra passes.  The script exits non-zero (after an 'ERROR:' line) when the last pass failed or left cells
# unrecorded, or the final push failed.
#
# The live log is kept outside the work tree, and a push never touches the work tree: each commit is built
# in a temporary index on top of the fetched branch tip (adding files, never removing any) and pushed from
# there.  So the code the shard runs stays at the checked-out commit and no git operation replaces a file a
# running process writes.  Only files that differ from the checked-out commit are pushed (the ones this
# worker wrote), so a cell deleted or replaced on the branch after the checkout never comes back from this
# worker's copy; stop the worker that wrote a cell before deleting it.  The log name carries the model, so
# shards that differ only in --model never share a file; cells are disjoint files, so concurrent shards
# never conflict on content.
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
MODEL="claude-sonnet-5-5"            # run_bench's default, unless --model is among the extra arguments
prev=""
for arg in "$@"; do
  case "$arg" in --model=*) MODEL="${arg#--model=}" ;; esac
  [ "$prev" = "--model" ] && MODEL="$arg"
  prev="$arg"
done
NAME="${EXP}.${MODEL//\//_}.shard${SHARD//\//of}.log"
LIVE_LOG="${SPECTRA_SHARD_LOG_DIR:-/tmp}/spectra_${NAME}"   # appended to by run_bench, never touched by git
LOG="results/raw/${NAME}"                                     # snapshot of LIVE_LOG, refreshed before each push
mkdir -p results/raw "$(dirname "$LIVE_LOG")"
if [ ! -f "$LIVE_LOG" ] && [ -f "$LOG" ]; then cp "$LOG" "$LIVE_LOG"; fi    # resume an earlier shard's log
touch "$LIVE_LOG"
git config user.email >/dev/null 2>&1 || git config user.email "spectra-worker@users.noreply.github.com"
git config user.name >/dev/null 2>&1 || git config user.name "spectra-worker"
SEEN_IDX="$(mktemp -d)/index"   # the checked-out commit plus this worker's files (kept for the run: stat cache)
trap 'rm -rf "$(dirname "$SEEN_IDX")"' EXIT
GIT_INDEX_FILE="$SEEN_IDX" git read-tree HEAD || exit 1

commit_on() {   # print a commit that adds this worker's new or changed files on top of commit $1 (nothing if none)
  local idx tree rc p
  for p in "results/raw/${EXP}" "$LOG" data/llm_cache; do
    [ -e "$p" ] && { GIT_INDEX_FILE="$SEEN_IDX" git add -f --ignore-removal -- "$p" || return 1; }
  done
  idx="$(mktemp -d)/index"
  GIT_INDEX_FILE="$idx" git read-tree "$1" || { rm -rf "$(dirname "$idx")"; return 1; }
  # Copy only the entries that differ from the checked-out commit, as already hashed into SEEN_IDX, leaving out
  # the temporary files of atomic writes (*.tmp<pid>_<thread>, renamed into place a moment later).
  # Only this worker's own paths are ever pushed: if HEAD moved during the run, other files would differ from it
  # and would otherwise revert newer versions on the branch tip.
  GIT_INDEX_FILE="$SEEN_IDX" git diff-index --cached --name-only -z HEAD | { grep -zv '\.tmp[0-9]' || true; } |
    { grep -zE "^(results/raw/${EXP}/|${LOG}\$|data/llm_cache/)" || true; } |
    GIT_INDEX_FILE="$SEEN_IDX" xargs -0 -r git --literal-pathspecs ls-files -s -z -- |
    GIT_INDEX_FILE="$idx" git update-index -z --index-info
  rc=$?
  [ "$rc" -eq 0 ] || { rm -rf "$(dirname "$idx")"; return 1; }
  tree="$(GIT_INDEX_FILE="$idx" git write-tree)"; rc=$?
  rm -rf "$(dirname "$idx")"
  [ "$rc" -eq 0 ] || return 1
  [ "$tree" = "$(git rev-parse "$1^{tree}")" ] && return 0
  git commit-tree "$tree" -p "$1" -m "Add ${EXP} shard ${SHARD} raw cells (${MODEL})"
}

push() {
  local attempt base commit
  cp "$LIVE_LOG" "$LOG"
  for attempt in 1 2 3 4 5 6 7 8; do
    if git fetch -q origin "$BRANCH"; then base="$(git rev-parse FETCH_HEAD)"; else base="$(git rev-parse HEAD)"; fi
    if commit="$(commit_on "$base")"; then
      [ -n "$commit" ] || { echo "nothing new to push for ${EXP} shard ${SHARD} (${MODEL})"; return 0; }
      if git push -q origin "${commit}:refs/heads/${BRANCH}"; then
        echo "pushed ${EXP} shard ${SHARD} (${MODEL}) at $(date -u +%H:%M)"; return 0
      fi
    fi
    sleep $((attempt * 20))
  done
  echo "push failed for ${EXP} shard ${SHARD} (${MODEL})"; return 1
}

run_pass() {    # one run_bench pass in the background, pushing every 30 minutes; returns its exit code
  python3 -m scripts.run_bench --exp "$EXP" --methods "$METHODS" --seeds "$SEEDS" --tasks "$TASKS" \
    --shard "$SHARD" "$@" >> "$LIVE_LOG" 2>&1 &
  local pid=$!
  while kill -0 "$pid" 2>/dev/null; do
    for _ in $(seq 1 30); do
      kill -0 "$pid" 2>/dev/null || break
      sleep 60
    done
    push
  done
  wait "$pid"
}

extra=0
while :; do
  start=$(wc -c < "$LIVE_LOG")
  run_pass "$@"; rc=$?
  if [ "$rc" -eq 0 ]; then
    echo "run_bench pass $((extra + 1)) exited with code 0" >> "$LIVE_LOG"
  else
    echo "ERROR: run_bench pass $((extra + 1)) of ${EXP} shard ${SHARD} (${MODEL}) exited with code $rc" | tee -a "$LIVE_LOG"
  fi
  missing=$(tail -c +$((start + 1)) "$LIVE_LOG" | grep -cE '^(DEFERRED|ERROR) ')
  # rc > 128: run_bench was killed by a signal, so cells it had not started yet left no line; re-run those too.
  if { [ "$missing" -eq 0 ] && [ "$rc" -le 128 ]; } || [ "$extra" -ge 3 ]; then break; fi
  extra=$((extra + 1))
  echo "$missing cells were not recorded (exit code $rc); re-running the shard in 5 minutes (extra pass $extra of 3)" >> "$LIVE_LOG"
  sleep 300
done
status=0
if [ "$rc" -ne 0 ] || [ "$missing" -ne 0 ]; then status=1; fi
if ! push; then
  echo "ERROR: the final push of ${EXP} shard ${SHARD} (${MODEL}) failed; its new cells are only on this machine"
  status=1
fi
echo "shard ${EXP} ${SHARD} (${MODEL}) finished: $(grep -c ' s[0-9] ' "$LIVE_LOG") cells logged, $missing not recorded" \
  "in the last pass, last run_bench exit code $rc"
exit "$status"

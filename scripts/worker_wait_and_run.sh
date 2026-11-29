#!/usr/bin/env bash
# Wait until the pre-registered held-out suite is on <branch>, check out that commit, then run one shard.
#   bash scripts/worker_wait_and_run.sh <branch> <EXP> <methods> <seeds> <tasks.jsonl> <shard i/n> [extra run_bench args...]
# After the manifest appears, the shard's own tasks file must be in the same commit; the script waits up to
# 30 minutes for it and then fails loudly instead of starting a shard on a missing or misspelled file.
set -uo pipefail
BRANCH="$1"; shift
cd "$(dirname "$0")/.."
# Install ngspice if missing.  A fresh container may still hold the dpkg lock or have a flaky mirror, so retry and
# stop with an ERROR instead of starting a shard whose every cell would crash at its first simulation.
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
for try in 1 2 3 4 5; do
  command -v ngspice >/dev/null 2>&1 && break
  $SUDO env DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=300 update -y >>/tmp/spectra_apt.log 2>&1
  $SUDO env DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=300 install -y --no-install-recommends \
    ngspice >>/tmp/spectra_apt.log 2>&1
  command -v ngspice >/dev/null 2>&1 || { echo "ngspice install attempt $try failed; retrying in 60 s"; sleep 60; }
done
if ! command -v ngspice >/dev/null 2>&1; then
  echo "ERROR: ngspice is not installed and could not be installed; last apt output:" >&2
  tail -5 /tmp/spectra_apt.log >&2
  exit 1
fi
python3 -c "import numpy, scipy, cma, optuna" 2>/dev/null || python3 -m pip install --quiet numpy scipy cma optuna
until git fetch -q origin "$BRANCH" && git cat-file -e FETCH_HEAD:data/bench/heldout_manifest.json 2>/dev/null; do
  echo "waiting for the held-out suite on $BRANCH ($(date -u +%H:%M))"; sleep 120
done
TASKS_REL="${4#"$PWD"/}"; TASKS_REL="${TASKS_REL#./}"      # repo-relative path of the shard's tasks file
for try in $(seq 1 15); do
  git cat-file -e "FETCH_HEAD:$TASKS_REL" 2>/dev/null && break
  if [ "$try" -eq 15 ]; then
    echo "ERROR: the held-out manifest is on $BRANCH but the tasks file '$4' is not in that commit; not starting the shard" >&2
    exit 1
  fi
  echo "manifest found but tasks file '$4' is not on $BRANCH yet ($(date -u +%H:%M)); waiting"; sleep 120
  git fetch -q origin "$BRANCH" || true
done
# -f: cells this worker pushed earlier stay untracked in this clone (worker_shard.sh pushes from a temporary
# index), and on a restart they are identical to the branch copies the checkout brings in.
git checkout -q -f -B "$BRANCH" FETCH_HEAD || { echo "ERROR: could not check out $BRANCH at FETCH_HEAD" >&2; exit 1; }
if [ ! -s "$4" ]; then
  echo "ERROR: tasks file '$4' is missing or empty after checking out $(git rev-parse --short HEAD)" >&2
  exit 1
fi
echo "suite available at $(git rev-parse --short HEAD); starting shard"
exec bash scripts/worker_shard.sh "$1" "$2" "$3" "$4" "$5" "$BRANCH" "${@:6}"

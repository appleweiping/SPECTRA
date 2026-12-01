#!/usr/bin/env bash
# Build the anonymized supplementary archive for double-blind review from tracked files at HEAD.
#
#   bash scripts/make_supplementary.sh [out.tar.gz] [--review|--lite]
#
# --review omits binary lookup tables (regenerated via scripts/gen_lut.py) to fit conference upload limits.
# --lite additionally omits raw cell logs and model caches.
# Fails if any included file contains an identifying URL or session header.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-/tmp/spectra_supplementary.tar.gz}"
LITE="${2:-}"
INCLUDE=(LICENSE README.md spectra scripts data/bench data/external data/lut data/llm_cache results paper/shared
         docs/EVALUATION_PROTOCOL.md docs/SPECTRA_BENCH_DATASHEET.md)
mapfile -t FILES < <(for p in "${INCLUDE[@]}"; do git ls-files -- "$p"; done | grep -v '^scripts/make_supplementary\.sh$' | sort -u)
PATTERN='github\.com/[A-Za-z0-9_.-]+/SPECTRA'
if hits=$(printf '%s\0' "${FILES[@]}" | xargs -0 grep -l -i -E "$PATTERN" 2>/dev/null); then
  echo "ERROR: identifying strings in:"; echo "$hits"; exit 1
fi
EXTRA=()
[ "$LITE" = "--review" ] && EXTRA=(":(exclude)data/lut/*.npz")
[ "$LITE" = "--lite" ] && EXTRA=(":(exclude)results/raw" ":(exclude)data/llm_cache" ":(exclude)data/lut/*.npz")
git archive --format=tar --prefix=spectra-supplementary/ HEAD -- "${INCLUDE[@]}" "${EXTRA[@]}" | gzip -9 > "$OUT"
echo "wrote $OUT ($(du -h "$OUT" | cut -f1), $(( ${#FILES[@]} + 1 )) files)"

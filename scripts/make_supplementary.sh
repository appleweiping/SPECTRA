#!/usr/bin/env bash
# Build the anonymized supplementary archive for review from tracked files at HEAD.
#
#   bash scripts/make_supplementary.sh [out.tar.gz] [--lite]
#
# --lite leaves out the raw cells and the model-response cache (for upload limits of conference systems); the full
# archive is for anonymous hosting.
#
# Includes the method and harness code, task suites and certificates, raw cells, the model-response cache, the
# aggregation scripts and outputs, the shared paper tables and macros, the pre-specified protocol and the LICENSE.
# Leaves out internal planning, review and literature notes, the archived 2026 drafts and project instructions.
# Fails if any included file contains an identifying string (repository owner, author e-mail, session links).
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-/tmp/spectra_supplementary.tar.gz}"
LITE="${2:-}"
INCLUDE=(LICENSE README.md spectra scripts data/bench data/external data/lut data/llm_cache results paper/shared
         refine-logs/PREREGISTRATION.md docs/FIGURE_BRIEF.md)
EXCLUDE_RE='^(paper/archive/|review-stage/|docs/refs/|CLAUDE\.md$|NARRATIVE_REPORT\.md$|findings\.md$|PAPER_PLAN\.md$)'
mapfile -t FILES < <(for p in "${INCLUDE[@]}"; do git ls-files -- "$p"; done | grep -Ev "$EXCLUDE_RE" | sort -u)
PATTERN='appleweiping|outlook\.com|claude\.ai/code/session|Claude-Session'
if hits=$(printf '%s\0' "${FILES[@]}" | xargs -0 grep -l -i -E "$PATTERN" 2>/dev/null); then
  echo "ERROR: identifying strings in:"; echo "$hits"; exit 1
fi
# the included paths contain none of the excluded ones, so archive them by directory (argument lists stay short)
EXTRA=()
[ "$LITE" = "--lite" ] && EXTRA=(":(exclude)results/raw" ":(exclude)data/llm_cache")
git archive --format=tar --prefix=spectra-supplementary/ HEAD -- "${INCLUDE[@]}" "${EXTRA[@]}" | gzip -9 > "$OUT"
echo "wrote $OUT ($(du -h "$OUT" | cut -f1), ${#FILES[@]} files)"

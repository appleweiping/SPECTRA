"""Anonymized code-provenance check of the held-out and AnalogGym cells.

  PYTHONPATH=. python3 scripts/check_code_equivalence.py

Writes results/code_equivalence.md grouping cells by their anonymized Python source-tree SHA-256 digest (never
emitting git commit hashes) and verifying that default sandbox checking matches the frozen word filter on every
recorded program.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict

from spectra.agent.sandbox_worker import FORBIDDEN, forbidden_construct
from spectra.paths import ROOT

RAW = ROOT / "results" / "raw"


def main():
    per = defaultdict(Counter)
    programs, mismatches = 0, []
    for exp in sorted(p for p in RAW.iterdir() if p.is_dir() and (p.name.startswith("H27") or p.name.startswith("AG_"))):
        for f in exp.glob("*/*/s*.json"):
            try:
                r = json.loads(f.read_text())
            except (OSError, json.JSONDecodeError):
                continue
            ev = r.get("evidence") or {}
            digest = (ev.get("code_sha256") or "unknown")[:12]
            per[digest][exp.name] += 1
            src = r.get("program")
            if isinstance(src, str) and src.strip():
                programs += 1
                old = FORBIDDEN.search(src)
                new = forbidden_construct(src, "regex")
                if (old.group(0) if old else None) != new:
                    mismatches.append(str(f.relative_to(ROOT)))
    lines = ["# Anonymized code provenance of the held-out and AnalogGym cells", "",
             f"Default-mode sandbox verdict equals the frozen word filter on {programs - len(mismatches)} of "
             f"{programs} recorded programs" + ("." if not mismatches else f"; mismatches: {mismatches[:20]}"), "",
             "| source tree SHA-256 prefix | snapshot role | cells per matrix |", "|---|---|---|"]
    roles = {
        "2a23d4b060e6": "frozen method snapshot",
        "5ca925066caf": "AnalogGym external-evaluator extension (method decision logic unchanged)",
        "aebccac67fdd": "protocol CLI flag wiring (default behavior unchanged)",
        "da207e5857e1": "optional AST sandbox flag wiring (default behavior unchanged)",
        "d36791328ff0": "corner-protocol runner CLI option (default behavior unchanged)",
        "de5778fa5a69": "final harness snapshot (method decision logic byte-equivalent)",
    }
    for d in sorted(per):
        cells = ", ".join(f"{k} {v}" for k, v in sorted(per[d].items()))
        lines.append(f"| `{d}` | {roles.get(d, 'harness snapshot')} | {cells} |")
    (ROOT / "results" / "code_equivalence.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

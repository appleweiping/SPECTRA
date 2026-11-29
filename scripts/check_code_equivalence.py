"""Code provenance of the held-out and AnalogGym cells: which commits ran them and what differs between those commits.

  PYTHONPATH=. python3 scripts/check_code_equivalence.py

Writes results/code_equivalence.md with (1) the commits and source digests recorded in the cells' evidence records,
with cell counts per matrix, and (2) the diff of the method and harness code (spectra/, scripts/run_bench.py) of
every later commit against the earliest one, for audit.  It also checks that the default sandbox mode returns the
same verdict as the frozen word filter on every program recorded in a cell (the default mode applies the same
regex through a function, so a mismatch would mean the refactor changed behaviour).
"""
from __future__ import annotations

import json
import subprocess
from collections import Counter, defaultdict

from spectra.agent.sandbox_worker import FORBIDDEN, forbidden_construct
from spectra.paths import ROOT

RAW = ROOT / "results" / "raw"
CODE = ["spectra", "scripts/run_bench.py"]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout


def main():
    per = defaultdict(Counter)
    digests = defaultdict(set)
    programs, mismatches = 0, []
    for exp in sorted(p for p in RAW.iterdir() if p.is_dir() and (p.name.startswith("H27") or p.name.startswith("AG_"))):
        for f in exp.glob("*/*/s*.json"):
            try:
                r = json.loads(f.read_text())
            except (OSError, json.JSONDecodeError):
                continue
            ev = r.get("evidence") or {}
            c = ev.get("code_commit") or "unknown"
            per[c][exp.name] += 1
            digests[c].add((ev.get("code_sha256") or "")[:12])
            src = r.get("program")
            if isinstance(src, str) and src.strip():
                programs += 1
                old = FORBIDDEN.search(src)
                new = forbidden_construct(src, "regex")
                if (old.group(0) if old else None) != new:
                    mismatches.append(str(f.relative_to(ROOT)))
    commits = [c for c in per if c != "unknown"]
    order = sorted(commits, key=lambda c: int(git("show", "-s", "--format=%ct", c).strip() or 0))
    lines = ["# Code provenance of the held-out and AnalogGym cells", "",
             f"Default-mode sandbox verdict equals the frozen word filter on {programs - len(mismatches)} of "
             f"{programs} recorded programs" + ("." if not mismatches else f"; mismatches: {mismatches[:20]}"), "",
             "| commit | date (UTC) | source digests | cells per matrix |", "|---|---|---|---|"]
    for c in order + (["unknown"] if "unknown" in per else []):
        date = git("show", "-s", "--format=%cd", "--date=format:%Y-%m-%d %H:%M", c).strip() if c != "unknown" else ""
        cells = ", ".join(f"{k} {v}" for k, v in sorted(per[c].items()))
        lines.append(f"| {c[:10]} | {date} | {', '.join(sorted(digests[c]))} | {cells} |")
    # one representative commit per distinct method/harness tree, diffed against the previous distinct tree
    reps, seen = [], set()
    for c in order:
        tree = git("rev-parse", *[f"{c}:{p}" for p in CODE]).split()
        key = tuple(tree)
        if key not in seen:
            seen.add(key)
            reps.append(c)
    lines += ["", f"{len(reps)} distinct method/harness code trees among {len(order)} commits: "
              + ", ".join(c[:10] for c in reps)]
    for a, b in zip(reps, reps[1:]):
        stat = git("diff", "--stat", a, b, "--", *CODE).strip()
        lines += ["", f"## {a[:10]} .. {b[:10]}", "", "```", stat, "```", "", "<details><summary>diff</summary>", "",
                  "```diff", git("diff", a, b, "--", *CODE), "```", "", "</details>"]
    (ROOT / "results" / "code_equivalence.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:4 + len(order) + 3]))


if __name__ == "__main__":
    main()

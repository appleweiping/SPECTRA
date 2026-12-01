"""Secondary sandbox analysis (docs/EVALUATION_PROTOCOL.md): re-run, with the syntax-tree sandbox check, the held-out
SPECTRA-family cells that the frozen word filter may have affected, and compare their outcomes.

  PYTHONPATH=. python3 scripts/sandbox_secondary.py select     # writes data/bench/sandbox_secondary/*.jsonl
  (run the lists with run_bench --cells ... --sandbox-check ast, see the printed commands)
  PYTHONPATH=. python3 scripts/sandbox_secondary.py compare    # writes results/sandbox_secondary.json + macros

Candidates.  Fixed topology: every cell with a program-repair call (`lift_fix*`) or a fallback to raw proposals; the
cells do not log why a program was rejected, so this is a superset of the affected cells.  End to end: every cell
whose event log contains a sandbox rejection ("forbidden construct"), plus SPECTRA-min cells with a repair call.
Model prompts are identical in both sandbox modes and the response cache is keyed on the prompt, so a re-run that
never meets a rejection replays the original responses; differences come from rejected programs (and from thread
timing near the end of a budget, which the comparison reports as divergence too).
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

from scripts.aggregate_c27 import closure, load_tasks
from spectra.paths import ROOT

RAW = ROOT / "results" / "raw"
OUT = ROOT / "data" / "bench" / "sandbox_secondary"
SIZ, E2E = ROOT / "data" / "bench" / "heldout_sizing_tasks.jsonl", ROOT / "data" / "bench" / "heldout_tasks.jsonl"
FT_EXPS = ("H27_FIX", "H27_FIXABL_A", "H27_FIXABL_P", "H27_BB_FT")
E2E_EXPS = ("H27_E2E", "H27_E2EABL", "H27_BB_E2E")
RERUN = {"ft": "H27_SBX_FT", "e2e": "H27_SBX_E2E"}


def candidates():
    out = defaultdict(list)
    for track, exps in (("ft", FT_EXPS), ("e2e", E2E_EXPS)):
        for exp in exps:
            for f in sorted((RAW / exp).glob("spectra*/*/s*.json")):
                try:
                    r = json.loads(f.read_text())
                except (OSError, json.JSONDecodeError):
                    continue
                tags = [e.get("tag") or "" for e in r.get("events", []) if e.get("kind") == "llm"]
                ev = json.dumps(r.get("events", []))
                method, model = f.parent.parent.name.split("@")
                if track == "ft":
                    hit = any(t.startswith("lift_fix") for t in tags) or '"intent_fallback_raw"' in ev
                else:
                    hit = "forbidden construct" in ev or (method == "spectra_min" and any(t.startswith("fix") for t in tags))
                if hit:
                    out[(track, model)].append({"task": f.parent.name, "method": method, "seed": int(f.stem[1:]),
                                                "source_exp": exp})
    return out


def select():
    OUT.mkdir(parents=True, exist_ok=True)
    for (track, model), cells in sorted(candidates().items()):
        # one cell may appear in two source matrices (e.g. SPECTRA seed 0 is shared); run it once
        uniq = {(c["task"], c["method"], c["seed"]): c for c in cells}
        p = OUT / f"{track}_{model}.jsonl"
        p.write_text("".join(json.dumps(c) + "\n" for c in uniq.values()))
        methods = sorted({c["method"] for c in uniq.values()})
        seeds = sorted({c["seed"] for c in uniq.values()})
        tasks = SIZ if track == "ft" else E2E
        flag = "--strict-sizing" if track == "ft" else ""
        print(f"{len(uniq):4d} cells -> {p.relative_to(ROOT)}\n  args: {RERUN[track]} {','.join(methods)} "
              f"{','.join(map(str, seeds))} {tasks.relative_to(ROOT)} <shard> {flag} --sandbox-check ast "
              f"--cells {p.relative_to(ROOT)} --model {model}")


def compare():
    tasks = {**load_tasks([E2E]), **load_tasks([SIZ])}
    rows, macros = defaultdict(lambda: defaultdict(int)), {}
    for p in sorted(OUT.glob("*.jsonl")):
        track, model = p.stem.split("_", 1)
        for c in map(json.loads, (l for l in p.read_text().splitlines() if l.strip())):
            tid, m, s = c["task"], c["method"], c["seed"]
            a = RAW / c["source_exp"] / f"{m}@{model}" / tid / f"s{s}.json"
            b = RAW / RERUN[track] / f"{m}@{model}" / tid / f"s{s}.json"
            if not (a.exists() and b.exists()):
                rows[c["source_exp"]]["missing"] += 1
                continue
            ra, rb = json.loads(a.read_text()), json.loads(b.read_text())
            k = rows[c["source_exp"]]
            k["cells"] += 1
            k["diverged"] += (ra.get("final_netlist") != rb.get("final_netlist")) or (ra.get("calls") != rb.get("calls"))
            ca, cb = closure(tasks[tid], ra), closure(tasks[tid], rb)
            k["closed_frozen"] += ca
            k["closed_tree"] += cb
            k["gained"] += cb and not ca
            k["lost"] += ca and not cb
    res = {e: dict(v) for e, v in rows.items()}
    (ROOT / "results" / "sandbox_secondary.json").write_text(json.dumps(res, indent=1))
    tot = defaultdict(int)
    for v in res.values():
        for k, x in v.items():
            tot[k] += x
    macros.update({"SbxCells": str(tot["cells"]), "SbxDiverged": str(tot["diverged"]), "SbxGained": str(tot["gained"]),
                   "SbxLost": str(tot["lost"]), "SbxMissing": str(tot["missing"])})
    extra = ROOT / "results" / "h27_extra_numbers.json"
    cur = json.loads(extra.read_text()) if extra.exists() else {}
    cur.update(macros)
    extra.write_text(json.dumps(cur, indent=1))
    print(json.dumps(res, indent=1), macros)


if __name__ == "__main__":
    {"select": select, "compare": compare}[sys.argv[1] if len(sys.argv) > 1 else "select"]()

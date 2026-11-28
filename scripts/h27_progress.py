"""Summarize H27 matrix progress: cells per method, closures, crashes (run after git pull)."""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
from spectra.paths import ROOT

for exp in sys.argv[1:] or ["H27_FIX", "H27_E2E"]:
    root = ROOT / "results" / "raw" / exp
    if not root.exists():
        print(exp, "no cells yet"); continue
    stats = defaultdict(Counter)
    for p in root.glob("*/*/s*.json"):
        m = p.parent.parent.name.split("@")[0]
        r = json.loads(p.read_text())
        v = r.get("verify", {})
        robust = r.get("task_meta", {}).get("robust")
        stats[m]["cells"] += 1
        stats[m]["closed"] += int(bool(v.get("pvt_pass") if robust else v.get("tt_pass")))
        stats[m]["crash"] += int(r.get("status") == "crash")
    print(f"== {exp}")
    for m, c in sorted(stats.items()):
        print(f"  {m:18s} cells={c['cells']:4d} closure={c['closed'] / max(1, c['cells']):.3f} crash={c['crash']}")

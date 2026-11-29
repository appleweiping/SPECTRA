"""Build the pre-registered held-out suite SPECTRA-Bench-H (generated after the method freeze).

Same generator as scripts/build_bench.py (template archives, random-utility reference pick, Pareto
frontier refinement, tiered spec margins, executable feasibility certificate re-simulated at TT or on
all 45 PVT conditions), with three differences:
  * a new seed (2027) and new slot list: per family three 45-condition robust slots and two
    near-frontier (tier-3) nominal slots, 60 tasks in total;
  * archive rows already used as references by SPECTRA-Bench v1 are excluded;
  * the manifest records the frozen method commit, so the suite provably post-dates the method.

  PYTHONPATH=. python3 scripts/build_heldout.py --families opamp,amp --out data/bench/heldout_parts/a.jsonl
  PYTHONPATH=. python3 scripts/build_heldout.py --merge
"""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

from scripts.build_bench import (EXP, EXTRA_SPECS, FAMILY_EXTRA_METRICS, MARGIN, N_SPECS, REL_TOL, TARGET,
                                 derive_spec, frontier_refine, utility, worst_case)
from spectra.bench.nl import render
from spectra.bench.profiles import PROFILES
from spectra.bench.templates import T
from spectra.paths import ROOT
from spectra.sim.evaluate import NOMINAL, PVT, evaluate

SEED = 2027
SLOTS_H = {  # family -> [(archive tag, tier, robust)]
    "opamp": [("miller2", 3, 1), ("fcasc", 3, 1), ("ota5t", 3, 1), ("miller2", 3, 0), ("fcasc", 3, 0)],
    "amp": [("cs_pload", 3, 1), ("casc_amp", 3, 1), ("cs_diode", 3, 1), ("sf", 3, 0), ("cs_pload", 3, 0)],
    "tia": [("tia_sfb", 3, 1), ("tia_sfb", 3, 1), ("tia_sfb", 3, 1), ("tia_sfb", 3, 0), ("tia_sfb", 3, 0)],
    "cmirror": [("cm_casc@20u", 3, 1), ("cm_psrc@20u", 3, 1), ("cm_simple@5u", 3, 1), ("cm_wide@80u", 3, 0),
                ("cm_psrc@80u", 3, 0)],
    "ldo": [("ldo_pmos", 3, 1), ("ldo_pmos", 3, 1), ("ldo_pmos", 3, 1), ("ldo_pmos", 3, 0), ("ldo_pmos", 3, 0)],
    "ref": [("bgr", 3, 1), ("bgr", 3, 1), ("bgr", 3, 1), ("bgr", 3, 0), ("bgr", 3, 0)],
    "comparator": [("comp2", 3, 1), ("comp2", 3, 1), ("comp2", 3, 1), ("comp2", 3, 0), ("comp2", 3, 0)],
    "latch": [("strongarm", 3, 1), ("strongarm", 3, 1), ("strongarm", 3, 1), ("strongarm", 3, 0), ("strongarm", 3, 0)],
    "vco": [("csring3", 3, 1), ("csring5", 3, 1), ("csring7", 3, 1), ("csring5", 3, 0), ("csring7", 3, 0)],
    "filter": [("sk_lpf2", 3, 1), ("sk_lpf3", 3, 1), ("mfb_bpf", 3, 1), ("sk_lpf3", 3, 0), ("sk_lpf2", 3, 0)],
    "schmitt": [("st6", 3, 1), ("st6", 3, 1), ("st6", 3, 1), ("st6", 3, 0), ("st6", 3, 0)],
    "opamp_app": [("app_noninv", 3, 1), ("app_sum", 3, 1), ("app_diff", 3, 1), ("app_integ", 3, 0), ("app_inv", 3, 0)],
}


def _key(x):
    return tuple(sorted((k, round(float(v), 9)) for k, v in x.items()))


PREREGISTERED_FREEZE = "15429440e9cf55bde2942ca10e534a876345192d"   # refine-logs/PREREGISTRATION.md
MIN_V1_DIST = 0.10   # RMS distance in normalised variable space; about one archive step (median NN spacing 0.096)


def _unit(tname, x):
    out = []
    for v in T[tname]["vars"]:
        val = float(x.get(v.name, (v.lo + v.hi) / 2))
        if v.log:
            out.append((math.log(max(val, 1e-30)) - math.log(v.lo)) / (math.log(v.hi) - math.log(v.lo)))
        else:
            out.append((val - v.lo) / (v.hi - v.lo))
    return np.array(out)


@__import__("functools").lru_cache(maxsize=None)
def v1_refs(tname):
    """Unit-space reference designs of every SPECTRA-Bench v1 task built on template ``tname``."""
    out = []
    for line in (ROOT / "data" / "bench" / "all_tasks.jsonl").read_text().splitlines():
        if line.strip():
            t = json.loads(line)
            r = t.get("ref")
            if isinstance(r, dict) and r.get("template") == tname and isinstance(r.get("x"), dict):
                out.append(_unit(tname, r["x"]))
    return tuple(out)


def v1_min_dist(tname, x):
    refs = v1_refs(tname)
    if not refs:
        return float("inf")
    u = _unit(tname, x)
    return float(min(np.sqrt(np.mean((u - r) ** 2)) for r in refs))


def used_refs():
    out = set()
    for name in ("all_tasks.jsonl",):
        for line in (ROOT / "data" / "bench" / name).read_text().splitlines():
            if line.strip():
                t = json.loads(line)
                if isinstance(t.get("ref"), dict) and isinstance(t["ref"].get("x"), dict):
                    out.add((t["ref"].get("archive"), _key(t["ref"]["x"])))
    return out


def build_family(fam, rng, exclude):
    tasks = []
    for si, (tag, tier, robust) in enumerate(SLOTS_H[fam]):
        path = EXP / f"{tag}.jsonl"
        tname = tag.split("@")[0]
        rows = []
        for line in open(path):
            r = json.loads(line)
            if r["sanity_ok"] and (tag, _key(r["x"])) not in exclude:
                r["m"] = r["metrics"]["tt_27C_1.8V"]
                rows.append(r)
        prof = PROFILES[fam]["metrics"]
        done = False
        for attempt in range(12):
            w = rng.dirichlet(np.ones(len(prof)) * 0.7)
            u = utility(rows, fam, w)
            order = np.argsort(-u)
            pick = next((i for i in order[:max(5, len(order) // 4)] if (tag, _key(rows[i]["x"])) not in exclude),
                        order[0])
            ref = rows[pick]
            tb = ref["tb"]
            if fam == "filter" and tname == "mfb_bpf":
                tb = dict(tb, kind="bandpass")
            pm_names = [n for n, _, _ in prof if ref["m"].get(n) is not None and n not in TARGET][:6]
            xref = frontier_refine(fam, tname, ref["x"], tb, pm_names, robust, budget=(60 if robust else 160),
                                   seed=SEED + 31 * si + attempt)
            dv1 = v1_min_dist(tname, xref)
            if dv1 < MIN_V1_DIST:
                print(f"  {fam}:{si} attempt {attempt}: reference within {dv1:.3f} of a v1 reference", file=sys.stderr,
                      flush=True)
                continue
            net = T[tname]["build"](xref)
            task = {"family": fam, "tb": tb, "specs": []}
            conds = PVT if robust else [NOMINAL]
            ev = evaluate(task, net, conds=conds)
            if ev.status != "ok":
                print(f"  {fam}:{si} attempt {attempt}: reference status {ev.status}", file=sys.stderr, flush=True)
                continue
            m0 = ev.per_cond["tt_27C_1.8V"]
            names = [n for n, _, _ in prof if m0.get(n) is not None]
            if fam == "filter" and tb.get("kind") == "bandpass":
                names = ["f0", "q", "gain_db", "power"]
            order_m = list(rng.permutation(names))
            core = [c for c in FAMILY_EXTRA_METRICS.get(fam, []) if c in names or c in ("vref", "fc", "a1", "f0")]
            if fam == "filter" and tb.get("kind") == "bandpass":
                core = ["f0"]          # a bandpass response has a centre frequency f0, not a low-pass corner fc
            if fam == "opamp_app":     # the defining transfer of each application circuit is always constrained
                core = {"app_integ": ["f_unity"], "app_sum": ["a1", "a2"], "app_diff": ["a1", "a2"]}.get(tname, core)
            if any(m0.get(c) is None for c in core if c not in ("vref", "fc", "a1", "f0")):
                print(f"  {fam}:{si} attempt {attempt}: core metric missing at TT", file=sys.stderr, flush=True)
                continue
            chosen = core + [n for n in order_m if n not in core][: max(0, N_SPECS[tier] - len(core))]
            specs = []
            if robust and any(m.get(n) is None for n in chosen if n in TARGET for m in ev.per_cond.values()):
                print(f"  {fam}:{si} attempt {attempt}: target metric unmeasurable at some condition", file=sys.stderr, flush=True)
                continue   # a target metric is unmeasurable at some condition: the reference cannot certify
            for n in chosen:
                sense = next((s for nm, s, _ in prof if nm == n), "+")
                v = worst_case(ev, n, sense) if robust else m0.get(n)
                if n == "q" and robust:
                    qs = [m.get("q") for m in ev.per_cond.values()]
                    sp = ({"metric": "q", "op": "range", "value": [round(min(qs) * (1 - REL_TOL[2]), 3),
                                                                     round(max(qs) * (1 + REL_TOL[2]), 3)]}
                          if all(q is not None for q in qs) else None)
                elif n == "q":
                    sp = ({"metric": "q", "op": "range", "value": [round(v * (1 - REL_TOL[tier]), 3),
                                                                     round(v * (1 + REL_TOL[tier]), 3)]} if v else None)
                elif n == "gain_db" and fam == "filter":
                    sp = ({"metric": "gain_db", "op": "range", "value": [-1.0, 1.0]} if tb.get("kind") == "lowpass"
                          else {"metric": "gain_db", "op": ">=", "value": math.floor(v - MARGIN[tier][0])})
                elif robust and n in TARGET:
                    vals = [m.get(n) for m in ev.per_cond.values()]
                    lo, hi = min(vals), max(vals)
                    span = max(abs(hi), abs(lo)) * REL_TOL[2]
                    sp = {"metric": n, "op": "range", "value": [float(f"{lo - span:.4g}"), float(f"{hi + span:.4g}")]}
                else:
                    sp = derive_spec(n, v, 3 if robust else tier)
                if sp:
                    specs.append(sp)
            if any(c not in {sp["metric"] for sp in specs} for c in core):
                print(f"  {fam}:{si} attempt {attempt}: a core metric could not be specified on every condition",
                      file=sys.stderr, flush=True)
                continue
            for es in EXTRA_SPECS.get(fam, []):
                es = dict(es)
                if robust and es["op"] == "range":
                    vals = [m.get(es["metric"]) for m in ev.per_cond.values() if m.get(es["metric"]) is not None]
                    if vals:
                        lo, hi = es["value"]
                        if lo >= 0.2 and hi <= 1.6:      # absolute output-voltage window (vout_dc)
                            es["value"] = [round(max(0.2, min(lo, min(vals) - 0.05)), 3),
                                           round(min(1.6, max(hi, max(vals) + 0.05)), 3)]
                        else:                            # signed window such as vout_offset: pad by 10% of its width
                            pad = 0.1 * (hi - lo)
                            es["value"] = [round(min(lo, min(vals) - pad), 4), round(max(hi, max(vals) + pad), 4)]
                specs.append(es)
            task["specs"] = specs
            ev2 = evaluate(task, net, conds=conds)
            if not ev2.passed:
                bad = sorted({k for c, chk in ev2.checks.items() for k, v in chk.items() if not v[1]})
                print(f"  {fam}:{si} attempt {attempt}: reference fails derived specs {bad[:5]}", file=sys.stderr, flush=True)
                continue
            exclude.add((tag, _key(ref["x"])))
            tid = f"H-{fam}-{si:02d}"
            task.update({"id": tid, "tier": tier, "robust": bool(robust), "split": "heldout",
                         "ref": {"template": tname, "x": xref, "archive": tag, "frontier_refined": xref != ref["x"],
                                 "v1_min_dist": round(dv1, 4),
                                 "certificate": {"conditions": len(conds), "passed": True}},
                         "ref_metrics": dict(m0)})
            task["nl_spec"] = render(task)
            tasks.append(task)
            print(f"{tid:22s} robust={robust} specs={len(specs)} attempt={attempt}", flush=True)
            done = True
            break
        if not done:
            print(f"FAILED slot {fam} {tag} robust={robust}", flush=True)
    return tasks


def merge():
    parts = sorted((ROOT / "data" / "bench" / "heldout_parts").glob("*.jsonl"))
    rows = [json.loads(l) for p in parts for l in p.read_text().splitlines() if l.strip()]
    order = list(SLOTS_H)
    rows.sort(key=lambda t: (order.index(t["family"]), t["id"]))
    full = ROOT / "data" / "bench" / "heldout_tasks.jsonl"
    full.write_text("".join(json.dumps(t, sort_keys=True, default=float) + "\n" for t in rows))
    public = []
    for t in rows:
        name = t["ref"]["template"]
        tpl = T[name]
        p = {k: v for k, v in t.items() if k not in {"ref", "ref_metrics"}}
        p["sizing"] = {"template": name,
                       "variables": [{"name": v.name, "lo": v.lo, "hi": v.hi, "log": v.log, "integer": v.integer}
                                     for v in tpl["vars"]],
                       "topology_source": "spectra.bench.templates",
                       "topology_digest": hashlib.sha256(inspect.getsource(tpl["build"]).encode()).hexdigest()}
        public.append(p)
    sz = ROOT / "data" / "bench" / "heldout_sizing_tasks.jsonl"
    sz.write_text("".join(json.dumps(t, sort_keys=True, default=float) + "\n" for t in public))
    rob = ROOT / "data" / "bench" / "heldout_sizing_robust.jsonl"     # corner-mechanism ablations (H27_FIXABL_P)
    rob.write_text("".join(json.dumps(t, sort_keys=True, default=float) + "\n" for t in public if t["robust"]))
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()

    def tree_digest(paths):
        h = hashlib.sha256()
        for rel in paths:
            for f in sorted((ROOT / rel).rglob("*.py")) if (ROOT / rel).is_dir() else [ROOT / rel]:
                h.update(str(f.relative_to(ROOT)).encode())
                h.update(f.read_bytes())
        return h.hexdigest()
    dists = [t["ref"].get("v1_min_dist") for t in rows if t["ref"].get("v1_min_dist") is not None]
    manifest = {"suite": "SPECTRA-Bench-H", "seed": SEED, "tasks": len(rows),
                "robust": sum(1 for t in rows if t["robust"]), "nominal_tier3": sum(1 for t in rows if not t["robust"]),
                "families": sorted({t["family"] for t in rows}),
                "method_frozen_at_commit": PREREGISTERED_FREEZE,
                "suite_merged_at_commit": commit,
                "code_sha256": {"method": tree_digest(["spectra/agent", "spectra/opt"]),
                                "baselines": tree_digest(["spectra/baselines"]),
                                "simulator_and_verifier": tree_digest(["spectra/sim"]),
                                "harness": tree_digest(["scripts/run_bench.py"])},
                "min_distance_to_v1_reference": {"rule": MIN_V1_DIST, "min": min(dists) if dists else None,
                                                 "median": float(np.median(dists)) if dists else None},
                "sha256_full": hashlib.sha256(full.read_bytes()).hexdigest(),
                "sha256_sizing": hashlib.sha256(sz.read_bytes()).hexdigest(),
                "sha256_sizing_robust": hashlib.sha256(rob.read_bytes()).hexdigest(),
                "slots_failed": [f"{f}:{i}" for f, sl in SLOTS_H.items() for i in range(len(sl))
                                 if not any(t["id"] == f"H-{f}-{i:02d}" for t in rows)]}
    (ROOT / "data" / "bench" / "heldout_manifest.json").write_text(json.dumps(manifest, indent=1))
    print(json.dumps(manifest, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--families", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args()
    if a.merge:
        merge()
        return
    fams = [f for f in a.families.split(",") if f] or list(SLOTS_H)
    exclude = used_refs()
    out = []
    path = Path(a.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    for fam in fams:
        rng = np.random.default_rng(SEED + sum(map(ord, fam)))
        out += build_family(fam, rng, exclude)
        path.write_text("".join(json.dumps(t, default=float) + "\n" for t in out))   # checkpoint per family
    print(f"wrote {len(out)} tasks to {path}")


if __name__ == "__main__":
    main()

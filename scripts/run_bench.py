"""Resumable, parallel benchmark runner.

python -m scripts.run_bench --exp E1g --methods spectra,direct,genbo --seeds 0,1,2 [--tasks file] [--filter regex]
       [--model claude-sonnet-5-5] [--workers 6] [--strict-sizing | --e2e-on-sizing-tasks]
Each run -> results/raw/<exp>/<method>/<task_id>/s<seed>.json, including an INDEPENDENT final verification of the
returned netlist at TT and (for robust tasks) at all 45 PVT conditions (not charged to the method's budget).

Tasks that carry a 'sizing' field belong to the fixed-topology track and need --strict-sizing (or the explicit
--e2e-on-sizing-tasks override); --strict-sizing needs tasks with a 'sizing' field.

Every cell runs in its own child process (and process group) under the same watchdog for every method: a cell that
runs longer than SPECTRA_CELL_TIMEOUT_S seconds (default 4 h; time spent on model calls that gave no answer, i.e.
failed or timed-out attempts, their retry backoff and usage-limit pauses, is not counted) or whose resident memory
exceeds SPECTRA_CELL_MAX_RSS_MB (default 4096) is killed together with its ngspice and CLI subprocesses and recorded
with status 'timeout', the field 'watchdog' and no final netlist, which the verifier scores as a failure.  A runner
whose track does not match the tasks (an end-to-end runner under --strict-sizing, or a fixed-topology row on tasks
without a 'sizing' field) is refused before any cell starts.
"""
import argparse, hashlib, json, os, re, signal, subprocess, sys, threading, time, traceback
import multiprocessing as mp
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from spectra.paths import ROOT
from spectra.agent.common import Budget
from spectra.sim.evaluate import evaluate, NOMINAL, PVT

RAW = ROOT / "results" / "raw"
CELL_TIMEOUT_S = float(os.environ.get("SPECTRA_CELL_TIMEOUT_S", 4 * 3600))
CELL_MAX_RSS_MB = float(os.environ.get("SPECTRA_CELL_MAX_RSS_MB", 4096))
_MP = mp.get_context("spawn")       # fresh interpreter per cell; never fork the multi-threaded runner
_LIVE, _LIVE_LOCK, _STOP = set(), threading.Lock(), threading.Event()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_text(text: str) -> str:
    return _sha256_bytes(text.encode("utf-8"))


def _ngspice_version() -> str | None:
    """Return the simulator identity without exposing environment secrets."""
    binary = os.environ.get("SPECTRA_NGSPICE", "ngspice")
    try:
        lines = subprocess.check_output([binary, "-v"], text=True, stderr=subprocess.STDOUT).strip().splitlines()
        ident = [ln.strip(" *") for ln in lines if "ngspice-" in ln.lower()]
        return ident[0] if ident else lines[0]
    except (OSError, subprocess.CalledProcessError, IndexError):
        return None


_NGSPICE_VERSION = None


def _git(*args) -> str | None:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _code_sha256() -> str:
    """Digest of the Python sources a cell can import (spectra/ and this runner)."""
    h = hashlib.sha256()
    for f in sorted((ROOT / "spectra").rglob("*.py")) + [Path(__file__).resolve()]:
        h.update(str(f.relative_to(ROOT)).encode())
        h.update(f.read_bytes())
    return h.hexdigest()


def budget_for(task, strict_sizing=False):
    """Return the run budget, with the fixed-topology track using 300 for every task."""
    return Budget(llm_calls=12, sims=300 if strict_sizing or not task.get("robust") else 600)


def _named(runner, track, fn):
    """Tag a cell function with the code path that runs and its track (recorded in every evidence record)."""
    fn.runner, fn.track = runner, track
    return fn


def make_runner(method, model, strict_sizing=False):
    from spectra.agent.spectra_agent import Spectra, Config
    from spectra.baselines.direct import run_direct
    from spectra.baselines.genbo import run_genbo
    from spectra.baselines.oracle import run_oracle
    from spectra.baselines.paper_sizing import RUNNERS as _PR, ABLATION_RUNNERS as _AR
    PAPER_RUNNERS = {**_PR, **_AR}
    FT, E2E = "fixed_topology", "end_to_end"
    abl = {"spectra": Config(), "spectra_nointent": Config(use_intent=False), "spectra_nodiag": Config(use_diag=False),
           "spectra_norefine": Config(use_refine=False), "spectra_noknow": Config(use_knowledge=False),
           "spectra_pvt_all": Config(pvt_strategy="all_corners"), "spectra_pvt_nominal": Config(pvt_strategy="nominal_only"),
           "spectra_pvt_adaptive": Config(pvt_strategy="adaptive"),
           "spectra_min": Config(minimal=True)}
    if strict_sizing and method in PAPER_RUNNERS:
        return _named(f"paper_sizing:{method}", FT, lambda task, seed: PAPER_RUNNERS[method](
            task, model=model, seed=seed, budget=budget_for(task, strict_sizing)))
    if method in abl:
        return _named(f"spectra_agent.Spectra:{method}", E2E, lambda task, seed: Spectra(
            task, model=model, seed=seed, cfg=abl[method], budget=budget_for(task, strict_sizing), method=method).run())
    if method == "amsgen":
        from spectra.baselines.amsgen import run_amsgen
        return _named("amsgen.run_amsgen", E2E, lambda task, seed: run_amsgen(
            task, model=model, seed=seed, budget=budget_for(task, strict_sizing)))
    if method == "direct":
        return _named("direct.run_direct", E2E, lambda task, seed: run_direct(
            task, model=model, seed=seed, budget=budget_for(task, strict_sizing)))
    if method == "genbo":
        return _named("genbo.run_genbo", E2E, lambda task, seed: run_genbo(
            task, model=model, seed=seed, budget=budget_for(task, strict_sizing)))
    if method == "genbo_full":     # fairness variant: regenerate until calls run out + adaptive PVT corners
        return _named("genbo.run_genbo:genbo_full", E2E, lambda task, seed: run_genbo(
            task, model=model, seed=seed, budget=budget_for(task, strict_sizing), rounds=12, method="genbo_full",
            adaptive_pvt=True))
    if method == "direct_noknow":
        def _dn(task, seed):
            import spectra.agent.common as C
            orig = C.KNOWLEDGE
            return run_direct(task, model=model, seed=seed, budget=budget_for(task, strict_sizing), method="direct_noknow",
                              knowledge_override="(none provided)")
        return _named("direct.run_direct:direct_noknow", E2E, _dn)
    if method == "genbo_cmaes":
        return _named("genbo.run_genbo:genbo_cmaes", E2E, lambda task, seed: run_genbo(
            task, model=model, seed=seed, budget=budget_for(task, strict_sizing), optimizer="cmaes",
            method="genbo_cmaes"))
    if method.startswith("oracle_"):
        opt = method.split("_", 1)[1]
        return _named(f"oracle.run_oracle:{opt}", FT, lambda task, seed: run_oracle(
            task, optimizer=opt, seed=seed, budget=budget_for(task, strict_sizing)))
    if method in PAPER_RUNNERS:
        return _named(f"paper_sizing:{method}", FT, lambda task, seed: PAPER_RUNNERS[method](
            task, model=model, seed=seed, budget=budget_for(task, strict_sizing)))
    raise ValueError(method)


# ------------------------------------------------------------------------------------------- per-cell watchdog
def _cell_main(conn, state, method, model, strict_sizing, task, seed):
    """Body of one cell in its child process: sends (result JSON, LLM-failure flag, source digest) to the parent.

    The child leads its own process group so the watchdog can stop it together with its ngspice and CLI
    subprocesses.  ``state`` mirrors llm.LLM_STALL_S and whether any LLM call of the cell failed for good."""
    parent = os.getppid()
    if hasattr(os, "setsid"):
        os.setsid()
    from spectra.agent import llm

    def mirror():
        while True:
            state[0], state[1] = llm.LLM_STALL_S, float(bool(llm.FAILED_TAGS))
            if os.getppid() != parent:          # the runner was killed: do not leave the cell running
                if hasattr(os, "killpg"):
                    os.killpg(0, signal.SIGKILL)
                os._exit(1)
            time.sleep(1)
    threading.Thread(target=mirror, daemon=True).start()
    try:
        res = make_runner(method, model, strict_sizing)(task, seed)
    except Exception:
        res = {"status": "crash", "error": traceback.format_exc()[-3000:], "final_netlist": None}
    # The process runs this one cell only, so any failed tag is this cell's.
    conn.send((json.dumps(res, default=float), bool(llm.FAILED_TAGS), _code_sha256()))
    conn.close()


def _rss_mb(pid) -> float:
    try:
        with open(f"/proc/{pid}/statm") as f:
            return int(f.read().split()[1]) * os.sysconf("SC_PAGE_SIZE") / 2 ** 20
    except (OSError, ValueError, IndexError, AttributeError):    # not Linux, or the process is gone
        return 0.0


def _kill_cell(p):
    """SIGKILL a cell process together with its process group (ngspice and CLI subprocesses)."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (AttributeError, OSError):       # no process groups (Windows), or setsid() not reached yet
        pass
    p.kill()


def _run_cell(method, model, strict_sizing, task, seed, label):
    """Run one cell in a child process under the watchdog.

    Returns (result, llm_failed, source digest, stop reason).  The result is None when the cell was stopped early:
    because an LLM call failed for good (the cell is deferred anyway), or because it exceeded the wall-clock or
    memory limit (the reason is returned)."""
    rx, tx = _MP.Pipe(duplex=False)
    state = _MP.RawArray("d", 2)
    p = _MP.Process(target=_cell_main, args=(tx, state, method, model, strict_sizing, task, seed))
    with _LIVE_LOCK:
        if _STOP.is_set():
            raise RuntimeError(f"{label}: runner is shutting down, cell not started")
        p.start()
        _LIVE.add(p)
    tx.close()
    t0 = time.time()
    try:
        while not rx.poll(5):
            if state[1]:
                reason = "unrecovered LLM failure"
            elif time.time() - t0 - state[0] > CELL_TIMEOUT_S:
                reason = (f"wall-clock time exceeded {CELL_TIMEOUT_S:g} s (excluding {state[0]:.0f} s spent on "
                          "failed, timed-out or rate-limited LLM calls)")
            elif _rss_mb(p.pid) > CELL_MAX_RSS_MB:
                reason = f"resident memory exceeded {CELL_MAX_RSS_MB:g} MB"
            else:
                continue
            _kill_cell(p)
            return None, bool(state[1]), None, reason
        try:
            payload, llm_failed, code = rx.recv()
        except EOFError:
            p.join(30)
            raise RuntimeError(f"{label}: cell process exited with code {p.exitcode} without a result") from None
        return json.loads(payload), llm_failed, code, None
    finally:
        p.join(60)
        if p.exitcode is None:
            _kill_cell(p)
            p.join()
        with _LIVE_LOCK:
            _LIVE.discard(p)
        rx.close()


def _stop_cells(futs):
    """Cancel queued cells and kill running ones (when the runner itself stops)."""
    with _LIVE_LOCK:
        _STOP.set()
        live = list(_LIVE)
    for f in futs:
        f.cancel()
    for p in live:
        _kill_cell(p)


def verify(task, netlist):
    if not netlist:
        return {"tt_pass": False, "pvt_pass": False if task.get("robust") else None, "tt_score": None,
                "status": "not_evaluated", "errors": ["no final netlist"]}
    ev = evaluate(task, netlist)
    out = {"tt_pass": bool(ev.passed), "tt_score": ev.score, "tt_metrics": ev.summary()["per_cond"].get("tt_27C_1.8V"),
           "status": ev.status, "errors": ev.errors[:3], "n_sims": ev.n_sims, "seconds": ev.seconds}
    if task.get("robust"):
        evP = evaluate(task, netlist, conds=PVT)
        out["pvt_pass"] = bool(evP.passed)
        out["pvt_score"] = evP.score
        out["pvt_fail_conds"] = [c for c, chk in evP.checks.items() if not all(v[1] for v in chk.values())]
    return out


def _evidence_record(exp, tag, method, task, seed, model, budget, res, verification, run_info=None):
    """Add an immutable run identity while keeping the historical result schema intact.

    ``run_info`` adds the code provenance (commit, dirty flag, source digest), the track, the strict-sizing flag,
    the resolved runner and the watchdog limits."""
    task_bytes = (json.dumps(task, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    netlist = res.get("final_netlist")
    global _NGSPICE_VERSION
    if _NGSPICE_VERSION is None:
        _NGSPICE_VERSION = _ngspice_version()
    execution = verification.get("status")
    if execution == "not_evaluated":
        execution_status, collection_status, spec_verdict = "not_started", "absent", "not-evaluated"
        if res.get("status") == "timeout":
            execution_status = "timed_out"
    elif execution == "ok":
        execution_status = "finished"
        collection_status = "complete" if verification.get("tt_metrics") is not None else "partial"
        # robust tasks pass only on all 45 conditions; nominal tasks on TT (the closure definition)
        passed = verification.get("pvt_pass") if "pvt_pass" in verification else verification.get("tt_pass")
        spec_verdict = "pass" if passed else "failed"
    else:
        execution_status, collection_status, spec_verdict = "failed", "partial", "failed"
    run_id = f"{exp}:{tag}:{task['id']}:s{seed}"
    input_digest = _sha256_bytes(task_bytes + f"|{model}|{method}|{seed}|{budget.sims}|{budget.llm_calls}".encode())
    return {
        "schema": "spectra-run-evidence/v1",
        "run_id": run_id,
        "input_digest": input_digest,
        "task_sha256": _sha256_bytes(task_bytes),
        "final_netlist_sha256": _sha256_text(netlist) if isinstance(netlist, str) else None,
        "model": model,
        "method": method,
        "seed": seed,
        "budget": {"llm_calls": budget.llm_calls, "sims": budget.sims},
        "simulator": _NGSPICE_VERSION,
        **(run_info or {}),
        "lifecycle": {
            "preparation": "frozen",
            "execution": execution_status,
            "collection": collection_status,
            "spec_verdict": spec_verdict,
            "verification": "independent_outside_agent_budget",
        },
        "verification": verification,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", required=True)
    ap.add_argument("--methods", required=True)
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--tasks", default=str(ROOT / "data" / "bench" / "tasks.jsonl"))
    ap.add_argument("--filter", default="")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--strict-sizing", action="store_true",
                    help="Use the fixed-topology track budget of 300 simulation units for robust tasks too")
    ap.add_argument("--e2e-on-sizing-tasks", action="store_true",
                    help="Deliberately run tasks that carry a 'sizing' field without --strict-sizing (end-to-end "
                         "routing and budgets)")
    ap.add_argument("--shard", default="", help="i/n: run only jobs whose index modulo n equals i")
    ap.add_argument("--sandbox-check", choices=("regex", "ast"), default="regex",
                    help="how the design-program sandbox finds forbidden constructs (spectra/agent/sandbox_worker.py): "
                         "'regex' (default; the pre-registered matrices) or 'ast' (syntax tree; no false positives on "
                         "strings and comments)")
    ap.add_argument("--cells", default="", help="JSONL of {task, method, seed}: run only these cells (secondary analyses "
                                                "that re-run selected cells); default: every task x seed x method")
    ap.add_argument("--baseline-pvt", choices=("exchange", "fixed3", "fullgrid", "prior5", "classic5", "ttgate"),
                    default="exchange",
                    help="corner protocol of the external fixed-topology rows on robust tasks: 'exchange' (default; the "
                         "shared protocol of every matrix), 'fixed3' (exploratory study: fixed screening set, "
                         "failures never promoted) or 'fullgrid' (same study: every candidate on all conditions)")
    a = ap.parse_args()
    os.environ["SPECTRA_SANDBOX_CHECK"] = a.sandbox_check     # inherited by every cell and sandbox subprocess
    os.environ["SPECTRA_BASELINE_PVT"] = a.baseline_pvt
    if _ngspice_version() is None:        # every cell would crash at its first simulation and be recorded as a crash
        raise SystemExit("ERROR: ngspice not found (install it or set SPECTRA_NGSPICE); no cells were run")
    tasks = [json.loads(l) for l in open(a.tasks)]
    if a.filter:
        tasks = [t for t in tasks if re.search(a.filter, t["id"])]
    if a.strict_sizing and a.e2e_on_sizing_tasks:
        raise SystemExit("--strict-sizing and --e2e-on-sizing-tasks are mutually exclusive")
    if a.strict_sizing:
        missing_sizing = [t.get("id", "<unknown>") for t in tasks if not isinstance(t.get("sizing"), dict)]
        if missing_sizing:
            preview = ", ".join(missing_sizing[:8])
            raise SystemExit(f"strict sizing requires public sizing fields; missing for {len(missing_sizing)} tasks: {preview}")
    else:
        sized = [t.get("id", "<unknown>") for t in tasks if "sizing" in t]
        if sized and not a.e2e_on_sizing_tasks:
            raise SystemExit(f"{len(sized)} tasks carry a 'sizing' field (fixed-topology track: {', '.join(sized[:8])}); "
                             "pass --strict-sizing, or --e2e-on-sizing-tasks to run them with end-to-end routing "
                             "and budgets on purpose")
    seeds = [int(s) for s in a.seeds.split(",")]
    methods = a.methods.split(",")
    jobs = []
    k = 0
    shard = tuple(int(v) for v in a.shard.split("/")) if a.shard else None
    only = None
    if a.cells:
        only = {(c["task"], c["method"], int(c["seed"]))
                for c in (json.loads(l) for l in Path(a.cells).read_text().splitlines() if l.strip())}
    for t in tasks:          # interleave methods so partial results are comparable and load is mixed
        for s in seeds:
            for m in methods:
                if only is not None and (t["id"], m, s) not in only:
                    continue
                tag = m if m.startswith("oracle") else f"{m}@{a.model}"
                out = RAW / a.exp / tag / t["id"] / f"s{s}.json"
                mine = shard is None or k % shard[1] == shard[0]
                k += 1
                if mine and not out.exists():
                    jobs.append((m, tag, t, s, out))
    print(f"{len(jobs)} runs to do", flush=True)
    runners = {m: make_runner(m, a.model, strict_sizing=a.strict_sizing) for m in methods}   # validates names
    if a.strict_sizing:
        e2e = [m for m in methods if runners[m].track != "fixed_topology"]
        if e2e:
            raise SystemExit("--strict-sizing runs the fixed-topology track, but these methods resolve to end-to-end "
                             f"runners: {', '.join(e2e)}")
    elif any(not isinstance(t.get("sizing"), dict) for t in tasks):
        # The fixed-topology rows read task['sizing'] (the oracle optimises the reference template instead).
        ft = [m for m in methods if runners[m].track == "fixed_topology" and not m.startswith("oracle_")]
        if ft:
            raise SystemExit("these fixed-topology rows need a 'sizing' field, which some tasks lack (every cell would "
                             f"crash): {', '.join(ft)}")
    dirty = _git("status", "--porcelain", "--", "spectra", "scripts/run_bench.py")
    run_info = {"code_commit": _git("rev-parse", "HEAD"), "code_dirty": None if dirty is None else bool(dirty),
                "code_sha256": _code_sha256(), "strict_sizing": a.strict_sizing,
                "cell_timeout_s": CELL_TIMEOUT_S, "cell_max_rss_mb": CELL_MAX_RSS_MB}
    if a.sandbox_check != "regex":        # recorded only when it differs from the pre-registered default
        run_info["sandbox_check"] = a.sandbox_check
    if a.baseline_pvt != "exchange":
        run_info["baseline_pvt"] = a.baseline_pvt

    def do(job):
        m, tag, t, s, out = job
        t0 = time.time()
        label = f"{tag} {t['id']} s{s}"
        res, llm_failed, code, stop_reason = _run_cell(m, a.model, a.strict_sizing, t, s, label)
        if llm_failed:
            return f"DEFERRED {label}: unrecovered LLM failure, cell not recorded"
        if code is not None and code != run_info["code_sha256"]:
            return f"ERROR {label}: source files changed on disk while the cell ran, cell not recorded"
        if res is None:     # the method's own counters died with the cell: calls/sims are unknown, not zero
            res = {"status": "timeout", "watchdog": stop_reason, "error": f"stopped by the cell watchdog: {stop_reason}",
                   "final_netlist": None, "calls": None, "sims": None, "wall_seconds": round(time.time() - t0, 1)}
        res["verify"] = verify(t, res.get("final_netlist"))
        res["evidence"] = _evidence_record(a.exp, tag, m, t, s, a.model,
                                            budget_for(t, a.strict_sizing), res, res["verify"],
                                            {**run_info, "track": runners[m].track, "runner": runners[m].runner})
        res["task_meta"] = {"family": t["family"], "tier": t.get("tier"), "robust": t.get("robust", False),
                            "infeasible": t.get("infeasible", False)}
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(f".tmp{os.getpid()}_{threading.get_ident()}")   # atomic: no partial cell after a kill
        tmp.write_text(json.dumps(res, default=float))
        os.replace(tmp, out)
        return f"{tag:22s} {t['id']:34s} s{s} {res.get('status'):18s} tt={res['verify']['tt_pass']} " \
               f"pvt={res['verify'].get('pvt_pass')} calls={res.get('calls')} sims={res.get('sims')} " \
               f"${res.get('cost_usd') or 0:.2f} {time.time() - t0:.0f}s"

    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))     # so the cleanup below also runs on SIGTERM
    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(do, j) for j in jobs]
        try:
            for f in as_completed(futs):
                try:
                    print(f.result(), flush=True)
                except Exception as e:
                    print("ERROR", e, flush=True)
        finally:
            _stop_cells(futs)      # no-op after a normal run; otherwise kills the running cells' process groups


if __name__ == "__main__":
    main()

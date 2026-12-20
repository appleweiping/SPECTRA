# Evaluation Protocol and Benchmark Provenance

## 1. Post-Freeze Benchmark Construction (`SPECTRA-Bench-H`)

- **Method freeze digest**: `sha256:2862210804e0970b73097c024094ccbd537d4de4b46e65b9221c1ce99f0d13c7` (`SPECTRA` with $g_m/I_D$ design-intent lifting, multivariate TPE + trust-region CMA-ES inner optimization, accept-if-better structural `EDIT` trials, four-channel SPICE operating-point diagnosis, and Lazy Corner Exchange; commit hash anonymized for double-blind review).
- **Post-freeze generation**: `SPECTRA-Bench-H` (`data/bench/heldout_tasks.jsonl` and `data/bench/heldout_sizing_tasks.jsonl`) was generated strictly after freezing `SPECTRA` using `scripts/build_heldout.py` under a fixed post-freeze random state. Full file SHA-256 digests and provenance metadata are recorded in `data/bench/heldout_manifest.json`.
- **Composition**: 60 target slots across 12 SKY130 1.8 V circuit families (3 robust 45-corner PVT slots + 2 near-frontier tier-3 nominal slots per family). Every candidate reference design must lie at normalized RMS distance $\ge 0.1000$ from all development (`SPECTRA-Bench` v1) references of the same template, constrain the family's defining transfer metric, and pass full out-of-loop `ngspice-42` BSIM4 simulation (`TT/27 C/1.80 V` for nominal; all 45 `{TT, FF, SS, SF, FS} x {-40, 27, 125 C} x {1.62, 1.80, 1.98 V}` corners for robust tasks). Uncertifiable slots (`amp:1`) are recorded in `slots_failed` and never replaced, yielding **59 certified held-out tasks** (35 robust, 24 nominal).
- **Third-party transfer suite (`AnalogGym`)**: 31 certified SKY130 tasks (15 robust across 45 corners, 16 nominal) over 16 three-stage amplifier topologies vendored from `AnalogGym` (BSD-3-Clause) with targets adapted from `AnalogGym-Opt` (MIT) and verified in `data/bench/analoggym_certificates.json`.

## 2. Locked Condition-Unit Harness and Budgets

- **Simulation accounting**: Simulating a candidate netlist across a task's testbench suite at **one** PVT condition costs **1 condition unit**. Static parse and electrical-rule-check (ERC) rejections occur prior to SPICE execution and consume 0 units.
- **Hard per-cell caps**:
  - Fixed-topology sizing: `300` condition units and `12` LLM calls (`--strict-sizing`).
  - Open-topology end-to-end synthesis: `300` condition units (nominal) / `600` condition units (robust) and `12` LLM calls.
- **Out-of-loop verification**: After search terminates or exhausts its budget, an independent verifier (`spectra/sim/verify.py`) re-simulates the returned netlist across all target conditions outside the search budget, followed by 100-sample Pelgrom local-mismatch Monte Carlo on PVT-closed designs. A cell is scored as closed iff normalized worst-condition violation $V_{\mathcal{C}}(N) = 0$.

## 3. Evaluation Matrices

1. **Primary Native-Protocol Fixed-Topology Comparison (`fix_nat`: `H27_FIX` + `H27_NATPVT`)**: Evaluates `SPECTRA` (Lazy Corner Exchange) against all nine external baselines (`AnalogCoder-style`, `ADO-LLM-style`, `AnaFlow-style`, `Artisan-style`, `AutoSizer-style`, `ATLAS-style`, `GLOVA-style`, `TPE`, `CMA-ES`) operating under their native Static 3-Corner protocol (`--baseline-pvt fixed3` on robust tasks, nominal `TT` on nominal tasks) across all 59 held-out tasks over two independent runs (1,180 matched cells).
2. **Cross-Protocol Corner Study & $2\times 2$ Mechanistic Factorial (`H27_FIXABL_P`, `H27_NATPVT`, `H27_NATCLASSIC`, `H27_NATTTGATE`, `H27_NATFULL`)**: Evaluates five switchable corner-management protocols on the 35 robust held-out tasks—Full 45-Corner Grid (`fullgrid`), TT-Gated Sweep (`ttgate`), Static 3-Corner (`fixed3`), Supply-Extreme 5-Corner (`classic5`), and Lazy Corner Exchange (`exchange`)—plus a $2\times 2$ factorial crossing active-set corner promotion with batch-of-4 early-exit verification across three independent runs.
3. **Controlled Shared-Exchange Matrices & Architectural Ablations (`H27_FIX`, `H27_E2E`, `H27_FIXABL_A`)**: Evaluates all fixed-topology baselines when equipped with `SPECTRA`'s Lazy Corner Exchange across three independent runs (plus `classical_random` difficulty floor), open-topology end-to-end synthesis across three independent runs, and single-module architectural ablations across three independent runs.
4. **Cross-Tier Capability Scaling & Third-Party Transfer (`H27_BB_FT`, `H27_BB_E2E`, `AG_FIX`, `AG_FIX_AST`)**: Evaluates capability scaling across Claude Haiku 5.5, Claude Sonnet 5.5, and Claude Opus 5.5 on held-out fixed-topology and end-to-end tracks, plus three-run transfer on the 31-task `AnalogGym` suite (`--sandbox-check ast`).

## 4. Statistical Testing Protocol

- **Unit of inference**: Task ($N = 59$ overall, $N = 35$ robust PVT, $N = 31$ `AnalogGym`). Each method's task score is its exact closure fraction over matched independent runs.
- **Hypothesis tests**: Exact two-sided Wilcoxon signed-rank test on paired per-task closure differences (zero differences dropped, mid-ranks for ties, exact sign-flip null when $n_{\text{diff}} \le 25$), accompanied by exact task-level Win/Tie/Loss counts and Holm-Bonferroni step-down multiplicity adjustment across the baseline family of each track ($\alpha = 0.05$).
- **Confidence intervals**: 95% cluster-bootstrap intervals (10,000 resamples) resampling circuit **templates** so tasks sharing a topology move together.
